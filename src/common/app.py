"""app.py — CLI/GUI application framework for progress reporting, logging, and file discovery."""

from __future__ import annotations

import argparse
import ctypes
import os
import queue
import shlex
import shutil
import signal
import subprocess
import sys
import threading
from collections.abc import Callable, Collection, Generator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, TextIO, TypeVar
from weakref import WeakKeyDictionary

from .helpers import CommandResult, Status, format_log_arg, natural_sort

CONFIRM_CLOSE_CHOICES = ("never", "always", "issues")
DEFAULT_CONFIRM_CLOSE = "issues"
EXCLUDED_DIR_NAMES: frozenset[str] = frozenset({"#recycle", "@eadir"})

# Ensure Homebrew binaries (e.g. exiftool, magick) are available in case this is
# run from a limited environment like Automator.
os.environ["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{os.environ.get('PATH', '')}"


# Callback signature: (completed, total_or_none, message) -> continue_running
OnProgressCallback = Callable[[int, int | None, str], bool | None]

SetupT = TypeVar("SetupT")
ResultT = TypeVar("ResultT")


@dataclass(frozen=True)
class NumericBounds:
    """Optional inclusive min/max bounds for a numeric CLI argument."""

    min_val: float | None = None
    max_val: float | None = None
    as_int: bool = False


@dataclass
class _UiUpdate:
    """Thread-safe payload sent from worker/caller threads to the Tkinter UI."""

    done: bool | None = None
    completed: int | None = None
    total: int | None = None
    message: str | None = None
    log_line: str | None = None
    is_issue: bool = False
    reset_progress: bool = False


class _TkinterProgressDialog:
    """Lightweight Tkinter progress + log dialog managed by App."""

    def __init__(
        self,
        *,
        app_name: str,
        task_name: str,
        total: int | None,
        completed: int,
        cancel_event: threading.Event,
        confirm_close: str = DEFAULT_CONFIRM_CLOSE,
    ) -> None:
        import tkinter as tk
        from tkinter import ttk

        self._tk = tk
        self._app_name: str = app_name
        self._task_name: str = task_name
        self._total: int | None = total if (total is None or total > 0) else None
        self._completed: int = max(completed, 0)
        self._message: str = task_name
        self._cancel_event: threading.Event = cancel_event
        self._confirm_close: str = (
            confirm_close
            if confirm_close in CONFIRM_CLOSE_CHOICES
            else DEFAULT_CONFIRM_CLOSE
        )
        self._queue: queue.Queue[_UiUpdate] = queue.Queue()
        self._finished: bool = False
        self._has_issues: bool = False

        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(self._app_name)
        self.root.resizable(True, True)
        self.root.attributes("-topmost", True)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        frame = ttk.Frame(self.root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        self._status_var = tk.StringVar(value=self._format_status())

        ttk.Label(
            frame, textvariable=self._status_var, font=("TkDefaultFont", 12, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self._progress = ttk.Progressbar(
            frame,
            orient="horizontal",
            length=440,
            mode="determinate",
            maximum=100,
        )
        self._progress.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self._sync_progress_bar()

        log_frame = ttk.Frame(frame)
        log_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, 12))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self._log_text = tk.Text(
            log_frame,
            width=58,
            height=7,
            wrap="word",
            state="disabled",
            font=("TkFixedFont", 10),
        )
        scrollbar = ttk.Scrollbar(
            log_frame, orient="vertical", command=self._log_text.yview
        )
        self._log_text.configure(yscrollcommand=scrollbar.set)

        self._log_text.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self._action_btn = ttk.Button(
            frame, text="Cancel", command=self._on_button_click
        )
        self._action_btn.grid(row=3, column=1, sticky="e")

        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
        self._center_and_lock_min_size()
        self.root.deiconify()

    def _format_status(self) -> str:
        msg = self._message if self._message else self._task_name
        if self._total is not None and self._total > 0:
            pct = min(int((self._completed / self._total) * 100), 100)
            return f"({pct}%) {self._completed}/{self._total} ➡️ {msg}"
        return msg

    def _sync_progress_bar(self) -> None:
        if self._total is not None and self._total > 0:
            self._progress.stop()
            self._progress.configure(
                mode="determinate",
                maximum=self._total,
                value=min(self._completed, self._total),
            )
        else:
            self._progress.configure(mode="indeterminate", maximum=100)
            if not self._finished:
                self._progress.start(15)

    def _center_and_lock_min_size(self) -> None:
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        self.root.minsize(width, height)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 3, 0)
        self.root.geometry(f"+{x}+{y}")

    def _apply_cancelling_state(self) -> None:
        try:
            self._message = "Cancelling..."
            self._status_var.set(self._format_status())
            self._action_btn.configure(state="disabled")
        except self._tk.TclError:
            pass

    def mark_cancelling(self) -> None:
        """Update UI from any thread when cancellation occurs externally."""
        try:
            self.root.after(0, self._apply_cancelling_state)
        except self._tk.TclError:
            pass

    def _on_button_click(self) -> None:
        if self._finished:
            self._dismiss()
            return
        self._cancel_event.set()
        self._apply_cancelling_state()

    def _on_window_close(self) -> None:
        if self._finished:
            self._dismiss()
            return
        self._cancel_event.set()
        self._apply_cancelling_state()

    def _dismiss(self) -> None:
        try:
            self._progress.stop()
            self.root.quit()
            self.root.destroy()
        except self._tk.TclError:
            pass

    def _should_confirm_close(self) -> bool:
        if self._confirm_close == "always":
            return True
        if self._confirm_close == "never":
            return False
        return self._has_issues

    def has_issues(self, has_issues: bool = True) -> None:
        self._has_issues = has_issues

    def enqueue(self, update: _UiUpdate) -> None:
        self._queue.put(update)

    def _append_log_now(self, line: str) -> None:
        self._log_text.configure(state="normal")
        self._log_text.insert("end", f"{line}\n")
        self._log_text.see("end")
        self._log_text.configure(state="disabled")

    def _apply_update(self, update: _UiUpdate) -> None:
        try:
            if update.log_line:
                if update.is_issue:
                    self.has_issues(True)
                self._append_log_now(update.log_line)

            if update.total is not None:
                self._total = update.total if update.total > 0 else None

            if update.completed is not None:
                self._completed = max(update.completed, 0)

            if update.message is not None:
                self._message = update.message

            if (
                update.total is not None
                or update.completed is not None
                or update.reset_progress
            ):
                self._sync_progress_bar()

            if (
                update.total is not None
                or update.completed is not None
                or update.message is not None
                or update.reset_progress
            ):
                self._status_var.set(self._format_status())

            if update.done:
                self._finished = True
                self._progress.stop()
                if self._should_confirm_close():
                    self._action_btn.configure(text="Close", state="normal")
                else:
                    self._dismiss()
        except self._tk.TclError:
            pass

    def _poll(self) -> None:
        try:
            while True:
                update = self._queue.get_nowait()
                self._apply_update(update)
        except queue.Empty:
            pass

        try:
            self.root.after(50, self._poll)
        except self._tk.TclError:
            pass

    def run(self) -> None:
        self.root.after(50, self._poll)
        self.root.mainloop()


class AppExit(Exception):
    """Raised to exit an App run early with a specific exit code."""

    def __init__(self, code: int = 1, message: str | None = None) -> None:
        super().__init__(message or f"Exited with code {code}")
        self.code: int = code
        self.message: str | None = message


class App:
    """CLI/GUI application runner with progress reporting, logging, and file helpers."""

    def __init__(
        self,
        name: str,
        description: str,
        *,
        argv: Sequence[str] | None = None,
        confirm_close: str = DEFAULT_CONFIRM_CLOSE,
        log_file: Path | None = None,
        required_tools: Collection[str] | None = None,
        prompt_args: Sequence[str] | None = None,
        cancel_event: threading.Event | None = None,
        console_stream: TextIO | None = None,
    ) -> None:
        self.name: str = name
        self.argv: list[str] | None = list(argv) if argv is not None else None
        self.task_name: str = "Working"
        self.total: int | None = None
        self.completed: int = 0
        self.confirm_close: str = (
            confirm_close
            if confirm_close in CONFIRM_CLOSE_CHOICES
            else DEFAULT_CONFIRM_CLOSE
        )
        self.log_file: Path | None = log_file
        self.required_tools: tuple[str, ...] = (
            tuple(required_tools) if required_tools else ()
        )
        self._prompt_dests: list[str] = []
        if prompt_args:
            for item in prompt_args:
                normalized = item.replace("-", "_")
                if normalized not in self._prompt_dests:
                    self._prompt_dests.append(normalized)

        self.cancel_event: threading.Event = cancel_event or threading.Event()
        self.args: argparse.Namespace | None = None
        self.dry_run: bool = False
        self.debug_enabled: bool = False
        self._action_bounds: WeakKeyDictionary[argparse.Action, NumericBounds] = (
            WeakKeyDictionary()
        )
        self._argument_groups: dict[str, argparse._ArgumentGroup] = {}

        self.parser: argparse.ArgumentParser = argparse.ArgumentParser(prog=name)
        self.parser.description = description
        mode_group = self.argument_group(exclusive=True)
        self.add_argument(
            "-g",
            "--gui",
            group=mode_group,
            action="store_true",
            help="Force a GUI progress window",
        )
        self.add_argument(
            "-C",
            "--console",
            group=mode_group,
            action="store_true",
            help="Force console output instead of a GUI window",
        )
        self.add_argument(
            "-n",
            "--dry-run",
            action="store_true",
            help="Dry-run mode (show what would be done without actually doing it)",
        )
        self.add_argument(
            "--debug",
            action="store_true",
            help="Enable verbose debug logging",
        )
        self.add_argument(
            "--prompt",
            action="store_true",
            help="Show an interactive options dialog before running",
        )
        self.add_argument(
            "--confirm-close",
            choices=CONFIRM_CLOSE_CHOICES,
            default=self.confirm_close,
            help=(
                "When to require clicking Close after GUI finishes: "
                "'never', 'always', or 'issues' (default: %(default)s)"
            ),
        )
        self.add_argument(
            "--log-file",
            type=Path,
            default=self.log_file,
            help="Optional path to write a persistent log file",
        )
        self.add_argument(
            "files",
            nargs="*",
            default=[],
            help="Input files or directories",
        )

        self.gui: bool = False
        self._console_stream: TextIO = (
            console_stream if console_stream is not None else sys.stderr
        )
        self._state_lock: threading.Lock = threading.Lock()
        self._io_lock: threading.Lock = threading.Lock()
        self._prompt_cancelled: bool = False
        self._file_handle: TextIO | None = None
        self._dialog: _TkinterProgressDialog | None = None
        self._is_closed: bool = False

    # ------------------------------------------------------------------
    # Properties & environment helpers
    # ------------------------------------------------------------------

    @property
    def prompt_args(self) -> tuple[str, ...]:
        """Configured argument `dest` names shown in the interactive options dialog."""
        return tuple(self._prompt_dests)

    @property
    def is_closed(self) -> bool:
        """True once the app has been closed."""
        return self._is_closed

    @property
    def console(self) -> bool:
        """True when running in console mode (GUI not active)."""
        return not self.gui

    @property
    def has_gui(self) -> bool:
        """True when the Tkinter dialog was successfully initialized."""
        return self._dialog is not None

    @staticmethod
    def detect_gui_default(*, stdin: TextIO | None = None) -> bool:
        """Auto-detect whether GUI should be used when neither --gui nor --console is set."""
        stream = stdin if stdin is not None else sys.stdin
        try:
            is_tty = bool(stream and stream.isatty())
        except Exception:  # noqa: BLE001
            is_tty = False

        term = os.environ.get("TERM", "").strip().lower()
        return bool(not is_tty or term in ("", "dumb"))

    @staticmethod
    def detect_option_alt_held() -> bool:
        """Best-effort check for whether Option (macOS) or Alt (Win/Linux) is held down."""
        try:
            if sys.platform == "darwin":
                cg = ctypes.CDLL(
                    "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
                )
                cg.CGEventSourceKeyState.argtypes = [ctypes.c_uint32, ctypes.c_uint16]
                cg.CGEventSourceKeyState.restype = ctypes.c_bool
                combined_session_state = 1
                vk_option_left = 0x3A
                vk_option_right = 0x3D
                return bool(
                    cg.CGEventSourceKeyState(combined_session_state, vk_option_left)
                    or cg.CGEventSourceKeyState(combined_session_state, vk_option_right)
                )

            if sys.platform == "win32":
                user32 = ctypes.windll.user32  # type: ignore[attr-defined]
                vk_menu = 0x12
                return bool(user32.GetAsyncKeyState(vk_menu) & 0x8000)

            if os.environ.get("DISPLAY"):
                x11 = ctypes.CDLL("libX11.so.6")
                x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
                x11.XOpenDisplay.restype = ctypes.c_void_p
                x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
                x11.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
                x11.XKeysymToKeycode.restype = ctypes.c_uint8
                x11.XQueryKeymap.argtypes = [ctypes.c_void_p, ctypes.c_char_p]

                dpy = x11.XOpenDisplay(None)
                if not dpy:
                    return False
                try:
                    keys = (ctypes.c_char * 32)()
                    x11.XQueryKeymap(dpy, keys)
                    raw_bytes = bytes(keys)
                    for keysym in (0xFFE9, 0xFFEA):
                        keycode = x11.XKeysymToKeycode(dpy, keysym)
                        if keycode and (raw_bytes[keycode // 8] & (1 << (keycode % 8))):
                            return True
                    return False
                finally:
                    x11.XCloseDisplay(dpy)
        except Exception:  # noqa: BLE001
            return False

        return False

    # ------------------------------------------------------------------
    # Argument registration, bounds & interactive prompt dialog
    # ------------------------------------------------------------------

    def argument_group(
        self,
        title: str | None = None,
        *,
        description: str | None = None,
        exclusive: bool = False,
        required: bool = False,
    ) -> argparse._ArgumentGroup:
        """Create or retrieve a standard or mutually exclusive argument group on `self.parser`."""
        if exclusive:
            if title is not None and title in self._argument_groups:
                return self._argument_groups[title]
            grp = self.parser.add_mutually_exclusive_group(required=required)
            if title is not None:
                self._argument_groups[title] = grp
            return grp

        if title is not None and title in self._argument_groups:
            return self._argument_groups[title]

        grp = self.parser.add_argument_group(title=title, description=description)
        if title is not None:
            self._argument_groups[title] = grp
        return grp

    def add_argument(
        self,
        *args: Any,
        group: argparse._ArgumentGroup | str | None = None,
        min_val: float | None = None,
        max_val: float | None = None,
        as_int: bool = False,
        prompt: bool = False,
        **kwargs: Any,
    ) -> argparse.Action:
        """Register a CLI argument on `self.parser` (or `group`) with optional bounds and prompt flag."""
        if isinstance(group, str):
            target: argparse._ActionsContainer = self.argument_group(group)
        elif group is not None:
            target = group
        else:
            target = self.parser

        action = target.add_argument(*args, **kwargs)

        if min_val is not None or max_val is not None or as_int:
            self.set_arg_bounds(
                action,
                min_val=min_val,
                max_val=max_val,
                as_int=as_int,
            )

        if prompt and action.dest and action.dest not in self._prompt_dests:
            self._prompt_dests.append(action.dest)

        return action

    def set_arg_bounds(
        self,
        action: argparse.Action,
        *,
        min_val: float | None = None,
        max_val: float | None = None,
        as_int: bool = False,
    ) -> argparse.Action:
        """Attach numeric bounds metadata to an argparse Action on this App."""
        self._action_bounds[action] = NumericBounds(
            min_val=min_val,
            max_val=max_val,
            as_int=as_int,
        )
        return action

    def get_arg_bounds(self, action: argparse.Action) -> NumericBounds | None:
        """Retrieve numeric bounds metadata for an argparse Action on this App."""
        return self._action_bounds.get(action)

    def find_action(self, dest: str) -> argparse.Action | None:
        """Find the argparse Action matching `dest` (normalizing '-' to '_')."""
        target_dest = dest.replace("-", "_")
        for action in self.parser._actions:
            if action.dest == target_dest:
                return action
        return None

    @staticmethod
    def _coerce_bounded_number(
        raw_value: Any, bounds: NumericBounds, label: str
    ) -> int | float:
        """Parse and validate a numeric value against `bounds`, raising TypeError if invalid."""
        if isinstance(raw_value, bool):
            raise TypeError(f"{label} must be a number, not a boolean.")

        if bounds.as_int:
            val: int | float = int(str(raw_value).strip())
        else:
            val = float(str(raw_value).strip())

        if bounds.min_val is not None and val < bounds.min_val:
            raise ValueError(f"{label} ({val}) must be >= {bounds.min_val}.")
        if bounds.max_val is not None and val > bounds.max_val:
            raise ValueError(f"{label} ({val}) must be <= {bounds.max_val}.")

        return val

    def coerce_arg_bounds(self, dest: str, value: Any) -> int | float:
        """Validate and coerce `value` using bounds attached to `dest`, or raise ValueError."""
        action = self.find_action(dest)
        bounds = self.get_arg_bounds(action) if action is not None else None
        if bounds is None:
            if isinstance(value, bool):
                raise ValueError(f"{dest} must be a number, not a boolean.")
            return int(value) if isinstance(value, int) else float(value)
        return self._coerce_bounded_number(value, bounds, dest)

    def prompt_for_args(self, args: argparse.Namespace) -> argparse.Namespace:
        """Show a Tkinter dialog allowing interactive overrides for `self.prompt_args`."""
        self._prompt_cancelled = False
        if not self._prompt_dests:
            return args

        try:
            import tkinter as tk
            from tkinter import messagebox, ttk
        except Exception:  # noqa: BLE001
            return args

        selected_actions: list[argparse.Action] = []
        for name in self._prompt_dests:
            action = self.find_action(name)
            if action is not None and action.dest not in (None, "help"):
                selected_actions.append(action)

        if not selected_actions:
            return args

        try:
            root = tk.Tk()
        except Exception:  # noqa: BLE001
            return args

        root.withdraw()
        root.title(f"{self.name} — Options")
        root.resizable(True, False)
        root.attributes("-topmost", True)
        root.columnconfigure(1, weight=1)

        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)

        ttk.Label(
            frame,
            text="Select options for this run:",
            font=("TkDefaultFont", 12, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        field_specs: list[tuple[argparse.Action, str, Any, dict[str, Any]]] = []

        for row_idx, action in enumerate(selected_actions, start=1):
            current_val = getattr(args, action.dest, action.default)
            label_text = (
                action.option_strings[-1] if action.option_strings else action.dest
            )
            bounds = self.get_arg_bounds(action)

            is_bool = (
                isinstance(
                    action, (argparse._StoreTrueAction, argparse._StoreFalseAction)
                )
                or action.type is bool
                or isinstance(current_val, bool)
            )

            if is_bool:
                ttk.Label(frame, text=label_text).grid(
                    row=row_idx, column=0, sticky="w", padx=(0, 12), pady=6
                )
                var = tk.BooleanVar(value=bool(current_val))
                ttk.Checkbutton(frame, variable=var).grid(
                    row=row_idx, column=1, sticky="w", pady=6
                )
                field_specs.append((action, "bool", var, {}))
            elif action.choices is not None:
                ttk.Label(frame, text=label_text).grid(
                    row=row_idx, column=0, sticky="w", padx=(0, 12), pady=6
                )
                choice_items = list(action.choices)
                display_labels = [str(c) for c in choice_items]
                label_to_val = dict(zip(display_labels, choice_items, strict=True))
                initial_label = str(current_val) if current_val is not None else ""
                if initial_label not in label_to_val and display_labels:
                    initial_label = display_labels[0]
                var = tk.StringVar(value=initial_label)
                combo = ttk.Combobox(
                    frame,
                    textvariable=var,
                    values=display_labels,
                    state="readonly",
                )
                combo.grid(row=row_idx, column=1, sticky="ew", pady=6)
                field_specs.append((action, "choice", var, label_to_val))
            else:
                if bounds is not None and (
                    bounds.min_val is not None or bounds.max_val is not None
                ):
                    lo = "-inf" if bounds.min_val is None else str(bounds.min_val)
                    hi = "+inf" if bounds.max_val is None else str(bounds.max_val)
                    label_text = f"{label_text} [{lo}..{hi}]"
                ttk.Label(frame, text=label_text).grid(
                    row=row_idx, column=0, sticky="w", padx=(0, 12), pady=6
                )
                initial_str = "" if current_val is None else str(current_val)
                var = tk.StringVar(value=initial_str)
                entry = ttk.Entry(frame, textvariable=var)
                entry.grid(row=row_idx, column=1, sticky="ew", pady=6)
                field_specs.append((action, "text", var, {}))

        closed = False

        def _close_dialog() -> None:
            nonlocal closed
            if closed:
                return
            closed = True
            try:
                root.attributes("-topmost", False)
                root.withdraw()
                root.update_idletasks()
                root.update()
                root.quit()
                root.destroy()
                root.update_idletasks()
            except tk.TclError:
                pass

        def _on_cancel() -> None:
            self._prompt_cancelled = True
            _close_dialog()

        def _on_ok() -> None:
            updated_values: dict[str, Any] = {}

            for action, kind, var, label_to_val in field_specs:
                if kind == "bool":
                    updated_values[action.dest] = bool(var.get())
                elif kind == "choice":
                    chosen = label_to_val.get(var.get(), var.get())
                    if callable(action.type) and chosen is not None:
                        try:
                            chosen = action.type(chosen)
                        except Exception as exc:  # noqa: BLE001
                            messagebox.showerror(
                                "Invalid Value",
                                f"Invalid value for {action.dest}: {exc}",
                                parent=root,
                            )
                            return
                    updated_values[action.dest] = chosen
                else:
                    raw_text = var.get()
                    bounds = self.get_arg_bounds(action)
                    if bounds is not None:
                        try:
                            updated_values[action.dest] = self._coerce_bounded_number(
                                raw_text, bounds, action.dest
                            )
                        except ValueError as exc:
                            messagebox.showerror(
                                "Invalid Value",
                                str(exc),
                                parent=root,
                            )
                            return
                        continue

                    target_type = action.type
                    if target_type is None and action.default is not None:
                        target_type = type(action.default)

                    if raw_text == "" and action.default is None:
                        updated_values[action.dest] = None
                    elif callable(target_type) and target_type is not str:
                        try:
                            updated_values[action.dest] = target_type(raw_text)
                        except Exception as exc:  # noqa: BLE001
                            messagebox.showerror(
                                "Invalid Value",
                                f"Invalid value for {action.dest} ({raw_text!r}): {exc}",
                                parent=root,
                            )
                            return
                    else:
                        updated_values[action.dest] = raw_text

            for dest, val in updated_values.items():
                setattr(args, dest, val)
            self._prompt_cancelled = False
            _close_dialog()

        btn_row = len(selected_actions) + 1
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=btn_row, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(btn_frame, text="Cancel", command=_on_cancel).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(btn_frame, text="Continue", command=_on_ok).pack(side="right")

        root.protocol("WM_DELETE_WINDOW", _on_cancel)
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 3, 0)
        root.geometry(f"+{x}+{y}")
        root.deiconify()
        try:
            root.mainloop()
        finally:
            _close_dialog()
        return args

    # ------------------------------------------------------------------
    # Subprocess & filesystem discovery
    # ------------------------------------------------------------------

    def run_cmd(
        self,
        cmd: list[str],
        *,
        capture_output: bool = False,
        skip_if_dry_run: bool = False,
        log_errors: bool = True,
    ) -> CommandResult:
        """Execute a subprocess command and optionally report stderr on failure."""
        self.debug(f"Run command:\n  {shlex.join(cmd)}")
        if skip_if_dry_run and self.dry_run:
            return CommandResult(Status.DRY_RUN)
        raw_result = subprocess.run(
            cmd,
            check=False,
            stdout=subprocess.PIPE if capture_output else subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        result = CommandResult(
            Status.SUCCESS if raw_result.returncode == 0 else Status.ERROR,
            stderr=raw_result.stderr.strip() if raw_result.stderr else "",
            stdout=raw_result.stdout.strip()
            if capture_output and raw_result.stdout
            else "",
        )
        if log_errors and not result.ok and result.stderr:
            self.error(result.stderr)
        return result

    def trash(self, src: Path, message: str | None = None) -> bool:
        """Move `src` to Trash on macOS (falling back to unlink if unsupported), or unlink elsewhere."""
        action_msg = message if message else f"Delete: {src}"
        if self.dry_run:
            self.info(f"🗑️ Would {message}" if message else f"Would delete: {src}")
            return True

        if sys.platform == "darwin":
            if shutil.which("trash") is not None:
                result = self.run_cmd(
                    ["trash", str(src)],
                    skip_if_dry_run=True,
                    capture_output=True,
                    log_errors=False,
                )
                if result.ok:
                    self.info(f"🗑️ {action_msg}")
                    return True

                err_text = result.stderr
                no_trash_folder = (
                    "Code=3328" in err_text
                    or "doesn’t have one" in err_text  # ruff: ignore[ambiguous-unicode-character-string]
                    or "doesn't have one" in err_text
                )
                if not no_trash_folder:
                    self.error(err_text or f"Failed to move to Trash: {src}")
                    return False

                self.debug(
                    f"Trash unavailable for {src}; falling back to unlink ({err_text})"
                )
            else:
                self.debug("`trash` command not found; falling back to unlink.")

        try:
            self.info(f"🗑️🔥 {action_msg}")
            src.unlink(missing_ok=True)
        except OSError as exc:
            self.error(f"Failed to delete {src}: {exc}")
            return False

        return True

    @staticmethod
    def _is_excluded_part(part: str, *, skip_dotfiles: bool = True) -> bool:
        """Return True if a path component is a dotfile/dotdir or an excluded directory."""
        if skip_dotfiles and part.startswith("."):
            return True
        return part.lower() in EXCLUDED_DIR_NAMES

    @classmethod
    def _has_excluded_component(
        cls, path: Path, root: Path | None = None, *, skip_dotfiles: bool = True
    ) -> bool:
        """Return True if any path component is excluded or a dotfile/dotdir."""
        parts: tuple[str, ...]
        if root is not None:
            try:
                parts = path.relative_to(root).parts
            except ValueError:
                parts = (path.name,)
        else:
            parts = path.parts

        return any(
            cls._is_excluded_part(part, skip_dotfiles=skip_dotfiles) for part in parts
        )

    @staticmethod
    def _normalize_extensions(
        extensions: Collection[str] | None,
    ) -> frozenset[str] | None:
        """Normalize allowed extensions to lowercase strings with a leading dot."""
        if extensions is None:
            return None
        return frozenset(
            ext.lower() if ext.startswith(".") else f".{ext.lower()}"
            for ext in extensions
        )

    @staticmethod
    def _is_allowed_extension(
        path: Path, normalized_extensions: frozenset[str] | None
    ) -> bool:
        """Return True if `path` matches `normalized_extensions` or no filter is provided."""
        if normalized_extensions is None:
            return True
        return path.suffix.lower() in normalized_extensions

    def scan_for_files(
        self,
        raw_paths: Sequence[str | Path] | None = None,
        *,
        recursive: bool = False,
        allowed_extensions: Collection[str] | None = None,
        skip_dotfiles: bool = True,
        if_unsupported: Literal["error", "warn", "ignore"] = "warn",
    ) -> list[Path]:
        """Expand files and directories into a deduplicated, naturally sorted list of file paths."""
        paths = (
            list(raw_paths)
            if raw_paths is not None
            else list(getattr(self.args, "files", ()))
        )
        normalized_extensions = self._normalize_extensions(allowed_extensions)
        collected: dict[Path, Path] = {}

        for raw in paths:
            target = Path(raw)
            if not target.exists():
                self.error(f"Path not found: {target}")
                continue

            if target.is_file():
                if skip_dotfiles and target.name.startswith("."):
                    msg = f"Skipping {target} (dotfiles are unsupported)"
                    if if_unsupported == "error":
                        self.error(msg)
                    elif if_unsupported == "warn":
                        self.warn(msg)
                    continue

                if not self._is_allowed_extension(target, normalized_extensions):
                    ext_label = target.suffix or "no extension"
                    msg = f"Skipping {target} ({ext_label} is unsupported)"
                    if if_unsupported == "error":
                        self.error(msg)
                    elif if_unsupported == "warn":
                        self.warn(msg)
                    continue

                collected.setdefault(target.resolve(), target)
                continue

            if target.is_dir():
                if skip_dotfiles and target.name.startswith("."):
                    msg = f"Skipping {target} (dotfile directories are unsupported)"
                    if if_unsupported == "error":
                        self.error(msg)
                    elif if_unsupported == "warn":
                        self.warn(msg)
                    continue

                candidates = target.rglob("*") if recursive else target.iterdir()
                for candidate in candidates:
                    if not candidate.is_file():
                        continue
                    if self._has_excluded_component(
                        candidate, target, skip_dotfiles=skip_dotfiles
                    ):
                        continue
                    if not self._is_allowed_extension(candidate, normalized_extensions):
                        ext_label = candidate.suffix or "no extension"
                        if if_unsupported != "ignore":
                            self.warn(
                                f"Skipping {candidate} ({ext_label} is unsupported)"
                            )
                        continue
                    collected.setdefault(candidate.resolve(), candidate)

        return sorted(collected.values(), key=lambda p: natural_sort(str(p)))

    # ------------------------------------------------------------------
    # Lifecycle, outputs, progress & logging
    # ------------------------------------------------------------------

    def _init_outputs(self) -> None:
        parsed = self.args
        if parsed is not None:
            confirm = getattr(parsed, "confirm_close", self.confirm_close)
            self.confirm_close = (
                confirm if confirm in CONFIRM_CLOSE_CHOICES else DEFAULT_CONFIRM_CLOSE
            )
            log_path = getattr(parsed, "log_file", self.log_file)
            self.log_file = Path(log_path) if log_path is not None else None
            if getattr(parsed, "gui", False):
                self.gui = True
            elif getattr(parsed, "console", False):
                self.gui = False
            else:
                self.gui = self.detect_gui_default()
            self.dry_run = bool(getattr(parsed, "dry_run", False))
            self.debug_enabled = bool(getattr(parsed, "debug", False))
        else:
            self.gui = self.detect_gui_default()
            self.dry_run = False
            self.debug_enabled = False

        if self.log_file is not None and self._file_handle is None:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            self._file_handle = self.log_file.open("a", encoding="utf-8")

        if self.gui and self._dialog is None:
            try:
                self._dialog = _TkinterProgressDialog(
                    app_name=self.name,
                    task_name=self.task_name,
                    total=self.total,
                    completed=self.completed,
                    cancel_event=self.cancel_event,
                    confirm_close=self.confirm_close,
                )
            except Exception as exc:  # noqa: BLE001
                self.gui = False
                self.warn(
                    f"Unable to initialize Tkinter GUI ({exc}); falling back to CLI."
                )

    def _check_required_tools(self) -> bool:
        """Check for required tools, including *.app bundles on MacOS"""
        if not self.required_tools:
            return True

        missing: list[str] = []
        for tool in self.required_tools:
            if tool.lower().endswith(".app"):
                candidate = Path(tool)
                found = (
                    candidate.is_dir()
                    if candidate.is_absolute()
                    else any(
                        (root / tool).is_dir()
                        for root in (
                            Path("/Applications"),
                            Path.home() / "Applications",
                        )
                    )
                )
            else:
                found = shutil.which(tool) is not None

            if not found:
                missing.append(tool)

        if not missing:
            return True

        for tool in missing:
            self.error(f"Missing required tool: {tool}")
        self.finish("Missing required tools", cancelled=True)
        if self.has_gui:
            self.run_gui()
        return False

    def set_total(self, total: int | None, *, reset_completed: bool = False) -> None:
        """Update total items or switch between determinate (int > 0) and indeterminate (None)."""
        with self._state_lock:
            self.total = total if (total is not None and total > 0) else None
            if reset_completed:
                self.completed = 0
            elif self.total is not None and self.completed > self.total:
                self.total = self.completed
            cur_total = self.total
            cur_completed = self.completed

        if self._dialog is not None:
            self._dialog.enqueue(
                _UiUpdate(
                    total=cur_total,
                    completed=cur_completed,
                    reset_progress=reset_completed,
                )
            )

    def set_task_name(self, task_name: str, *, total: int | None = None) -> None:
        """Update task_name and optionally set a new total (or None for indeterminate)."""
        with self._state_lock:
            self.task_name = task_name
            if total is not None or self.total is None:
                self.total = total if (total is not None and total > 0) else None
                if self.total is None:
                    self.completed = 0
            cur_total = self.total
            cur_completed = self.completed

        if self._dialog is not None:
            self._dialog.enqueue(
                _UiUpdate(
                    message=task_name,
                    total=cur_total,
                    completed=cur_completed,
                    reset_progress=True,
                )
            )

    def _dry_run_prefix(self, message: str) -> str:
        return f"[DRY-RUN] {message}" if self.dry_run else message

    def _write_text(self, line: str, *, to_console: bool = True) -> None:
        with self._io_lock:
            if to_console and self.console:
                self._console_stream.write(f"{line}\n")
                self._console_stream.flush()
            if self._file_handle is not None:
                self._file_handle.write(f"{line}\n")
                self._file_handle.flush()

    def _emit_log(
        self,
        args: tuple[Any, ...],
        *,
        prefix: str = "",
        is_issue: bool = False,
    ) -> None:
        if not args:
            return

        prefix = self._dry_run_prefix(prefix)

        parts: list[str] = []
        for arg in args:
            rendered = format_log_arg(arg)
            parts.append(f"{prefix}{rendered}" if prefix else rendered)

        combined = "\n".join(parts)
        self._write_text(combined, to_console=True)
        if self._dialog is not None:
            self._dialog.enqueue(_UiUpdate(log_line=combined, is_issue=is_issue))

    def info(self, *args: Any) -> None:
        """Record an informational message across console, log file, and GUI."""
        self._emit_log(args, prefix="", is_issue=False)

    def debug(self, *args: Any) -> None:
        """Record a debug message when --debug is enabled."""
        if not self.debug_enabled:
            return
        self._emit_log(args, prefix="🪲 Debug: ", is_issue=False)

    def warn(self, *args: Any) -> None:
        """Record a warning across console, log file, and GUI."""
        self._emit_log(args, prefix="⚠️ Warning: ", is_issue=True)

    def error(self, *args: Any) -> None:
        """Record an error across console, log file, and GUI."""
        self._emit_log(args, prefix="❌ Error: ", is_issue=True)

    def created(self, name: str) -> None:
        """Shortcut to record a newly created output item across console, log file, and GUI."""
        label = "Would create" if self.dry_run else "Created"
        line = self._dry_run_prefix(f"{label}: {name}")
        self._write_text(line, to_console=True)
        if self._dialog is not None:
            self._dialog.enqueue(_UiUpdate(log_line=line, is_issue=False))

    def mark_cancelling(self) -> None:
        """Notify GUI that cancellation has been requested."""
        if self._dialog is not None:
            self._dialog.mark_cancelling()

    def progress(self, message: str = "", completed: int | None = None) -> bool:
        """Report progress; returns False if cancellation has been requested."""
        if self.cancel_event.is_set():
            return False

        with self._state_lock:
            is_determinate = self.total is not None and self.total > 0
            if completed is not None:
                self.completed = max(completed, 0)
            elif is_determinate:
                self.completed += 1

            if (
                is_determinate
                and self.total is not None
                and self.completed > self.total
            ):
                self.total = self.completed

            cur_completed = self.completed
            cur_total = self.total
            raw_msg = message if message else self.task_name
            display_msg = self._dry_run_prefix(raw_msg) if raw_msg else ""

        if self.console and display_msg:
            if cur_total is not None and cur_total > 0:
                pct = min(int((cur_completed / cur_total) * 100), 100)
                width = len(str(cur_total))
                self._write_text(
                    f"({pct:>3}%) {cur_completed:>{width}}/{cur_total} ➡️ {display_msg}",
                    to_console=True,
                )
            else:
                self._write_text(display_msg, to_console=True)

        if self._dialog is not None:
            self._dialog.enqueue(
                _UiUpdate(
                    done=False,
                    completed=cur_completed,
                    total=cur_total,
                    message=display_msg,
                )
            )

        return True

    def finish(
        self,
        message: str = "Done",
        *,
        completed: int | None = None,
        cancelled: bool = False,
    ) -> None:
        """Mark processing finished; GUI stays open if confirm_close requires it."""
        with self._state_lock:
            if completed is not None:
                self.completed = max(completed, 0)
            elif not cancelled and self.total is not None and self.total > 0:
                self.completed = self.total

            cur_completed = self.completed
            cur_total = self.total

        base_message = "Cancelled" if (cancelled and message == "Done") else message
        final_message = self._dry_run_prefix(base_message) if base_message else ""

        if self.console and final_message:
            self._write_text(final_message, to_console=True)

        if self._dialog is not None:
            self._dialog.enqueue(
                _UiUpdate(
                    done=True,
                    completed=cur_completed,
                    total=cur_total,
                    message=final_message,
                )
            )

    def as_progress_callback(self) -> OnProgressCallback:
        """Return a callback compatible with (completed, total, message) callers."""

        def _cb(completed: int, total: int | None, message: str) -> bool:
            if total is not None and total != self.total:
                self.set_total(total)
            return self.progress(message, completed=completed)

        return _cb

    def run_gui(self) -> None:
        """Run the Tkinter event loop until the dialog is dismissed."""
        if self._dialog is not None:
            self._dialog.run()

    @contextmanager
    def sigint_cancel_handler(self) -> Generator[None]:
        """First Ctrl-C requests graceful stop after current file; second Ctrl-C force-quits."""
        if threading.current_thread() is not threading.main_thread():
            yield
            return

        def _on_sigint(signum: int, frame: object) -> None:
            del signum, frame
            if not self.cancel_event.is_set():
                self.cancel_event.set()
                self.warn(
                    "Cancelling after current file (press Ctrl-C again to force quit)..."
                )
                self.mark_cancelling()
            else:
                print(f"\n{self.name}: Force quitting immediately.", file=sys.stderr)
                os._exit(130)

        prev_handler = signal.getsignal(signal.SIGINT)
        signal.signal(signal.SIGINT, _on_sigint)
        try:
            yield
        finally:
            signal.signal(signal.SIGINT, prev_handler)

    def run(
        self,
        worker: Callable[[App, SetupT | None], ResultT],
        setup: Callable[[App], SetupT] | None = None,
    ) -> ResultT | None:
        """Parse args, optionally prompt via dialog, check tools, run setup & worker, and close."""
        parsed = self.parser.parse_args(self.argv)
        if self._prompt_dests and (
            bool(getattr(parsed, "prompt", False)) or self.detect_option_alt_held()
        ):
            parsed = self.prompt_for_args(parsed)
            if self._prompt_cancelled:
                self.args = parsed
                self.close()
                return None
        self.args = parsed
        self._init_outputs()

        try:
            if not self._check_required_tools():
                return None

            try:
                setup_data: SetupT | None = setup(self) if setup is not None else None
            except Exception as exc:
                self.error(exc)
                self.finish("Setup failed", cancelled=True)
                if self.has_gui:
                    self.run_gui()
                raise

            with self.sigint_cancel_handler():
                if self.has_gui:
                    holder: list[ResultT] = []
                    # list will only have one value but avoids local-variable assignment issue in _worker
                    errors: list[BaseException] = []

                    def _worker() -> None:
                        try:
                            holder.append(worker(self, setup_data))
                        except BaseException as exc:
                            errors.append(exc)
                            self.error(exc)
                            self.finish("Failed", cancelled=True)

                    thread = threading.Thread(target=_worker, daemon=True)
                    thread.start()
                    self.run_gui()
                    thread.join()

                    if errors:
                        raise errors[0]
                    return holder[0] if holder else None

                return worker(self, setup_data)
        finally:
            self.close()

    def close(self) -> None:
        """Close any open file handles and mark the app as closed."""
        with self._io_lock:
            if self._file_handle is not None:
                self._file_handle.close()
                self._file_handle = None
        self._is_closed = True

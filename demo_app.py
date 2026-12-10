#!/usr/bin/env python3
"""demo_app.py — Interactive test and feature demonstration for app.py."""

from __future__ import annotations

import sys
import time
from pathlib import Path

# Workaround to make this script work from inside the util directory
if __name__ == "__main__":
    # Add the parent directory
    root_dir = str(Path(__file__).resolve().parent.parent)
    if root_dir not in sys.path:
        sys.path.insert(0, root_dir)
    # Tell Python this file belongs to the 'util' package
    __package__ = "util"

from common.app import App


def setup_demo(app: App) -> tuple[bool, float, str]:
    """Initialize demo task state and read demo-specific CLI flags."""
    assert app.args is not None
    app.set_task_name("Initializing demo...", total=None)
    delay = float(app.coerce_arg_bounds("delay", app.args.delay))
    return bool(app.args.issues), delay, str(app.args.profile)


def run_worker(app: App, options: tuple[bool, float, str] | None) -> str:
    """Simulate a multi-phase script running through App."""
    if options is None:
        options = (False, 0.35, "standard")
    simulate_issues, step_delay, profile = options
    app.debug(
        f"Running with profile={profile!r}, issues={simulate_issues}, delay={step_delay}"
    )

    # ------------------------------------------------------------------
    # Phase 1: Indeterminate progress (total=None)
    # ------------------------------------------------------------------
    app.info("Starting demo run...")
    if not app.progress("Scanning workspace for items..."):
        app.finish("Cancelled during scan", cancelled=True)
        return "Cancelled during scan"
    time.sleep(step_delay * 2)

    if not app.progress("Validating configuration..."):
        app.finish("Cancelled during validation", cancelled=True)
        return "Cancelled during validation"
    time.sleep(step_delay * 2)

    # ------------------------------------------------------------------
    # Phase 2: Switch to determinate mode via set_total()
    # ------------------------------------------------------------------
    initial_items = [
        "archive_01.tar.gz",
        "report_q4.pdf",
        "dataset_raw.csv",
        "photo_batch.zip",
        "backup_db.sql",
    ]
    app.set_total(len(initial_items), reset_completed=True)
    app.info(f"Discovered {len(initial_items)} items to process.")

    for idx, item in enumerate(initial_items, start=1):
        # Auto-increments `app.completed` when `completed` is omitted
        if not app.progress(f"Processing {item}"):
            app.finish("Cancelled by user", completed=idx - 1, cancelled=True)
            return "Cancelled by user"

        time.sleep(step_delay)

        if simulate_issues and idx == 2:
            app.warn(f"Slow response while reading {item}; retrying succeeded.")
        elif simulate_issues and idx == 4:
            app.error(f"Checksum mismatch on {item}; skipped.")
        else:
            app.created(f"processed_{item}")

    # ------------------------------------------------------------------
    # Phase 3: Dynamic total expansion (completed exceeds initial total)
    # ------------------------------------------------------------------
    app.info("Discovered bonus items during cleanup — expanding total automatically...")
    for bonus in (
        "extra_manifest.json",
        "summary_index.txt",
    ):
        if not app.progress(f"Processing {bonus}"):
            app.finish("Cancelled during bonus items", cancelled=True)
            return "Cancelled during bonus items"
        time.sleep(step_delay)
        app.created(f"processed_{bonus}")

    # ------------------------------------------------------------------
    # Phase 4: Update total to test right-aligned counters in console
    # ------------------------------------------------------------------
    app.set_total(3 if app.total is None else app.total + 3)
    for second_bonus in (
        "final_copy.txt",
        "final_final_copy.txt",
        "for_sure_final_copy.txt",
    ):
        if not app.progress(f"Processing {second_bonus}"):
            app.finish("Cancelled during second_bonus items", cancelled=True)
            return "Cancelled during second_bonus items"
        time.sleep(step_delay)
        app.created(f"processed_{second_bonus}")

    # ------------------------------------------------------------------
    # Phase 5: Switch back to indeterminate mode for finalization
    # ------------------------------------------------------------------
    app.set_task_name("Finalizing and cleaning up temporary files...", total=None)
    if not app.progress("Flushing logs and verifying outputs..."):
        app.finish("Cancelled during finalization", cancelled=True)
        return "Cancelled during finalization"
    time.sleep(step_delay * 2)

    final_msg = "All phases completed successfully!"
    app.finish(final_msg)
    return final_msg


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `App` instance for the feature demo."""
    app = App(
        name="App Feature Demo",
        description="Demonstrate and test app.py features.",
        argv=argv,
        prompt_args=("dry_run",),
    )

    demo_group = app.argument_group("Demo Options")
    app.add_argument(
        "--issues",
        group=demo_group,
        action="store_true",
        prompt=True,
        help="Emit a sample warning and error to test issue logging and confirm_close='issues'.",
    )
    app.add_argument(
        "--profile",
        group=demo_group,
        choices=("standard", "fast", "thorough"),
        default="standard",
        prompt=True,
        help="Demo execution profile (default: %(default)s).",
    )
    app.add_argument(
        "--delay",
        group=demo_group,
        type=float,
        default=0.35,
        min_val=0.0,
        max_val=10.0,
        prompt=True,
        help="Seconds per simulated step (default: %(default)s).",
    )
    return app


def main(argv: list[str] | None = None) -> int:
    """Run the demo app and print the final summary result."""
    app = build_app(argv)
    result = app.run(run_worker, setup=setup_demo)
    if result is not None:
        print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

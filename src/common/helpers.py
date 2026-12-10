import json
import re
import traceback
import unicodedata
from dataclasses import dataclass
from enum import Enum
from typing import Any

_NATURAL_TOKEN_RE = re.compile(r"(\d+)")


_NaturalToken = tuple[int, int | str]


class Status(Enum):
    SUCCESS = "success"
    ERROR = "error"
    SKIPPED = "skipped"
    UPDATED = "updated"
    UNCHANGED = "unchanged"
    DRY_RUN = "dry_run"

    def __bool__(self) -> bool:
        return bool(self is not Status.ERROR)


@dataclass(frozen=True)
class CommandResult:
    status: Status
    stdout: str = ""
    stderr: str = ""

    @property
    def ok(self) -> bool:
        return bool(self)

    def __bool__(self) -> bool:
        return bool(self.status is not Status.ERROR)


def natural_sort(path_str: str) -> tuple[list[_NaturalToken], str]:
    """Return a sort key for human-friendly ordering (e.g., test2.jpg before test10.jpg)."""
    parts: list[_NaturalToken] = [
        (0, int(token)) if token.isascii() and token.isdigit() else (1, token.lower())
        for token in _NATURAL_TOKEN_RE.split(path_str)
        if token
    ]
    return (parts, path_str.lower())


def not_empty(val: Any) -> bool:
    if val is None:
        return False
    if isinstance(val, (list, tuple, set, dict)):
        return len(val) > 0
    return str(val).strip() != ""


def format_log_arg(arg: Any) -> str:
    if isinstance(arg, BaseException):
        return "".join(
            traceback.format_exception(type(arg), arg, arg.__traceback__)
        ).rstrip()
    if isinstance(arg, (str, int, float, bool, type(None))):
        return str(arg)
    try:
        return json.dumps(arg, indent=2)
    except TypeError:
        return json.dumps(arg, indent=2, default=str)


def normalize_value(val: Any) -> Any:
    """Normalize metadata values (lists, floats, strings) for comparison."""
    if val is None:
        return ""
    if isinstance(val, (list, tuple)):
        items = sorted(
            unicodedata.normalize("NFC", str(item)).strip()
            for item in val
            if str(item).strip()
        )
        return ", ".join(items)
    if isinstance(val, dict):
        return json.dumps(val, sort_keys=True)
    if isinstance(val, float):
        return round(val, 6)
    return unicodedata.normalize("NFC", str(val)).strip()

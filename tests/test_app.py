import io
from pathlib import Path
from unittest.mock import patch

import pytest

from common.app import App, NumericBounds
from common.helpers import Status


def test_numeric_bounds_validation_and_coercion() -> None:
    app = App("demo", "Demo app", argv=["--console"])
    app.add_argument(
        "-q",
        "--quality",
        type=int,
        default=80,
        min_val=1,
        max_val=100,
        as_int=True,
        prompt=True,
    )

    action = app.find_action("quality")
    assert action is not None
    assert app.get_arg_bounds(action) == NumericBounds(
        min_val=1, max_val=100, as_int=True
    )
    assert "quality" in app.prompt_args

    assert app.coerce_arg_bounds("quality", "50") == 50
    with pytest.raises(ValueError, match=">= 1"):
        app.coerce_arg_bounds("quality", 0)
    with pytest.raises(ValueError, match="<= 100"):
        app.coerce_arg_bounds("quality", 101)
    with pytest.raises(TypeError, match="boolean"):
        app.coerce_arg_bounds("quality", True)


def test_scan_for_files_filters_and_sorts_naturally(tmp_path: Path) -> None:
    (tmp_path / "b10.jpg").write_text("x", encoding="utf-8")
    (tmp_path / "b2.jpg").write_text("x", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
    (tmp_path / ".hidden.jpg").write_text("x", encoding="utf-8")

    excluded_dir = tmp_path / "#recycle"
    excluded_dir.mkdir()
    (excluded_dir / "old.jpg").write_text("x", encoding="utf-8")

    nested_dir = tmp_path / "sub"
    nested_dir.mkdir()
    (nested_dir / "b1.jpg").write_text("x", encoding="utf-8")

    buf = io.StringIO()
    app = App("scanner", "Scanner", argv=["--console"], console_stream=buf)

    non_recursive = app.scan_for_files(
        [tmp_path],
        recursive=False,
        allowed_extensions=[".jpg"],
        if_unsupported="ignore",
    )
    assert [p.name for p in non_recursive] == ["b2.jpg", "b10.jpg"]

    recursive = app.scan_for_files(
        [tmp_path],
        recursive=True,
        allowed_extensions=["jpg"],
        if_unsupported="ignore",
    )
    assert [p.relative_to(tmp_path).as_posix() for p in recursive] == [
        "b2.jpg",
        "b10.jpg",
        "sub/b1.jpg",
    ]
    app.close()


def test_run_cmd_and_dry_run(tmp_path: Path) -> None:
    log_path = tmp_path / "run.log"
    buf = io.StringIO()
    app = App(
        "runner",
        "Runner",
        argv=["--console", "--dry-run", "--log-file", str(log_path)],
        console_stream=buf,
    )

    def worker(current_app: App, _setup: None) -> str:
        skipped = current_app.run_cmd(
            ["echo", "should-not-run"],
            capture_output=True,
            skip_if_dry_run=True,
        )
        assert skipped.status == Status.DRY_RUN

        executed = current_app.run_cmd(
            ["python3", "-c", "print('hello')"],
            capture_output=True,
            skip_if_dry_run=False,
        )
        assert executed.status == Status.SUCCESS
        assert executed.stdout == "hello"

        current_app.info("finished step")
        current_app.finish("All done")
        return "ok"

    result = app.run(worker)
    assert result == "ok"
    assert app.is_closed is True
    log_contents = log_path.read_text(encoding="utf-8")
    assert "[DRY-RUN] finished step" in log_contents
    assert "[DRY-RUN] All done" in log_contents


def test_missing_required_tool_exits_early() -> None:
    buf = io.StringIO()
    app = App(
        "toolcheck",
        "Tool checker",
        argv=["--console"],
        required_tools=["definitely_not_a_real_binary_xyz_123"],
        console_stream=buf,
    )

    with patch("common.app.shutil.which", return_value=None):
        result = app.run(lambda _app, _setup: "never-reached")

    assert result is None
    assert "Missing required tool" in buf.getvalue()
    assert app.is_closed is True

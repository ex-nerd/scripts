#!/usr/bin/env python3
"""
make_heic — Convert supported image files to HEIC using macOS `sips`
and pass existing HEIC files through without re-encoding.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal, assert_never, cast, get_args

from common.app import App

DEFAULT_QUALITY = 85

SupportedExt = Literal[
    ".dng",
    ".heic",
    ".jpeg",
    ".jpg",
    ".jxl",
    ".png",
    ".psd",
    ".tif",
    ".tiff",
    ".webp",
]


def _render_heic(app: App, src: Path, dst: Path, quality: int) -> bool:
    """Convert `src` into an HEIC file at `dst` via `sips`."""
    cmd = [
        "sips",
        "-s",
        "format",
        "heic",
        "-s",
        "formatOptions",
        str(quality),
        str(src),
        "--out",
        str(dst),
    ]
    if not app.run_cmd(cmd):
        dst.unlink(missing_ok=True)
        app.error(f"Failed to convert: {src}")
        return False
    return True


def setup_job(app: App) -> tuple[int, list[Path]]:
    """Validate options and collect input files."""
    assert app.args is not None

    try:
        quality = int(app.coerce_arg_bounds("quality", app.args.quality))
    except ValueError as exc:
        app.parser.error(str(exc))
        raise SystemExit(2) from exc

    app.set_task_name("Collecting input files...", total=None)
    app.progress("Scanning input paths...")
    files = app.scan_for_files(
        recursive=bool(app.args.recursive),
        allowed_extensions=set(get_args(SupportedExt)),
    )
    return quality, files


def process_files(app: App, job: tuple[int, list[Path]] | None) -> list[Path]:
    """Pass through HEIC files and convert supported formats via `sips`."""
    if job is None:
        return []

    quality, sorted_files = job
    out_files: list[Path] = []
    total = len(sorted_files)

    app.set_task_name("Preparing HEIC files", total=total)
    app.set_total(total, reset_completed=True)

    if total == 0:
        app.info("No matching files found.")
        app.finish("No matching files")
        return out_files

    cancelled = False

    for idx, src in enumerate(sorted_files):
        if not app.progress(src.name, completed=idx):
            cancelled = True
            app.warn("Cancelled by user.")
            break

        ext: SupportedExt = cast(SupportedExt, src.suffix.lower())

        match ext:
            case ".heic":
                out_files.append(src)
            case (
                ".dng"
                | ".jpeg"
                | ".jpg"
                | ".jxl"
                | ".png"
                | ".psd"
                | ".tif"
                | ".tiff"
                | ".webp"
            ):
                dst = src.with_suffix(".heic")
                if _render_heic(app, src, dst, quality):
                    out_files.append(dst)
                    app.created(dst.name)
            case _ as unreachable:
                assert_never(unreachable)

    if not cancelled and app.cancel_event.is_set():
        cancelled = True
        app.warn("Cancelled by user.")

    if cancelled:
        app.finish("Cancelled", cancelled=True)
    else:
        app.finish("Done", completed=total)

    return out_files


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `make_heic` App instance."""
    app = App(
        "make_heic",
        "Convert images to HEIC via sips.",
        argv=argv if argv is not None else sys.argv[1:],
        required_tools=("sips",),
    )

    opts = app.argument_group("HEIC Options")
    app.add_argument(
        "-r",
        "--recursive",
        group=opts,
        action="store_true",
        default=False,
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "-q",
        "--quality",
        group=opts,
        type=int,
        default=DEFAULT_QUALITY,
        min_val=1,
        max_val=100,
        as_int=True,
        prompt=True,
        help=f"HEIC format quality 1-100 (default: {DEFAULT_QUALITY})",
    )
    return app


def main(argv: list[str] | None = None) -> int:
    """Run the app and print resulting file paths to stdout."""
    app = build_app(argv)
    results = app.run(process_files, setup=setup_job)
    if results is None:
        return 1

    for path in results:
        print(path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

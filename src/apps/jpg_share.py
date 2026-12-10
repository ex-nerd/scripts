#!/usr/bin/env python3
"""
make_share_jpg — Create stripped, web-friendly JPEG copies bounded to a max
square dimension and optimized with ImageOptim.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal, assert_never, cast, get_args

from common.app import App

DEFAULT_MAX_DIM = 2048
DEFAULT_QUALITY = 85

SupportedExt = Literal[
    ".jpg",
    ".jpeg",
    ".heic",
    ".webp",
    ".png",
    ".psd",
    ".tif",
    ".tiff",
    ".jxl",
]


def _output_path_for(src: Path, ext: SupportedExt) -> Path:
    """Compute destination .jpg path, avoiding overwriting existing JPEGs."""
    if ext in {".jpg", ".jpeg"}:
        return src.with_name(f"{src.stem}-share.jpg")
    return src.with_suffix(".jpg")


def _render_stripped_jpg(
    app: App, src: Path, dst: Path, max_dim: int, quality: int
) -> bool:
    """Convert/resize `src` into a metadata-stripped JPEG at `dst` via ImageMagick."""
    cmd = [
        "magick",
        str(src),
        "-resize",
        f"{max_dim}x{max_dim}>",
        "-strip",
        "-quality",
        str(quality),
        str(dst),
    ]
    if not app.run_cmd(cmd):
        dst.unlink(missing_ok=True)
        app.error(f"Failed to convert: {src}")
        return False
    return True


def setup_job(app: App) -> tuple[int, int, list[Path]]:
    """Validate options, verify ImageOptim.app, and collect input files."""
    assert app.args is not None

    try:
        max_dim = int(app.coerce_arg_bounds("bound", app.args.bound))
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
    return max_dim, quality, files


def process_files(app: App, job: tuple[int, int, list[Path]] | None) -> list[Path]:
    """Create stripped JPEGs and run batch ImageOptim on generated files."""
    if job is None:
        return []

    max_dim, quality, sorted_files = job
    out_files: list[Path] = []
    total = len(sorted_files)

    app.set_task_name("Preparing share JPEGs", total=total)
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
        dst = _output_path_for(src, ext)

        match ext:
            case (
                ".jpg"
                | ".jpeg"
                | ".heic"
                | ".webp"
                | ".png"
                | ".psd"
                | ".tif"
                | ".tiff"
                | ".jxl"
            ):
                if _render_stripped_jpg(app, src, dst, max_dim, quality):
                    out_files.append(dst)
                    app.created(dst.name)
            case _ as unreachable:
                assert_never(unreachable)

    if not cancelled and app.cancel_event.is_set():
        cancelled = True
        app.warn("Cancelled by user.")

    if not cancelled and out_files:
        app.set_task_name("Optimizing with ImageOptim...", total=None)
        app.progress(f"Running ImageOptim on {len(out_files)} file(s)...")
        if not app.run_cmd(["imageoptim", *(str(p) for p in out_files)]):
            app.error("ImageOptim failed while optimizing output files.")
            app.finish("ImageOptim failed", cancelled=True)
            return out_files

    if cancelled:
        app.finish("Cancelled", cancelled=True)
    else:
        app.finish("Done", completed=total)

    return out_files


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `make_share_jpg` App instance."""
    app = App(
        "make_share_jpg",
        "Create small, metadata-stripped JPEGs for sharing online.",
        argv=argv if argv is not None else sys.argv[1:],
        required_tools=("imageoptim", "magick"),
    )

    opts = app.argument_group("Share JPEG Options")
    app.add_argument(
        "-r",
        "--recursive",
        group=opts,
        action="store_true",
        default=False,
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "-b",
        "--bound",
        group=opts,
        type=int,
        default=DEFAULT_MAX_DIM,
        min_val=1,
        as_int=True,
        prompt=True,
        help=f"Max width/height in pixels without upscaling (default: {DEFAULT_MAX_DIM})",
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
        help=f"JPEG quality 1-100 (default: {DEFAULT_QUALITY})",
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

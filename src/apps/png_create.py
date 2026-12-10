#!/usr/bin/env python3
"""
make_png — Convert supported image files to PNG using ImageMagick (`magick`)
or macOS `sips`, and pass existing PNG files through without re-encoding.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Literal, assert_never, cast, get_args

from common.app import App

DEFAULT_ENGINE = "magick"
DEFAULT_COMPRESSION = 9

Engine = Literal["magick", "sips"]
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


def _render_png_magick(
    app: App,
    src: Path,
    dst: Path,
    compression: int,
    strip_metadata: bool,
) -> bool:
    """Convert `src` into a PNG file at `dst` via ImageMagick `magick`."""
    cmd = ["magick", str(src)]
    if strip_metadata:
        cmd.append("-strip")
    cmd.extend(["-define", f"png:compression-level={compression}", str(dst)])

    if not app.run_cmd(cmd):
        dst.unlink(missing_ok=True)
        app.error(f"Failed to convert: {src}")
        return False
    return True


def _render_png_sips(app: App, src: Path, dst: Path) -> bool:
    """Convert `src` into a PNG file at `dst` via macOS `sips`."""
    cmd = [
        "sips",
        "-s",
        "format",
        "png",
        str(src),
        "--out",
        str(dst),
    ]
    if not app.run_cmd(cmd):
        dst.unlink(missing_ok=True)
        app.error(f"Failed to convert: {src}")
        return False
    return True


def setup_job(app: App) -> tuple[Engine, int, bool, list[Path]]:
    """Validate options, verify the selected tool, and collect input files."""
    assert app.args is not None

    engine = cast(Engine, str(app.args.engine).lower())
    if engine not in {"magick", "sips"}:
        app.parser.error(f"Unsupported engine: {app.args.engine}")
        raise SystemExit(2)

    try:
        compression = int(app.coerce_arg_bounds("compression", app.args.compression))
    except ValueError as exc:
        app.parser.error(str(exc))
        raise SystemExit(2) from exc

    if shutil.which(engine) is None:
        app.error(f"Required tool not found in PATH: {engine}")
        raise SystemExit(1)

    strip_metadata = bool(app.args.strip)

    app.set_task_name("Collecting input files...", total=None)
    app.progress("Scanning input paths...")
    files = app.scan_for_files(
        recursive=bool(app.args.recursive),
        allowed_extensions=set(get_args(SupportedExt)),
    )
    return engine, compression, strip_metadata, files


def process_files(
    app: App,
    job: tuple[Engine, int, bool, list[Path]] | None,
) -> list[Path]:
    """Pass through PNG files and convert supported formats via the chosen engine."""
    if job is None:
        return []

    engine, compression, strip_metadata, sorted_files = job
    out_files: list[Path] = []
    total = len(sorted_files)

    app.set_task_name("Preparing PNG files", total=total)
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
            case ".png":
                out_files.append(src)
            case (
                ".dng"
                | ".heic"
                | ".jpeg"
                | ".jpg"
                | ".jxl"
                | ".psd"
                | ".tif"
                | ".tiff"
                | ".webp"
            ):
                dst = src.with_suffix(".png")
                ok = (
                    _render_png_magick(app, src, dst, compression, strip_metadata)
                    if engine == "magick"
                    else _render_png_sips(app, src, dst)
                )
                if ok:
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
    """Create and configure the `make_png` App instance."""
    app = App(
        "make_png",
        "Convert images to PNG via ImageMagick (default) or sips.",
        argv=argv if argv is not None else sys.argv[1:],
    )

    opts = app.argument_group("PNG Options")
    app.add_argument(
        "-r",
        "--recursive",
        group=opts,
        action="store_true",
        default=False,
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "-e",
        "--engine",
        group=opts,
        choices=("magick", "sips"),
        default=DEFAULT_ENGINE,
        prompt=True,
        help=f"Conversion backend to use: magick or sips (default: {DEFAULT_ENGINE})",
    )
    app.add_argument(
        "-c",
        "--compression",
        group=opts,
        type=int,
        default=DEFAULT_COMPRESSION,
        min_val=0,
        max_val=9,
        as_int=True,
        prompt=True,
        help=f"PNG zlib compression level 0-9 for magick (default: {DEFAULT_COMPRESSION})",
    )
    app.add_argument(
        "--strip",
        group=opts,
        action="store_true",
        default=False,
        prompt=True,
        help="Strip EXIF/XMP/ICC metadata when converting with magick",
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

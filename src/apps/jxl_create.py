#!/usr/bin/env python3
"""
make_jxl — Convert image files to JPEG XL (.jxl) from Terminal or macOS Automator.

Format handling strategy:
  - .jxl              Passed through unchanged.
  - .jpg / .jpeg      Bit-exact lossless JPEG bitstream transcode (--lossless_jpeg=1),
                      skipping greyscale JPEGs to preserve Quick Look rendering.
  - .png              Encoded directly via cjxl, skipping greyscale PNGs to preserve
                      Quick Look rendering.
  - .tif / .tiff      Encoded directly via cjxl first; falls back to ImageMagick frame 0
                      (for Photoshop layered TIFFs) or -layers merge (for generic multi-layer TIFFs).
  - .psd              Extracts Photoshop's pre-composited master layer (frame 0) via ImageMagick
                      into a zero-compression PNG (preserving 16-bit depth), then encodes via
                      cjxl and copies metadata.
  - .webp             Decoded via ImageMagick into a zero-compression PNG (preserving 16-bit
                      depth), then encoded via cjxl.
  - .heic / .dng      Decoded via macOS sips into a PNG intermediate, then encoded via cjxl.

Usage:
  CLI:       make_jxl [-r|--recursive] [-g|--gui | -C|--console] [--confirm-close {never,always,issues}] [--lossless] [-d DISTANCE] [-e EFFORT] path1 [path2 ...]
  Automator: Run Shell Script (/bin/zsh, Pass input: as arguments) -> "$HOME/bin/make_jxl" "$@"
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from typing import Literal, assert_never, cast, get_args

from common.app import App
from common.helpers import CommandResult, Status
from common.images import (
    Exif,
    decode_to_png,
    is_greyscale_image,
)

# ============================================================================
# Configuration & Constants
# ============================================================================

DEFAULT_DISTANCE = (
    "0.6"  # Butteraugli distance for non-JPEGs (0 = lossless, 0.5 = visually lossless)
)
DEFAULT_EFFORT = (
    "7"  # Encoder effort 1-9 (7 = fast/balanced default, 8 = slower, 9 = max)
)
LOSSLESS_MIN_EFFORT = 8  # Minimum effort used when --lossless is specified

SupportedExt = Literal[
    ".jxl",
    ".jpg",
    ".jpeg",
    ".png",
    ".tif",
    ".tiff",
    ".psd",
    ".webp",
    ".heic",
    ".dng",
]

# ============================================================================
# Image Inspection, Decoding & Encoding
# ============================================================================


def encode_jxl(
    app: App,
    src: Path,
    dst: Path,
    meta_src: Path,
    distance: str,
    effort: str,
    log_errors: bool = True,
) -> CommandResult:
    """Encode a raster image to .jxl using cjxl and transfer original metadata via ExifTool."""
    cmd = [
        "cjxl",
        "-d",
        distance,
        "-e",
        effort,
        "--compress_boxes=0",
        str(src),
        str(dst),
    ]
    encode_result = app.run_cmd(cmd, log_errors=log_errors, skip_if_dry_run=True)
    if not encode_result.ok:
        app.error(f"Failed to encode: {meta_src}")
        dst.unlink(missing_ok=True)
        return encode_result

    return Exif.copy(app, meta_src, dst)


def encode_via_intermediate(
    app: App,
    src: Path,
    dst: Path,
    tmp_dir: Path,
    idx: int,
    distance: str,
    effort: str,
    context_label: str = "image",
) -> CommandResult:
    """Decode src to a temporary PNG, encode to dst, and always remove the intermediate."""
    if app.dry_run:
        return CommandResult(Status.DRY_RUN)
    intermediate = decode_to_png(app, src, tmp_dir, idx)
    if intermediate is None:
        app.error(f"Failed to decode {context_label}: {src}")
        return CommandResult(Status.ERROR)

    try:
        return encode_jxl(
            app,
            intermediate,
            dst,
            src,
            distance,
            effort,
        )
    finally:
        intermediate.unlink(missing_ok=True)


def delete_original(app: App, src: Path) -> None:
    if app.args and app.args.delete:
        app.trash(src)


def validate_and_normalize_options(app: App) -> tuple[str, str]:
    """Validate distance/effort options against parser bounds and resolve effective values."""
    assert app.args is not None

    try:
        distance_val = float(app.coerce_arg_bounds("distance", app.args.distance))
    except ValueError as exc:
        app.parser.error(str(exc))
        raise SystemExit(2) from exc

    try:
        effort_val = int(app.coerce_arg_bounds("effort", app.args.effort))
    except ValueError as exc:
        app.parser.error(str(exc))
        raise SystemExit(2) from exc

    if app.args.lossless:
        distance_val = 0.0
        effort_val = max(effort_val, LOSSLESS_MIN_EFFORT)

    distance = "0" if distance_val == 0.0 else str(distance_val)
    effort = str(effort_val)
    return distance, effort


# ============================================================================
# Main Worker Logic
# ============================================================================


def setup_job(app: App) -> tuple[str, str, list[Path]]:
    """Validate CLI options and collect supported input files before starting worker."""
    assert app.args is not None
    distance, effort = validate_and_normalize_options(app)

    app.set_task_name("Collecting input files...", total=None)
    app.progress("Scanning input paths...")
    files = app.scan_for_files(
        recursive=bool(app.args.recursive),
        allowed_extensions=set(get_args(SupportedExt)),
    )
    return distance, effort, files


def process_files(app: App, job: tuple[str, str, list[Path]] | None) -> list[Path]:
    """Encode input files to .jxl and report progress/logs through `app`."""
    if job is None:
        return []
    distance, effort, sorted_files = job
    out_files: list[Path] = []
    total = len(sorted_files)
    app.set_task_name("Encoding JPEG XL", total=total)
    app.set_total(total, reset_completed=True)

    if total == 0:
        app.info("No matching files found.")
        app.finish("No matching files")
        return out_files

    cancelled = False

    with tempfile.TemporaryDirectory(prefix="make_jxl_") as tmp_str:
        tmp_dir = Path(tmp_str)

        for idx, src in enumerate(sorted_files):
            if not app.progress(src.name, completed=idx):
                cancelled = True
                app.warn("Cancelled by user.")
                break

            # Safe to cast because scan_for_files filtered to SupportedExt
            ext: SupportedExt = cast(SupportedExt, src.suffix.lower())
            dst = src.with_suffix(".jxl")

            # Quick Look renders greyscale JXL previews as all-black.
            if ext in {".jpg", ".jpeg", ".png"} and is_greyscale_image(src):
                app.warn(
                    f"Skipping greyscale {ext.lstrip('.').upper()}: {src} "
                    "(Quick Look compatibility)"
                )
                continue

            match ext:
                case ".jxl":
                    # Keep track of this file but don't count it as "created" nor should we delete it.
                    out_files.append(src)

                case ".jpg" | ".jpeg":
                    cmd = [
                        "cjxl",
                        "--lossless_jpeg=1",
                        "-e",
                        effort,
                        "--compress_boxes=0",
                        str(src),
                        str(dst),
                    ]
                    if not app.run_cmd(cmd, skip_if_dry_run=True):
                        dst.unlink(missing_ok=True)
                        app.error(f"Failed to transcode: {src}")
                        continue
                    out_files.append(dst)
                    app.created(dst.name)
                    delete_original(app, src)

                case ".png":
                    if encode_jxl(
                        app,
                        src,
                        dst,
                        src,
                        distance,
                        effort,
                    ):
                        out_files.append(dst)
                        app.created(dst.name)
                        delete_original(app, src)

                case ".tif" | ".tiff":
                    if encode_jxl(
                        app, src, dst, src, distance, effort, log_errors=False
                    ):
                        out_files.append(dst)
                        app.created(dst.name)
                        delete_original(app, src)
                        continue

                    if encode_via_intermediate(
                        app,
                        src,
                        dst,
                        tmp_dir,
                        idx,
                        distance,
                        effort,
                        context_label="TIFF",
                    ):
                        out_files.append(dst)
                        app.created(dst.name)
                        delete_original(app, src)

                case ".psd" | ".webp" | ".heic" | ".dng":
                    if encode_via_intermediate(
                        app,
                        src,
                        dst,
                        tmp_dir,
                        idx,
                        distance,
                        effort,
                    ):
                        out_files.append(dst)
                        app.created(dst.name)
                        delete_original(app, src)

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


# ============================================================================
# Entrypoint
# ============================================================================


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `make_jxl` App and its CLI argument parser."""
    app = App(
        name="make_jxl",
        description="Convert images to JPEG XL.",
        argv=argv if argv is not None else sys.argv[1:],
        required_tools=("cjxl", "exiftool", "magick", "sips"),
    )

    app.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        default=False,
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "--delete",
        action="store_true",
        default=False,
        prompt=True,
        help="Delete original files after successful conversion",
    )

    enc_group = app.argument_group("Encoding Options")
    app.add_argument(
        "--lossless",
        group=enc_group,
        action="store_true",
        prompt=True,
        help=(
            f"Enable mathematically lossless encoding (-d 0) and bump effort "
            f"to at least {LOSSLESS_MIN_EFFORT}"
        ),
    )
    app.add_argument(
        "-d",
        "--distance",
        group=enc_group,
        default=DEFAULT_DISTANCE,
        min_val=0.0,
        max_val=25.0,
        as_int=False,
        prompt=True,
        help=f"Butteraugli distance >= 0 (default: {DEFAULT_DISTANCE})",
    )
    app.add_argument(
        "-e",
        "--effort",
        group=enc_group,
        default=DEFAULT_EFFORT,
        min_val=1,
        max_val=9,
        as_int=True,
        prompt=True,
        help=f"Encoder effort 1-9 (default: {DEFAULT_EFFORT})",
    )
    return app


def main(argv: list[str] | None = None) -> int:
    """Run the `make_jxl` app and print resulting .jxl paths to stdout."""
    app = build_app(argv)
    results = app.run(process_files, setup=setup_job)
    if results is None:
        return 1

    for path in results:
        print(path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

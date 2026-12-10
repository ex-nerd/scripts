#!/usr/bin/env python3
"""xmp-create — Create clean XMP sidecars with geolocation backfill and timezone calculation."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal, get_args

from common.app import App
from common.images import (
    Exif,
    Sidecar,
)

SupportedExt = Literal[
    ".heic",
    ".jpeg",
    ".jpg",
    ".jxl",
    ".png",
    ".psd",
    ".tif",
    ".tiff",
]


def evaluate_and_create_sidecar(app: App, image_path: Path) -> str:
    """Evaluate a single image file and create (or preview in dry-run) an XMP sidecar."""
    assert app.args is not None
    force = bool(app.args.force)

    sidecar = Sidecar.for_image(image_path)
    meta = Exif.read_dict(app, image_path)
    if meta is None:
        return "error"

    plan = Sidecar.evaluate_creation_criteria(app, meta)

    if not plan.should_create:
        app.debug(f"No matching criteria found for {image_path.name}")
        return "skipped"

    if sidecar.exists and not force:
        app.debug(
            f"Sidecar already exists (use --force to overwrite): {sidecar.path.name}"
        )
        return "skipped"

    if app.dry_run:
        # Leaving this in for now but I think much of this section is now redundant now that Exif.copy and even info/debug statements are aware of dry-run mode
        action_label = "Would overwrite" if sidecar.exists else "Would create"
        Exif.copy(app, src=image_path, dst=sidecar.path, overrides=plan.overrides)
        app.info(f"{action_label} sidecar: {sidecar.path.name}")
        app.debug(f"Overrides: {plan.overrides}")
        return "would_create"

    action_verb = "Overwriting" if sidecar.exists else "Creating"
    app.info(f"{action_verb} sidecar: {sidecar.path.name}")

    if not Exif.copy(app, src=image_path, dst=sidecar.path, overrides=plan.overrides):
        app.error(f"Failed to create sidecar for {image_path.name}")
        return "error"

    app.created(sidecar.path.name)
    return "created"


# ============================================================================
# Main Worker Logic
# ============================================================================


def setup_job(app: App) -> list[Path]:
    """Scan input paths for supported image files."""
    assert app.args is not None

    app.set_task_name("Collecting input files...", total=None)
    app.progress("Scanning input paths...")
    return app.scan_for_files(
        recursive=bool(app.args.recursive),
        allowed_extensions=set(get_args(SupportedExt)),
    )


def process_files(app: App, sorted_files: list[Path] | None) -> dict[str, int]:
    """Evaluate scanned files and create/preview XMP sidecars through `app`."""
    if sorted_files is None:
        return {}

    total = len(sorted_files)
    app.set_task_name("Creating XMP sidecars", total=total)
    app.set_total(total, reset_completed=True)

    counts = {
        "scanned": total,
        "created": 0,
        "would_create": 0,
        "skipped": 0,
        "error": 0,
    }

    if total == 0:
        app.info("No matching files found.")
        app.finish("No matching files")
        return counts

    cancelled = False

    for idx, src in enumerate(sorted_files):
        if not app.progress(src.name, completed=idx):
            cancelled = True
            app.warn("Cancelled by user.")
            break

        outcome = evaluate_and_create_sidecar(app, src)
        if outcome in counts:
            counts[outcome] += 1

    if not cancelled and app.cancel_event.is_set():
        cancelled = True
        app.warn("Cancelled by user.")

    if cancelled:
        app.finish("Cancelled", cancelled=True)
    else:
        app.finish("Done", completed=total)

    app.info(
        f"Summary — scanned: {counts['scanned']}, "
        f"{'would create: ' + str(counts['would_create']) if app.dry_run else 'created: ' + str(counts['created'])}, "
        f"skipped: {counts['skipped']}, errors: {counts['error']}"
    )
    return counts


# ============================================================================
# Entrypoint
# ============================================================================


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `xmp-create` App and CLI parser."""
    app = App(
        name="xmp-create",
        description=(
            "Scan directories or image files to create clean XMP sidecars with "
            "geolocation backfilling and timezone calculation."
        ),
        argv=argv if argv is not None else sys.argv[1:],
        required_tools=("exiftool",),
    )
    xmp_group = app.argument_group("Sidecar Options")
    app.add_argument(
        "-r",
        "--recursive",
        group=xmp_group,
        action="store_true",
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "--force",
        group=xmp_group,
        action="store_true",
        prompt=True,
        help="Overwrite existing XMP sidecar files if they already exist.",
    )
    return app


def main(argv: list[str] | None = None) -> int:
    """Run `xmp-create` and return exit code."""
    app = build_app(argv)
    result = app.run(process_files, setup=setup_job)
    return 0 if result is not None else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

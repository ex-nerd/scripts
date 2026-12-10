#!/usr/bin/env python3
"""Set EXIF/XMP timezone offsets on images from GPS geolocation or a fallback zone."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, Literal, get_args

from common.app import App
from common.helpers import CommandResult, Status, not_empty
from common.images import (
    Exif,
    calculate_offset_from_timezone,
    find_meta_value,
    has_gps_coords,
    parse_datetime_string,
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

KNOWN_TIMEZONES: tuple[str, ...] = (
    "",
    "America/Los_Angeles",
    "America/Denver",
    "America/Chicago",
    "America/New_York",
    "PST",
    "PDT",
    "MST",
    "MDT",
    "CST",
    "CDT",
    "EST",
    "EDT",
)

_ZONE_ALIASES: dict[str, str] = {
    "PST": "America/Los_Angeles",
    "PDT": "America/Los_Angeles",
    "MST": "America/Denver",
    "MDT": "America/Denver",
    "CST": "America/Chicago",
    "CDT": "America/Chicago",
    "EST": "America/New_York",
    "EDT": "America/New_York",
}

_DATE_TAGS: tuple[str, ...] = (
    "DateTimeOriginal",
    "SubSecDateTimeOriginal",
    # "CreateDate",
    # "DateTimeDigitized",
)

_OFFSET_TAGS: tuple[str, ...] = (
    "OffsetTimeOriginal",
    # "OffsetTimeDigitized",
    # "OffsetTime",
)


def _normalize_zone_input(zone_arg: str) -> str:
    """Resolve optional CLI zone aliases to an IANA timezone name."""
    cleaned = zone_arg.strip()
    if not cleaned:
        return ""
    return _ZONE_ALIASES.get(cleaned.upper(), cleaned)


def _extract_existing_offset(meta: dict[str, Any]) -> str:
    """Return an existing timezone offset string if present on any offset or date tag."""
    for tag in _OFFSET_TAGS:
        val = find_meta_value(meta, tag)
        if not_empty(val):
            _, _, tz = parse_datetime_string(val)
            raw = str(val).strip()
            if tz:
                return tz
            if re.match(r"^[+-]\d{2}:\d{2}$", raw):
                return raw

    for tag in _DATE_TAGS:
        val = find_meta_value(meta, tag)
        if not_empty(val):
            _, _, tz = parse_datetime_string(val)
            if tz:
                return tz

    return ""


def _extract_base_datetime(meta: dict[str, Any]) -> str:
    """Return YYYY:MM:DD HH:MM:SS from the best available capture timestamp."""
    for tag in _DATE_TAGS:
        val = find_meta_value(meta, tag)
        if not_empty(val):
            base_dt, _, _ = parse_datetime_string(val)
            if base_dt:
                if len(base_dt) == 10:
                    return f"{base_dt} 00:00:00"
                return base_dt
    return ""


def _resolve_target_offset(
    app: App,
    meta: dict[str, Any],
    fallback_zone: str,
    *,
    force: bool,
) -> tuple[str | None, str]:
    """Determine (offset_str_or_None, reason_or_skip_msg) for an image."""
    base_dt = _extract_base_datetime(meta)
    if not base_dt:
        return None, "no capture date/time found"

    has_gps = has_gps_coords(meta)
    geo_tz = find_meta_value(meta, "GeolocationTimeZone")

    if has_gps and not_empty(geo_tz):
        offset = calculate_offset_from_timezone(app, str(geo_tz), base_dt)
        if offset:
            return offset, f"GPS ({geo_tz})"
        return None, f"failed to calculate offset from GPS zone '{geo_tz}'"

    existing_offset = _extract_existing_offset(meta)
    if existing_offset and not force:
        return None, f"already has offset {existing_offset} (use --force to overwrite)"

    resolved_zone = _normalize_zone_input(fallback_zone)
    if not resolved_zone:
        return None, "no GPS timezone and no --zone fallback specified"

    offset = calculate_offset_from_timezone(app, resolved_zone, base_dt)
    if not offset:
        return None, f"failed to calculate offset for zone '{resolved_zone}'"

    source_label = (
        f"zone '{fallback_zone}' -> '{resolved_zone}'"
        if resolved_zone != fallback_zone.strip()
        else f"zone '{resolved_zone}'"
    )
    return offset, source_label


def apply_timezone_to_file(
    app: App,
    image_path: Path,
    fallback_zone: str,
    *,
    force: bool,
) -> Status:
    """Set timezone offset tags on `image_path` without modifying local time."""
    meta = Exif.read_dict(app, image_path, use_geolocation=True)
    if meta is None:
        return Status.ERROR

    offset, detail = _resolve_target_offset(app, meta, fallback_zone, force=force)
    if offset is None:
        app.debug(f"Skipping {image_path.name}: {detail}")
        return Status.SKIPPED

    overrides = dict.fromkeys(_OFFSET_TAGS, offset)
    cmd = ["exiftool", "-overwrite_original", "-m"]
    cmd.extend(f"-{tag}={val}" for tag, val in overrides.items())
    cmd.append(str(image_path))

    result: CommandResult = app.run_cmd(cmd, capture_output=True, skip_if_dry_run=True)
    if not result.ok:
        app.error(f"Failed to set timezone offset on {image_path.name}")
        return Status.ERROR

    if app.dry_run or result.status is Status.DRY_RUN:
        app.info(f"Would set offset {offset} ({detail}) on {image_path.name}")
        return Status.DRY_RUN

    for line in result.stdout.splitlines():
        match = re.search(r"\b(\d+)\s+.*files?\s+updated\b", line, re.IGNORECASE)
        if match and int(match.group(1)) > 0:
            app.info(f"Set offset {offset} ({detail}) on {image_path.name}")
            return Status.UPDATED

    app.debug(f"Offset {offset} already applied on {image_path.name}")
    return Status.UNCHANGED


def setup_job(app: App) -> list[Path]:
    """Scan inputs for supported image files."""
    assert app.args is not None
    app.set_task_name("Collecting image files...", total=None)
    app.progress("Scanning input paths...")
    return app.scan_for_files(
        recursive=bool(app.args.recursive),
        allowed_extensions=set(get_args(SupportedExt)),
    )


def process_files(app: App, files: list[Path] | None) -> dict[str, int] | None:
    """Process scanned image files and update timezone offsets."""
    if files is None:
        return None

    assert app.args is not None
    fallback_zone = str(getattr(app.args, "zone", "") or "")
    force = bool(getattr(app.args, "force", False))

    total = len(files)
    app.set_task_name("Setting timezone offsets", total=total)
    app.set_total(total, reset_completed=True)

    counts = {
        "scanned": total,
        "updated": 0,
        "unchanged": 0,
        "skipped": 0,
        "errors": 0,
    }

    if total == 0:
        app.info("No matching image files found.")
        app.finish("No matching files")
        return counts

    cancelled = False

    for idx, img_path in enumerate(files):
        if not app.progress(img_path.name, completed=idx):
            cancelled = True
            app.warn("Cancelled by user.")
            break

        status = apply_timezone_to_file(app, img_path, fallback_zone, force=force)
        if not status:
            counts["errors"] += 1
        elif status is Status.UPDATED:
            counts["updated"] += 1
        elif status is Status.UNCHANGED:
            counts["unchanged"] += 1
        else:
            counts["skipped"] += 1

    if not cancelled and app.cancel_event.is_set():
        cancelled = True
        app.warn("Cancelled by user.")

    if cancelled:
        app.finish("Cancelled", cancelled=True)
    else:
        app.finish("Done", completed=total)

    app.info(
        f"Summary — scanned: {counts['scanned']}, updated: {counts['updated']}, "
        f"unchanged: {counts['unchanged']}, skipped: {counts['skipped']}, "
        f"errors: {counts['errors']}"
    )
    return counts


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `App` instance and CLI options."""
    app = App(
        name="tz-set",
        description=(
            "Set timezone offsets on image files from GPS geolocation or a "
            "fallback timezone without altering local capture timestamps."
        ),
        argv=argv if argv is not None else sys.argv[1:],
        required_tools=("exiftool",),
    )
    tz_group = app.argument_group("Timezone Options")
    app.add_argument(
        "-r",
        "--recursive",
        group=tz_group,
        action="store_true",
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "-z",
        "--zone",
        group=tz_group,
        choices=KNOWN_TIMEZONES,
        default="",
        prompt=True,
        help=(
            "Fallback IANA timezone or alias (e.g. America/Los_Angeles, PST/PDT) "
            "when GPS timezone is unavailable (default: blank / GPS only)"
        ),
    )
    app.add_argument(
        "--force",
        group=tz_group,
        action="store_true",
        prompt=True,
        help="Overwrite existing timezone offsets when GPS timezone is unavailable",
    )
    return app


def main(argv: list[str] | None = None) -> int:
    """Run the CLI/GUI entrypoint and return process exit code."""
    app = build_app(argv)
    result = app.run(process_files, setup=setup_job)
    return 0 if result is not None else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

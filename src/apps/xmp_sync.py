#!/usr/bin/env python3
"""xmp-sync — Sync metadata from XMP sidecars to all matching images in a group."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, get_args

from common.app import App
from common.helpers import Status, normalize_value, not_empty
from common.images import (
    XMP_METADATA_KEYS,
    Exif,
    Sidecar,
    calculate_offset_from_timezone,
    find_meta_value,
    is_altitude_zero,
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

_NON_SYNC_KEYS: frozenset[str] = frozenset(
    {
        "DateTimeOriginal",
        "OffsetTimeOriginal",
        "SubSecDateTimeOriginal",
        "GeolocationCity",
        "GeolocationRegion",
        "GeolocationCountry",
        "GeolocationCountryCode",
        "GeolocationTimeZone",
    }
)


class _SidecarConflictError(Exception):
    """Raised when multiple XMP sidecars in the same group contain conflicting metadata."""


@dataclass
class SidecarGroup:
    """A logical file group (same directory + base stem) with sidecars and target images."""

    group_key: tuple[Path, str]
    sidecars: list[Sidecar]
    images: list[Path]


def _sidecar_logical_stem(xmp_path: Path) -> str:
    """Return the base image stem for an XMP sidecar (`foo.jpg.xmp` -> `foo`, `foo.xmp` -> `foo`)."""
    inner = (
        Path(xmp_path.name[:-4]) if xmp_path.name.lower().endswith(".xmp") else xmp_path
    )
    return inner.stem


def extract_all_date_components(app: App, meta_dict: dict[str, Any]) -> dict[str, str]:
    """Extract DateTimeOriginal, SubSecDateTimeOriginal, and OffsetTimeOriginal."""
    raw_dt = find_meta_value(meta_dict, "DateTimeOriginal")
    dt_base, dt_subsec, dt_tz = parse_datetime_string(raw_dt)

    raw_subsec = find_meta_value(
        meta_dict, "SubSecDateTimeOriginal"
    ) or find_meta_value(meta_dict, "SubSecTimeOriginal")
    _, subsec_parsed, subsec_tz = parse_datetime_string(raw_subsec)

    raw_tz = find_meta_value(meta_dict, "OffsetTimeOriginal")
    _, _, tz_parsed = parse_datetime_string(raw_tz)

    subsec = subsec_parsed or dt_subsec
    tz = tz_parsed or subsec_tz or dt_tz

    if dt_base and not tz:
        lat = find_meta_value(meta_dict, "GPSLatitude")
        lon = find_meta_value(meta_dict, "GPSLongitude")
        if not_empty(lat) and not_empty(lon):
            geo_tz = find_meta_value(meta_dict, "GeolocationTimeZone")
            if geo_tz:
                tz = calculate_offset_from_timezone(
                    app,
                    str(geo_tz),
                    dt_base,
                )

    return {
        "DateTimeOriginal": dt_base,
        "SubSecDateTimeOriginal": subsec,
        "OffsetTimeOriginal": tz,
    }


def enrich_xmp_metadata(app: App, src: Path) -> dict[str, Any] | None:
    """Backfill missing location and timezone offset fields from ExifTool Geolocation."""
    xmp_meta = Exif.read_dict(app, src)
    if xmp_meta is None:
        return None

    lat = find_meta_value(xmp_meta, "GPSLatitude")
    lon = find_meta_value(xmp_meta, "GPSLongitude")
    has_gps = not_empty(lat) and not_empty(lon)

    if has_gps:
        if not not_empty(find_meta_value(xmp_meta, "City")):
            geo_city = find_meta_value(xmp_meta, "GeolocationCity")
            if not_empty(geo_city):
                xmp_meta["City"] = geo_city

        if not not_empty(find_meta_value(xmp_meta, "State")) and not not_empty(
            find_meta_value(xmp_meta, "ProvinceState")
        ):
            geo_region = find_meta_value(xmp_meta, "GeolocationRegion")
            if not_empty(geo_region):
                xmp_meta["State"] = geo_region

        if not not_empty(find_meta_value(xmp_meta, "Country")):
            geo_country = find_meta_value(xmp_meta, "GeolocationCountry")
            if not_empty(geo_country):
                xmp_meta["Country"] = geo_country

        raw_dt = find_meta_value(xmp_meta, "DateTimeOriginal") or find_meta_value(
            xmp_meta, "SubSecDateTimeOriginal"
        )
        if raw_dt:
            base_dt, subsec, tz = parse_datetime_string(raw_dt)
            if base_dt and not tz:
                geo_tz = find_meta_value(xmp_meta, "GeolocationTimeZone")
                if geo_tz:
                    calc_offset = calculate_offset_from_timezone(
                        app,
                        str(geo_tz),
                        base_dt,
                    )
                    if calc_offset:
                        dt_val = base_dt
                        if subsec:
                            dt_val = f"{dt_val}.{subsec}"
                        dt_val = f"{dt_val}{calc_offset}"
                        xmp_meta["DateTimeOriginal"] = dt_val
                        xmp_meta["OffsetTimeOriginal"] = calc_offset

        alt = find_meta_value(xmp_meta, "GPSAltitude")
        if alt is not None and is_altitude_zero(alt):
            xmp_meta.pop("GPSAltitude", None)
            xmp_meta.pop("GPSAltitudeRef", None)

    return xmp_meta


def merge_xmp_metadata(
    app: App,
    sidecars_and_meta: list[tuple[Sidecar, dict[str, Any]]],
    group_label: str,
) -> dict[str, Any]:
    """Combine enriched metadata from one or more sidecars; raise on conflicting values."""
    if not sidecars_and_meta:
        return {}

    merged: dict[str, Any] = dict(sidecars_and_meta[0][1])
    if len(sidecars_and_meta) == 1:
        return merged

    tracked_sources: dict[str, tuple[str, Any]] = {}
    for sidecar, meta in sidecars_and_meta:
        dates = extract_all_date_components(app, meta)
        candidates: dict[str, Any] = {}
        for d_key, d_val in dates.items():
            if not_empty(d_val):
                candidates[d_key] = d_val
        for key in XMP_METADATA_KEYS:
            if key in _NON_SYNC_KEYS:
                continue
            val = find_meta_value(meta, key)
            if not_empty(val):
                candidates[key] = val

        for key, val in candidates.items():
            norm_new = normalize_value(val)
            if key in tracked_sources:
                prev_name, prev_val = tracked_sources[key]
                if normalize_value(prev_val) != norm_new:
                    app.error(
                        f"Conflicting {key} in group '{group_label}' between "
                        f"{prev_name} ({prev_val!r}) and {sidecar.path.name} ({val!r})."
                    )
                    raise _SidecarConflictError(f"Conflict on {key} in {group_label}")
            else:
                tracked_sources[key] = (sidecar.path.name, val)

        for k, v in meta.items():
            if not_empty(v) and not not_empty(merged.get(k)):
                merged[k] = v

    return merged


def get_sync_payload(
    app: App, xmp_meta: dict[str, Any], img_meta: dict[str, Any]
) -> dict[str, Any]:
    """Compare enriched XMP metadata against target image metadata and build updates."""
    updates: dict[str, Any] = {}

    xmp_dates = extract_all_date_components(app, xmp_meta)
    img_dates = extract_all_date_components(app, img_meta)

    date_differs = any(
        str(xmp_dates[k] or "").strip() != str(img_dates[k] or "").strip()
        for k in ("DateTimeOriginal", "SubSecDateTimeOriginal", "OffsetTimeOriginal")
    )

    if date_differs:
        if xmp_dates["DateTimeOriginal"]:
            updates["DateTimeOriginal"] = xmp_dates["DateTimeOriginal"]
        if xmp_dates["OffsetTimeOriginal"]:
            updates["OffsetTimeOriginal"] = xmp_dates["OffsetTimeOriginal"]
        if xmp_dates["SubSecDateTimeOriginal"]:
            updates["SubSecDateTimeOriginal"] = xmp_dates["SubSecDateTimeOriginal"]

    for key in XMP_METADATA_KEYS:
        if key in _NON_SYNC_KEYS:
            continue
        xmp_val = find_meta_value(xmp_meta, key)
        if not not_empty(xmp_val):
            continue
        img_val = find_meta_value(img_meta, key)
        if normalize_value(xmp_val) != normalize_value(img_val):
            updates[key] = xmp_val

    return updates


def _discover_sibling_images(
    directory: Path, stem: str, allowed_img_exts: set[str]
) -> list[Path]:
    """Find all matching images sharing `stem` in `directory`."""
    if not directory.is_dir():
        return []
    matches: list[Path] = []
    for entry in directory.iterdir():
        if not entry.is_file() or entry.name.startswith("."):
            continue
        if entry.suffix.lower() in allowed_img_exts and entry.stem == stem:
            matches.append(entry)
    return sorted(matches)


def _discover_sibling_sidecars(
    directory: Path, stem: str, allowed_img_exts: set[str]
) -> list[Sidecar]:
    """Find all `.xmp` sidecars in `directory` that belong to `stem`."""
    if not directory.is_dir():
        return []
    found: dict[Path, Sidecar] = {}
    for entry in directory.iterdir():
        if not entry.is_file() or entry.name.startswith("."):
            continue
        if entry.suffix.lower() == ".xmp" and _sidecar_logical_stem(entry) == stem:
            found[entry.resolve()] = Sidecar(entry)
    for img in _discover_sibling_images(directory, stem, allowed_img_exts):
        sc = Sidecar.find_for_image(img, allowed_img_exts)
        if sc is not None:
            found[sc.path.resolve()] = sc
    return [found[k] for k in sorted(found)]


def resolve_groups(app: App, recursive: bool) -> list[SidecarGroup]:
    """Group scanned files by `(directory, base_stem)` and keep groups that have sidecars & images."""
    allowed_img_exts = set(get_args(SupportedExt))
    candidates = app.scan_for_files(
        recursive=recursive,
        allowed_extensions=allowed_img_exts | {".xmp"},
        if_unsupported="ignore",
    )

    group_sidecars: dict[tuple[Path, str], dict[Path, Sidecar]] = {}
    group_images: dict[tuple[Path, str], dict[Path, Path]] = {}

    for path in candidates:
        parent = path.parent.resolve()
        if path.suffix.lower() == ".xmp":
            stem = _sidecar_logical_stem(path)
            key = (parent, stem)
            group_sidecars.setdefault(key, {})[path.resolve()] = Sidecar(path)
            for img in _discover_sibling_images(path.parent, stem, allowed_img_exts):
                group_images.setdefault(key, {})[img.resolve()] = img
        else:
            stem = path.stem
            key = (parent, stem)
            group_images.setdefault(key, {})[path.resolve()] = path
            for sc in _discover_sibling_sidecars(path.parent, stem, allowed_img_exts):
                group_sidecars.setdefault(key, {})[sc.path.resolve()] = sc

    groups: list[SidecarGroup] = []
    for key in sorted(set(group_sidecars) | set(group_images)):
        sc_map = group_sidecars.get(key, {})
        img_map = group_images.get(key, {})
        if not sc_map:
            for img in sorted(img_map.values()):
                app.debug(f"No matching .xmp sidecar for: {img.name}")
            continue
        if not img_map:
            for sc in sorted(sc_map.values(), key=lambda s: s.path):
                app.warn(
                    f"Standalone XMP found, but no matching image for: {sc.path.name}"
                )
            continue

        groups.append(
            SidecarGroup(
                group_key=key,
                sidecars=[sc_map[p] for p in sorted(sc_map)],
                images=[img_map[p] for p in sorted(img_map)],
            )
        )

    return groups


def _delete_group_sidecars(app: App, group: SidecarGroup, *, after_sync: bool) -> bool:
    """Trash all sidecars in `group` via `app.trash()`; return True if all succeeded."""
    all_ok = True
    for sidecar in group.sidecars:
        verb = (
            f"Delete sidecar after sync: {sidecar.path.name}"
            if after_sync
            else f"Delete up-to-date sidecar: {sidecar.path.name}"
        )
        if not app.trash(sidecar.path, message=verb):
            all_ok = False
    return all_ok


def setup_job(app: App) -> list[SidecarGroup]:
    """Scan inputs and resolve sidecar/image groups."""
    assert app.args is not None
    app.set_task_name("Scanning for XMP/Image groups...", total=None)
    app.progress("Scanning input paths...")
    return resolve_groups(app, recursive=bool(app.args.recursive))


def process_files(app: App, groups: list[SidecarGroup] | None) -> dict[str, int] | None:
    """Sync XMP sidecar metadata onto all matching images in each group."""
    if groups is None:
        return None

    assert app.args is not None
    delete_after = bool(app.args.delete)

    total = len(groups)
    app.set_task_name("Syncing XMP sidecars to images", total=total)
    app.set_total(total, reset_completed=True)

    counts = {
        "groups": total,
        "updated_images": 0,
        "skipped_images": 0,
        "deleted_sidecars": 0,
        "errors": 0,
    }

    if total == 0:
        app.info("No matching XMP/Image groups found.")
        app.finish("No matching groups")
        return counts

    cancelled = False
    aborted_on_conflict = False

    for idx, group in enumerate(groups):
        group_label = f"{group.group_key[0].name}/{group.group_key[1]}"
        if not app.progress(group_label, completed=idx):
            cancelled = True
            app.warn("Cancelled by user.")
            break

        enriched_items: list[tuple[Sidecar, dict[str, Any]]] = []
        for sc in group.sidecars:
            meta = enrich_xmp_metadata(app, sc.path)
            if meta is not None:
                enriched_items.append((sc, meta))

        try:
            combined_xmp = merge_xmp_metadata(app, enriched_items, group_label)
        except _SidecarConflictError:
            counts["errors"] += 1
            aborted_on_conflict = True
            break

        group_had_error = False
        group_any_updated = False
        sc_names = ", ".join(sc.path.name for sc in group.sidecars)
        primary_sidecar = group.sidecars[0]

        for image_path in group.images:
            app.debug(
                f"Group {group_label} — Syncing {image_path.name} <--- [{sc_names}]\n"
                f"Combined XMP: {json.dumps(combined_xmp, indent=2)}"
            )

            result = primary_sidecar.sync_to_image(app, image_path)

            if not result.ok:
                app.error(f"Failed to sync metadata to {image_path.name}")
                counts["errors"] += 1
                group_had_error = True
            elif result.status is Status.UPDATED:
                app.info(f"Synced {image_path.name} <--- [{sc_names}]")
                counts["updated_images"] += 1
                group_any_updated = True
            else:
                counts["skipped_images"] += 1
                app.debug(f"Up-to-date: {image_path.name}")

        if delete_after and not group_had_error:
            before_deleted = counts["deleted_sidecars"]
            if _delete_group_sidecars(app, group, after_sync=group_any_updated):
                counts["deleted_sidecars"] += len(group.sidecars)
            else:
                counts["deleted_sidecars"] = before_deleted
                counts["errors"] += 1

    if aborted_on_conflict:
        app.finish("Stopped due to XMP conflict", cancelled=True)
        app.info(
            f"Summary — groups: {counts['groups']}, "
            f"updated images: {counts['updated_images']}, "
            f"skipped images: {counts['skipped_images']}, "
            f"deleted sidecars: {counts['deleted_sidecars']}, "
            f"errors: {counts['errors']}"
        )
        return None

    if not cancelled and app.cancel_event.is_set():
        cancelled = True
        app.warn("Cancelled by user.")

    if cancelled:
        app.finish("Cancelled", cancelled=True)
    else:
        app.finish("Done", completed=total)

    app.info(
        f"Summary — groups: {counts['groups']}, "
        f"updated images: {counts['updated_images']}, "
        f"skipped images: {counts['skipped_images']}, "
        f"deleted sidecars: {counts['deleted_sidecars']}, "
        f"errors: {counts['errors']}"
    )
    return counts


def build_app(argv: list[str] | None = None) -> App:
    """Create and configure the `xmp-sync` App instance."""
    app = App(
        name="xmp-sync",
        description=(
            "Selectively sync metadata from XMP sidecar files to all matching "
            "images in a group with geolocation backfilling and timezone calculation."
        ),
        argv=argv if argv is not None else sys.argv[1:],
        required_tools=("exiftool",),
    )
    sync_group = app.argument_group("Sync Options")
    app.add_argument(
        "-r",
        "--recursive",
        group=sync_group,
        action="store_true",
        help="Process nested subdirectories when given directory inputs",
    )
    app.add_argument(
        "-d",
        "--delete",
        group=sync_group,
        action="store_true",
        prompt=True,
        help="Delete XMP sidecar files after syncing or when already up-to-date",
    )
    return app


def main(argv: list[str] | None = None) -> int:
    """Run `xmp-sync` and return exit code."""
    app = build_app(argv)
    result = app.run(process_files, setup=setup_job)
    return 0 if result is not None else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

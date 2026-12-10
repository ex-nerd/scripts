from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unicodedata
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from .app import App
from .helpers import CommandResult, Status, not_empty

# Used to append "[0]" to the end of a path when checking for greyscale or bit depth
# on multi-frame formats (PSD, TIFF, etc.).
FRAME_ZERO = f"{chr(91)}0{chr(93)}"

# Tags extracted, evaluated, and synced between sidecars and images (especially new JXL scans).
RELEVANT_METADATA_KEYS: tuple[str, ...] = (
    # Camera, lens & orientation
    "Make",
    "Model",
    "LensModel",
    "LensMake",
    "Orientation",
    # Exposure, focus & lighting
    "ISO",
    "ExposureTime",
    "FNumber",
    "ShutterSpeedValue",
    "ApertureValue",
    "ExposureProgram",
    "ExposureMode",
    "ExposureCompensation",
    "MeteringMode",
    "WhiteBalance",
    "LightSource",
    "Flash",
    "FocalLength",
    "FocalLengthIn35mmFormat",
    "MaxApertureValue",
    "SubjectDistance",
    # Authoring & software
    "Artist",
    "Creator",
    "Copyright",
    "Software",
    # Dates & timezone
    "DateTimeOriginal",
    "OffsetTimeOriginal",
    "OffsetTime",
    "OffsetTimeDigitized",
    "SubSecDateTimeOriginal",
    "SubSecTimeOriginal",
    "SubSecTimeDigitized",
    "CreateDate",
    "ModifyDate",
    # GPS & location
    "GPSLatitude",
    "GPSLatitudeRef",
    "GPSLongitude",
    "GPSLongitudeRef",
    "GPSAltitude",
    "GPSAltitudeRef",
    "GPSDateStamp",
    "GPSTimeStamp",
    "GPSImgDirection",
    "GPSImgDirectionRef",
    "GPSVersionID",
    "City",
    "State",
    "ProvinceState",
    "Country",
    "CountryCode",
    "Country-Code",
    "Sublocation",
    # Descriptions, ratings, labels & keywords
    "Description",
    "ImageDescription",
    "Rating",
    "ColorLabel",
    "Subject",
    "HierarchicalSubject",
    "Keywords",
    "TagsList",
    # Face / region metadata
    "RegionInfo",
    "RegionName",
    "RegionType",
    "RegionArea",
    "PersonDisplayName",
    "PersonInImage",
)

# Pseudo keys that come from ExifTool's geolocation API (not stored in the image itself).
GEOLOCATION_LOOKUP_KEYS: tuple[str, ...] = (
    "GeolocationCity",
    "GeolocationRegion",
    "GeolocationCountry",
    "GeolocationCountryCode",
    "GeolocationTimeZone",
)

# Full query set (relevant + geolocation lookup).
XMP_METADATA_KEYS: tuple[str, ...] = (
    *RELEVANT_METADATA_KEYS,
    *GEOLOCATION_LOOKUP_KEYS,
)

DEFAULT_COORD_FORMAT = "%.8f"

_PHOTOSHOP_LOCATION_TAGS: frozenset[str] = frozenset({"City", "State", "Country"})
_GPS_COORD_TAGS: frozenset[str] = frozenset({"GPSLatitude", "GPSLongitude"})
_DEFAULT_IMAGE_EXTS: frozenset[str] = frozenset(
    {".jpg", ".jpeg", ".heic", ".jxl", ".png", ".psd", ".tif", ".tiff"}
)


def _normalize_exts(extensions: Iterable[str] | None) -> set[str]:
    """Normalize file extensions to lowercase with a leading dot."""
    if extensions is None:
        return set(_DEFAULT_IMAGE_EXTS)
    return {
        ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in extensions
    }


def _format_coord_value(val: Any, coord_format: str = DEFAULT_COORD_FORMAT) -> str:
    """Format a coordinate float or numeric string cleanly to match `coord_format`."""
    if isinstance(val, float):
        formatted = coord_format % val
        return formatted.rstrip("0").rstrip(".") if "." in formatted else formatted
    s = unicodedata.normalize("NFC", str(val)).strip()
    try:
        num = float(s)
        formatted = coord_format % num
        return formatted.rstrip("0").rstrip(".") if "." in formatted else formatted
    except ValueError:
        return s


def parse_datetime_string(dt_str: object) -> tuple[str, str, str]:
    """Parse a composite or standard datetime string into (base_dt, subsec, tz)."""
    if not dt_str:
        return "", "", ""

    s = str(dt_str).strip()
    if not s:
        return "", "", ""

    s = s.replace("T", " ")

    match = re.match(r"^(\d{4})-(\d{2})-(\d{2})(.*)$", s)
    if match:
        s = f"{match.group(1)}:{match.group(2)}:{match.group(3)}{match.group(4)}"

    tz_match = re.search(r"([+-]\d{2}:\d{2}|Z)$", s)
    tz = tz_match.group(1) if tz_match else ""
    if tz:
        s = s[: -len(tz)].strip()

    subsec_match = re.search(r"\.(\d+)$", s)
    subsec = subsec_match.group(1) if subsec_match else ""
    if subsec:
        s = s[: -len(subsec) - 1].strip()

    return s.strip(), subsec, tz


def calculate_offset_from_timezone(app: App, tz_name: str, base_dt_str: str) -> str:
    """Calculate numeric timezone offset (e.g., '+02:00') for IANA tz_name and datetime."""
    if not tz_name or not base_dt_str:
        return ""
    try:
        dt_naive = datetime.strptime(base_dt_str, "%Y:%m:%d %H:%M:%S")
        tz = ZoneInfo(tz_name.strip())
        dt_aware = dt_naive.replace(tzinfo=tz)
        offset = dt_aware.utcoffset()
        if offset is not None:
            total_seconds = int(offset.total_seconds())
            sign = "+" if total_seconds >= 0 else "-"
            total_seconds = abs(total_seconds)
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            return f"{sign}{hours:02d}:{minutes:02d}"
    except Exception as exc:  # noqa: BLE001
        msg = f"Failed to calculate timezone offset for {tz_name}: {exc}"
        app.warn(msg)
    return ""


def find_meta_value(meta_dict: Mapping[str, Any], key: str) -> Any:
    """Find a metadata key in `meta_dict` ignoring case and namespace prefixes."""
    lower_key = key.lower()
    suffix_key = f":{lower_key}"
    for k, v in meta_dict.items():
        k_lower = k.lower()
        if k_lower == lower_key or k_lower.endswith(suffix_key):
            return v
    return None


def has_gps_coords(meta: Mapping[str, Any]) -> bool:
    """Return True if latitude and longitude are both present and non-empty."""
    if not not_empty(find_meta_value(meta, "GPSLatitude")):
        return False
    return not_empty(find_meta_value(meta, "GPSLongitude"))


def is_altitude_zero(alt_val: object) -> bool:
    """Return True if GPS altitude is zero, empty, or a zero-value string."""
    if alt_val is None:
        return True

    val_str = str(alt_val).strip()
    if not val_str:
        return True

    numeric_match = re.match(r"^([\d\.]+)(?:/(\d+))?", val_str)
    if numeric_match:
        try:
            num = float(numeric_match.group(1))
            den = float(numeric_match.group(2)) if numeric_match.group(2) else 1.0
            if den != 0 and (num / den) == 0.0:
                return True
        except ValueError:
            pass

    return val_str.lower() in {
        "0",
        "0.0",
        "0/1",
        "above sea level",
        "0 m above sea level",
    }


class Exif:
    """Shared ExifTool metadata read/write operations for images and XMP sidecars."""

    @staticmethod
    def _format_assignment(
        tag: str, val: Any, coord_format: str = DEFAULT_COORD_FORMAT
    ) -> str:
        """Build a single `-TAG=VALUE` assignment argument."""
        if not not_empty(tag):
            return ""

        if val is None or val == "":
            return f"-{tag}="

        if tag in _GPS_COORD_TAGS:
            return f"-{tag}={_format_coord_value(val, coord_format)}"

        formatted_val = (
            unicodedata.normalize("NFC", val) if isinstance(val, str) else val
        )
        if tag in _PHOTOSHOP_LOCATION_TAGS:
            return f"-XMP-photoshop:{tag}={formatted_val}"
        return f"-{tag}={formatted_val}"

    @classmethod
    def read_dict(
        cls,
        app: App,
        file_path: Path,
        keys: Iterable[str] = XMP_METADATA_KEYS,
        *,
        use_geolocation: bool = True,
        coord_format: str | None = DEFAULT_COORD_FORMAT,
    ) -> dict[str, Any] | None:
        """Extract metadata tags from an image or sidecar via ExifTool into a dict."""
        cmd = ["exiftool", "-j"]
        if coord_format:
            cmd.extend(["-c", coord_format])
        if use_geolocation:
            cmd.extend(["-api", "geolocation"])
        cmd.extend(f"-{key}" for key in keys)
        cmd.append(str(file_path))

        app.debug(f"Inspecting exif metadata: {file_path}")

        result = app.run_cmd(cmd, capture_output=True)
        if not result.ok:
            app.error(f"Failed to read metadata from {file_path}")
            return None

        try:
            data = json.loads(result.stdout)
            if data and isinstance(data, list) and isinstance(data[0], dict):
                app.debug(json.dumps(data[0], indent=2))
                return data[0]
        except Exception as exc:  # noqa: BLE001
            app.error(f"Failed to parse metadata JSON from {file_path}: {exc}")
            return None

        app.error(f"Unexpected metadata JSON structure from {file_path}")
        return None

    @classmethod
    def copy(
        cls,
        app: App,
        src: Path,
        dst: Path,
        *,
        tags: Iterable[str] = RELEVANT_METADATA_KEYS,
        overrides: Mapping[str, Any] | None = None,
        coord_format: str | None = DEFAULT_COORD_FORMAT,
        use_geolocation: bool = True,
        overwrite: bool = True,
    ) -> CommandResult:
        """Copy metadata tags and/or overrides from `src` to `dst` via ExifTool.

        Returns one of: `"updated"`, `"unchanged"`, `"dry_run"`, or `"error"`.
        """
        fmt = coord_format or DEFAULT_COORD_FORMAT
        if not overrides:
            overrides = {}
        selected_tags = [tag for tag in tags if tag not in overrides]

        cmd = ["exiftool"]
        if overwrite:
            cmd.append("-overwrite_original")
        if coord_format and (
            selected_tags or any(k in _GPS_COORD_TAGS for k in overrides)
        ):
            cmd.extend(["-c", fmt])

        cmd.extend(["-tagsFromFile", str(src), "-m"])
        cmd.extend(f"-{tag}" for tag in selected_tags)

        for tag, val in overrides.items():
            formatted = cls._format_assignment(tag, val, coord_format=fmt)
            if formatted:
                cmd.append(formatted)

        if use_geolocation:
            cmd.append("-xmp:geolocate<gpsposition")

        cmd.append(str(dst))

        result = app.run_cmd(cmd, capture_output=True, skip_if_dry_run=True)
        if not result.ok:
            return CommandResult(Status.ERROR)

        # Scan the output for a line indicating how many  files were updated.
        for line in result.stdout.splitlines():
            match = re.search(r"\b(\d+)\s+.*files?\s+updated\b", line, re.IGNORECASE)
            if match and int(match.group(1)) > 0:
                return CommandResult(Status.UPDATED)

        return CommandResult(Status.UNCHANGED)


@dataclass(frozen=True)
class SidecarCreationPlan:
    """Resolved creation decision and optional tag overrides for an XMP sidecar."""

    should_create: bool
    overrides: dict[str, Any]


@dataclass(frozen=True)
class Sidecar:
    """Represents an XMP sidecar (`<image>.xmp`) path, pairing, and creation rules."""

    path: Path

    @classmethod
    def for_image(cls, image_path: Path) -> Sidecar:
        """Return the sidecar path corresponding to `image_path` (`<file>.xmp`)."""
        return cls(Path(f"{image_path}.xmp"))

    @classmethod
    def from_any_path(cls, file_path: Path) -> Sidecar:
        """Accept either a sidecar `.xmp` path or an image path and normalize to `Sidecar`."""
        if file_path.suffix.lower() == ".xmp":
            return cls(file_path)
        return cls.for_image(file_path)

    @classmethod
    def has_relevant_metadata(cls, meta_dict: Mapping[str, Any]) -> bool:
        """Return True if any relevant or geolocation metadata key has a non-empty value."""
        return any(
            not_empty(find_meta_value(meta_dict, key)) for key in XMP_METADATA_KEYS
        )

    @classmethod
    def evaluate_creation_criteria(
        cls, app: App, meta_dict: Mapping[str, Any]
    ) -> SidecarCreationPlan:
        """Determine if a sidecar should be created and compute any needed tag overrides."""
        if not cls.has_relevant_metadata(meta_dict):
            return SidecarCreationPlan(should_create=False, overrides={})

        overrides: dict[str, Any] = {}

        # Compute timezone offset onto DateTimeOriginal when missing and year <= 2002
        raw_dt = find_meta_value(meta_dict, "DateTimeOriginal") or find_meta_value(
            meta_dict, "SubSecDateTimeOriginal"
        )
        if raw_dt:
            base_dt, _, tz_orig = parse_datetime_string(raw_dt)
            if not tz_orig:
                raw_off = find_meta_value(meta_dict, "OffsetTimeOriginal")
                _, _, tz_orig = parse_datetime_string(raw_off)

            year_match = re.match(r"^(\d{4})", base_dt) if base_dt else None
            if base_dt and year_match and int(year_match.group(1)) <= 2002:
                effective_tz = tz_orig
                if not effective_tz:
                    geo_tz = find_meta_value(meta_dict, "GeolocationTimeZone")
                    if geo_tz:
                        effective_tz = calculate_offset_from_timezone(
                            app, str(geo_tz), base_dt
                        )
                if effective_tz:
                    overrides["DateTimeOriginal"] = f"{base_dt}{effective_tz}"

        # Strip zero GPS altitude if present
        alt = find_meta_value(meta_dict, "GPSAltitude")
        if not_empty(alt) and is_altitude_zero(alt):
            overrides["GPSAltitude"] = ""
            overrides["GPSAltitudeRef"] = ""

        return SidecarCreationPlan(should_create=True, overrides=overrides)

    @classmethod
    def find_for_image(
        cls, image_path: Path, allowed_extensions: Iterable[str] | None = None
    ) -> Sidecar | None:
        """Find an existing sidecar matching `image_path` (`<file>.xmp` or `<stem>.xmp`)."""
        direct = Path(f"{image_path}.xmp")
        if direct.is_file():
            return cls(direct)

        stem_sidecar = image_path.with_name(f"{image_path.stem}.xmp")
        if stem_sidecar.is_file():
            return cls(stem_sidecar)

        if allowed_extensions is not None:
            exts = _normalize_exts(allowed_extensions)
            if image_path.suffix.lower() not in exts:
                return None

        return None

    @property
    def exists(self) -> bool:
        """Return True if the sidecar file exists on disk."""
        return self.path.is_file()

    def sync_to_image(
        self,
        app: App,
        target_image: Path,
        *,
        overrides: Mapping[str, Any] | None = None,
    ) -> CommandResult:
        """Copy relevant metadata from this `.xmp` sidecar onto `target_image`."""
        if not self.exists:
            app.error(f"Sidecar not found: {self.path}")
            return CommandResult(Status.ERROR)

        return Exif.copy(
            app,
            self.path,
            target_image,
            overrides=overrides,
        )


# ============================================================================
# ImageMagick and encode/decode helpers.
# ============================================================================


def _magick_png_cmd(*args: str, out: Path, depth: int = 8) -> list[str]:
    """Build an ImageMagick command writing an uncompressed PNG, preserving 16-bit depth."""
    cmd = ["magick", *args]
    if depth > 8:
        cmd.extend(["-depth", "16", "-define", "png:bit-depth=16"])
    cmd.extend(["-define", "png:compression-level=0", str(out)])
    return cmd


def is_greyscale_image(src: Path, frame_zero: bool = False) -> bool:
    """
    Return True if the image uses a greyscale colorspace.

    Needed because I don't want to convert any greyscale files until the
    MacOS quicklook "only show a black box" bug is fixed.
    """
    target = f"{src}{FRAME_ZERO}" if frame_zero else str(src)
    result = subprocess.run(
        ["magick", "identify", "-format", "%[colorspace]\n", target],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        check=False,
        start_new_session=True,
    )
    if result.returncode != 0:
        return False

    return any(
        "gray" in line.strip().lower()
        for line in result.stdout.splitlines()
        if line.strip()
    )


def get_bit_depth(src: Path, frame_zero: bool = False) -> int:
    """Return the image's bit depth per channel (defaults to 8 if unknown)."""
    target = f"{src}{FRAME_ZERO}" if frame_zero else str(src)
    result = subprocess.run(
        ["magick", "identify", "-format", "%[bit-depth]\n", target],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        check=False,
        start_new_session=True,
    )
    if result.returncode != 0:
        return 8

    depths: list[int] = []
    for line in result.stdout.splitlines():
        token = line.strip().split("/")[0]
        if token.isdigit():
            depths.append(int(token))

    return max(depths) if depths else 8


def is_photoshop_tiff(src: Path) -> bool:
    """Return True if the TIFF embeds Photoshop's layered ImageSourceData (TIFF tag 37724)."""
    result = subprocess.run(
        ["exiftool", "-s3", "-ImageSourceData", str(src)],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        check=False,
        start_new_session=True,
    )
    return bool(result.stdout.strip())


def decode_to_png(
    app: App, src: Path, tmp_dir: Path | None = None, idx: int = 0
) -> Path | None:
    """Decode formats that cannot be read directly into a lossless PNG intermediate."""
    ext = src.suffix.lower()
    target_dir = (
        tmp_dir if tmp_dir is not None else Path(tempfile.mkdtemp(prefix="decode_png_"))
    )
    out = target_dir / f"{idx}.png"

    if ext == ".jxl":
        # Requires ImageMagick built with JXL support (e.g. `imagemagick-full` on macOS).
        # Alternative if ImageMagick lacks the JXL delegate:
        # cmd = ["djxl", str(src), str(out)]
        depth = get_bit_depth(src, frame_zero=False)
        cmd = _magick_png_cmd(str(src), out=out, depth=depth)
    elif ext == ".psd":
        depth = get_bit_depth(src, frame_zero=True)
        cmd = _magick_png_cmd(f"{src}{FRAME_ZERO}", out=out, depth=depth)
    elif ext in {".tif", ".tiff"}:
        if is_photoshop_tiff(src):
            depth = get_bit_depth(src, frame_zero=True)
            cmd = _magick_png_cmd(f"{src}{FRAME_ZERO}", out=out, depth=depth)
        else:
            depth = get_bit_depth(src, frame_zero=False)
            cmd = _magick_png_cmd(
                str(src),
                "-background",
                "none",
                "-layers",
                "merge",
                "+repage",
                out=out,
                depth=depth,
            )
    elif ext == ".webp":
        depth = get_bit_depth(src, frame_zero=False)
        cmd = _magick_png_cmd(str(src), out=out, depth=depth)
    elif ext in {".heic", ".dng"}:
        cmd = ["/usr/bin/sips", "-s", "format", "png", str(src), "--out", str(out)]
    else:
        return None

    return out if app.run_cmd(cmd, skip_if_dry_run=True).ok else None

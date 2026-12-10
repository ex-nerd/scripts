#!/usr/bin/env -S PYTHONDONTWRITEBYTECODE=1 uv run

import argparse
import builtins
import json
import keyword
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import requests

from noodle.client import NoodleClient

VERSION_ENDPOINTS = [
    "server/version",
    "server-info/version",
    "server/about",
]

RAW_SPEC_URL_TEMPLATES = [
    "https://raw.githubusercontent.com/open-noodle/gallery/refs/tags/{tag}/open-api/immich-openapi-specs.json",
    "https://raw.githubusercontent.com/open-noodle/gallery/refs/heads/{tag}/open-api/immich-openapi-specs.json",
]

HTTP_METHODS = ("get", "put", "post", "patch", "delete")

_RESERVED_NAMES = frozenset(dir(builtins))


def _default_target_python_version() -> str:
    return f"{sys.version_info.major}.{sys.version_info.minor}"


def _normalize_tag(version: str) -> str:
    v = version.strip()
    return v if v.startswith("v") else f"v{v}"


def _extract_version(payload: Any) -> str | None:
    if isinstance(payload, str) and payload.strip():
        return payload.strip()
    if isinstance(payload, dict):
        # Prefer sourceRef (open-noodle/gallery ref) over upstream compatibility version
        for key in ("sourceRef", "version", "serverVersion", "release", "tag"):
            val = payload.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
        ver_obj = payload.get("version")
        if isinstance(ver_obj, dict) and {"major", "minor", "patch"} <= ver_obj.keys():
            return f"{ver_obj['major']}.{ver_obj['minor']}.{ver_obj['patch']}"
    return None


def detect_server_version(client: NoodleClient) -> tuple[str, str]:
    last_err: Exception | None = None
    for path in VERSION_ENDPOINTS:
        try:
            data = client.get(path)
            version = _extract_version(data)
            if version:
                return path, version
        except Exception as exc:
            last_err = exc
    raise RuntimeError(
        f"Could not determine server version from {VERSION_ENDPOINTS}"
    ) from last_err


def download_spec(
    version: str, cache_dir: Path, timeout: float = 30.0
) -> tuple[str, Path, dict[str, Any]]:
    tag = _normalize_tag(version)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached_file = cache_dir / f"immich-openapi-specs-{tag}.json"

    if cached_file.is_file():
        spec = json.loads(cached_file.read_text(encoding="utf-8"))
        return f"cache://{cached_file}", cached_file, spec

    last_err: Exception | None = None
    for template in RAW_SPEC_URL_TEMPLATES:
        url = template.format(tag=tag)
        try:
            resp = requests.get(url, timeout=timeout)
            resp.raise_for_status()
            spec = resp.json()
            cached_file.write_text(json.dumps(spec, indent=2), encoding="utf-8")
            return url, cached_file, spec
        except Exception as exc:
            last_err = exc

    raise RuntimeError(
        f"Failed to download OpenAPI spec for version '{version}' (tag '{tag}')"
    ) from last_err


def generate_models(
    spec_file: Path,
    models_output: Path,
    *,
    model_type: str = "typing.TypedDict",
    target_python_version: str | None = None,
) -> None:
    models_output.parent.mkdir(parents=True, exist_ok=True)
    resolved_target = target_python_version or _default_target_python_version()
    cmd = [
        sys.executable,
        "-m",
        "datamodel_code_generator",
        "--input",
        str(spec_file),
        "--input-file-type",
        "openapi",
        "--output",
        str(models_output),
        "--output-model-type",
        model_type,
        "--target-python-version",
        resolved_target,
    ]
    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError(
            "datamodel-code-generator is not installed in the active Python environment."
        ) from exc


def _to_snake_case(name: str) -> str:
    s1 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    s2 = re.sub(r"([a-z\d])([A-Z])", r"\1_\2", s1)
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", s2).strip("_").lower()
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"op_{cleaned}"
    if keyword.iskeyword(cleaned) or cleaned in _RESERVED_NAMES:
        cleaned = f"{cleaned}_"
    return cleaned


def _ref_name(ref: str) -> str:
    return ref.rsplit("/", 1)[-1]


def _resolve_schema(
    schema: dict[str, Any] | None, spec: dict[str, Any]
) -> dict[str, Any] | None:
    if not isinstance(schema, dict):
        return None
    if "$ref" not in schema:
        return schema

    ref = schema["$ref"]
    if not ref.startswith("#/"):
        return schema

    current: Any = spec
    for part in ref.lstrip("#/").split("/"):
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return schema
    return current if isinstance(current, dict) else schema


def _is_bool_schema(schema: dict[str, Any] | None, spec: dict[str, Any]) -> bool:
    resolved = _resolve_schema(schema, spec)
    return isinstance(resolved, dict) and resolved.get("type") == "boolean"


def _schema_to_py_type(schema: dict[str, Any] | None, models_mod: str) -> str:
    if not schema:
        return "Any"
    if "$ref" in schema:
        return f"{models_mod}.{_ref_name(schema['$ref'])}"

    schema_type = schema.get("type")
    if schema_type == "array":
        item_type = _schema_to_py_type(schema.get("items"), models_mod)
        return f"list[{item_type}]"
    if schema_type == "string":
        return "str"
    if schema_type == "integer":
        return "int"
    if schema_type == "number":
        return "float"
    if schema_type == "boolean":
        return "bool"
    if schema_type == "object":
        return "dict[str, Any]"
    return "Any"


def _response_type(responses: dict[str, Any], models_mod: str) -> str:
    for status in ("200", "201"):
        resp = responses.get(status)
        if not isinstance(resp, dict):
            continue
        content = resp.get("content") or {}
        app_json = content.get("application/json") or {}
        schema = app_json.get("schema")
        if schema:
            return _schema_to_py_type(schema, models_mod)
    if "204" in responses:
        return "None"
    return "Any"


def _request_body_info(op: dict[str, Any], models_mod: str) -> tuple[str, str] | None:
    req_body = op.get("requestBody")
    if not isinstance(req_body, dict):
        return None
    content = req_body.get("content") or {}
    app_json = content.get("application/json") or {}
    schema = app_json.get("schema")
    if not schema:
        return None
    py_type = _schema_to_py_type(schema, models_mod)
    required = bool(req_body.get("required", False))
    default_expr = "" if required else " | None = None"
    return f"body: {py_type}{default_expr}", "body"


def build_methods_module(
    spec: dict[str, Any],
    *,
    models_import: str = "from noodle import _generated_models as models",
    models_mod: str = "models",
    path_prefix: str | None = None,
) -> str:
    paths: dict[str, Any] = spec.get("paths") or {}
    used_names: set[str] = set()
    method_blocks: list[str] = []

    for raw_path, path_item in sorted(paths.items()):
        if not isinstance(path_item, dict):
            continue
        if path_prefix and not raw_path.startswith(path_prefix):
            continue

        path_level_params = [
            p for p in (path_item.get("parameters") or []) if isinstance(p, dict)
        ]

        for http_method in HTTP_METHODS:
            op = path_item.get(http_method)
            if not isinstance(op, dict):
                continue

            op_id = op.get("operationId")
            fallback = f"{http_method}_{raw_path}"
            base_name = _to_snake_case(op_id or fallback)
            fn_name = base_name
            counter = 2
            while fn_name in used_names:
                fn_name = f"{base_name}_{counter}"
                counter += 1
            used_names.add(fn_name)

            merged_params_by_key: dict[tuple[str, str], dict[str, Any]] = {}
            for p in path_level_params + [
                x for x in (op.get("parameters") or []) if isinstance(x, dict)
            ]:
                loc = p.get("in", "query")
                pname = p.get("name", "")
                if pname:
                    merged_params_by_key[(loc, pname)] = p

            required_args: list[str] = []
            optional_args: list[str] = []
            query_dict_entries: list[str] = []

            for (loc, pname), param in merged_params_by_key.items():
                if loc != "path":
                    continue
                arg_name = _to_snake_case(pname)
                py_type = _schema_to_py_type(param.get("schema"), models_mod)
                required_args.append(f"{arg_name}: {py_type}")

            body_info = _request_body_info(op, models_mod)
            body_arg_expr: str | None = None
            if body_info:
                sig_part, var_name = body_info
                if "= None" in sig_part:
                    optional_args.append(sig_part)
                else:
                    required_args.append(sig_part)
                body_arg_expr = var_name

            for (loc, pname), param in merged_params_by_key.items():
                if loc != "query":
                    continue
                arg_name = _to_snake_case(pname)
                py_type = _schema_to_py_type(param.get("schema"), models_mod)
                is_req = bool(param.get("required", False))
                if is_req:
                    required_args.append(f"{arg_name}: {py_type}")
                else:
                    optional_args.append(f"{arg_name}: {py_type} | None = None")
                query_dict_entries.append(f'"{pname}": {arg_name}')

            ret_type = _response_type(op.get("responses") or {}, models_mod)
            params_str = ", ".join(
                ["self", *required_args, *optional_args, "**kwargs: Any"]
            )

            bool_path_args = {
                _to_snake_case(pname)
                for (loc, pname), param in merged_params_by_key.items()
                if loc == "path" and _is_bool_schema(param.get("schema"), spec)
            }

            def _format_path_placeholder(
                match: re.Match[str],
                *,
                _bool_args: set[str] = bool_path_args,
            ) -> str:
                py_arg = _to_snake_case(match.group(1))
                if py_arg in _bool_args:
                    return "{ 'true' if " + py_arg + " else 'false' }"
                return "{" + py_arg + "}"

            formatted_path = re.sub(r"\{([^}]+)\}", _format_path_placeholder, raw_path)
            lines = [f"    def {fn_name}({params_str}) -> {ret_type}:"]
            summary = (
                (op.get("summary") or op.get("description") or "").strip().splitlines()
            )
            if summary:
                lines.append(f'        """{summary[0]}"""')

            if query_dict_entries:
                lines.append("        _params: dict[str, Any] = {}")
                for (loc, pname), param in merged_params_by_key.items():
                    if loc == "query":
                        arg_name = _to_snake_case(pname)
                        is_bool = _is_bool_schema(param.get("schema"), spec)
                        val_expr = (
                            f'"true" if {arg_name} else "false"'
                            if is_bool
                            else arg_name
                        )
                        if bool(param.get("required", False)):
                            lines.append(f'        _params["{pname}"] = {val_expr}')
                        else:
                            lines.append(f"        if {arg_name} is not None:")
                            lines.append(f'            _params["{pname}"] = {val_expr}')
                params_call = "params=_params, "
            else:
                params_call = ""

            json_call = f"json={body_arg_expr}, " if body_arg_expr else ""
            lines.append(
                f'        return self._request("{http_method.upper()}", f"{formatted_path}", {params_call}{json_call}**kwargs)'
            )
            method_blocks.append("\n".join(lines))

    header = [
        "# Auto-generated from OpenAPI spec. Do not edit by hand.",
        "from typing import Any",
        "",
        models_import,
        "",
        "",
        "class _GeneratedEndpointsMixin:",
        "    def _request(self, method: str, path: str, *, params: dict[str, Any] | None = None, json: Any = None, **kwargs: Any) -> Any:",
        "        raise NotImplementedError",
        "",
    ]
    return "\n".join(header + method_blocks) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detect server version, download OpenAPI spec, and generate models + client methods."
    )
    parser.add_argument(
        "--version",
        help="Override detected server version (e.g. v5.11.1 or 5.11.1)",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path(".openapi_cache"),
        help="Directory to cache downloaded specs (default: .openapi_cache)",
    )
    parser.add_argument(
        "--models-output",
        type=Path,
        default=Path("src/noodle/_generated_models.py"),
        help="Output path for generated models (default: src/noodle/_generated_models.py)",
    )
    parser.add_argument(
        "--methods-output",
        type=Path,
        default=Path("src/noodle/_generated_methods.py"),
        help="Output path for generated methods mixin (default: src/noodle/_generated_methods.py)",
    )
    parser.add_argument(
        "--models-import",
        default="from noodle import _generated_models as models",
        help="Import statement placed in generated methods module",
    )
    parser.add_argument(
        "--models-alias",
        default="models",
        help="Module alias used in generated type annotations (default: models)",
    )
    parser.add_argument(
        "--model-type",
        default="typing.TypedDict",
        help="datamodel-code-generator --output-model-type (default: typing.TypedDict)",
    )
    parser.add_argument(
        "--target-python-version",
        default=None,
        help=(
            "Target Python version for datamodel-code-generator "
            f"(default: runtime Python {_default_target_python_version()})"
        ),
    )
    parser.add_argument(
        "--path-prefix",
        help="Optional OpenAPI path prefix filter (e.g. /api or /shared-spaces)",
    )
    parser.add_argument(
        "--skip-models",
        action="store_true",
        help="Only generate methods and skip datamodel-code-generator",
    )
    parser.add_argument(
        "--skip-methods",
        action="store_true",
        help="Only generate models and skip methods mixin",
    )
    args = parser.parse_args()

    with NoodleClient() as client:
        if args.version:
            source_endpoint, version = "cli-override", args.version
        else:
            source_endpoint, version = detect_server_version(client)

        spec_source, spec_file, spec = download_spec(
            version, args.cache_dir, timeout=client.timeout
        )

    print(f"Version: {version} (from {source_endpoint})")
    print(f"Spec:    {spec_source} ({len(spec.get('paths', {}))} paths)")

    if not args.skip_models:
        generate_models(
            spec_file,
            args.models_output,
            model_type=args.model_type,
            target_python_version=args.target_python_version,
        )
        print(f"Models:  {args.models_output}")

    if not args.skip_methods:
        methods_code = build_methods_module(
            spec,
            models_import=args.models_import,
            models_mod=args.models_alias,
            path_prefix=args.path_prefix,
        )
        args.methods_output.parent.mkdir(parents=True, exist_ok=True)
        args.methods_output.write_text(methods_code, encoding="utf-8")
        print(f"Methods: {args.methods_output}")


if __name__ == "__main__":
    main()

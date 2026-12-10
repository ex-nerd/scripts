import os
from pathlib import Path
from typing import Any, Never, overload

import requests
import yaml
from pydantic import TypeAdapter, ValidationError

from noodle._generated_methods import _GeneratedEndpointsMixin
from noodle.types import NoodleConfig

DEFAULT_TIMEOUT_SECONDS = 30.0


class NoodleClient(_GeneratedEndpointsMixin):
    config_adapter = TypeAdapter(NoodleConfig)

    @overload
    def __init__(
        self,
        *,
        url: str,
        api_key: str,
        profile: Never = ...,
        config_path: Never = ...,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None: ...

    @overload
    def __init__(
        self,
        profile: str | None = None,
        config_path: Path | str | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        *,
        url: Never = ...,
        api_key: Never = ...,
    ) -> None: ...

    def __init__(
        self,
        profile: str | None = None,
        config_path: Path | str | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        *,
        url: str | None = None,
        api_key: str | None = None,
    ) -> None:
        self.timeout = timeout

        env_url = os.environ.get("NOODLE_URL")
        env_key = os.environ.get("NOODLE_KEY")
        env_profile = os.environ.get("NOODLE_PROFILE")
        env_config_path = os.environ.get("NOODLE_CONFIG_PATH")

        has_direct_args = url is not None or api_key is not None
        has_env_creds = env_url is not None or env_key is not None
        has_profile_input = profile is not None or env_profile is not None
        has_config_input = config_path is not None or env_config_path is not None

        if has_direct_args and (url is None or api_key is None):
            raise ValueError(
                "Error: Both 'url' and 'api_key' must be provided when specifying direct credentials."
            )

        if has_env_creds and (not env_url or not env_key):
            raise ValueError(
                "Error: Both 'NOODLE_URL' and 'NOODLE_KEY' environment variables must be set if either is provided."
            )

        if (has_direct_args or has_env_creds) and has_profile_input:
            raise ValueError(
                "Error: Cannot combine direct URL/API key ('url'/'api_key' or 'NOODLE_URL'/'NOODLE_KEY') with a profile ('profile' or 'NOODLE_PROFILE')."
            )

        if has_direct_args and has_env_creds:
            raise ValueError(
                "Error: Cannot combine 'url'/'api_key' constructor arguments with 'NOODLE_URL'/'NOODLE_KEY' environment variables."
            )

        if has_direct_args and config_path is not None:
            raise ValueError(
                "Error: Cannot combine 'url'/'api_key' with 'config_path'."
            )

        if url is not None and api_key is not None:
            self.profile: str | None = None
            self.base_url = url.strip().rstrip("/")
            self.api_key = api_key.strip()
        elif env_url and env_key:
            self.profile = None
            self.base_url = env_url.strip().rstrip("/")
            self.api_key = env_key.strip()
        else:
            if has_config_input and has_env_creds:
                raise ValueError(
                    "Error: Cannot combine config file settings with 'NOODLE_URL'/'NOODLE_KEY'."
                )

            self.profile = profile if profile is not None else env_profile

            resolved_path = next(
                filter(
                    Path.is_file,
                    (
                        Path(p)
                        for p in (
                            config_path,
                            env_config_path,
                            Path.cwd() / ".noodle-config.yml",
                            Path.home() / ".config/noodle-config.yml",
                        )
                        if p
                    ),
                ),
                None,
            )
            if not resolved_path:
                raise ValueError("Error: Noodle Client config file not found")

            with resolved_path.open(encoding="utf-8") as f:
                raw_data = yaml.safe_load(f) or {}

            try:
                all_configs: NoodleConfig = NoodleClient.config_adapter.validate_python(
                    raw_data
                )
            except ValidationError:
                raise

            if not all_configs:
                raise ValueError("Error: No profiles found in noodle config file")

            if not self.profile:
                self.profile = next(iter(all_configs))

            if self.profile not in all_configs:
                raise ValueError(
                    f"Error: Profile '{self.profile}' not found in {resolved_path}"
                )

            config = all_configs[self.profile]
            self.base_url = config["url"].rstrip("/")
            self.api_key = config["key"]

        if not self.base_url or not self.api_key:
            target = (
                f"profile '{self.profile}'" if self.profile else "direct credentials"
            )
            raise ValueError(f"Error: Missing 'url' or 'key' for {target}.")

        self.session = requests.Session()
        self.session.headers.update(
            {
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
            }
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        **kwargs: Any,
    ) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)

        response = self.session.request(method, url, params=params, json=json, **kwargs)
        response.raise_for_status()

        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request("GET", path, params=params, **kwargs)

    def post(
        self,
        path: str,
        json: Any = None,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request("POST", path, params=params, json=json, **kwargs)

    def patch(
        self,
        path: str,
        json: Any = None,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request("PATCH", path, params=params, json=json, **kwargs)

    def put(
        self,
        path: str,
        json: Any = None,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request("PUT", path, params=params, json=json, **kwargs)

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> NoodleClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

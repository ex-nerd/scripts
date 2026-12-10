import os
from typing import Any

import requests
import yaml
from pydantic import TypeAdapter, ValidationError

from noodle.types import NoodleConfig


class NoodleClient:
    config_adapter = TypeAdapter(NoodleConfig)

    def __init__(self, config_key: str) -> None:
        config_path = os.path.expanduser("~/.config/immich/auth.yml")

        # 1. Load configuration from ~/.config/immich/auth.yml
        if not os.path.exists(config_path):
            raise ValueError(f"Error: Config file not found at {config_path}")

        with open(config_path) as f:
            raw_data = yaml.safe_load(f) or {}

        try:
            all_configs: NoodleConfig = NoodleClient.config_adapter.validate_python(
                raw_data
            )
        except ValidationError as e:
            raise ValidationError("Invalid YAML structure for config") from e

        if config_key not in all_configs:
            raise ValueError(
                f"Error: Gallery '{config_key}' not found in {config_path}"
            )

        config = all_configs[config_key] or {}

        self.base_url: str = config.get("url", "").rstrip("/")
        self.api_key: str = config.get("key", "")

        if not self.base_url or not self.api_key:
            raise ValueError(
                f"Error: Missing 'url' or 'key' for '{config_key}' in config file."
            )

        self.headers: dict[str, str] = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
        }

    def get(self, path: str, **kwargs: Any) -> Any:
        response = requests.get(
            f"{self.base_url}/{path}", headers=self.headers, **kwargs
        )
        response.raise_for_status()
        return response.json()

    def post(self, path: str, **kwargs: Any) -> Any:
        response = requests.post(
            f"{self.base_url}/{path}", headers=self.headers, **kwargs
        )
        response.raise_for_status()
        return response.json()

    def patch(self, path: str, **kwargs: Any) -> Any:
        response = requests.patch(
            f"{self.base_url}/{path}", headers=self.headers, **kwargs
        )
        response.raise_for_status()
        return response.json()

    def put(self, path: str, **kwargs: Any) -> Any:
        response = requests.put(
            f"{self.base_url}/{path}", headers=self.headers, **kwargs
        )
        response.raise_for_status()
        return response.json()

    def me(self) -> dict:
        return self.get("users/me")

    def user_groups(self) -> list[dict]:
        return self.get("user-groups")

    def save_user_group(self, user_group_id: str, user_ids: list[str]) -> Any:
        return self.put(
            f"user-groups/{user_group_id}/members", json={"userIds": user_ids}
        )

    def users(self) -> list[dict]:
        return self.get("users")

    def user(self, user_id: str) -> dict:
        return self.get("users", params={"id": user_id})[0]

    def users_as_admin(self) -> list[dict]:
        return self.get("admin/users", params={"withDeleted": "true"})

    def user_as_admin(self, user_id: str) -> dict:
        return self.get("admin/users", params={"id": user_id, "withDeleted": "true"})[0]

    def spaces(self) -> list[dict]:
        return self.get("shared-spaces")

    def space(self, space_id: str) -> dict:
        """Fetch details for a specific shared space."""
        return self.get(f"shared-spaces/{space_id}")

    def update_space_member_role(
        self, space_id: str, user_id: str, role: str = "editor"
    ) -> requests.Response:
        return self.patch(
            f"shared-spaces/{space_id}/members/{user_id}", json={"role": role}
        )

    def add_space_member(
        self, space_id: str, user_id: str, role: str = "editor"
    ) -> requests.Response:
        return self.post(
            f"shared-spaces/{space_id}/members", json={"userId": user_id, "role": role}
        )

    def albums(self) -> list[dict]:
        """Fetch all albums available to the authenticated user."""
        return self.get("albums")

    def space_albums(self, space_id: str) -> list[dict]:
        """Fetch all albums belonging to a specific shared space."""
        return self.get(f"shared-spaces/{space_id}/albums")

    def duplicates(self) -> list[dict]:
        """Fetch all detected duplicate asset groups."""
        return self.get("duplicates")

    def create_stack(self, asset_ids: list[str]) -> dict:
        """Stack assets together; the first ID becomes the primary asset."""
        return self.post("stacks", json={"assetIds": asset_ids})

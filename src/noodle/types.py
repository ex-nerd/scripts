from typing import Literal, TypedDict

SpaceRole = Literal["owner", "editor", "viewer"]


class ServerConfig(TypedDict):
    url: str
    key: str


NoodleConfig = dict[Literal["default"] | str, ServerConfig]

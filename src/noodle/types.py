from typing import TypedDict


class ServerConfig(TypedDict):
    url: str
    key: str


# The top-level type mapping server names to their configs
NoodleConfig = dict[str, ServerConfig]

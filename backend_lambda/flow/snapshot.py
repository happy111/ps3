from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpaceSnapshot:

    backend: list[dict[str, Any]]
    behavior_gap: list[dict[str, Any]]
    five_whys: list[dict[str, Any]]
    red_team: list[dict[str, Any]]
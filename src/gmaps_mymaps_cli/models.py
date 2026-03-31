from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(slots=True)
class PlaceRecord:
    title: str
    category: str
    note: str = ""
    url: str = ""
    tags: str = ""
    comment: str = ""
    icon: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

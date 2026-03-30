from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Optional


@dataclass(slots=True)
class PlaceRecord:
    list_name: str
    title: str
    category: str
    address: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    google_maps_url: str = ""
    note: str = ""
    source_file: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

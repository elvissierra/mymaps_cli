from __future__ import annotations

import csv
from pathlib import Path
from collections import defaultdict
from typing import Iterable

import simplekml

from .models import PlaceRecord


def write_combined_csv(records: Iterable[PlaceRecord], output_path: Path) -> None:
    rows = [r.to_dict() for r in records]
    if not rows:
        raise ValueError("No records to write.")

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_category_csvs(records: Iterable[PlaceRecord], output_dir: Path) -> None:
    grouped: dict[str, list[PlaceRecord]] = defaultdict(list)
    for record in records:
        grouped[record.category].append(record)

    for category, items in grouped.items():
        write_combined_csv(items, output_dir / f"{category}.csv")


def write_kml(records: Iterable[PlaceRecord], output_path: Path) -> None:
    kml = simplekml.Kml()
    folders: dict[str, simplekml.Folder] = {}

    for record in records:
        folder = folders.setdefault(record.category, kml.newfolder(name=record.category.title()))
        pnt = folder.newpoint(name=record.title)
        if record.longitude is not None and record.latitude is not None:
            pnt.coords = [(record.longitude, record.latitude)]
        description_bits = []
        if record.address:
            description_bits.append(f"Address: {record.address}")
        if record.google_maps_url:
            description_bits.append(f"Google Maps: {record.google_maps_url}")
        if record.note:
            description_bits.append(f"Note: {record.note}")
        pnt.description = "\n".join(description_bits)

    kml.save(str(output_path))

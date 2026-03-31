from __future__ import annotations

import csv
from pathlib import Path
from collections import defaultdict
from typing import Iterable

import simplekml

from .models import PlaceRecord

# CSV columns that My Maps expects for import
MYMAPS_COLUMNS = ["Title", "Note", "URL", "Tags", "Comment"]


def write_combined_csv(records: Iterable[PlaceRecord], output_path: Path) -> None:
    records = list(records)
    if not records:
        return

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=MYMAPS_COLUMNS)
        writer.writeheader()
        for r in records:
            writer.writerow({
                "Title": r.title,
                "Note": r.note,
                "URL": r.url,
                "Tags": r.category,
                "Comment": r.comment,
            })


def write_category_csvs(records: Iterable[PlaceRecord], output_dir: Path) -> dict[str, int]:
    grouped: dict[str, list[PlaceRecord]] = defaultdict(list)
    for record in records:
        grouped[record.category].append(record)

    for category, items in grouped.items():
        write_combined_csv(items, output_dir / f"{category}.csv")

    return {cat: len(items) for cat, items in grouped.items()}


def write_kml(records: Iterable[PlaceRecord], output_path: Path) -> None:
    kml = simplekml.Kml()
    folders: dict[str, simplekml.Folder] = {}
    styles: dict[str, simplekml.Style] = {}

    for record in records:
        if record.category not in folders:
            folders[record.category] = kml.newfolder(name=record.category.title())
        if record.category not in styles and record.icon:
            style = simplekml.Style()
            style.iconstyle.icon.href = record.icon
            styles[record.category] = style

        folder = folders[record.category]
        pnt = folder.newpoint(name=record.title)

        if record.category in styles:
            pnt.style = styles[record.category]

        description_bits = []
        if record.url:
            description_bits.append(f"Google Maps: {record.url}")
        if record.note:
            description_bits.append(f"Note: {record.note}")
        pnt.description = "\n".join(description_bits)

    kml.save(str(output_path))

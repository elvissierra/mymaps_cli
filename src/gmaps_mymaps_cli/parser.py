from __future__ import annotations

import csv
from pathlib import Path

from .classify import classify_place
from .models import PlaceRecord


def iter_csv_files(input_path: Path):
    if input_path.is_file() and input_path.suffix.lower() == ".csv":
        yield input_path
        return
    if input_path.is_dir():
        for path in sorted(input_path.rglob("*.csv")):
            yield path


def parse_csv(
    input_path: Path,
    categories: dict[str, dict],
    default_category: str,
) -> list[PlaceRecord]:
    records: list[PlaceRecord] = []
    rules = {cat: info["keywords"] for cat, info in categories.items()}
    icons = {cat: info.get("icon", "") for cat, info in categories.items()}

    for path in iter_csv_files(input_path):
        with path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                title = (row.get("Title") or "").strip()
                if not title:
                    continue

                note = (row.get("Note") or "").strip()
                url = (row.get("URL") or "").strip()
                tags = (row.get("Tags") or "").strip()
                comment = (row.get("Comment") or "").strip()

                category = classify_place(title, note, tags, rules, default_category)
                icon = icons.get(category, "")

                records.append(
                    PlaceRecord(
                        title=title,
                        category=category,
                        note=note,
                        url=url,
                        tags=tags,
                        comment=comment,
                        icon=icon,
                    )
                )

    # Deduplicate by title
    seen: dict[str, PlaceRecord] = {}
    for record in records:
        key = record.title.lower()
        seen.setdefault(key, record)

    return list(seen.values())

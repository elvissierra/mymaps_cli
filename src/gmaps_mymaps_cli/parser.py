from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .classify import classify_place
from .models import PlaceRecord


def _safe_get(value: Any, *keys: str, default=None):
    current = value
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    return current


def _extract_title(payload: dict) -> str:
    return (
        _safe_get(payload, "title")
        or _safe_get(payload, "name")
        or _safe_get(payload, "place", "name")
        or "Untitled place"
    )


def _extract_address(payload: dict) -> str:
    return (
        _safe_get(payload, "address")
        or _safe_get(payload, "location", "address")
        or _safe_get(payload, "place", "address")
        or ""
    )


def _extract_url(payload: dict) -> str:
    return (
        _safe_get(payload, "googleMapsUri")
        or _safe_get(payload, "maps_url")
        or _safe_get(payload, "url")
        or ""
    )


def _extract_lat_lng(payload: dict) -> tuple[float | None, float | None]:
    lat = (
        _safe_get(payload, "latitude")
        or _safe_get(payload, "location", "latitude")
        or _safe_get(payload, "place", "latitude")
    )
    lng = (
        _safe_get(payload, "longitude")
        or _safe_get(payload, "location", "longitude")
        or _safe_get(payload, "place", "longitude")
    )
    return lat, lng


def iter_json_files(input_path: Path):
    if input_path.is_file() and input_path.suffix.lower() == ".json":
        yield input_path
        return

    if input_path.is_dir():
        for path in input_path.rglob("*.json"):
            yield path


def parse_takeout(
    input_path: Path,
    list_name: str,
    categories: dict[str, list[str]],
    default_category: str,
) -> list[PlaceRecord]:
    list_name_norm = list_name.strip().lower()
    records: list[PlaceRecord] = []

    for path in iter_json_files(input_path):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue

        # Flexible handling because Google Takeout structures can vary.
        candidate_items: list[dict] = []

        if isinstance(payload, dict):
            payload_list_name = str(payload.get("name") or payload.get("title") or "").strip().lower()
            if payload_list_name == list_name_norm and isinstance(payload.get("items"), list):
                candidate_items.extend([item for item in payload["items"] if isinstance(item, dict)])

            for key in ("features", "places", "savedPlaces", "entries"):
                value = payload.get(key)
                if payload_list_name == list_name_norm and isinstance(value, list):
                    candidate_items.extend([item for item in value if isinstance(item, dict)])

        elif isinstance(payload, list):
            candidate_items.extend([item for item in payload if isinstance(item, dict)])

        for item in candidate_items:
            title = _extract_title(item)
            address = _extract_address(item)
            lat, lng = _extract_lat_lng(item)
            url = _extract_url(item)
            category = classify_place(title, address, categories, default_category)
            records.append(
                PlaceRecord(
                    list_name=list_name,
                    title=title,
                    address=address,
                    latitude=lat,
                    longitude=lng,
                    google_maps_url=url,
                    category=category,
                    source_file=str(path),
                )
            )

    deduped: dict[tuple[str, str, str], PlaceRecord] = {}
    for record in records:
        key = (record.list_name.lower(), record.title.lower(), record.address.lower())
        deduped.setdefault(key, record)

    return list(deduped.values())

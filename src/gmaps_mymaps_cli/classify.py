from __future__ import annotations

from collections.abc import Mapping


def classify_place(
    title: str,
    note: str,
    tags: str,
    rules: Mapping[str, list[str]],
    default_category: str,
) -> str:
    haystack = f"{title} {note} {tags}".lower()
    for category, keywords in rules.items():
        for keyword in keywords:
            if keyword.lower() in haystack:
                return category
    return default_category

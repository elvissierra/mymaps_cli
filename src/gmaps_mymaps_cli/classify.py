from __future__ import annotations

from collections.abc import Mapping


def classify_place(title: str, address: str, rules: Mapping[str, list[str]], default_category: str) -> str:
    haystack = f"{title} {address}".lower()
    for category, keywords in rules.items():
        for keyword in keywords:
            if keyword.lower() in haystack:
                return category
    return default_category

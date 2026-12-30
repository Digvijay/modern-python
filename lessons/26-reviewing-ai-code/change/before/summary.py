"""Totals per site and species."""

import csv
from pathlib import Path


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def summarise(rows: list[dict[str, str]]) -> dict[tuple[str, str], int]:
    """Add up the counts."""
    totals: dict[tuple[str, str], int] = {}
    for row in rows:
        key = row["site"], row["species"]
        totals[key] = totals.get(key, 0) + int(row["count"])
    return totals

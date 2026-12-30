"""Add up bird sightings per site."""

import csv
import re
import sys
from collections import Counter
from pathlib import Path


def parse_count(text: str) -> int:
    """Return a whole number such as 41 or 1,200. Any other text raises ValueError."""
    if not re.fullmatch(r"[0-9]+|[1-9][0-9]{0,2}(,[0-9]{3})+", text):
        raise ValueError(f"not a count: {text!r}")
    return int(text.replace(",", ""))


def totals_per_site(path: Path) -> Counter[str]:
    """Return the number of birds per site. A row that cannot be read raises ValueError."""
    totals: Counter[str] = Counter()
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file, restval=""):
            if None in row:
                raise ValueError(f"too many fields: {row}")
            totals[row["site"]] += parse_count(row["count"])
    return totals


if __name__ == "__main__":
    for site, total in totals_per_site(Path(sys.argv[1])).most_common():
        print(f"{site:<10} {total:>6}")

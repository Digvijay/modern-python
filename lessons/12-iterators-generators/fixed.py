import csv
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

RARE = {"bittern", "osprey"}


class Sighting(NamedTuple):
    site: str
    bird: str
    count: int


def read_sightings(path: Path) -> Iterator[Sighting]:
    """Read the file line by line. The result can be used once."""
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            yield Sighting(row["site"], row["bird"], int(row["count"]))


def main() -> None:
    per_site: Counter[str] = Counter()
    rare: list[str] = []
    for sighting in read_sightings(Path(sys.argv[1])):
        per_site[sighting.site] += sighting.count
        if sighting.bird in RARE:
            rare.append(f"{sighting.bird} ({sighting.site})")

    for site, birds in sorted(per_site.items()):
        print(f"{site}: {birds}")
    print("rare birds:", ", ".join(rare) or "none")


main()

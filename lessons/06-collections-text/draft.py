"""Prompt: "Read the sightings of one site from a file such as reeds.csv, one 'bird;count' per line. Volunteers mix upper
and lower case. Add up per species, tell me if nobody saw a heron, and print how many species there were."
"""

from collections import defaultdict
from pathlib import Path

path = Path(__file__).with_name("reeds.csv")
site = path.name.rstrip(".csv")

totals = defaultdict(int)
for line in path.read_text(encoding="utf-8").splitlines():
    bird, count = line.split(";")
    totals[bird.strip().lower()] += int(count)

print(f"site: {site}")
if totals["heron"] == 0:
    print("nobody saw a heron")
print(f"{len(totals)} species: {', '.join(sorted(totals))}")

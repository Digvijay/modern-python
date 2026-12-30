"""Show the first three rows as a preview, then import everything. The file has seven rows."""

import csv
from itertools import islice
from pathlib import Path


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


rows = read_rows(Path(__file__).with_name("sightings.csv"))

print("Preview:")
for row in islice(rows, 3):
    print("  ", row["site"], row["bird"], row["count"])

imported = [int(row["count"]) for row in rows]
print("imported", len(imported), "rows,", sum(imported), "birds")

"""Prompt: "The volunteers' sightings come as a CSV export from an old program. Clean them up: bring the dates into one
format, convert the times to UTC, leave out broken rows, and print JSON for the website."
"""

import csv
import json
import sys
from datetime import datetime, timezone

FORMATS = ["%Y-%m-%d %H:%M", "%m/%d/%Y %H:%M", "%d/%m/%Y %H:%M"]


def parse_time(text):
    """Try the known formats in turn."""
    for pattern in FORMATS:
        try:
            return datetime.strptime(text, pattern).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise ValueError(f"unknown date format: {text}")


def clean(path):
    rows = []
    with open(path, encoding="utf-8", errors="ignore") as file:
        for row in csv.DictReader(file):
            try:
                row["when"] = parse_time(row["when"]).isoformat()
                row["count"] = int(row["count"])
            except ValueError:
                continue
            rows.append(row)
    return rows


for row in clean(sys.argv[1]):
    print(json.dumps(row))

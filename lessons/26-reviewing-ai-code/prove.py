"""One small experiment for each suspicion about the change. Run it with PYTHONPATH=.../change/after"""

import logging
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import summary

logging.disable()


def row(number, count="1", site="North Bay", seen_at="2026-01-10T08:30:00+00:00"):
    return {"report_id": f"P-{number}", "site": site, "species": "owl", "count": count, "seen_at": seen_at}


now = datetime(2026, 1, 12, 9, 0)

print("looked for, not seen:", summary.summarise([row(1, count="0")], now))
print("count left empty    :", summary.summarise([row(2, count="")], now))
print("same reports, twice :", summary.summarise([row(3)], now), summary.summarise([row(3)], now))

seen_at = "2026-01-05T20:00:00-10:00"
age = datetime(2026, 1, 13, 1, 0, tzinfo=UTC) - datetime.fromisoformat(seen_at)
print(f"seen {age} ago, counted:", summary.is_recent(row(4, seen_at=seen_at), datetime(2026, 1, 13, 1, 0)))

print("a correction 40, 4  :", summary.summarise([row(5, count="40"), row(5, count="4")], now))
try:
    summary.summarise([row(6), row(7, count="x")], now)
except ValueError:
    print("next try, repaired  :", summary.summarise([row(6), row(7)], now))
print("seen next month     :", summary.is_recent(row(8, seen_at="2026-02-10T08:30:00+00:00"), now))

with tempfile.TemporaryDirectory(prefix=".scratch-", dir=Path.cwd()) as scratch:
    out = Path(scratch, "out")
    print("a missing file      :", summary.read(Path(scratch, "typo.csv")))
    summary.write({("../elsewhere", "owl"): 1}, out)
    print("outside the folder  :", Path(scratch, "elsewhere.txt").exists())
    try:
        summary.write({}, out)
    except AttributeError as error:
        print("a quiet week        :", error)

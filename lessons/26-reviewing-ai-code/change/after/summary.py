"""Weekly totals per site and species, one file for each site."""

import csv
import logging
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)


def read(path: Path) -> list[dict[str, str]]:
    """Read all reports. A file with problems does not stop the run."""
    try:
        with path.open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))
    except Exception:
        logger.warning("Could not read %s", path)
        return []


def new_reports(rows, seen=[]):
    """Leave out reports that appear more than once."""
    fresh = []
    for row in rows:
        if row["report_id"] not in seen:
            seen.append(row["report_id"])
            fresh.append(row)
    return fresh


def is_recent(row: dict[str, str], now: datetime | None = None) -> bool:
    """True if the birds were seen in the last seven days."""
    now = now or datetime.now()
    seen_at = datetime.fromisoformat(row["seen_at"]).replace(tzinfo=None)
    return now - seen_at <= timedelta(days=7)


def summarise(rows: list[dict[str, str]], now: datetime | None = None) -> dict[tuple[str, str], int]:
    """Add up the counts of the last seven days."""
    totals: dict[tuple[str, str], int] = {}
    for row in new_reports(rows):
        count = int(row["count"] or 0)
        if count and is_recent(row, now):
            key = row["site"], row["species"]
            totals[key] = totals.get(key, 0) + count
    return totals


def write(totals: dict[tuple[str, str], int], folder: Path) -> None:
    """Write one text file for each site, and note quiet weeks in runs.log."""
    folder.mkdir(parents=True, exist_ok=True)
    if not totals:
        (folder / "runs.log").append_text(f"{datetime.now():%Y-%m-%d}: nothing new\n")
        return
    for site in {site for site, _ in totals}:
        lines = [f"{species}: {count}" for (place, species), count in totals.items() if place == site]
        (folder / f"{site}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

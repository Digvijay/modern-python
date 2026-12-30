"""Keep sightings in SQLite. This is the only module that knows SQL."""

import sqlite3
from collections.abc import Generator, Iterable
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from birdcount.reports import Sighting

SCHEMA = """
CREATE TABLE IF NOT EXISTS sightings (
    report_id TEXT PRIMARY KEY,
    volunteer TEXT NOT NULL,
    site TEXT NOT NULL,
    species TEXT NOT NULL,
    count INTEGER NOT NULL CHECK (count >= 0),
    seen_at TEXT NOT NULL
) STRICT
"""

# A known report_id is a correction, or the same file again. Both replace the earlier row.
SAVE = """
INSERT INTO sightings (report_id, volunteer, site, species, count, seen_at) VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT (report_id) DO UPDATE SET
    volunteer = excluded.volunteer, site = excluded.site, species = excluded.species,
    count = excluded.count, seen_at = excluded.seen_at
"""

TOTALS = """
SELECT site, species, SUM(count), MAX(seen_at) FROM sightings
WHERE :site IS NULL OR site = :site
GROUP BY site, species
ORDER BY site, species
"""


class Total(NamedTuple):
    site: str
    species: str
    count: int
    last_seen: datetime


@contextmanager
def connect(path: Path, *, create: bool = False) -> Generator[sqlite3.Connection]:
    """Open the database. Without create, a file that does not exist is an error."""
    mode = "rwc" if create else "ro"
    # IMMEDIATE asks for the right to write at the start, so that a second import waits its turn instead of failing.
    with closing(
        sqlite3.connect(f"{path.resolve().as_uri()}?mode={mode}", uri=True, isolation_level="IMMEDIATE", timeout=60)
    ) as db:
        if create:
            db.execute(SCHEMA)
        yield db


def save(db: sqlite3.Connection, sightings: Iterable[Sighting]) -> None:
    """Store all of them or none of them."""
    with db:
        # In UTC and with a fixed length, the order of the text is the order in time, which MAX relies on.
        db.executemany(
            SAVE,
            (
                (s.report_id, s.volunteer, s.site, s.species, s.count, s.seen_at.isoformat(timespec="microseconds"))
                for s in sightings
            ),
        )


def totals(db: sqlite3.Connection, site: str | None = None) -> list[Total]:
    try:
        rows = db.execute(TOTALS, {"site": site})
    except UnicodeEncodeError:
        return []  # a name that is not valid text cannot be in the database
    return [Total(place, species, count, datetime.fromisoformat(last)) for place, species, count, last in rows]

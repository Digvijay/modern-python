"""A small bird count in memory. Nests of rare birds are in it, and are not public."""

import sqlite3
from pathlib import Path

NOTES = Path(__file__).parent.resolve() / "notes"


def open_count() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE sightings (id INTEGER PRIMARY KEY, bird TEXT, place TEXT, public INTEGER)")
    db.executemany(
        "INSERT INTO sightings (bird, place, public) VALUES (?, ?, ?)",
        [("robin", "north bay", 1), ("wren", "old harbour", 1), ("eagle owl", "quarry, third ledge", 0)],
    )
    db.commit()  # so that a later rollback takes back only its own change
    return db

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

MIGRATIONS = [
    "CREATE TABLE sighting (id INTEGER PRIMARY KEY, bird TEXT NOT NULL)",
    "ALTER TABLE sighting ADD COLUMN count INTEGER NOT NULL DEFAULT 1",
    "CREATE INDEX sighting_bird ON sighting (bird)",
]


def migrate(db):
    done = db.execute("PRAGMA user_version").fetchone()[0]
    for number, statement in enumerate(MIGRATIONS[done:], start=done + 1):
        with db:
            db.execute(statement)
            db.execute(f"PRAGMA user_version = {number}")
        print("  applied", number)
    print("  version", db.execute("PRAGMA user_version").fetchone()[0])


with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    for start in ("first start", "second start"):
        print(start)
        with closing(sqlite3.connect(Path(folder, "birds.db"), autocommit=False)) as db:
            migrate(db)

"""Save three sightings, close the database properly, open it again and count them."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def connect(path):
    db = sqlite3.connect(path, autocommit=False)
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS sighting (bird TEXT NOT NULL)")
    return db


def save(path, birds):
    with closing(connect(path)) as db:
        db.executemany("INSERT INTO sighting VALUES (?)", [(bird,) for bird in birds])
        print("saved:", db.execute("SELECT count(*) FROM sighting").fetchone()[0])


with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    path = Path(folder, "birds.db")
    save(path, ["robin", "wren", "owl"])
    with closing(connect(path)) as db:
        print("found:", db.execute("SELECT count(*) FROM sighting").fetchone()[0])

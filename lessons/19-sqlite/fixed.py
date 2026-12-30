import sqlite3
from collections.abc import Iterable
from contextlib import closing
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE site (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, contact TEXT NOT NULL) STRICT;
CREATE TABLE sighting (
    id INTEGER PRIMARY KEY,
    site_id INTEGER NOT NULL REFERENCES site (id),
    bird TEXT NOT NULL,
    count INTEGER NOT NULL CHECK (count >= 0)
) STRICT;
CREATE INDEX sighting_site ON sighting (site_id);
"""


@dataclass(frozen=True)
class SiteTotal:
    name: str
    birds: int


def connect(path: str) -> sqlite3.Connection:
    """Open the database with foreign keys on, and a transaction always open."""
    db = sqlite3.connect(path, autocommit=True)
    db.execute("PRAGMA foreign_keys = ON")  # has no effect inside a transaction
    db.autocommit = False
    return db


def add_sightings(db: sqlite3.Connection, sightings: Iterable[tuple[int, str, int]]) -> None:
    """Add all of them, or none."""
    with db:
        db.executemany("INSERT INTO sighting (site_id, bird, count) VALUES (?, ?, ?)", sightings)


def find_sites(db: sqlite3.Connection, text: str) -> list[tuple[int, str]]:
    with db:
        return db.execute("SELECT id, name FROM site WHERE instr(lower(name), lower(?)) > 0", (text,)).fetchall()


def totals(db: sqlite3.Connection) -> list[SiteTotal]:
    query = """
        SELECT site.name, coalesce(sum(sighting.count), 0)
        FROM site LEFT JOIN sighting ON sighting.site_id = site.id
        GROUP BY site.id ORDER BY site.name
    """
    with db:
        return [SiteTotal(*row) for row in db.execute(query).fetchall()]


with closing(connect(":memory:")) as db:
    with db:
        db.executescript(SCHEMA)
        sites = [("north bay", "ana@birds.example"), ("old mill", "zoe@birds.example")]
        db.executemany("INSERT INTO site (name, contact) VALUES (?, ?)", sites)

    add_sightings(db, [(1, "robin", 3), (2, "wren", 5)])
    try:
        add_sightings(db, [(1, "owl", 2), (12, "heron", 7)])
    except sqlite3.IntegrityError as error:
        print("rejected:", error)

    print("sites with 'mill':", find_sites(db, "mill"))
    print(*totals(db), sep="\n")

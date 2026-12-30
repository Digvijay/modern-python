"""What the bird count can do. There is no HTTP in this file, and no command line."""

import hashlib
import secrets
import sqlite3
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS volunteers (name TEXT PRIMARY KEY, token_hash TEXT NOT NULL UNIQUE) STRICT;
CREATE TABLE IF NOT EXISTS sightings (
    id INTEGER PRIMARY KEY AUTOINCREMENT, volunteer TEXT NOT NULL REFERENCES volunteers (name),
    site TEXT NOT NULL, species TEXT NOT NULL, count INTEGER NOT NULL CHECK (count >= 0),
    verified INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE INDEX IF NOT EXISTS sightings_by_volunteer ON sightings (volunteer);
"""


class Problem(Exception):
    """Something the caller did. The message is written for the caller."""


class Invalid(Problem):
    pass


class NotFound(Problem):
    pass


@dataclass(frozen=True)
class Sighting:
    id: int
    volunteer: str
    site: str
    species: str
    count: int
    verified: bool


@contextmanager
def store(path: str) -> Generator[sqlite3.Connection]:
    """Open the database for one piece of work. Everything is kept, or nothing is."""
    db = sqlite3.connect(path, timeout=5)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(SCHEMA)
        with db:
            yield db
    finally:
        db.close()


def _name(what: str, value: str) -> str:
    value = value.strip()
    if not 1 <= len(value) <= 80 or not value.isprintable():
        raise Invalid(f"{what} must have 1 to 80 printable characters")
    return value


def _count(value: int) -> int:
    if type(value) is not int or not 0 <= value <= 1_000_000:
        raise Invalid("count must be a whole number from 0 to 1000000")
    return value


def checked(site: str, species: str, count: int) -> tuple[str, str, int]:
    """The values of a sighting, tidied. Raises Invalid. Needs no database."""
    return _name("site", site), _name("species", species), _count(count)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8", "replace")).hexdigest()


def add_volunteer(db: sqlite3.Connection, name: str) -> str:
    """Return the new volunteer's token. We keep only its hash, so this is the only chance to see it."""
    name, token = _name("name", name), secrets.token_urlsafe(24)
    try:
        db.execute("INSERT INTO volunteers VALUES (?, ?)", (name, _hash(token)))
    except sqlite3.IntegrityError:
        raise Invalid(f"there is already a volunteer called {name}") from None
    return token


def volunteer_with(db: sqlite3.Connection, token: str) -> str | None:
    row = db.execute("SELECT name FROM volunteers WHERE token_hash = ?", (_hash(token),)).fetchone()
    return row[0] if row else None


def add(db: sqlite3.Connection, volunteer: str, site: str, species: str, count: int) -> Sighting:
    values = (volunteer, *checked(site, species, count))
    try:
        cursor = db.execute("INSERT INTO sightings (volunteer, site, species, count) VALUES (?, ?, ?, ?)", values)
    except sqlite3.IntegrityError:
        raise Invalid(f"there is no volunteer called {volunteer}") from None
    assert cursor.lastrowid is not None
    return Sighting(cursor.lastrowid, *values, verified=False)


def add_many(db: sqlite3.Connection, volunteer: str, rows: Sequence[tuple[str, str, int]]) -> int:
    """Add all rows or none. It takes a finished list: waiting for input here would lock the database for others."""
    return len([add(db, volunteer, *row) for row in rows])


def _sighting(row: tuple) -> Sighting:
    return Sighting(*row[:5], verified=bool(row[5]))


def own(db: sqlite3.Connection, volunteer: str) -> list[Sighting]:
    if not db.execute("SELECT 1 FROM volunteers WHERE name = ?", (volunteer,)).fetchone():
        raise NotFound(f"there is no volunteer called {volunteer}")
    rows = db.execute("SELECT * FROM sightings WHERE volunteer = ? ORDER BY id", (volunteer,))
    return [_sighting(row) for row in rows]


def find(db: sqlite3.Connection, volunteer: str, sighting_id: int) -> Sighting:
    """The volunteer's own sighting. Somebody else's does not exist, as far as this function tells."""
    row = None
    if 0 < sighting_id < 2**63:  # SQLite has no larger numbers
        query = "SELECT * FROM sightings WHERE id = ? AND volunteer = ?"
        row = db.execute(query, (sighting_id, volunteer)).fetchone()
    if row is None:
        raise NotFound(f"you have no sighting {sighting_id}")
    return _sighting(row)


def correct(db: sqlite3.Connection, volunteer: str, sighting_id: int, count: int) -> Sighting:
    """Change the count of an own sighting. It has to be verified again afterwards."""
    find(db, volunteer, sighting_id)
    db.execute(
        "UPDATE sightings SET count = ?, verified = 0 WHERE id = ? AND volunteer = ?",
        (_count(count), sighting_id, volunteer),
    )
    return find(db, volunteer, sighting_id)

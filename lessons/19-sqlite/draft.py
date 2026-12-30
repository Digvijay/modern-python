"""Prompt: "Store the bird count in SQLite. Use the transaction style that the Python documentation recommends, and foreign
keys, so that no sighting can belong to an unknown site. I need: add a sighting, search sites by name, totals per site."
"""

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS site (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, contact TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sighting (
    id INTEGER PRIMARY KEY,
    site_id INTEGER NOT NULL REFERENCES site (id),
    bird TEXT NOT NULL,
    count INTEGER NOT NULL
);
"""


def connect(path):
    db = sqlite3.connect(path, autocommit=False)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


def add_sighting(db, site_id, bird, count):
    with db:
        db.execute("INSERT INTO sighting (site_id, bird, count) VALUES (?, ?, ?)", (site_id, bird, count))


def find_sites(db, text):
    return db.execute(f"SELECT id, name FROM site WHERE name LIKE '%{text}%'").fetchall()


def totals(db):
    result = {}
    for site_id, name in db.execute("SELECT id, name FROM site").fetchall():
        row = db.execute("SELECT sum(count) FROM sighting WHERE site_id = ?", (site_id,)).fetchone()
        result[name] = row[0] or 0
    return result


db = connect(":memory:")
with db:
    db.execute("INSERT INTO site (name, contact) VALUES ('north bay', 'ana@birds.example')")
    db.execute("INSERT INTO site (name, contact) VALUES ('old mill', 'zoe@birds.example')")

add_sighting(db, 1, "robin", 3)
add_sighting(db, 2, "wren", 5)
add_sighting(db, 12, "heron", 7)

print("sites with 'mill':", find_sites(db, "mill"))
print("totals:", totals(db))

import sqlite3


def try_orphan(db, label):
    switch = db.execute("PRAGMA foreign_keys").fetchone()[0]
    db.execute("CREATE TABLE site (id INTEGER PRIMARY KEY)")
    db.execute("CREATE TABLE sighting (site_id INTEGER REFERENCES site (id))")
    try:
        db.execute("INSERT INTO sighting VALUES (12)")
        result = "unknown site accepted"
    except sqlite3.IntegrityError as error:
        result = error
    print(f"{label:23} foreign_keys is {switch}: {result}")
    db.close()


db = sqlite3.connect(":memory:")
try_orphan(db, "nothing switched on")

db = sqlite3.connect(":memory:", autocommit=False)
db.execute("PRAGMA foreign_keys = ON")
try_orphan(db, "autocommit=False")

db = sqlite3.connect(":memory:", autocommit=True)
db.execute("PRAGMA foreign_keys = ON")
db.autocommit = False
try_orphan(db, "first True, then False")

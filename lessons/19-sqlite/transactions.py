import sqlite3
from contextlib import closing


def birds():
    return [bird for (bird,) in db.execute("SELECT bird FROM sighting")]


db = sqlite3.connect(":memory:", autocommit=False)
with db:
    db.execute("CREATE TABLE sighting (bird TEXT NOT NULL)")

with db:
    db.execute("INSERT INTO sighting VALUES ('robin')")
print("after a good block:", birds())

try:
    with db:
        db.execute("INSERT INTO sighting VALUES ('wren')")
        print("inside:            ", birds())
        db.execute("INSERT INTO sighting VALUES (NULL)")
except sqlite3.IntegrityError as error:
    print("error:             ", error)
print("after a bad block: ", birds())

print("still open after with:", db.execute("SELECT count(*) FROM sighting").fetchone())
with closing(db):
    pass
try:
    db.execute("SELECT 1")
except sqlite3.ProgrammingError as error:
    print("after closing:     ", error)

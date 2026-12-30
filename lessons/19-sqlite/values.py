import sqlite3
from datetime import UTC, date, datetime

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE loose (count INTEGER)")
db.execute("CREATE TABLE exact (count INTEGER) STRICT")
db.execute("INSERT INTO loose VALUES ('many')")
print("loose:", db.execute("SELECT count, typeof(count) FROM loose").fetchall())
try:
    db.execute("INSERT INTO exact VALUES ('many')")
except sqlite3.IntegrityError as error:
    print("exact:", error)

db.execute("CREATE TABLE visit (day TEXT, seen_at TEXT) STRICT")
seen = datetime(2026, 6, 14, 3, 40, tzinfo=UTC)
db.execute("INSERT INTO visit VALUES (?, ?)", (date(2026, 6, 14).isoformat(), seen.isoformat()))
day, seen_at = db.execute("SELECT day, seen_at FROM visit").fetchone()
print("stored:", day, seen_at)
print("read:  ", date.fromisoformat(day), datetime.fromisoformat(seen_at) == seen)

db.execute("INSERT INTO visit (day) VALUES (?)", (date(2026, 6, 15),))
db.close()

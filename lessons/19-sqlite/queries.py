import sqlite3
from timeit import timeit

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE site (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE sighting (site_id INTEGER, count INTEGER);
    CREATE INDEX sighting_site ON sighting (site_id);
""")
db.executemany("INSERT INTO site (name) VALUES (?)", [(f"site {number}",) for number in range(500)])
db.executemany("INSERT INTO sighting VALUES (?, ?)", [(number % 500 + 1, 1) for number in range(5_000)])


def one_per_site():
    result = {}
    for site_id, name in db.execute("SELECT id, name FROM site").fetchall():
        result[name] = db.execute("SELECT sum(count) FROM sighting WHERE site_id = ?", (site_id,)).fetchone()[0]
    return result


def one_join():
    query = "SELECT name, sum(count) FROM site JOIN sighting ON site_id = site.id GROUP BY site.id"
    return dict(db.execute(query).fetchall())


sent = []
db.set_trace_callback(sent.append)
for function in (one_per_site, one_join):
    sent.clear()
    function()
    print(f"{function.__name__}: {len(sent)} queries")
db.set_trace_callback(None)
print("same result:", one_per_site() == one_join())
print(f"time, one_per_site / one_join: {timeit(one_per_site, number=20) / timeit(one_join, number=20):.1f}")
db.close()

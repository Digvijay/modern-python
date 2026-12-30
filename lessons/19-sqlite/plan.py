import sqlite3
from timeit import timeit

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE sighting (id INTEGER PRIMARY KEY, bird TEXT, count INTEGER)")
rows = [(f"bird {number % 5_000}", number % 9) for number in range(200_000)]
db.executemany("INSERT INTO sighting (bird, count) VALUES (?, ?)", rows)

EXACT = "SELECT sum(count) FROM sighting WHERE bird = 'bird 42'"
START = "SELECT sum(count) FROM sighting WHERE bird LIKE 'bird 42%'"
CHANGED = "SELECT sum(count) FROM sighting WHERE lower(bird) = 'bird 42'"


def plan(query):
    return db.execute("EXPLAIN QUERY PLAN " + query).fetchone()[3]


def measure(query):
    return timeit(lambda: db.execute(query).fetchone(), number=20)


print("no index:  ", plan(EXACT))
before = measure(EXACT)
db.execute("CREATE INDEX sighting_bird ON sighting (bird)")
print("with index:", plan(EXACT))
after = measure(EXACT)
print("with lower:", plan(CHANGED))
print("with LIKE: ", plan(START))
db.execute("CREATE INDEX sighting_any_case ON sighting (bird COLLATE NOCASE)")
print("no case:   ", plan(START))
print("more than 100 times faster with the index:", before / after > 100)
db.close()

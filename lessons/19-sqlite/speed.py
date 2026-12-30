import sqlite3
import time
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

INSERT = "INSERT INTO sighting VALUES (?, ?)"


def commit_each(db, rows):
    for row in rows:
        with db:
            db.execute(INSERT, row)


def one_transaction(db, rows):
    with db:
        for row in rows:
            db.execute(INSERT, row)


def executemany(db, rows):
    with db:
        db.executemany(INSERT, rows)


def seconds(insert, path, count):
    rows = [("robin", number) for number in range(count)]
    with closing(sqlite3.connect(path, autocommit=False)) as db:
        with db:
            db.execute("DROP TABLE IF EXISTS sighting")
            db.execute("CREATE TABLE sighting (bird TEXT, count INTEGER)")
        start = time.perf_counter()
        insert(db, rows)
        return time.perf_counter() - start


with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    path = Path(folder, "birds.db")
    ratio = seconds(commit_each, path, 200) / seconds(one_transaction, path, 200)
    print(f"200 rows in a file: a commit per row takes {ratio:.0f} times as long as one transaction")

loop, many = (min(seconds(insert, ":memory:", 200_000) for _ in range(5)) for insert in (one_transaction, executemany))
print(f"200,000 rows in memory: a loop with execute takes {loop / many:.1f} times as long as executemany")

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Tally:
    bird: str
    count: int


def as_tally(cursor, row):
    return Tally(**{column[0]: value for column, value in zip(cursor.description, row, strict=True)})


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE tally (bird TEXT PRIMARY KEY, count INTEGER NOT NULL) STRICT")
upsert = """
    INSERT INTO tally (bird, count) VALUES (:bird, :count)
    ON CONFLICT (bird) DO UPDATE SET count = count + excluded.count
    RETURNING count
"""
for bird, count in [("robin", 3), ("wren", 2), ("robin", 4)]:
    new_count = db.execute(upsert, {"bird": bird, "count": count}).fetchone()[0]
    print(f"{bird}: +{count} makes {new_count}")
db.commit()

db.row_factory = as_tally
print(db.execute("SELECT count, bird FROM tally ORDER BY bird").fetchall())
db.close()

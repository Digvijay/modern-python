import sqlite3
import time
from pathlib import Path
from tempfile import TemporaryDirectory


def attempt(label, action):
    start = time.perf_counter()
    try:
        action()
        result = "ok"
    except sqlite3.OperationalError as error:
        result = f"{error} ({error.sqlite_errorname})"
    print(f"  {label}: {result}, after {time.perf_counter() - start:.0f} s")


def open_two(path, mode):
    setup = sqlite3.connect(path, autocommit=True)
    print("journal mode:", setup.execute(f"PRAGMA journal_mode = {mode}").fetchone()[0])
    setup.execute("CREATE TABLE sighting (bird TEXT)")
    setup.close()
    return [sqlite3.connect(path, autocommit=False, timeout=1) for _ in range(2)]


INSERT = "INSERT INTO sighting VALUES ('robin')"
with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    for mode in ("delete", "wal"):
        ana, ben = open_two(Path(folder, f"{mode}.db"), mode)
        ana.execute(INSERT)
        attempt("Ben writes while Ana's transaction is open", lambda: ben.execute(INSERT))
        ana.commit()

        ben.execute("SELECT count(*) FROM sighting").fetchall()
        ana.execute(INSERT)
        attempt("Ana commits while Ben has only read", ana.commit)
        attempt("Ben writes after reading", lambda: ben.execute(INSERT))
        ana.close()
        ben.close()

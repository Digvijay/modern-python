"""Read one large file in three ways. Compare the peak memory, and the wait for the first row."""

import time
import tracemalloc
from pathlib import Path
from tempfile import TemporaryDirectory

ROWS = 300_000


def as_list(path):
    with open(path) as file:
        return [line.strip().split(",") for line in file]


def looks_lazy(path):
    with open(path) as file:
        lines = file.readlines()
    for line in lines:
        yield line.strip().split(",")


def lazy(path):
    with open(path) as file:
        for line in file:
            yield line.strip().split(",")


def peak_megabytes(reader, path):
    tracemalloc.start()
    birds = sum(int(row[2]) for row in reader(path))
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert birds == ROWS * 3
    return peak / 1_000_000


def wait_for_first(reader, path):
    start = time.perf_counter()
    next(iter(reader(path)))
    return (time.perf_counter() - start) * 1000


# The folder is made in the current folder and removed again at the end.
with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    path = Path(folder, "big.csv")
    path.write_text("north bay,robin,3\n" * ROWS)
    print(f"file: {path.stat().st_size / 1_000_000:.1f} MB")
    for reader in (as_list, looks_lazy, lazy):
        print(f"{reader.__name__:10}  peak {peak_megabytes(reader, path):6.2f} MB", end="")
        print(f"   first row after {wait_for_first(reader, path):6.1f} ms")

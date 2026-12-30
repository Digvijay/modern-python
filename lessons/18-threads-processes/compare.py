"""Run one waiting job and one computing job in four ways. Prints how many times faster each is than a plain loop."""

import sys
import time
from collections.abc import Callable
from concurrent.futures import InterpreterPoolExecutor, ProcessPoolExecutor, ThreadPoolExecutor

WORKERS = 4
JOBS = range(8)


def wait(job: int) -> int:
    time.sleep(0.25)
    return job


def compute(job: int) -> int:
    x, hits = job + 1, 0
    for _ in range(1_500_000):
        x = (x * 1_103_515_245 + 12_345) % 2_147_483_648
        if x % 7 == 0:
            hits += 1
    return hits


def seconds(work: Callable[[int], int], kind=None) -> float:
    """The better of two runs, because other programs disturb a measurement. Starting the workers counts too."""
    runs = []
    for _ in range(2):
        start = time.perf_counter()
        if kind is None:
            for job in JOBS:
                work(job)
        else:
            with kind(WORKERS) as pool:
                list(pool.map(work, JOBS))
        runs.append(time.perf_counter() - start)
    return min(runs)


if __name__ == "__main__":
    build = "with the GIL" if sys._is_gil_enabled() else "without the GIL"
    waiting, computing = seconds(wait), seconds(compute)
    print(f"Python {sys.version.split()[0]} {build}. The computing job in a plain loop: {computing:.1f} s")
    print(f"{WORKERS} workers      waiting  computing")
    for kind in (ThreadPoolExecutor, InterpreterPoolExecutor, ProcessPoolExecutor):
        name = kind.__name__.removesuffix("PoolExecutor")
        print(f"{name:<12} {waiting / seconds(wait, kind):6.1f} x {computing / seconds(compute, kind):8.1f} x")

"""Many small jobs: what does it cost to hand them over one at a time? Prints how many times faster than a loop."""

import time
from concurrent.futures import InterpreterPoolExecutor, ProcessPoolExecutor

WORKERS = 4


def small(rounds: int) -> int:
    total = 0
    for number in range(rounds):
        total += number * number % 7
    return total


def best_of_three(work) -> float:
    runs = []
    for _ in range(3):
        start = time.perf_counter()
        work()
        runs.append(time.perf_counter() - start)
    return min(runs)


def compare(jobs: list[int]) -> None:
    loop = best_of_three(lambda: [small(job) for job in jobs])
    print(f"{len(jobs)} jobs of {loop / len(jobs) * 1000:.2f} milliseconds")
    for name, kind, chunk in (
        ("processes, one job at a time", ProcessPoolExecutor, 1),
        ("processes, chunksize=100", ProcessPoolExecutor, 100),
        ("interpreters, one job at a time", InterpreterPoolExecutor, 1),
    ):
        with kind(WORKERS) as pool:
            list(pool.map(small, [1] * WORKERS))  # start the workers before the clock runs
            seconds = best_of_three(lambda pool=pool, chunk=chunk: list(pool.map(small, jobs, chunksize=chunk)))
        print(f"  {name:<32}{loop / seconds:.1f} x")


if __name__ == "__main__":
    compare([10_000] * 3_000)
    compare([1_000] * 6_000)

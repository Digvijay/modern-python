"""How much computing time does one thread need? Prints seconds of CPU time, the best of seven runs."""

import sys
import time


def numbers() -> None:
    x = 1
    for _ in range(1_000_000):
        x = (x * 1_103_515_245 + 12_345) % 2_147_483_648


def objects() -> None:
    names = [f"site {number % 500}" for number in range(200_000)]
    counts: dict[str, list[int]] = {}
    for position, name in enumerate(names):
        counts.setdefault(name, []).append(position)
    sorted((len(places), name) for name, places in counts.items())


def best(work) -> float:
    runs = []
    for _ in range(7):
        start = time.process_time()
        work()
        runs.append(time.process_time() - start)
    return min(runs)


build = "with the GIL   " if sys._is_gil_enabled() else "without the GIL"
print(f"{build}  numbers {best(numbers):.3f} s  objects {best(objects):.3f} s")

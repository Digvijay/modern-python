"""Compares start-up times. Each program runs nine times; the fastest run counts."""

import subprocess
import sys
import time

PROGRAMS = {
    "an empty program": "pass",
    "import httpx": "import httpx",
    "lazy import httpx": "lazy import httpx",
    "lazy import, then use it": "lazy import httpx; httpx.Client",
}


def fastest(code: str) -> float:
    times = []
    for _ in range(9):
        start = time.perf_counter()
        subprocess.run([sys.executable, "-c", code], check=True)
        times.append(time.perf_counter() - start)
    return min(times)


if __name__ == "__main__":
    times = {name: fastest(code) for name, code in PROGRAMS.items()}
    for name, seconds in times.items():
        print(f"{name:26}{seconds / times['an empty program']:5.1f}")

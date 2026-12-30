"""Starts small programs five times each and compares the best times."""

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent


def best(*arguments):
    times = []
    for _ in range(5):
        start = time.perf_counter()
        subprocess.run([sys.executable, *arguments], check=True, stdout=subprocess.DEVNULL)
        times.append(time.perf_counter() - start)
    return min(times)


nothing = best("-c", "pass")
print(f"eager.py --help {best(HERE / 'eager.py', '--help') / nothing:5.1f} times an empty program")
print(f"lazy.py --help  {best(HERE / 'lazy.py', '--help') / nothing:5.1f} times an empty program")

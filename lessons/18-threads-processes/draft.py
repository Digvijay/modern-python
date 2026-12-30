"""Prompt: "My script simulates 16 sites one after another, and that takes too long. Make it run in parallel with
threads, and print the total number of missed birds at the end."
"""

import time
from concurrent.futures import ThreadPoolExecutor

from work import SITES, missed_birds

totals = {"birds": 0, "sites": 0}


def process_site(site):
    """Simulate one site and add the result to the totals."""
    totals["birds"] += missed_birds(site)
    totals["sites"] += 1


start = time.perf_counter()
with ThreadPoolExecutor(max_workers=8) as pool:
    pool.map(process_site, SITES)

print(f"{totals['birds']} birds missed at {totals['sites']} sites")
print(f"done in {time.perf_counter() - start:.1f} seconds with 8 threads")

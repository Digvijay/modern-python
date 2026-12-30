"""The script as it was before anybody made it parallel."""

import time

from work import SITES, missed_birds

birds = sites = 0
start = time.perf_counter()
for site in SITES:
    try:
        birds += missed_birds(site)
        sites += 1
    except ValueError as error:
        print("skipped:", error)

print(f"{birds} birds missed at {sites} sites")
print(f"done in {time.perf_counter() - start:.1f} seconds in a plain loop")

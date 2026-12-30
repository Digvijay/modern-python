"""The work of this lesson: for each site, simulate the day many times and estimate how many birds nobody saw."""

import random

SITES = {f"site {number:02}": 40 + 7 * number for number in range(1, 16)} | {"site 16": 0}  # nobody went to 16
ROUNDS = 30_000


def missed_birds(site: str) -> int:
    """Pure computing: no waiting, no files, no network. Raises ValueError for a site without a count."""
    counted = SITES[site]
    if counted < 1:
        raise ValueError(f"{site} has no count")
    chance = random.Random(site)
    missed = 0
    for _ in range(ROUNDS):
        for _ in range(counted):
            if chance.random() < 0.2:
                missed += 1
    return round(missed / ROUNDS)

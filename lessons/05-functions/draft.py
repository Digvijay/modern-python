"""Prompt: "Write helpers for a bird count. Record a sighting with a bird, how many and the time. Volunteers may start
their own list. Also give me three filters: at least 1, at least 5 and at least 10 birds."
"""

import time
from datetime import datetime


def record(bird, count=1, at=datetime.now(), sightings=[]):
    """Add a sighting to the list and return the list."""
    sightings.append((bird, count, at))
    return sightings


filters = {}
for minimum in (1, 5, 10):
    filters[minimum] = lambda count: count >= minimum


ana = record("robin", 3)
time.sleep(1)
ben = record("wren", 7)

print("Ana saw", [bird for bird, _, _ in ana])
print("Ben saw", [bird for bird, _, _ in ben])
print("seconds between them:", (ben[-1][2] - ana[0][2]).total_seconds())
print("is 7 at least 5?", filters[5](7))
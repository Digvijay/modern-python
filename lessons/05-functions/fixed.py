import time
from collections.abc import Callable
from datetime import datetime

type Sighting = tuple[str, int, datetime]


def record(
    bird: str, count: int = 1, *, at: datetime | None = None, sightings: list[Sighting] | None = None
) -> list[Sighting]:
    """Return a new list: the given sightings, if any, and this one."""
    return [*(sightings or []), (bird, count, at or datetime.now())]


def at_least(minimum: int) -> Callable[[int], bool]:
    return lambda count: count >= minimum


filters = {minimum: at_least(minimum) for minimum in (1, 5, 10)}


ana = record("robin", 3)
time.sleep(1)
ben = record("wren", 7)

print("Ana saw", [bird for bird, _, _ in ana])
print("Ben saw", [bird for bird, _, _ in ben])
print("seconds between them:", round((ben[-1][2] - ana[0][2]).total_seconds()))
print("is 7 at least 5?", filters[5](7))
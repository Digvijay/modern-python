import tracemalloc
from dataclasses import dataclass


@dataclass
class Sighting:
    bird: str
    count: int


@dataclass(slots=True)
class SlimSighting:
    bird: str
    count: int


def measure(label, work):
    tracemalloc.start()
    result = work()
    size, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label:<20} kept {size / 1_000_000:5.1f} MB, peak {peak / 1_000_000:5.1f} MB")
    return result


N = 100_000
measure("Sighting", lambda: [Sighting("robin", 1) for _ in range(N)])
measure("SlimSighting", lambda: [SlimSighting("robin", 1) for _ in range(N)])
measure("sum of a list", lambda: sum([number * 2 for number in range(N)]))
measure("sum of a generator", lambda: sum(number * 2 for number in range(N)))

tracemalloc.start()
report = [Sighting("robin", 1) for _ in range(N)]
top = tracemalloc.take_snapshot().statistics("lineno")[0]
print("most memory from line", top.traceback[0].lineno)

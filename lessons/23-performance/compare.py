"""Times three versions of summarise() on the same rows. The best of three runs counts."""

from functools import partial
from timeit import repeat

import before
import draft
import fixed
from data import known_species, report_rows

rows, species = report_rows(), known_species()
baseline = 0.0
for version in (before, draft, fixed):
    best = min(repeat(partial(version.summarise, rows, species), number=1, repeat=3))
    baseline = baseline or best
    totals, unknown = version.summarise(rows, species)
    print(f"{version.__name__:<7} {baseline / best:6.1f} times as fast, {len(unknown)} unknown rows")

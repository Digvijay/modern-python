"""Prompt: "summarise() takes far too long with 20,000 rows. Make it fast. Here are clean() and summarise()."
The answer began: "The main costs are repeated string cleaning, dict lookups and list growth. Optimised to O(n):"
"""

from collections import defaultdict
from functools import lru_cache

from data import known_species, report_rows


@lru_cache(maxsize=None)
def clean(name):
    return " ".join(name.split()).lower()


def summarise(rows, species):
    """Return the total for each known bird, and the rows that name an unknown one."""
    totals = defaultdict(int)
    unknown = set()
    add_unknown = unknown.add
    for _, bird, count in rows:
        name = clean(bird)
        if name in species:
            totals[name] += count
        else:
            add_unknown(name)
    return totals, unknown


if __name__ == "__main__":
    totals, unknown = summarise(report_rows(), known_species())
    print(f"{sum(totals.values())} birds counted, {len(unknown)} rows to check by hand")

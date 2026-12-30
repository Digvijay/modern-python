"""Makes up the same 20,000 report rows on every run."""

import random


def known_species():
    return [f"species {number}" for number in range(3_000)]


def report_rows(size=20_000):
    dice = random.Random(2027)
    rows = []
    for number in range(size):
        species = dice.randrange(3_030)  # one row in a hundred names a bird we do not know
        spaces = " " * dice.randint(1, 5)
        rows.append((f"volunteer {number % 900}", f" Species{spaces}{species}", dice.randint(1, 9)))
    return rows

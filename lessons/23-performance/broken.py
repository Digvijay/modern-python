"""Pairs each sighting with the next one, to find birds seen twice in a row. An assistant suggests a cache."""

from data import report_rows


def clean(name):
    return " ".join(name.split()).lower()


def repeats(rows):
    found = 0
    while len(rows) > 1:
        first, second = rows[0], rows[1]
        if clean(first[1]) == clean(second[1]):
            found += 1
        rows = rows[1:]
    return found


print("seen twice in a row:", repeats(report_rows()))

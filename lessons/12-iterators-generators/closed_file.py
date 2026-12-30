from pathlib import Path

FILE = Path(__file__).with_name("sightings.csv")


def too_late(path):
    with open(path) as file:
        return (line.strip() for line in file)


def in_time(path):
    with open(path) as file:
        yield from (line.strip() for line in file)


for reader in (too_late, in_time):
    try:
        print(reader.__name__, "->", next(reader(FILE)))
    except ValueError as error:
        print(reader.__name__, "-> ValueError:", error)

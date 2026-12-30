class ImportFailed(Exception):
    pass


def parse(row):
    bird, count = row.split(",")
    try:
        return bird, int(count)
    except ValueError as error:
        raise ImportFailed(f"no number for {bird}") from error


for number, row in enumerate(["robin,3", "teal,many"], start=1):
    try:
        parse(row)
    except ImportFailed as error:
        error.add_note(f"in row {number} of marsh.csv")
        raise

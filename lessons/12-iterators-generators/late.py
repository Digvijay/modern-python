from pathlib import Path


def read(path):
    if not Path(path).exists():
        raise FileNotFoundError(path)
    with open(path) as file:
        yield from file


def read_checked(path):
    if not Path(path).exists():
        raise FileNotFoundError(path)

    def lines():
        with open(path) as file:
            yield from file

    return lines()


for reader in (read, read_checked):
    print(reader.__name__)
    try:
        lines = reader("missing.csv")
        print("  no complaint at the call")
        next(lines)
    except FileNotFoundError as error:
        print("  FileNotFoundError:", error)

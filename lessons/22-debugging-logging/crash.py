KNOWN = {"robin": "small", "wren": "small", "heron": "large"}


class ReportError(Exception):
    """A report that cannot be used."""


def size_of(bird):
    return KNOWN[bird]


def parse_line(number, line):
    bird, count = line.split(";")
    try:
        return size_of(bird), int(count)
    except KeyError as error:
        raise ReportError(f"line {number}: unknown bird {bird!r}") from error


def main():
    for number, line in enumerate(["robin; 3", "hreon; 1"], start=1):
        print(parse_line(number, line))


main()

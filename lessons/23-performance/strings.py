"""Builds one text of 50,000 lines in four ways and compares the times."""

from timeit import repeat

LINES = 50_000


def join_list():
    return "".join(["robin; 3\n" for _ in range(LINES)])


def join_generator():
    return "".join("robin; 3\n" for _ in range(LINES))


def add_to_local():
    text = ""
    for _ in range(LINES):
        text += "robin; 3\n"
    return text


class Report:
    def __init__(self):
        self.text = ""

    def add_to_attribute(self):
        for _ in range(LINES):
            self.text += "robin; 3\n"
        return self.text


def best(function):
    return min(repeat(function, number=1, repeat=5))


baseline = best(join_list)
for name, function in {
    "join of a list": join_list,
    "join of a generator": join_generator,
    "+= on a local name": add_to_local,
    "+= on an attribute": lambda: Report().add_to_attribute(),
}.items():
    print(f"{name:<20} {best(function) / baseline:7.1f}")

from collections.abc import Iterable, Sequence


def total_of_list(counts: list[float]) -> float:
    return sum(counts)


def total(counts: Iterable[float]) -> float:
    return sum(counts)


def capitals(birds: Sequence[str]) -> list[str]:
    return [bird.title() for bird in birds]


whole_numbers = [3, 7]
print(total_of_list(whole_numbers))
print(total(whole_numbers))
print(capitals(["wren", "robin"]))
print(capitals("wren"))

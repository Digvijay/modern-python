from typing import TypeIs, cast


def is_count(value: object) -> TypeIs[int]:
    return isinstance(value, int | str)


def twice(value: object) -> int:
    if is_count(value):
        return value * 2
    return 0


def twice_with_cast(value: object) -> int:
    return cast(int, value) * 2


print(twice(12), twice("12"))
print(twice_with_cast(12), twice_with_cast("12"))

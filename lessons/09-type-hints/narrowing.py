def next_year(count: int | None) -> int:
    return count + 1


def describe(count: int | None) -> str:
    if count is None:
        return "not counted"
    return f"{count} seen"


def describe_short(count: int | None) -> str:
    return f"{count} seen" if count else "not counted"


for count in (3, 0, None):
    print(f"{count}: {describe(count)} / {describe_short(count)}")

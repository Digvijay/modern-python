def untyped():
    return 1 + "one"


def letters(text: str) -> int:
    value = text.strip()
    value = len(value)
    return value


def first_bird(birds: list[str]) -> str:
    return birds[0] if birds else None

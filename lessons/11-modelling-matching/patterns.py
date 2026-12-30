def kind(value):
    match value:
        case None | "":
            return "nothing"
        case bool():
            return "yes or no"
        case int(number) if number < 0:
            return f"below zero: {number}"
        case int() | float():
            return "a number"
        case [first, *rest]:
            return f"a sequence: {first}, then {len(rest)} more"
        case {"bird": str(bird)}:
            return f"a dictionary with the bird {bird}"
        case {}:
            return "some other dictionary"
        case _:
            return "something else"


for value in ("", True, -3, 2.5, [7, 8, 9], ("wren",), {"bird": "robin", "count": 2}, {"count": 2}, "wren"):
    print(f"{value!r:32} {kind(value)}")

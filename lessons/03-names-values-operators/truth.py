for value in (0, 0.0, "", [], {}, None, "0", "False", [0], -1):
    print(f"{value!r:>8} {bool(value)}")

print(True + True, sum([True, False, True]))

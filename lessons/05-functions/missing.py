MISSING = sentinel("MISSING")
birds = {"robin": 3, "owl": None}  # None: we looked, and could not count


def lookup(bird, default=MISSING):
    if bird in birds:
        return birds[bird]
    if default is MISSING:
        raise LookupError(f"nobody has reported a {bird}")
    return default


print(lookup("owl"))
print(lookup("heron", default=None))
print(MISSING)
try:
    lookup("heron")
except LookupError as error:
    print("LookupError:", error)
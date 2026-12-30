from contextlib import contextmanager, suppress


@contextmanager
def climbing(place):
    print("  fix the rope at", place)
    try:
        yield place.upper()
    finally:
        print("  coil the rope")


with climbing("north face") as name:
    print("  climbing", name)

with suppress(ValueError):
    with climbing("south face"):
        print("  count:", int("many"))
        print("  this line is never reached")
print("both ropes are back in the bag")

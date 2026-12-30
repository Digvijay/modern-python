"""Counts birds. The part for the north bay lives in a file of its own."""

print("running tally.py as", __name__)

total = 0


def add(birds):
    global total
    total += birds


if __name__ == "__main__":
    import north_bay

    north_bay.report()
    print("total:", total)

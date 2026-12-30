def export(rows, /, path, *, header=True, overwrite=False):
    return f"{len(rows)} rows to {path}, header={header}, overwrite={overwrite}"


print(export(["robin"], "birds.csv", overwrite=True))

for call in ('export(["robin"], "birds.csv", True, True)', 'export(rows=["robin"], path="birds.csv")'):
    try:
        eval(call)
    except TypeError as error:
        print(error)


def tally(*counts, **places):
    return sum(counts), places


print(tally(3, 4, 5, north=2, south=1))
numbers, names = [3, 4, 5], {"north": 2, "south": 1}
print(tally(*numbers, **names))
from itertools import batched, chain, count, groupby, islice, pairwise

birds = ["robin", "wren", "owl", "teal", "heron"]
print("batched: ", list(batched(birds, 2)))
print("pairwise:", [later - earlier for earlier, later in pairwise([12, 15, 11, 19])])
print("islice:  ", list(islice(birds, 1, 3)))
print("chain:   ", list(chain(["header"], birds[:2])))
print("count:   ", [f"N{number}" for number in islice(count(100), 3)])

reports = [("bay", 3), ("mill", 2), ("bay", 4)]


def site(report):
    return report[0]


print("groupby, as it comes:", [(name, len(list(group))) for name, group in groupby(reports, key=site)])
print("groupby, sorted:     ", [(name, len(list(group))) for name, group in groupby(sorted(reports), key=site)])
kept = list(groupby(sorted(reports), key=site))
print("groups looked at later:", [(name, list(group)) for name, group in kept])

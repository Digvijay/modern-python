"""The same report, asked for twice. Why is the second one longer?"""

from functools import cache


@cache
def birds_of(site):
    return ["wren", "robin"]


def report(site):
    birds = birds_of(site)
    birds.sort()
    birds.insert(0, site.upper())
    return ", ".join(birds)


print(report("north bay"))
print(report("north bay"))

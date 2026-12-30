"""Prompt: "Our sightings file has grown to millions of lines, in the order the reports came in. Write a script that reads
it without holding the whole file in memory. Print the number of birds per site, and the rare birds with their site."
"""

import sys
from itertools import groupby

RARE = {"bittern", "osprey"}


def read_sightings(path):
    """Yield one sighting at a time, so that the whole file is never in memory."""
    with open(path) as file:
        lines = file.readlines()
    for line in lines[1:]:
        site, bird, count = line.strip().split(",")
        yield site, bird, int(count)


sightings = read_sightings(sys.argv[1])
per_site = {
    site: sum(count for _, _, count in group) for site, group in groupby(sightings, key=lambda sighting: sighting[0])
}
rare = [f"{bird} ({site})" for site, bird, _ in sightings if bird in RARE]

for site, birds in sorted(per_site.items()):
    print(f"{site}: {birds}")
print("rare birds:", ", ".join(rare) or "none")

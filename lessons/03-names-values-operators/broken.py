"""One row per site, one column per day. Two robins were seen at the first site on the first day."""

SITES = 3
DAYS = 2

counts = [[0] * DAYS] * SITES
counts[0][0] += 2

for number, row in enumerate(counts, start=1):
    print(f"site {number}: {row}")

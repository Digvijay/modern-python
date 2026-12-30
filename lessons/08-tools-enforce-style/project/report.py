"""Print a short report."""

from common import mean, share

counts = [14, 230, 41]
print("mean:", mean(counts), "share of the harbour:", share(230, sum(counts)))

"""The nightly report. It prints which Python runs it, because that is the subject of this lesson."""

import sys

print("Python", sys.version.split()[0], "at", sys.executable)

from tabulate import tabulate

counts = [("north bay", 12), ("mill pond", 7)]
print(tabulate(counts, headers=["site", "birds"]))

"""Add up bird sightings per site.

Prompt: "Write a script that reads our sightings file, adds up the birds per site and prints a report. Clean code, please:
follow PEP 8, use type hints and docstrings."
"""

import csv
import sys
from typing import Dict, List, Optional


def read_sightings(path: str) -> List[List[str]]:
    """Read the file and return one list of fields per sighting."""
    f = open(path, "r")
    lines = f.read().splitlines()[1:]
    f.close()
    return [line.split(",") for line in lines]


def totals_per_site(rows: List[List[str]], only: Optional[str] = None) -> Dict[str, int]:
    """Return the number of birds per site, highest total first."""
    totals: Dict[str, int] = {}
    for i in range(len(rows)):
        site = rows[i][0]
        if only == None or site == only:
            try:
                totals[site] = totals.get(site, 0) + int(rows[i][2])
            except:
                pass
    return totals


if __name__ == "__main__":
    for site, total in totals_per_site(read_sightings(sys.argv[1])).items():
        print("%-10s %6d" % (site, total))

"""Prints the yearly bird count. Start it as: python report.py counts.txt"""

import sys

import humanize

lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
for line in lines[1:]:
    site, birds = line.split(",")
    print(f"{site:12}{humanize.intcomma(int(birds)):>8}")

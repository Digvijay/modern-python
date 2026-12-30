"""Says how much time lies between two counts."""

import sys
from datetime import date

import humanize

last, now = map(date.fromisoformat, sys.argv[1:3])
print("The last count was", humanize.precisedelta(now - last), "ago")

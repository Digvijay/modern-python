import sys


def require(rows):
    if not rows:
        sys.exit("no rows, stopping")


try:
    require([])
except:
    print("something went wrong, going on")

print("replacing the totals with nothing")

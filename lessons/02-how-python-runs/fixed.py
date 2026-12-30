"""Prints the sites for the second count. Nothing imports this file."""

import random
import sys

import recount


def main() -> None:
    sites = recount.read_sites(recount.SITES_FILE)
    chosen = recount.busiest(sites, 2)
    print("count again:", chosen)
    print("and also:", recount.surprise(sites, chosen, random.Random(2026)))
    print("httpx is loaded:", "httpx" in sys.modules)


if __name__ == "__main__":
    main()

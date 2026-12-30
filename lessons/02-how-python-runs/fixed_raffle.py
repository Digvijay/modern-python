"""Draws a prize for the volunteers. It uses one function of the repaired module."""

import random

import recount


def main() -> None:
    sites = recount.read_sites(recount.SITES_FILE)
    print("busiest site:", recount.busiest(sites, 1)[0])
    print("winning ticket:", random.randint(1, 1000))


if __name__ == "__main__":
    main()

"""Chooses the sites for the second count. Importing it does nothing else."""

import csv
import random
from collections.abc import Collection
from pathlib import Path

lazy import httpx

SITES_FILE = Path(__file__).with_name("sites.csv")


def read_sites(path: Path) -> dict[str, int]:
    """Return the birds per site. Refuse a file that makes no sense, and say which line."""
    sites: dict[str, int] = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["site", "birds"]:
            raise ValueError(f"{path.name}: the first line must be site,birds")
        for row in reader:
            site, birds = (row["site"] or "").strip(), (row["birds"] or "").strip()
            whole_number = birds.isascii() and birds.isdigit()
            if not site or site in sites or not whole_number or len(row) != 2:
                raise ValueError(f"{path.name}, line {reader.line_num}: need a new site and a whole number")
            sites[site] = int(birds)
    if not sites:
        raise ValueError(f"{path.name}: there are no sites")
    return sites


def busiest(sites: dict[str, int], how_many: int) -> list[str]:
    """Return the sites with the most birds."""
    if not 0 < how_many <= len(sites):
        raise ValueError(f"cannot choose {how_many} of {len(sites)} sites")
    return sorted(sites, key=sites.__getitem__, reverse=True)[:how_many]


def surprise(sites: Collection[str], taken: Collection[str], chance: random.Random) -> str:
    """Return one more site that is not taken yet, chosen with the given source of chance."""
    left = [site for site in sites if site not in taken]
    if not left:
        raise ValueError("every site is taken already")
    return chance.choice(left)


def weather(site: str) -> object:
    """Ask the weather service about a site."""
    response = httpx.get("https://weather.example/today", params={"site": site})
    response.raise_for_status()
    return response.json()

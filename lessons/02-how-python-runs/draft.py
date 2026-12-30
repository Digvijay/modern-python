"""Prompt: "Write a module that picks the busiest sites for a second count, plus one surprise site. It must refuse a
wrong number of sites, and it can ask a web service for the weather at a site. Other scripts will import it."
"""

import csv
import random

import httpx

random.seed(2026)  # the same surprise site on every run

with open("sites.csv", encoding="utf-8") as file:
    SITES = {row["site"]: int(row["birds"]) for row in csv.DictReader(file)}


def busiest(how_many):
    """Return the sites with the most birds."""
    assert 0 < how_many <= len(SITES), "not that many sites"
    return sorted(SITES, key=SITES.get, reverse=True)[:how_many]


def surprise():
    """Return one more site, chosen at random."""
    return random.choice(list(SITES))


def weather(site):
    """Ask the weather service about a site."""
    return httpx.get("https://weather.example/today", params={"site": site}).json()


if __name__ == "__main__":
    print("count again:", busiest(2))
    print("and also:", surprise())

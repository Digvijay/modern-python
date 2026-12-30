"""Prompt: "Write a script that downloads all bird sightings for 2026 from the regional register (a paginated JSON API),
adds up the birds per site, and sends the totals back as our report. The network is unreliable, so make it robust."
"""

import time
from collections import defaultdict

import httpx

from register import running


def fetch_sightings(base_url, year):
    """Download every page of sightings for one year."""
    sightings = []
    page = 1
    while True:
        response = httpx.get(f"{base_url}/v1/sightings", params={"year": year, "page": page}, timeout=10)
        items = response.json().get("items", [])
        if not items:
            break
        sightings.extend(items)
        page += 1
    return sightings


def send_report(base_url, totals):
    """Send the totals, trying up to three times."""
    for attempt in range(3):
        try:
            httpx.post(f"{base_url}/v1/reports", json=totals, timeout=1)
            return True
        except httpx.HTTPError:
            time.sleep(2**attempt)
    return False


with running() as base_url:
    sightings = fetch_sightings(base_url, 2026)
    totals = defaultdict(int)
    for sighting in sightings:
        totals[sighting["site"]] += sighting.get("count") or 0

    print(f"{len(sightings)} sightings")
    for site, birds in totals.items():
        print(f"  {site}: {birds}")
    print("report sent:", send_report(base_url, totals))

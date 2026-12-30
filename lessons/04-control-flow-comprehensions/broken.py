"""Add up the birds per site. The dunes were visited twice."""

reports = [("dunes", 14), ("reeds", 3), ("dunes", 40)]

totals = {site: count for site, count in reports}

for site, total in totals.items():
    print(f"{site}: {total}")

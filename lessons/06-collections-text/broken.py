"""Print the sites, the busiest first. Sites with the same number should come in alphabetical order."""

lines = ["woods,41", "dunes,9", "harbour,230", "reeds,41"]

rows = [line.split(",") for line in lines]
rows.sort(key=lambda row: row[1], reverse=True)

for site, count in rows:
    print(f"{site:<8}{count:>4}")

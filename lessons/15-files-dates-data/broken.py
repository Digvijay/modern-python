"""Who saw the first bird of the day? Two volunteers sent their times with the offset of their own country."""

sightings = [
    ("2026-06-14T05:10:00+02:00", "Ana, near Malmö"),
    ("2026-06-14T04:40:00+01:00", "Ben, near Leeds"),
    ("2026-06-14T06:05:00+02:00", "Zoë, near Uppsala"),
]

for when, who in sorted(sightings):
    print(when, who)
print("first:", min(sightings)[1])

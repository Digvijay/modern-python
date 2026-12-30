"""Prompt: "For each site we have sightings as (bird, count, checked), and one ranger per site. Drop the sightings with
count zero, print each site with its ranger and its birds, and list the sites where every sighting has been checked."
"""

sites = {
    "dunes": [("gull", 4, True), ("tern", 0, True), ("plover", 0, True), ("curlew", 7, True)],
    "reeds": [("bittern", 1, False), ("heron", 2, True)],
    "woods": [],
}
rangers = ["Ana", "Ben"]

for sightings in sites.values():
    for sighting in sightings:
        if sighting[1] == 0:
            sightings.remove(sighting)

for site, ranger in zip(sites, rangers):
    birds = ", ".join(bird for bird, _, _ in sites[site])
    print(f"{site} ({ranger}): {birds}")

ready = [site for site, sightings in sites.items() if all(checked for _, _, checked in sightings)]
print("fully checked:", ", ".join(ready))

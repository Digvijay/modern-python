sites = {
    "dunes": [("gull", 4, True), ("tern", 0, True), ("plover", 0, True), ("curlew", 7, True)],
    "reeds": [("bittern", 1, False), ("heron", 2, True)],
    "woods": [],
}
rangers = {"dunes": "Ana", "reeds": "Ben"}

seen = {
    site: [(bird, count, checked) for bird, count, checked in sightings if count > 0]
    for site, sightings in sites.items()
}

for site, sightings in seen.items():
    birds = ", ".join(bird for bird, _, _ in sightings) or "nothing"
    print(f"{site} ({rangers.get(site, 'no ranger')}): {birds}")

ready = [site for site, sightings in sites.items() if sightings and all(checked for _, _, checked in sightings)]
print("fully checked:", ", ".join(ready))

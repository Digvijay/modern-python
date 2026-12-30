class Site:
    def __init__(self, name):
        self.name = name
        self.sightings = []

    def add(self, bird, count):
        self.sightings.append((bird, count))


north = Site("north bay")
north.add("robin", 3)
Site.add(north, "wren", 7)
print(north.name, north.sightings)
print(vars(north))
print(north)

class Site:
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return isinstance(other, Site) and self.name == other.name

    def __hash__(self):
        return hash(self.name)


north = Site("north bay")
sites = {north}
print("before:", north in sites)
north.name = "north cove"
print("after:", north in sites)
print("but it is there:", [site is north for site in sites])

"""Prompt: "Write clean, object-oriented code for our bird count. A site has a name and a grid reference and collects
sightings. I need the total per site, and one place where all sites are registered."
"""


class Site:
    """A place where volunteers count birds."""

    name: str = ""
    grid_ref: str = ""
    sightings: list[tuple[str, int]] = []

    def __init__(self, name: str, grid_ref: str):
        self.name = name
        self.grid_ref = grid_ref

    def get_name(self) -> str:
        return self.name

    def set_name(self, name: str) -> None:
        self.name = name

    def add_sighting(self, bird: str, count: int) -> None:
        self.sightings.append((bird, count))

    def get_total(self) -> int:
        return sum(count for _, count in self.sightings)

    def __eq__(self, other) -> bool:
        return self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)


class SiteManager:
    """Registers the sites of the count."""

    def __init__(self):
        self.sites = set()

    def add_site(self, site: Site) -> None:
        self.sites.add(site)

    def has_site(self, site: Site) -> bool:
        return site in self.sites

    def get_site_names(self) -> list[str]:
        return sorted(site.get_name() for site in self.sites)


manager = SiteManager()
north = Site("north bay", "NB14")
south = Site("south bay", "SB02")
manager.add_site(north)
manager.add_site(south)
north.add_sighting("robin", 3)
south.add_sighting("wren", 7)
print("north total:", north.get_total())
print("south total:", south.get_total())

north.set_name("north cove")
print("sites:", manager.get_site_names())
print("is the north site registered?", manager.has_site(north))

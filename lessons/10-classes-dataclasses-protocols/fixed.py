from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Final


@dataclass(frozen=True, slots=True)
class Sighting:
    bird: str
    count: int


@dataclass(slots=True)
class Site:
    name: str
    grid_ref: Final[str]
    sightings: list[Sighting] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(sighting.count for sighting in self.sightings)


def by_grid_ref(sites: Iterable[Site]) -> dict[str, Site]:
    """File the sites under their grid reference. Refuse a second site with the same one."""
    found: dict[str, Site] = {}
    for site in sites:
        if site.grid_ref in found:
            raise ValueError(f"{site.grid_ref} already belongs to {found[site.grid_ref].name}")
        found[site.grid_ref] = site
    return found


north = Site("north bay", "NB14")
south = Site("south bay", "SB02")
sites = by_grid_ref([north, south])

north.sightings.append(Sighting("robin", 3))
south.sightings.append(Sighting("wren", 7))
print("north total:", north.total)
print("south total:", south.total)

north.name = "north cove"
print("sites:", sorted(site.name for site in sites.values()))
print("is the north site registered?", "NB14" in sites)
print(north)

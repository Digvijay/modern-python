"""Start this year's site from last year's. The class is frozen, and last year still changes."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Site:
    name: str
    birds: list[str]


last_year = Site("north bay 2025", ["robin"])
this_year = replace(last_year, name="north bay 2026")
this_year.birds.append("owl")

print(last_year)
print(this_year)

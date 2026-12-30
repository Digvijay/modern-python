from typing import Final, Literal, TypedDict, overload

SITES: Final = {"north bay": 14, "south bay": 2}
type Sky = Literal["clear", "fog", "rain"]


class Weather(TypedDict):
    sky: Sky
    wind: int


@overload
def box_number(site: str, *, required: Literal[True]) -> int: ...
@overload
def box_number(site: str, *, required: bool = False) -> int | None: ...
def box_number(site, *, required=False):
    return SITES[site] if required else SITES.get(site)


monday: Weather = {"sky": "clear", "wind": 3}
tuesday: Weather = {"sky": "foggy", "wnid": 4}
print(monday["wind"], type(tuesday), tuesday)
print(box_number("north bay", required=True) + 1)
print(box_number("north bay") + 1)
SITES = {}

from collections.abc import Callable, Iterator
from typing import Annotated, Literal

import httpx
from pydantic import Field

import fixed
from fixed import Day, Name, Outside, Sighting, check_page, send
from register import running


class Counted(Outside):
    status: Literal["counted"]
    value: int = Field(ge=0, le=1_000_000)


class Heard(Outside):
    status: Literal["heard"]


class Place(Outside):
    name: Name


class SightingV2(Outside):
    place: Place
    species: Name
    number: Annotated[Counted | Heard, Field(discriminator="status")]
    seen_on: Day = Field(alias="seenOn")

    def inside(self) -> Sighting:
        match self.number:
            case Counted(value=value):
                count = value
            case Heard():
                count = None
        return Sighting(self.place.name, self.species, count, self.seen_on)


class PageV2(Outside):
    data: list[SightingV2]
    next: int | None


def fetch_v2(client: httpx.Client, year: int) -> Iterator[Sighting]:
    page: int | None = 1
    while page is not None:
        request = client.build_request("GET", "/v2/sightings", params={"year": year, "page": page})
        answer = PageV2.model_validate_json(send(client, request))
        sightings = [item.inside() for item in answer.data]
        check_page(page, answer.next, sightings, year)
        yield from sightings
        page = answer.next


def total(fetch: Callable[[httpx.Client, int], Iterator[Sighting]], client: httpx.Client) -> int:
    return sum(sighting.count or 0 for sighting in fetch(client, 2026))


with running() as base_url, httpx.Client(base_url=base_url, timeout=2) as client:
    print("version 1:", total(fixed.fetch_sightings, client), "birds")
    print("version 2:", total(fetch_v2, client), "birds")
    print("same sightings:", list(fixed.fetch_sightings(client, 2026)) == list(fetch_v2(client, 2026)))

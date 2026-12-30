import random
import re
import time
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from typing import Annotated

import httpx
from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field

from register import running

RETRY = {429, 502, 503, 504}
MAX_PAGES = 1000


@dataclass(frozen=True)
class Sighting:
    """What our own code works with. It knows nothing about JSON."""

    site: str
    species: str
    count: int | None  # None: heard, not counted
    day: date


class Outside(BaseModel):
    model_config = ConfigDict(strict=True, str_strip_whitespace=True)


def printable(text: str) -> str:
    if not text.isprintable():
        raise ValueError("contains line breaks or invisible characters")
    return text


def iso_day(value: object) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected a day as YYYY-MM-DD")
    return date.fromisoformat(value)


Name = Annotated[str, Field(min_length=1, max_length=80), AfterValidator(printable)]
Day = Annotated[date, BeforeValidator(iso_day)]


class OutsideSighting(Outside):
    """What the register sends, checked."""

    site: Name
    species: Name
    count: int | None = Field(ge=0, le=1_000_000)
    seen_on: Day = Field(alias="seenOn")

    def inside(self) -> Sighting:
        return Sighting(self.site, self.species, self.count, self.seen_on)


class Page(Outside):
    items: list[OutsideSighting]
    next: int | None


def read_all(response: httpx.Response, *, seconds: float = 10, limit: int = 5_000_000) -> bytes:
    """Read the body as it was sent, but give up after so many seconds or bytes. The headers are here already."""
    encoding = response.headers.get("Content-Encoding", "identity")
    if encoding.lower() != "identity":
        raise ValueError(f"asked for an answer without compression, got {encoding}")
    deadline = time.monotonic() + seconds
    body = bytearray()
    for chunk in response.iter_raw():
        body += chunk
        if len(body) > limit:
            raise ValueError(f"answer is larger than {limit} bytes")
        if time.monotonic() > deadline:
            raise TimeoutError(f"no complete answer in {seconds} seconds, got {len(body)} bytes")
    return bytes(body)


def send(client: httpx.Client, request: httpx.Request, attempts: int = 4) -> bytes:
    """Send a request that is safe to repeat, and return the body. Raise if it never succeeds."""
    request.headers["Accept-Encoding"] = "identity"
    for attempt in range(attempts):
        last = attempt == attempts - 1
        try:
            response = client.send(request, stream=True)
            try:
                if response.status_code not in RETRY or last:
                    return read_all(response.raise_for_status())
            finally:
                response.close()
        except httpx.TransportError, TimeoutError:
            if last:
                raise
        time.sleep(random.uniform(0, 0.2 * 2**attempt))
    raise ValueError("attempts must be at least 1")


def check_page(page: int, following: int | None, sightings: list[Sighting], year: int) -> None:
    """Did we get what we asked for, and does the pointer lead forward, but not for ever?"""
    for sighting in sightings:
        if sighting.day.year != year:
            raise ValueError(f"asked for {year}, got a sighting of {sighting.day}")
    if following is not None and following <= page:
        raise ValueError(f"page {page} points back to page {following}")
    if following is not None and following > MAX_PAGES:
        raise ValueError(f"more than {MAX_PAGES} pages")


def fetch_sightings(client: httpx.Client, year: int) -> Iterator[Sighting]:
    page: int | None = 1
    while page is not None:
        request = client.build_request("GET", "/v1/sightings", params={"year": year, "page": page})
        answer = Page.model_validate_json(send(client, request))
        sightings = [item.inside() for item in answer.items]
        check_page(page, answer.next, sightings, year)
        yield from sightings
        page = answer.next


def send_report(client: httpx.Client, totals: dict[str, int], year: int, report_day: date) -> None:
    key = f"bird-count-{year}-report-{report_day}"  # names the work: the same for every attempt and every run
    send(client, client.build_request("POST", "/v1/reports", json=totals, headers={"Idempotency-Key": key}))


def report(client: httpx.Client, year: int, report_day: date) -> None:
    sightings = list(fetch_sightings(client, year))
    totals: defaultdict[str, int] = defaultdict(int)
    for sighting in sightings:
        totals[sighting.site] += sighting.count or 0

    print(f"{len(sightings)} sightings, {sum(s.count is None for s in sightings)} heard but not counted")
    for site, birds in totals.items():
        print(f"  {site}: {birds}")
    send_report(client, totals, year, report_day)
    print("report sent")


def main() -> None:
    with running() as base_url, httpx.Client(base_url=base_url, timeout=1) as client:
        report(client, 2026, date.today())


if __name__ == "__main__":
    main()

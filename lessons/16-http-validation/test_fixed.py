import gzip
import json
from datetime import date

import httpx
import pytest

import fixed
from register import running

DAY = date(2026, 12, 30)
ROW = {"site": "mill pond", "species": "wren", "count": 4, "seenOn": "2026-06-07"}


class Pieces(httpx.SyncByteStream):
    """A body that arrives in pieces, as from a real server. The clock moves one second for each."""

    def __init__(self, *pieces: bytes, clock: list[float] | None = None) -> None:
        self.pieces, self.clock = pieces, clock if clock is not None else [0.0]

    def __iter__(self):
        for piece in self.pieces:
            self.clock[0] += 1
            yield piece


def reply(status: int, body: object = None) -> httpx.Response:
    return httpx.Response(status, stream=Pieces(json.dumps(body).encode()))


def client_for(*answers: httpx.Response | Exception) -> tuple[httpx.Client, list[httpx.Request]]:
    """A client that gives these answers in order, and the list of requests it was asked to send."""
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        answer = answers[len(seen) - 1]
        if isinstance(answer, Exception):
            raise answer
        return answer

    return httpx.Client(transport=httpx.MockTransport(handler), base_url="http://register.test"), seen


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(fixed.time, "sleep", lambda seconds: None)


def test_a_busy_page_is_asked_for_again():
    client, seen = client_for(
        reply(200, {"items": [ROW], "next": 2}),
        reply(503, {"error": "busy"}),
        reply(200, {"items": [ROW], "next": None}),
    )
    assert len(list(fixed.fetch_sightings(client, 2026))) == 2
    assert [request.url.params["page"] for request in seen] == ["1", "2", "2"]


def test_a_register_that_stays_down_is_an_error():
    client, _ = client_for(*[reply(503)] * 4)
    with pytest.raises(httpx.HTTPStatusError):
        list(fixed.fetch_sightings(client, 2026))


def test_a_missing_page_is_not_asked_for_again():
    client, seen = client_for(reply(404))
    with pytest.raises(httpx.HTTPStatusError):
        list(fixed.fetch_sightings(client, 2026))
    assert len(seen) == 1


def test_every_attempt_carries_the_same_key():
    client, seen = client_for(httpx.ReadTimeout("late"), reply(201, {"stored": True}))
    fixed.send_report(client, {"mill pond": 4}, 2026, DAY)
    assert json.loads(seen[1].content) == {"mill pond": 4}
    assert len({request.headers["Idempotency-Key"] for request in seen}) == 1


@pytest.mark.parametrize(
    "wrong",
    [
        {"count": "4"},
        {"count": -1},
        {"count": True},
        {"site": " "},
        {"site": "a\nb"},
        {"seenOn": None},
        {"seenOn": "0"},
        {"seenOn": "1780704000"},
        {"seenOn": "2026-02-30"},
        {"seenOn": "2025-06-07"},
    ],
)
def test_nonsense_is_refused(wrong):
    client, _ = client_for(reply(200, {"items": [{**ROW, **wrong}], "next": None}))
    with pytest.raises(ValueError):  # a ValidationError is a ValueError too
        list(fixed.fetch_sightings(client, 2026))


def test_a_pointer_that_leads_back_is_an_error():
    client, _ = client_for(reply(200, {"items": [ROW], "next": 1}))
    with pytest.raises(ValueError, match="points back"):
        list(fixed.fetch_sightings(client, 2026))


def test_an_endless_list_of_empty_pages_is_an_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return reply(200, {"items": [], "next": int(request.url.params["page"]) + 1})

    client = httpx.Client(transport=httpx.MockTransport(handler), base_url="http://register.test")
    with pytest.raises(ValueError, match="more than 1000 pages"):
        list(fixed.fetch_sightings(client, 2026))


def test_a_second_run_does_not_store_a_second_report(capsys):
    with running() as base_url, httpx.Client(base_url=base_url, timeout=5) as client:
        fixed.report(client, 2026, DAY)
        fixed.report(client, 2026, DAY)
        with pytest.raises(httpx.HTTPStatusError):  # other totals under the same name
            fixed.send_report(client, {"mill pond": 99}, 2026, DAY)
    assert "1 report(s) received" in capsys.readouterr().out


def test_a_compressed_answer_is_refused_before_it_is_unpacked():
    bomb = gzip.compress(gzip.compress(b"0" * 50_000_000))
    clock = [0.0]
    answer = httpx.Response(200, headers={"Content-Encoding": "gzip, gzip"}, stream=Pieces(bomb, clock=clock))
    client, seen = client_for(answer)
    with pytest.raises(ValueError, match="without compression"):
        list(fixed.fetch_sightings(client, 2026))
    assert seen[0].headers["Accept-Encoding"] == "identity"
    assert clock == [0.0]  # nobody read the body


def test_a_body_has_a_limit_in_bytes_and_seconds(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(fixed.time, "monotonic", lambda: clock[0])
    with pytest.raises(ValueError, match="larger than 5"):
        fixed.read_all(httpx.Response(200, stream=Pieces(b"1234", b"5678", clock=clock)), limit=5)
    with pytest.raises(TimeoutError, match="in 3 seconds, got 4 bytes"):
        fixed.read_all(httpx.Response(200, stream=Pieces(*[b"1"] * 9, clock=clock)), seconds=3)

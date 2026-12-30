from inspect import signature

import pytest

from report import parse_line, send_report, totals
from server import CountServer


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("robin; 3", ("robin", 3)),
        ("  Robin ;3 ", ("robin", 3)),
        ("grey heron; 1", ("grey heron", 1)),
    ],
)
def test_a_line_becomes_a_bird_and_a_count(line, expected):
    assert parse_line(line) == expected


def test_a_negative_count_is_refused():
    with pytest.raises(ValueError, match="cannot be negative"):
        parse_line("robin; -3")


def test_a_line_without_a_name_is_refused():
    with pytest.raises(ValueError, match="needs a name"):
        parse_line(" ; 3")


def test_two_sightings_of_one_bird_are_added():
    assert totals(["robin; 3", "wren; 5", "robin; 2"]) == {"robin": 5, "wren": 5}


class FakeServer:
    """Remembers what it was given. It never calls the real server."""

    def __init__(self, accepted):
        self.accepted = accepted
        self.received = []

    def submit(self, site, totals):
        self.received.append((site, totals))
        return {"accepted": self.accepted}


@pytest.fixture
def server():
    return FakeServer(accepted=1)


def test_the_fake_is_called_like_the_real_server():
    assert list(signature(FakeServer.submit).parameters) == list(signature(CountServer.submit).parameters)


def test_the_server_receives_the_totals(server):
    assert send_report("north bay", ["robin; 3", "robin; 2", "wren; 5"], server) == 1
    assert server.received == [("north bay", {"robin": 5, "wren": 5})]

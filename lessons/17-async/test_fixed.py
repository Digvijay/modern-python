import asyncio

import pytest

import fixed
import radio


@pytest.fixture(autouse=True)
def fresh_radio(monkeypatch):
    monkeypatch.setattr(radio, "LOG", [])
    monkeypatch.setattr(radio, "_calls", {"now": 0, "most": 0})


def test_an_unusual_network_error_costs_one_station_only(monkeypatch, capsys):
    ask = radio.ask

    async def broken_route(station: str) -> int:
        if station == "station 3":
            raise OSError(113, "No route to host")
        return await ask(station)

    monkeypatch.setattr(radio, "ask", broken_route)
    asyncio.run(fixed.main())
    output = capsys.readouterr().out
    assert "166 birds counted" in output  # 179 without the 13 of station 3
    assert "missing: station 3, [Errno 113] No route to host" in output


def test_a_station_that_never_answers_is_named(monkeypatch, capsys):
    async def silent(station: str) -> int:
        await asyncio.sleep(3600)
        return 0

    monkeypatch.setattr(radio, "STATIONS", ["station 1"])
    monkeypatch.setattr(radio, "ask", silent)
    asyncio.run(fixed.main())
    assert "missing: station 1, TimeoutError" in capsys.readouterr().out


def test_silent_batteries_cost_no_birds_and_the_limit_holds_for_threads(monkeypatch, capsys):
    monkeypatch.setattr(radio, "BATTERY_SECONDS", 30)
    asyncio.run(fixed.main())
    assert "179 birds counted" in capsys.readouterr().out
    assert "station 1: 11 birds, battery unknown" in radio.LOG
    assert "at most 4 calls at once" in radio.summary()


def test_a_second_run_in_the_same_program_works(capsys):
    for _ in range(2):
        asyncio.run(fixed.main())
    assert capsys.readouterr().out.count("179 birds counted") == 2

import json
import sqlite3
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

import api
import cli
import core
import weather

ROBINS = {"site": "north bay", "species": "robin", "count": 3}


@pytest.fixture
def path(tmp_path, monkeypatch):
    path = str(tmp_path / "birds.db")
    monkeypatch.setenv("BIRDS_DB", path)
    return path


@pytest.fixture
def clients(path):
    """Ana's and Ben's clients. Ana has one sighting, with number 1."""
    with core.store(path) as db:
        tokens = [core.add_volunteer(db, name) for name in ("ana", "ben")]
        core.add(db, "ana", "north bay", "robin", 3)
    return [TestClient(api.app, headers={"Authorization": f"Bearer {token}"}) for token in tokens]


@pytest.mark.parametrize("method, body", [("GET", None), ("PATCH", {"count": 0})])
def test_somebody_elses_sighting_looks_like_none_at_all(clients, method, body):
    ana, ben = clients
    foreign = ben.request(method, "/sightings/1", json=body)
    missing = ben.request(method, "/sightings/999", json=body)
    assert foreign.status_code == missing.status_code == 404
    assert foreign.text.replace("1", "999") == missing.text
    assert ben.get("/sightings").json() == []
    assert ana.get("/sightings/1").json()["count"] == 3


@pytest.mark.parametrize("extra", [{"verified": True}, {"volunteer": "ben"}, {"id": 7}])
def test_fields_that_are_not_offered_are_refused(clients, extra):
    ana, _ = clients
    assert ana.patch("/sightings/1", json={"count": 4} | extra).status_code == 422
    assert ana.post("/sightings", json=ROBINS | extra).status_code == 422


@pytest.mark.parametrize(
    "wrong",
    [
        {"count": -1},
        {"count": None},
        {"count": True},
        {"count": "3"},
        {"count": 10**30},
        {"site": ""},
        {"site": " "},
        {"site": "a\nb"},
    ],
)
def test_nonsense_is_refused(clients, wrong):
    ana, _ = clients
    assert ana.post("/sightings", json=ROBINS | wrong).status_code == 422
    assert len(ana.get("/sightings").json()) == 1


def test_strange_requests_get_an_answer_and_no_details(clients):
    ana, _ = clients
    assert ana.get(f"/sightings/{10**30}").status_code == 404
    for body in (b"{", b"", b"null", rb'{"site": "\ud800", "species": "wren", "count": 1}', rb'{"\ud800": 1}'):
        assert ana.post("/sightings", content=body).status_code == 422
    assert ana.post("/sightings", json=ROBINS | {"species": "x" * 200_000}).status_code == 413
    assert ana.get("/sightings", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert TestClient(api.app).get("/sightings").status_code == 401
    failed = ana.get("/weather/nowhere")
    assert failed.status_code == 502 and "key" not in failed.text


@pytest.mark.parametrize("kind", [ConnectionError, TimeoutError, OSError, ValueError])
def test_no_failure_of_the_weather_service_gives_away_the_key(clients, monkeypatch, caplog, kind):
    def broken(site: str) -> str:
        raise kind(f"no luck with http://weather.internal:9000/now?site={site}&key=demo-key-7")

    monkeypatch.setattr(weather, "current", broken)
    failed = clients[0].get("/weather/north bay")
    assert failed.status_code == 502
    assert kind.__name__ in caplog.text
    assert "key" not in failed.text + caplog.text


def test_a_correction_has_to_be_verified_again(clients, path):
    ana, _ = clients
    with core.store(path) as db:
        db.execute("UPDATE sightings SET verified = 1")
    assert ana.get("/sightings/1").json()["verified"] is True
    assert ana.patch("/sightings/1", json={"count": 5}).json() == {"id": 1, **ROBINS, "count": 5, "verified": False}


def test_many_callers_at_once(clients):
    ana, _ = clients
    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda _: ana.post("/sightings", json=ROBINS).status_code, range(20)))
    assert answers == [201] * 20
    assert len({sighting["id"] for sighting in ana.get("/sightings").json()}) == 21


def test_both_doors_open_on_the_same_data(clients, capsys):
    ana, _ = clients
    assert cli.main(["add", "--as", "ana", "Grünsee", "swift", "14"]) == 0
    assert ana.get("/sightings").json()[1]["site"] == "Grünsee"
    capsys.readouterr()
    assert cli.main(["list", "--as", "ana", "--json"]) == 0
    assert json.loads(capsys.readouterr().out.splitlines()[1])["count"] == 14


@pytest.mark.parametrize(
    "text, message",
    [
        ("", "the input is empty"),
        ("mill pond,wren\n", "line 1: expected"),
        ("mill pond,wren,7\nmill pond,owl,-1\n", "line 2: '-1' is not"),
        ("mill pond,wren,7,8\n", "line 1: expected"),
        ("mill pond,wren,7\nmill pond,,7\n", "line 2: species must"),
        ("mill pond,wren," + "9" * 5000, "line 1: '9999"),
        ("mill pond,wren," + "9" * 200_000, "line 1: field larger"),
        ('mill pond,"wren,7\n', "line 1: unexpected end"),
    ],
)
def test_an_import_is_complete_or_not_done(clients, tmp_path, capsys, text, message):
    ana, _ = clients
    file = tmp_path / "count.csv"
    file.write_text(text, encoding="utf-8")
    assert cli.main(["import", "--as", "ana", str(file)]) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err.startswith(f"birds: {message}")
    assert len(ana.get("/sightings").json()) == 1


def test_a_slow_import_does_not_stop_the_others(clients):
    ana, _ = clients
    command = [sys.executable, cli.__file__, "import", "--as", "ana"]
    with subprocess.Popen(command, stdin=subprocess.PIPE, text=True) as slow:
        assert slow.stdin is not None
        slow.stdin.write("mill pond,wren,7\n")
        slow.stdin.flush()
        time.sleep(2)  # it has read one row and waits for more
        assert ana.post("/sightings", json=ROBINS).status_code == 201
        slow.stdin.write("mill pond,owl,2\n")
        slow.stdin.close()
    assert slow.returncode == 0
    assert len(ana.get("/sightings").json()) == 4


def test_a_reader_may_stop_early(clients, path):
    with core.store(path) as db:
        core.add_many(db, "ana", [("mill pond", "wren", 1)] * 5000)
    command = [sys.executable, cli.__file__, "list", "--as", "ana"]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as listing:
        assert listing.stdout is not None and listing.stderr is not None
        assert "robin" in listing.stdout.readline()
        listing.stdout.close()
        assert listing.stderr.read() == ""
    assert listing.returncode == 0


def test_the_service_does_not_start_without_a_database(monkeypatch):
    monkeypatch.delenv("BIRDS_DB", raising=False)
    with pytest.raises(RuntimeError, match="BIRDS_DB"), TestClient(api.app):
        pass


def test_the_service_does_not_start_with_a_wrong_database(monkeypatch, tmp_path):
    letter = tmp_path / "letter.txt"
    letter.write_text("Dear Ana, this is not a database. " * 100, encoding="utf-8")
    monkeypatch.setenv("BIRDS_DB", str(letter))
    with pytest.raises(sqlite3.DatabaseError), TestClient(api.app):
        pass
    monkeypatch.setenv("BIRDS_DB", str(tmp_path / "typo.db"))
    with pytest.raises(RuntimeError, match="there is no database"), TestClient(api.app):
        pass
    assert not (tmp_path / "typo.db").exists()


def test_the_token_is_not_stored(path):
    with core.store(path) as db:
        token = core.add_volunteer(db, "ana")
    with sqlite3.connect(path) as db:
        assert token not in str(db.execute("SELECT * FROM volunteers").fetchall())

"""Each test names one promise to the organisers. Run them with: uv run pytest capstone/solution"""

from pathlib import Path

import pytest

from birdcount.cli import main

HEADER = "report_id,volunteer,site,species,count,seen_at\n"
ROBIN = "A-1,Ana,North Bay,robin,3,2026-01-10T08:30:00+00:00\n"


@pytest.fixture
def run(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    def run(*arguments: str | Path) -> tuple[int, str, str]:
        status = main(["--db", str(tmp_path / "count.db"), *map(str, arguments)])
        return status, *capsys.readouterr()

    return run


def report(folder: Path, name: str, *rows: str) -> Path:
    path = folder / name
    path.write_text(HEADER + "".join(rows), encoding="utf-8")
    return path


def test_the_same_file_twice_counts_once(run, tmp_path):
    file = report(tmp_path, "ana.csv", ROBIN)
    run("import", file)
    run("import", file)
    assert run("totals")[1] == "North Bay\trobin\t3\n"


def test_a_correction_replaces_the_earlier_row(run, tmp_path):
    run("import", report(tmp_path, "ana.csv", ROBIN))
    run("import", report(tmp_path, "again.csv", ROBIN.replace(",3,", ",5,")))
    assert run("totals")[1] == "North Bay\trobin\t5\n"


@pytest.mark.parametrize("count", ["-1", "2.5", "three", ""])
def test_a_wrong_count_refuses_the_whole_file_and_names_the_line(run, tmp_path, count):
    file = report(tmp_path, "ana.csv", ROBIN, f"A-2,Ana,North Bay,wren,{count},2026-01-10T08:30:00+00:00\n")
    status, _, errors = run("import", file)
    assert status == 1
    assert "ana.csv, line 3" in errors
    run("import", report(tmp_path, "ben.csv", "B-1,Ben,North Bay,heron,1,2026-01-10T08:30:00+00:00\n"))
    assert run("totals")[1] == "North Bay\theron\t1\n"


@pytest.mark.parametrize(
    "row",
    [
        ROBIN,
        "A-2,Smith, Ana,North Bay,wren,3,2026-01-10T08:30:00+00:00\n",
        "A-2,Ana,North Bay,robin,3,2026-01-10T08:30:00+00:00,surprise\n",
        'A-2,Ana,"North\tBay",wren,3,2026-01-10T08:30:00+00:00\n',
        "A-2,Ana\n",
        'A-2,"Ana" Smith,North Bay,wren,3,2026-01-10T08:30:00+00:00\n',
        'A-2,"Ana,North Bay,wren,3,2026-01-10T08:30:00+00:00\nA-3,Ben,North Bay,wren,3,2026-01-10T08:30:00+00:00\n',
        "A-2,Ana,North Bay,wren,1000001,2026-01-10T08:30:00+00:00\n",
        f"A-2,Ana,North Bay,wren,{'9' * 5000},2026-01-10T08:30:00+00:00\n",
    ],
    ids=[
        "same id twice",
        "comma without quotation marks",
        "extra field",
        "tab in a name",
        "short row",
        "text after a quotation mark",
        "quotation mark never closed",
        "more than the limit",
        "far more than the limit",
    ],
)
def test_a_misshapen_row_is_refused(run, tmp_path, row):
    status, _, errors = run("import", report(tmp_path, "ana.csv", ROBIN, row))
    assert status == 1
    assert "ana.csv, line 3" in errors
    assert run("totals") == (0, "", "")


@pytest.mark.parametrize("site", ["", "nowhere", "O'Brien", "x' OR 'a' = 'a", "%", "\udcff"])
def test_an_unknown_site_prints_nothing(run, tmp_path, site):
    run("import", report(tmp_path, "ana.csv", ROBIN))
    assert run("totals", "--site", site) == (0, "", "")


def test_the_export_never_replaces_the_database_and_leaves_no_pieces(run, tmp_path):
    run("import", report(tmp_path, "ana.csv", ROBIN))
    before = sorted(tmp_path.iterdir())
    (tmp_path / "folder").mkdir()
    for target in (tmp_path / "count.db", tmp_path / "folder", tmp_path / "missing" / "out.json"):
        status, _, errors = run("export", target)
        assert status == 1
        assert target.name in errors
    assert run("totals") == (0, "North Bay\trobin\t3\n", "")
    assert sorted(tmp_path.iterdir()) == sorted([*before, tmp_path / "folder"])


def test_nothing_seen_is_a_result(run, tmp_path):
    run("import", report(tmp_path, "ana.csv", ROBIN.replace(",3,", ",0,")))
    assert run("totals")[1] == "North Bay\trobin\t0\n"

from birdcount.importer import parse_row, read_rows
from birdcount.storage import BirdDatabase

LINE = "NB-001,Ana,North Bay,robin,3,2026-01-10T08:30:00+00:00"


def test_read_rows(tmp_path):
    path = tmp_path / "reports.csv"
    path.write_text("report_id,volunteer,site,species,count,seen_at\n" + LINE + "\n")
    assert len(read_rows(path)) == 1


def test_parse_row():
    row = parse_row(LINE.split(","))
    assert row["species"] == "robin"
    assert row["count"] == 3


def test_totals():
    db = BirdDatabase(":memory:")
    db.add(parse_row(LINE.split(",")))
    db.add(parse_row(LINE.replace("NB-001", "NB-002").split(",")))
    assert db.totals()[0][:3] == ("North Bay", "robin", 6)

from datetime import datetime

from summary import summarise, write

NOW = datetime(2026, 1, 12, 9, 0)


def report(number, species, count, seen_at="2026-01-10T08:30:00+00:00"):
    return {"report_id": f"NB-{number}", "site": "North Bay", "species": species, "count": count, "seen_at": seen_at}


def test_counts_are_added():
    rows = [report(1, "robin", "3"), report(2, "robin", "2"), report(3, "heron", "0")]
    assert summarise(rows, NOW) == {("North Bay", "robin"): 5}


def test_older_reports_are_left_out():
    rows = [report(4, "wren", "4"), report(5, "wren", "9", "2025-12-20T08:30:00+00:00")]
    assert summarise(rows, NOW) == {("North Bay", "wren"): 4}


def test_one_file_per_site(tmp_path):
    write({("North Bay", "wren"): 4}, tmp_path)
    assert (tmp_path / "North Bay.txt").read_text() == "wren: 4\n"

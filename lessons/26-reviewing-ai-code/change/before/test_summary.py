from summary import summarise


def report(number, species, count, seen_at="2026-01-10T08:30:00+00:00"):
    return {"report_id": f"NB-{number}", "site": "North Bay", "species": species, "count": count, "seen_at": seen_at}


def test_counts_are_added():
    rows = [report(1, "robin", "3"), report(2, "robin", "2"), report(3, "heron", "0")]
    assert summarise(rows) == {("North Bay", "robin"): 5, ("North Bay", "heron"): 0}

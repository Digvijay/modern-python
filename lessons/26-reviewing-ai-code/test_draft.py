"""The test that came with the draft."""

from totals import total


def test_corrected_report_is_counted_once():
    reports = [
        {"id": "NB-7", "version": 1, "count": 0},
        {"id": "NB-7", "version": 2, "count": 4},
        {"id": "NB-8", "version": 1, "count": 3},
    ]
    assert total(reports) == 7

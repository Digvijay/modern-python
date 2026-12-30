from itertools import permutations

import pytest

from totals import total

WRONG = {"id": "NB-7", "version": 1, "count": 40}
ALSO_WRONG = {"id": "NB-7", "version": 1, "count": 41}
CORRECTED = {"id": "NB-7", "version": 2, "count": 4}
OTHER = {"id": "NB-8", "version": 1, "count": 3}


def test_only_the_highest_version_counts_in_any_order():
    for reports in permutations([WRONG, ALSO_WRONG, CORRECTED, OTHER]):
        assert total(reports) == 7, reports


def test_a_highest_version_with_two_counts_is_an_error_in_any_order():
    for reports in permutations([WRONG, CORRECTED, CORRECTED | {"count": 5}, OTHER]):
        with pytest.raises(ValueError, match="NB-7"):
            total(reports)


def test_the_same_report_twice_counts_once():
    assert total([CORRECTED, CORRECTED]) == 4


def test_a_report_without_a_count_is_an_error():
    with pytest.raises(KeyError):
        total([{"id": "NB-9", "version": 1}])

import pytest


@pytest.fixture(scope="module")
def volunteers():
    return ["Ana", "Ben"]


def test_somebody_joins(volunteers):
    volunteers.append("Carla")
    assert len(volunteers) == 3


def test_we_start_with_two(volunteers):
    assert len(volunteers) == 2

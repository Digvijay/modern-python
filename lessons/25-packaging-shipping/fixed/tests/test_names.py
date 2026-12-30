import pytest

from birdnames import scientific


def test_robin():
    assert scientific("robin") == scientific(" Robin") == "Erithacus rubecula"


@pytest.mark.parametrize("name", ["", "dodo"])
def test_an_unknown_bird_is_named(name):
    with pytest.raises(LookupError, match=f"no bird called '{name}'"):
        scientific(name)

from common import share


def test_share_is_a_percentage():
    assert share(1, 4) == "25%"

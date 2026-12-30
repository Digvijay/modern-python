from birdnames import scientific


def test_robin():
    assert scientific("robin") == "Erithacus rubecula"

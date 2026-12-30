from unittest.mock import patch

import forecast


def test_patched_where_it_is_defined():
    with patch("weather.fetch", return_value="fog"):
        assert forecast.headline("north bay") == "FOG"


def test_patched_where_it_is_used():
    with patch("forecast.fetch", return_value="fog"):
        assert forecast.headline("north bay") == "FOG"

from unittest.mock import patch

import forecast_lazy


def test_with_a_fake():
    with patch("weather.fetch", return_value="fog"):
        assert forecast_lazy.headline("north bay") == "FOG"


def test_with_the_real_one():
    assert forecast_lazy.headline("north bay") == "REAL WEATHER FOR NORTH BAY"

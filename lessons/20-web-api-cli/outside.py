"""The only place that talks to the weather service. Its error texts contain a key, and they stop here."""

import weather


class Unavailable(Exception):
    """The other service failed. The message is only the kind of error, so it is safe to log."""


def current_weather(site: str) -> str:
    try:
        return weather.current(site)
    except Exception as error:  # any kind: the text of each may contain the key
        reason = type(error).__name__
    raise Unavailable(reason)

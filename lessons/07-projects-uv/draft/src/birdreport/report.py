"""Turns the text of a counts file into a report."""

import humanize
from packaging.version import Version

OLDEST = Version("2.9")


def render(text):
    first, *lines = text.splitlines()
    if Version(first.removeprefix("format ")) < OLDEST:
        raise ValueError(f"{first} is too old, need {OLDEST} or newer")
    rows = (line.split(",") for line in lines)
    return "\n".join(f"{site:12}{humanize.intcomma(int(birds)):>8}" for site, birds in rows)

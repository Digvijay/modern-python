"""Turns the text of a counts file into a report."""

import humanize
from packaging.version import InvalidVersion, Version

OLDEST = Version("2.9")


def render(text: str) -> str:
    """Return the report. Raise ValueError, with the line number, if the text makes no sense."""
    first, *lines = text.removeprefix("\ufeff").splitlines() or [""]
    check_format(first)
    counts: dict[str, int] = {}
    for number, line in enumerate(lines, start=2):
        if line.strip():
            site, birds = parse(line, number)
            if site in counts:
                raise ValueError(f"line {number}: {site} is listed twice")
            counts[site] = birds
    if not counts:
        raise ValueError("the file contains no counts")
    width = max(12, *(len(site) + 2 for site in counts))
    return "\n".join(f"{site:{width}}{humanize.intcomma(birds):>8}" for site, birds in counts.items())

def check_format(first: str) -> None:
    word, _, number = first.partition(" ")
    try:
        version = Version(number)
    except InvalidVersion:
        word = ""
    if word != "format":
        raise ValueError(f"line 1: expected something like 'format 2.10', got {first!r}")
    if version < OLDEST:
        raise ValueError(f"{first} is too old, need {OLDEST} or newer")


def parse(line: str, number: int) -> tuple[str, int]:
    site, _, birds = (part.strip() for part in line.partition(","))
    if not site or not (birds.isascii() and birds.isdigit()):
        raise ValueError(f"line {number}: expected a site and a whole number, got {line!r}")
    return site, int(birds)

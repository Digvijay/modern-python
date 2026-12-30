"""Shared helpers. The reports import what they need from here."""

from statistics import mean


def share(part: int, whole: int) -> str:
    """Return part of whole as a percentage."""
    return f"{part / whole:.0%}"

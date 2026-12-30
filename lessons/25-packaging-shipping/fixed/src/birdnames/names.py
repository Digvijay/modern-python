import csv
from importlib.resources import files


def load() -> dict[str, str]:
    """Return a dictionary from common to scientific names."""
    text = files("birdnames").joinpath("names.csv").read_text(encoding="utf-8")
    return {row["common"]: row["scientific"] for row in csv.DictReader(text.splitlines())}


def scientific(common: str) -> str:
    """Return the scientific name. Raise LookupError if the table does not have the bird."""
    try:
        return load()[common.strip().casefold()]
    except KeyError:
        raise LookupError(f"no bird called {common!r}") from None

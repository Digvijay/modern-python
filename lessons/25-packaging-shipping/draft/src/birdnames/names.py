import csv
from pathlib import Path

NAMES_FILE = Path(__file__).parent / "names.csv"


def load():
    """Return a dictionary from common to scientific names."""
    with open(NAMES_FILE, encoding="utf-8", newline="") as file:
        return {row["common"]: row["scientific"] for row in csv.DictReader(file)}


def scientific(common):
    return load()[common]

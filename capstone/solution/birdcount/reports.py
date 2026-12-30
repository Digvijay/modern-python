"""Read one volunteer's CSV file. Everything that comes from outside is checked here, and nowhere else."""

import csv
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

COLUMNS = ["report_id", "volunteer", "site", "species", "count", "seen_at"]
MOST = 1_000_000  # the contract's limit for one report


class BadFile(Exception):
    """The file cannot be imported. Each argument is one problem, written for the person who sent the file."""


@dataclass(frozen=True, slots=True)
class Sighting:
    report_id: str
    volunteer: str
    site: str
    species: str
    count: int
    seen_at: datetime  # always UTC


def parse(row: Mapping[str, str]) -> Sighting:
    """Turn one row of text into a sighting, or raise ValueError."""
    text = {column: row[column].strip() for column in COLUMNS}
    for column, value in text.items():
        if not value:
            raise ValueError(f"{column} is empty")
        if any(unicodedata.category(character) == "Cc" for character in value):
            raise ValueError(f"{column} contains a tab, a line break or a control character")
    digits = text["count"]
    if not (digits.isascii() and digits.isdigit() and len(digits) < 100 and int(digits) <= MOST):
        raise ValueError(f"count must be a whole number from 0 to {MOST}, not {digits[:20]!r}")
    seen_at = datetime.fromisoformat(text["seen_at"])
    if seen_at.utcoffset() is None:
        raise ValueError(f"seen_at has no UTC offset: {text['seen_at']!r}")
    return Sighting(
        report_id=text["report_id"],
        volunteer=text["volunteer"],
        site=text["site"],
        species=text["species"],
        count=int(digits),
        seen_at=seen_at.astimezone(UTC),
    )


def read(path: Path) -> list[Sighting]:
    """Return every sighting in the file. If any row is wrong, return nothing and raise BadFile."""
    sightings: dict[str, Sighting] = {}
    problems: list[str] = []
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            rows = csv.reader(file, strict=True)
            header = next(rows, [])
            if header != COLUMNS:
                raise BadFile(f"{path}, line 1: the columns must be {','.join(COLUMNS)}")
            while True:
                line = rows.line_num + 1  # where the next row starts; a quoted field can be longer than a line
                try:
                    fields = next(rows, None)
                    if fields is None:
                        break
                    if not fields:
                        continue
                    if len(fields) != len(COLUMNS):
                        raise ValueError(f"{len(fields)} fields instead of {len(COLUMNS)}")
                    sighting = parse(dict(zip(COLUMNS, fields, strict=True)))
                    if sighting.report_id in sightings:
                        raise ValueError(f"report_id {sighting.report_id!r} appears twice in this file")
                    sightings[sighting.report_id] = sighting
                except csv.Error as error:
                    problems.append(f"{path}, line {line}: not valid CSV, check the quotation marks ({error})")
                    break  # what follows cannot be split into rows any more
                except (ValueError, OverflowError) as error:
                    if isinstance(error, UnicodeDecodeError):
                        raise
                    problems.append(f"{path}, line {line}: {error}")
    except OSError as error:
        raise BadFile(f"{path}: {error.strerror}") from error
    except UnicodeDecodeError as error:
        raise BadFile(f"{path}: not a UTF-8 file ({error.reason})") from error
    except csv.Error as error:
        raise BadFile(f"{path}, line 1: not valid CSV, check the quotation marks ({error})") from error
    if problems:
        raise BadFile(*problems)
    return list(sightings.values())

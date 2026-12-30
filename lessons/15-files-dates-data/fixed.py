import csv
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("Europe/Stockholm")  # the volunteers write what their watches say
COLUMNS = ["site", "observer", "when", "bird", "count"]


def parse_time(text: str) -> datetime:
    """Read ISO order, or the day-first order of the old program. Return UTC."""
    pattern = "%d/%m/%Y %H:%M" if "/" in text else "%Y-%m-%d %H:%M"
    local = datetime.strptime(text, pattern).replace(tzinfo=ZONE)
    if local.utcoffset() != local.replace(fold=1).utcoffset():
        raise ValueError(f"{text}: the clocks changed, so this time never was, or came twice")
    return local.astimezone(UTC)


def clean_row(row: dict[str, str]) -> dict[str, str | int]:
    """Return the row with real values, or raise ValueError with the reason."""
    if None in row:
        raise ValueError("too many fields")
    if empty := [name for name in COLUMNS if not row[name].strip()]:
        raise ValueError(f"nothing in {', '.join(empty)}")
    count = row["count"].strip()
    if not (count.isascii() and count.isdigit()):
        raise ValueError(f"{count!r} is not a count")
    return {**row, "when": parse_time(row["when"]).isoformat(), "count": int(count)}


def clean(path: Path, encoding: str) -> tuple[list[dict[str, str | int]], list[str]]:
    """Return the usable rows, and one sentence for each rejected line."""
    rows, rejected = [], []
    with path.open(encoding=encoding, newline="") as file:
        reader = csv.DictReader(file, restval="", strict=True)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"unexpected header: {reader.fieldnames}")
        for row in reader:
            try:
                rows.append(clean_row(row))
            except (ValueError, OverflowError) as error:
                rejected.append(f"line {reader.line_num}: {error}")
    return rows, rejected


def main() -> None:
    try:
        rows, rejected = clean(Path(sys.argv[1]), encoding="cp1252")
    except (ValueError, csv.Error) as error:
        sys.exit(f"the file was not imported: {error}")
    for row in rows:
        print(json.dumps(row, ensure_ascii=False))
    print(f"{len(rows)} rows accepted, {len(rejected)} rejected", *rejected, sep="\n  ")


main()

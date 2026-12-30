"""The bird count on the command line."""

import argparse
import csv
import json
import os
import sqlite3
import sys
from collections.abc import Iterable, Sequence
from dataclasses import asdict

import core


def whole_number(text: str) -> int:
    if not (text.isascii() and text.isdecimal() and len(text) <= 9):
        raise argparse.ArgumentTypeError(f"{text[:20]!r} is not a whole number of birds")
    return int(text)


def rows_from(lines: Iterable[str]) -> list[tuple[str, str, int]]:
    """Read and check everything, before anybody opens the database."""
    reader = csv.reader(lines, strict=True)
    rows = []
    try:
        for row in reader:
            if not row:  # a blank line
                continue
            if len(row) != 3:
                raise core.Invalid("expected site,species,count")
            site, species, count = row
            rows.append(core.checked(site, species, whole_number(count.strip())))
    except (core.Invalid, argparse.ArgumentTypeError, csv.Error) as error:
        raise core.Invalid(f"line {reader.line_num}: {error}") from None
    if not rows:
        raise core.Invalid("the input is empty")
    return rows


def read_file(name: str) -> list[tuple[str, str, int]]:
    source = sys.stdin.fileno() if name == "-" else name
    with open(source, encoding="utf-8-sig", newline="", closefd=name != "-") as lines:
        return rows_from(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="birds", description=__doc__, allow_abbrev=False)
    parser.add_argument("--db", default=os.environ.get("BIRDS_DB"), help="database file (default: $BIRDS_DB)")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    volunteer = commands.add_parser("volunteer", help="register a volunteer and print the token")
    volunteer.add_argument("name")

    add = commands.add_parser("add", help="add one sighting")
    add.add_argument("site")
    add.add_argument("species")
    add.add_argument("count", type=whole_number)

    show = commands.add_parser("list", help="show the sightings of one volunteer")
    show.add_argument("--json", action="store_true", help="one JSON object per line")

    load = commands.add_parser("import", help="add sightings from lines of site,species,count")
    load.add_argument("file", nargs="?", default="-", help="a CSV file, or - for standard input (the default)")

    for command in (add, show, load):
        command.add_argument("--as", dest="volunteer", required=True, metavar="NAME", help="whose sightings")
    return parser


def run(args: argparse.Namespace) -> list[str]:
    """Do the work and return the lines of the result. The database is open only as long as it is needed."""
    rows = read_file(args.file) if args.command == "import" else []
    with core.store(args.db) as db:
        match args.command:
            case "volunteer":
                return [core.add_volunteer(db, args.name)]
            case "add":
                return [str(core.add(db, args.volunteer, args.site, args.species, args.count).id)]
            case "import":
                added = core.add_many(db, args.volunteer, rows)
            case _:
                sightings = core.own(db, args.volunteer)
    if args.command == "import":  # the transaction is complete, so this is true now
        print(added, "added", file=sys.stderr)
        return []
    if args.json:
        return [json.dumps(asdict(sighting)) for sighting in sightings]
    return [f"{s.id:>4}  {s.site:<12} {s.species:<10} {s.count:>5}" for s in sightings]


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.db:
        parser.error("no database: use --db or set BIRDS_DB")
    try:
        lines = run(args)
    except (core.Problem, OSError, UnicodeError, sqlite3.Error) as error:
        print(f"birds: {error}", file=sys.stderr)
        return 1
    try:
        for line in lines:
            print(line)
        print(end="", flush=True)
    except OSError as error:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())  # or Python fails once more at its end
        if isinstance(error, BrokenPipeError) and args.command == "list":
            return 0  # `| head` has seen enough
        print(f"birds: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

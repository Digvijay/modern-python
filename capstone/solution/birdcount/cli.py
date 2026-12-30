"""The command line. Results go to stdout, problems to stderr, and the exit status says which it was."""

import argparse
import json
import sqlite3
import sys
from collections.abc import Sequence
from pathlib import Path

from birdcount import reports, store


def import_files(db_path: Path, paths: Sequence[Path]) -> int:
    """Import each file completely or not at all. A refused file does not stop the others."""
    refused = 0
    with store.connect(db_path, create=True) as db:
        for path in paths:
            try:
                sightings = reports.read(path)
            except reports.BadFile as error:
                refused += 1
                print(*error.args, sep="\n", file=sys.stderr)
            else:
                store.save(db, sightings)
                print(f"{path}: {len(sightings)} sightings")
    if refused:
        print(f"{refused} of {len(paths)} files refused, nothing imported from them", file=sys.stderr)
    return 1 if refused else 0


def show_totals(db_path: Path, site: str | None) -> int:
    with store.connect(db_path) as db:
        for total in store.totals(db, site):
            print(total.site, total.species, total.count, sep="\t")
    return 0


def write_whole(target: Path, text: str) -> None:
    """Write the file completely or not at all, and never over something else on the way."""
    unfinished = target.with_name(f"{target.name}.part")
    with unfinished.open("x", encoding="utf-8") as file:
        try:
            file.write(text)
            file.close()
            unfinished.replace(target)
        finally:
            unfinished.unlink(missing_ok=True)


def export(db_path: Path, target: Path) -> int:
    with store.connect(db_path) as db:
        rows = [{**total._asdict(), "last_seen": total.last_seen.isoformat()} for total in store.totals(db)]
    if target.is_dir():
        raise IsADirectoryError(f"{target} is a folder, not a file")
    if target.exists() and target.samefile(db_path):
        raise FileExistsError(f"{target} is the database; choose another name for the export")
    write_whole(target, json.dumps({"totals": rows}, ensure_ascii=False, indent=2) + "\n")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="birdcount", description="Import and report the yearly bird count.")
    parser.add_argument("--db", type=Path, required=True, help="the SQLite database file")
    commands = parser.add_subparsers(dest="command", required=True)
    importing = commands.add_parser("import", help="import volunteers' CSV files")
    importing.add_argument("files", type=Path, nargs="+", metavar="FILE")
    reporting = commands.add_parser("totals", help="print site, species and count, separated by tabs")
    reporting.add_argument("--site", help="only this site")
    exporting = commands.add_parser("export", help="write the totals to a JSON file")
    exporting.add_argument("target", type=Path, metavar="FILE")
    args = parser.parse_args(argv)
    try:
        match args.command:
            case "import":
                return import_files(args.db, args.files)
            case "totals":
                return show_totals(args.db, args.site)
            case _:
                return export(args.db, args.target)
    except sqlite3.Error as error:
        print(f"birdcount: {args.db}: {error}", file=sys.stderr)
    except OSError as error:
        print(f"birdcount: {error}", file=sys.stderr)
    return 1

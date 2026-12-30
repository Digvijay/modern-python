"""Command line interface for the bird count tool."""

import argparse
import json

from birdcount.importer import parse_row, read_rows
from birdcount.storage import BirdDatabase


def import_files(db, paths):
    """Import every file and store its reports."""
    for path in paths:
        try:
            imported = 0
            for fields in read_rows(path):
                row = parse_row(fields)
                if row:
                    db.add(row)
                    imported += 1
            print(f"Imported {imported} reports from {path}")
        except Exception as e:
            print(f"Warning: could not import {path}: {e}")
        finally:
            db.commit()


def show_totals(db, site):
    """Print the totals as a table."""
    for place, species, count, _ in db.totals(site):
        print(f"{place}\t{species}\t{count}")


def export_json(db, path):
    """Export all totals to a JSON file."""
    totals = [
        {"site": site, "species": species, "count": count, "last_seen": last_seen}
        for site, species, count, last_seen in db.totals()
    ]
    with open(path, "w") as file:
        json.dump({"totals": totals}, file, indent=2)
    print(f"Exported {len(totals)} totals to {path}")


def main():
    parser = argparse.ArgumentParser(prog="birdcount", description="Bird count tool")
    parser.add_argument("--db", required=True, help="Path to the SQLite database")
    subparsers = parser.add_subparsers(dest="command", required=True)

    import_parser = subparsers.add_parser("import", help="Import CSV files")
    import_parser.add_argument("files", nargs="+")

    totals_parser = subparsers.add_parser("totals", help="Show totals per site and species")
    totals_parser.add_argument("--site", help="Only show this site")

    export_parser = subparsers.add_parser("export", help="Export totals as JSON")
    export_parser.add_argument("file")

    args = parser.parse_args()
    db = BirdDatabase(args.db)

    if args.command == "import":
        import_files(db, args.files)
    elif args.command == "totals":
        show_totals(db, args.site)
    elif args.command == "export":
        export_json(db, args.file)

    db.close()

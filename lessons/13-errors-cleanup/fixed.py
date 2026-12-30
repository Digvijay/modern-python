import json
import sys
from collections import Counter
from pathlib import Path


class BadReport(Exception):
    """A report file that cannot be counted. The message says which file and why."""


def read_report(path: Path) -> dict[str, int]:
    """Return the counts of one file, or raise BadReport."""
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError) as error:
        raise BadReport(f"{path.name}: not JSON in UTF-8") from error
    match report:
        case {"counts": dict(counts)}:
            for bird, count in counts.items():
                if type(count) is not int or count < 0:  # True would pass as an int
                    raise BadReport(f"{path.name}: the count for {bird} is {count!r}")
            return counts
        case _:
            raise BadReport(f"{path.name}: no counts in it")


def import_reports(folder: Path) -> tuple[Counter[str], list[BadReport]]:
    """Add up the good files. Return the totals and what was rejected."""
    totals: Counter[str] = Counter()
    rejected = []
    for path in sorted(folder.glob("*.json")):
        try:
            counts = read_report(path)
        except BadReport as error:
            rejected.append(error)
        else:
            totals.update(counts)
    return totals, rejected


def save(totals: Counter[str], target: Path) -> None:
    """Replace the file in one step. Readers find the old totals or the new ones, never a part."""
    unfinished = target.with_name(target.name + ".tmp")
    try:
        unfinished.write_text(json.dumps(totals, indent=2), encoding="utf-8")
        unfinished.replace(target)
    finally:
        unfinished.unlink(missing_ok=True)


def main() -> int:
    totals, rejected = import_reports(Path(sys.argv[1]))
    for problem in rejected:
        print("rejected:", problem, file=sys.stderr)
    if not totals:
        print("no usable report found, the old totals stay", file=sys.stderr)
        return 4
    save(totals, Path(sys.argv[2]))
    print(f"saved {totals.total()} birds")
    return 3 if rejected else 0


sys.exit(main())

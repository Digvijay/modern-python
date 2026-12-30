import logging
import sys
from pathlib import Path

from quiet_reader import read_lines

log = logging.getLogger("bird_import")


def import_report(path: Path, volunteer_id: int) -> dict[str, int]:
    """Add up a report. A line that cannot be used is logged and skipped."""
    totals = {"robin": 0, "wren": 0}
    skipped = 0
    log.info("import started for volunteer %d", volunteer_id)
    for number, line in enumerate(read_lines(path), start=1):
        try:
            bird, text = line.split(";")
            count = int(text)
            if count < 0:
                raise ValueError(f"negative count {count}")
            totals[bird.strip()] += count
        except (KeyError, ValueError):
            log.exception("line %d skipped: %r", number, line)
            skipped += 1
    log.log(logging.WARNING if skipped else logging.INFO, "import finished, %d lines skipped", skipped)
    return totals


def main() -> None:
    logging.basicConfig(
        filename=sys.argv[1],
        level=logging.DEBUG,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("report.txt")
    try:
        totals = import_report(path, volunteer_id=17)
    except Exception:
        log.exception("import stopped")
        raise
    print("robins:", totals["robin"])


if __name__ == "__main__":
    main()

"""Reading and validating the volunteers' CSV files."""

import logging
import os
from datetime import datetime

logger = logging.getLogger(__name__)


def read_rows(path, rows=[]):
    """Read all unique rows from a CSV file."""
    with open(path, encoding="utf-8", errors="ignore") as file:
        next(file)  # header
        for line in file:
            fields = [field.strip() for field in line.split(",")]
            # Avoid duplicates and empty lines
            if line.strip() and fields not in rows:
                rows.append(fields)
    return rows


def parse_row(fields):
    """Validate one row and convert it to a dictionary. Returns None for incomplete rows."""
    report_id, volunteer, site, species, count, seen_at = fields

    count = int(float(count)) if count else None
    if not report_id or not species or not count:
        logger.info("Skipping incomplete row: %s", fields)
        return None

    return {
        "report_id": report_id,
        "volunteer": volunteer,
        "site": site,
        "species": species,
        "count": count,
        "seen_at": datetime.strptime(seen_at[:19], "%Y-%m-%dT%H:%M:%S"),
    }

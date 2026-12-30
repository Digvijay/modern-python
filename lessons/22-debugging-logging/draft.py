"""Prompt: "Add logging to my import script. Write everything to a log file, with debug details, so that I can see
afterwards why a line failed. The import must not stop because of one bad line."
"""

import logging
import sys
from pathlib import Path

from reader import read_lines

logging.basicConfig(
    filename=sys.argv[1],
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
)

totals = {"robin": 0, "wren": 0}
volunteer = {"name": "Ana", "email": "ana@example.org", "token": "tok-7f3a91"}


def import_report(path, volunteer):
    logging.info(f"Starting import for {volunteer}")
    for line in read_lines(path):
        logging.debug(f"Processing line: {line}")
        try:
            bird, count = line.split(";")
            totals[bird.strip()] += int(count)
        except Exception as e:
            logging.error(f"Error processing line: {e}")
    logging.info("Import finished successfully")


import_report(Path(__file__).with_name("report.txt"), volunteer)
print("robins:", totals["robin"])

"""The command `birdreport FILE`."""

import argparse
import sys
from pathlib import Path

from birdreport.report import render


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the yearly bird count.")
    parser.add_argument("file", type=Path)
    file = parser.parse_args().file
    try:
        print(render(file.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        sys.exit(f"birdreport: {file}: {error}")

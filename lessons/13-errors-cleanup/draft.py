"""Prompt: "Volunteers send their counts as JSON files in a folder. Add them all up and save the totals as JSON for the
website. One bad file must not stop the import."
"""

import json
import sys
from pathlib import Path


def import_reports(folder):
    totals = {}
    for path in sorted(folder.glob("*.json")):
        try:
            report = json.loads(path.read_text())
            for bird, count in report["counts"].items():
                totals[bird] = totals.get(bird, 0) + count
        except Exception:
            print(f"Skipped {path.name}: not a valid report")
    return totals


def save(totals, target):
    try:
        with open(target, "w") as file:
            json.dump(totals, file, indent=2)
    except Exception as error:
        print(f"Could not save the totals: {error}")


totals = import_reports(Path(sys.argv[1]))
save(totals, Path(sys.argv[2]))
print(f"Import finished: {sum(totals.values())} birds")

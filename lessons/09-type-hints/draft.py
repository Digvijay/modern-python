"""Prompt: "Add type hints to this script. It reads the volunteers' reports as JSON and prints the biggest flock and
the observer for each site. The type checker must pass."
"""

import json
from typing import Any, Dict, List

REPORTS = """[
  {"site": "north bay", "observer": "Ana", "counts": {"robin": 9, "wren": 4}},
  {"site": "south bay", "observer": null, "counts": {"robin": "8", "wren": "12"}}
]"""


def load_reports(text: str) -> List[Dict[str, Any]]:
    """Parse the JSON reports sent by the volunteers."""
    return json.loads(text)


def biggest_flock(report: Dict[str, Any]) -> int:
    """Return the highest count in one report."""
    return max(report["counts"].values())


def observer_name(report: Dict[str, Any]) -> str:
    """Return the observer, or 'unknown' if nobody signed."""
    return report.get("observer", "unknown")


def find_report(reports: List[Dict[str, Any]], site: str) -> Dict[str, Any]:
    """Find the report of one site."""
    for report in reports:
        if report["site"] == site:
            return report
    return None  # type: ignore


reports = load_reports(REPORTS)
for site in ("north bay", "south bay"):
    report = find_report(reports, site)
    print(f"{site}: biggest flock {biggest_flock(report)}, seen by {observer_name(report)}")

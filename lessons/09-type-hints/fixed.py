import json
from typing import TypedDict

REPORTS = """[
  {"site": "north bay", "observer": "Ana", "counts": {"robin": 9, "wren": 4}},
  {"site": "south bay", "observer": null, "counts": {"robin": "8", "wren": "12"}}
]"""


class Report(TypedDict):
    site: str
    observer: str | None
    counts: dict[str, int]


def parse_count(value: object) -> int:
    """Accept 12 and "12". Everything else is a ValueError."""
    if isinstance(value, bool) or not isinstance(value, int | str):
        raise ValueError(f"a count must be a whole number, not {value!r}")
    count = int(value)
    if count < 0:
        raise ValueError(f"a count cannot be negative: {count}")
    return count


def parse_report(data: object) -> Report:
    """Turn unknown data into a report, or say why it is none."""
    if not isinstance(data, dict):
        raise ValueError(f"a report must be an object, not {data!r}")
    site, observer, counts = data.get("site"), data.get("observer"), data.get("counts")
    if not isinstance(site, str) or not isinstance(observer, str | None) or not isinstance(counts, dict):
        raise ValueError(f"a report needs a site, an observer or null, and counts: {data!r}")
    return Report(site=site, observer=observer, counts={bird: parse_count(count) for bird, count in counts.items()})


def load_reports(text: str) -> list[Report]:
    data: object = json.loads(text)
    if not isinstance(data, list):
        raise ValueError("expected a list of reports")
    return [parse_report(item) for item in data]


def biggest_flock(report: Report) -> int:
    return max(report["counts"].values(), default=0)


def observer_name(report: Report) -> str:
    return report["observer"] or "unknown"


def find_report(reports: list[Report], site: str) -> Report | None:
    return next((report for report in reports if report["site"] == site), None)


reports = load_reports(REPORTS)
for site in ("north bay", "south bay", "old quay"):
    report = find_report(reports, site)
    if report is None:
        print(f"{site}: no report")
    else:
        print(f"{site}: biggest flock {biggest_flock(report)}, seen by {observer_name(report)}")

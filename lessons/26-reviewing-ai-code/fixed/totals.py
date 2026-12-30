from collections.abc import Iterable
from typing import TypedDict


class Report(TypedDict):
    id: str
    version: int
    count: int


def total(reports: Iterable[Report]) -> int:
    """Birds counted this year. Of several versions of a report, only the highest counts, in whatever order they come."""
    latest: dict[str, Report] = {}
    disputed: set[str] = set()  # reports whose highest version so far came with two different counts
    for report in reports:
        known = latest.get(report["id"])
        if known is None or report["version"] > known["version"]:
            latest[report["id"]] = report
            disputed.discard(report["id"])
        elif report["version"] == known["version"] and report["count"] != known["count"]:
            disputed.add(report["id"])
    if disputed:
        raise ValueError(f"the same version with different counts: {', '.join(sorted(disputed))}")
    return sum(report["count"] for report in latest.values())

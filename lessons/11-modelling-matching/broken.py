"""POSTPONED was added last week. A postponed visit still needs volunteers. Who should have noticed?"""

from enum import StrEnum


class Status(StrEnum):
    PLANNED = "planned"
    DONE = "done"
    CANCELLED = "cancelled"
    POSTPONED = "postponed"


def needs_volunteers(status: Status) -> bool:
    match status:
        case Status.PLANNED:
            return True
        case _:
            return False


for status in Status:
    print(f"{status}: {needs_volunteers(status)}")

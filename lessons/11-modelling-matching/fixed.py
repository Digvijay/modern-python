from collections.abc import Mapping
from dataclasses import dataclass
from typing import assert_never


@dataclass(frozen=True)
class Planned:
    date: str


@dataclass(frozen=True)
class Done:
    counts: frozendict[str, int]


@dataclass(frozen=True)
class Cancelled:
    reason: str


type Outcome = Planned | Done | Cancelled


@dataclass(frozen=True)
class Visit:
    site: str
    outcome: Outcome


def parse_count(value: object) -> int:
    """Accept 12 and "12". Everything else is a ValueError."""
    if isinstance(value, bool) or not isinstance(value, int | str):
        raise ValueError(f"a count must be a whole number, not {value!r}")
    count = int(value)
    if count < 0:
        raise ValueError(f"a count cannot be negative: {count}")
    return count


def parse_outcome(fields: Mapping[object, object]) -> Outcome:
    """Sort the fields into one kind, or refuse them."""
    match fields:
        case {"status": "planned", "date": str(date), **rest} if not rest:
            return Planned(date)
        case {"status": "done", "counts": dict(counts), **rest} if not rest:
            return Done(frozendict({bird: parse_count(count) for bird, count in counts.items()}))
        case {"status": "cancelled", "reason": str(reason), **rest} if not rest:
            return Cancelled(reason)
        case _:
            raise ValueError("fits no kind of visit")


def parse_visit(row: object) -> Visit:
    match row:
        case {"site": str(site), **fields}:
            return Visit(site, parse_outcome(fields))
        case _:
            raise ValueError("a visit needs a site")


def status_line(outcome: Outcome) -> str:
    match outcome:
        case Planned(date):
            return f"planned for {date}"
        case Done(counts):
            return f"done, birds seen: {sum(counts.values())}"
        case Cancelled(reason):
            return f"cancelled because of {reason}"
        case _:
            assert_never(outcome)


def report_line(row: object) -> str:
    try:
        visit = parse_visit(row)
    except ValueError as error:
        return f"REJECTED, {error}: {row}"
    return f"{visit.site}: {status_line(visit.outcome)}"


visits = [
    {"site": "north bay", "status": "done", "counts": {"robin": 3, "wren": 4}},
    {"site": "south bay", "status": "planned", "date": "2 June"},
    {"site": "mill pond", "status": "cancelled", "reason": "fog", "counts": {"robin": 1}},
    {"site": "long wall", "status": "cancelled", "reason": "storm"},
    {"site": "old quay", "status": "canceled", "reason": "no boat"},
]
for row in visits:
    print(report_line(row))

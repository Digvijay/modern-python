from dataclasses import dataclass
from typing import assert_never


@dataclass(frozen=True)
class Planned:
    date: str


@dataclass(frozen=True)
class Cancelled:
    reason: str


@dataclass(frozen=True)
class Postponed:
    until: str


type Outcome = Planned | Cancelled | Postponed


def with_net(outcome: Outcome) -> str:
    match outcome:
        case Planned(date):
            return f"planned for {date}"
        case Cancelled(reason):
            return f"cancelled because of {reason}"
        case _:
            assert_never(outcome)


def with_guess(outcome: Outcome) -> str:
    match outcome:
        case Planned(date):
            return f"planned for {date}"
        case _:
            return "cancelled"


print(with_guess(Postponed("9 June")))

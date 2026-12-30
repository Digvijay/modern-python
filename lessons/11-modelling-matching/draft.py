"""Prompt: "We get visits as dictionaries with a status: planned, done or cancelled. Write a function that turns one
visit into a line for the weekly report. Use match, and avoid magic strings."
"""

PLANNED = "planned"
DONE = "done"
CANCELLED = "cancelled"

visits = [
    {"site": "north bay", "status": "done", "counts": {"robin": 3, "wren": 4}},
    {"site": "south bay", "status": "planned", "date": "2 June"},
    {"site": "mill pond", "status": "cancelled", "reason": "fog", "counts": {"robin": 1}},
    {"site": "long wall", "status": "cancelled", "reason": "storm"},
    {"site": "old quay", "status": "canceled", "reason": "no boat"},
]


def status_line(visit):
    """Describe one visit for the weekly report."""
    match visit:
        case {"status": DONE, "counts": counts}:
            return f"done, birds seen: {sum(counts.values())}"
        case {"status": PLANNED, "date": date}:
            return f"planned for {date}"
        case {"status": CANCELLED, "reason": reason}:
            return f"cancelled because of {reason}"
        case _:
            return "unknown status"


for visit in visits:
    print(f"{visit['site']}: {status_line(visit)}")

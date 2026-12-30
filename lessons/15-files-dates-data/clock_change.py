from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

STOCKHOLM = ZoneInfo("Europe/Stockholm")


def show(start, end):
    print(f"{start:%d %B %H:%M} to {end:%d %B %H:%M}")
    print("  end - start:       ", end - start)
    print("  the same, in UTC:  ", end.astimezone(UTC) - start.astimezone(UTC))


show(datetime(2026, 3, 28, 22, tzinfo=STOCKHOLM), datetime(2026, 3, 29, 6, tzinfo=STOCKHOLM))
show(datetime(2026, 10, 24, 22, tzinfo=STOCKHOLM), datetime(2026, 10, 25, 6, tzinfo=STOCKHOLM))

missing = datetime(2026, 3, 29, 2, 30, tzinfo=STOCKHOLM)
print("a time that never was:", missing, "->", missing.astimezone(UTC).astimezone(STOCKHOLM))
first = datetime(2026, 10, 25, 2, 30, tzinfo=STOCKHOLM)
second = first.replace(fold=1)
print("a time that came twice:", first.astimezone(UTC).time(), "and", second.astimezone(UTC).time(), "in UTC")

start = datetime(2026, 3, 28, 22, tzinfo=STOCKHOLM)
print("tomorrow, same time:", start + timedelta(days=1))
print("24 hours later:     ", (start.astimezone(UTC) + timedelta(days=1)).astimezone(STOCKHOLM))

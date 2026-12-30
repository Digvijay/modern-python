from datetime import UTC, datetime
from zoneinfo import ZoneInfo

naive = datetime(2026, 6, 14, 12, 0)
aware = datetime(2026, 6, 14, 12, 0, tzinfo=UTC)
print("naive:", naive, "| aware:", aware)
print("equal?", naive == aware)
try:
    print(naive < aware)
except TypeError as error:
    print("TypeError:", error)

print("same moment:", aware.astimezone(ZoneInfo("Europe/Stockholm")), "| equal?", end=" ")
print(aware == aware.astimezone(ZoneInfo("Europe/Stockholm")))
print("this computer thinks the naive one is", naive.astimezone(UTC))

from datetime import UTC, datetime

now = datetime(2026, 6, 14, 3, 40, tzinfo=UTC)
print("isoformat:", now.isoformat())
print("read back:", datetime.fromisoformat("2026-06-14T03:40:00Z") == now)

for text in ("2026-06-14", "20260614T0340Z", "14/06/2026", "2026-6-14"):
    try:
        print(f"{text!r:18}", datetime.fromisoformat(text))
    except ValueError as error:
        print(f"{text!r:18}", "ValueError:", error)

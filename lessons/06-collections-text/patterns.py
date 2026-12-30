import re

report = "2026-05-09 robin: 3, wren: 12"
print(re.findall(r"(\w+): (\d+)", report))

found = re.search(r"(?P<year>\d{4})-(?P<month>\d\d)", report)
if found:
    print(found["year"], found["month"])
print(re.fullmatch(r"\d+", "12 birds"), re.sub(r"\d", "#", "wren: 12"))

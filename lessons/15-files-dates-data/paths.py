from pathlib import Path

report = Path("reports") / "2026" / "north-bay.csv"
print(report)
print("name:", report.name, "| stem:", report.stem, "| suffix:", report.suffix, "| parent:", report.parent)
print("as JSON:", report.with_suffix(".json"))
print("a trap:", Path("reports") / "/2026")

here = Path(__file__).parent
print("CSV files next to this program:", [path.name for path in sorted(here.glob("*.csv"))])

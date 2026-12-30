from collections.abc import Iterable

from data import known_species, report_rows


def clean(name: str) -> str:
    return " ".join(name.split()).lower()


def summarise(rows: Iterable[tuple[str, str, int]], species: Iterable[str]) -> tuple[dict[str, int], list[str]]:
    """Return the total for each known bird, and the rows that name an unknown one."""
    known = frozenset(species)
    totals: dict[str, int] = {}
    unknown = []
    for _, bird, count in rows:
        name = clean(bird)
        if name in known:
            totals[name] = totals.get(name, 0) + count
        else:
            unknown.append(name)
    return totals, unknown


if __name__ == "__main__":
    totals, unknown = summarise(report_rows(), known_species())
    print(f"{sum(totals.values())} birds counted, {len(unknown)} rows to check by hand")

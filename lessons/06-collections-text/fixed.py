from collections import Counter
from pathlib import Path
from unicodedata import normalize


def bird_key(name: str) -> str:
    """Return one spelling for every way to write the same name."""
    return normalize("NFC", name.strip().casefold())


def add_up(text: str) -> Counter[str]:
    """Return the birds per species. A line that is not 'bird;count' raises ValueError."""
    totals: Counter[str] = Counter()
    for line in text.splitlines():
        bird, count = line.split(";")
        if not bird.strip() or not count.strip().isdecimal():
            raise ValueError(f"not a sighting: {line!r}")
        totals[bird_key(bird)] += int(count)
    return totals


if __name__ == "__main__":
    path = Path(__file__).with_name("reeds.csv")
    totals = add_up(path.read_text(encoding="utf-8-sig"))
    species = sorted(bird for bird, total in totals.items() if total > 0)

    print(f"site: {path.stem}")
    if totals["heron"] == 0:
        print("nobody saw a heron")
    print(f"{len(species)} species: {', '.join(species)}")

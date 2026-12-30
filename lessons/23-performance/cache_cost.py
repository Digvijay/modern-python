"""Does a cache help? That depends on how often the same question comes back."""

from functools import cache, partial
from timeit import repeat


def clean(name):
    return " ".join(name.split()).lower()


def run(function, names):
    for name in names:
        function(name)


def run_with_new_cache(names):
    run(cache(clean), names)


for label, names in {
    "100 names, asked 1,000 times each": [f"  Species {number % 100}" for number in range(100_000)],
    "100,000 names, asked once each": [f"  Species {number}" for number in range(100_000)],
}.items():
    plain = min(repeat(partial(run, clean, names), number=1, repeat=5))
    cached = min(repeat(partial(run_with_new_cache, names), number=1, repeat=5))
    print(f"{label:<35} with a cache: {cached / plain:.1f} times the time")

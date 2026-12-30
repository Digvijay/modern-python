"""The checker accepts both calls, and the second line is wrong. Which hint promises too little?"""

from collections.abc import Iterable


def summary(counts: Iterable[int]) -> str:
    return f"{sum(counts)} birds in {sum(1 for _ in counts)} flocks"


print(summary([9, 4]))
print(summary(int(word) for word in "8 12".split()))

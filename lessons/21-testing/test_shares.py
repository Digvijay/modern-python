from hypothesis import given
from hypothesis import strategies as st


def shares(counts):
    """Each bird's share of the total, in whole per cent."""
    total = sum(counts.values())
    return {bird: round(100 * count / total) for bird, count in counts.items()}


def fair_shares(counts):
    """The same, but the shares add up to 100. If nothing was counted, each share is 0."""
    total = sum(counts.values())
    if total == 0:
        return dict.fromkeys(counts, 0)
    result = {bird: 100 * count // total for bird, count in counts.items()}
    by_remainder = sorted(counts, key=lambda bird: 100 * counts[bird] % total, reverse=True)
    for bird in by_remainder[: 100 - sum(result.values())]:
        result[bird] += 1
    return result


def test_an_example():
    assert shares({"robin": 3, "wren": 1}) == {"robin": 75, "wren": 25}


birds = st.sampled_from(["robin", "wren", "owl", "heron"])
some_counts = st.dictionaries(birds, st.integers(1, 1000), min_size=1)
any_counts = st.dictionaries(birds, st.integers(0, 1000))


@given(some_counts)
def test_plain_shares_add_up(counts):
    assert sum(shares(counts).values()) == 100


@given(any_counts)
def test_fair_shares_add_up(counts):
    result = fair_shares(counts)
    total = sum(counts.values())
    assert result.keys() == counts.keys()
    assert sum(result.values()) == (100 if total else 0)
    for bird, count in counts.items():
        assert total == 0 or abs(result[bird] * total - 100 * count) < total

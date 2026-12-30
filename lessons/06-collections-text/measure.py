from timeit import repeat


def fastest(job, times):
    """Return the shortest time of five attempts, per run, which is the one least disturbed by other work."""
    return min(repeat(job, number=times, repeat=5)) / times


def ratio(size):
    ring_list = list(range(size))
    ring_set = set(ring_list)
    slow = fastest(lambda: -1 in ring_list, max(5, 200_000 // size))
    quick = fastest(lambda: -1 in ring_set, 100_000)
    return slow / quick


for size in (10, 1_000, 100_000):
    print(f"{size:>7,} items: the list takes {ratio(size):,.0f} times as long as the set")

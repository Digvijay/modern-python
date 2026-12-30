"""Small choices, compared on 100,000 numbers. Each figure is a multiple of the first line."""

from timeit import repeat

counts = list(range(100_000))


def twice(count):
    return count * 2


def comprehension():
    return [count * 2 for count in counts]


def loop():
    result = []
    for count in counts:
        result.append(count * 2)
    return result


def comprehension_that_calls():
    return [twice(count) for count in counts]


def add_in_a_loop():
    total = 0
    for count in counts:
        total += count
    return total


def built_in_sum():
    return sum(counts)


baseline = 0.0
for function in (comprehension, loop, comprehension_that_calls, add_in_a_loop, built_in_sum):
    best = min(repeat(function, number=10, repeat=9))
    baseline = baseline or best
    print(f"{function.__name__:<25} {best / baseline:5.2f}")

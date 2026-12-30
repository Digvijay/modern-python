from timeit import repeat

for size in (10, 1_000, 1_000_000):
    numbers = range(size)
    runs = 2_000_000 // size
    with_list = min(repeat(lambda: sum([n * 2 for n in numbers]), number=runs, repeat=3))
    with_generator = min(repeat(lambda: sum(n * 2 for n in numbers), number=runs, repeat=3))
    print(f"{size:>9} items: the generator takes {with_generator / with_list:.1f} times as long as the list")

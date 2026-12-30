import re
import timeit


def table(pattern, lengths, make_text):
    """Print how much longer the search takes when the text grows, compared with the shortest text."""
    compiled = re.compile(pattern)
    times = [min(timeit.repeat(lambda: compiled.search(make_text(n)), number=1, repeat=3)) for n in lengths]
    print(pattern)
    print("  characters:", *(f"{n:>6}" for n in lengths))
    print("  time      :", *(f"{t / times[0]:>5.0f}x" for t in times))


table(r"^(\w+\s?)*!", (16, 18, 20, 22), lambda n: "a" * n)
table(r"^(\w+\s)*\w*!", (16, 18, 20, 22), lambda n: "a" * n)
table(r"\s+$", (1_000, 2_000, 4_000, 8_000), lambda n: " " * n + "x")

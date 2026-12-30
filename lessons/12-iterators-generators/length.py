from collections.abc import Iterator


def read_birds() -> Iterator[str]:
    yield "robin"
    yield "wren"


birds = read_birds()
for bird in birds:
    print(bird)
for bird in birds:
    print("again:", bird)
print(len(birds))

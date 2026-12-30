from contextlib import closing


def plates():
    print("  opened")
    try:
        yield "robin"
        yield "wren"
    finally:
        print("  closed")


print("1. leaving a loop early:")
for bird in plates():
    break
print("  after the loop")

print("2. the same, but the generator has a name:")
kept = plates()
for bird in kept:
    break
print("  after the loop, still open")
kept.close()

print("3. with closing:")
with closing(plates()) as birds:
    print("  first:", next(birds))
print("  after the block")

from collections import Counter, deque, namedtuple

birds = ["wren", "owl", "wren"]
place = ("north bay", 54.1)
counts = {"wren": 3, "owl": 1}
unique = {"wren", "owl", "wren"}

print(birds[0], place[1], counts["owl"], len(unique), "owl" in unique)
print(type({}), type(set()), type((1)), type((1,)))

fixed = frozendict(wren=3)
try:
    fixed["owl"] = 1
except TypeError as error:
    print(error)
print(fixed | {"owl": 1})

try:
    seen = {["north", "bay"]: 3}
except TypeError as error:
    print(error)

recent = deque(maxlen=3)
for bird in ["gull", "tern", "wren", "owl"]:
    recent.append(bird)
print(recent, Counter(birds).most_common(1))

Sighting = namedtuple("Sighting", "bird number")
print(Sighting("owl", 2), Sighting("owl", 2).number)

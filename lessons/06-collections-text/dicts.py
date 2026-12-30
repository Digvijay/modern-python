from collections import defaultdict

counts = {"gull": 4, "tern": 2}
names = counts.keys()
counts["owl"] = 1
print(names, "owl" in counts, list(counts.items())[0])
print(counts.get("wren"), counts.get("wren", 0), counts.pop("tern"), counts)

print(counts | {"owl": 5, "jay": 1})
print(names - {"gull"}, names & {"gull", "wren"})

by_letter = {}
for bird in ("gull", "goose", "tern"):
    by_letter.setdefault(bird[0], []).append(bird)
print(by_letter)

seen = defaultdict(int)
print(seen["heron"], len(seen), dict(seen))
print(seen.get("wren"), "wren" in seen, len(seen))

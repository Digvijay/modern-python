birds = ["gull", "tern", "plover", "owl"]
counts = [4, 0, 7, 2]

result = [bird.upper() for bird, count in zip(birds, counts, strict=True) if count > 0]
total = sum(counts)
found = any(count > 5 for count in counts)
longest = max(birds, key=len)

print(result, total, found, longest)

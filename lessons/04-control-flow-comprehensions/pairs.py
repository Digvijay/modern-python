birds = ["gull", "tern", "plover"]
counts = [4, 9]

print(list(zip(birds, counts)))
print(list(zip(birds, counts, strict=True)))

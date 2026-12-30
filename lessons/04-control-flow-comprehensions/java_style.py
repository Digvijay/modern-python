birds = ["gull", "tern", "plover", "owl"]
counts = [4, 0, 7, 2]

i = 0
result = []
while i < len(birds):
    if counts[i] > 0:
        result.append(birds[i].upper())
    i = i + 1

total = 0
for i in range(0, len(counts)):
    total = total + counts[i]

found = False
for i in range(len(counts)):
    if counts[i] > 5:
        found = True
        break

longest = birds[0]
for i in range(1, len(birds)):
    if len(birds[i]) > len(longest):
        longest = birds[i]

print(result, total, found, longest)

birds = ["gull", "tern", "plover"]
counts = [4, 0, 7]

for bird in birds:
    print(bird, end=" ")
print()

for number, bird in enumerate(birds, start=1):
    print(f"{number}. {bird}")

for bird, count in zip(birds, counts, strict=True):
    if count == 0:
        continue
    print(bird, count)

print(list(range(4)), list(range(2, 5)), list(range(10, 0, -3)))

for bird, count in {"gull": 4, "tern": 0}.items():
    print(bird, count)

for number in range(3):
    print(number, end=" ")
    number += 10
print()

waiting = ["Ana", "Ben"]
while waiting:
    print("next:", waiting.pop(0))

print("the loop variable is still here:", bird)

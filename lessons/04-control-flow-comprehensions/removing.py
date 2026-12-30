counts = [0] * 10
for count in counts:
    if count == 0:
        counts.remove(count)
print("zeros left in the list:", len(counts))

by_bird = {"gull": 4, "tern": 0, "plover": 0}
try:
    for bird in by_bird:
        if by_bird[bird] == 0:
            del by_bird[bird]
except RuntimeError as error:
    print("RuntimeError:", error)

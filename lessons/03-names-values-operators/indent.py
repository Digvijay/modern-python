counts = [3, 0, 5]

total = 0
for count in counts:
    if count == 0:
        print("nothing here")
    total += count
print("after the loop:", total)

total = 0
for count in counts:
    if count == 0:
        print("nothing here")
        total += count
print("after the loop:", total)

filters = []
for minimum in (1, 5, 10):
    filters.append(lambda count: count >= minimum)

print("minimum is now", minimum)
print("is 7 at least 1?", filters[0](7))

minimum = 2
print("minimum is now", minimum)
print("is 7 at least 1?", filters[0](7))
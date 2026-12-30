bird, count = "robin", 3
print(bird, count)

low, high = 9, 2
low, high = high, low
print(low, high)

first, *others = ["robin", "wren", "owl"]
print(first, others)

name, (latitude, longitude) = ("north bay", (54.1, 13.4))
print(name, longitude)

start = end = 0
start += 1
print(start, end)

counts = [4, 0, 7]
print(any(count > 5 for count in counts), all(count > 5 for count in counts))
print(sum(count > 0 for count in counts), "of", len(counts), "have birds")

birds = {"gull": 4, "plover": 7, "owl": 7}
print(max(birds.values()), max(birds, key=birds.get), max([], default="no birds"))
print("empty:", any([]), all([]), sum([]))

looked_at = []


def is_big(count):
    looked_at.append(count)
    return count > 5


many = [9, *range(1000)]
any(is_big(count) for count in many)
print("with a generator:", len(looked_at))
looked_at.clear()
any([is_big(count) for count in many])
print("with a list:", len(looked_at))

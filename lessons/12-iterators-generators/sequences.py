def labels(prefix):
    number = 1
    while True:
        yield f"{prefix}-{number:03}"
        number += 1


def morning_then_evening(morning, evening):
    yield from morning
    yield from evening


birds = morning_then_evening(["robin", "wren"], ["owl"])
print(list(zip(birds, labels("N"))))

days = [["robin", "wren"], [], ["owl"]]
print(list(bird for day in days for bird in day))
print(list((*day for day in days)))

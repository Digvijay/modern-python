from timeit import repeat

PARTS = ["robin, "] * 50_000


def join():
    return "".join(PARTS)


def add():
    text = ""
    for part in PARTS:
        text += part
    return text


def add_and_remember():
    text = ""
    for part in PARTS:
        previous = text
        text += part
    return text, previous


def fastest(job):
    return min(repeat(job, number=1, repeat=3))


print(f"+= and nothing else:        {fastest(add) / fastest(join):,.0f} times join")
print(f"+= with a second reference: {fastest(add_and_remember) / fastest(join):,.0f} times join")

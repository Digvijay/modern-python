import dis


def add(total, count):
    return total + count


print("as compiled:")
dis.dis(add)

for _ in range(1000):
    add(40, 2)

print("after 1000 calls with whole numbers:")
dis.dis(add, adaptive=True)

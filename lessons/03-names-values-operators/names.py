north = ["robin", "wren"]
same = north
own = north.copy()
same.append("owl")
print(north, own)
print(same is north, own is north, own == ["robin", "wren"])

same += ["jay"]
print("after += :", north)
same = same + ["gull"]
print("after = +:", north)

count = 5
other = count
other += 1
print(count, other)

visit = (["robin"], "north bay")
try:
    visit[0] += ["owl"]
except TypeError as error:
    print(error)
print(visit)

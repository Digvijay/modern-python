birds = ["gull", "tern", "plover", "wren", "owl"]

print(birds[0], birds[-1], birds[1:3], birds[:2], birds[-2:])
print(birds[::2], birds[::-1])
print(birds[3:99], birds[4:1], "plover"[1:4])
try:
    birds[99]
except IndexError as error:
    print("IndexError:", error)

part = birds[:2]
part.append("jay")
print(len(birds), part)

birds[1:3] = ["avocet"]
del birds[-1]
print(birds)

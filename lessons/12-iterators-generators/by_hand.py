birds = ["robin", "wren"]

walk = iter(birds)
print(next(walk))
print(next(walk))
try:
    next(walk)
except StopIteration:
    print("StopIteration: nothing left")

print("the list gives a new iterator each time:", iter(birds) is not iter(birds))
print("the iterator gives itself:", iter(walk) is walk)

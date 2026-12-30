import gc


class Photo:
    def __init__(self, name):
        self.name = name

    def __del__(self):
        print("  freed:", self.name)


print("one name, then none")
photo = Photo("robin")
photo = None

print("two photos that point to each other")
left, right = Photo("left wing"), Photo("right wing")
left.other, right.other = right, left
left = right = None
print("  both names are gone, nothing was freed")

print("the garbage collector runs")
gc.collect()

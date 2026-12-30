def same_object(number):
    """Make the number twice, from text, and ask whether Python made one object or two."""
    return int(str(number)) is int(str(number))


for number in (256, 257, 1024, 1025):
    print(number, same_object(number))

typed = "robin"
built = "".join(["ro", "bin"])
print(typed == built, typed is built)

def counts():
    print("  body: starting")
    yield 3
    print("  body: going on")
    yield 5
    print("  body: ending")


numbers = counts()
print("called, nothing has run yet")
print("got", next(numbers))
print("the caller does something else")
print("got", next(numbers))
print("a last request gives", next(numbers, "the default"))

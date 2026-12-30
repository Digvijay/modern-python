def announce(func):
    print("wrapping", func.__name__)

    def wrapper(*args, **kwargs):
        print("  before")
        result = func(*args, **kwargs)
        print("  after")
        return result

    return wrapper


def total(robins, wrens):
    return robins + wrens


total = announce(total)


@announce
def difference(robins, wrens):
    return robins - wrens


print("now the calls")
print(total(7, 3))
print(difference(7, wrens=3))

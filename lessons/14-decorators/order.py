def wrap_in(left, right):
    def decorator(func):
        def wrapper(text):
            return left + func(text) + right

        return wrapper

    return decorator


@wrap_in("[", "]")
@wrap_in("*", "*")
def label(text):
    return text.upper()


print(label("robin"))

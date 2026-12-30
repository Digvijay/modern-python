import functools
from collections.abc import Callable


def untyped(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


def typed[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


@untyped
def double(count: int) -> int:
    return count * 2


@typed
def triple(count: int) -> int:
    return count * 3


print(double("4"))
print(triple("4"))

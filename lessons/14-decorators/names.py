import functools
import inspect


def bare(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


def careful(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


@bare
def robins(site: str, limit: int = 5):
    """Count the robins of one site."""


@careful
def wrens(site: str, limit: int = 5):
    """Count the wrens of one site."""


for func in (robins, wrens):
    print(f"{func.__name__}{inspect.signature(func)}: {func.__doc__}")

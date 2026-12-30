import asyncio
import functools
import time
from contextlib import contextmanager


@contextmanager
def timed(what):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{what}: {time.perf_counter() - start:.1f} s")


def timed_by_hand(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        with timed("by hand"):
            return func(*args, **kwargs)

    return wrapper


with timed("a block"):
    time.sleep(0.3)


@timed_by_hand
async def first():
    await asyncio.sleep(0.3)


@timed("context manager")
async def second():
    await asyncio.sleep(0.3)


asyncio.run(first())
asyncio.run(second())

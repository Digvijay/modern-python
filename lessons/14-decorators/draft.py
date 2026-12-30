"""Prompt: "Write two decorators for our bird count: one prints how long a function takes, the other tries again up to
three times when the connection fails. Use both on the function that fetches the counts of a site."
"""

import asyncio
import time


def timed(func):
    """Print how long a call takes."""

    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.1f} s")
        return result

    return wrapper


def retry(times=3):
    """Try again when the connection fails."""

    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as error:
                    print(f"attempt {attempt} failed: {error}")

        return wrapper

    return decorator


replies = [ConnectionError("no signal"), {"robin": 3, "wren": 7}]


@timed
@retry(times=3)
async def fetch_counts(site):
    """Ask the station at one site for its counts."""
    await asyncio.sleep(0.5)
    reply = replies.pop(0)
    if isinstance(reply, Exception):
        raise reply
    return reply


try:
    print(asyncio.run(fetch_counts("north bay")))
except ConnectionError as error:
    print("gave up:", error)

import asyncio
import functools
import time
from collections.abc import Awaitable, Callable, Generator
from contextlib import contextmanager


@contextmanager
def timed(what: str) -> Generator[None]:
    """Print how long a block or a function takes, async functions included (Python 3.15)."""
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{what} took {time.perf_counter() - start:.1f} s")


def retry[**P, R](
    times: int = 3, *, pause: float = 0.1
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Try an async function again when the connection fails or times out. The last failure is raised."""
    if times < 1:
        raise ValueError(f"times must be at least 1, not {times}")

    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, times):
                try:
                    return await func(*args, **kwargs)
                except (ConnectionError, TimeoutError) as error:
                    print(f"attempt {attempt} failed: {error}")
                    await asyncio.sleep(pause * 2 ** (attempt - 1))
            return await func(*args, **kwargs)

        return wrapper

    return decorator


replies: list[ConnectionError | dict[str, int]] = [ConnectionError("no signal"), {"robin": 3, "wren": 7}]


@timed("asking the station")
@retry(times=3)
async def fetch_counts(site: str) -> dict[str, int]:
    """Ask the station at one site for its counts."""
    await asyncio.sleep(0.5)
    reply = replies.pop(0)
    if isinstance(reply, Exception):
        raise reply
    return reply


async def main() -> None:
    print(await fetch_counts("north bay"))
    print(fetch_counts.__name__, "-", fetch_counts.__doc__)
    replies.extend(ConnectionError("no signal") for _ in range(3))
    try:
        await fetch_counts("south bay")
    except ConnectionError as error:
        print("gave up:", error)


asyncio.run(main())

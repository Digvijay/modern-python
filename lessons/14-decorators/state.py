import functools
import threading
import time
from contextlib import nullcontext


def once(guard):
    """Run the function on the first call only, and remember its result."""

    def decorator(func):
        done, result = False, None

        @functools.wraps(func)
        def wrapper():
            nonlocal done, result
            with guard:
                if not done:
                    result = func()
                    done = True
            return result

        return wrapper

    return decorator


runs = []


@once(nullcontext())
def open_unguarded():
    time.sleep(0.3)
    runs.append("unguarded")


@once(threading.Lock())
def open_guarded():
    time.sleep(0.3)
    runs.append("guarded")


@functools.cache
def open_cached():
    time.sleep(0.3)
    runs.append("cached")


for func in (open_unguarded, open_guarded, open_cached):
    threads = [threading.Thread(target=func) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

for name in ("unguarded", "guarded", "cached"):
    print(f"{name}: opened {runs.count(name)} times by 4 threads")

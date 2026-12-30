"""A stand-in for the radio link to twelve counting stations. Waiting is simulated, so that times are the same for all."""

import asyncio
import threading
import time
from collections.abc import Generator
from contextlib import contextmanager

STATIONS = [f"station {number}" for number in range(1, 13)]
LOG: list[str] = []
BATTERY_SECONDS = 0.1
_calls = {"now": 0, "most": 0}
_lock = threading.Lock()


@contextmanager
def _counted() -> Generator[None]:
    """Count the calls in progress, those in threads too."""
    with _lock:
        _calls["now"] += 1
        _calls["most"] = max(_calls["most"], _calls["now"])
    try:
        yield
    finally:
        with _lock:
            _calls["now"] -= 1


async def ask(station: str) -> int:
    """Ask a station for its number of birds. Takes 0.2 seconds, nearly all of it waiting."""
    with _counted():
        await asyncio.sleep(0.2)
    if station == "station 9":
        raise ConnectionError("no answer")
    return 10 + int(station.split()[1])


def battery_level(station: str, timeout: float = 60) -> int:
    """An older library without async support: it blocks for 0.1 seconds, or gives up after its own timeout."""
    with _counted():
        time.sleep(min(BATTERY_SECONDS, timeout))
    if timeout < BATTERY_SECONDS:
        raise TimeoutError("battery does not answer")
    return 80 + int(station.split()[1])


async def write_log(line: str) -> None:
    await asyncio.sleep(0.05)
    LOG.append(line)


def summary() -> str:
    return f"radio: {len(LOG)} lines logged, at most {_calls['most']} calls at once"

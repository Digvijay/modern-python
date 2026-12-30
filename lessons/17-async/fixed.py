import asyncio
import time

import radio


async def read_battery(station: str) -> str:
    try:
        return f"{await asyncio.to_thread(radio.battery_level, station, timeout=1)}%"
    except OSError:
        return "unknown"


async def try_station(station: str, limit: asyncio.Semaphore) -> int | str:
    """Return the birds, or the reason why there is no number."""
    async with limit:
        try:
            async with asyncio.timeout(2):
                birds = await radio.ask(station)
        except OSError as error:  # ConnectionError and TimeoutError are kinds of OSError
            return str(error) or type(error).__name__
        battery = await read_battery(station)
    await radio.write_log(f"{station}: {birds} birds, battery {battery}")
    return birds


async def main() -> None:
    limit = asyncio.Semaphore(4)
    async with asyncio.TaskGroup() as group:
        tasks = {station: group.create_task(try_station(station, limit)) for station in radio.STATIONS}

    results = {station: task.result() for station, task in tasks.items()}
    print(f"{sum(birds for birds in results.values() if isinstance(birds, int))} birds counted")
    for station, reason in results.items():
        if isinstance(reason, str):
            print(f"missing: {station}, {reason}")


if __name__ == "__main__":
    start = time.perf_counter()
    asyncio.run(main())
    print(f"done in {time.perf_counter() - start:.1f} seconds")
    print(radio.summary())

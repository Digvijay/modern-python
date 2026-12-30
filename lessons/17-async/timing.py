import asyncio
import time

import radio

EIGHT = radio.STATIONS[:8]


async def one_by_one() -> None:
    for station in EIGHT:
        await radio.ask(station)


async def with_a_blocking_call(station: str) -> None:
    await radio.ask(station)
    radio.battery_level(station)


async def in_a_thread(station: str) -> None:
    await radio.ask(station)
    await asyncio.to_thread(radio.battery_level, station)


async def all_of(work) -> None:
    async with asyncio.TaskGroup() as group:
        for station in EIGHT:
            group.create_task(work(station))


async def measure(name: str, work) -> None:
    longest, stop = 0.0, False

    async def heartbeat() -> None:
        nonlocal longest
        while not stop:
            before = time.perf_counter()
            await asyncio.sleep(0.01)
            longest = max(longest, time.perf_counter() - before)

    async with asyncio.TaskGroup() as group:
        group.create_task(heartbeat())
        start = time.perf_counter()
        await work
        seconds = time.perf_counter() - start
        stop = True
    print(f"{name:<24}{seconds:4.1f} s   longest silence {longest:.1f} s")


async def main() -> None:
    await measure("one after another", one_by_one())
    await measure("together", all_of(radio.ask))
    await measure("with a blocking call", all_of(with_a_blocking_call))
    await measure("blocking call in threads", all_of(in_a_thread))


asyncio.run(main())

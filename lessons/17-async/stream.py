import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import radio


@asynccontextmanager
async def channel(name: str) -> AsyncGenerator[str]:
    print("open", name)
    try:
        yield name
    finally:
        await asyncio.sleep(0.01)  # closing waits as well
        print("close", name)


async def reports(stations: list[str]) -> AsyncGenerator[tuple[str, int]]:
    for station in stations:
        yield station, await radio.ask(station)


async def worker(name: str, stations: asyncio.Queue[str], done: list[str]) -> None:
    while True:
        try:
            station = await stations.get()
        except asyncio.QueueShutDown:
            return
        done.append(f"{name}: {station}, {await radio.ask(station)} birds")


async def main() -> None:
    async with channel("channel 7"):
        async for station, birds in reports(radio.STATIONS[:2]):
            print(" ", station, birds)

    stations: asyncio.Queue[str] = asyncio.Queue(maxsize=2)
    done: list[str] = []
    async with asyncio.TaskGroup() as group:
        for name in ("Ana", "Ben"):
            group.create_task(worker(name, stations, done))
        for station in radio.STATIONS[:4]:
            await stations.put(station)  # waits while the queue is full
        stations.shutdown()
    print(*done, sep="\n")


asyncio.run(main())

"""Ask eight stations at the same time. Run it and compare the time with the 0.2 seconds that one question takes."""

import asyncio
import time

import radio


async def main():
    readings = []
    async with asyncio.TaskGroup() as group:
        for station in radio.STATIONS[:8]:
            readings.append(await group.create_task(radio.ask(station)))
    print(f"{sum(readings)} birds")


start = time.perf_counter()
asyncio.run(main())
print(f"done in {time.perf_counter() - start:.1f} seconds")

import asyncio

import radio

totals = {"one line": 0, "two lines": 0}


async def one_line(station: str) -> None:
    totals["one line"] += await radio.ask(station)


async def two_lines(station: str) -> None:
    birds = await radio.ask(station)
    totals["two lines"] += birds


async def main() -> None:
    async with asyncio.TaskGroup() as group:
        for station in radio.STATIONS[:8]:
            group.create_task(one_line(station))
            group.create_task(two_lines(station))
    print(totals)


asyncio.run(main())

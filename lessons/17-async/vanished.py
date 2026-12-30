import asyncio
import gc


class Station:
    """Tells its listener when the evening report is in. Only the listener refers to it."""

    def __init__(self) -> None:
        self.report = asyncio.get_running_loop().create_future()


async def listen() -> None:
    station = Station()
    print("listening")
    await station.report
    print("report received")


async def main() -> None:
    asyncio.create_task(listen())
    await asyncio.sleep(0)
    print("tasks before:", len(asyncio.all_tasks()))
    gc.collect()  # Python does this by itself from time to time
    print("tasks after: ", len(asyncio.all_tasks()))


asyncio.run(main())

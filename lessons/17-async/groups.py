import asyncio


async def ask(station: str, seconds: float) -> str:
    try:
        await asyncio.sleep(seconds)
        if station == "mill pond":
            raise ConnectionError(f"{station} does not answer")
        print(f"  {station} finished")
        return station
    except asyncio.CancelledError:
        print(f"  {station} cancelled, radio switched off")
        raise


async def with_gather() -> None:
    await asyncio.gather(ask("mill pond", 0.1), ask("north bay", 0.2))


async def with_group() -> None:
    async with asyncio.TaskGroup() as group:
        group.create_task(ask("mill pond", 0.1))
        group.create_task(ask("north bay", 0.2))


async def main() -> None:
    print("gather")
    try:
        await with_gather()
    except ConnectionError as error:
        print("  caught:", error)
    await asyncio.sleep(0.2)

    print("TaskGroup")
    try:
        await with_group()
    except* ConnectionError as errors:
        print("  caught:", *errors.exceptions)
    await asyncio.sleep(0.2)


asyncio.run(main())

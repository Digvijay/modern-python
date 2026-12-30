import asyncio
import time


async def polite() -> str:
    try:
        await asyncio.sleep(1)
        return "finished"
    finally:
        print("  cleaning up")


async def stubborn() -> str:
    try:
        await asyncio.sleep(1)
        return "finished"
    except:
        return "gave up, returning what we have"


async def in_thread() -> str:
    await asyncio.to_thread(time.sleep, 1)
    return "finished"


async def attempt(work) -> None:
    print(work.__name__)
    start = time.perf_counter()
    try:
        async with asyncio.timeout(0.2):
            print("  answer:", await work())
    except TimeoutError:
        print("  TimeoutError")
    print(f"  after {time.perf_counter() - start:.1f} s")


async def main() -> None:
    await attempt(polite)
    await attempt(stubborn)
    await attempt(in_thread)


start = time.perf_counter()
asyncio.run(main())
print(f"the program ends after {time.perf_counter() - start:.1f} s")

"""Prompt: "My script asks 12 counting stations for their numbers, one after another. Rewrite it with asyncio so that it
is fast. Read each battery level too, log every reading, and do not let one broken station stop the others."
"""

import asyncio
import time

import radio


async def read_station(station):
    """Ask one station for its birds and battery level, and log the reading."""
    birds = await radio.ask(station)
    battery = radio.battery_level(station)
    asyncio.create_task(radio.write_log(f"{station}: {birds} birds, battery {battery}%"))
    return birds


async def main():
    results = await asyncio.gather(*(read_station(station) for station in radio.STATIONS), return_exceptions=True)
    readings = [result for result in results if not isinstance(result, Exception)]
    print(f"{sum(readings)} birds counted")


start = time.perf_counter()
asyncio.run(main())
print(f"done in {time.perf_counter() - start:.1f} seconds")
print(radio.summary())

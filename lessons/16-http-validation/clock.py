import asyncio
import time

import httpx

from fixed import read_all
from register import running


async def ask_with_a_total_limit(url: str, seconds: float) -> bytes:
    async with asyncio.timeout(seconds), httpx.AsyncClient(timeout=1) as client:
        return (await client.get(url)).content


with running() as base_url, httpx.Client(base_url=base_url, timeout=1) as client:
    start = time.perf_counter()
    answer = client.get("/drip").json()
    print(f"timeout=1 gave {answer} after {time.perf_counter() - start:.0f} seconds")

    try:
        with client.stream("GET", "/drip") as response:
            read_all(response, seconds=1)
    except TimeoutError as error:
        print(f"our own deadline: {error}")

    start = time.perf_counter()
    with client.stream("GET", "/slow-headers") as response:
        body = read_all(response, seconds=1)
    print(f"the same deadline with slow headers: {body.decode()} after {time.perf_counter() - start:.0f} seconds")

    try:
        asyncio.run(ask_with_a_total_limit(f"{base_url}/slow-headers", 1))
    except TimeoutError:
        print("asyncio.timeout(1): stopped before the headers were complete")

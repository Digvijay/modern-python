import time

import httpx

from register import running

REQUESTS = 150
with running() as base_url:
    url = f"{base_url}/v1/sightings"
    start = time.perf_counter()
    for _ in range(REQUESTS):
        httpx.get(url)
    separate = time.perf_counter() - start

    with httpx.Client() as client:
        start = time.perf_counter()
        for _ in range(REQUESTS):
            client.get(url)
        shared = time.perf_counter() - start

print(f"httpx.get each time takes {separate / shared:.0f} times as long as one client")

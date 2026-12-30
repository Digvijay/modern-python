"""Ben has a valid token. What can he do? Usage: python attack.py draft    or    python attack.py api"""

import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient


def draft_client() -> tuple[TestClient, str, int, int]:
    import draft

    return TestClient(draft.app), "ben-token", 1, 2


def api_client() -> tuple[TestClient, str, int, int]:
    import api
    import core

    with core.store(api.database()) as db:
        ana, ben = f"ana-{os.getpid()}", f"ben-{os.getpid()}"  # new names, so that a second run works too
        core.add_volunteer(db, ana)
        token = core.add_volunteer(db, ben)
        hers = core.add(db, ana, "north bay", "robin", 3).id
        his = core.add(db, ben, "mill pond", "wren", 7).id
    return TestClient(api.app), token, hers, his


client, token, hers, his = draft_client() if sys.argv[1:] == ["draft"] else api_client()
client.headers["Authorization"] = f"Bearer {token}"


def show(what: str, response) -> None:
    print(f"{what}\n   {response.status_code} {response.text[:150]}")


show("read Ana's sighting", client.get(f"/sightings/{hers}"))
show("change Ana's sighting", client.patch(f"/sightings/{hers}", json={"count": 0}))
show("verify his own", client.patch(f"/sightings/{his}", json={"verified": True}))
show("report -5 birds", client.patch(f"/sightings/{his}", json={"count": -5}))
show("ask for a strange place", client.get("/weather/nowhere"))

with client, ThreadPoolExecutor(10) as pool:
    start = time.perf_counter()
    list(pool.map(client.get, ["/weather/north bay"] * 10))
    print(f"ten questions about the weather at once: {time.perf_counter() - start:.1f} s")

"""A list of sightings, for the volunteer who asks. Run it: Ben asks twice."""

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
TOKENS = {"token-of-ana": "ana", "token-of-ben": "ben"}
SIGHTINGS = [
    {"volunteer": "ana", "species": "eagle", "nest": "old quarry, third ledge"},
    {"volunteer": "ben", "species": "wren", "nest": "mill pond, ivy"},
]


def current_volunteer(x_token: Annotated[str, Header()]) -> str:
    if x_token not in TOKENS:
        raise HTTPException(401, "unknown token")
    return TOKENS[x_token]


@app.get("/sightings")
def list_sightings(me: Annotated[str, Depends(current_volunteer)], volunteer: str | None = None) -> list[dict]:
    wanted = volunteer or me
    return [sighting for sighting in SIGHTINGS if sighting["volunteer"] == wanted]


ben = TestClient(app, headers={"X-Token": "token-of-ben"})
print(ben.get("/sightings").json())
print(ben.get("/sightings?volunteer=ana").json())

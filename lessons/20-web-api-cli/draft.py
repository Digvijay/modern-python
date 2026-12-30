"""Prompt: "Write a FastAPI service for our bird count. Volunteers have a token. They can read a sighting, correct it,
and see the current weather at a site. Return JSON errors when something goes wrong."
"""

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

import weather

app = FastAPI(title="Bird count")
security = HTTPBearer()

TOKENS = {"ana-token": "ana", "ben-token": "ben"}
SIGHTINGS = {
    1: {"id": 1, "volunteer": "ana", "phone": "555-0101", "site": "north bay", "count": 3, "verified": False},
    2: {"id": 2, "volunteer": "ben", "phone": "555-0102", "site": "mill pond", "count": 7, "verified": False},
}


class SightingUpdate(BaseModel):
    volunteer: str | None = None
    phone: str | None = None
    site: str | None = None
    count: int | None = None
    verified: bool | None = None


def current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Only volunteers with a valid token may use the service."""
    user = TOKENS.get(credentials.credentials)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


@app.get("/sightings/{sighting_id}")
async def read_sighting(sighting_id: int, user: str = Depends(current_user)):
    if sighting_id not in SIGHTINGS:
        raise HTTPException(status_code=404, detail="Sighting not found")
    return SIGHTINGS[sighting_id]


@app.patch("/sightings/{sighting_id}")
async def update_sighting(sighting_id: int, changes: SightingUpdate, user: str = Depends(current_user)):
    if sighting_id not in SIGHTINGS:
        raise HTTPException(status_code=404, detail="Sighting not found")
    SIGHTINGS[sighting_id].update(changes.model_dump(exclude_unset=True))
    return SIGHTINGS[sighting_id]


@app.get("/weather/{site}")
async def read_weather(site: str, user: str = Depends(current_user)):
    try:
        return {"site": site, "weather": weather.current(site)}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

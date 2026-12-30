"""The bird count over HTTP."""

import json
import logging
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

import core
import outside

log = logging.getLogger("birds")


def database() -> str:
    path = os.environ.get("BIRDS_DB")
    if not path:
        raise RuntimeError("set BIRDS_DB to the database file")
    return path


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    path = database()  # a missing or wrong setting stops the start, not the first request
    if not os.path.isfile(path):
        raise RuntimeError(f"there is no database {path}; register a volunteer first")
    with core.store(path):
        pass
    yield


app = FastAPI(title="Bird count", lifespan=lifespan, max_body_size=100_000)


class Incoming(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class NewSighting(Incoming):
    site: str = Field(max_length=80)
    species: str = Field(max_length=80)
    count: int = Field(ge=0, le=1_000_000)


class Correction(Incoming):
    count: int = Field(ge=0, le=1_000_000)


class SightingOut(BaseModel):
    """What everybody may see who may see the sighting."""

    id: int
    site: str
    species: str
    count: int
    verified: bool

    @classmethod
    def of(cls, sighting: core.Sighting) -> "SightingOut":
        return cls.model_validate(sighting, from_attributes=True)


def current_volunteer(
    path: Annotated[str, Depends(database)],
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
) -> str:
    with core.store(path) as db:
        volunteer = core.volunteer_with(db, credentials.credentials)
    if volunteer is None:
        raise HTTPException(401, "unknown token", headers={"WWW-Authenticate": "Bearer"})
    return volunteer


Database = Annotated[str, Depends(database)]
Volunteer = Annotated[str, Depends(current_volunteer)]


@app.exception_handler(core.NotFound)
def not_found(request: Request, error: core.NotFound) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, 404)


@app.exception_handler(core.Invalid)
def invalid(request: Request, error: core.Invalid) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, 422)


@app.exception_handler(RequestValidationError)
def malformed(request: Request, error: RequestValidationError) -> Response:
    """Say where and what, but do not send the input back. json.dumps escapes text that UTF-8 cannot carry."""
    problems = [{"loc": problem["loc"], "msg": problem["msg"]} for problem in error.errors()]
    return Response(json.dumps({"detail": problems}), 422, media_type="application/json")


@app.post("/sightings", status_code=201)
def add_sighting(new: NewSighting, path: Database, volunteer: Volunteer) -> SightingOut:
    with core.store(path) as db:
        return SightingOut.of(core.add(db, volunteer, new.site, new.species, new.count))


@app.get("/sightings")
def list_sightings(path: Database, volunteer: Volunteer) -> list[SightingOut]:
    with core.store(path) as db:
        return [SightingOut.of(sighting) for sighting in core.own(db, volunteer)]


@app.get("/sightings/{sighting_id}")
def read_sighting(sighting_id: int, path: Database, volunteer: Volunteer) -> SightingOut:
    with core.store(path) as db:
        return SightingOut.of(core.find(db, volunteer, sighting_id))


@app.patch("/sightings/{sighting_id}")
def correct_sighting(sighting_id: int, change: Correction, path: Database, volunteer: Volunteer) -> SightingOut:
    with core.store(path) as db:
        return SightingOut.of(core.correct(db, volunteer, sighting_id, change.count))


@app.get("/weather/{site}")
def read_weather(site: str, volunteer: Volunteer) -> dict[str, str]:
    try:
        return {"site": site, "weather": outside.current_weather(site)}
    except outside.Unavailable as error:
        log.error("weather for %r failed: %s", site, error)
        raise HTTPException(502, "the weather service does not answer") from None

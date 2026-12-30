from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator


class RingedBird(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    site: str
    caught: int = Field(ge=0)
    ringed: int = Field(ge=0)
    at: datetime

    @field_validator("site")
    @classmethod
    def tidy_site(cls, value: str) -> str:
        return " ".join(value.lower().split())

    @field_validator("at")
    @classmethod
    def plausible_time(cls, value: datetime) -> datetime:
        if value.year < 2000:
            raise ValueError(f"the count began in 2000, got {value:%Y-%m-%d %H:%M}")
        return value

    @model_validator(mode="after")
    def ringed_were_caught(self) -> Self:
        if self.ringed > self.caught:
            raise ValueError("more birds ringed than caught")
        return self


for text in (
    '{"site": " North  Bay", "caught": 5, "ringed": 4, "at": "2026-06-06T05:10:00Z"}',
    '{"site": "mill pond", "caught": 5, "ringed": 6, "at": "2026-06-06T05:10:00Z"}',
    '{"site": "mill pond", "caught": 5, "ringed": 4, "at": "2026"}',
    '{"site": "mill pond", "caught": 5, "ringed": 4, "at": "2026-06-06T05:10:00Z", "wether": "rain"}',
):
    try:
        print(RingedBird.model_validate_json(text))
    except ValidationError as error:
        for problem in error.errors():
            print("refused:", ".".join(map(str, problem["loc"])) or "whole record", "|", problem["msg"])

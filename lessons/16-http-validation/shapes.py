from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, ValidationError


class Lax(BaseModel):
    count: int = 0
    checked: bool = False
    at: datetime | None = None


class Strict(Lax):
    model_config = ConfigDict(strict=True)


def attempt(model: type[BaseModel], text: str) -> str:
    try:
        return repr(model.model_validate_json(text))
    except ValidationError as error:
        return "refused: " + error.errors()[0]["msg"]


for text in (
    '{"count": "7"}',
    '{"count": true}',
    '{"checked": "off"}',
    '{"at": "2026"}',
    '{"cuont": 7}',
):
    print(text)
    print("   lax   ", attempt(Lax, text))
    print("   strict", attempt(Strict, text))


class Visit(BaseModel):
    model_config = ConfigDict(strict=True)
    day: date


print("strict, from JSON text:", Visit.model_validate_json('{"day": "2026-06-06"}'))
try:
    Visit.model_validate({"day": "2026-06-06"})
except ValidationError as error:
    print("strict, from a dictionary:", error.errors()[0]["msg"])

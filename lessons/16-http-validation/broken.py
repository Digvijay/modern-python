"""Read three ringing records from a partner and count the birds. Run it and compare the output with ANSWER."""

from datetime import date

from pydantic import BaseModel

ANSWER = """[
    {"species": "robin", "birdCount": 4, "ringedOn": "2026-05-02"},
    {"species": "wren", "birdCount": 11, "ringedOn": "2026-05-02"},
    {"species": "swift", "birdCount": 6, "ringedOn": "2026-05-09"}
]"""


class Ringing(BaseModel):
    species: str
    bird_count: int = 1
    ringed_on: date | None = None


class Batch(BaseModel):
    records: list[Ringing]


batch = Batch.model_validate_json(f'{{"records": {ANSWER}}}')
print("birds ringed:", sum(record.bird_count for record in batch.records))
print("days:", {str(record.ringed_on) for record in batch.records})

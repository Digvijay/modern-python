from enum import Enum, StrEnum


class Plain(Enum):
    DONE = "done"


class Status(StrEnum):
    PLANNED = "planned"
    DONE = "done"


row = {"status": "done"}
print("Enum equals the text:   ", Plain.DONE == row["status"])
print("StrEnum equals the text:", Status.DONE == row["status"])
print("in an f-string:         ", f"{Plain.DONE} / {Status.DONE}")
print("from the text:          ", repr(Status(row["status"])))
try:
    Status("canceled")
except ValueError as error:
    print("ValueError:", error)

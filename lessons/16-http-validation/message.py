from pydantic import ValidationError

from fixed import Page

ANSWER = """{"next": null, "items": [
    {"site": "north bay", "species": "robin", "count": 3, "seenOn": "2026-06-06"},
    {"site": "mill pond", "species": "wren", "count": -4, "seenOn": "6 June"}
]}"""

try:
    Page.model_validate_json(ANSWER)
except ValidationError as error:
    print(error)
    print()
    for problem in error.errors(include_url=False, include_input=False):
        print(".".join(str(part) for part in problem["loc"]), "|", problem["type"])

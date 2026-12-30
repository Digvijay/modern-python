import json
from datetime import date

before = {"sites": ("bay", "mill"), "per_day": {14: 9, 15: 12}, "mean": float("nan")}
text = json.dumps(before)
print(text)
print(json.loads(text))
print("the same as before:", json.loads(text) == before)

for value in ({"day": date(2026, 6, 14)}, {"birds": {"robin"}}):
    try:
        json.dumps(value)
    except TypeError as error:
        print(error, *error.__notes__, sep=", ")
print(json.dumps({"day": date(2026, 6, 14)}, default=str))

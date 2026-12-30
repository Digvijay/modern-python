import json
from typing import reveal_type

data = json.loads('{"counts": {"robin": "3"}}')
robins = data["counts"]["robin"]
doubled = robins * 2

reveal_type(data)
reveal_type(robins)
reveal_type(doubled)
print("twice as many robins:", doubled)

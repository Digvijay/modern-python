from dataclasses import dataclass


class Log:
    def __init__(self):
        self.lines = []


try:

    @dataclass
    class Refused:
        birds: list[str] = []
except ValueError as error:
    print("ValueError:", error)


@dataclass
class Accepted:
    name: str
    log: Log = Log()
    birds = []


north, south = Accepted("north"), Accepted("south")
north.log.lines.append("fog")
north.birds.append("robin")
print("south log:", south.log.lines)
print("south birds:", south.birds)

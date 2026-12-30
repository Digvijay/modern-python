class Sighting:
    def merge(self, other: Sighting) -> Sighting:
        return self


def record(bird: str, count: itn) -> Sighting:
    return Sighting()


print("recorded:", type(record("robin", 3)).__name__)
try:
    print(record.__annotations__)
except NameError as error:
    print("NameError:", error)

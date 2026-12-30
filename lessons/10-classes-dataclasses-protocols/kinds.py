class Count:
    def __init__(self, bird, number):
        self.bird = bird
        self.number = number

    @classmethod
    def from_text(cls, text):
        bird, number = text.split(":")
        return cls(bird, int(number))

    @staticmethod
    def is_plausible(number):
        return 0 <= number < 10_000

    def describe(self):
        return f"{self.number} {self.bird}"


class NightCount(Count):
    def __init__(self, bird, number, moon="half"):
        super().__init__(bird, number)
        self.moon = moon

    def describe(self):
        return f"{super().describe()} by {self.moon} moon"


for kind in (Count, NightCount):
    print(type(kind.from_text("owl:2")).__name__, "->", kind.from_text("owl:2").describe())
print(Count.is_plausible(-3))

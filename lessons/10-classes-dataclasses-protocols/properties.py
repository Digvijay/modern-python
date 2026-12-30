class Visit:
    def __init__(self, counts, wind):
        self.counts = counts
        self.wind = wind

    @property
    def total(self):
        return sum(self.counts)

    @property
    def wind(self):
        return self._wind

    @wind.setter
    def wind(self, value):
        if value < 0:
            raise ValueError(f"wind cannot be negative: {value}")
        self._wind = value


visit = Visit([3, 7], wind=4)
visit.counts.append(2)
print(visit.total, visit.wind)
for statement in ("visit.wind = -1", "visit.total = 5", "visit.total()"):
    try:
        exec(statement)
    except (ValueError, AttributeError, TypeError) as error:
        print(f"{statement}: {error}")

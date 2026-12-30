EXPORTS = {}


def export(cls):
    EXPORTS[cls.__name__.lower()] = cls
    return cls


class NotNegative:
    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        try:
            return vars(instance)[self.name]
        except KeyError:
            raise AttributeError(f"{self.name} has not been set") from None

    def __set__(self, instance, value):
        if value < 0:
            raise ValueError(f"{self.name} must not be negative: {value}")
        vars(instance)[self.name] = value


@export
class Visit:
    robins = NotNegative()
    wrens = NotNegative()

    def __init__(self, robins, wrens):
        self.robins = robins
        self.wrens = wrens


print(EXPORTS)
print(vars(Visit(3, 7)))
print(getattr(Visit.__new__(Visit), "robins", "not set yet"))
try:
    Visit(3, -7)
except ValueError as error:
    print("ValueError:", error)

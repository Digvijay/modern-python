from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class Sighting:
    bird: str
    count: int = 1
    tags: list[str] = field(default_factory=list)


robin = Sighting(bird="robin", count=3)
print(robin)
print(robin == Sighting(bird="robin", count=3))
for attempt in ('Sighting("robin", 3)', 'setattr(robin, "count", 4)', 'Sighting(bird="wren", count="many")'):
    try:
        print(eval(attempt))
    except (TypeError, AttributeError) as error:
        print(f"{type(error).__name__}: {error}")

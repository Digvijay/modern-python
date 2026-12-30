from abc import ABC, abstractmethod
from typing import Protocol


class Store(Protocol):
    def save(self, bird: str, count: int) -> None: ...


class MemoryStore:
    def __init__(self) -> None:
        self.rows: list[tuple[str, int]] = []

    def save(self, bird: str, count: int) -> None:
        self.rows.append((bird, count))


class ScreenStore:
    def save(self, bird: str) -> None:
        print(bird)


def record(store: Store) -> None:
    store.save("robin", 3)


class BaseStore(ABC):
    @abstractmethod
    def save(self, bird: str, count: int) -> None: ...


class FileStore(BaseStore):
    def safe(self, bird: str, count: int) -> None:
        print(bird, count)


memory = MemoryStore()
record(memory)
print(memory.rows)
for attempt in (lambda: record(ScreenStore()), lambda: FileStore()):
    try:
        attempt()
    except TypeError as error:
        print("TypeError:", error)

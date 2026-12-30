from dataclasses import dataclass, field


@dataclass
class Leaky:
    server: str
    token: str


@dataclass
class Careful:
    server: str
    token: str = field(repr=False)


def upload(settings):
    raise ConnectionError(f"upload failed with {settings}")


for settings in (Leaky("birds.example", "not-a-real-token"), Careful("birds.example", "not-a-real-token")):
    try:
        upload(settings)
    except ConnectionError as error:
        print(error)

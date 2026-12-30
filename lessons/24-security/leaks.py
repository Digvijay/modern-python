import logging
from dataclasses import dataclass, field

import httpx
from pydantic import SecretStr

logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")


@dataclass
class Settings:
    region: str
    map_key: str


@dataclass
class Careful:
    region: str
    map_key: str = field(repr=False)


logging.info("starting with %s", Settings("coast", "k3-fictional"))
logging.info("starting with %s", Careful("coast", "k3-fictional"))
logging.info("starting with %s", SecretStr("k3-fictional"))

# A pretend server, so that nothing leaves this machine.
with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(403))) as client:
    client.get("https://maps.example/tiles", params={"key": "k3-fictional"})
    client.get("https://maps.example/tiles", headers={"Authorization": "Bearer k3-fictional"})

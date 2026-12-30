import tomllib
from pathlib import Path

with Path(__file__).with_name("settings.toml").open("rb") as file:
    settings = tomllib.load(file)

print(settings["season"])
print(settings["starts"], settings["limits"]["golden plover"])

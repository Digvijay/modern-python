"""Run against the built wheel, never against the source folder. Uses the function and the command."""

import subprocess
import sys
from importlib.metadata import version

from birdnames import scientific


def output(*command: str) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


if scientific("robin") != "Erithacus rubecula":
    sys.exit("the function gives a wrong name")
if "Ardea cinerea" not in output("birdnames"):
    sys.exit("the command does not list the birds")
if output("birdnames", "--version").strip() != version("birdnames"):
    sys.exit("the command reports another version")
print("birdnames", version("birdnames"), "works when installed")

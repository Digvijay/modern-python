import argparse
from importlib.metadata import version

from tabulate import tabulate

from birdnames import load


def main() -> None:
    parser = argparse.ArgumentParser(prog="birdnames", description="List birds with their scientific names.")
    parser.add_argument("--version", action="version", version=version("birdnames"))
    parser.parse_args()
    print(tabulate(load().items(), headers=["common", "scientific"]))

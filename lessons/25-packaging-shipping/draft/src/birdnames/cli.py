import argparse

from tabulate import tabulate

from birdnames import __version__, load


def main():
    parser = argparse.ArgumentParser(prog="birdnames", description="List birds with their scientific names.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.parse_args()
    print(tabulate(load().items(), headers=["common", "scientific"]))

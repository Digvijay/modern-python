"""Which nest boxes are in use."""

from importlib.resources import files


def in_use() -> int:
    lines = files("nestboxes").joinpath("boxes.csv").read_text(encoding="utf-8").splitlines()
    return sum(line.endswith(",yes") for line in lines)

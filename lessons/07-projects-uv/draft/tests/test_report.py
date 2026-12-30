import sys

sys.path.append("src")

from birdreport.report import render


def test_thousands():
    assert render("format 2.10\nnorth bay,12400").endswith("12,400")

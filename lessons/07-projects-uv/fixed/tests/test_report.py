import pytest

from birdreport.report import render


def test_thousands():
    assert render("format 2.10\nnorth bay,12400\n\n").endswith("12,400")


def test_old_format_is_refused():
    with pytest.raises(ValueError, match=r"2\.8 is too old"):
        render("format 2.8\nnorth bay,12400")


@pytest.mark.parametrize("text", ["", "north bay,5", "format x\nnorth bay,5", "format 2.10"])
def test_a_file_without_format_or_counts_is_refused(text):
    with pytest.raises(ValueError, match=r"line 1|no counts"):
        render(text)


@pytest.mark.parametrize("line", ["north bay", "north bay,-5", "north bay,many", "north bay,1,200", ",5", "mill pond,4"])
def test_a_bad_line_is_named(line):
    with pytest.raises(ValueError, match="line 3"):
        render(f"format 2.10\nmill pond,3\n{line}")

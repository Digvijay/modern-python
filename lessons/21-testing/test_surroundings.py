import os
from datetime import date

import pytest


def save(folder, birds):
    (folder / "birds.txt").write_text("\n".join(birds), encoding="utf-8")


def server_address():
    return os.environ.get("COUNT_SERVER", "http://localhost:6210")


def days_left(today):
    """Days until the count closes, on the next 31 January. On that day itself: 0."""
    closing = date(today.year, 1, 31)
    if today > closing:
        closing = date(today.year + 1, 1, 31)
    return (closing - today).days


def test_files_go_to_a_folder_of_their_own(tmp_path):
    save(tmp_path, ["robin", "wren"])
    assert (tmp_path / "birds.txt").read_text(encoding="utf-8") == "robin\nwren"


def test_the_address_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("COUNT_SERVER", "https://count.example.org")
    assert server_address() == "https://count.example.org"


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 12, 30), 32),
        (date(2027, 1, 31), 0),
        (date(2027, 2, 1), 364),
    ],
)
def test_days_left_looks_forward(today, expected):
    assert days_left(today) == expected


def test_the_clock_cannot_be_patched_directly(monkeypatch):
    monkeypatch.setattr(date, "today", lambda: date(2027, 1, 31))

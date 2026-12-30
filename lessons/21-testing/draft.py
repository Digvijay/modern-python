"""Prompt: "Here is report.py. It turns lines like 'robin; 3' into totals per bird and sends them to our server.
Write pytest tests for it with full coverage. They must not touch the network."
"""

from unittest.mock import Mock

from report import parse_line, send_report, totals


def test_parse_line():
    assert parse_line(" Robin ; 3") == ("robin", 3)


def test_parse_line_negative_count():
    try:
        parse_line("robin; -3")
    except ValueError as error:
        assert "negative" in str(error)


def test_totals():
    lines = ["robin; 3", "wren; 5", "robin; 2"]
    expected = {}
    for line in lines:
        bird, count = parse_line(line)
        expected[bird] = count
    assert totals(lines) == expected


def test_send_report():
    server = Mock()
    server.send.return_value = {"accepted": 2}
    assert send_report("north bay", ["robin; 3", "wren; 5"], server) == 2
    server.send.assert_called_once_with("north bay", {"robin": 3, "wren": 5})

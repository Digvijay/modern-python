def species(lines):
    return [line.split(";")[0].strip() for line in lines]


def test_each_line_gives_a_name():
    assert species(["robin; 3", "wren; 5"]) == ["robin", "wren"]


def test_a_name_appears_once():
    lines = ["robin; 3", "wren; 5", "robin; 2"]
    assert species(lines) == ["robin", "wren"]

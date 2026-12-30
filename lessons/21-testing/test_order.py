def species(lines):
    return list({line.split(";")[0] for line in lines})


def test_species():
    assert species(["robin; 3", "wren; 5", "robin; 2"]) == ["robin", "wren"]

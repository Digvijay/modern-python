def load(path):
    text = ""
    try:
        with open(path) as file:
            text = file.read()
    finally:
        return text


print("loaded:", repr(load("no-such-file.json")))

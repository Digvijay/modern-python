class Logbook:
    def __init__(self, *lines):
        self.lines = list(lines)

    def __repr__(self):
        return f"Logbook({len(self)} lines)"

    def __len__(self):
        return len(self.lines)

    def __iter__(self):
        return iter(self.lines)


book = Logbook("robin", "wren")
print(book, len(book), sorted(book), "wren" in book)

for name, book in {"full": Logbook("robin"), "empty": Logbook(), "missing": None}.items():
    print(name, "->", "use it" if book else "make a new one")

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE site (id INTEGER PRIMARY KEY, name TEXT, contact TEXT)")
db.executemany(
    "INSERT INTO site (name, contact) VALUES (?, ?)",
    [("north bay", "ana@birds.example"), ("O'Hara's Point", "ben@birds.example")],
)


def by_formatting(text):
    return db.execute(f"SELECT id, name FROM site WHERE name LIKE '%{text}%'").fetchall()


def by_parameter(text):
    return db.execute("SELECT id, name FROM site WHERE name LIKE ?", (f"%{text}%",)).fetchall()


for text in ("bay", "O'Hara", "nothing' UNION SELECT id, contact FROM site --"):
    print("search:", text)
    for search in (by_formatting, by_parameter):
        try:
            print(f"  {search.__name__}:", search(text))
        except sqlite3.OperationalError as error:
            print(f"  {search.__name__}: OperationalError:", error)
db.close()

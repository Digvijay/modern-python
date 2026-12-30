from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory(prefix=".scratch-", dir=".") as folder:
    note = Path(folder) / "note.txt"
    note.write_text("only for a moment\n", encoding="utf-8")
    print("inside: ", note.exists())
print("outside:", note.exists())

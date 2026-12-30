"""Stop two writers in the middle of their work, and look at what the website would find."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

new_totals = {"robin": 12, "wren": 2, "owl": {1, 2}}  # JSON has no sets, so saving fails half-way


def save_in_place(totals, target):
    with open(target, "w") as file:
        json.dump(totals, file)


def save_in_one_step(totals, target):
    unfinished = target.with_name(target.name + ".tmp")
    try:
        with open(unfinished, "w") as file:
            json.dump(totals, file)
        unfinished.replace(target)
    finally:
        unfinished.unlink(missing_ok=True)


with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    target = Path(folder, "totals.json")
    for save in (save_in_place, save_in_one_step):
        target.write_text('{"robin": 100}')
        try:
            save(new_totals, target)
        except TypeError as error:
            print(f"{save.__name__}: {error}")
        print("  the website reads:", target.read_text())
        print("  files in the folder:", [path.name for path in Path(folder).iterdir()])

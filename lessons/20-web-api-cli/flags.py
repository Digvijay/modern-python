import argparse

parser = argparse.ArgumentParser(prog="tidy")
parser.add_argument("--keep-names", type=bool, default=True)
parser.add_argument("--delete-all", action="store_true")

for typed in (["--keep-names", "False"], ["--de"]):
    print(typed, parser.parse_args(typed))

better = argparse.ArgumentParser(prog="tidy", allow_abbrev=False)
better.add_argument("--keep-names", action=argparse.BooleanOptionalAction, default=True)
better.add_argument("--delete-all", action="store_true")

print(["--no-keep-names"], better.parse_args(["--no-keep-names"]))
print(["--de"])
better.parse_args(["--de"])

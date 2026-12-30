import subprocess

from data import NOTES


def show(title, command, **options):
    done = subprocess.run(command, cwd=NOTES, capture_output=True, text=True, **options)
    print(f"{title}: {(done.stdout or done.stderr).splitlines()[:2]}")


name = "robins.txt; echo and this ran as well"
show("one string, with a shell", f"wc -l {name}", shell=True)
show("a list, no shell", ["wc", "-l", name])

name = "--version"
show("a list, and a name that is an option", ["wc", "-l", name])
show("after --, a name is a name", ["wc", "-l", "--", name])

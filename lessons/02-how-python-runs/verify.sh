#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
here=$PWD
trap 'rm -rf "$here/__pycache__" "$here/clash/__pycache__"' EXIT
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated --no-cache --output-format concise "$@"; }
check "the Python printed in the chapter compiles" python3 -c '
import pathlib, re
for block in re.findall(r"^```python\n(.*?)^```", pathlib.Path("README.md").read_text(encoding="utf-8"), re.M | re.S):
    compile(block, "README.md", "exec")'
from_top() { (cd ../.. && uv run python "lessons/02-how-python-runs/$1"); }

check "the draft works in its own folder" says "count again: ['north bay', 'mill pond']" py draft.py
check "importing it makes chance repeat" test "$(py raffle.py)" = "$(py raffle.py)"
check "from another folder the import crashes" says "FileNotFoundError" from_top raffle.py
check "an assert stops a wrong number" says "AssertionError" py -c 'import draft; draft.busiest(-1)'
check "and disappears with -O" says "['north bay', 'mill pond', 'south bay']" \
  py -O -c 'import draft; print(draft.busiest(-1))'

check "the fixed module works from another folder" says "httpx is loaded: False" from_top fixed.py
check "its check survives -O" says "ValueError: cannot choose -1 of 4 sites" \
  py -O -c 'import recount; recount.busiest(dict.fromkeys("abcd", 1), -1)'
check "importing it leaves chance alone" test \
  "$(py -c 'import recount, random; print(random.random())')" != "$(py -c 'import recount, random; print(random.random())')"
check "the draft's surprise is on the list already" says "and also: north bay" py draft.py
check "the fixed one never is" py -c '
import recount, random
for seed in range(200):
    assert recount.surprise("abc", "ab", random.Random(seed)) == "c"'
check "it refuses nonsense in the file" py -c '
import recount, pathlib, tempfile
for text in ("", "x,1", "site,birds", "site,birds\nx,-5", "site,birds\nx", "site,birds\nx,1,200", "site,birds\nx,1\nx,2", "site,birds\n,1"):
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder, "sites.csv")
        path.write_text(text, encoding="utf-8")
        try:
            recount.read_sites(path)
        except ValueError:
            continue
        raise SystemExit(f"accepted {text!r}")'
check "the repaired raffle draws other tickets" test 1 -lt "$(for _ in 1 2 3 4 5; do from_top fixed_raffle.py; done | grep ticket | sort -u | wc -l)"
check "the type checker accepts it" uv run ty check recount.py fixed.py fixed_raffle.py

check "a repeated + becomes a special instruction" says "BINARY_OP_ADD_INT" py steps.py
check "a module runs once" test "$(py once.py | grep -c 'helper is running')" = 1
check "its bytecode is kept" test -f __pycache__/helper.cpython-315.pyc
check "the started file is not kept" test ! -e __pycache__/once.cpython-315.pyc
check "one file can run twice, with two totals" says "tally.total is 40
total: 0" py tally.py
check "a file can hide a standard module" says "same name as the standard library module" py clash/pick.py
check "a misspelled name does no harm until it is reached" says "done" py typo.py
check "and then it does" says "NameError" py typo.py --strict
check "a grammar mistake stops everything" silent_about "first line
" py -c 'print("first line")
print("second line"'
check "a cycle waits for the garbage collector" says "the garbage collector runs
  freed: left wing" py memory.py
check "a lazy import is not loaded" says "False" py -c 'lazy import httpx
import sys; print("httpx" in sys.modules)'
check "it reports a missing module at first use" says "started" py -c 'lazy import no_such_module
print("started"); no_such_module.x'
check "an eager import costs far more than a lazy one" py -c '
import startup
assert startup.fastest("import httpx") > 3 * startup.fastest("lazy import httpx")'
check "ruff finds the misspelled name" says "F821" lint --select F typo.py
check "ruff finds the assert" says "S101" lint --select S101 draft.py
check "the exercise is broken as described" says "sites to visit: ['north bay']" py broken.py
check "without lazy the site is there" says "['north bay', 'mill pond']" \
  py -c 'from registry import SITES; import extra_sites; print(SITES)'
finish

#!/usr/bin/env bash
# Checks the claims of the chapter. Works in a practice folder of its own and removes it.
cd "$(dirname "$0")" || exit 1
source ../../scripts/lib.sh
check "the Python printed in the chapter compiles" python3 -c '
import pathlib, re
for block in re.findall(r"^```python\n(.*?)^```", pathlib.Path("README.md").read_text(encoding="utf-8"), re.M | re.S):
    compile(block, "README.md", "exec")'
unset UV_PROJECT_ENVIRONMENT UV_NO_SYNC VIRTUAL_ENV
export UV_PYTHON=3.15
work=~/practice/verify-07
rm -rf "$work"
mkdir -p "$work"
trap 'cd ~; rm -rf "$work"' EXIT
cp -r draft fixed broken tool.py "$work"

cd "$work/draft" || exit 1
check "the draft prints the report" says "north bay     12,400" uv run --quiet main.py counts.txt
check "and its test passes" uv run --quiet pytest -q
check "uv misses requires-python" says 'No `requires-python` value found' uv tree
check "packaging is there only through pytest" says "└── pytest v" uv tree --invert --package packaging
check "deptry sees that" says "DEP003 'packaging'" uvx deptry@0.25.1 --no-ansi .
: > empty.txt
check "an empty file ends in a traceback" says "not enough values to unpack" uv run --quiet main.py empty.txt
check "and so does a missing file name" says "IndexError" uv run --quiet main.py
uv remove --quiet pytest
uv add --quiet --dev pytest
check "with pytest in the dev group the report still works" says "12,400" uv run --quiet --no-dev main.py counts.txt
check "in a fresh environment it does not" says "No module named 'packaging'" \
  uv run --quiet --isolated --no-dev main.py counts.txt
uv sync --quiet --no-dev
check "after an exact sync neither" says "No module named 'packaging'" uv run --quiet --no-dev main.py counts.txt
cd "$work" || exit 1
check "the draft's import works from one folder only" says "No module named 'birdreport'" \
  uv run --quiet --project draft --with packaging draft/main.py draft/counts.txt

cd "$work/fixed" || exit 1
check "the fixed tests pass" uv run --quiet pytest -q
printf "format 2.10\nnorth bay,-5\n" > negative.txt
check "it refuses a negative count and names the line" says "line 2" uv run --quiet birdreport negative.txt
check "with one line, not a traceback" silent_about "Traceback" uv run --quiet birdreport negative.txt
printf "format 2.10\nnorth bay,5\nnorth bay,6\n" > twice.txt
check "it refuses a site that is listed twice" says "line 3: north bay is listed twice" uv run --quiet birdreport twice.txt
cd / || exit 1
check "the fixed command works from anywhere, in a fresh environment" says "12,400" \
  uv run --quiet --isolated --no-dev --project "$work/fixed" birdreport "$work/fixed/counts.txt"

cd "$work" || exit 1
uv init --quiet first
cd first || exit 1
check "uv init makes a src layout" test -f src/first/__init__.py
uv add --quiet "humanize==4.10.0"
sed -i 's/humanize==4.10.0/humanize>=4.10/' pyproject.toml
uv lock --quiet
check "a looser rule does not move the lock file" says "humanize v4.10.0" uv tree
check "asking for the upgrade does" says "Updated humanize v4.10.0 ->" uv lock --upgrade-package humanize
sed -i 's/humanize>=4.10/humanize>=4.11/' pyproject.toml
check "--locked refuses an outdated list" says "needs to be updated" uv sync --locked
uv lock --quiet
sed -i -E '/name = "humanize"/,/^\[\[package/ s/sha256:[0-9a-f]{4}/sha256:0000/g' uv.lock
rm -rf .venv
check "a file with another fingerprint is refused" says "Hash mismatch" uv sync --locked
rm uv.lock
check "uv knows the standard library" says "is included in the Python standard library" uv add sqlite3

sed -i "s/>=3.15/>=3.10/" pyproject.toml
uv add --quiet numpy
check "a wide promise locks older packages for older Pythons" test 1 -lt "$(grep -c "^name = .numpy." uv.lock)"

cd "$work" || exit 1
uv add --quiet --script tool.py "humanize>=4.10"
check "one file can carry its needs" says "1 year ago" uv run --quiet tool.py 2025-12-27 2026-12-27

cd "$work/broken" || exit 1
check "the exercise works on 3.15" says "Saturday: north bay" uv run --quiet --python 3.15 routes
check "and breaks its promise on 3.13" says "name 'frozendict' is not defined" uv run --quiet --python 3.13 routes
check "ruff knows it from requires-python" says "F821" uvx ruff@0.17.8 check --select F --output-format concise
sed -i 's/">=3.10"/">=3.15"/' pyproject.toml
check "an honest promise makes uv refuse" says "incompatible with the project's Python requirement" \
  uv run --quiet --python 3.13 routes
finish

#!/usr/bin/env bash
# Checks the claims of the chapter. Works in a practice folder of its own and removes it.
cd "$(dirname "$0")" || exit 1
source ../../scripts/lib.sh
check "the Python printed in the chapter compiles" python3 -c '
import pathlib, re
for block in re.findall(r"^```python\n(.*?)^```", pathlib.Path("README.md").read_text(encoding="utf-8"), re.M | re.S):
    compile(block, "README.md", "exec")'
unset UV_PROJECT_ENVIRONMENT UV_NO_SYNC VIRTUAL_ENV
work=~/practice/verify-01
export PYTHONUSERBASE=$work/user-packages PIP_DISABLE_PIP_VERSION_CHECK=1
export UV_PYTHON_INSTALL_DIR=$work/pythons UV_PYTHON_BIN_DIR=$work/bin
rm -rf "$work"
mkdir -p "$work"
trap 'cd ~; rm -rf "$work"' EXIT
cp ./*.sh ./*.py "$work"
cd "$work" || exit 1

cron() { env -i PATH=/usr/bin:/bin "$@"; }
prefix() { "$1" -c 'import sys; print(sys.prefix)'; }
tabulate="ModuleNotFoundError: No module named 'tabulate'"

check "the draft says it is complete" says "Setup complete." bash draft.sh
check "and the report works in the terminal" says "north bay" python3 report.py
check "in cron it does not" says "$tabulate" cron python3 "$work/report.py"
check "because cron starts Debian's Python" says "at /usr/bin/python3" cron python3 "$work/report.py"
check "the draft's own environment is empty" says "$tabulate" .venv/bin/python report.py
check "an environment made by uv has no pip" test ! -e .venv/bin/pip
check "pip can be told to insist on an environment" says "Could not find an activated virtualenv" \
  env PIP_REQUIRE_VIRTUALENV=1 pip install tabulate
check "the fixed script runs the report" says "north bay" bash fixed.sh
check "and cron's version works too" says "north bay" cron "$work/current/bin/python" "$work/report.py"
before=$(readlink current)
check "without a network the script fails" fails env UV_OFFLINE=1 UV_CACHE_DIR="$work/empty" bash fixed.sh
check "the working environment is still in use" test "$before" = "$(readlink current)"
check "and still works" says "north bay" current/bin/python report.py
check "the failed one is removed" test 1 = "$(ls envs | wc -l)"
check "a second run succeeds, even within the same second" says "Setup complete" bash fixed.sh
check "and moves the link" test "$before" != "$(readlink current)"
for folder in "it's" "50%"; do
  mkdir "$folder"
  cp fixed.sh report.py "$folder"
  check "it refuses the folder $folder" says "Move this folder" bash "$folder/fixed.sh"
done
check "a child started by name leaves the environment" test /usr/local = "$(.venv/bin/python -c '
import subprocess
subprocess.run(["python3", "-c", "import sys; print(sys.prefix)"])')"
check "one started with sys.executable stays in it" test "$work/.venv" = "$(.venv/bin/python -c '
import subprocess, sys
subprocess.run([sys.executable, "-c", "import sys; print(sys.prefix)"])')"
mkdir "two words"
cp fixed.sh report.py "two words"
line=$(bash "two words/fixed.sh" | tail -n 1)
check "its cron line works in a folder with a space" cron /bin/sh -c "${line#30 21 \* \* \* }"
check "and writes the report" grep -q "north bay" "two words/report.log"
check "Debian's Python is externally managed" says "externally managed" \
  uv pip install --python /usr/bin/python3 tabulate

mkdir -p handmade/bin
ln -s /usr/local/bin/python3 handmade/bin/python
check "a link alone is the original Python" test "$(prefix handmade/bin/python)" = /usr/local
echo "home = /usr/local/bin" > handmade/pyvenv.cfg
check "one line of text makes it an environment" test "$(prefix handmade/bin/python)" = "$work/handmade"

check "uv installs other Pythons" uv python install --quiet 3.14 3.15t pypy3.12
check "the free-threaded one has no global lock" says False \
  bin/python3.15t -c 'import sys; print(sys._is_gil_enabled())'
check "PyPy says that it is PyPy" says pypy bin/pypy3.12 -c 'import sys; print(sys.implementation.name)'
uv venv --quiet --python 3.14 old-project
check "an environment works on 3.14" says "Python 3.14" old-project/bin/python --version
uv python uninstall --quiet 3.14
check "and is dead when 3.14 is removed" says "No such file or directory" old-project/bin/python --version
check "although the link is still there" test -L old-project/bin/python

check "the exercise is broken as described" says "season-2026 has tabulate
season-2027 does not have it" bash broken.sh
check "the copied activate script names the original" grep -q "season-2026" season-2027/.venv/bin/activate
check "a full path finds the copy" test "$(prefix season-2027/.venv/bin/python)" = "$work/season-2027/.venv"
mv season-2026 moved
check "in a moved environment pip does not start" says "required file not found" moved/.venv/bin/pip
finish

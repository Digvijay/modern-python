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
work=~/practice/verify-25
rm -rf "$work"
mkdir -p "$work"
trap 'cd ~; rm -rf "$work"' EXIT
cp -r draft fixed broken "$work"

contents() { python3 -m zipfile -l "$1"; }
source_contents() { tar -tzf "$1"; }
installed() { uv run --quiet --isolated --python 3.15 --no-project --with "$@"; }

cd "$work/draft" || exit 1
check "the draft's test passes" uv run --quiet pytest -q
check "and its command works in the project" says "Erithacus rubecula" uv run --quiet birdnames
check "it builds without an error" uv build --quiet
wheel=$work/draft/dist/birdnames-0.2.0-py3-none-any.whl
check "but the table is not in the wheel" silent_about "names.csv" contents "$wheel"
check "so the installed command fails" says "FileNotFoundError" installed "$wheel" birdnames
sleep 2
uv build --quiet --out-dir again
check "two builds of the draft differ" fails cmp "$wheel" again/birdnames-0.2.0-py3-none-any.whl
export SOURCE_DATE_EPOCH=1767225600
uv build --quiet --out-dir fixed-time-1
sleep 2
uv build --quiet --out-dir fixed-time-2
unset SOURCE_DATE_EPOCH
check "with SOURCE_DATE_EPOCH its wheels agree" cmp fixed-time-{1,2}/birdnames-0.2.0-py3-none-any.whl
check "twine passes it all the same" says "PASSED" uvx --quiet twine@7.0.0 check "$wheel"
check "its two versions differ" says "0.1.0" uv run --quiet birdnames --version

cd "$work/fixed" || exit 1
uv build --quiet
fixed=$work/fixed/dist/birdnames-0.2.0-py3-none-any.whl
check "the fixed wheel has the table" says "birdnames/names.csv" contents "$fixed"
check "and the text of its licence" says "licenses/LICENSE" contents "$fixed"
check "it works when installed" says "works when installed" installed "$fixed" smoke.py
check "so does its source distribution" says "works when installed" installed dist/birdnames-0.2.0.tar.gz smoke.py
uv build --quiet --out-dir again
check "two builds give the same file" cmp "$fixed" again/birdnames-0.2.0-py3-none-any.whl
for python in 3.13 3.15; do
  check "its tests pass on Python $python" uv run --quiet --isolated --python "$python" pytest -q
done
check "one command raises the version" says "birdnames 0.2.0 => 0.3.0" uv version --bump minor
check "and the program reports it" says "0.3.0" uv run --quiet birdnames --version

uv build --quiet
check "after a new version two wheels match dist/*.whl" test 2 = "$(ls dist/*.whl | wc -l)"
check "uv then runs the wrong file" says "Failed to spawn" installed dist/*.whl smoke.py
uv build --quiet --clear --out-dir cleared
uv build --quiet --clear --out-dir cleared
check "--clear leaves one" test 1 = "$(ls cleared/*.whl | wc -l)"
printf "from birdnames import scientific\n\nx: int = scientific('robin')\n" > use.py
uv venv --quiet typed
uv pip install --quiet --python typed cleared/*.whl
check "with py.typed mypy uses the hints" says "Incompatible types" uvx --quiet mypy@2.5 --python-executable typed/bin/python use.py
rm typed/lib/python3.15/site-packages/birdnames/py.typed
check "without it mypy refuses" says "py.typed marker" uvx --quiet mypy@2.5 --no-incremental --python-executable typed/bin/python use.py
check "and ty does not care" says "invalid-assignment" uvx --quiet ty@1.5 check --python typed use.py
sed -i "s/cli:main/cli:run/" pyproject.toml
check "a command that does not exist can be built" uv build --quiet --out-dir typo
check "the smoke test notices it" fails installed typo/birdnames-0.3.0-py3-none-any.whl smoke.py

cd "$work" || exit 1
uv init --quiet ben
cd ben || exit 1
uv add --quiet "$wheel"
check "an exact pin in a library blocks its users" says "unsatisfiable" uv add "tabulate>=0.10"
uv remove --quiet birdnames
check "a lower limit does not" uv add --quiet "$fixed" "tabulate>=0.10"

cd "$work" || exit 1
uv pip install --quiet --target bundle "$fixed"
python3 -m zipapp bundle -m birdnames.cli:main -p "/usr/bin/env python3" -o birdnames.pyz
check "a zipapp reads its table from inside the zip" says "Ardea cinerea" ./birdnames.pyz
check "on Debian's Python too" says "Ardea cinerea" /usr/bin/python3 birdnames.pyz
cp draft/src/birdnames/names.py bundle/birdnames/names.py
python3 -m zipapp bundle -m birdnames.cli:main -o path.pyz
check "a path from __file__ cannot do that" says "NotADirectoryError" python3 path.pyz

uv init --quiet old
cd old || exit 1
uv add --quiet "jinja2==3.1.2"
check "an audit finds known holes" says "jinja2 3.1.2 has" uv audit --preview-features audit-command
check "and ends with an error" fails uv audit --quiet --preview-features audit-command

cd "$work/broken" || exit 1
uv build --quiet
check "the exercise ships private data in the wheel" says "exact-places.csv" contents dist/nestboxes-1.0.0-py3-none-any.whl
printf '\n[tool.uv.build-backend]\nwheel-exclude = ["exact-places.csv"]\n' >> pyproject.toml
uv build --quiet
check "wheel-exclude cleans the wheel" silent_about "exact-places" contents dist/nestboxes-1.0.0-py3-none-any.whl
check "but not the source distribution" says "exact-places" source_contents dist/nestboxes-1.0.0.tar.gz
sed -i 's/wheel-exclude/source-exclude/' pyproject.toml
uv build --quiet
check "source-exclude cleans the wheel" silent_about "exact-places" contents dist/nestboxes-1.0.0-py3-none-any.whl
check "and the source distribution" silent_about "exact-places" source_contents dist/nestboxes-1.0.0.tar.gz
finish

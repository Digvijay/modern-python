#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
export RUFF_NO_CACHE=true PYTHONDONTWRITEBYTECODE=1
work=../../.scratch-08-verify
trap 'rm -rf "$work"' EXIT
rm -rf "$work"
cp -r project "$work"
cp legacy.py draft.py "$work"
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated --output-format concise "$@"; }
at_least() { [ "$2" -ge "$1" ]; }
less() { [ "$1" -lt "$2" ]; }

check "the draft loses 1,200 starlings" says "reeds           1" py draft.py sightings.csv
check "the fixed version finds them and sorts" says "reeds        1201
harbour       230" py fixed.py sightings.csv
count() { py -c "from fixed import parse_count; print(parse_count('$1'))"; }
rows() { printf 'site,bird,count\n%s\n' "$1" >"$work/rows.csv"; py fixed.py "$work/rows.csv"; }
check "it reads thousands" says "1234567" count 1,234,567
for bad in 2,5 1,2 1200,000 0,123 1,2000 2.5 -5 ''; do check "it refuses '$bad'" says "ValueError: not a count" count "$bad"; done
check "it refuses thousands without quotes" says "ValueError: too many fields" rows "reeds,starling,1,200"
check "it refuses a row that is too short" says "ValueError: not a count: ''" rows "reeds,starling"
check "the obvious repair would make 25 of 2,5" says "25" py -c "print(int('2,5'.replace(',', '')))"
check "the old program stops instead" says "ValueError: invalid literal for int()" py legacy.py sightings.csv
check "the draft's layout is perfect" uv run ruff format --isolated --line-length 120 --check draft.py
for rule in F401 UP006 UP045 SIM115 E722 S110 UP031; do check "the default rules report $rule" says " $rule " lint draft.py; done
check "but not the comparison with None" silent_about "E711" lint draft.py
check "E711 does when asked" says "E711" lint --select E711 draft.py

defaults=$(bash count_rules.sh)
check "there are hundreds of default rules" at_least 350 "$defaults"
check "select replaces them by fewer" less "$(bash count_rules.sh --select E,F,I,B,UP)" "$defaults"
check "extend-select adds" less "$defaults" "$(bash count_rules.sh --extend-select E711,B905)"

lint --fix "$work/legacy.py" >/dev/null
check "the formatter tidies the old file" uv run ruff format --isolated "$work/legacy.py"
check "the fixes removed the old syntax" silent_about "__future__" cat "$work/legacy.py"
check "but not the old names" says "def getTotals(self):" cat "$work/legacy.py"
check "it still prints the same" test "$(py legacy.py last_year.csv)" = "$(py "$work/legacy.py" last_year.csv)"

check "the report works before the fix" says "mean: 95" py "$work/report.py"
check "a safe fix removes the import" says "1 fixed" uv run ruff check --fix "$work/common.py"
check "the linter is content" uv run ruff check "$work/common.py" "$work/report.py"
check "and the report no longer starts" says "ImportError: cannot import name 'mean'" py "$work/report.py"
cp project/common.py "$work/common.py"
sed -i '3a __all__ = ["mean", "share"]' "$work/common.py"
check "__all__ keeps the import" silent_about "F401" uv run ruff check "$work/common.py"

check "tests may use assert in the project" uv run ruff check "$work/tests"
check "without the exception S101 reports it" says "S101" lint --select S101 "$work/tests"
check "without a Python version a new built-in is unknown" says "Undefined name \`frozendict\`" \
  bash -c 'echo "print(frozendict())" | uv run ruff check --isolated -'
check "the change of list(x)[0] is an unsafe fix" says "unsafe fix" \
  bash -c 'echo "print(list(range(3))[0])" | uv run ruff check --isolated -'

lint --add-noqa="old code" "$work/draft.py" >/dev/null 2>&1
check "frozen findings are silent" lint "$work/draft.py"
check "and the program is as wrong as before" says "reeds           1" py "$work/draft.py" sightings.csv
sed 's/except:/except ValueError:/; s/pass$/continue/' draft.py >"$work/polite.py"
check "a polite except is accepted" silent_about "except" lint "$work/polite.py"
check "and still loses the birds" says "reeds           1" py "$work/polite.py" sightings.csv

check "the exercise is broken as described" says "120 birds per hour" py broken.py
check "its noqa hides everything" lint broken.py
check "--ignore-noqa shows it" says "E722" lint --ignore-noqa broken.py
check "PGH004 forbids it" says "PGH004" lint --extend-select PGH004 broken.py
check "the fixed version is clean, with the project's rules too" uv run ruff check --config project/pyproject.toml fixed.py
check "the type checker accepts it" uv run ty check fixed.py
finish

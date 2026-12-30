#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
types() { uv run ty check --output-format concise "$@"; }
strict() { uv run mypy --cache-dir=/dev/null "$@"; }
piped() { sed "$1" "$2" | uv run python -; }
from_load() { sed -n '/^def load/,$p' "$1"; }
one_word_apart() { diff <(from_load draft.py | sed 's/, Any\]/, object]/g') <(from_load swapped.py); }

check "Python runs a call that breaks its hints" says "7
34" py unchecked.py
check "ty reports that call" says "Expected \`int\`, found \`Literal[\"3\"]\`" types unchecked.py
check "the draft satisfies ty" types draft.py
check "the draft satisfies mypy" strict draft.py
check "and still prints a wrong flock and no observer" says "south bay: biggest flock 8, seen by None" py draft.py
check "the hidden None crashes for an unknown site" says "'NoneType' object is not subscriptable" piped 's/"south bay"):/"old quay"):/' draft.py
check "swapped.py differs from the draft in one word" one_word_apart
check "with object, exactly two findings appear" says "Found 2 diagnostics" types swapped.py
check "ty checks functions without hints" says "differ.py:2:12" types differ.py
check "mypy does not" silent_about "differ.py:2:" strict differ.py
check "mypy fixes the type of a name" says "differ.py:7: error" strict differ.py
check "ty accepts the reused name" silent_about "differ.py:7" types differ.py
check "Any spreads to calculated values" says "spread.py:10:13: info[revealed-type] Revealed type: \`Any\`" types spread.py
check "the value is really text" says "twice as many robins: 33" py spread.py
check "using a possible None is reported" says "narrowing.py:2:12" types narrowing.py
check "a zero is lost by a truth test" says "0: 0 seen / not counted" py narrowing.py
check "and the checker accepts that" says "Found 1 diagnostic" types narrowing.py
check "a list of int is no list of float" says "Expected \`list[float]\`, found \`list[int]\`" types parameters.py
check "one word passes as a sequence of text" says "['W', 'R', 'E', 'N']" py parameters.py
check "shapes.py has five findings" says "Found 5 diagnostics" types shapes.py
check "and runs without noticing" says "{'sky': 'foggy', 'wnid': 4}" py shapes.py
check "a lying guard and a cast pass the checker" types smells.py
check "and give nonsense" says "24 1212
24 1212" py smells.py
check "a misspelled hint does not stop the program" says "recorded: Sighting
NameError: name 'itn' is not defined" py lazy.py
check "ty finds it" says "Name \`itn\` used when not defined" types lazy.py
check "ty can report a leaking Any" says "draft.py:26:12: error[unsound-return]" types --error unsound-return draft.py
check "strict mypy reports three" says "Found 3 errors" strict --strict draft.py
check "ruff wants a rule name in ignore comments" says "PGH003" uv run ruff check --no-cache --isolated --select PGH003 draft.py
check "the fixed version is right" says "south bay: biggest flock 12, seen by unknown
old quay: no report" py fixed.py
check "and passes ty" types fixed.py
check "and strict mypy" strict --strict fixed.py
check "it rejects a count that is no number" says "ValueError: invalid literal for int()" piped 's/"12"/"many"/' fixed.py
for odd in null:None true:True 2.9:2.9 '[]:[]'; do
  check "it rejects the count ${odd%%:*}" says "ValueError: a count must be a whole number, not ${odd##*:}" piped "s/\"12\"/${odd%%:*}/" fixed.py
done
check "it rejects a negative count" says "ValueError: a count cannot be negative: -5" piped 's/"12"/-5/' fixed.py
check "it rejects JSON that is no list" says "ValueError: expected a list of reports" uv run python -B -c "from fixed import load_reports; load_reports('{}')"
check "a site without birds crashes the draft" says "iterable argument is empty" piped 's/{"robin": 9, "wren": 4}/{}/' draft.py
check "and not the fixed version" says "north bay: biggest flock 0" piped 's/{"robin": 9, "wren": 4}/{}/' fixed.py
default_rules() { uv run ruff check --no-cache --isolated --output-format concise draft.py differ.py; }
check "ruff reports the old spelling by default" says "UP035" default_rules
check "but not the bare ignore comment" silent_about "PGH003" default_rules
check "nor missing hints" silent_about "ANN" default_rules
check "the exercise is broken as described" says "20 birds in 0 flocks" py broken.py
check "and the checker accepts it" types broken.py

mkdir -p .verify-work
sed 's/Iterable/Collection/' broken.py >.verify-work/stronger.py
check "a stronger hint finds the call" says "Expected \`Collection[int]\`, found \`GeneratorType[int, None, None]\`" types .verify-work/stronger.py
rm -rf .verify-work
finish

#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
export RUFF_NO_CACHE=true PYTHONDONTWRITEBYTECODE=1
work=../../.scratch-06-verify
trap 'rm -rf "$work"' EXIT
rm -rf "$work"
mkdir "$work"
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated --output-format concise "$@"; }
rstrip_finding() { echo "print('x'.rstrip('$1'))" | uv run ruff check --isolated --select B005 --output-format concise -; }

check "the draft loses a letter of the site" says "site: reed
" py draft.py
check "and finds six species, one of them invented" says "6 species: " py draft.py
check "the fixed version finds three" says "site: reeds
nobody saw a heron
3 species: goéland, weissstorch, wren" py fixed.py
totals() { py -c "from fixed import add_up; print(dict(add_up('$1')))"; }
check "the fixed version refuses a decimal count" says "ValueError: not a sighting: 'wren;2,5'" totals 'wren;2,5'
check "and a negative one" says "ValueError: not a sighting" totals 'wren;-2'
check "and a line without a name" says "ValueError: not a sighting" totals ';3'
cp fixed.py "$work/fixed.py"
printf '\xef\xbb\xbfgull;4\nGull;1\nheron;0\n' >"$work/reeds.csv"
check "a heron with count 0 was not seen, and a byte order mark is ignored" says "nobody saw a heron
1 species: gull" py "$work/fixed.py"
check "empty braces are a dictionary, and the comma makes a tuple" says "<class 'dict'> <class 'set'> <class 'int'> <class 'tuple'>" py kinds.py
check "a frozendict refuses changes" says "'frozendict' object does not support item assignment" py kinds.py
check "a list cannot be a key" says "unhashable type: 'list'" py kinds.py
check "the order of a set depends on the run" test "$(PYTHONHASHSEED=1 py order.py)" != "$(PYTHONHASHSEED=2 py order.py)"
check "a slice outside the list is no error, an index is" says "['wren', 'owl'] [] lov
IndexError" py slices.py
check "a view shows later changes" says "dict_keys(['gull', 'tern', 'owl']) True" py dicts.py
check "reading a defaultdict adds the key" says "0 1 {'heron': 0}" py dicts.py
check "a Counter does not" says "0 0" py -c "from collections import Counter; c = Counter(); print(c['heron'], len(c))"
check "text sorts character by character" says "['10', '41', '9'] ['9', '10', '41']" py sorting.py
check "sort returns None" says "None ['owl', 'wren']" py sorting.py
check "text methods do not change the text" says "WREN
robin" py text.py
check "two ways to store é are not equal" says "False 1 2
True" py letters.py
check "casefold joins what lower keeps apart" says "SS False True" py letters.py
check "the wrong encoding garbles without an error" says "Grünfink GrÃ¼nfink" py encodings.py
check "patterns find what the chapter says" says "[('robin', '3'), ('wren', '12')]" py patterns.py
check "a t-string keeps text and values apart" says "('Seen: ', '') ('<b>owl</b>',)" py templates.py
check "the question about rstrip has the right answer" says "bird birds.svc" py -c "s = 'birds.svc.csv'; print(s.rstrip('.csv'), s.removesuffix('.csv'))"
check "a set is much faster than a list for look-ups" py -c "
from measure import ratio
assert ratio(100_000) > 100"
check "+= with a second reference is much slower than join" py -c "
from adding import add_and_remember, fastest, join
assert fastest(add_and_remember) > 20 * fastest(join)"
check "neither tool finds a fault in the draft" lint draft.py
check "nor does the type checker" uv run ty check draft.py
check "B005 finds .txt" says "B005" rstrip_finding .txt
check "but not .csv" silent_about "B005" rstrip_finding .csv
check "the fixed version is clean" lint fixed.py
check "the type checker accepts it" uv run ty check fixed.py
check "the exercise is broken as described" says "dunes      9
woods     41" py broken.py
finish

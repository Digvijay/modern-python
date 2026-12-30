#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
export RUFF_NO_CACHE=true PYTHONDONTWRITEBYTECODE=1
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated --output-format concise "$@"; }

check "the draft keeps a bird nobody saw and loses the woods" says "dunes (Ana): gull, plover, curlew
reeds (Ben): bittern, heron
fully checked: dunes, woods" py draft.py
check "the fixed version gets all three right" says "dunes (Ana): gull, curlew
reeds (Ben): bittern, heron
woods (no ranger): nothing
fully checked: dunes" py fixed.py
check "removing in a loop leaves half of the zeros" says "zeros left in the list: 5" py removing.py
check "a dictionary refuses it" says "dictionary changed size during iteration" py removing.py
check "changing the loop variable does not skip" says "0 1 2 " py loops.py
check "the loop variable survives the loop" says "the loop variable is still here: tern" py loops.py
check "zip drops the third bird" says "[('gull', 4), ('tern', 9)]" py pairs.py
check "strict zip refuses" says "zip() argument 2 is shorter than argument 1" py pairs.py
check "else runs when there was no break" says "found an owl
looked at all of them, no owl
looked at all of them, no owl" py search.py
check "unpacking works in comprehensions" says "['gull', 'tern', 'owl']
{'gull': 6, 'owl': 1}" py comprehensions.py
check "a comprehension has its own scope" says "outside" py -c "x = 'outside'; [x for x in range(3)]; print(x)"
check "all of nothing is true" says "empty: False True 0" py questions.py
check "a generator stops early, a list does not" says "with a generator: 1
with a list: 1001" py questions.py
check "both styles give the same answer" test "$(py java_style.py)" = "$(py python_style.py)"
check "match reads shapes" says "'add gull' -> unknown command" py first_match.py
check "ruff's default rules find nothing in the draft" lint draft.py
check "B905 finds the zip" says "B905" lint --select B905 draft.py
check "a preview rule finds the changed list" says "loop-iterator-mutation" lint --preview --select B909 draft.py
check "the fixed version is clean" lint --extend-select B fixed.py
check "the type checker accepts the fixed version" uv run ty check fixed.py
check "the exercise is broken as described" says "dunes: 40" py broken.py
finish

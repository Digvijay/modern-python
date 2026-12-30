#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated --no-cache --select B --output-format concise "$@"; }

check "both volunteers share one list in the draft" says "Ana saw ['robin', 'wren']" py draft.py
check "the draft's clock stands still" says "seconds between them: 0.0" py draft.py
check "the draft's filter for 5 answers for 10" says "is 7 at least 5? False" py draft.py
check "the fixed version keeps the lists apart" says "Ana saw ['robin']
Ben saw ['wren']" py fixed.py
check "its clock moves" says "seconds between them: 1" py fixed.py
check "its filter is right" says "is 7 at least 5? True" py fixed.py
check "the default list exists before any call" says "before any call: ([],)" py once.py
check "and remembers every call" says "after two calls: (['robin', 'wren'],)" py once.py
check "a lambda looks a name up when it runs" says "minimum is now 2
is 7 at least 1? True" py later.py
check "keyword-only arguments refuse positions" says "takes 2 positional arguments but 4 were given" py signatures.py
check "a sentinel tells missing from None" says "LookupError: nobody has reported a heron" py missing.py
for rule in B006 B008 B023; do check "ruff $rule finds a fault in the draft" says "$rule" lint draft.py; done
check "and none in the fixed version" lint fixed.py
check "the type checker accepts the fixed version" uv run ty check fixed.py
check "the exercise is broken as described" says "{'name': 'south bay', 'checklist': {'robin': True, 'wren': False}}" py broken.py
finish
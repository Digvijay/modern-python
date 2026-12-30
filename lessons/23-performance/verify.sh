#!/usr/bin/env bash
# Checks the claims of the chapter. Times are compared with wide margins, because machines differ.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
rm -rf .verify-work && mkdir .verify-work
trap 'rm -rf .verify-work' EXIT

# figure NAME FILE: the first number that follows NAME in FILE.
figure() { grep -F -- "$1" "$2" | head -n 1 | sed "s/.*$1//" | grep -oE '[0-9]+(\.[0-9]+)?' | head -n 1; }
# holds EXPRESSION: succeeds when a comparison of numbers is true.
holds() { awk "BEGIN { exit !($1) }"; }

check "the original finds 191 rows to check" says "98524 birds counted, 191 rows" py before.py
check "the draft loses most of them" says "98524 birds counted, 30 rows" py draft.py
check "reading a missing bird changes the draft's result" uv run python -c "
import draft
totals, _ = draft.summarise([('v', 'robin', 2)], ['robin'])
assert totals['dodo'] == 0 and 'dodo' in totals"
check "and not that of the fixed version" uv run python -c "
import fixed
totals, _ = fixed.summarise([('v', 'robin', 2)], ['robin'])
assert type(totals) is dict"
check "the fixed version agrees with the original on odd input" uv run python -c "
import before, fixed
from itertools import product
names = ['', ' ', 'Robin', ' robin', 'WREN  x', '\u00a0owl', 'STRASSE', 'stra\u00dfe']
rows = [('v', name, count) for name, count in product(names, (-1, 0, 3))]
for species in ([], ['robin'], ['robin', 'robin', ''], ['Robin', 'wren x']):
    assert before.summarise(rows, species) == fixed.summarise(iter(rows), iter(species))"
check "the fixed version finds them all" says "98524 birds counted, 191 rows" py fixed.py
py compare.py > .verify-work/compare.txt
check "the draft is hardly faster" holds "$(figure 'draft ' .verify-work/compare.txt) < 3"
check "one set is much faster" holds "$(figure 'fixed ' .verify-work/compare.txt) > 10"

py -m profiling.sampling run --limit 1 --no-summary before.py > .verify-work/sampling.txt
check "the sampling profiler names the slow line first" says "before.py:14(summarise)" cat .verify-work/sampling.txt
check "that line is the search in the list" says "if name in species:" sed -n 14p before.py
check "it writes a flame graph" py -m profiling.sampling run --flamegraph -o .verify-work/profile.html before.py
check "which is a web page" says "<html" head -c 2000 .verify-work/profile.html
check "whose program is at the top, as the chapter says" says ".inverted(true)" cat .verify-work/profile.html
check "the tracing profiler counts calls" says "20000 " py -m profiling.tracing -s tottime before.py

check "sorting a sorted list fools timeit" python3 -c "
import random
from timeit import repeat
setup = 'import random; birds = [random.random() for _ in range(1000)]'
in_place, fresh = (min(repeat(code, setup, number=500)) for code in ('birds.sort()', 'sorted(birds)'))
raise SystemExit(fresh < 3 * in_place)"
py strings.py > .verify-work/strings.txt
check "+= on a local name is acceptable" holds "$(figure '+= on a local name' .verify-work/strings.txt) < 10"
check "+= on an attribute is not" holds "$(figure '+= on an attribute' .verify-work/strings.txt) > 30"
py tricks.py > .verify-work/tricks.txt
check "sum beats a loop" holds "$(figure add_in_a_loop .verify-work/tricks.txt) > 3 * $(figure built_in_sum .verify-work/tricks.txt)"
py cache_cost.py > .verify-work/cache.txt
check "a cache helps when names repeat" holds "$(grep '^100 names' .verify-work/cache.txt | sed 's/.*cache: //; s/ .*//') < 0.8"
check "and costs when they do not" holds "$(grep '^100,000' .verify-work/cache.txt | sed 's/.*cache: //; s/ .*//') > 1.0"
check "slots save memory, a generator more" says "Sighting             kept   9.6 MB, peak   9.6 MB
SlimSighting         kept   5.6 MB, peak   5.6 MB
sum of a list        kept   0.0 MB, peak   4.0 MB
sum of a generator   kept   0.0 MB, peak   0.0 MB" py memory.py
check "the start-up comparison runs" says "times an empty program" py startup.py
check "a plain import loads httpx for --help" says "| httpx" py -X importtime eager.py --help
check "a lazy import does not" silent_about "httpx" py -X importtime lazy.py --help
check "ruff finds only the small matter" says "PERF401" uv run ruff check --isolated --select PERF,C4 before.py draft.py tricks.py
check "and nothing in the draft" uv run ruff check --isolated --select PERF,C4 before.py draft.py
check "the type checker accepts the fixed version" uv run ty check fixed.py

check "the exercise answers 6" says "seen twice in a row: 6" py broken.py
check "and spends its time copying the list" says "broken.py:16(repeats)" py -m profiling.sampling run --limit 1 --no-summary broken.py
cat > .verify-work/exercise.py <<'END'
import sys
sys.path.insert(0, ".")
from itertools import pairwise
from data import report_rows
from fixed import clean
print(sum(clean(first[1]) == clean(second[1]) for first, second in pairwise(report_rows())))
END
check "the solution gives the same answer" says "6" py .verify-work/exercise.py
finish

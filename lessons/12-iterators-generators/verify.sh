#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }

check "the draft loses birds at the north bay" says "north bay: 4" py draft.py sightings.csv
check "and says there was no rare bird" says "rare birds: none" py draft.py sightings.csv
check "the fixed version counts all of them" says "north bay: 8
old mill: 8
south marsh: 2
rare birds: osprey (north bay)" py fixed.py sightings.csv
check "a list hands out new iterators, an iterator hands out itself" says "each time: True
the iterator gives itself: True" py by_hand.py
check "calling a generator function runs nothing" says "called, nothing has run yet
  body: starting" py paused.py
check "a second pass over a generator finds nothing" says "generator: 20 0 nothing" py once.py
check "'in' uses a generator up" says "robin? True
robin? False" py once.py
check "a pipeline handles one row at a time" says "  parse robin
  read  wren,40" py pipeline.py
check "and stops reading when the loop stops" silent_about "heron" py pipeline.py
check "a check inside a generator runs late" says "no complaint at the call
  FileNotFoundError" py late.py
check "a named generator stays open after the loop" says "after the loop, still open
  closed" py cleanup.py
check "a returned generator expression finds its file closed" says "ValueError: I/O operation on closed file" py closed_file.py
check "groupby only joins neighbours" says "as it comes: [('bay', 1), ('mill', 1), ('bay', 1)]" py tools.py
check "groups are empty when you look later" says "[('bay', []), ('mill', [])]" py tools.py
check "a generator expression can unpack" says "['robin', 'wren', 'owl']" py sequences.py
check "a finished generator can be recognised" says "GEN_CLOSED" py -c "
import inspect
birds = (bird for bird in ['robin']); list(birds); print(inspect.getgeneratorstate(birds))"
lazy_is_smaller() {
  py memory.py | tee /dev/stderr | awk '{ for (i = 1; i < NF; i++) if ($i == "peak") peak[$1] = $(i + 1) }
    END { exit !(peak["looks_lazy"] > 20 * peak["lazy"] && peak["as_list"] > peak["looks_lazy"]) }'
}
check "the lazy reader needs far less memory than the one that looks lazy" lazy_is_smaller
check "ruff sees nothing wrong with the draft" uv run ruff check --isolated --select B,C4,RUF,SIM,PERF draft.py
check "the type checker refuses len() of an iterator" says "Expected \`Sized\`" uv run ty check length.py
check "the type checker accepts the fixed version" uv run ty check fixed.py
check "the exercise loses three rows" says "imported 4 rows, 12 birds" py broken.py
finish

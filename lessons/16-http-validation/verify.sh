#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
tests() { uv run pytest -q -p no:cacheprovider test_fixed.py; }
reuse_is_faster() { [[ $(py reuse.py | grep -oE '[0-9]+ times' | cut -d' ' -f1) -ge 2 ]]; }
# The solution of the exercise, applied without touching the file. $1 is one more change.
solution() {
  sed -e 's/^from pydantic import BaseModel$/from pydantic import BaseModel, Field/' \
    -e 's/bird_count: int = 1/bird_count: int = Field(alias="birdCount", ge=0)/' \
    -e 's/ringed_on: date | None = None/ringed_on: date = Field(alias="ringedOn")/' \
    -e "$1" broken.py | uv run python -
}

draft=$(py draft.py)
fixed=$(py fixed.py)
clock=$(py clock.py)
shapes=$(py shapes.py)
check "the draft loses five sightings without an error" says "3 sightings
  north bay: 10
  mill pond: 1
report sent: True" echo "$draft"
check "and sends its report twice" says "8 sightings on file, 2 report(s) received" echo "$draft"
check "the fixed version finds all of them" says "8 sightings, 1 heard but not counted
  north bay: 19
  mill pond: 5
  old quarry: 16" echo "$fixed"
check "and its report is stored once" says "8 sightings on file, 1 report(s) received" echo "$fixed"
check "a timeout of 1 second lets an answer take 5" says "timeout=1 gave {'count': 12} after" echo "$clock"
check "a deadline of our own stops it" says "no complete answer in 1 seconds" echo "$clock"
check "but does not cover the headers" says "with slow headers: {\"count\": 12} after" echo "$clock"
check "asyncio.timeout does" says "asyncio.timeout(1): stopped before the headers were complete" echo "$clock"
check "one client is at least twice as fast" reuse_is_faster
check "lax mode reads true as 1" says "lax    Lax(count=1," echo "$shapes"
check "strict mode still reads \"2026\" as 1970" says "strict Strict(count=0, checked=False, at=datetime.datetime(1970, 1, 1, 0, 33, 46" echo "$shapes"
check "strict mode refuses a date string in a dictionary" says "strict, from a dictionary: Input should be a valid date" echo "$shapes"
check "an error names the position" says "items.1.seenOn | value_error" py message.py
check "validators check meaning" says "refused: at | Value error, the count began in 2000, got 1970-01-01 00:33" py rules.py
check "both versions of the API end in the same type" says "same sightings: True" py versions.py
check "the tests pass without a server" tests
check "ruff sees nothing wrong with the draft" uv run ruff check --isolated --select B,S,F draft.py
check "the type checker accepts the programs" uv run ty check fixed.py versions.py rules.py clock.py
check "the exercise is broken as described" says "birds ringed: 3
days: {'None'}" py broken.py
check "the solution finds 21 birds" says "birds ringed: 21" solution ''
check "and notices a renamed field" says "records.0.birdCount
  Field required" solution 's/"birdCount": 4/"birds": 4/'
finish

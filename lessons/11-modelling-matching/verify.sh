#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
types() { uv run ty check --output-format concise "$@"; }
lint() { uv run ruff check --no-cache --isolated --select F841 --output-format concise "$@"; }
run() { uv run python - <<<"$1"; }

check "the draft reports a cancelled visit as done" says "mill pond: done, birds seen: 1" py draft.py
check "and accepts a misspelled status" says "old quay: cancelled because of no boat" py draft.py
check "the type checker accepts it" types draft.py
check "even with every rule switched on" types --error all draft.py
check "ruff sees that DONE is written" says "draft.py:21:25: F841 Local variable \`DONE\` is assigned to but never used" lint draft.py
check "without being asked" says "F841" uv run ruff check --no-cache --isolated --output-format concise draft.py
check "ty's rule for forgotten cases is off by default" types capture.py
check "and works when switched on" says "error[non-exhaustive-match]" types --error non-exhaustive-match capture.py
check "but not when the name is used" lint capture.py
check "flags allow 32 rows, 3 make sense" says "rows you can write: 32
rows that make sense: 3" py states.py
check "a name inside a pattern captures" says "DONE is now 'lost'
True" py capture.py
check "at the top level Python refuses it" says "SyntaxError: name capture 'DONE' makes remaining patterns unreachable" py capture.py
check "a name with a dot is compared" says "no match" run "
from enum import StrEnum
class Status(StrEnum):
    DONE = 'done'
match {'status': 'lost'}:
    case {'status': Status.DONE}: print('match')
    case _: print('no match')"
check "an empty dictionary pattern fits every dictionary" says "{'count': 2}                     some other dictionary" py patterns.py
check "text is not a sequence for match" says "'wren'                           something else" py patterns.py
check "the way to match only an empty dictionary" says "other empty" run "
def f(x):
    match x:
        case {**rest} if not rest: return 'empty'
        case _: return 'other'
print(f({'a': 1}), f({}))"
check "a class without brackets captures" says "fits" run "
match 'text':
    case int: print('fits')"
check "a plain enum never equals its text" says "Enum equals the text:    False" py enums.py
check "a StrEnum does" says "StrEnum equals the text: True" py enums.py
check "converting refuses a wrong word" says "ValueError: 'canceled' is not a valid Status" py enums.py
check "assert_never makes ty report the new kind" says "postponed.py:30:13: error[type-assertion-failure]" types postponed.py
check "the guess gets no message" says "Found 1 diagnostic" types postponed.py
check "and gives a wrong answer" says "cancelled" py postponed.py
check "a site number cancels a visit" says "visit 14 cancelled" py ids.py
check "ty sees the mix-up" says "Expected \`VisitId\`, found \`SiteId\`" types ids.py
check "the fixed version refuses contradictions and keeps the rest" says "REJECTED, fits no kind of visit: {'site': 'mill pond', 'status': 'cancelled', 'reason': 'fog', 'counts': {'robin': 1}}
long wall: cancelled because of storm
REJECTED, fits no kind of visit: {'site': 'old quay', 'status': 'canceled', 'reason': 'no boat'}" py fixed.py
line_for() { run "
from fixed import report_line
print('LINE', report_line($1))"; }
check "it refuses a finished visit without counts" says "LINE REJECTED, fits no kind of visit" line_for "{'site': 's', 'status': 'done'}"
check "it refuses a row that is no dictionary" says "LINE REJECTED, a visit needs a site" line_for None
for odd in None True 2.9 '[]'; do
  check "a count of $odd does not end the report" says "LINE REJECTED, a count must be a whole number, not $odd" line_for "{'site': 's', 'status': 'done', 'counts': {'robin': $odd}}"
done
check "nor does a negative one" says "LINE REJECTED, a count cannot be negative" line_for "{'site': 's', 'status': 'done', 'counts': {'robin': -5}}"
check "nor text that is no number" says "LINE REJECTED, invalid literal" line_for "{'site': 's', 'status': 'done', 'counts': {'robin': 'many'}}"
check "and passes ty" types fixed.py
check "the exercise gives no volunteers to a postponed visit" says "postponed: False" py broken.py
check "without a message" types broken.py

mkdir -p .verify-work
sed 's/case _:/case Status.DONE | Status.CANCELLED:/; s/^            return False/&\n        case _:\n            assert_never(status)/; s/import StrEnum/&\nfrom typing import assert_never/' broken.py >.verify-work/solved.py
check "the solution makes ty name the status" says "Type \`Literal[Status.POSTPONED]\` is not equivalent to \`Never\`" types .verify-work/solved.py
rm -rf .verify-work __pycache__
finish

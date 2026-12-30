#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
export PYTHONDONTWRITEBYTECODE=1
py() { uv run python "$@"; }
# test_in FOLDER TESTFILE: runs a test file against the module in that folder.
test_in() { PYTHONPATH=$PWD/$1 uv run pytest -q --tb=no -p no:cacheprovider "$2"; }
prove() { PYTHONPATH=change/after uv run python prove.py; }
in_chapter() {
  uv run python - "$1" <<'EOF'
import sys
from pathlib import Path

lines = [line.rstrip() for line in sys.argv[1].strip("\n").splitlines()]
sys.exit("\n".join(lines) not in Path("README.md").read_text(encoding="utf-8"))
EOF
}

check "the draft's test passes" test_in draft test_draft.py
check "and passes on the old code too, so it proves nothing" test_in before test_draft.py
check "real tests find three faults in the draft" says "3 failed, 1 passed" test_in draft test_fixed.py
check "it fails on the old code as well" says "3 failed, 1 passed" test_in before test_fixed.py
check "the fixed version passes" test_in fixed test_fixed.py
check "the type checker accepts the fixed version" uv run ty check fixed/totals.py
check "names are judged as the chapter says" says "yes  itertools.batched
no   pathlib.Path.append_text
yes  re.prefixmatch
no   datetime.datetime.parse
yes  statistics.fmean
no   sqlite3.Connection.upsert
yes  asyncio.timeout
no   json.load_lines
yes  pathlib.Path.walk" py exists.py itertools.batched pathlib.Path.append_text re.prefixmatch datetime.datetime.parse \
  statistics.fmean sqlite3.Connection.upsert asyncio.timeout json.load_lines pathlib.Path.walk
check "attributes of objects get a no, although they exist" says "no   csv.DictReader.line_num
no   subprocess.CompletedProcess.returncode
no   json.JSONDecodeError.lineno" py exists.py csv.DictReader.line_num subprocess.CompletedProcess.returncode json.JSONDecodeError.lineno
check "an object and the type checker know them" bash -c '
  mkdir .scratch-objects && trap "rm -rf .scratch-objects" EXIT
  cat >.scratch-objects/ask.py <<EOF
import csv
import io
import json
import subprocess

print(csv.DictReader(io.StringIO("a")).line_num, subprocess.run(["true"]).returncode)
try:
    json.loads("?")
except json.JSONDecodeError as error:
    print(error.lineno)
EOF
  uv run python .scratch-objects/ask.py && uv run ty check .scratch-objects/ask.py'
check "the linter finds eight old habits" says "Found 8 errors" uv run ruff check --isolated --select UP,DTZ,PTH older.py
check "and offers to repair three of them" says "3 fixable with" uv run ruff check --isolated --select UP,DTZ,PTH older.py
check "Python warns about utcnow" says "DeprecationWarning: datetime.datetime.utcnow()" py older.py
check "both files of the change together have 81 lines" bash -c '[[ $(cat change/after/*.py | wc -l) -eq 81 ]]'
check "the exercise shown in the chapter is the real diff" in_chapter \
  "$(cd change && for file in summary.py test_summary.py; do git --no-pager diff --no-index before/$file after/$file; done | grep -v '^index')"
check "the change passes its own tests" test_in change/after change/after
check "the old test asked for the heron, the new one does not" bash -c 'grep -q "heron.*: 0" change/before/test_summary.py && ! grep -q "heron.*: 0" change/after/test_summary.py'
check "ruff finds two of the eight faults" says "Found 2 errors" bash -c "uv run ruff check --isolated - <change/after/summary.py"
check "the type checker finds a third" says "has no attribute \`append_text\`" uv run ty check change/after/summary.py
check "a zero count disappears" says "looked for, not seen: {}" prove
check "a second call finds nothing" says "same reports, twice : {('North Bay', 'owl'): 1} {}" prove
check "a report from another time zone is lost" says "seen 6 days, 19:00:00 ago, counted: False" prove
check "a correction is thrown away" says "a correction 40, 4  : {('North Bay', 'owl'): 40}" prove
check "a failed run eats reports" says "next try, repaired  : {}" prove
check "a bird from next month counts" says "seen next month     : True" prove
check "a missing file looks like a quiet week" says "a missing file      : []" prove
check "a site name leaves the folder" says "outside the folder  : True" prove
check "a quiet week crashes" says "a quiet week        : 'PosixPath' object has no attribute 'append_text'" prove
finish

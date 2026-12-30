#!/usr/bin/env bash
# Checks the claims of the chapter. Speeds are compared loosely, because the machine may be busy.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
builds=$HOME/.cache/lesson18-verify
trap 'rm -rf "$builds"' EXIT

birds_in() { grep -oE '^[0-9]+ birds' <<<"$1" | cut -d' ' -f1; }
fewer_birds() { [[ $(birds_in "$1") -lt 200 ]] || { echo "$1"; return 1; }; }
column() { awk -v row="$2" -v col="$3" '$1 == row { print $col }' <<<"$1"; }
at_least() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a >= b) }' || { echo "$1 is less than $2"; return 1; }; }
below() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a < b) }' || { echo "$1 is not below $2"; return 1; }; }
# Real cores this process may use. Two hyperthreads of one core count once.
cores() {
  python3 - <<'EOF'
import os
from pathlib import Path

found = set()
for cpu in os.sched_getaffinity(0):
    place = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology")
    try:
        found.add(tuple((place / name).read_text() for name in ("physical_package_id", "core_id")))
    except OSError:
        found.add(cpu)
print(len(found))
EOF
}
# A busy machine can spoil one measurement, so a comparison has three chances.
in_three_tries() { "$@" || "$@" || "$@"; }
processes_win() {
  local table=${normal:-$(py compare.py)}
  normal=  # a second try measures again
  at_least "$(column "$table" Process 4)" "$(awk -v t="$(column "$table" Thread 4)" 'BEGIN { print t * 1.1 }')" || { echo "$table"; return 1; }
}
threads_win() { at_least "$(column "$($free compare.py)" Thread 4)" 1.15; }
bundles_win() {
  local table
  table=$(py chunks.py)
  # The last match of each is the smallest job, where the difference is large.
  at_least "$(awk '/chunksize=100/ { x = $3 } END { print x }' <<<"$table")" "$(awk '/processes, one job/ { x = $7 } END { print x * 1.5 }' <<<"$table")" || { echo "$table"; return 1; }
}
loses_updates() { awk -v row="$2" '$1 == row && $2 < 1600000 && $3 < 1600000 { ok = 1 } END { exit !ok }' <<<"$1"; }
duplicates() { [[ $(py broken.py | awk '/different/ { print $3 }') -lt 30 ]]; }
# The assistant's lock, then the solution, applied to a copy that exists only as text.
new_lock() { sed 's/^    number = next_number$/    lock = threading.Lock(); lock.acquire(); number = next_number/' broken.py | uv run python -; }
one_lock() {
  python3 - <<'EOF' | uv run python -
text = open("broken.py").read()
old = text[text.index("    number = next_number"):text.index("    issued.append")]
new = """    with number_lock:
        number = next_number
        next_number = number + 1
    time.sleep(0.001)
"""
print(text.replace(old, new).replace("issued = []", "issued = []\nnumber_lock = threading.Lock()"))
EOF
}

draft=$(py draft.py)
check "the plain loop finds 288 birds and names the site without data" says "skipped: site 16 has no count
288 birds missed at 15 sites" py plain.py
check "the threaded draft loses most of them" fewer_birds "$draft"
check "and does not mention site 16" silent_about "site 16" echo "$draft"
check "the fixed version agrees with the loop" says "skipped: site 16 has no count
288 birds missed at 15 sites" py fixed.py
order=$(py order.py)
check "+= reads before it calls" says "add:       10
  add_later: 50" echo "$order"
check "the steps say the same" says "BINARY_OP []
   CALL" echo "$order"

normal=$(py compare.py)
check "threads speed up waiting" at_least "$(column "$normal" Thread 2)" 2.5
if [[ $(cores) -ge 2 ]]; then
  check "processes compute faster than threads with the GIL" in_three_tries processes_win
  check "bundles of small jobs beat single ones" in_three_tries bundles_win
else
  echo "SKIP  comparisons that need two cores: this machine offers one"
fi

race=$(py race.py)
check "+= int('1') loses updates with the GIL" loses_updates "$race" add_a_text
check "a lock loses none" says "add_with_a_lock    1600000   1600000   1600000" echo "$race"
check "the desk with a queue adds correctly" says "{'mill pond': 12, 'north bay': 12, 'old quarry': 12}" py desk.py
starts=$(py starts.py)
check "forkserver is the default on Linux" says "default here: forkserver" echo "$starts"
check "fork inherits a changed variable, forkserver does not" says "forkserver the worker sees minimum = 1
fork       the worker sees minimum = 5" echo "$starts"
check "a lambda cannot be pickled" says "a lambda: PicklingError" echo "$starts"
check "without the guard, starting a process fails" says "current process has finished its bootstrapping phase" py unguarded.py
check "interpreters have their own variables in one process" says "same process: True
seen here:  ['robin']
seen there: ['wren']" py separate.py
check "ruff sees nothing wrong with the draft" uv run ruff check --isolated --select B,S,F,PLW,RUF,PERF draft.py
check "the type checker accepts the fixed version" uv run ty check fixed.py work.py
check "the exercise gives out numbers twice" duplicates
check "a new lock on every call does not help" silent_about "different numbers: 30" new_lock
check "one shared lock does" says "different numbers: 30" one_lock

if uv python install --quiet --no-bin --install-dir "$builds" 3.15.3+freethreaded; then
  free=$(ls "$builds"/cpython-3.15.3+freethreaded-*/bin/python)
  race=$($free race.py)
  check "the free-threaded build runs without the GIL" says "GIL: False" echo "$race"
  check "and a lock still loses none" says "add_with_a_lock    1600000   1600000   1600000" echo "$race"
  if [[ $(cores) -ge 2 ]]; then
    check "there even += 1 loses updates" loses_updates "$race" add_a_number
    check "threads now speed up computing" in_three_tries threads_win
  fi
  check "but the draft is still wrong" fewer_birds "$($free draft.py)"
else
  check "the free-threaded build can be installed" false
fi
finish

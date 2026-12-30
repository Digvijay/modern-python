#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
work=../../.scratch-13-verify
target=$work/totals.json
rm -rf "$work" && mkdir "$work"
trap 'rm -rf "$work"' EXIT
exits_with() { local wanted=$1; shift; "$@"; local got=$?; [[ $got -eq $wanted ]] || { echo "exit code $got"; return 1; }; }

check "the draft counts part of the file it skipped" says "Skipped marsh.json: not a valid report
Import finished: 21 birds" py draft.py reports "$target"
echo '{"robin": 100}' > "$target"
check "with a wrong folder it reports success" exits_with 0 py draft.py no-such-folder "$target"
check "and has emptied the totals" says "{}" cat "$target"
check "the fixed version rejects the whole file and says why" says "rejected: marsh.json: the count for teal is 'many'
saved 11 birds" py fixed.py reports "$target"
check "its exit code tells about rejected files" exits_with 3 py fixed.py reports "$target"
echo '{"robin": 100}' > "$target"
check "a wrong folder is an error" exits_with 4 py fixed.py no-such-folder "$target"
check "and the old totals stay" says '{"robin": 100}' cat "$target"
odd_counts() {
  mkdir -p "$work/odd"
  echo '{"counts": {"owl": true}}' > "$work/odd/a.json"
  echo '{"counts": {"owl": 5, "teal": -1}}' > "$work/odd/b.json"
  echo '{"counts": {"wren": 2}}' > "$work/odd/c.json"
  py fixed.py "$work/odd" "$target"
}
check "true and negative counts are rejected" says "rejected: a.json: the count for owl is True
rejected: b.json: the count for teal is -1
saved 2 birds" odd_counts
check "saving leaves no second file" fails test -e "$target.tmp"
check "else runs without an exception, finally always" says "'7': else, finally" py flow.py
check "finally runs for an exception nobody expected" says "None: finally
TypeError reached the caller" py flow.py
check "return in finally hides the exception" says "loaded: ''" py finally_return.py
check "and Python warns about it" says "SyntaxWarning: 'return' in a 'finally' block" py finally_return.py
check "a bare except swallows sys.exit" says "replacing the totals with nothing" py bare.py
check "raise from keeps the cause" says "The above exception was the direct cause" py chain.py
check "a note is shown with the traceback" says "ImportFailed: no number for teal
in row 2 of marsh.csv" py chain.py
check "except* handles parts of a group" says "ask the volunteer: no site
correct by hand:   teal" py groups.py
check "writing in place leaves half a file" says 'the website reads: {"robin": 12, "wren": 2, "owl": 
' py half_file.py
check "writing beside it keeps the old one" says 'the website reads: {"robin": 100}
  files in the folder: ['"'totals.json'"']' py half_file.py
check "clean-up runs after an exception" says "fix the rope at south face
  coil the rope" py safety.py
check "retrying everything loses the real error" says "calls: 4  result: None" py retry.py
check "retrying what may pass reports it at once" says "calls: 1  result: ValueError" py retry.py
check "a deprecation is reported" says "DeprecationWarning: old_total" py warn.py
check "and can be made an error" fails py -W error warn.py
check "a dataclass prints its token unless told not to" says "Careful(server='birds.example')" py secret.py
lint() { uv run ruff check --isolated --target-version py315 --output-format concise "$@"; }
check "ruff finds the blind excepts in the draft" says "Found 2 errors" lint --ignore EXE002 draft.py
check "and none in the fixed version" lint --select BLE,E722,S110,B fixed.py
check "ruff finds the bare except and the return in finally" says "Found 2 errors" lint --ignore EXE002 bare.py finally_return.py
check "the type checker accepts the fixed version" uv run ty check fixed.py
check "the exercise is broken as described" says "stopped: another import is running" py broken.py
finish

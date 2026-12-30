#!/usr/bin/env bash
# Checks the claims of the chapter. The steps in the VS Code window are not checked.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
rm -rf .verify-work && mkdir .verify-work
pids=()
trap 'kill "${pids[@]}" 2>/dev/null; rm -rf .verify-work' EXIT

# start NAME: runs NAME.py in the background, allows other processes to look into it, and sets pid.
start() {
  uv run setpriv --ptracer any python "$1.py" > ".verify-work/$1.txt" 2>&1 &
  for _ in $(seq 50); do [[ -s ".verify-work/$1.txt" ]] && break; sleep 0.2; done
  sleep 1
  pid=$(head -n 1 ".verify-work/$1.txt")
  pids+=("$pid")
}
attach() { printf 'where\np done\nquit\n' | timeout "$1" uv run python -m pdb -p "$pid"; }
stepper() { printf 'p counts\np total\np 100 * 5 // 8\ncontinue\n' | uv run python stepper.py; }

check "the last line of a traceback says what happened" says "ReportError: line 2: unknown bird 'hreon'" py crash.py
check "the chain names the cause" says "direct cause of the following exception" py crash.py
check "Python 3.15 suggests the right method" says "Did you mean '.append'?" py hints.py
check "but not in the text of the exception" says "str(error): 'list' object has no attribute 'push'
" py hints.py
check "pdb shows the entry that spoils the sum" says "(Pdb) {'robin': 3, 'wren': 5, 'total': 8}
(Pdb) 16
(Pdb) 62
(Pdb) wren: 31 per cent" stepper
check "PYTHONBREAKPOINT=0 switches breakpoints off" says "wren: 31 per cent" env PYTHONBREAKPOINT=0 uv run python stepper.py

start counting
check "pdb attaches to a running process" says "-> main()" attach 30
check "which goes on afterwards" kill -0 "$pid"
start waiting
check "pdb gets no answer from a hanging process" silent_about "(Pdb)" attach 5
check "a dump from outside does" says "jobs.join()" py -m profiling.sampling dump --all-threads "$pid"
check "and shows that the worker is gone" silent_about "in worker" py -m profiling.sampling dump --all-threads "$pid"
check "the worker left a traceback" says "KeyError: 'heron'" cat .verify-work/waiting.txt
check "faulthandler shows the newest call first" says "most recent call first" py waiting.py --watch

check "the draft logs the token" says "tok-7f3a91" py draft.py .verify-work/draft.log
check "claims success" says "Import finished successfully" py draft.py .verify-work/draft.log
check "and makes no log file" test ! -e .verify-work/draft.log
check "the fixed version runs" says "robins: 5" py fixed.py .verify-work/fixed.log
check "its log names the line" says "line 2 skipped: 'heron; 1'" cat .verify-work/fixed.log
check "keeps the type of the error" says "KeyError: 'heron'" cat .verify-work/fixed.log
check "shows the debug details of the library" says "quiet_reader: read 4 lines" cat .verify-work/fixed.log
check "tells the truth at the end" says "import finished, 2 lines skipped" cat .verify-work/fixed.log
check "and holds no token" silent_about "tok-" cat .verify-work/fixed.log
printf 'robin; -5\nrobin; 2\n' > .verify-work/negative.txt
check "a negative count does not lower the total" says "robins: 2" py fixed.py .verify-work/negative.log .verify-work/negative.txt
check "and is logged as skipped" says "import finished, 1 lines skipped" cat .verify-work/negative.log
printf 'robin; 3\nKr\xe4he; 1\n' > .verify-work/old.txt
check "a file that is not UTF-8 stops the import" fails py fixed.py .verify-work/old.log .verify-work/old.txt
check "and the log says so" says "ERROR   bird_import: import stopped" cat .verify-work/old.log
check "with the reason" says "UnicodeDecodeError" cat .verify-work/old.log
check "an f-string is built for nothing, an argument is not" says "after an f-string: 1
after an argument: 1
the program goes on" py lazy.py
check "a line break forges an entry in plain text" says "
INFO import finished, 0 lines skipped" py structured.py
check "but not in JSON" says 'heron\nINFO import' py structured.py
check "a warning inside a module is hidden" silent_about "names.py" py uses_old.py
check "-W always shows it" says "names.py:10: DeprecationWarning" py -W always uses_old.py
for rule in BLE001 G004 LOG015 TRY400; do
  check "ruff $rule finds a fault in the draft" says "$rule" uv run ruff check --isolated --select BLE,G,LOG,TRY400 draft.py
done
check "and none in the fixed files" uv run ruff check --isolated --select BLE,G,LOG,TRY400 fixed.py quiet_reader.py
check "the type checker accepts the fixed files" uv run ty check fixed.py quiet_reader.py
check "the exercise repeats lines" says "bird_import: owl: 1
bird_import: owl: 1
bird_import: owl: 1" py broken.py
sed 's/^    return logger/    logger.propagate = False\n    return logger/' broken.py > .verify-work/broken.py
check "switching off propagate does not help" says "bird_import: owl: 1
bird_import: owl: 1
bird_import: owl: 1" py .verify-work/broken.py
finish

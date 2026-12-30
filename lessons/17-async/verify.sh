#!/usr/bin/env bash
# Checks the claims of the chapter. Times are compared loosely, because the machine may be busy.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }

at_least() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a >= b) }' || { echo "$1 is less than $2"; return 1; }; }
below() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a < b) }' || { echo "$1 is not below $2"; return 1; }; }
done_in() { grep -oE 'done in [0-9.]+' <<<"$1" | cut -d' ' -f3; }
seconds_of() { grep "^$2" <<<"$1" | grep -oE '[0-9.]+ s  ' | cut -d' ' -f1; }
silence_of() { grep "^$2" <<<"$1" | grep -oE 'silence [0-9.]+' | cut -d' ' -f2; }
incomplete_log() { [[ $(grep -oE '[0-9]+ lines' <<<"$1" | cut -d' ' -f1) -lt 11 ]]; }
direct_sleep() { printf 'import time\n\n\nasync def f():\n    time.sleep(1)\n' | uv run ruff check --isolated --output-format concise -; }
debug() { PYTHONASYNCIODEBUG=1 uv run python draft.py; }
# The solution of the exercise, applied without touching the file.
solution() {
  python3 - <<'EOF' | uv run python -
text = open("broken.py").read()
start, end = text.index("async def main"), text.index("start = time")
print(text[:start] + '''async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(radio.ask(station)) for station in radio.STATIONS[:8]]
    print(f"{sum(task.result() for task in tasks)} birds")


''' + text[end:])
EOF
}

draft=$(py draft.py)
fixed=$(py fixed.py)
check "the draft is slowed down by its blocking calls" at_least "$(done_in "$draft")" 1.1
check "loses log lines" incomplete_log "$draft"
check "and does not mention station 9" silent_about "station 9" echo "$draft"
check "the fixed version names the missing station" says "179 birds counted
missing: station 9, no answer" echo "$fixed"
check "logs all readings and stays within its limit" says "11 lines logged, at most 4 calls at once" echo "$fixed"

check "one bad station, a silent battery or a second run costs no birds" uv run pytest -q -p no:cacheprovider test_fixed.py
check "+= await loses updates between tasks" says "{'one line': 18, 'two lines': 116}" py shared.py
check "ruff reports a direct time.sleep by default" says "ASYNC251" direct_sleep
check "but not the forgotten task" silent_about "RUF006" uv run ruff check --isolated --output-format concise draft.py
check "a call without await gives a coroutine" says "without await: coroutine
with await:    11" py forgotten.py
check "and a warning" says "coroutine 'ask' was never awaited" py forgotten.py

timing=$(py timing.py)
check "a row of awaits is sequential" at_least "$(seconds_of "$timing" "one after another")" 1.6
check "tasks overlap" below "$(seconds_of "$timing" "together")" 0.8
check "blocking calls add up" at_least "$(seconds_of "$timing" "with a blocking call")" 1.0
check "and silence the loop" at_least "$(silence_of "$timing" "with a blocking call")" 0.7
check "threads keep the loop awake" below "$(silence_of "$timing" "blocking call in threads")" 0.5

groups=$(py groups.py)
check "gather leaves the other task running" says "caught: mill pond does not answer
  north bay finished" echo "$groups"
check "a task group cancels it" says "north bay cancelled, radio switched off
  caught: mill pond does not answer" echo "$groups"
check "a task that nobody holds disappears" says "tasks before: 2
tasks after:  1" py vanished.py

limits=$(py limits.py)
check "finally runs when time is up" says "cleaning up
  TimeoutError" echo "$limits"
check "a bare except swallows the timeout" says "stubborn
  answer: gave up, returning what we have" echo "$limits"
check "a thread outlives its timeout" at_least "$(grep -oE 'ends after [0-9.]+' <<<"$limits" | cut -d' ' -f3)" 1.2
check "async with, async for and a queue work as shown" says "close channel 7
Ana: station 1, 11 birds" py stream.py

check "debug mode reports the blocking step" says "read_station() done" debug
check "ruff finds the forgotten task" says "RUF006" uv run ruff check --isolated --select ASYNC,RUF006,E722 --output-format concise draft.py
check "the type checker accepts the fixed version" uv run ty check fixed.py radio.py
check "and questions the draft" says "no-matching-overload" uv run ty check draft.py
check "the exercise is as slow as described" at_least "$(done_in "$(py broken.py)")" 1.6
answer=$(solution)
check "the solution gives the same number" says "116 birds" echo "$answer"
check "in much less time" below "$(done_in "$answer")" 0.9
finish

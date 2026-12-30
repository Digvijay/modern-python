#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
types() { uv run ty check --output-format concise "$@"; }
lint() { uv run ruff check --no-cache --isolated --output-format concise "$@"; }
run() { uv run python - <<<"$1"; }

check "the draft measures nothing and names the wrapper" says "wrapper took 0.0 s" py draft.py
check "it gives up after one failure" says "gave up: no signal" py draft.py
check "its retry never saw that failure" silent_about "attempt 1 failed" py draft.py
check "on an ordinary function it hides the last failure" says "returned None" run "
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from draft import retry
@retry(times=2)
def fetch(): raise ConnectionError('no signal')
print('returned', fetch())"
check "the type checker accepts the draft" types draft.py
check "ty can report the lost types" says "draft.py:41:1: error[dynamic-function-decorator-return]" types --error dynamic-function-decorator-return draft.py
check "@ runs once, when the def is reached" says "wrapping total
wrapping difference
now the calls
  before" py byhand.py
check "a bare wrapper loses name, parameters and docstring" says "wrapper(*args, **kwargs): None" py names.py
check "functools.wraps keeps them" says "wrens(site: str, limit: int = 5): Count the wrens of one site." py names.py
check "missing brackets give a function as the result" says "<function retry.<locals>.decorator.<locals>.wrapper" run "
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from draft import retry
@retry
def fetch(site): return 3
print(fetch('north bay'))"
check "the lowest decorator is the inner layer" says "[*ROBIN*]" py order.py
check "a wrapper by hand does not time an async function" says "by hand: 0.0 s" py blocks.py
check "a context manager does, since Python 3.15" silent_about "context manager: 0.0 s" py blocks.py
check "ty sees through the typed decorator" says "typed.py:32:14: error[invalid-argument-type]" types typed.py
check "and not through the untyped one" says "Found 1 diagnostic" types typed.py
check "a cache needs hashable arguments" says "TypeError: unhashable type: 'list'" py caching.py
check "a cached method keeps its object, a cached_property does not" says "still in memory: True
still in memory: False" py caching.py
check "a cached async function works once" says "RuntimeError: cannot reuse already awaited coroutine" py caching.py
check "cache stores results and not errors" says "2 runs" run "
from functools import cache
runs = []
@cache
def fails():
    runs.append(1)
    raise ConnectionError
for _ in range(2):
    try: fails()
    except ConnectionError: pass
print(len(runs), 'runs')"
check "ruff finds the cached method by default" says "caching.py:21:5: B019" lint caching.py
check "RET503 has to be switched on" silent_about "RET503" lint draft.py
check "and the retry without a result" says "RET503" lint --select RET503 draft.py
check "no rule reports the plain wrapper around an async function" silent_about "async" lint --preview --select ALL draft.py
check "with a lock, four threads open once" says "guarded: opened 1 times by 4 threads" py state.py
check "without one, more than once" silent_about "unguarded: opened 1 times" py state.py
check "cache does not promise a single run either" silent_about "cached: opened 1 times" py state.py
check "a class decorator and a descriptor" says "{'visit': <class '__main__.Visit'>}
{'robins': 3, 'wrens': 7}
not set yet
ValueError: wrens must not be negative: -7" py classes.py
check "the fixed version tries again and keeps its name" says "{'robin': 3, 'wren': 7}
fetch_counts - Ask the station at one site for its counts." py fixed.py
check "and raises the last failure" says "attempt 2 failed: no signal" py fixed.py
check "its clock runs" silent_about "took 0.0 s" py fixed.py
tries() { run "
import asyncio, contextlib, io, time
with contextlib.redirect_stdout(io.StringIO()):
    from $1 import retry
calls = []
@retry($2)
async def fetch():
    calls.append(time.perf_counter())
    raise $3
try:
    asyncio.run(fetch())
except Exception as error:
    print(type(error).__name__, 'after', len(calls), 'tries')
gaps = [later - earlier for earlier, later in zip(calls, calls[1:])]
print('paused' if gaps and min(gaps) > 0.03 else 'no pause')"; }
check "the draft tries a timeout once" says "TimeoutError after 1 tries" tries draft "times=3" "TimeoutError"
check "the fixed retry repeats it, with pauses" says "TimeoutError after 3 tries
paused" tries fixed "times=3, pause=0.05" "TimeoutError"
check "it does not repeat a programming mistake" says "ValueError after 1 tries" tries fixed "times=3" "ValueError"
check "it refuses zero attempts" says "ValueError: times must be at least 1, not 0" tries fixed "times=0" "ValueError"
check "it passes ty" types fixed.py
check "the exercise is broken as described" says "NORTH BAY, NORTH BAY, robin, wren" py broken.py

mkdir -p .verify-work
sed 's/return \["wren", "robin"\]/return ("wren", "robin")/; s/def birds_of(site):/def birds_of(site: str) -> tuple[str, ...]:/' broken.py >.verify-work/solved.py
check "a tuple makes ty find the change" says "has no attribute \`insert\`" types .verify-work/solved.py
{ cat fixed.py; printf '\n\n@retry()\ndef ordinary() -> int:\n    return 3\n'; } >.verify-work/ordinary.py
check "the typed retry refuses an ordinary function" says "found \`def ordinary() -> int\`" types .verify-work/ordinary.py
rm -rf .verify-work __pycache__
finish

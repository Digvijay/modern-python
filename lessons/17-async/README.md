# 17. Async: many waits, one thread

[Previous: HTTP and validation](../16-http-validation/README.md) | [Course home](../../README.md) | [Next: Threads and processes](../18-threads-processes/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 12, 13 and 16

**After this lesson you can** read `async` and `await` and say what waits for what; run many waits at the same
time and still notice each failure; find the one call that stops everything; set time limits that hold; and say
when async is the wrong tool.

## In plain words

One waiter looks after twelve tables. He takes an order, carries it to the kitchen, and does not stand there
until the food is ready. He goes to the next table. When a bell rings, he fetches the plate and brings it to
whoever ordered it. Twelve tables are served by one person, because eating and cooking take time and carrying a
plate does not.

This works as long as the waiter keeps moving. One evening a guest asks him to help with a crossword. He sits
down and thinks. For ten minutes no order is taken and no plate leaves the kitchen, at any table. Nobody else is
there to do it.

There is a second way to go wrong. A guest asks for a glass of water on the way out. "I will see to it," says the
waiter, and writes nothing down. At closing time he goes home. The water was never brought, and nobody complains,
because nobody was waiting for it any more.

Async Python is this waiter: one thread, many waits. This lesson is about keeping him moving, and about writing
everything down.

## Words you will meet

| Word | Meaning |
|---|---|
| Coroutine | What a call to an `async def` function returns: work that has not started yet |
| `await` | "Do this, and let others run while it waits" |
| Event loop | The scheduler that runs one ready piece of work after another, in one thread |
| Task | A coroutine that the loop runs on its own, beside others |
| Blocking call | A call that waits without telling the loop, such as `time.sleep` |
| Concurrent | Several things are in progress during the same period, even if only one runs at any moment |
| Cancellation | A request to stop, delivered as an exception at the next `await` |
| Semaphore | A counter that lets only so many in at the same time |
| Exception group | One exception that carries several |

## The problem

Twelve counting stations answer over a slow radio link. Each answer takes 0.2 seconds, nearly all of it waiting.
One after another, with a battery check for each, that is close to four seconds.

A rewrite with `asyncio` promises to do all the waiting at once. It runs, and it is faster. But it takes four times
as long as it should, the log file is empty, and a broken station is missing from the report without a word.

## The first draft

The prompt:

> My script asks 12 counting stations for their numbers, one after another. Rewrite it with asyncio so that it is
> fast. Read each battery level too, log every reading, and do not let one broken station stop the others.

The answer, from [draft.py](draft.py):

```python
async def read_station(station):
    """Ask one station for its birds and battery level, and log the reading."""
    birds = await radio.ask(station)
    battery = radio.battery_level(station)
    asyncio.create_task(radio.write_log(f"{station}: {birds} birds, battery {battery}%"))
    return birds


async def main():
    results = await asyncio.gather(*(read_station(station) for station in radio.STATIONS), return_exceptions=True)
    readings = [result for result in results if not isinstance(result, Exception)]
    print(f"{sum(readings)} birds counted")
```

[radio.py](radio.py) stands in for the radio link. It only waits, so you get the same result as we do. At the end
it says what it has seen:

```bash
uv run python lessons/17-async/draft.py
```

```text
179 birds counted
done in 1.3 seconds
radio: 0 lines logged, at most 12 calls at once
```

One question takes 0.2 seconds and all twelve are asked together. Where does the rest of the time go, and where is
the log?

<details>
<summary>What is wrong with it</summary>

1. **`radio.battery_level` blocks.** It is an ordinary function that waits 0.1 seconds. There is no `await`, so
   nothing else runs meanwhile. Eleven stations wait for each other: 1.1 seconds.
2. **The log tasks are started and forgotten.** `create_task` starts the work, and nobody waits for it. When `main`
   ends, `asyncio.run` cancels whatever is left. That was the whole log.
3. **A failure is filtered out.** `return_exceptions=True` puts the exception of station 9 into the list, and the
   next line removes it. "179 birds" is the sum of eleven stations, and the report does not say so.
4. **There is no limit.** With twelve stations that is harmless. With 12,000 all of them would be asked at once.
5. **There is no timeout.** One station that never answers keeps the whole program waiting for ever.

</details>

## How it works

### A coroutine is work that has not started

`async def` makes a function that can wait. Calling it does **not** run it. You get a coroutine, a piece of prepared
work. It runs when you `await` it, or when you hand it to the event loop as a task. [forgotten.py](forgotten.py)
leaves out the `await` once:

```python
async def main() -> None:
    birds = radio.ask("station 1")
    print("without await:", type(birds).__name__)
    del birds
    print("with await:   ", await radio.ask("station 1"))


asyncio.run(main())
```

```bash
uv run python lessons/17-async/forgotten.py 2>/dev/null
uv run python lessons/17-async/forgotten.py 2>&1 | grep Warning
```

```text
without await: coroutine
with await:    11
/workspaces/modern-python/lessons/17-async/forgotten.py:9: RuntimeWarning: coroutine 'ask' was never awaited
RuntimeWarning: Enable tracemalloc to get the object allocation traceback
```

No request was sent, and the program went on. The only trace is a warning on the error output, at the moment the
unused coroutine is thrown away. When a call "does nothing", look for a missing `await` first.

If you know C#: there, calling an async method starts it at once and gives you a running `Task`. In Python nothing
has happened yet. Two calls followed by two `await`s run one after the other here, and at the same time there.

`asyncio.run(main())` starts an event loop, runs `main`, cancels what is left over, and closes the loop. A program
calls it once, at the top.

### One loop, one thing at a time

The event loop is a queue of work that is ready to continue, and one thread that serves it:

![Step 1: tasks that are ready queue up. Step 2: the loop runs one of them. Step 3: at an await that has to wait, the task hands back control and the loop serves others. Step 4: the answer arrives and the task is ready again. A blocking call at step 3 hands nothing back, and all tasks stand still.](images/event-loop.png)

Everything **between** two `await`s runs without interruption. That is a comfort: as long as a stretch of code has no
`await`, no other task can change your data in the middle of it, as threads can (lesson 18). It is also a duty: until
you reach an `await`, nobody else gets a turn. And a task that is not waiting for anything passes through its `await`
without a stop.

An `await` in the middle of a line ends the comfort in the middle of that line. In [shared.py](shared.py), eight tasks
add their birds to a shared total, in two ways:

```python
async def one_line(station: str) -> None:
    totals["one line"] += await radio.ask(station)


async def two_lines(station: str) -> None:
    birds = await radio.ask(station)
    totals["two lines"] += birds
```

```bash
uv run python lessons/17-async/shared.py
```

```text
{'one line': 18, 'two lines': 116}
```

Python reads the old total **first**, then waits, then adds and writes. All eight tasks read 0 before the first answer
came, and the last one to write wins: 18 birds in place of 116. In the second form the reading and the writing stand
together, with no `await` between them. The rule: **do not carry a shared value across an `await`.** If you must, hold an
`asyncio.Lock`. It is better to return the birds and to add them in one place.

### Measured: one after another, together, blocked

[timing.py](timing.py) asks eight stations in four ways. A second task, a heartbeat, wakes every hundredth of a
second and records its longest wait, which is the time during which the loop did not answer:

```bash
uv run python lessons/17-async/timing.py
```

```text
one after another        1.6 s   longest silence 0.0 s
together                 0.2 s   longest silence 0.1 s
with a blocking call     1.0 s   longest silence 0.8 s
blocking call in threads 0.3 s   longest silence 0.0 s
```

**One after another** has `await` in every line and gains nothing. `await` means "wait here". A loop of `await`s is
a sequential program.

**Together** takes as long as the slowest one. Tasks make it concurrent, not `await`.

**With a blocking call** of 0.1 seconds in each task, the total is five times as long, and the loop is deaf for 0.8
seconds. In a script this is only slow. In a web service it means that every user waits, also those who asked for
something else.

**In threads** repairs it. `asyncio.to_thread` runs an ordinary function in a helper thread and gives you something to
await:

```python
battery = await asyncio.to_thread(radio.battery_level, station)
```

Note that the function is passed without brackets. `to_thread(radio.battery_level(station))` would run it on the
spot, blocking, and then hand the **result** to the thread. The threads come from a shared pool of at most
`min(32, cores + 4)`, so on two cores only six such calls run at once, and the others queue.

Which calls block? `time.sleep`, `requests`, `sqlite3`, `input`, reading large files, `subprocess.run`, and any
long computation. The name does not tell you. A call **without `await`** blocks for as long as it takes. An `await` is
no proof of the opposite: an `async def` function can contain such a call, as `read_station` in the draft does. Look
inside, or measure.

### Task groups: nobody gets lost

`asyncio.TaskGroup` starts tasks and does not let the block end before all of them have. If one fails, the others are
cancelled, and the error reaches you. Older code uses `asyncio.gather`. [groups.py](groups.py) runs both, with a
station that fails after 0.1 seconds and one that needs 0.2:

```bash
uv run python lessons/17-async/groups.py
```

```text
gather
  caught: mill pond does not answer
  north bay finished
TaskGroup
  north bay cancelled, radio switched off
  caught: mill pond does not answer
```

Look at the order. After `gather` has raised its error, north bay **is still running**. The program has moved on, and
a task is working in the background that nobody watches. With the group, everything is finished when the block ends,
well or badly.

Two tasks can fail at the same moment, so a group raises an **exception group**, and you catch it with `except*`:

```python
    try:
        await with_group()
    except* ConnectionError as errors:
        print("  caught:", *errors.exceptions)
```

`gather(..., return_exceptions=True)` is acceptable when you then look at every result. The draft looked, and threw the
exceptions away.

But the assignment said that one broken station must not stop the others, and a group stops them. So decide **inside**
the task which failures are normal, and turn those into a result. From [fixed.py](fixed.py):

```python
async def read_battery(station: str) -> str:
    try:
        return f"{await asyncio.to_thread(radio.battery_level, station, timeout=1)}%"
    except OSError:
        return "unknown"


async def try_station(station: str, limit: asyncio.Semaphore) -> int | str:
    """Return the birds, or the reason why there is no number."""
    async with limit:
        try:
            async with asyncio.timeout(2):
                birds = await radio.ask(station)
        except OSError as error:  # ConnectionError and TimeoutError are kinds of OSError
            return str(error) or type(error).__name__
        battery = await read_battery(station)
    await radio.write_log(f"{station}: {birds} birds, battery {battery}")
    return birds
```

```bash
uv run python lessons/17-async/fixed.py
```

```text
179 birds counted
missing: station 9, no answer
done in 1.0 seconds
radio: 11 lines logged, at most 4 calls at once
```

Three decisions are easy to miss:

- **`OSError`, and not only `ConnectionError`.** "No route to host" is a plain `OSError`. Our first version did not catch
  it, and one station ended the whole program. A `TypeError` in our own code is still not caught. It cancels the group and
  shows itself, as it should.
- **The birds do not depend on the battery.** If only the battery is silent, the log says "unknown" and the count stays.
- **The log is written outside the `try`.** Inside, a broken log would have been reported as a silent station.

### Not all at once

The fixed version takes 1.0 seconds although nothing blocks the loop. That is on purpose. `asyncio.Semaphore(4)`
lets four tasks into the `async with` block, and the others wait at the door. Three rounds of 0.3 seconds, and the
last lines of the log, make about 1.0.

The limit has a gap that opens with threads. A timeout around `to_thread` would let the task leave the block while its
thread is still working, and the next task would come in. A reviewer measured eleven calls in progress behind a limit of
four. So the timeout surrounds only the question, and the battery call brings a timeout of its own, `timeout=1`. Then the
thread has ended before the place is given to somebody else.

Create the semaphore inside `main`. Ours was a global variable at first, and a second `asyncio.run` in the same
program failed: once a semaphore has made somebody wait, it belongs to that event loop. Tests find this quickly,
because each test usually has a loop of its own.

Twelve calls at once would be harmless. Twelve hundred would not: servers refuse them, you run out of connections, and
the service you depend on slows down for everybody. Async makes it easy to send ten thousand requests in a second, so
put a limit on it from the beginning.

### A task that vanishes

The draft's log was lost because the program ended. A forgotten task can also disappear while the program runs. The
loop keeps only a **weak** reference to a task: it does not keep it alive. If nobody else does, Python's memory clean-up
may collect it. [vanished.py](vanished.py) starts a listener without keeping the task, and then runs the clean-up, which
Python otherwise does by itself from time to time:

```bash
uv run python lessons/17-async/vanished.py 2>/dev/null
uv run python lessons/17-async/vanished.py 2>&1 | grep destroyed
```

```text
listening
tasks before: 2
tasks after:  1
Task was destroyed but it is pending!
```

"report received" will never be printed. Most tasks survive, because something in the loop refers to them, a timer or
an open connection. That is why this fault passes every test and appears once a month. Hold on to your tasks. A
`TaskGroup` does it for you. For background work that outlives a function, keep them in a set and remove each one when
it is done: `tasks.add(task)`, then `task.add_done_callback(tasks.discard)`.

### Time limits, and code that ignores them

`asyncio.timeout(0.2)` limits the **whole** block, however many steps it has. That is the total limit that lesson 16
needed. When the time is over, the loop raises `CancelledError` inside the task, at the `await` where it waits.
`finally` blocks and context managers run, and the block ends with a `TimeoutError`. [limits.py](limits.py) gives
three functions 0.2 seconds each. Each needs one second:

```python
async def stubborn() -> str:
    try:
        await asyncio.sleep(1)
        return "finished"
    except:
        return "gave up, returning what we have"


async def in_thread() -> str:
    await asyncio.to_thread(time.sleep, 1)
    return "finished"
```

```bash
uv run python lessons/17-async/limits.py
```

```text
polite
  cleaning up
  TimeoutError
  after 0.2 s
stubborn
  answer: gave up, returning what we have
  after 0.2 s
in_thread
  TimeoutError
  after 0.2 s
the program ends after 1.4 s
```

**`polite`** cleans up in `finally` and lets the cancellation through. That is all a function has to do.

**`stubborn`** has a bare `except:`. It swallowed the cancellation, so the caller never learned that time had run out.
In a loop with a retry, such code cannot be stopped at all. `CancelledError` is deliberately not an `Exception`, so
`except Exception` is safe here, and `except:` and `except BaseException` are not. If you must catch it to clean up,
end with `raise`.

**`in_thread`** is the surprise. The timeout came after 0.2 seconds, as promised. But a thread cannot be interrupted
from outside. It went on sleeping, and the program could not end before it had finished: 0.2 and 0.2 and 1.0 make 1.4.
A timeout around `to_thread` stops the **waiting**, not the work. Give the blocking function a timeout of its own.

Python 3.15 also has `group.cancel()`, which ends a task group early and without an error, for example when the first
good answer is enough.

### `async with`, `async for`, and queues

Three more forms appear in real code. [stream.py](stream.py) shows them together:

```python
@asynccontextmanager
async def channel(name: str) -> AsyncGenerator[str]:
    print("open", name)
    try:
        yield name
    finally:
        await asyncio.sleep(0.01)  # closing waits as well
        print("close", name)


async def reports(stations: list[str]) -> AsyncGenerator[tuple[str, int]]:
    for station in stations:
        yield station, await radio.ask(station)
```

`async with` is a `with` whose opening and closing may wait, as for a connection. `async for` is a loop whose **next
item** may take a while. It does not make anything concurrent: it asks for one item, waits, and runs the body.

For a stream of work, use a **queue** and a fixed number of workers. With `maxsize=2`, `put` waits while the queue is
full, so a fast producer cannot fill your memory. `shutdown()` tells the workers that no more will come:

```bash
uv run python lessons/17-async/stream.py
```

```text
open channel 7
  station 1 11
  station 2 12
close channel 7
Ana: station 1, 11 birds
Ben: station 2, 12 birds
Ana: station 3, 13 birds
Ben: station 4, 14 birds
```

### When async is the wrong tool

- **The program computes.** An event loop has one thread. Arithmetic in it is a blocking call (lesson 18).
- **There is one thing to wait for.** A script that sends one request gains nothing.
- **Your library blocks.** If everything goes through `to_thread`, use a thread pool and ordinary functions.
- **A dozen waits, once a day.** Threads do that with less new vocabulary.

Async pays off with hundreds of waits at the same time, in servers and crawlers, and where you need cancellation. It
also spreads: a function that awaits must be `async`, and so must its callers. Decide at the start, not in the middle.

## Let the tools find it

Python has a debug mode for the loop. It reports every step that takes longer than 0.1 seconds, which finds blocking
calls wherever they hide:

```bash
PYTHONASYNCIODEBUG=1 uv run python lessons/17-async/draft.py 2>&1 | grep -oE '^Executing <Task [a-z]+|read_station\(\)|took [0-9.]+ seconds' | tail -3
```

```text
Executing <Task finished
read_station()
took 0.104 seconds
```

Ruff knows the forgotten task, and has a family of rules called `ASYNC`:

```bash
uv run ruff check --isolated --select ASYNC,RUF006,E722 --output-format concise lessons/17-async/draft.py
```

```text
lessons/17-async/draft.py:15:5: RUF006 Store a reference to the return value of `asyncio.create_task`
Found 1 error.
```

`RUF006` is not among the default rules of Ruff 0.17, so you have to select it. `ASYNC251` is, and it reports a
`time.sleep` written directly in an `async def`. In the draft the `sleep` stands in another function, in another file, and
Ruff does not follow it there. Only running the program shows it. The type checker adds something: `ty`
refuses `sum(readings)`, because `gather` may also return a `CancelledError`, which the filter `isinstance(result,
Exception)` lets through.

Failures are the part that nobody tries by hand. [test_fixed.py](test_fixed.py) replaces the radio with one that has no route
to a station, one that never answers, and one with silent batteries:

```bash
uv run pytest -q -p no:cacheprovider lessons/17-async/test_fixed.py
```

```text
....                                                                     [100%]
4 passed in 8.80s
```

## Design guidance

- **Start tasks only in a `TaskGroup`.** Then none is lost, and none outlives its purpose.
- **Decide inside the task which failures are normal,** and return them as results. Let the rest escape.
- **Limit the number** of things in progress, and the **time** of each.
- **Put blocking calls into `to_thread`,** with a timeout of their own.
- **Clean up in `finally` or `async with`,** never in a bare `except:`.
- **Keep calculation out of async functions.** Plain functions are easier to test and to move elsewhere.

## Reviewing AI-written async code

1. Is there anything concurrent at all, or only a row of `await`s?
2. Go through each line without `await` in an `async def`. Can it wait or compute for long?
3. For each `create_task`: who keeps it, who waits for it, who sees its exception?
4. What happens to the exceptions from `gather(..., return_exceptions=True)`? Is the number of failures reported?
5. How many calls can be open at once with 10,000 inputs?
6. Is there an `except:` or `except BaseException` that could swallow a cancellation?
7. Is there a line that reads something shared, awaits, and then writes, such as `total += await ...`?

A follow-up prompt: *"Run a heartbeat task beside this code that wakes every 10 milliseconds, and write a test that fails
if it is ever delayed by more than 50."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| `coroutine ... was never awaited`, nothing happens | A missing `await` | Await it, or start it in a group |
| Async code as slow as before | `await` in a loop | A `TaskGroup`, and results after the block |
| Everything freezes for a moment | A blocking call in an async function | `asyncio.to_thread`, or an async library |
| A total is far too small | `total += await ...` in several tasks | Await first, then add |
| Work is sometimes missing at the end | A forgotten task was cancelled | Wait for it |
| `Task was destroyed but it is pending!` | Nobody held the task | A group, or a set |
| `Task exception was never retrieved` | A task failed and nobody asked | A group |
| A timeout has no effect | A bare `except:` swallows the cancellation | `except Exception`, clean up in `finally` |
| `asyncio.run() cannot be called from a running event loop` | `run` inside async code, or in a notebook | `await main()` |

## Break it, then fix it

[broken.py](broken.py) uses a `TaskGroup` and `create_task`, exactly as recommended:

```python
async def main():
    readings = []
    async with asyncio.TaskGroup() as group:
        for station in radio.STATIONS[:8]:
            readings.append(await group.create_task(radio.ask(station)))
    print(f"{sum(readings)} birds")
```

```bash
uv run python lessons/17-async/broken.py
```

```text
116 birds
done in 1.6 seconds
```

The result is right, and eight questions take eight times as long as one. An assistant suggests installing a faster
event loop. Why would that not help? Repair it.

<details>
<summary>Hint</summary>

How many tasks exist at the moment when the first station answers?

</details>

<details>
<summary>Solution</summary>

One. The loop starts a task and waits for it before it starts the next. A faster event loop would shorten the time
between the waits, and there is nothing to shorten: the time is the waiting itself. Start them all first, and read the
results after the block:

```python
async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(radio.ask(station)) for station in radio.STATIONS[:8]]
    print(f"{sum(task.result() for task in tasks)} birds")
```

This takes 0.2 seconds. After the block, every task has finished, so `result()` never waits.

</details>

## The story so far

All twelve stations are asked in good time, four at once. The log is complete, and the report names the station that
did not answer. After the count, somebody wants to simulate how many birds were missed. That is arithmetic, without a
single wait, and the waiter cannot help. Lesson 18 opens more kitchens.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Async instead of threads | Thousands of waits, clear points where tasks change | New vocabulary; every caller becomes async |
| `TaskGroup` | No task is lost | One failure stops all, unless you decide otherwise |
| `to_thread` | Old libraries can stay | A thread that no timeout can stop |
| A semaphore | You remain a polite client | A longer total time |
| Debug mode | Finds blocking calls | Slower; for development only |

## Check yourself

**1. What does this do? `radio.write_log("start")` on a line of its own in an `async def`.**

<details>
<summary>Answer</summary>

Nothing, except for a warning. It creates a coroutine and throws it away. It needs an `await`.

</details>

**2. Ten tasks each wait 1 second with `await asyncio.sleep(1)`. Ten others each run `time.sleep(1)`. How long does each
group take?**

<details>
<summary>Answer</summary>

About 1 second for the first and about 10 for the second. `time.sleep` holds the only thread, so the tasks run one after
another.

</details>

**3. Why is `except Exception` safe around an `await`, and `except:` not?**

<details>
<summary>Answer</summary>

Cancellation arrives as `CancelledError`, which is not an `Exception`. A bare `except:` catches it too, and then a
timeout or a stopping task group has no effect.

</details>

**4. `asyncio.timeout(1)` surrounds `await asyncio.to_thread(download)`. After one second you get a `TimeoutError`. Has the
download stopped?**

<details>
<summary>Answer</summary>

No. The thread continues, and it still delays the end of the program. Only a timeout inside `download` ends it.

</details>

**5. A colleague says that async code runs in parallel on several cores. Correct?**

<details>
<summary>Answer</summary>

No. Everything runs in one thread, one piece at a time. What overlaps is the waiting.

</details>

**6. Eight tasks run `count["birds"] += await ask(station)`. There is only one thread. Can birds get lost?**

<details>
<summary>Answer</summary>

Yes. Python reads the old value before the `await`, and other tasks change it during the wait. Write
`birds = await ask(station)` first, and add in the next line.

</details>

## Key points

- Calling an `async def` function does nothing yet. `await` runs it, a task runs it beside others.
- `await` alone is sequential. Tasks make waits overlap.
- One call without `await` that takes long stops everybody.
- Between two `await`s your data is safe. Across an `await` it is not.
- Start tasks in a `TaskGroup`, so that each one is awaited and each error is seen.
- Cancellation is an exception. Let it pass, and clean up in `finally`.

## Read more

- [Coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html)
- [Developing with asyncio: debug mode and common mistakes](https://docs.python.org/3/library/asyncio-dev.html)
- [asyncio queues](https://docs.python.org/3/library/asyncio-queue.html)
- [Ruff's async rules](https://docs.astral.sh/ruff/rules/#flake8-async-async)

To check everything in this lesson automatically: `bash lessons/17-async/verify.sh`

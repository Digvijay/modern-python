# 18. Threads and processes: who waits, who computes, who shares

[Previous: Async](../17-async/README.md) | [Course home](../../README.md) | [Next: SQLite](../19-sqlite/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 13 and 17

**After this lesson you can** decide from a measurement whether threads, interpreters or processes help; explain
what the GIL protects and what it does not; find the lost update in a line that looks harmless; and compare
normal Python with the free-threaded build on your own code.

## In plain words

A cook is alone in a kitchen and cannot keep up. You hire three more. Does dinner come four times as fast?

It depends on what takes the time. If the cook mostly waits for the oven, four cooks can look after four ovens.
If the time goes into chopping, and the kitchen has one knife, three people stand and watch while one chops. They
also get in each other's way. All four use the same salt and the same notepad, and two of them may write on the
same line of the pad at the same time.

You could buy more knives. Or you could open four food trucks. Each truck has its own knife, its own salt and
its own notepad, so nobody waits and nobody writes over anybody. But a truck costs more than a cook. It takes
time to open in the morning, and an onion that is needed in another truck has to be packed and carried there.

Python offers one kitchen, food trucks, and something in between. This lesson measures all of them, and looks
at what happens to the notepad.

## Words you will meet

| Word | Meaning |
|---|---|
| Thread | A line of work inside a program. All threads see the same data |
| Process | A running program with memory of its own |
| GIL | Global interpreter lock: only the thread that holds it can run Python code |
| Subinterpreter | A second Python inside the same process, with its own data and its own GIL |
| Free-threaded build | A CPython without the GIL, installed as a separate version |
| Race | The result depends on which thread happens to be first |
| Lost update | Two threads read the same old value, and the second one overwrites the first |
| Lock | An object that only one thread can hold at a time |
| Executor, pool | A set of workers that take jobs from you |
| Pickle | Python's way to turn an object into bytes, used to send it to another process |
| Start method | How a new process begins: `forkserver`, `spawn` or `fork` |

## The problem

After the count, a script estimates how many birds nobody saw. It simulates the day thousands of times for each
of 16 sites. That is pure arithmetic, and it takes a few seconds. You ask for "parallel, with threads".

The new version is slower. It also reports 47 missed birds where the old one reported 288, and the next run
says 46. One site has no data at all, and the new version does not mention it any more.

## The first draft

The script as it was, [plain.py](plain.py), and the simulation, [work.py](work.py), are a loop and a function.
Run the loop first:

```bash
uv run python lessons/18-threads-processes/plain.py
```

```text
skipped: site 16 has no count
288 birds missed at 15 sites
done in 3.2 seconds in a plain loop
```

The prompt:

> My script simulates 16 sites one after another, and that takes too long. Make it run in parallel with
> threads, and print the total number of missed birds at the end.

The answer, from [draft.py](draft.py):

```python
totals = {"birds": 0, "sites": 0}


def process_site(site):
    """Simulate one site and add the result to the totals."""
    totals["birds"] += missed_birds(site)
    totals["sites"] += 1


start = time.perf_counter()
with ThreadPoolExecutor(max_workers=8) as pool:
    pool.map(process_site, SITES)
```

```bash
uv run python lessons/18-threads-processes/draft.py
```

```text
47 birds missed at 15 sites
done in 4.9 seconds with 8 threads
```

Three things went wrong. Find them, and note which one you could have seen without knowing the right answer.

<details>
<summary>What is wrong with it</summary>

1. **Threads do not make computing faster here.** Only one thread can run Python code at a time. The others wait
   for their turn, and the changing of turns costs a little too.
2. **`totals["birds"] += missed_birds(site)` loses updates.** Python reads the old total **first**, then runs the
   long simulation, then writes. By then, other threads have written, and their birds are overwritten.
3. **`pool.map` hides the error.** The simulation raises `ValueError` for site 16. `map` hands exceptions over
   when you read its results, and the draft never reads them.

`totals["sites"] += 1` is a smaller risk of the same kind. It gave the right number here, and the free-threaded
build at the end of this chapter shows why you should not rely on it.

</details>

## How it works

### Waiting or computing: measure it

Every slow program does one of two things. It **waits**: for a network, a disk, a database. Or it **computes**,
and keeps a processor core busy. The tool depends on which one it is, and guessing goes wrong often enough to
make a measurement worthwhile. [compare.py](compare.py) has one job of each kind:

```python
def wait(job: int) -> int:
    time.sleep(0.25)
    return job


def compute(job: int) -> int:
    x, hits = job + 1, 0
    for _ in range(1_500_000):
        x = (x * 1_103_515_245 + 12_345) % 2_147_483_648
        if x % 7 == 0:
            hits += 1
    return hits
```

It runs each eight times in a plain loop, then with four workers of each type. The numbers say how many times
faster than the loop:

```bash
uv run python lessons/18-threads-processes/compare.py
```

```text
Python 3.15.2 with the GIL. The computing job in a plain loop: 3.7 s
4 workers      waiting  computing
Thread          4.0 x      0.8 x
Interpreter     2.2 x      3.0 x
Process         3.3 x      2.8 x
```

Four threads wait four times as fast. The same four threads compute **no faster** than a loop. Interpreters and
processes do compute faster, and pay for being started: that is why they reach only 2.2 and 3.3 in a waiting job
that lasts half a second. The machine was busy. In repeated runs, threads computed at 0.7 to 1.2 times the speed of
the loop, and the other two at 1.8 to 3.7 times.

### What the GIL is, exactly

CPython, the usual Python, has a **global interpreter lock**. A thread must hold it to run Python code. So
however many cores you have, one thread computes and the others stand in line. Three details matter:

- **A thread that waits lets go of it.** During `time.sleep`, a network read or a database call, other threads
  run. That is why threads are fine for waiting. Some C code lets go as well, for example when it hashes or
  compresses a large block of data.
- **A thread that computes is asked to let go** after 5 milliseconds (`sys.getswitchinterval()`), if somebody
  else is waiting. You do not decide when that happens.
- **It protects Python's own structures, not yours.** A list will not be damaged by two threads. Your total can
  still be wrong.

![Threads: one process, one GIL and one set of data for all. They compute one at a time. Interpreters: one process, a GIL and data for each. Processes: a GIL, data and memory for each. The last two compute at the same time and exchange copies.](images/kitchens.png)

### The line that forgets 241 birds

Why was the draft so wrong? You may have read that `+=` is not safe between threads, because it reads, adds and
writes. Usually that is described as bad luck: two threads must meet in a tiny gap. The draft lost most of its
birds in **every** run. That is not bad luck. [order.py](order.py) lets five threads add 10 each, in two
ways:

```python
def add(birds):
    totals["birds"] += slow_answer(birds)


def add_later(birds):
    answer = slow_answer(birds)
    totals["birds"] += answer
```

```bash
uv run python lessons/18-threads-processes/order.py
```

```text
five threads add 10 each
  add:       10
  add_later: 50
the steps of add:
   BINARY_OP []
   CALL 
   BINARY_OP +=
   STORE_SUBSCR 
```

The steps come from `dis`, which shows what Python really executes. `BINARY_OP []` reads the old total. **Then**
comes the `CALL`, which takes 0.1 seconds. The gap between reading and writing is not tiny. It is as long as the
whole work.

![Step 1: thread A reads the total 0. Step 2: thread B reads 0. Step 3: both simulate for a long time. Step 4: A writes 0 plus 9. Step 5: B writes 0 plus 11. Step 6: the 9 birds are gone.](images/lost-update.png)

The same trap exists in other languages, C# among them: `total += Slow()` reads `total` first there too.

### "It worked when I tested it"

`add_later` gave the right answer. Is it safe, then? [race.py](race.py) looks closer. Eight threads each count
200,000 times, with three ways to add one bird:

```python
def add_a_number(counter):
    counter["birds"] += 1


def add_a_text(counter):
    counter["birds"] += int("1")
```

The third is like the second, with a lock around it. Each runs three times:

```bash
uv run python lessons/18-threads-processes/race.py
```

```text
GIL: True | expected: 1600000
add_a_number       1600000   1600000   1600000
add_a_text          663552    828819    848233
add_with_a_lock    1600000   1600000   1600000
```

`+= 1` never lost a bird, in more than 20 million additions over all our runs. `+= int("1")` lost half of them. The
difference is where CPython 3.15 lets another thread in: at a function call or at the end of a loop round, but not
in the middle of a plain `+= 1`. That is a detail of this version. No document promises it, and another build
behaves differently, as you will see. A test that passes here proves nothing about the code.

The rule is simple, and does not depend on such details: **data that several threads change needs a lock.**

```python
lock = threading.Lock()


def add_with_a_lock(counter):
    with lock:
        counter["birds"] += int("1")
```

`with lock:` waits until the lock is free, takes it, and gives it back even after an exception (lesson 13). Hold
it as briefly as possible. If the simulation ran inside, only one thread would simulate at a time.

### Better than a lock: do not share

A lock must be remembered at every place that touches the data. It is easier to have one owner. The repaired
script, [fixed.py](fixed.py), has no shared total. Workers **return** their result, and the main program adds:

```python
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(missed_birds, site) for site in SITES]
        for job in as_completed(jobs):
            try:
                birds += job.result()
                sites += 1
            except ValueError as error:
                print("skipped:", error)
```

```bash
uv run python lessons/18-threads-processes/fixed.py
```

```text
skipped: site 16 has no count
288 birds missed at 15 sites
done in 2.1 seconds with 4 processes
```

`submit` gives you a **future**, a receipt for a result that comes later. `job.result()` returns the value or
raises the worker's exception, here, where you can handle it. `pool.map` is shorter when no job is expected to
fail, but wrap it in `list(...)` or loop over it. A `map` that nobody reads is silent about everything.

For work that never ends, threads can pass messages. [desk.py](desk.py) has three volunteers who `put` reports
into a `queue.Queue`, and one thread that takes them out and is the only one to touch the totals.
`queue.shutdown()`, new in Python 3.13, tells everybody that no more will come:

```bash
uv run python lessons/18-threads-processes/desk.py
```

```text
{'mill pond': 12, 'north bay': 12, 'old quarry': 12}
```

### Processes: strong walls, and a border

A process has its own memory, so nothing is shared by accident. Everything that crosses over is **pickled**,
sent, and rebuilt as a copy. That has consequences, and [starts.py](starts.py) shows two of them. It sets a
module variable to 5 inside `if __name__ == "__main__":`, and asks a worker process what it sees:

```python
settings = {"minimum": 1}


def minimum_in_worker(_) -> int:
    return settings["minimum"]
```

```bash
uv run python lessons/18-threads-processes/starts.py
```

```text
default here: forkserver
forkserver the worker sees minimum = 1
fork       the worker sees minimum = 5
spawn      the worker sees minimum = 1
a lambda: PicklingError
```

**The start method** decides what a new process knows. The program tries all that your system has; Windows has only
`spawn`. `fork` copies the running program, with its changed
variables. It was the default on Linux until Python 3.13. Since 3.14 the default is `forkserver`: a clean helper
process is copied, and your file is imported there again. Windows and macOS use `spawn`, which starts from
nothing. Copying a program that already has threads could leave a lock closed for ever, which is why the default
changed. Older code that relied on inherited variables still runs, without an error, and quietly works with
the value from the top of the file. Pass such values as arguments.

**Pickling** sends a function as its name: "`missed_birds` from the module `work`". A lambda has no name that the
other side could look up. Locks, open files and database connections cannot travel either. Pass a path, and open
the file in the worker.

### `if __name__ == "__main__":` once more

Your file is imported again in each worker. If it starts a pool at the top level, the worker tries to do so too.
[unguarded.py](unguarded.py) does that:

```bash
uv run python lessons/18-threads-processes/unguarded.py 2>&1 | grep -A 2 '^RuntimeError' | head -3
```

```text
RuntimeError: 
        An attempt has been made to start a new process before the
        current process has finished its bootstrapping phase.
```

Put everything that starts the program into a function `main()`, and call it behind the guard. The draft has no
guard. If you only replace `ThreadPoolExecutor` with `ProcessPoolExecutor` in it, you get this error. And with
the guard added you would get a total of 0, because each process would add to its own `totals`.

### Small jobs travel in bundles

Handing a job to another process costs time: pickle, send, wake up, send back. For a job of seconds that is nothing. For a
small job it can be more than the work. `ProcessPoolExecutor.map` sends jobs one at a time unless you say otherwise, and
`chunksize` says otherwise. [chunks.py](chunks.py) runs jobs of two sizes with four workers that are already started:

```bash
uv run python lessons/18-threads-processes/chunks.py
```

```text
3000 jobs of 0.53 milliseconds
  processes, one job at a time    2.5 x
  processes, chunksize=100        3.6 x
  interpreters, one job at a time 2.5 x
6000 jobs of 0.05 milliseconds
  processes, one job at a time    0.2 x
  processes, chunksize=100        3.4 x
  interpreters, one job at a time 0.5 x
```

With half a millisecond of work, single jobs already lose part of the gain. In eleven runs, on a machine that was sometimes
busy, they reached 0.9 to 2.9 times the speed of the loop, and bundles 2.2 to 4.1. With a twentieth of a millisecond the
bundles decide everything: one at a time, four processes are five times **slower** than a plain loop.

A bundle can also be too large. With 200 jobs of 8 milliseconds, `chunksize=100` makes two bundles, and two of the four
workers have nothing to do: 1.2 times against 3.0. Several bundles for each worker is a good start. A thread pool ignores the
setting, and so does an interpreter pool.

### Interpreters: several Pythons in one process

Since Python 3.14 the standard library has `concurrent.interpreters`, and `InterpreterPoolExecutor` with the same
methods as the other two pools. A subinterpreter has its own modules, its own variables and its own GIL, but no
process of its own. [separate.py](separate.py) calls the same function here and there:

```bash
uv run python lessons/18-threads-processes/separate.py
```

```text
same process: True
seen here:  ['robin']
seen there: ['wren']
through a queue: 45
```

One process, two lists named `seen`. Simple values travel cheaply, others are pickled, and there is a queue
between interpreters. Compared with processes, a pool of four took **longer** to start (0.2 to 1.4 seconds against
0.1 to 0.2) but was quicker at handing over very small single jobs, as the last line of the previous table shows. Processes with
a good `chunksize` were faster still. A package written in C has to support interpreters, and not all do yet. Try yours before
you plan with them.

### Python without the GIL

There is also a build of CPython without a GIL. It is officially supported since 3.14 and remains a separate
download. You can try it beside your normal one. We install both builds of the same version from the same source,
because comparing two different makers would measure the makers. `--no-bin` keeps them out of your `PATH`:

```bash
uv python install --no-bin --install-dir ~/.cache/lesson18 3.15.3 3.15.3+freethreaded 2>/dev/null
normal=$(ls ~/.cache/lesson18/cpython-3.15.3-*/bin/python)
free=$(ls ~/.cache/lesson18/cpython-3.15.3+freethreaded-*/bin/python)
$free -VV
$free lessons/18-threads-processes/compare.py
```

```text
Python 3.15.3 free-threading build (main, Dec 15 2026, 20:43:21) [Clang 23.1.3 ]
Python 3.15.3 without the GIL. The computing job in a plain loop: 2.7 s
4 workers      waiting  computing
Thread          4.0 x      3.1 x
Interpreter     2.3 x      2.8 x
Process         3.0 x      2.0 x
```

The threads that had been slower than a loop are now three times as fast, without a change to the code. So does
that repair the draft?

```bash
$free lessons/18-threads-processes/draft.py
$free lessons/18-threads-processes/race.py
```

```text
42 birds missed at 15 sites
done in 1.4 seconds with 8 threads
GIL: False | expected: 1600000
add_a_number        389743    375689    408973
add_a_text          334156    364959    365483
add_with_a_lock    1600000   1600000   1600000
```

It is faster and exactly as wrong. And `+= 1`, which had never failed, now loses three quarters of its birds.
Code that was "safe because of the GIL" was never safe. It was lucky, and the luck ends here.

What does one thread pay? [single.py](single.py) measures two jobs, one with numbers and one with lists and
dictionaries. Run it for both builds, and repeat it:

```bash
for round in 1 2 3; do $normal lessons/18-threads-processes/single.py; $free lessons/18-threads-processes/single.py; done
rm -rf ~/.cache/lesson18
```

```text
with the GIL     numbers 0.171 s  objects 0.059 s
without the GIL  numbers 0.183 s  objects 0.064 s
with the GIL     numbers 0.206 s  objects 0.055 s
without the GIL  numbers 0.351 s  objects 0.125 s
with the GIL     numbers 0.148 s  objects 0.060 s
without the GIL  numbers 0.168 s  objects 0.061 s
```

Our machine was busy, and the second pair shows it. Over sixteen repeats, the best runs were 0.119 against 0.120 seconds
for numbers, and 0.044 against 0.047 for objects: between nothing and 7 per cent. The
[documentation](https://docs.python.org/3/howto/free-threading-python.html) reports an average cost of 1 to 8 per
cent, depending on the processor. The build also needs more memory. A package written in C that does not
declare support switches the GIL on again, with a warning, so ask `sys._is_gil_enabled()` when a speed-up fails
to appear.

### Choosing

| The work | Use | Because |
|---|---|---|
| Waits, and your libraries have async versions | `asyncio` (lesson 17) | Thousands of waits in one thread |
| Waits, with ordinary libraries | Threads | No rewrite, and the GIL is free while they wait |
| Computes, in independent jobs | Processes, with `chunksize` for small ones | Works everywhere, and a crash stays in its process |
| Computes, in small jobs that cannot be bundled | Interpreters | Handing over one job costs less, if your packages allow it |
| Computes on large shared data | Free-threaded build | No copies, but every shared change needs a lock |
| Is slow for another reason | None of them | Measure first (lesson 23). A better algorithm beats four cores |

## Let the tools find it

```bash
uv run ruff check --isolated --select B,S,F,PLW,RUF,PERF --output-format concise lessons/18-threads-processes/draft.py
```

```text
All checks passed!
```

`ty` and `mypy` accept the draft as well. They look at types, and every type here is right. What does find it is a comparison: run the job with one worker and with eight, and require the same
result. That test needs no knowledge of threads, and the draft fails it at once. For a counter, use many rounds.
If you can, run the same tests on the free-threaded build in your build pipeline: it makes rare races common.

## Design guidance

- **Measure first.** Is it waiting or computing? If the CPU sits at 100 per cent of one core, it computes.
- **Return results instead of writing to shared variables.** Then there is nothing to lock.
- **If you must share, name the lock next to the data,** and touch both only in one small class or function.
- **Read every result.** Exceptions live in futures until somebody asks.
- **Send small things to processes:** a path, an identifier, a range. Not a loaded table.
- **Give a worker a real piece of work.** Bundle jobs of a few milliseconds or less with `chunksize`.

## Reviewing AI-written parallel code

1. Does the work wait or compute? Does the chosen tool fit? Ask for the time of the plain loop.
2. Which variables are changed by more than one thread? Search for `+=`, `global`, `nonlocal` and `self.`.
3. Is there a lock, and is it **one** lock? A lock made inside the function protects nothing.
4. Who reads the results of `map` and `submit`? What happens if job 16 fails?
5. With processes: is there a `__main__` guard, and does any worker rely on a variable set in the main program?

A follow-up prompt: *"Write a test that runs this with 1 worker and with 8 workers, five times each, and requires
identical results, including the list of failed jobs."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Threads are no faster, or slower | Computing under the GIL | Processes, interpreters, or a free-threaded build |
| Totals differ from run to run | Read, work, write without a lock | Return values, or a lock around the change |
| Processes are slower than a loop | Many small jobs, sent one by one | `chunksize` |
| A total of 0 with processes | Each process changed its own copy | Return values |
| A failed job is not mentioned | Nobody read the future or the `map` | `result()` inside `try` |
| `PicklingError`, `cannot pickle` | A lambda, lock or open file was sent | A function at module level; send a path |
| Workers see an old setting | `forkserver` imports your file afresh | Pass the setting as an argument |
| `bootstrapping phase` | No `__main__` guard | `main()` behind the guard |

## Break it, then fix it

[broken.py](broken.py) lets three teams take ring numbers from the same roll. Thirty birds get a ring:

```bash
uv run python lessons/18-threads-processes/broken.py
```

```text
rings issued: 30
different numbers: 10
```

You may see 10, 11 or 12. An assistant adds this line at the start of `take_ring`, and indents the rest:
`with threading.Lock():`. The number does not improve. Explain why, and repair the program.

<details>
<summary>Hint</summary>

How many locks exist when three teams are inside `take_ring`? How many may there be?

</details>

<details>
<summary>Solution</summary>

`threading.Lock()` makes a **new** lock on every call. Each team holds a lock of its own, which nobody else ever
asks for. All of them must ask for the same one:

```python
number_lock = threading.Lock()


def take_ring():
    global next_number
    with number_lock:
        number = next_number
        next_number = number + 1
    time.sleep(0.001)  # write the number into the team's logbook
    issued.append(number)
```

The slow part moved outside. With the logbook inside the lock, the result would be right too, but the teams
would wait for each other's handwriting. The number belongs to the team as soon as `next_number` has moved on.

</details>

## The story so far

The estimate uses four cores, reports 288 birds every time, and names the site without data. Results come back
to one place, and that place adds them up. They still vanish when the program ends. Lesson 19 writes them down.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Threads | Cheap to start, share everything | One computes at a time; every shared change is a risk |
| Processes | All cores, strong separation | Start-up time, memory, copies of all data |
| Interpreters | All cores in one process | Young; packages in C must support them |
| Free-threaded build | Threads on all cores | A little speed, more memory, no more luck |
| A lock | Correct shared data | Waiting, and a rule that everybody must know |

## Check yourself

**1. A script downloads 200 files with 8 threads and is six times as fast as before. Why does the GIL not prevent
that?**

<details>
<summary>Answer</summary>

A thread that waits for the network gives up the GIL. Almost all the time is waiting, so the threads rarely want
the lock at the same moment.

</details>

**2. What does Python do first in `total += slow()`: read `total` or call `slow`?**

<details>
<summary>Answer</summary>

It reads `total`. Everything that other threads add while `slow` runs is overwritten afterwards. Call first, keep
the answer in a local variable, and change the total under a lock.

</details>

**3. A test with `counter += 1` in eight threads always passes. Is the code safe?**

<details>
<summary>Answer</summary>

No. On CPython 3.15 with the GIL this line happens not to be interrupted. A function call on the right side, or
the free-threaded build, is enough to lose updates. The test shows how one build behaves, not what is guaranteed.

</details>

**4. Why does a worker process see the setting from the top of the file and not the one set in `main()`?**

<details>
<summary>Answer</summary>

With `forkserver` and `spawn`, the worker imports the file afresh. It runs the top level, but not the part behind
`if __name__ == "__main__":`. Only `fork` copies the changed memory.

</details>

**5. Free-threaded Python makes the draft three times as fast. What else does it change about its result?**

<details>
<summary>Answer</summary>

Nothing. The total is still wrong, because the draft reads it before the long work. Removing the GIL removes the
queue for the processor, not the race in your program.

</details>

## Key points

- Threads help with waiting. Processes, interpreters or a free-threaded build help with computing.
- The GIL keeps Python consistent. Keeping your totals consistent is your job.
- `total += work()` reads first and works afterwards. With threads, that loses almost everything.
- Return results and add them in one place. Where you must share, use one lock, and the same one.
- Read every future, or errors disappear.

## Read more

- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) and [threading](https://docs.python.org/3/library/threading.html)
- [multiprocessing: contexts and start methods](https://docs.python.org/3/library/multiprocessing.html#contexts-and-start-methods)
- [concurrent.interpreters](https://docs.python.org/3/library/concurrent.interpreters.html)
- [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html)

To check everything in this lesson automatically: `bash lessons/18-threads-processes/verify.sh`

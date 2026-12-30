# 22. Debugging and logging: finding out what really happened

[Previous: Testing](../21-testing/README.md) | [Course home](../../README.md) | [Next: Performance](../23-performance/README.md)

**Time:** 75 to 90 minutes | **You need:** lesson 13; lesson 18 helps with the hanging program

**After this lesson you can** read a traceback in the right order; stop a program and look around in it; look into
a Python process that is already running, even one that hangs; write logs that answer questions later; and give an
assistant what it needs to help you, without giving away what it must not have.

## In plain words

A cargo ship keeps a log. Every hour somebody writes down the time, the position, the speed and the weather.
Nobody reads it on a good day. When the ship arrives with a damaged hull, the owner opens the book and reads
backwards from the damage: at four in the morning there was ice, at three the course was changed.

The book is useful because of a few old habits. Entries are written **when things happen**, not from memory. They
say who wrote them. An entry reads "03:10, changed course to 280, ice ahead", never "something happened". The
captain decides which book is used and where it is kept, and the crew only write in it. And nobody writes the
combination of the safe in it, because in port many people read it.

Sometimes the book is not enough, and somebody has to go down to the engine room and look while the engine is
running. That is debugging. This lesson covers both: writing a log worth opening, and going below deck without
stopping the ship.

## Words you will meet

| Word | Meaning |
|---|---|
| Traceback | The list of calls that were under way when an exception was raised |
| Frame | One entry of that list: a function with its variables at that moment |
| Breakpoint | A place where the program stops and waits for you |
| Post-mortem | Looking at the variables after the program has already failed |
| Attach | Connect a tool to a process that is already running |
| Logger | A named object that code writes messages to |
| Handler | The part that sends messages somewhere: the screen, a file |
| Level | How serious a message is, from `DEBUG` to `CRITICAL` |
| Root logger | The logger above all others; its handlers receive what the others pass on |
| Structured log | A log in which each entry is data with named fields, not a sentence |
| Hang | A process that is alive and makes no progress |

## The problem

Volunteers send report files, and a script imports them. A bad line must not stop the import, so the script skips
it and writes a note. One morning the total for a site is too low. The person on duty opens the log file to see
which lines were skipped. There is no log file. The terminal of last night, by luck still open, says:

```text
ERROR:root:Error processing line: 'heron'
```

Which file? Which line? What kind of error?

## The first draft

The prompt:

> Add logging to my import script. Write everything to a log file, with debug details, so that I can see
> afterwards why a line failed. The import must not stop because of one bad line.

The answer, from [draft.py](draft.py). It uses `read_lines` from [reader.py](reader.py), which an assistant wrote a
month earlier and which was **not** part of the prompt:

```python
from reader import read_lines

logging.basicConfig(
    filename=sys.argv[1],
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
)

totals = {"robin": 0, "wren": 0}
volunteer = {"name": "Ana", "email": "ana@example.org", "token": "tok-7f3a91"}


def import_report(path, volunteer):
    logging.info(f"Starting import for {volunteer}")
    for line in read_lines(path):
        logging.debug(f"Processing line: {line}")
        try:
            bird, count = line.split(";")
            totals[bird.strip()] += int(count)
        except Exception as e:
            logging.error(f"Error processing line: {e}")
    logging.info("Import finished successfully")
```

It has levels, a time stamp, a file and a `try` that protects the import. The file it reads, [report.txt](report.txt),
has four lines, of which two are unusable: an unknown bird, and a count written as a word. Give the script a place
for its log and look at the result:

```bash
mkdir -p .scratch22
uv run python lessons/22-debugging-logging/draft.py .scratch22/import.log
ls .scratch22
```

```text
INFO:root:Starting import for {'name': 'Ana', 'email': 'ana@example.org', 'token': 'tok-7f3a91'}
INFO:root:Read 4 lines
ERROR:root:Error processing line: 'heron'
ERROR:root:Error processing line: invalid literal for int() with base 10: ' three'
INFO:root:Import finished successfully
robins: 5
```

`ls` prints nothing. No log file, no debug details, no time stamps, although the code asks for all three. Find out
why, and find three more faults.

<details>
<summary>What is wrong with it</summary>

1. **The configuration was ignored.** `reader.py` calls `logging.basicConfig(level=logging.INFO)` when it is
   imported. `basicConfig` does nothing if the root logger already has a handler, and it does not say so.
2. **`{e}` is not the error.** The text of a `KeyError` is only the key. The type is missing, the line is missing, and
   so is the place in the code.
3. **The token and the email address are in the log.** Printing a whole dictionary prints what somebody adds to it
   later, too.
4. **"Finished successfully"** is written whatever happened. Two of four lines were lost.

</details>

## How it works

### Read a traceback from the bottom

[crash.py](crash.py) reads two lines. The second has a typing mistake in the name of a bird:

```bash
uv run python lessons/22-debugging-logging/crash.py
```

```text
('small', 3)
Traceback (most recent call last):
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/crash.py", line 15, in parse_line
    return size_of(bird), int(count)
           ~~~~~~~^^^^^^
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/crash.py", line 9, in size_of
    return KNOWN[bird]
           ~~~~~^^^^^^
KeyError: 'hreon'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/crash.py", line 25, in <module>
    main()
    ~~~~^^
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/crash.py", line 22, in main
    print(parse_line(number, line))
          ~~~~~~~~~~^^^^^^^^^^^^^^
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/crash.py", line 17, in parse_line
    raise ReportError(f"line {number}: unknown bird {bird!r}") from error
ReportError: line 2: unknown bird 'hreon'
```

It looks long. Read it in this order:

1. **The last line.** Type and message: a `ReportError`, line 2, the bird `'hreon'`. Often you are done.
2. **The frame above it.** Where it was raised. The `^` marks point at the expression, which matters when one line
   does three things.
3. **Upwards, to the first line you wrote.** Frames from libraries are seldom at fault. Your last line before them
   usually is.
4. **The sentence between two tracebacks.** "Direct cause" means that somebody wrote `raise ... from error`. "During
   handling of the above exception, another exception occurred" means that an `except` block failed itself, and then
   the **upper** one is the interesting one.

Coming from C# or Java, note the direction: Python prints the newest call last.

### The hint that is not in the message

Python 3.15 knows common mistakes of people who come from other languages. [hints.py](hints.py) makes three of them
and prints the error twice: once as `str(error)`, once as the traceback would show it.

```bash
uv run python lessons/22-debugging-logging/hints.py | head -n 6
```

```text
birds.push('owl')
   str(error): 'list' object has no attribute 'push'
   traceback:  AttributeError: 'list' object has no attribute 'push'. Did you mean '.append'?
bird.toUpperCase()
   str(error): 'str' object has no attribute 'toUpperCase'
   traceback:  AttributeError: 'str' object has no attribute 'toUpperCase'. Did you mean '.upper'?
```

The suggestion is worked out only when a traceback is **displayed**. It is not part of the exception. So a log line
with `f"failed: {e}"` loses the type, the place and the advice, all at once. That is one more reason to let `logging`
write the traceback, as we do below.

### Stop and look around

`breakpoint()` stops the program at that line and starts `pdb`, the debugger that comes with Python.
[stepper.py](stepper.py) works out what share of all birds were wrens. There were 3 robins and 5 wrens, so it
should say 62:

```python
def share(bird, counts):
    total = sum(counts.values())
    breakpoint()
    return 100 * counts[bird] // total


counts = {"robin": 3, "wren": 5, "total": 8}
print("wren:", share("wren", counts), "per cent")
```

Usually you type the commands. Here we feed them in, so that you see the same session:

```bash
printf 'p counts\np total\np 100 * 5 // 8\ncontinue\n' | uv run python lessons/22-debugging-logging/stepper.py
```

```text
> /workspaces/Modern-Python/lessons/22-debugging-logging/stepper.py(3)share()
-> breakpoint()
(Pdb) {'robin': 3, 'wren': 5, 'total': 8}
(Pdb) 16
(Pdb) 62
(Pdb) wren: 31 per cent
```

The first command prints `counts`, and there it is: the dictionary holds its own total, so the sum is 16 and not 8.
The third tests a repair before anybody has changed the file. At the prompt you can evaluate any expression.

| Command | What it does |
|---|---|
| `p x`, `pp x` | Print an expression, or print it neatly |
| `where` | Show the calls that led here |
| `up`, `down` | Move to the caller and back; `p` then sees its variables |
| `next`, `step` | Run one line; `step` goes into the function it calls |
| `break 12, count > 9` | Stop at line 12, but only when that is true |
| `continue`, `quit` | Run on, or give up |

`python -m pdb -c continue file.py` runs a program and opens the debugger where it failed, and `pytest --pdb` does this
for a test. A forgotten `breakpoint()` stops a service for ever. `PYTHONBREAKPOINT=0` switches them all off, and Ruff's
rule T100 finds them.

**In VS Code** it works with the mouse. The checks of this lesson do not run these steps: (1) open `stepper.py` and
turn `breakpoint()` into a comment; (2) click to the left of the number of the `return` line, and a red dot appears;
(3) open the small arrow next to the run button and choose **Python Debugger: Debug Python File**; (4) read
**Variables** and **Call Stack**, and type `100 * 5 // 8` in the **Debug Console**. F10 runs one line, F11 steps into a
call, F5 continues.

### Look into a process that is already running

Since Python 3.14, `pdb` can attach to a running process. [counting.py](counting.py) counts in an endless loop and
prints its process number first. Start it in the background and attach:

```bash
uv run setpriv --ptracer any python lessons/22-debugging-logging/counting.py > .scratch22/counting.txt &
sleep 3
PID=$(cat .scratch22/counting.txt)
printf 'p done\nquit\n' | uv run python -m pdb -p $PID
echo
kill $PID
```

```text
> /workspaces/Modern-Python/lessons/22-debugging-logging/counting.py(6)count_one()
-> time.sleep(0.05)
(Pdb) 72
(Pdb) 
```

The program knows nothing of debuggers. We stopped it, read a variable, and let it go. After `quit` it counts on. Your
run may stop a line or two away: it stops wherever the program happens to be.

What is `setpriv --ptracer any`? Many Linux systems let a process look only into its own children, a sensible
protection. This command gives permission for one process. Without it you see "insufficient permissions". On macOS and
Windows the tool usually needs administrator rights. Attaching runs code inside the target, so treat the right to do
it like the right to change the program. Setting `PYTHON_DISABLE_REMOTE_DEBUG=1` before the start forbids it.

### A program that hangs

[waiting.py](waiting.py) puts three birds in a queue, lets a worker thread count them, and waits until all are done.
It never ends. Its output goes to a file, as it would on a server. We try the debugger first, for five seconds:

```bash
uv run setpriv --ptracer any python lessons/22-debugging-logging/waiting.py > .scratch22/waiting.txt 2>&1 &
sleep 3
PID=$(head -n 1 .scratch22/waiting.txt)
printf 'where\nquit\n' | timeout 5 uv run python -m pdb -p $PID
```

Nothing. Not even a prompt. `pdb` does not enter by force: it leaves a request, and the target answers when it runs its
next Python instruction. A process that waits for a lock has no next instruction. So the new debugger is silent in the
very case for which many people would reach for it. Python 3.15 brings a tool that does not need the target's help. It
reads the memory from outside:

```bash
uv run python -m profiling.sampling dump --all-threads $PID
```

```text
Stack dump for PID 26881, thread 26881 (main thread, idle; most recent call last):
  File "lessons/22-debugging-logging/waiting.py", line 29, in <module>
    main()
  File "lessons/22-debugging-logging/waiting.py", line 25, in main
    jobs.join()
  File "/usr/local/lib/python3.15/queue.py", line 105, in Queue.join
    self.all_tasks_done.wait()
  File "/usr/local/lib/python3.15/threading.py", line 363, in Condition.wait
    waiter.acquire()
```

This answers in half a second. The main thread waits in `jobs.join()` for somebody to finish the work. Now look for
what is **missing**. We asked for all threads, and there is only one. The worker is gone. That is a hypothesis you can
test: if the worker died, it left a traceback.

```bash
tail -n 4 .scratch22/waiting.txt
kill $PID
```

```text
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/waiting.py", line 14, in worker
    totals[bird] += 1
    ~~~~~~^^^^^^
KeyError: 'heron'
```

An exception ends only the thread it happens in. Nobody else is told, and `join` waits for a dead colleague.

If you can restart the program but cannot attach to it, `faulthandler` helps. `waiting.py --watch` calls
`faulthandler.dump_traceback_later(2, exit=True)`: after two seconds, print where every thread is, and stop.

```bash
uv run python lessons/22-debugging-logging/waiting.py --watch 2>&1 | tail -n 6
```

```text
Timeout (0:00:02)!
Thread 0x0000fd1dbba5d4c0 [python] (most recent call first):
  File "/usr/local/lib/python3.15/threading.py", line 363 in wait
  File "/usr/local/lib/python3.15/queue.py", line 105 in join
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/waiting.py", line 25 in main
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/waiting.py", line 29 in <module>
```

Careful, the order is reversed here: "most recent call **first**". pytest uses the same module: with
`-o faulthandler_timeout=30` it shows where a hanging test hangs.

### Logging: who writes, and who decides

`print` is for the result a user asked for. Logging is for what happened on the way. A log message has a level, so it can
be switched off without editing code, and it goes to standard error or a file, so it does not mix with the result.

| Level | Use it for |
|---|---|
| `DEBUG` | Details for somebody who is looking for a fault |
| `INFO` | Normal milestones: started, finished, how many |
| `WARNING` | Something is off, and the work goes on |
| `ERROR` | One piece of work failed |

Two parts share the job. **Loggers** accept messages. **Handlers** send them somewhere. A message travels from its
logger up to the root logger, and the handlers there write it down.

![Step 1: reader.py is imported and calls basicConfig, which gives the root logger a handler for the screen. Step 2: draft.py calls basicConfig with a file, finds a handler and returns without a word. Step 3: a message travels to the root logger. Step 4: its only handler writes to the screen, and the log file is never made.](images/first-one-wins.png)

`logging.basicConfig` puts a handler on the root logger. The first call wins, which explains the missing file. An
assistant likes to suggest `force=True`, which replaces what was there. It repairs this program and leaves the cause: a
library cannot know whether it runs in a script, a web server or a test, and should not decide where messages go.

The rule fits on one line: **every module gets a logger with its own name, and only the program configures.**
[quiet_reader.py](quiet_reader.py) and [fixed.py](fixed.py) follow it:

```python
log = logging.getLogger(__name__)  # in quiet_reader.py, and nothing more


def main() -> None:  # in fixed.py
    logging.basicConfig(
        filename=sys.argv[1],
        level=logging.DEBUG,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )
```

The part that failed now reads:

```python
        try:
            bird, text = line.split(";")
            count = int(text)
            if count < 0:
                raise ValueError(f"negative count {count}")
            totals[bird.strip()] += count
        except (KeyError, ValueError):
            log.exception("line %d skipped: %r", number, line)
            skipped += 1
    log.log(logging.WARNING if skipped else logging.INFO, "import finished, %d lines skipped", skipped)
```

```bash
uv run python lessons/22-debugging-logging/fixed.py .scratch22/import.log
cat .scratch22/import.log
```

```text
robins: 5
2026-12-30 00:26:52,316 INFO    bird_import: import started for volunteer 17
2026-12-30 00:26:52,321 DEBUG   quiet_reader: read 4 lines from report.txt
2026-12-30 00:26:52,322 ERROR   bird_import: line 2 skipped: 'heron; 1'
Traceback (most recent call last):
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/fixed.py", line 21, in import_report
    totals[bird.strip()] += count
    ~~~~~~^^^^^^^^^^^^^^
KeyError: 'heron'
2026-12-30 00:26:52,346 ERROR   bird_import: line 3 skipped: 'wren; three'
Traceback (most recent call last):
  File "/workspaces/Modern-Python/lessons/22-debugging-logging/fixed.py", line 18, in import_report
    count = int(text)
ValueError: invalid literal for int() with base 10: ' three'
2026-12-30 00:26:52,349 WARNING bird_import: import finished, 2 lines skipped
```

`log.exception` belongs in an `except` block. It writes your message at level `ERROR` and adds the traceback by itself.
The person on duty now knows which line, what was in it, what kind of error, and how many. The volunteer is a number,
not a token.

The `if count < 0` is there for the same reason. Without it, `robin; -5` lowers the total and the log says "0 lines
skipped". A log can only report what the code checks.

Some faults are not about one line. A file from an old program may not be UTF-8, and then reading it fails as a whole.
The `except` above does not see that, so `main`, the last stop, writes it down and lets the error rise:

```python
    try:
        totals = import_report(path, volunteer_id=17)
    except Exception:
        log.exception("import stopped")
        raise
```

```bash
printf 'robin; 3\nKr\xe4he; 1\n' > .scratch22/old.txt
uv run python lessons/22-debugging-logging/fixed.py .scratch22/old.log .scratch22/old.txt 2> .scratch22/screen.txt
grep -E "ERROR|^Unicode" .scratch22/old.log
```

```text
2026-12-30 01:46:04,214 ERROR   bird_import: import stopped
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe4 in position 11: invalid continuation byte
```

Without this, the file would end with "import started", and nobody would know why.

### Arguments, not f-strings

`log.debug("read %d lines", count)` looks old-fashioned next to an f-string. It is on purpose. [lazy.py](lazy.py) counts
how often a large report is turned into text while `DEBUG` is switched off:

```bash
uv run python lessons/22-debugging-logging/lazy.py 2> .scratch22/lazy.txt
```

```text
after an f-string: 1
after an argument: 1
the program goes on
```

The f-string built the text for a message nobody wrote. The argument did not: the count stayed at 1. Tools can also
group messages by their fixed part. Only the **formatting** is postponed, though. In `log.debug("%s", build_report())`
the function still runs.

The program also makes a mistake, two `%s` and one value. Logging writes `--- Logging error ---` to standard error and
the program goes on. That is kind, and nobody notices the broken message until they need it.

### Entries as data

A sentence is good for a person and hard for a search. Services write one JSON object per line instead.
[structured.py](structured.py) logs the same warning in both ways. The name of the bird comes from a volunteer who put a
line break in it:

```bash
uv run python lessons/22-debugging-logging/structured.py
```

```text
WARNING unknown bird heron
INFO import finished, 0 lines skipped
---
{"level": "WARNING", "logger": "bird_import", "message": "unknown bird", "bird": "heron\nINFO import finished, 0 lines skipped", "line": 2}
```

In the first version, somebody outside has written a line into your log. In the second, the break stays inside its
field. In plain text logs, use `%r` for anything that comes from outside, as `fixed.py` does.

### Warnings are for programmers

`warnings.warn` tells the author of the calling code that something will change. [uses_old.py](uses_old.py) uses an
outdated function twice: directly, and through a helper in the library [names.py](names.py).

```bash
uv run python lessons/22-debugging-logging/uses_old.py 2>&1 | grep -c Deprecation
uv run python -W always lessons/22-debugging-logging/uses_old.py 2>&1 | grep -c Deprecation
```

```text
1
2
```

By default Python shows a `DeprecationWarning` only if the call stands in the file you started. Those inside modules,
which is nearly all of a real project, are hidden. pytest shows them. `-W error` turns each into an exception, with a
traceback that leads to the caller. Run your tests that way before you upgrade Python.

## Let the tools find it

```bash
uv run ruff check --isolated --select BLE,G,LOG,TRY400 --output-format concise lessons/22-debugging-logging/draft.py
rm -r .scratch22
```

```text
lessons/22-debugging-logging/draft.py:22:5: LOG015 `info()` call on root logger
lessons/22-debugging-logging/draft.py:22:18: G004 Logging statement uses f-string
...
lessons/22-debugging-logging/draft.py:28:16: BLE001 Do not catch blind exception: `Exception`
lessons/22-debugging-logging/draft.py:29:13: TRY400 [*] Use `logging.exception` instead of `logging.error`
...
Found 9 errors.
```

Ruff finds the lost traceback, the wide `except` and the root logger. It does not find the ignored configuration, the
token, or "finished successfully". Whether a log is **true** and whether it says **too much** is for you to judge.

## Design guidance

- **Form a hypothesis before you change anything,** and before you ask. Write it down: "I think the worker died, so I
  expect a traceback in the file." Then make the smallest check that could prove you wrong.
- **Reproduce it first.** A fault you can call up at will is half repaired. Then turn it into a test (lesson 21).
- **Log at the edges:** started, finished, how many, what was skipped, what was refused. Not every line.
- **Log an error once.** Handle and log it, or let it rise. Only `main` does both, because nobody above it logs.

### What to give an assistant, and what never

**Give it:** the command you ran, the full traceback as text, the Python version, the smallest input that shows the fault,
what you expected, what you have already ruled out, and your hypothesis.

**Never give it:** passwords, tokens and connection strings, names, addresses and other personal data, or a log or memory
dump you have not read yourself. Look at the draft's output again: pasting those six harmless-looking lines would have
passed on a volunteer's token. Replace such values with invented ones **before** you paste, and if a real one has slipped
out, have it replaced at once. Lesson 24 says more about this.

## Reviewing AI-written logging and debugging advice

1. Is there exactly one place that configures logging, and is it in the program and not in a module it imports?
2. In each `except`: is the type kept, the traceback, and the input that caused it?
3. Does any message print a whole object, a request or a configuration?
4. Does the final message tell the truth when something was skipped?
5. If the assistant names a cause: which observation would prove it wrong? Look at that first.
6. Does the repair remove the cause, or only the message? A new `try` around the symptom is not a repair.

A follow-up prompt that names a property to prove: *"Give me three different causes that fit this traceback. For each,
name one command or one value to look at that would rule it out. Do not change any code yet."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| No log file, no time stamps | A module called `basicConfig` before you | Remove it there; configure in `main` |
| `log.info(...)` prints nothing | Nothing is configured; only warnings and worse get through | `basicConfig(level=logging.INFO)` in `main` |
| `Error: 'heron'` | Only the text of the exception was logged | `log.exception(...)` |
| Each message appears twice or more | Several handlers were added | One handler, on the root logger |
| `pdb -p` stays silent | The process waits in one long call | `python -m profiling.sampling dump` |
| "insufficient permissions" on attaching | The system protects processes from each other | `setpriv --ptracer any`, or administrator rights |

## Break it, then fix it

[broken.py](broken.py) logs three sightings:

```bash
uv run python lessons/22-debugging-logging/broken.py
```

```text
bird_import: robin: 3
bird_import: wren: 5
bird_import: wren: 5
bird_import: owl: 1
bird_import: owl: 1
bird_import: owl: 1
```

One line for the robin, two for the wren, three for the owl. Somebody added these up and reported 16 birds
instead of 9. An assistant suggests `logger.propagate = False`. Form a hypothesis about the pattern one, two,
three, say how you would test it, and repair the program.

<details>
<summary>Hint</summary>

`logging.getLogger("bird_import")` always returns the same object. What does `get_logger` do to it on each call? Print
`len(logger.handlers)`.

</details>

<details>
<summary>Solution</summary>

Each call adds one more handler to the same logger, and every handler writes every message. `propagate` decides
whether messages go on to the root logger, which has no handler here, so that suggestion changes nothing.

Configure once, in the program, and let the function only ask for its logger:

```python
log = logging.getLogger("bird_import")


def count(bird, number):
    log.info("%s: %d", bird, number)


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
```


</details>

## The story so far

The import now leaves a log that says which lines were skipped and why, and we can look into a process without stopping
it. The tool that showed us the hanging program has a second job. It can take a thousand such pictures per second and
tell you where the time goes. Lesson 23 uses it.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| `breakpoint()` | See everything at one moment | Stops the program; not for a live service |
| `pdb -p` | Works on a running program | Needs rights, and a process that is not stuck |
| `profiling.sampling dump` | Works on a stuck program, changes nothing | Shows where, not the values |
| Detailed logs | Answers questions nobody asked yet | Space, noise, and the risk of secrets |
| Structured logs | Can be searched and counted | Hard to read without a tool |

## Check yourself

**1. A traceback has 40 lines, most from a web framework. Where do you begin?**

<details>
<summary>Answer</summary>

At the last line, for the type and the message. Then upwards to the first frame that belongs to your own code.

</details>

**2. Why does a second `logging.basicConfig(...)` have no effect?**

<details>
<summary>Answer</summary>

It only acts if the root logger has no handler yet. The first call, perhaps in an imported module, has added one.

</details>

**3. What is lost in `log.error(f"failed: {e}")`?**

<details>
<summary>Answer</summary>

The type of the exception, the place in the code, the chain of causes, and the suggestion Python would have shown. The text
alone may be as short as `'heron'`.

</details>

**4. `python -m pdb -p 4711` shows no prompt. Is the process dead?**

<details>
<summary>Answer</summary>

Not necessarily. It may be waiting in one long call and cannot answer until it runs another Python instruction. Read its
stack from outside with `python -m profiling.sampling dump 4711`.

</details>

## Key points

- Read a traceback from the last line upwards, to the first line of your own.
- Only the program configures logging, once. Modules just get a logger with their own name.
- `log.exception` keeps the type, the place and the advice. `f"{e}"` throws them away.
- `pdb -p` needs a process that still runs instructions. `profiling.sampling dump` also works on one that hangs.
- Write down a hypothesis, then look for what would prove it wrong.
- Read every log yourself before you paste it anywhere.

## Read more

- [pdb: the Python debugger](https://docs.python.org/3/library/pdb.html)
- [Logging HOWTO](https://docs.python.org/3/howto/logging.html)
- [faulthandler](https://docs.python.org/3/library/faulthandler.html)
- [Permissions for attaching to a process](https://docs.python.org/3/howto/remote_debugging.html#permission-requirements)
- [Improved error messages in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html#improved-error-messages)
- [Python debugging in VS Code](https://code.visualstudio.com/docs/python/debugging)

To check everything in this lesson automatically: `bash lessons/22-debugging-logging/verify.sh`

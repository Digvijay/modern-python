# 13. Errors and clean-up: fail in the right place, and leave nothing behind

[Previous: Iterators and generators](../12-iterators-generators/README.md) | [Course home](../../README.md) | [Next: Decorators](../14-decorators/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 04, 10 and 12

**After this lesson you can** decide which exceptions to catch and where; tell a program that copes with errors from
one that hides them; guarantee that files, locks and connections are released; save a file without ever leaving half
of it; and give the caller of your script an honest exit code.

## In plain words

A climber ties into a rope before the first metre. The rope does nothing on a good day. It does not make anybody
climb better, and it does not prevent a slip. It decides **how far** you fall. Clip it into the rock often and in the
right places, and a slip costs you two metres. Clip it nowhere, and you find out at the bottom.

There is a second habit, less exciting. After every climb the rope is untied, checked, coiled and put in the bag. This
happens after a good climb, after a bad one, and after the climb that was broken off because of rain. The pack-up
routine does not depend on how the day went. Otherwise the next person stands at the rock with a wet knot, or with no
rope at all.

Errors in a program need both habits. An exception is a slip, and the place where you catch it decides how much of
the work is lost. Clean-up is the routine that has to run whatever happened. Hiding a slip is neither of the two. A
climber who falls, keeps quiet, and writes "summit reached" in the book has not handled the error.

## Words you will meet

| Word | Meaning |
|---|---|
| Exception | An object that reports a problem and travels up through the callers until one of them catches it |
| Raise | To start that journey: `raise ValueError("...")` |
| Traceback | The list of calls that were active when the exception was raised |
| Context manager | An object for `with`: it prepares something, and always clears up afterwards |
| Exception group | One exception that carries several others |
| EAFP | "Easier to ask forgiveness than permission": try it, and handle the failure |
| Atomic write | Replacing a file so that nobody ever sees a part of it |
| Transient error | One that may disappear if you try again, such as a refused connection |
| Exit code | The number a program hands back when it ends; 0 means success |

## The problem

Every night a script adds up the reports of the volunteers and replaces the file with the totals on the website. One
night somebody moves the folder. The script finds no reports, which is not an error to Python. It saves empty totals,
prints that it has finished, and exits with success. The scheduler sees a green tick. The website says that nobody has
seen a bird this year.

A crash would have been better. The old totals would have stayed, and somebody would have received a message. The
script did not have too many errors. It had too few.

## The first draft

The prompt:

> Volunteers send their counts as JSON files in a folder. Add them all up and save the totals as JSON for the website.
> One bad file must not stop the import.

The answer, from [draft.py](draft.py):

```python
def import_reports(folder):
    totals = {}
    for path in sorted(folder.glob("*.json")):
        try:
            report = json.loads(path.read_text())
            for bird, count in report["counts"].items():
                totals[bird] = totals.get(bird, 0) + count
        except Exception:
            print(f"Skipped {path.name}: not a valid report")
    return totals


def save(totals, target):
    try:
        with open(target, "w") as file:
            json.dump(totals, file, indent=2)
    except Exception as error:
        print(f"Could not save the totals: {error}")


totals = import_reports(Path(sys.argv[1]))
save(totals, Path(sys.argv[2]))
print(f"Import finished: {sum(totals.values())} birds")
```

It does what was asked: a bad file is reported, and the rest continues. The folder [reports](reports) has three
files. The north bay reports 5 birds and the old mill 6. The south marsh reports 4 robins, 6 herons, and "many" teal,
so that file is bad. Run it, and look at the exit code as well:

```bash
mkdir -p .scratch-13
uv run python lessons/13-errors-cleanup/draft.py lessons/13-errors-cleanup/reports .scratch-13/totals.json
echo "exit code: $?"
```

```text
Skipped marsh.json: not a valid report
Import finished: 21 birds
exit code: 0
```

The two good files have 11 birds. Where do the other ten come from? Now the night when the folder had moved:

```bash
uv run python lessons/13-errors-cleanup/draft.py lessons/13-errors-cleanup/report .scratch-13/totals.json
echo "exit code: $?"
cat .scratch-13/totals.json; echo
```

```text
Import finished: 0 birds
exit code: 0
{}
```

Look for the causes before you open the answer. There are four.

<details>
<summary>What is wrong with it</summary>

1. **The skipped file was counted in part.** The loop had added 4 robins and 6 herons to the totals before it reached
   "many". The exception stops the loop. It does not undo what the loop had done.
2. **`except Exception` hides the reason.** "Not a valid report" is printed for a wrong count, a missing key, a file
   without read permission, and for a typing mistake in the script itself.
3. **Saving destroys before it creates.** `open(target, "w")` empties the old file at once. If anything fails after
   that, the old totals are gone and the new ones are not there.
4. **Failure looks like success.** An empty folder, a wrong folder and a failed save all end with "Import finished"
   and exit code 0.

</details>

## How it works

### `try` has four parts

An exception leaves the current line, then the function, then the caller, and so on, until an `except` that fits it.
If there is none, Python prints the traceback and ends the program. [flow.py](flow.py) shows all four parts:

```python
def read_count(text):
    print(f"{text!r}:", end=" ")
    try:
        count = int(text)
    except ValueError:
        print("except", end=", ")
        return 0
    else:
        print("else", end=", ")
        return count
    finally:
        print("finally")
```

```bash
uv run python lessons/13-errors-cleanup/flow.py
```

```text
'7': else, finally
returned 7
'many': except, finally
returned 0
None: finally
TypeError reached the caller: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
```

- `else` runs when nothing was raised. It keeps the `try` short: only the line that may fail stands inside, so an error
  in the lines after it is not caught by accident.
- `finally` runs in every case: after a success, after a caught exception, after one that nobody here expected, and
  even though both other branches say `return`.
- `None` raised a `TypeError`, not a `ValueError`. The `except` did not fit, so the exception travelled on. That is
  good. A `None` here is a bug in the program, not a strange entry by a volunteer.

Since Python 3.14 you may list several types without brackets: `except ConnectionError, TimeoutError:`. With `as error`
the brackets are still required.

### What to catch, and where

Catch an exception where you can do something about it, and only the type you can do something about. In practice this
gives three places:

| Place | What it does with an exception |
|---|---|
| Deep inside, near the file or the network | Translates it into the terms of your program, or lets it pass |
| Around one unit of work: one file, one request | Rejects that unit completely, notes why, goes on with the next |
| At the top of the program | Reports what is left, and ends with an exit code |

Everything in between needs no `try` at all. Most functions should not mention errors.

The two broad forms deserve suspicion wherever you meet them. `except Exception` catches every ordinary error,
including `NameError` and `AttributeError`, which mean that the code is wrong. A bare `except:` catches even more. From
[bare.py](bare.py):

```python
def require(rows):
    if not rows:
        sys.exit("no rows, stopping")


try:
    require([])
except:
    print("something went wrong, going on")

print("replacing the totals with nothing")
```

```bash
uv run python lessons/13-errors-cleanup/bare.py
```

```text
something went wrong, going on
replacing the totals with nothing
```

`sys.exit` works by raising `SystemExit`, and Ctrl+C raises `KeyboardInterrupt`. Both are deliberately not an
`Exception`, so that only a bare `except:` can swallow them.

Assistants write `except Exception: pass` often, because the prompt said "must not crash". Read that wish as "must
not lose the rest of the work", which is something else. A broad `except` has one good home: the outermost loop of a
service or a batch, where it writes the complete traceback to the log (lesson 22) and counts a failure.

### Clean-up: `finally` and `with`

A `finally` is the right idea in an awkward place: it stands far from the line that opened the resource, and you have
to remember it each time. A context manager keeps both ends together. You use one whenever you write `with open(...)`.
The shortest way to make your own is a generator with one `yield`. From [safety.py](safety.py):

```python
@contextmanager
def climbing(place):
    print("  fix the rope at", place)
    try:
        yield place.upper()
    finally:
        print("  coil the rope")


with climbing("north face") as name:
    print("  climbing", name)

with suppress(ValueError):
    with climbing("south face"):
        print("  count:", int("many"))
        print("  this line is never reached")
print("both ropes are back in the bag")
```

```bash
uv run python lessons/13-errors-cleanup/safety.py
```

```text
  fix the rope at north face
  climbing NORTH FACE
  coil the rope
  fix the rope at south face
  coil the rope
both ropes are back in the bag
```

What stands before `yield` runs on entering the block, the yielded value goes to `as`, and what stands after it runs
on leaving. An exception in the block comes out **at the `yield` line**. That is why the `try` and `finally` around it
are essential, a point the exercise returns to. Underneath, `with` calls two methods, `__enter__` and `__exit__`. Write a class
with those two when the object has other methods as well.

`contextlib` has more: `closing(thing)` calls `thing.close()` at the end, and `suppress(FileNotFoundError)` is the
readable form of "catch this one and do nothing". Keep its block to a single line. The code after the failing line
does not run, as you can see above.

> **If you know C#:** `with` is `using`. Python has no exception filters (`when`): test inside the `except`, and use a
> plain `raise` to pass the exception on.

### Never `return` from `finally`

`finally` runs while an exception is on its way. If the block then says `return`, the function has an ordinary
result, and the exception is dropped. From [finally_return.py](finally_return.py):

```python
def load(path):
    text = ""
    try:
        with open(path) as file:
            text = file.read()
    finally:
        return text


print("loaded:", repr(load("no-such-file.json")))
```

```bash
uv run python lessons/13-errors-cleanup/finally_return.py
```

```text
/workspaces/Modern-Python/lessons/13-errors-cleanup/finally_return.py:7: SyntaxWarning: 'return' in a 'finally' block
  return text
loaded: ''
```

The file does not exist, and nobody hears of it. Before Python 3.14 this was completely silent. Since then there is a
`SyntaxWarning`, also for `break` and `continue` that leave a `finally`. Do not rely on seeing it. Python gives the
warning when it compiles a file. For an imported module that is the first import only; later runs use the stored
bytecode and stay silent.

### Translate without losing the cause

A `ValueError: invalid literal for int()` tells the user nothing. Raise an exception of your own, in the words of your
program, and keep the original with `from`. If the caller knows something useful, it can attach a note. From
[chain.py](chain.py):

```python
class ImportFailed(Exception):
    pass


def parse(row):
    bird, count = row.split(",")
    try:
        return bird, int(count)
    except ValueError as error:
        raise ImportFailed(f"no number for {bird}") from error


for number, row in enumerate(["robin,3", "teal,many"], start=1):
    try:
        parse(row)
    except ImportFailed as error:
        error.add_note(f"in row {number} of marsh.csv")
        raise
```

```bash
uv run python lessons/13-errors-cleanup/chain.py
```

```text
Traceback (most recent call last):
  File "/workspaces/Modern-Python/lessons/13-errors-cleanup/chain.py", line 8, in parse
    return bird, int(count)
                 ~~~^^^^^^^
ValueError: invalid literal for int() with base 10: 'many'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/workspaces/Modern-Python/lessons/13-errors-cleanup/chain.py", line 15, in <module>
    parse(row)
    ~~~~~^^^^^
  File "/workspaces/Modern-Python/lessons/13-errors-cleanup/chain.py", line 10, in parse
    raise ImportFailed(f"no number for {bird}") from error
ImportFailed: no number for teal
in row 2 of marsh.csv
```

Read it from the bottom: what failed, where, and below "direct cause" the technical reason. If you forget `from`, the
sentence in the middle becomes "During handling of the above exception, another exception occurred", which sounds as if
your error handling were broken. `from None` hides the original on purpose. A plain `raise` inside `except` passes the
same exception on unchanged.

A custom exception costs two lines and gives callers something precise to catch. One or two per package are enough.

### Several problems at once

If a report has three mistakes, the volunteer would like to hear about all of them in one message. An
`ExceptionGroup` carries several exceptions, and `except*` takes out the ones that fit. From [groups.py](groups.py):

```python
    if problems:
        raise ExceptionGroup("report 17", problems)


try:
    check({"site": "", "counts": {"robin": 3, "teal": "many", "owl": -1}})
except* LookupError as group:
    print("ask the volunteer:", *group.exceptions)
except* (TypeError, ValueError) as group:
    for problem in group.exceptions:
        print("correct by hand:  ", problem)
```

```bash
uv run python lessons/13-errors-cleanup/groups.py
```

```text
ask the volunteer: no site
correct by hand:   teal: 'many' is not a number
correct by hand:   owl: -1 is below zero
```

Unlike ordinary `except` branches, **both** ran, each with its share of the group. An ordinary `except ValueError` does
not look inside a group. You will meet groups mostly in asynchronous code, where a `TaskGroup` raises them (lesson 17).
For validation, returning a list of problems is often simpler.

### Try it, or check first?

In Python it is normal to try something and handle the failure, rather than to check beforehand. This has a practical
reason. Between `if path.exists()` and `open(path)`, another program can delete the file. The check was true and is
of no use. The attempt itself is the only reliable check.

| Checking first | Asking for what you want |
|---|---|
| `if not folder.exists(): folder.mkdir()` | `folder.mkdir(exist_ok=True)` |
| `if path.exists(): path.unlink()` | `path.unlink(missing_ok=True)` |
| `if not path.exists(): open(path, "w")` | `open(path, "x")`, which fails if the file exists |
| `if bird in counts: n = counts[bird]` | `counts.get(bird, 0)` |

Checking first is right for rules of your own, such as "a count is not negative", and before anything that cannot be
undone.

### Save a file in one step

To see the third fault of the draft, [half_file.py](half_file.py) lets two ways of saving fail in the middle. The totals
contain a set, which JSON cannot hold. The safe way writes to a second file and then renames it:

```python
def save_in_one_step(totals, target):
    unfinished = target.with_name(target.name + ".tmp")
    try:
        with open(unfinished, "w") as file:
            json.dump(totals, file)
        unfinished.replace(target)
    finally:
        unfinished.unlink(missing_ok=True)
```

```bash
uv run python lessons/13-errors-cleanup/half_file.py
```

```text
save_in_place: Object of type set is not JSON serializable
  the website reads: {"robin": 12, "wren": 2, "owl": 
  files in the folder: ['totals.json']
save_in_one_step: Object of type set is not JSON serializable
  the website reads: {"robin": 100}
  files in the folder: ['totals.json']
```

We expected the error to come before the first character was written. It does not: `json.dump` writes as it goes. The
first way leaves a file that is neither old nor new. A full disk or a power cut at that moment does the same.

![Two lanes. In place: opening with w erases the old totals, writing fails half-way, and the website reads half a file. Beside it, then swap: a second file is opened, writing fails half-way, and the website still reads the old totals. When everything was written, a rename replaces the old file in one step.](images/save-in-one-step.png)

`replace` puts the new file in the place of the old one in one step, as long as both are on the same disk. So put the
temporary file **in the same folder**, not in the system's folder for temporary files. The `finally` removes the half-written
file after a failure; after a success it has been renamed, and `missing_ok` accepts that. If the data must survive a power cut,
also call `file.flush()` and `os.fsync(file.fileno())` before the rename. If two runs can overlap, the fixed name `.tmp` is
not enough: use a lock, as in the exercise, or a unique name.

### Retry only what may pass

[retry.py](retry.py) has a pretend server that refuses two connections and then answers. It always rejects an empty
report. One helper retries after any exception. The other knows what is worth it:

```python
def retry_what_may_pass(action, attempts=4):
    for attempt in range(attempts):
        try:
            return action()
        except ConnectionError, TimeoutError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.1 * 2**attempt)
```

```bash
uv run python lessons/13-errors-cleanup/retry.py
```

```text
retry_everything    'robin,3' calls: 3  result: stored
retry_everything    ''        calls: 4  result: None
retry_what_may_pass 'robin,3' calls: 3  result: stored
retry_what_may_pass ''        calls: 1  result: ValueError: the report is empty
```

With a good report both do the same. With an empty one, the first helper asks four times for something that can never
work, and then returns `None` without a word, because the loop simply ends. The second reports the real reason after
one call. Its last attempt raises. Its pauses grow, so a struggling server gets fewer and fewer calls. Growing pauses alone do
not spread clients out: a hundred that failed together also come back together. For that, add a random part to each pause, for
example `* random.uniform(0.5, 1.5)`. This is called jitter.

Ask one more question before any retry: is it safe to do this twice? If the server stored the report and only the answer
was lost, a second upload counts the birds again.

### Messages: useful, and without secrets

An error message is read by users, copied into tickets, and kept in log files for years. An easy way to leak a password is
to print a whole object. From [secret.py](secret.py):

```python
@dataclass
class Leaky:
    server: str
    token: str


@dataclass
class Careful:
    server: str
    token: str = field(repr=False)


def upload(settings):
    raise ConnectionError(f"upload failed with {settings}")
```

```bash
uv run python lessons/13-errors-cleanup/secret.py
```

```text
upload failed with Leaky(server='birds.example', token='not-a-real-token')
upload failed with Careful(server='birds.example')
```

A dataclass prints all its fields, and an f-string prints the dataclass. `repr=False` leaves one out. Web addresses with
a key in them are the other common leak. A good message names what was attempted, with which file or record, and what the
reader can do.

### Warnings: it works, but not for long

A warning is for the developer who calls your code, not for the user. [warn.py](warn.py) has a function that will be
removed:

```python
def old_total(counts):
    warnings.warn("old_total is replaced by sum and goes next year", DeprecationWarning, stacklevel=2)
    return sum(counts)
```

```bash
uv run python lessons/13-errors-cleanup/warn.py
```

```text
/workspaces/Modern-Python/lessons/13-errors-cleanup/warn.py:9: DeprecationWarning: old_total is replaced by sum and goes next year
  print(old_total([3, 2]))
5
```

`stacklevel=2` makes the message point at the caller. Python shows a `DeprecationWarning` only when the call stands in the
script you started. In an imported module it is hidden, unless you run with `python -X dev`. pytest shows them all.
`python -W error` turns every warning into an exception, which is useful in automated checks.

### The repaired script, and its exit code

[fixed.py](fixed.py) reads one file completely before any total changes:

```python
    for path in sorted(folder.glob("*.json")):
        try:
            counts = read_report(path)
        except BadReport as error:
            rejected.append(error)
        else:
            totals.update(counts)
    return totals, rejected
```

`read_report` raises `BadReport` for a file that is not JSON, one without counts, and a count that is not a whole number from
zero up. It tests `type(count) is not int`, because `True` is an `int` in Python and would pass `isinstance`. Everything else,
such as a disk that cannot be read, stops the import. The main function decides what the outside world hears:

```python
    if not totals:
        print("no usable report found, the old totals stay", file=sys.stderr)
        return 4
    save(totals, Path(sys.argv[2]))
    print(f"saved {totals.total()} birds")
    return 3 if rejected else 0


sys.exit(main())
```

```bash
uv run python lessons/13-errors-cleanup/fixed.py lessons/13-errors-cleanup/reports .scratch-13/totals.json
echo "exit code: $?"
uv run python lessons/13-errors-cleanup/fixed.py lessons/13-errors-cleanup/report .scratch-13/totals.json
echo "exit code: $?"
rm -r .scratch-13
```

```text
rejected: marsh.json: the count for teal is 'many'
saved 11 birds
exit code: 3
no usable report found, the old totals stay
exit code: 4
```

A scheduler, a shell script or a build server knows nothing but the exit code. Zero is success, and everything else is
failure. Python itself ends with 1 after an uncaught exception, and `sys.exit("text")` prints the text and also gives 1.
2 is commonly used for wrong arguments. So the script takes 3 and 4 for its own two cases. Error messages go to
`sys.stderr`, which keeps them out of a file or a pipe that collects the normal output.

## Let the tools find it

Ruff 0.17 reports broad handlers without any settings:

```bash
uv run ruff check --isolated --output-format concise lessons/13-errors-cleanup/draft.py
```

```text
lessons/13-errors-cleanup/draft.py:17:16: BLE001 Do not catch blind exception: `Exception`
lessons/13-errors-cleanup/draft.py:26:12: BLE001 Do not catch blind exception: `Exception`
Found 2 errors.
```

Its defaults also contain `E722` for a bare `except`, `B012` for a `return` in `finally`, and `S110` for `except ...: pass`.
`B904`, for a missing `from`, you have to select. A project with an older ruff, or with its own `select` list, may have none of
them (lesson 08). No rule found the file that was counted in part, the emptied totals or the exit code. Those are about what the
program promises, and a linter does not know your promises. A test with one bad file and one wrong folder finds them all.

## Design guidance

- **Decide the unit of failure first:** one row, one file, or everything. Then make that unit all or nothing.
- **Compute, then commit.** Collect the result in local variables. Change shared data in one line at the end.
- **Keep `try` blocks to a line or two.** Move what follows into `else`.
- **Do not return `None` for "it failed".** The caller forgets to check. Raise, or return the problems in the open.
- **Every resource in a `with`.** If a class has a `close` method, give it a context manager too.
- **Let bugs crash.** `TypeError`, `AttributeError` and `NameError` are messages to you.
- **An empty input is a case.** Decide whether it is a success.

## Reviewing AI-written error handling

1. Find every `except`. Which line can raise which error, and what does the user learn from it?
2. What had already been changed when the exception came? Is it undone?
3. Does the function return normally after a failure? What does its caller believe then?
4. Is there a file opened with `"w"` that somebody else reads?
5. For a retry: which errors, how many times, what happens after the last attempt, and is a second time harmless?
6. Run the program with a wrong path. Then ask for the exit code.

Then have the promise tested: *"Write a test with one good file and one file whose last entry is invalid,
and prove that the totals equal those of the good file alone. Write a second test that proves the old output file is
unchanged when saving fails."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Totals include data of a skipped file | Shared data changed inside the `try` | Read the unit completely, then add |
| Ctrl+C or `sys.exit` does not stop the program | A bare `except:` | Name the exceptions |
| A function returns `None` after errors | A retry loop that ends without `raise` | Raise after the last attempt |
| `During handling of the above exception, another exception occurred` | `raise` in an `except` without `from`, or a bug in the handler | `raise ... from error` |
| An output file is empty or cut off | Opened with `"w"`, then a failure | Write beside it, then `replace` |
| After one failure, everything else fails | A lock or a connection was not released | `with`, and `finally` around `yield` |
| The nightly job is green although nothing was imported | The exit code is always 0 | `sys.exit(main())` with a code |

## Break it, then fix it

[broken.py](broken.py) uses a lock file, so that two imports never run together. It then imports two reports, a bad one
and a good one:

```bash
uv run python lessons/13-errors-cleanup/broken.py
```

```text
rejected: invalid literal for int() with base 10: 'many'
stopped: another import is running
```

There is no other import. An assistant suggests ignoring a lock file that is older than ten minutes. Why is that no
answer, and what is?

<details>
<summary>Hint</summary>

Follow the exception from `int(count)` outwards. At which line does it enter `only_one_import`, and does the next line
of that function run?

</details>

<details>
<summary>Solution</summary>

The exception is raised again at the `yield`. The function stops there, and `lock.unlink()` never runs. The clean-up
needs a `finally`:

```python
@contextmanager
def only_one_import(folder):
    lock = Path(folder, "import.lock")
    lock.touch(exist_ok=False)
    try:
        yield
    finally:
        lock.unlink()
```

`touch` stands **before** the `try`. If the lock belongs to somebody else, `touch` raises, and we must not delete their
lock. The ten-minute rule would delay the second report for no reason, and would let two imports run together as soon as
one takes eleven minutes. It treats the symptom of a missing `finally`.

One limit remains. After a power cut or `kill -9`, no `finally` runs, and the lock file stays. Write the process number into
it, so that a person or the next run can see whether that process still exists.

</details>

## The story so far

A bad report is now rejected as a whole, with a reason. The website keeps its old totals until complete new ones are
ready, and the scheduler hears about it when something is wrong. The checks and retries are still written out by hand in
each place that needs them. Lesson 14 shows how to wrap such behaviour around a function.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Reject the whole file | Totals you can explain | Good rows in it wait for a correction |
| Reject single rows | Less is lost | You must report which rows, or nobody will know |
| Custom exceptions | Callers can catch precisely | More names to learn |
| Exception group | All problems at once | `except*`, which few people have seen |
| Retry | Survives short failures | Slower failure, and a risk of doing things twice |
| Write and rename | Never half a file | A second file on disk for a moment |

## Check yourself

**1. What is the difference between code in `else` and code at the end of the `try` block?**

<details>
<summary>Answer</summary>

Both run only if nothing failed before. But an exception in the `else` part is not caught by the `except` branches of
the same statement, so an unexpected error there stays visible.

</details>

**2. Why does a missing folder give the draft "0 birds" and not an error?**

<details>
<summary>Answer</summary>

`glob` on a folder that does not exist finds nothing, and "nothing found" is an ordinary, empty result. The program has
to decide itself whether no files at all is acceptable.

</details>

**3. A colleague puts `except Exception: pass` around sending a notification, "because it is not important". What would
you change?**

<details>
<summary>Answer</summary>

Catch the errors that sending can cause, such as `ConnectionError` and `TimeoutError`, and log a line. The main work goes
on, as wished. But a misspelled name in that block, or a mail server that has been down for a month, does not stay
unknown.

</details>

**4. Which of these would you retry: a timeout, a wrong password, a full disk, a refused connection?**

<details>
<summary>Answer</summary>

The timeout and the refused connection, a few times and with growing pauses. A wrong password and a full disk will be the
same in two seconds. And after a timeout, think about whether the first attempt may have succeeded.

</details>

## Key points

- Catch where you can act, and only what you can act on. Let bugs crash.
- An exception does not undo anything. Compute first, then change shared data in one step.
- `finally` and `with` run whatever happens. In your own context manager, put `try` and `finally` around the `yield`.
- Write a new file beside the old one and rename it.
- Retry only errors that may pass, and raise after the last attempt.
- A script that failed must not exit with 0.

## Read more

- [Errors and exceptions in the tutorial](https://docs.python.org/3/tutorial/errors.html)
- [The exception hierarchy](https://docs.python.org/3/library/exceptions.html#exception-hierarchy)
- [contextlib](https://docs.python.org/3/library/contextlib.html)
- [PEP 765: control flow in finally blocks](https://peps.python.org/pep-0765/)
- [Ruff's rule for blind exceptions](https://docs.astral.sh/ruff/rules/blind-except/)

To check everything in this lesson automatically: `bash lessons/13-errors-cleanup/verify.sh`

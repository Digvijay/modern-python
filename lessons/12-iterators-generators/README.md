# 12. Iterators and generators: one item at a time, and only once

[Previous: Modelling and matching](../11-modelling-matching/README.md) | [Course home](../../README.md) | [Next: Errors and clean-up](../13-errors-cleanup/README.md)

**Time:** 60 to 75 minutes | **You need:** lessons 04, 05 and 06

**After this lesson you can** say what a `for` loop really does; read and write functions with `yield`; process a
file that does not fit in memory; choose the right helper from `itertools`; and find the place in a draft where
data vanishes without an error, because something was read twice.

## In plain words

In some sushi restaurants the plates travel past the guests on a conveyor belt. The cook makes a plate, puts it on
the belt, and makes the next one when there is room. The kitchen never needs a table for two hundred plates. It
works all evening with a few square metres.

The belt has rules that a buffet does not have. You see plates **one at a time**. A plate you have taken is gone;
walking back to the start of the belt does not bring it back. You cannot ask the belt how many plates will come
tonight. And if everybody leaves early, the cook simply stops, and the remaining fish is never cut.

Python has both ways of serving. A list is a buffet: everything stands there, you can count it and come back for
more. A generator is a belt: it needs almost no room, it starts at once, and it is used up when it has gone past.
Most trouble comes from treating a belt like a buffet. Python gives no error for that. The second guest is just
told that there is nothing to eat.

## Words you will meet

| Word | Meaning |
|---|---|
| Iterable | Anything a `for` loop accepts: a list, a string, a dictionary, an open file |
| Iterator | The object that hands out the items one by one and remembers where it is |
| `next()` | Asks an iterator for one more item |
| `StopIteration` | The signal an iterator gives when nothing is left; `for` handles it for you |
| Generator function | A function with `yield` in its body; calling it returns a generator |
| Generator | An iterator made by such a function, or by a comprehension in round brackets |
| Lazy | Does the work only when somebody asks for the result |
| Pipeline | Several generators in a row, each taking items from the one before |

## The problem

The bird count has kept every report since it began. The file has grown to a few gigabytes. A script that read it
into a list worked for years, and one morning the small server it runs on stops it for using too much memory.

The remedy is well known: read one row, use it, forget it. Python makes that easy, almost too easy. The code for "all
rows at once" and the code for "one row at a time" look nearly the same, and most functions accept both. So the
change takes five minutes, the script runs, and from then on one of its answers is wrong.

## The first draft

The prompt:

> Our sightings file has grown to millions of lines, in the order the reports came in. Write a script that reads it
> without holding the whole file in memory. Print the number of birds per site, and the rare birds with their site.

The answer, from [draft.py](draft.py):

```python
def read_sightings(path):
    """Yield one sighting at a time, so that the whole file is never in memory."""
    with open(path) as file:
        lines = file.readlines()
    for line in lines[1:]:
        site, bird, count = line.strip().split(",")
        yield site, bird, int(count)


sightings = read_sightings(sys.argv[1])
per_site = {
    site: sum(count for _, _, count in group) for site, group in groupby(sightings, key=lambda sighting: sighting[0])
}
rare = [f"{bird} ({site})" for site, bird, _ in sightings if bird in RARE]
```

It uses a generator, as requested, and a helper from the standard library. To test it there is a tiny file,
[sightings.csv](sightings.csv):

```text
site,bird,count
north bay,robin,3
old mill,wren,2
north bay,osprey,1
old mill,robin,5
north bay,wren,4
south marsh,heron,2
old mill,owl,1
```

Add up the north bay in your head. Look for the osprey, which is one of the two birds in `RARE`. Then run the draft
from the top folder of the repository:

```bash
uv run python lessons/12-iterators-generators/draft.py lessons/12-iterators-generators/sightings.csv
```

```text
north bay: 4
old mill: 1
south marsh: 2
rare birds: none
```

The north bay had 8 birds, not 4. The old mill had 8, not 1. And somebody did see an osprey. With millions of lines,
nobody adds up in their head, and this output looks perfectly normal.

There is a third fault, which the output cannot show. Try to find all three.

<details>
<summary>What is wrong with it</summary>

1. **The generator is read twice.** The dictionary takes every sighting off the belt. When the list for `rare`
   starts, nothing is left, so it stays empty, and `or "none"` turns that into a confident statement.
2. **`groupby` only joins neighbours.** It starts a new group each time the site changes. The north bay gets three
   groups, and the dictionary keeps the last one.
3. **`readlines()` loads the whole file.** The function has a `yield`, and its docstring makes a promise, but the
   first request already puts every line in memory. The one thing the prompt asked for did not happen.

</details>

## How it works

### What `for` does

A list can be read as often as you like. So something other than the list must remember how far *this* loop has got.
That something is the iterator. `iter()` asks for one, and `next()` moves it on. From [by_hand.py](by_hand.py):

```python
walk = iter(birds)
print(next(walk))
print(next(walk))
try:
    next(walk)
except StopIteration:
    print("StopIteration: nothing left")

print("the list gives a new iterator each time:", iter(birds) is not iter(birds))
print("the iterator gives itself:", iter(walk) is walk)
```

```bash
uv run python lessons/12-iterators-generators/by_hand.py
```

```text
robin
wren
StopIteration: nothing left
the list gives a new iterator each time: True
the iterator gives itself: True
```

That is a `for` loop, written out: call `iter()` once, call `next()` until `StopIteration`, then leave quietly.
It works with every object that can answer `iter()`, which is why files, dictionaries and database results can all
be looped over.

The last two lines matter most. Every loop over a **list** gets a fresh iterator and starts at the front. An
**iterator** answers `iter()` with itself, so a second loop goes on where the first one stopped. After a complete
first loop, that is the end.

> **If you know C#:** an `IEnumerable<T>` made with `yield return` starts again each time you loop over it. A Python
> generator does not. It is closer to the `IEnumerator<T>`.

### A function that pauses

You could write an iterator as a class with the methods `__iter__` and `__next__`. Almost nobody does, because
`yield` writes it for you. One `yield` anywhere in the body changes what a call means. From [paused.py](paused.py):

```python
def counts():
    print("  body: starting")
    yield 3
    print("  body: going on")
    yield 5
    print("  body: ending")


numbers = counts()
print("called, nothing has run yet")
print("got", next(numbers))
print("the caller does something else")
print("got", next(numbers))
print("a last request gives", next(numbers, "the default"))
```

```bash
uv run python lessons/12-iterators-generators/paused.py
```

```text
called, nothing has run yet
  body: starting
got 3
the caller does something else
  body: going on
got 5
  body: ending
a last request gives the default
```

The call ran no line of the body. It returned a paused function. Each `next()` lets the body run up to the next
`yield`, hands over the value, and freezes everything in place: the local variables, the position in a loop, an open
file. A `return`, or the end of the body, ends the sequence.

A comprehension in round brackets, `(count * 2 for count in counts)`, is the short form of the same thing. When it is
the only argument of a function you can leave out the extra brackets: `sum(count * 2 for count in counts)`.

### The second pass finds nothing

Here are a list and a generator with the same items, from [once.py](once.py):

```python
counts = [3, 2, 5]
from_list = [count * 2 for count in counts]
from_generator = (count * 2 for count in counts)

print("list:     ", sum(from_list), sum(from_list), max(from_list, default="nothing"))
print("generator:", sum(from_generator), sum(from_generator), max(from_generator, default="nothing"))

birds = (bird for bird in ["robin", "wren", "owl"])
print("robin?", "robin" in birds)
print("robin?", "robin" in birds)
print("owl?  ", "owl" in birds)
```

```bash
uv run python lessons/12-iterators-generators/once.py
```

```text
list:      20 20 10
generator: 20 0 nothing
robin? True
robin? False
owl?   False
```

A sum of 0 is a legal answer, so nobody complains. The last three lines are nastier. `in` searches by taking items
until one matches. The first question used up the robin. The second one searched the rest, found no robin, and used
up the owl on the way.

This is the rule to remember: **to a loop, an empty generator and a used generator look the same.** There is no error and no
warning. While debugging, `inspect.getgeneratorstate` tells you whether a generator has finished. `map`, `zip` and the
other iterators named below have nothing like it.

Not only your own generators behave like this. `map`, `filter`, `zip`, `enumerate`, `reversed`, `csv.reader` and
open files are iterators too. `range` is not: it calculates its numbers anew for each loop.

### Lazy, or only dressed that way

Does it save memory? We built a file of 300,000 lines and read it in three ways, in [memory.py](memory.py): into a
list, with the draft's `readlines()` and a `yield`, and line by line. The last two:

```python
def looks_lazy(path):
    with open(path) as file:
        lines = file.readlines()
    for line in lines:
        yield line.strip().split(",")


def lazy(path):
    with open(path) as file:
        for line in file:
            yield line.strip().split(",")
```

```bash
uv run python lessons/12-iterators-generators/memory.py
```

```text
file: 5.4 MB
as_list     peak  77.14 MB   first row after  747.8 ms
looks_lazy  peak  20.44 MB   first row after  597.8 ms
lazy        peak   0.15 MB   first row after    2.7 ms
```

Count on the memory figures; they depend little on the machine. The times are rough. They vary a lot with the disk, and
other runs gave quite different proportions, though always in this order. A file of 5 MB became a list of 77 MB, because every
row is a list object with three text objects inside. The draft's version saves the split rows but keeps all the
lines, and needs over a hundred times as much as the honest one. With a file ten times as large, the first two
numbers grow tenfold. The third stays where it is.

Both generators return the same rows. `yield` says how results leave a function. It does not reveal how much the
function collected first. Look for these inside a "lazy" function: `readlines()`, `read()`, `list(...)`, `sorted(...)`,
square brackets. Each of them waits for the last row before it gives you the first.

### Pipelines: each stage asks the one before

Generators can be put in a row. Each function takes an iterable and gives one back. [pipeline.py](pipeline.py) prints
what happens and when:

```python
def read():
    for line in lines:
        print("  read ", line)
        yield line


def parse(rows):
    for row in rows:
        bird, count = row.split(",")
        print("  parse", bird)
        yield bird, int(count)


def flocks(sightings):
    return (bird for bird, count in sightings if count >= 10)


for bird in flocks(parse(read())):
    print("FLOCK:", bird)
    if bird == "teal":
        break
```

```bash
uv run python lessons/12-iterators-generators/pipeline.py
```

```text
  read  robin,3
  parse robin
  read  wren,40
  parse wren
FLOCK: wren
  read  owl,1
  parse owl
  read  teal,75
  parse teal
FLOCK: teal
```

The stages do not run one after the other. One row goes all the way through before the next is read. There were five
lines, and the fifth, a heron, was never touched, because the loop stopped asking.

![Four boxes: read, parse, flocks and the for loop. Requests travel from right to left in steps 1 to 3: the loop asks flocks, flocks asks parse, parse asks read. In steps 4 to 6 one row travels back from left to right, as a line, then as wren and 40, then as wren.](images/one-row-at-a-time.png)

Such small stages are easy to test, since each accepts a plain list: `list(parse(["robin,3"]))`.

A stage that hands on everything from another iterable can say `yield from other` in place of a loop with a `yield`.
From [sequences.py](sequences.py), which also shows that a belt may be endless:

```python
def labels(prefix):
    number = 1
    while True:
        yield f"{prefix}-{number:03}"
        number += 1


def morning_then_evening(morning, evening):
    yield from morning
    yield from evening


birds = morning_then_evening(["robin", "wren"], ["owl"])
print(list(zip(birds, labels("N"))))

days = [["robin", "wren"], [], ["owl"]]
print(list(bird for day in days for bird in day))
print(list((*day for day in days)))
```

```bash
uv run python lessons/12-iterators-generators/sequences.py
```

```text
[('robin', 'N-001'), ('wren', 'N-002'), ('owl', 'N-003')]
['robin', 'wren', 'owl']
['robin', 'wren', 'owl']
```

`while True` is harmless here, because `zip` stops when the birds run out. `list(labels("N"))` would run until memory
is full. The last line, with a star inside the generator, is new in Python 3.15. It flattens one level, like the two
`for` in the line above it.

### Errors and clean-up arrive later than you expect

Because the call runs nothing, a check at the top of a generator function does not run either. [late.py](late.py) has
two readers. The first has the check and the `yield` in one body. The second checks, and then returns an inner
generator:

```python
def read_checked(path):
    if not Path(path).exists():
        raise FileNotFoundError(path)

    def lines():
        with open(path) as file:
            yield from file

    return lines()
```

```bash
uv run python lessons/12-iterators-generators/late.py
```

```text
read
  no complaint at the call
  FileNotFoundError: missing.csv
read_checked
  FileNotFoundError: missing.csv
```

This decides where a `try` helps. A `try` around `rows = read(path)` catches nothing, ever. It has to surround the
loop that uses the rows.

Clean-up has the same delay. [cleanup.py](cleanup.py) uses a generator that prints "opened", yields two birds, and
prints "closed" in a `finally` block:

```bash
uv run python lessons/12-iterators-generators/cleanup.py
```

```text
1. leaving a loop early:
  opened
  closed
  after the loop
2. the same, but the generator has a name:
  opened
  after the loop, still open
  closed
3. with closing:
  opened
  first: robin
  closed
  after the block
```

In case 1, nothing refers to the generator after `break`, so CPython throws it away at once. Throwing it away runs the
`finally`. In case 2 the name `kept` holds on to it, and the file, or the database connection, stays open until
somebody calls `close()` or the name goes. If you may stop early and have a name for the generator, use
`contextlib.closing`, as in case 3. A generator that runs to its end closes itself.

The opposite mistake is closing too soon. From [closed_file.py](closed_file.py):

```python
def too_late(path):
    with open(path) as file:
        return (line.strip() for line in file)


def in_time(path):
    with open(path) as file:
        yield from (line.strip() for line in file)
```

```bash
uv run python lessons/12-iterators-generators/closed_file.py
```

```text
too_late -> ValueError: I/O operation on closed file.
in_time -> site,bird,count
```

The first function returns a promise to read, leaves the `with` block, and the file closes. Then somebody asks for
the first line. With square brackets it worked, because the list was complete before the block ended. So this error
typically appears on the day somebody replaces `[...]` by `(...)` "to save memory".

### `itertools`, the part worth knowing

[tools.py](tools.py) shows six helpers:

```bash
uv run python lessons/12-iterators-generators/tools.py
```

```text
batched:  [('robin', 'wren'), ('owl', 'teal'), ('heron',)]
pairwise: [3, -4, 8]
islice:   ['wren', 'owl']
chain:    ['header', 'robin', 'wren']
count:    ['N100', 'N101', 'N102']
groupby, as it comes: [('bay', 1), ('mill', 1), ('bay', 1)]
groupby, sorted:      [('bay', 2), ('mill', 1)]
groups looked at later: [('bay', []), ('mill', [])]
```

- `batched(rows, 1000)` cuts any iterable into tuples of at most 1000. The last one may be shorter; `strict=True` makes
  that an error. It is the tool for sending rows to a database or a service in portions.
- `pairwise(counts)` gives each item with its successor. Here it calculates the change from year to year.
- `islice(rows, 10)` is `rows[:10]` for things without square brackets. The ten items are then **used up**.
- `chain(a, b)` joins iterables end to end, and `count(100)` counts without end.
- `groupby(rows, key=...)` is not `GROUP BY` from SQL. It splits the sequence wherever the key changes.

`groupby` needs sorted input to give one group per key, and sorting puts everything in memory, which is what you
wanted to avoid. For totals, use a dictionary or a `Counter`: it needs one entry per site, in any order of rows. Keep
`groupby` for data that already arrives in order, such as a log by day. And use each group before you ask for the
next. The groups share one belt, so in the last line above they had all been emptied by the time we looked.

### The repaired script

[fixed.py](fixed.py) reads line by line and does everything in **one pass**:

```python
def read_sightings(path: Path) -> Iterator[Sighting]:
    """Read the file line by line. The result can be used once."""
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            yield Sighting(row["site"], row["bird"], int(row["count"]))


def main() -> None:
    per_site: Counter[str] = Counter()
    rare: list[str] = []
    for sighting in read_sightings(Path(sys.argv[1])):
        per_site[sighting.site] += sighting.count
        if sighting.bird in RARE:
            rare.append(f"{sighting.bird} ({sighting.site})")
```

```bash
uv run python lessons/12-iterators-generators/fixed.py lessons/12-iterators-generators/sightings.csv
```

```text
north bay: 8
old mill: 8
south marsh: 2
rare birds: osprey (north bay)
```

There is no longer a variable that holds the generator. It is created in the `for` line, and nobody can use it a
second time by mistake. The `csv` module and the arguments of `open` are the business of lesson 15.

### When a list is better

A generator does not make a program faster by itself. [speed.py](speed.py) sums the same numbers from a list and from
a generator:

```bash
uv run python lessons/12-iterators-generators/speed.py
```

```text
       10 items: the generator takes 1.8 times as long as the list
     1000 items: the generator takes 0.8 times as long as the list
  1000000 items: the generator takes 0.9 times as long as the list
```

We ran it several times. For ten items the generator took 1.3 to 2.4 times as long, because pausing and resuming has a price.
For a thousand, the result swung between 0.8 and 1.5. For a million the generator was a little faster each time, since the
list first has to find room for a million numbers. None of this decides anything. So choose by need, not by speed. If you want the length, a second pass, an index, a sort, or a look at the data while debugging, and it fits in
memory, take a list. Most data in most programs fits in memory.

## Let the tools find it

We gave the draft to ruff with every rule family that might apply:

```bash
uv run ruff check --isolated --select B,C4,RUF,SIM,PERF lessons/12-iterators-generators/draft.py
```

```text
All checks passed!
```

Nothing. A second pass over a generator is legal, `groupby` cannot know whether you sorted, and `readlines()` is a
normal method. Type hints help a little. [length.py](length.py) has a function that promises an `Iterator[str]`, then
loops over the result twice, then asks for its length:

```bash
uv run ty check --output-format concise lessons/12-iterators-generators/length.py
```

```text
lessons/12-iterators-generators/length.py:14:11: error[invalid-argument-type] Argument to function `len` is incorrect: Expected `Sized`, found `Iterator[str]`
Found 1 diagnostic
```

The checker refuses `len()`, because the type has no length. It accepts the second loop, which prints nothing. Still,
the annotation is worth writing. `Iterator[str]` tells a reader "once", and `list[str]` tells them "as often as you
like". What finds the fault for certain is a test whose data has mixed-up sites and one rare bird.

## Design guidance

- **Accept `Iterable`, return something precise.** A parameter of type `Iterable[Sighting]` takes lists and generators,
  so loop over it once. If you need two passes, say `Sequence`, or start with `rows = list(rows)`.
- **Create the generator where you use it.** `for row in read(path)` cannot be reused. A variable called `rows` can.
- **Combine passes.** One loop that feeds three totals beats three loops over the same file.
- **Name the cost in the docstring.** "Reads line by line; use once" or "Returns a list; loads the file".
- **Keep the resource inside the generator** that reads from it, as `with` around `yield`.
- **Check arguments in an ordinary function,** and let it return the generator.
- **Do not send values into generators.** You may meet `send()` and `throw()` in old code. For two-way work, a class
  or `async` (lesson 17) is clearer.

## Reviewing AI-written generators

1. Find every generator that has a **name**. Count the places that use the name. More than one is suspicious.
2. In every function with `yield`, look for `read()`, `readlines()`, `list(`, `sorted(`. Is it lazy at all?
3. Is there a `groupby`? Where is the sort by the same key?
4. Does a `with` block `return` something lazy that still needs the open file?
5. Is a `try` around the call, although the errors come from the loop?
6. Would an empty result look like good news, such as "rare birds: none" or "0 errors"?

Do not ask for "a more efficient version". Ask for evidence: *"Show with tracemalloc that peak memory stays the same when the input file
is ten times as long, and add a test in which the rows of one site are not next to each other."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| The second total is 0, or a list is empty | The generator was used before | One pass, or `rows = list(rows)` |
| Totals per group are too small | `groupby` on unsorted rows, collected in a dictionary | `Counter`, or sort first |
| Memory use did not go down | `readlines()` or `list()` inside the "lazy" part | Loop over the file itself |
| `ValueError: I/O operation on closed file` | A generator returned from inside `with` | `yield` inside the block |
| `RuntimeError: generator raised StopIteration` | `next(rows)` inside a generator found nothing left | `next(rows, None)`, then test for `None` |
| Prints `<generator object ...>` | Printed the belt, not the plates | `print(list(rows))` while testing |
| A `try` does not catch the error | The body runs in the loop, not at the call | Put the `try` around the loop |
| Items go missing after `in`, `zip` or `islice` | They take items from the iterator | Work on a list |

## Break it, then fix it

[broken.py](broken.py) shows the volunteer a preview of the first three rows and then imports the file, which has
seven rows and 18 birds:

```bash
uv run python lessons/12-iterators-generators/broken.py
```

```text
Preview:
   north bay robin 3
   old mill wren 2
   north bay osprey 1
imported 4 rows, 12 birds
```

Three rows are missing from the import. An assistant proposes `list(rows)` right after `read_rows`. That gives the
right answer. Find a repair that also works for a file larger than memory.

<details>
<summary>Hint</summary>

`islice` took three rows off the belt. You still know them if you keep them. Which helper puts two sequences one
behind the other?

</details>

<details>
<summary>Solution</summary>

```python
from itertools import chain, islice

rows = read_rows(Path(__file__).with_name("sightings.csv"))
preview = list(islice(rows, 3))
for row in preview:
    print("  ", row["site"], row["bird"], row["count"])

imported = [int(row["count"]) for row in chain(preview, rows)]
```

Only three rows are kept, and `chain` serves them first. Opening the file a second time is just as good, and even
simpler to read. You will also see `itertools.tee`, which makes two iterators from one. It has to remember every row
that one copy has seen and the other has not. If you run through the first copy completely, that is the whole file.

</details>

## The story so far

The script now needs the same small amount of memory for this year's file and for all the years together, and the
osprey is in the report. It still trusts every row: a count of "many" stops the import with an error in the middle of
the file. Lesson 13 is about what to do then.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| List | Length, index, sort, several passes, easy debugging | Memory for everything, a wait before the first item |
| Generator | Constant memory, first result at once, can stop early | One pass, no length, errors appear later |
| Pipeline of small generators | Each stage can be tested alone | The order of events is harder to follow |
| `groupby` | No memory per group | Correct only on sorted input |
| One pass for all totals | The file is read once | One loop does several jobs |

## Check yourself

**1. Why can you loop over a list twice, but not over a generator?**

<details>
<summary>Answer</summary>

`iter()` on a list makes a new iterator that starts at the front. `iter()` on a generator returns the generator
itself, which stands where the last loop left it.

</details>

**2. `rows = load("no-such-file.csv")` runs without an error, though `load` starts with `open(...)`. How is that
possible?**

<details>
<summary>Answer</summary>

`load` contains a `yield`. The call only creates a generator. The body, including `open`, runs at the first `next()`,
usually in a `for` loop further down.

</details>

**3. A colleague adds `print(len(list(rows)))` to check something, and the report below it becomes empty. Why?**

<details>
<summary>Answer</summary>

`list(rows)` took everything from the generator. The report gets what is left, which is nothing. The harmless-looking
debugging line changed the program.

</details>

**4. When is `groupby` right for totals per day?**

<details>
<summary>Answer</summary>

When the rows are known to arrive in order of the day, for example from a log or from a query with `ORDER BY`. It then
needs memory for one group at a time. Otherwise use a `Counter` or a dictionary.

</details>

**5. A function has `yield` in it. Does that prove that it uses little memory?**

<details>
<summary>Answer</summary>

No. It may have collected everything before the first `yield`. In our measurement such a function needed over a hundred
times the memory of one that reads line by line. Read the body, or measure the peak with `tracemalloc`.

</details>

**6. You need the largest and the smallest count from a generator. `max(rows)` and then `min(rows)`?**

<details>
<summary>Answer</summary>

`min` would find nothing left and raise a `ValueError`. Either make a list, if it fits, or keep both values in one
loop.

</details>

## Key points

- `for` calls `iter()` once and `next()` until `StopIteration`.
- A generator can be used once. A second pass gives nothing, without an error.
- `yield` alone saves no memory. Look at what the function collects before it.
- `groupby` joins neighbours only. For totals, use a `Counter`.
- A generator's body, its checks and its clean-up run when somebody asks, not when you call it.
- Take a list when the data fits in memory and you need it more than once.

## Read more

- [Functional programming HOWTO: iterators and generators](https://docs.python.org/3/howto/functional.html#iterators)
- [itertools](https://docs.python.org/3/library/itertools.html)
- [Yield expressions in the language reference](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [PEP 798: unpacking in comprehensions](https://peps.python.org/pep-0798/)

To check everything in this lesson automatically: `bash lessons/12-iterators-generators/verify.sh`

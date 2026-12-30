# 23. Performance: measure first, then change one thing

[Previous: Debugging and logging](../22-debugging-logging/README.md) | [Course home](../../README.md) | [Next: Security](../24-security/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 06 and 12; lesson 21 for the tests that protect a change

**After this lesson you can** find the slow line of a program with the profilers of Python 3.15; read a profile table
and a flame graph; say which popular tricks still help and which never did; and tell a real improvement from an
"optimisation" that is slower, or fast and wrong.

## In plain words

Four runners carry a baton round the track, and the team is too slow. The coach watches and has a theory: the second
runner looks tired. She buys him lighter shoes. The team is as slow as before.

Then somebody takes a stopwatch and writes down four times. Runners one, two and four need twelve seconds each. The
third needs seventy, because he runs round the outside of the stadium. New shoes will not help. He needs a different
**route**.

Two things follow. The time of a relay is mostly the time of its slowest part, so work on any other part is wasted, however
clever it is. And you cannot see which part that is by looking; the runner who looks tired is not the one who takes long.

One more rule of the race matters. The baton has to arrive. A team that drops it and crosses the line first has not
won. A faster program with a different answer is not a faster program.

## Words you will meet

| Word | Meaning |
|---|---|
| Profiler | A tool that shows where a program spends its time |
| Sampling profiler | Looks at the running program many times per second and counts what it sees |
| Tracing profiler | Records every single function call |
| Hot spot | The small part of the code that takes most of the time |
| Flame graph | A picture of a profile: the wider a bar, the more time |
| Benchmark | A repeated, comparable measurement of a small piece of code |
| Baseline | The measurement before the change |
| Linear, quadratic | Twice the data takes twice as long, or four times as long |
| Cache hit | A question whose answer is already stored |
| Lazy import | An import that loads the module only when it is first used |

## The problem

At the end of the count, a script adds up 20,000 rows. It cleans the names, because volunteers type extra spaces, adds
the counts per bird, and collects the rows with a name nobody knows, so that a person can check them. From
[before.py](before.py):

```python
def clean(name):
    return " ".join(name.split()).lower()


def summarise(rows, species):
    """Return the total for each known bird, and the rows that name an unknown one."""
    totals = {}
    unknown = []
    for _, bird, count in rows:
        name = clean(bird)
        if name in species:
            totals[name] = totals.get(name, 0) + count
        else:
            unknown.append(name)
    return totals, unknown
```

With last year's 2,000 rows it was quick enough. Next year there will be 200,000. Which line would you change?

## The first draft

The prompt, with those two functions pasted below it:

> summarise() takes far too long with 20,000 rows. Make it fast. Here are clean() and summarise().

The answer began: "The main costs are repeated string cleaning, dict lookups and list growth. Optimised to O(n):". From
[draft.py](draft.py):

```python
@lru_cache(maxsize=None)
def clean(name):
    return " ".join(name.split()).lower()


def summarise(rows, species):
    """Return the total for each known bird, and the rows that name an unknown one."""
    totals = defaultdict(int)
    unknown = set()
    add_unknown = unknown.add
    for _, bird, count in rows:
        name = clean(bird)
        if name in species:
            totals[name] += count
        else:
            add_unknown(name)
    return totals, unknown
```

A cache, a `defaultdict`, a set, a method looked up once outside the loop: it reads like a list of good advice. Run both
versions:

```bash
uv run python lessons/23-performance/before.py
uv run python lessons/23-performance/draft.py
```

```text
98524 birds counted, 191 rows to check by hand
98524 birds counted, 30 rows to check by hand
```

[compare.py](compare.py) times three versions on the same rows. The third is ours, and comes later:

```bash
uv run python lessons/23-performance/compare.py
```

```text
before     1.0 times as fast, 191 unknown rows
draft      1.0 times as fast, 30 unknown rows
fixed     76.5 times as fast, 191 unknown rows
```

Over several runs the draft was between 0.6 and 1.2 times as fast as the original, and ours between 45 and 83 times. So the
draft gained nothing, and was sometimes slower. And 161 rows have
disappeared. What did the assistant get wrong, and what would you have had to tell it?

<details>
<summary>What is wrong with it</summary>

1. **The slow line is still there.** `species` is a list. `name in species` compares names one after the other, up to
   3,000 times per row. The prompt did not show what `species` is, and the answer did not ask.
2. **The results changed.** A set keeps each name once. The function promises the **rows** to check, and 191 rows became
   30 names. The `defaultdict` escapes to the caller too: just reading `totals["dodo"]` adds a dodo with a count of 0.
3. **The cache helps little and never forgets.** Most of these texts are different, because the spaces differ. It stores
   each of them until the program ends.
4. **Nothing was measured.** "Optimised to O(n)" is a claim about a list the assistant had never seen.

</details>

## How it works

### Ask the program where the time goes

Python 3.15 has a new package, `profiling`, with two profilers. The first, `profiling.sampling`, is also called Tachyon.
It starts your program and looks at it from outside, 1,000 times per second, noting which line is running:

```bash
uv run python -m profiling.sampling run --limit 6 --no-summary lessons/23-performance/before.py
```

```text
98524 birds counted, 191 rows to check by hand
Captured 901 samples in 0.90 seconds
Sample rate: 999.98 samples/sec
Error rate: 6.33
Profile Stats:
       nsamples   sample%  tottime (ms)    cumul%  cumtime (ms)  filename:lineno(function)
        697/697      82.7       697.000      82.7       697.000  before.py:14(summarise)
          30/36       3.6        30.000       4.3        36.000  data.py:16(report_rows)
         29/843       3.4        29.000     100.0       843.000  <frozen runpy>:87(_run_code)
          23/23       2.7        23.000       2.7        23.000  <frozen importlib._bootstrap_external>:1411(FileFinder._fill_cache)
          18/18       2.1        18.000       2.1        18.000  before.py:15(summarise)
          11/11       1.3        11.000       1.3        11.000  <frozen importlib._bootstrap_external>:152(_path_stat)
```

The columns:

- **nsamples** is written `direct/cumulative`. Direct: this line itself was running. Cumulative: it was running or waiting
  for something it had called.
- **sample%** is the direct share, and the table is sorted by it. This is where the time goes.
- **cumul%** is the cumulative share. A high value with a low direct share marks a line that hands the work on.
- **tottime** and **cumtime** are the same two as time. They are estimates from the counts, not measurements.
- **filename:lineno** is the best part: it names a **line**.

Line 14 of `before.py` has 83 per cent. It is `if name in species:`. The string cleaning, the dictionary and the growing
list, which the assistant named, reach
one or two per cent each.

An error rate of a few per cent is normal: those samples were dropped. A run of under a second gives rough figures, and yours will
differ from ours by some points. For the large picture that is enough.

### The same as a picture

`--flamegraph` writes an HTML page that you open in a browser:

```bash
mkdir -p .scratch23
uv run python -m profiling.sampling run --flamegraph -o .scratch23/profile.html lessons/23-performance/before.py
rm -r .scratch23
```

![A flame graph drawn from the profile of before.py. The top bar is the whole program, 100 per cent. Below it are three bars: summarise with 87 per cent, report_rows with 5, start-up and imports with 8. Below summarise, the line "if name in species" takes 83 per cent, and its other lines, with clean, 4.](images/flame.png)

Each bar is a function, or a line. Width is time. In Python's page the whole program is at the top, and what a bar called
hangs **below** it. The order from left to right means nothing; it is not a time line. Look for a **wide bar with nothing
wide below it**: there the time is really spent. A click zooms into a bar. Many other tools draw the picture the other way
up, with the program at the bottom, like flames.

Useful options, all checked against version 3.15:

| Option | What it is for |
|---|---|
| `attach -d 30 PID` | Watch a running process for 30 seconds; lesson 22 explains the rights it needs |
| `--mode cpu` | Count only while the program computes, not while it waits |
| `--heatmap` | Your source code, with a colour for each line |
| `-a` | All threads, not only the main one |

The default mode is `wall`, real time, and includes waiting for a server or a disk. If a function is wide in `wall` and
missing in `cpu`, it waits. A faster algorithm will not help it; lesson 17 will.

### The profiler that misled us

The other one, `profiling.tracing`, is the old `cProfile` under a new name. It records every call:

```bash
uv run python -m profiling.tracing -s tottime lessons/23-performance/before.py | head -n 12
```

```text
98524 birds counted, 191 rows to check by hand
         496593 function calls (496552 primitive calls) in 1.571 seconds

   Ordered by: internal time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.461    0.461    0.653    0.653 before.py:8(summarise)
    60000    0.234    0.000    0.395    0.000 random.py:245(_randbelow_with_getrandbits)
    40000    0.171    0.000    0.522    0.000 random.py:335(randint)
        1    0.114    0.114    0.864    0.864 data.py:10(report_rows)
   100000    0.100    0.000    0.100    0.000 {built-in method _operator.index}
```

Compare. Sampling gave `summarise` 87 per cent of the time. Here it has 0.46 of 1.57 seconds, about 30 per cent, and
making the test data (`report_rows`, `cumtime` 0.86) looks like the larger problem. Same program, opposite advice.

The reason is the price of recording. A note is made at every call and every return, so code with 100,000 tiny calls pays
100,000 times, and a long search inside one call pays once. The table also names functions, never lines, and `in` is not a
function call, so the real culprit is not mentioned.

Use sampling to find out **where** the time goes. Use tracing for the one thing sampling cannot tell: **how often** something
is called. `ncalls` 60,000 where you expected 20 is a finding.

### Change the route, not the shoes

[fixed.py](fixed.py) adds one line and leaves the rest alone:

```python
    known = frozenset(species)
    ...
        if name in known:
```

A list has to be searched from the front. A set works out a number from the text, its hash, and looks in one place. Here is
how the two compare as they grow. The name we look for is the last one in the list:

```bash
for n in 10 1000 10000; do
  for shape in "[f'species {i}' for i in range($n)]" "{f'species {i}' for i in range($n)}"; do
    uv run python -W ignore -m timeit -s "birds = $shape; name = 'species ' + str($n - 1)" "name in birds"
  done
done
```

```text
1000000 loops, best of 5: 221 nsec per loop
5000000 loops, best of 5: 48.9 nsec per loop
5000 loops, best of 5: 19.3 usec per loop
5000000 loops, best of 5: 46.7 nsec per loop
2000 loops, best of 5: 174 usec per loop
5000000 loops, best of 5: 53.1 nsec per loop
```

The list grows with the data: 0.2, 19, 174 microseconds. The set stays at about 50 nanoseconds, whatever its size. A trick makes a program 10 or
30 per cent faster. A better algorithm makes it as many times faster as you have data, and the gap **grows**. Make the set
once, outside the loop. `if name in set(species)` inside it builds 3,000 entries for every row and is worse than the list.

Questions that find most slow programs: is there a search in a list inside a loop? Does each step copy everything so far?
Is a file, a database or a server asked once per row?

### timeit, and how to fool yourself with it

`timeit` runs a small piece many times and shows the best round. The best, because other programs on the machine can only
make a round slower. What stands in `-s` runs once per round and is not measured. That is a trap. How long does it take to
sort 1,000 random numbers?

```bash
uv run python -m timeit -s "import random; birds = [random.random() for _ in range(1000)]" "birds.sort()"
uv run python -m timeit -s "import random; birds = [random.random() for _ in range(1000)]" "sorted(birds)"
```

```text
50000 loops, best of 5: 5.42 usec per loop
5000 loops, best of 5: 95.7 usec per loop
```

It seems that `sort` is 18 times as fast as `sorted`. It is not. `birds.sort()` sorts the list in place, so the first pass
does the work and the other 49,999 sort a list that is already in order. `sorted` makes a new list and has to work each
time.

The general question is: **does each pass do the same work as in real life?** Watch for data changed by the first pass, a
cache that is full after it, data far smaller than yours, and a result that is computed only once because it is constant.
Repeat a comparison three times. If the winner changes, there is none.

### Do you have to avoid `+=` for text?

"Never build text with `+=` in a loop, use `join`" is in every list of tips. We measured 50,000 lines.
[strings.py](strings.py), as multiples of the first way:

```bash
uv run python lessons/23-performance/strings.py
```

```text
join of a list           1.0
join of a generator      1.5
+= on a local name       1.9
+= on an attribute     777.9
```

On a local name, `+=` took about twice as long, which hardly ever matters. CPython notices that nobody else uses the text and
extends it in place. With `self.text += line` the object holds the text as well, so each step copies everything written so
far. In our runs it took 600 to 1,000 times as long, and the factor grows with the number of lines. The code
looks the same. Whether it is fast depends on **who else holds the text**.

The advice therefore stands, with a better reason. `join` is always fast. `+=` is fast as long as nobody touches the
conditions, and the shortcut belongs to CPython, not to the language. Note the second line too: giving `join` a generator to
"save memory" is slower, because `join` first makes a list of it anyway.

### Small tricks, by size

[tricks.py](tricks.py) goes through 100,000 numbers in five ways. Again the first line is 1:

```bash
uv run python lessons/23-performance/tricks.py
```

```text
comprehension              1.00
loop                       1.15
comprehension_that_calls   1.16
add_in_a_loop              0.48
built_in_sum               0.05
```

In four runs the loop needed between 0.9 and 1.4 times as long as the comprehension, so it even won once. Choose a
comprehension because it reads well, not to be faster. A function call for each number cost 1.2 to 1.8 times. That is a price for a loop that runs millions of
times, and no reason to put everything into one long function elsewhere.

The last two lines matter more: `sum` was 9 to 20 times as fast as adding in a loop. The loop inside `sum` is written in C.
This is the principle behind libraries such as NumPy and Polars: you hand over a whole column at once, and the loop runs in
compiled code on tightly packed numbers. They are not part of this course's environment, so we measured nothing. The
condition is that the work stays inside. Going through such a column with a Python `for` is often slower than a plain list.
Look in this order: a built-in function, then `collections`, `itertools` and `heapq`, then a library.

### A cache is a bet

`functools.cache` stores each answer. [cache_cost.py](cache_cost.py) uses it for `clean`:

```bash
uv run python lessons/23-performance/cache_cost.py
```

```text
100 names, asked 1,000 times each   with a cache: 0.2 times the time
100,000 names, asked once each      with a cache: 3.5 times the time
```

If the same questions return, it wins. If each is new, it costs about three times as much as no cache, because every answer is
stored and none is used. Before you add one, answer three questions. How often does the same question come back? May an old
answer be given? What does it hold on to? `cache` never forgets; `lru_cache(maxsize=1000)` does. And never cache a function
that returns a list or a dictionary: every caller gets the same object, and one of them will change it (lesson 05).

### Memory

`tracemalloc` counts the memory that Python objects use. [memory.py](memory.py):

```bash
uv run python lessons/23-performance/memory.py
```

```text
Sighting             kept   9.6 MB, peak   9.6 MB
SlimSighting         kept   5.6 MB, peak   5.6 MB
sum of a list        kept   0.0 MB, peak   4.0 MB
sum of a generator   kept   0.0 MB, peak   0.0 MB
most memory from line 33
```

`Sighting` is a data class, and `SlimSighting` is the same with `@dataclass(slots=True)`. Slots replace the small
dictionary each object carries by fixed places. That saves 40 per cent here, and a misspelled attribute becomes an error.
It pays when you have a hundred thousand objects, not ten. The next two lines show a generator (lesson 12): it holds one
number at a time. The last one comes from `take_snapshot()`, which names the line that asked for the most memory. This is
how you find a leak: take two snapshots and compare them.

### Starting faster

A command line tool that shows its help after half a second feels slow, and nearly all of that time is `import`.
[eager.py](eager.py) and [lazy.py](lazy.py) differ in one word. Both load `httpx`, a library for web requests, and
`--help` does not need it:

```python
lazy import httpx
```

```bash
uv run python lessons/23-performance/startup.py
```

```text
eager.py --help  28.8 times an empty program
lazy.py --help    3.1 times an empty program
```

`lazy import`, new in Python 3.15, loads the module when its name is first used. `python -X importtime file.py` lists what
each import costs, so measure before you decorate every line. There is a price: a missing package is reported at first use and
not at the start, and lesson 21 shows a surprise with tests.

### When to stop

Decide the goal before you begin: "20,000 rows in under a second". When you reach it, stop. Suppose reading the
file takes 80 per cent of the time and your function 20. Even if you make the function infinitely fast, the program needs 80 per cent
of its time. Profile again after each improvement: the slowest part is now a different one.

## Let the tools find it

Ruff has a family called PERF:

```bash
uv run ruff check --isolated --select PERF,C4 --output-format concise lessons/23-performance/before.py lessons/23-performance/draft.py lessons/23-performance/tricks.py
```

```text
lessons/23-performance/tricks.py:19:9: PERF401 Use a list comprehension to create a transformed list
Found 1 error.
```

It complains about a loop that costs next to nothing, and says nothing about the search that makes a function 50 times
slower. A linter sees patterns and does not know how long your list is. For speed, the tool is the profiler, and for the
lost 161 rows it is a test:

```python
assert draft.summarise(rows, species) == before.summarise(rows, species)
```

The slow version is the best specification a fast version can have. Keep it in the tests.

## Design guidance

- **Write it clearly first.** Clear code is easier to make fast than clever code is to make right.
- **Choose the collection for the question you ask it.** "Is it in there?" wants a set, "what belongs to it?" a dictionary.
- **Measure with real sizes.** Everything is fast with ten rows.
- **Change one thing, measure, keep it or undo it.** A change that brings nothing goes out again, however elegant.

## Reviewing an AI "optimisation"

1. Where is the measurement before and after? Without both, it is a rewrite.
2. Is the result the same? Compare old and new on real data, including order, duplicates and types.
3. Is the slow line changed, or only its neighbours?
4. Does it claim a class such as O(n)? Which collection stands behind each `in`?
5. For each cache: how often does it hit, what does it hold, and can an answer become old?
6. Has it added threads for work that computes? With the usual Python only one thread computes at a time (lesson 18).

A follow-up prompt that names a property to prove: *"Here is the profile. Change only the line with the largest direct share.
Then write a test that both versions return equal results for these rows, including repeated unknown names."*

Paste the table. An assistant without a profile guesses from the look of the code, as the coach did.

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Twice the data, four times the time | A search or a copy inside a loop | A set or dictionary; build once |
| Faster, but fewer results | A set where duplicates mattered | Compare with the old version |
| A benchmark that is too good | The first pass did the work for all others | Fresh data in each pass |
| Two profilers disagree | Tracing makes many small calls look expensive | Believe sampling for time, tracing for counts |
| Memory grows for days | An unlimited cache | `lru_cache(maxsize=...)` |

## Break it, then fix it

[broken.py](broken.py) looks for the same bird in two rows that follow each other:

```bash
uv run python lessons/23-performance/broken.py
```

```text
seen twice in a row: 6
```

An assistant suggests a cache for `clean`. Profile the program, find the line, and say what happens to the time when the
number of rows doubles. Then repair it and check that the answer is still 6.

<details>
<summary>Hint</summary>

```bash
uv run python -m profiling.sampling run --limit 3 --no-summary lessons/23-performance/broken.py
```

Look at the line with the largest share. How many elements does it copy, and how often?

</details>

<details>
<summary>Solution</summary>

Line 16, `rows = rows[1:]`, takes over 80 per cent. It copies the whole rest of the list to step forward by one, 20,000
times. Twice the rows means four times the time. A cache for `clean` would not touch it.

Walk along the list instead of cutting it:

```python
from itertools import pairwise


def repeats(rows):
    return sum(clean(first[1]) == clean(second[1]) for first, second in pairwise(rows))
```

`pairwise` hands out neighbours without copying. `sum` counts the `True` values, because `True` is 1. The version is shorter,
too, as better algorithms often are.

</details>

## The story so far

The summary handles 20,000 rows in a fraction of the time, with one changed line and all 191 rows to check. We know where the
rest of the time goes and have decided to leave it. The bird count is correct, observable and fast enough. Soon strangers
will be able to reach it, and not all of them come to count birds. That is lesson 24.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Sampling profiler | Names the line, hardly disturbs the program | Estimates; short programs give few samples |
| Set instead of list | Fast search at any size | Memory; no duplicates, no order |
| Cache | Repeated questions are free | Memory, old answers, slower when nothing repeats |
| Lazy imports | A quick start | Missing packages are noticed later |
| A compiled library | Much faster for whole columns | A dependency, and a different way of thinking |

## Check yourself

**1. A profile shows `load` with `2/900` samples. Where do you look?**

<details>
<summary>Answer</summary>

Not in `load` itself. It was running in 2 samples and waiting for others in 898. Look at what it calls, below it in the flame
graph.

</details>

**2. `for name in names: if name in known: ...` with two lists of 1,000. What happens at 10,000 each?**

<details>
<summary>Answer</summary>

About 100 times the time: ten times as many searches, each ten times as long. With `known` as a set it is about ten times.

</details>

**3. An assistant adds `@cache` to a function that reads the current temperature. What do you say?**

<details>
<summary>Answer</summary>

It will be measured once and the same answer given until the program ends. A cache is only right for answers that depend on
nothing but the arguments.

</details>

**4. `self.report += line` is slow and `report += line` is not. Why?**

<details>
<summary>Answer</summary>

CPython can extend a text in place only if nothing else refers to it. The object refers to its attribute, so every step makes a
full copy.

</details>

## Key points

- Profile first. The slow line is rarely the one that looks slow.
- `profiling.sampling` says where the time goes, down to the line. `profiling.tracing` says how often something is called.
- A better algorithm beats every trick, and the gap grows with the data.
- A benchmark must do the same work on each pass. Repeat it before you believe it.
- `+=` on an attribute copies everything each time. `join` never does.
- Compare the results of the old and the new version. Fast and wrong is wrong.

## Read more

- [profiling.sampling](https://docs.python.org/3/library/profiling.sampling.html)
- [profiling.tracing](https://docs.python.org/3/library/profiling.tracing.html)
- [timeit](https://docs.python.org/3/library/timeit.html)
- [tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
- [PEP 799: a package for the profilers](https://peps.python.org/pep-0799/)
- [How long operations on built-in collections take](https://wiki.python.org/moin/TimeComplexity)

To check everything in this lesson automatically: `bash lessons/23-performance/verify.sh`

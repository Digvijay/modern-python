# 04. Control flow and comprehensions

[Previous: Names, values and operators](../03-names-values-operators/README.md) | [Course home](../../README.md) | [Next: Functions](../05-functions/README.md)

**Time:** 60 to 75 minutes | **You need:** lesson 03

**After this lesson you can** read every kind of loop and condition in Python; turn an index loop into the form
other Python developers expect, and back; read a comprehension without guessing; and find the places where a
loop quietly skips something.

## In plain words

At an archaeological dig, somebody shovels earth into a sieve and shakes it. Soil falls through, and pottery
stays. The person with the sieve does not number the grains. They take what comes, one shovel after the other,
and a rule decides what stays: the size of the holes.

That is how Python likes to work through data. You do not say "go to place 0, then to place 1". You say "for
each of these, keep it if it passes, and write down this about it".

Two things can go wrong at a sieve. If somebody picks pieces out of the heap while another person is still
shovelling through it from left to right, the heap slides and some pieces are never looked at. And if no earth
arrives at all, the sieve reports "nothing suspicious found". That is true, and it does not mean the site was
examined.

Both mistakes exist in Python, they look harmless, and they produce no error message.

## Words you will meet

| Word | Meaning |
|---|---|
| Iterable | Anything a `for` loop can walk through: a list, text, a dictionary, a file |
| Iteration | One pass through the body of a loop |
| Comprehension | A loop written as an expression that builds a list, set or dictionary |
| Generator expression | The same with round brackets: it hands out one value at a time and stores none |
| Filter | A condition that decides which items stay |
| Short-circuit | Stopping as soon as the answer is certain |
| Vacuous truth | "All of them passed" is true when there are none |
| Pattern matching | Choosing a branch by the shape of a value, with `match` |

## The problem

The bird count has a list of sightings per site, and a ranger who looks after each site. The evening script
drops the empty sightings, prints who looks after what, and lists the sites that have been completely checked.

This evening the report shows a plover that nobody saw. The woods are missing from the overview, and yet they
appear as "fully checked". Nobody has been to the woods.

## The first draft

The prompt:

> For each site we have sightings as (bird, count, checked), and one ranger per site. Drop the sightings with
> count zero, print each site with its ranger and its birds, and list the sites where every sighting has been
> checked.

The answer, from [draft.py](draft.py):

```python
sites = {
    "dunes": [("gull", 4, True), ("tern", 0, True), ("plover", 0, True), ("curlew", 7, True)],
    "reeds": [("bittern", 1, False), ("heron", 2, True)],
    "woods": [],
}
rangers = ["Ana", "Ben"]

for sightings in sites.values():
    for sighting in sightings:
        if sighting[1] == 0:
            sightings.remove(sighting)

for site, ranger in zip(sites, rangers):
    birds = ", ".join(bird for bird, _, _ in sites[site])
    print(f"{site} ({ranger}): {birds}")

ready = [site for site, sightings in sites.items() if all(checked for _, _, checked in sightings)]
print("fully checked:", ", ".join(ready))
```

```bash
uv run python lessons/04-control-flow-comprehensions/draft.py
```

```text
dunes (Ana): gull, plover, curlew
reeds (Ben): bittern, heron
fully checked: dunes, woods
```

The author knows Python well: it uses `zip`, `all` and a comprehension. Compare the output with the data and
find three faults.

<details>
<summary>What is wrong with it</summary>

1. **It removes items from the list it is walking through.** The plover, count 0, comes right after the tern.
   When the tern goes, the plover moves into its place and is never looked at.
2. **`zip` stops at the shorter list.** There are three sites and two rangers, so the woods vanish.
3. **`all(...)` of nothing is `True`.** The woods have no sightings, so none of them is unchecked.

</details>

## How it works

### Deciding: `if`, `elif`, `else`

```python
if count == 0:
    size = "none"
elif count < 5:
    size = "few"
else:
    size = "flock"
```

There are no brackets around the condition, a colon after it, and `elif` is one word. The first condition that
holds wins, and the rest is not looked at. A body may not be empty; `pass` is the statement that does nothing.

For a choice between two **values**, use the one-line form from lesson 03:
`size = "flock" if count >= 5 else "few"`. For more than two, prefer the long form.

Leaving early keeps code flat. Three nested `if` blocks are harder to read than three lines of the form
`if not birds: return`, followed by the real work without indentation.

### Repeating: `for` walks over things

[loops.py](loops.py) contains the forms you will meet every day:

```python
for bird in birds:
    print(bird, end=" ")
print()

for number, bird in enumerate(birds, start=1):
    print(f"{number}. {bird}")

for bird, count in zip(birds, counts, strict=True):
    if count == 0:
        continue
    print(bird, count)

print(list(range(4)), list(range(2, 5)), list(range(10, 0, -3)))

for bird, count in {"gull": 4, "tern": 0}.items():
    print(bird, count)
```

```bash
uv run python lessons/04-control-flow-comprehensions/loops.py
```

```text
gull tern plover 
1. gull
2. tern
3. plover
gull 4
plover 7
[0, 1, 2, 3] [2, 3, 4] [10, 7, 4, 1]
gull 4
tern 0
0 1 2 
next: Ana
next: Ben
the loop variable is still here: tern
```

| You want | You write |
|---|---|
| Each item | `for bird in birds:` |
| Each item with its number | `for number, bird in enumerate(birds):` |
| Two lists side by side | `for bird, count in zip(birds, counts, strict=True):` |
| Something five times | `for _ in range(5):` |
| The keys of a dictionary | `for bird in counts:` |
| Keys and values | `for bird, count in counts.items():` |
| Backwards, or in order | `for bird in reversed(birds):`, `for bird in sorted(birds):` |
| The lines of a file | `for line in file:` |
| As long as something is true | `while waiting:` |

`range(2, 5)` includes the start and leaves out the end, so `range(5)` gives five numbers, 0 to 4. `continue`
goes on with the next item, and `break` leaves the loop.

Three lines of the output need a word. `0 1 2` comes from a loop whose body says `number += 10`. That has no
effect on the next round: `for` simply binds the name to the next item. If you come from C# or Java, you may
want to skip ahead by changing the counter. In Python, use `while` for that. The two `next:` lines come from a
`while` loop that takes items off a list until it is empty. And the last line shows that the loop variable
outlives the loop, because a loop has no scope of its own.

Python has no `do ... while`. The usual form is `while True:` with a `break` in the middle. It has no labels
either: to leave two nested loops at once, put them in a function and `return`.

### `else` on a loop

A loop can have an `else` as well, which few people expect. From [search.py](search.py):

```python
def report(birds):
    for bird in birds:
        if bird == "owl":
            print("found an owl")
            break
    else:
        print("looked at all of them, no owl")
```

```bash
uv run python lessons/04-control-flow-comprehensions/search.py
```

```text
found an owl
looked at all of them, no owl
looked at all of them, no owl
```

The `else` belongs to the `for`, as its indentation shows. Read it as "**no break**": it runs when the loop
reached its end. The third line is a call with an empty list, where the loop ran zero times and still "reached
its end". You will meet this form in older code. In your own code a small function with `return` is clearer.

### `zip` and the missing ranger

[pairs.py](pairs.py) pairs three birds with two counts, first in the usual way, then strictly:

```bash
uv run python lessons/04-control-flow-comprehensions/pairs.py
```

```text
[('gull', 4), ('tern', 9)]
Traceback (most recent call last):
  File "/workspaces/modern-python/lessons/04-control-flow-comprehensions/pairs.py", line 5, in <module>
    print(list(zip(birds, counts, strict=True)))
          ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: zip() argument 2 is shorter than argument 1
```

Write `strict=True` whenever the lists are meant to have the same length. That is nearly always. The question
behind it is better still: why are there two lists? If a ranger belongs to a site, a dictionary
`{"dunes": "Ana"}` says so, and nobody can shift one list against the other by accident.

### Changing a list while walking through it

[removing.py](removing.py) begins with ten zeros and removes every zero:

```python
counts = [0] * 10
for count in counts:
    if count == 0:
        counts.remove(count)
print("zeros left in the list:", len(counts))
```

The second half of the program tries the same with a dictionary.

```bash
uv run python lessons/04-control-flow-comprehensions/removing.py
```

```text
zeros left in the list: 5
RuntimeError: dictionary changed size during iteration
```

Exactly half remain. A `for` loop over a list remembers a **position**. After each removal the remaining items
move up by one, and the loop goes on by one, so it steps over a neighbour every time.

![Step 1: the loop looks at position 1, which is tern with 0. Step 2: tern is removed and plover slides from position 2 to 1. Step 3: the loop goes to position 2, now curlew. Step 4: plover with 0 stays, nobody looked at it.](images/skipped.png)

This is unpleasant to test. If no two empty sightings stand next to each other, everything works. A dictionary
and a set notice the change and raise an error. A list carries on as if all were well.

The repair is not to remove, but to **keep**: build a new list of what should stay. That needs a comprehension.

### Comprehensions

A comprehension is a loop that builds a collection, written as one expression. These two do the same:

```python
kept = []
for bird, count in sightings:
    if count > 0:
        kept.append(bird.upper())

kept = [bird.upper() for bird, count in sightings if count > 0]
```

The result stands in front, which is good for reading later and confusing at first. Read it in this order:

![Read a comprehension from the for. Step 1: for takes one item after the other. Step 2: if lets it through or drops it. Step 3: the front part says what to keep of the item. Step 4: the brackets decide whether a list, a set or a dictionary is built.](images/reading-order.png)

[comprehensions.py](comprehensions.py) shows the family:

```python
print([bird.upper() for bird, count in sightings if count > 0])
print({bird for bird, count in sightings if count > 0} == {"gull", "plover"})
print({bird: len(bird) for bird, _ in sightings})
print(sum(count for _, count in sightings))

print(["many" if count > 5 else "few" for _, count in sightings])

days = [["gull", "tern"], ["owl"]]
print([bird for day in days for bird in day])
print([*day for day in days])

forms = [{"gull": 4}, {"gull": 6, "owl": 1}]
print({**form for form in forms})
```

```bash
uv run python lessons/04-control-flow-comprehensions/comprehensions.py
```

```text
['GULL', 'PLOVER', 'GULL']
True
{'gull': 4, 'tern': 4, 'plover': 6}
13
['few', 'few', 'many', 'few']
['gull', 'tern', 'owl']
['gull', 'tern', 'owl']
{'gull': 6, 'owl': 1}
```

| Form | Builds |
|---|---|
| `[x for x in items]` | A list |
| `{x for x in items}` | A set: every value once, in no promised order |
| `{key: value for x in items}` | A dictionary. A repeated key keeps the **last** value |
| `(x for x in items)` | A generator: no collection, one value at a time |

`sum(count for ...)` in the fourth line is a generator expression. As the only argument of a call it needs no
extra brackets. There is no "tuple comprehension"; write `tuple(x for x in items)`.

**Two places for `if`.** At the end it filters: items may disappear. In front, always with `else`, it chooses:
every item gives a value. The fifth line has four results for four items.

**Two `for` parts** stand in the same order as nested loops: outer first. That is the sixth line. The seventh
does the same with unpacking, which is **new in Python 3.15**: `[*day for day in days]` empties each list into
the result, and `{**form for form in forms}` merges dictionaries, where later ones win. On Python 3.14 both are
a syntax error, and some editors and type checkers do not know them yet.

A comprehension has its own scope: its `x` does not exist afterwards and does not overwrite an `x` outside. In
this it differs from a `for` loop.

### When a comprehension is too much

A comprehension answers "which collection do I want?". It stops being readable when it also tells a story. Use
a loop when one of these is true:

- It has more than one `for` **and** a condition, or does not fit in about two lines.
- You need `try`, a message, or a second result.
- You do not need the list. `[print(bird) for bird in birds]` builds a list of `None` to throw away.

And if you find yourself writing the same condition twice, give it a name: a function `is_wader(bird)` makes
both a loop and a comprehension shorter.

### Asking about a whole collection

From [questions.py](questions.py):

```python
counts = [4, 0, 7]
print(any(count > 5 for count in counts), all(count > 5 for count in counts))
print(sum(count > 0 for count in counts), "of", len(counts), "have birds")

birds = {"gull": 4, "plover": 7, "owl": 7}
print(max(birds.values()), max(birds, key=birds.get), max([], default="no birds"))
print("empty:", any([]), all([]), sum([]))
```

```bash
uv run python lessons/04-control-flow-comprehensions/questions.py
```

```text
True False
2 of 3 have birds
7 plover no birds
empty: False True 0
with a generator: 1
with a list: 1001
```

- **`any`** is "at least one", **`all`** is "every one".
- **`sum` of conditions counts**, because `True` is 1.
- **`max` and `min` take a `key`**: a function that says what to compare. `max(birds, key=birds.get)` walks over
  the names and compares their counts. With a tie, the first one wins, so the owl's equal count goes unnoticed.
- **An empty collection** is an error for `max`, unless you give a `default`. For `all` it is `True`.

`all([])` is a rule of logic, not a mistake: nobody failed. But "ready" usually means "there is something, and
all of it passed". [fixed.py](fixed.py) says both:

```python
ready = [site for site, sightings in sites.items() if sightings and all(checked for _, _, checked in sightings)]
```

The last two lines of the output count how many items were looked at when the very first of 1,001 gives the
answer. `any(is_big(n) for n in many)` asks once. `any([is_big(n) for n in many])` builds the whole list first
and asks 1,001 times. Two square brackets make the difference.

Run the repaired version:

```bash
uv run python lessons/04-control-flow-comprehensions/fixed.py
```

```text
dunes (Ana): gull, curlew
reeds (Ben): bittern, heron
woods (no ranger): nothing
fully checked: dunes
```

It keeps rangers in a dictionary, builds `seen` with a comprehension and leaves the original data as it was.

### A first look at `match`

`match` resembles `switch` and can do more: it compares the **shape** of a value and takes it apart. From
[first_match.py](first_match.py):

```python
def describe(command):
    match command.split():
        case ["add", bird, count]:
            return f"add {count} of {bird}"
        case ["list"] | ["ls"]:
            return "show everything"
        case []:
            return "nothing typed"
        case _:
            return "unknown command"
```

```bash
uv run python lessons/04-control-flow-comprehensions/first_match.py
```

```text
'add gull 4' -> add 4 of gull
'ls' -> show everything
'' -> nothing typed
'add gull' -> unknown command
```

The first case means "a list of three items whose first is `add`; call the others `bird` and `count`". `|` means
"or", `_` means "anything". Only one case runs, and there is no `break`. If you only compare one value with a
few constants, `if` or a dictionary is just as good. One warning for now: a plain name in a `case` **binds**, it
does not compare. [Lesson 11](../11-modelling-matching/README.md) shows how that goes wrong, and what `match` is
really good for.

## Java-style Python, and its Pythonic form

Code by people who know another language, and by assistants trained on it, often looks like this. It is
[java_style.py](java_style.py), and it is correct:

```python
i = 0
result = []
while i < len(birds):
    if counts[i] > 0:
        result.append(birds[i].upper())
    i = i + 1

total = 0
for i in range(0, len(counts)):
    total = total + counts[i]

found = False
for i in range(len(counts)):
    if counts[i] > 5:
        found = True
        break

longest = birds[0]
for i in range(1, len(birds)):
    if len(birds[i]) > len(longest):
        longest = birds[i]
```

[python_style.py](python_style.py) does the same:

```python
result = [bird.upper() for bird, count in zip(birds, counts, strict=True) if count > 0]
total = sum(counts)
found = any(count > 5 for count in counts)
longest = max(birds, key=len)
```

```bash
uv run python lessons/04-control-flow-comprehensions/java_style.py
uv run python lessons/04-control-flow-comprehensions/python_style.py
```

```text
['GULL', 'PLOVER', 'OWL'] 13 True plover
['GULL', 'PLOVER', 'OWL'] 13 True plover
```

The second version is shorter, but that is not the reason to prefer it. An index is one more thing that can be
wrong: off by one, used on the wrong list, or not increased. The first version also hides a decision. If
`counts` is shorter than `birds` it fails halfway with an `IndexError`, and if it is longer nobody notices.
`strict=True` states the assumption.

| You see | It usually means |
|---|---|
| `for i in range(len(x)):` with only `x[i]` inside | `for item in x:` |
| The same, and `i` is also printed | `for i, item in enumerate(x):` |
| The same, with `x[i]` and `y[i]` | `zip(x, y, strict=True)` |
| `result = []`, then only `append` in a loop | A comprehension |
| A `found` flag and `break` | `any(...)` |
| A `total` that grows in a loop | `sum(...)` |
| `if key in d.keys():` | `if key in d:` |
| `while i < n:` with `i += 1` | `for i in range(n):` |

An index is right when the **position** itself matters: comparing neighbours, or replacing items in place.

## Let the tools find it

Ruff's default rules find nothing in the draft. Two more specific rules do:

```bash
uv run ruff check --isolated lessons/04-control-flow-comprehensions/draft.py
uv run ruff check --isolated --select B905 --output-format concise lessons/04-control-flow-comprehensions/draft.py
uv run ruff check --isolated --preview --select B909 --output-format concise lessons/04-control-flow-comprehensions/draft.py
```

```text
All checks passed!
lessons/04-control-flow-comprehensions/draft.py:17:21: B905 `zip()` without an explicit `strict=` parameter
Found 1 error.
1 unsafe fix available with `--fix --unsafe-fixes`.
lessons/04-control-flow-comprehensions/draft.py:15:13: loop-iterator-mutation: Mutation to loop iterable `sightings` during iteration
Found 1 error.
```

B905 is not among the defaults, and it is worth switching on. B909 is still in preview in Ruff 0.17, so it may
change. No rule asks whether `all` might see an empty collection. That one is yours. Lesson 08 shows how to
choose rules for a project.

## Design guidance

- **Loop over things.** Reach for an index only when the position is the subject.
- **Keep, do not remove.** Build the new collection and leave the old one alone.
- **One comprehension, one thought.** When you have to explain it, write a loop.
- **Say what empty means** for every `all`, `max`, average and "ready" flag.
- **Prefer one structure to two parallel lists.** What belongs together should not depend on positions.

## Reviewing AI-written code

1. Is anything added to or removed from the collection in the `for` line?
2. Does each `zip` have `strict=True`, or a reason not to?
3. What happens in every loop, `all`, `max` and average when there are no items?
4. In a dictionary comprehension: can the same key come twice?
5. Is there a comprehension that nobody can read aloud?

A follow-up prompt: *"For each loop and each any, all, max and zip in this file, write a test with an empty
input, with two neighbouring items that must be dropped, and with lists of different length."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Some items survive a removal | The list is changed while looping | A comprehension with the opposite condition |
| `dictionary changed size during iteration` | The same with a dictionary | Loop over `list(d)`, or build a new one |
| Rows at the end are missing | `zip` with different lengths | `strict=True` |
| An empty group counts as finished | `all([])` is `True` | `items and all(...)` |
| `max() iterable argument is empty` | No items | `default=` |
| A total is too small | A repeated key in a dictionary comprehension | Add up in a loop, or `Counter` (lesson 06) |
| `'int' object is not iterable` | `for i in 5` | `for i in range(5)` |
| The last item is processed twice | A line after the loop still uses the loop variable | Check its indentation |

## Break it, then fix it

[broken.py](broken.py) adds up the birds per site. The dunes were visited twice:

```python
reports = [("dunes", 14), ("reeds", 3), ("dunes", 40)]

totals = {site: count for site, count in reports}
```

```bash
uv run python lessons/04-control-flow-comprehensions/broken.py
```

```text
dunes: 40
reeds: 3
```

The dunes should have 54. Explain where the 14 went, and repair the program. Is a comprehension the right tool?

<details>
<summary>Hint</summary>

How many entries can a dictionary have for the key `"dunes"`? What happens to the first value when the second
arrives?

</details>

<details>
<summary>Solution</summary>

A dictionary has one value per key, and a later one replaces an earlier one without a word. The comprehension
collects; it does not add. Adding needs to look at the total so far, so write a loop:

```python
totals = {}
for site, count in reports:
    totals[site] = totals.get(site, 0) + count
```

`totals.get(site, 0)` gives the total so far, or 0 for a new site. Lesson 06 has `Counter`, which is made for
this. A comprehension such as `{site: sum(c for s, c in reports if s == site) for site, _ in reports}` also gives
the right answer, but it goes through all reports again for every report, and few people can read it at a glance.

</details>

## The story so far

The evening report no longer shows birds that nobody saw, the woods appear with "no ranger", and an empty site
is not called finished. The logic still lies loose in a script. Lesson 05 puts it into functions, and explains
what happens to the values you give them.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Comprehension | Short, and clearly builds one thing | Hard to extend with messages or error handling |
| Loop with `append` | Room for steps in between | More lines, and an empty list to set up |
| Generator expression | No memory, stops early | Can be walked through only once (lesson 12) |
| `strict=True` | A mismatch is an error at once | You must handle lists that may really differ |
| `match` | Reads shapes well | New to many readers; too much for two constants |

## Check yourself

**1. `birds = ["owl", "owl", "wren"]`. A loop over `birds` removes each owl. What is left?**

<details>
<summary>Answer</summary>

`["owl", "wren"]`. After the first removal the second owl moves to position 0, and the loop goes on to
position 1.

</details>

**2. What is the difference between `[x for x in n if x > 0]` and `[x if x > 0 else 0 for x in n]`?**

<details>
<summary>Answer</summary>

The first drops items, so the result may be shorter. The second replaces them, so the result has as many items
as `n`.

</details>

**3. When does the `else` of a `for` loop run?**

<details>
<summary>Answer</summary>

When the loop was not left with `break`. That includes a loop over an empty list.

</details>

**4. A deployment script says `if all(check.ok for check in checks): release()`. What worries you?**

<details>
<summary>Answer</summary>

If no checks were loaded, `all` is `True` and the release starts. Ask for `checks and all(...)`, or better, stop
with an error when the list is empty.

</details>

**5. Why is `for i in range(len(birds)): print(birds[i])` not wrong, but not liked?**

<details>
<summary>Answer</summary>

It works. But the reader has to check that `i` is used only to fetch the item, and that it is the index of the
right list. `for bird in birds:` leaves nothing to check.

</details>

**6. What does `[*row for row in table]` do, and where can it not run?**

<details>
<summary>Answer</summary>

It puts the items of all rows into one flat list. It needs Python 3.15. For older versions, write
`[item for row in table for item in row]`.

</details>

## Key points

- `for` walks over things. `enumerate` adds a number, `zip(strict=True)` adds a partner.
- Never change the list you are looping over. Keep what you want in a new one.
- Read a comprehension from the `for`: take, filter, then keep.
- `all` of nothing is `True`. Decide what empty means.
- A comprehension builds one collection. Everything else is a loop.

## Read more

- [More control flow tools](https://docs.python.org/3/tutorial/controlflow.html)
- [List comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions)
- [PEP 798: unpacking in comprehensions](https://peps.python.org/pep-0798/)
- [Built-in functions: all, any, enumerate, zip](https://docs.python.org/3/library/functions.html)

To check everything in this lesson automatically: `bash lessons/04-control-flow-comprehensions/verify.sh`

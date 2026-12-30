# 05. Functions: what happens when you define, and when you call

[Previous: Control flow and comprehensions](../04-control-flow-comprehensions/README.md) | [Course home](../../README.md) | [Next: Collections and text](../06-collections-text/README.md)

**Time:** 60 to 75 minutes | **You need:** lessons 03 and 04

**After this lesson you can** read any Python function signature, including the `/` and `*` in it; explain why
a default value can remember things between calls; spot the three function faults that AI assistants most
often write; and let a tool find them for you.

## In plain words

A village hall prints forms for people who want to borrow a boat. Some fields are already filled in, to save
time: "Number of people: 2". "Date: today". The forms were printed in March.

You see the problem at once. "Today" was filled in **when the form was printed**, so every form says a day in
March. The hall made a second mistake. To save paper, each form has a note clipped to it, "write your
equipment here", and it is the same sheet of paper on every form. The second visitor finds the first
visitor's life jackets on the list.

A Python function is such a form. The parts filled in beforehand are called default values, and Python fills
them in **once, when it reads the function**, not each time somebody uses it. For a number that makes no
difference. For the time of day, or for a list that people write on, it makes all the difference. This one
idea explains most strange behaviour of Python functions.

## Words you will meet

| Word | Meaning |
|---|---|
| Parameter | A name in the function's definition: `def record(bird)` |
| Argument | The value you hand over in a call: `record("robin")` |
| Default value | What a parameter gets when the call says nothing about it |
| Positional and keyword argument | Matched by place, `f(3)`, or by name, `f(count=3)` |
| Mutable | An object that can change after it was made, such as a list or a dictionary |
| Lambda | A small function without a name: `lambda count: count >= 5` |
| Closure | A function that uses a variable from the function around it |
| Sentinel | A special value that means "nothing was given", different from every real value |

## The problem

Volunteers count birds once a year, and a small script collects what they report. Ana reports a robin. Ben
reports a wren. Ben's list shows a robin as well, which he never saw.

Nobody made a typing mistake. There is no error message, and with one volunteer at a time the script works
perfectly. A test that calls the function once passes. The fault appears with the **second** call, which is
usually after release.

If you come from C#, Java or JavaScript, your instincts mislead you here, because defaults work differently
there.

## The first draft

The prompt:

> Write helpers for a bird count. Record a sighting with a bird, how many and the time. Volunteers may start
> their own list. Also give me three filters: at least 1, at least 5 and at least 10 birds.

The answer, from [draft.py](draft.py):

```python
def record(bird, count=1, at=datetime.now(), sightings=[]):
    """Add a sighting to the list and return the list."""
    sightings.append((bird, count, at))
    return sightings


filters = {}
for minimum in (1, 5, 10):
    filters[minimum] = lambda count: count >= minimum


ana = record("robin", 3)
time.sleep(1)
ben = record("wren", 7)
```

It is short, readable, and has a comment that says what it does. Run it from the top folder of the
repository:

```bash
uv run python lessons/05-functions/draft.py
```

```text
Ana saw ['robin', 'wren']
Ben saw ['robin', 'wren']
seconds between them: 0.0
is 7 at least 5? False
```

Every line is wrong. Ana and Ben share a list. The script waited a second between the two reports, and their
times are identical. And seven is, in fact, at least five.

Find the cause of each before you read on. All three have to do with **when** something happens.

<details>
<summary>What is wrong with it</summary>

1. **`sightings=[]`** makes one list, when Python reads the `def` line. Every call that gives no list uses that
   same one.
2. **`at=datetime.now()`** asks for the time once, at the same moment. It is the time the script started.
3. **`lambda count: count >= minimum`** does not store 1, 5 or 10. It looks up the name `minimum` when it is
   called. By then the loop has ended and `minimum` is 10.

</details>

## How it works

### Giving something back

`return` ends the function at once and hands its value to the caller. A function that reaches its end without a
`return` gives back `None`. That is why `birds = birds.append("wren")` loses the list: `append` changes the list
and returns nothing.

### `def` is a statement that runs

In many languages a function definition is a declaration: it exists before the program starts. In Python,
`def` is an instruction like any other. When Python reaches it, it does two things: it evaluates the default
values, and it creates a function object that carries them. The body does not run.

![Two moments. Step 1: Python reaches def. Step 2: it evaluates the defaults once and keeps them on the function. Step 3: the function is called, many times. Step 4: the body runs and looks up its names now.](images/two-moments.png)

You can look at the stored defaults. [once.py](once.py):

```python
def note(bird, seen=[]):
    seen.append(bird)
    return seen


print("before any call:", note.__defaults__)
print(note("robin"))
print(note("wren"))
print("after two calls:", note.__defaults__)
```

```bash
uv run python lessons/05-functions/once.py
```

```text
before any call: ([],)
['robin']
['robin', 'wren']
after two calls: (['robin', 'wren'],)
```

The empty list exists before anybody has called the function. Each call without a list gets **that** list, and
`append` changes it. The default is not "an empty list". It is "this particular list".

So why does `count=1` cause no trouble? It is also made only once. But a number cannot be changed, only
replaced. Lesson 03 called this *immutable*. Numbers, text, `True`, `None`, tuples and, since Python 3.15,
`frozendict` are safe defaults. Lists, dictionaries, sets and most objects of your own classes are not.

### The usual repair

Let the default say "nothing was given", and make the real value inside the body, which runs on every call:

```python
def record(bird, count=1, *, at=None, sightings=None):
    if at is None:
        at = datetime.now()
    if sightings is None:
        sightings = []
```

You will see this pattern in almost every Python project. [fixed.py](fixed.py) writes it more compactly and
goes one step further:

```python
def record(
    bird: str, count: int = 1, *, at: datetime | None = None, sightings: list[Sighting] | None = None
) -> list[Sighting]:
    """Return a new list: the given sightings, if any, and this one."""
    return [*(sightings or []), (bird, count, at or datetime.now())]
```

The parts after `:` and `->` are type hints. They say what is expected and change nothing at run time; skip
them until lesson 09. `at or datetime.now()` is a shorter form of the `if` above. It is safe here, because
an empty list means the same as no list and a time never counts as false. For a number it would be a fault:
`0 or 1` is 1 (lesson 03).

It returns a **new** list and leaves the caller's list alone. The draft did both: it changed the list it was
given *and* returned it, so the reader could not know which of the two to use. Pick one. Either change the
argument and return `None`, as `list.append` does, or return something new and change nothing.

```bash
uv run python lessons/05-functions/fixed.py
```

```text
Ana saw ['robin']
Ben saw ['wren']
seconds between them: 1
is 7 at least 5? True
```

### When `None` is a real answer

Sometimes `None` means something. In the bird count, `None` for an owl means "we heard it but could not count
it". A function with a default of `None` cannot tell that apart from "no default given". Python 3.15 has a
built-in for this, `sentinel`. From [missing.py](missing.py):

```python
MISSING = sentinel("MISSING")
birds = {"robin": 3, "owl": None}  # None: we looked, and could not count


def lookup(bird, default=MISSING):
    if bird in birds:
        return birds[bird]
    if default is MISSING:
        raise LookupError(f"nobody has reported a {bird}")
    return default
```

```bash
uv run python lessons/05-functions/missing.py
```

```text
None
None
MISSING
LookupError: nobody has reported a heron
```

Older code writes `MISSING = object()`, which does the same job but prints as something like
`<object object at 0x7f...>` in help texts and error messages. Compare with `is`, not `==` (lesson 03).

### Names in a body are looked up late

The third fault is the opposite of the first two. A default is evaluated too **early** for what the author
wanted. A name inside a lambda is evaluated **later** than the author thought. From [later.py](later.py):

```python
filters = []
for minimum in (1, 5, 10):
    filters.append(lambda count: count >= minimum)

print("minimum is now", minimum)
print("is 7 at least 1?", filters[0](7))

minimum = 2
print("minimum is now", minimum)
print("is 7 at least 1?", filters[0](7))
```

```bash
uv run python lessons/05-functions/later.py
```

```text
minimum is now 10
is 7 at least 1? False
minimum is now 2
is 7 at least 1? True
```

Two surprises for people from other languages. The loop variable `minimum` still exists after the loop; a
Python loop does not have a scope of its own. And the lambda did not keep the value it saw. It kept the
**name**, and it reads whatever that name means at the moment of the call. We changed `minimum` to 2, and a
filter made long before changed its answer.

Nothing about this is special to `lambda`. A `def` inside the loop behaves the same way.

The repair is a function that makes functions. Each call of `at_least` has its own `minimum`, which nobody
changes afterwards:

```python
def at_least(minimum: int) -> Callable[[int], bool]:
    return lambda count: count >= minimum


filters = {minimum: at_least(minimum) for minimum in (1, 5, 10)}
```

You will also meet `lambda count, minimum=minimum: count >= minimum`. It uses the first surprise to repair the
third: a default is evaluated at definition, so it freezes the value. It works, but it leaves an extra
parameter that somebody can fill in by accident.

### Reading a signature

Python lets the author of a function decide how it may be called. Two marks in the parameter list do this.
From [signatures.py](signatures.py):

```python
def export(rows, /, path, *, header=True, overwrite=False):
    return f"{len(rows)} rows to {path}, header={header}, overwrite={overwrite}"
```

| Where a parameter stands | How it can be given | Why an author chooses it |
|---|---|---|
| Before `/` | By position only | The name is unimportant and may change later |
| Between `/` and `*` | Either way | The ordinary case |
| After `*` | By name only | The call would be unreadable otherwise |

The star is the more useful of the two. Compare `export(rows, "birds.csv", True, True)` with
`export(rows, "birds.csv", overwrite=True)`. In the first, a reviewer has to look up what the two `True`
mean. Python refuses it, because both parameters stand after the star:

```bash
uv run python lessons/05-functions/signatures.py
```

```text
1 rows to birds.csv, header=True, overwrite=True
export() takes 2 positional arguments but 4 were given
export() got some positional-only arguments passed as keyword arguments: 'rows'
(12, {'north': 2, 'south': 1})
(12, {'north': 2, 'south': 1})
```

The last two lines come from `def tally(*counts, **places)`. In a **definition**, one star collects all
remaining positional arguments into a tuple, and two stars collect the remaining named ones into a
dictionary. In a **call**, the stars do the reverse and spread a list or a dictionary out. You need this to
read decorators (lesson 14). In your own functions, prefer to name your parameters: `**kwargs` accepts a
misspelled option without a word.

### Functions are values

`filters` is a dictionary of functions. That needs no special feature. A function is an object like a number
or a list: you can store it, pass it on, or return it. `sorted(birds, key=len)` passes the function `len`
itself. Note the missing brackets. `key=len()` would call it. AI drafts seldom get this wrong; people do.

## Let the tools find it

Ruff, the linter that lesson 08 sets up, knows all three faults:

```bash
uv run ruff check --isolated --select B --output-format concise lessons/05-functions/draft.py
```

```text
lessons/05-functions/draft.py:9:30: B008 Do not perform function call `datetime.now` in parameter defaults; instead, perform the call within the function, or read the default from a module-level singleton variable
lessons/05-functions/draft.py:9:56: B006 Do not use mutable data structures for parameter defaults
lessons/05-functions/draft.py:17:47: B023 Function definition does not bind loop variable `minimum`
Found 3 errors.
1 unsafe fix available with `--fix --unsafe-fixes`.
```

`--select B` asks for the family of rules named after the *bugbear* plugin: code that is legal and probably
wrong. A type checker does not help here. Every type in the draft would be correct. The faults are about time,
not about types.

## Design guidance

- **Never use a list, dictionary, set or function call as a default.** Use `None` and create the value inside.
- **Put options after a star**, above all anything that is `True` or `False`.
- **Change your argument, or return a new value. Not both.** Say which in the first line of the
  docstring, the text in triple quotes under `def`.
- **Do not let a function reach for changing globals.** Pass values in. A function that depends only on its
  arguments can be tested with one line.
- **More than four or five parameters?** They probably belong together in a dataclass (lesson 10).
- **A function that is hard to name does too much.** The name is the first test of a design.

One exception to the first rule: a default that is meant to be shared, such as a cache. Make it a named
variable at the top of the module, or use `functools.cache`, so that a reader sees the intention.

## Reviewing AI-written functions

1. Look at the `def` line first. Is there `[]`, `{}` or `(...)` after an `=`?
2. Is there a `lambda` or `def` inside a loop? Which names does it use?
3. Does it change its argument **and** return it?
4. Can you read the calls without opening the definition? If not, ask for keyword-only options.
5. Call it **twice** with only the required arguments, and compare. One call proves nothing.

A follow-up prompt that works better than "fix the bug": *"Write a test that calls this function twice with
only its required arguments and checks that the second result does not depend on the first."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Data from an earlier call appears | A mutable default | Default `None`, create inside |
| All timestamps or IDs are equal | A function call as default | Same repair |
| All callbacks do what the last one should | A lambda in a loop reads the loop variable late | A function that makes the function |
| The caller's list has changed | The function modifies its argument | Return a new list, or document it |
| `takes 2 positional arguments but 4 were given` | Options after `*` were given by position | Name them in the call |
| A function returns `None` unexpectedly | A path without `return`, or `x = items.sort()` | Return on every path; `sort` changes in place |

## Break it, then fix it

[broken.py](broken.py) gives every site its own checklist and ticks off one bird at the north bay:

```bash
uv run python lessons/05-functions/broken.py
```

```text
{'name': 'north bay', 'checklist': {'robin': True, 'wren': False}}
{'name': 'south bay', 'checklist': {'robin': True, 'wren': False}}
```

The robin is ticked in both bays. An assistant suggests adding `.copy()` in the function `tick`. Explain why
that does not help, then repair the program.

<details>
<summary>Hint</summary>

How many checklists exist after both sites were created? Which line should make a second one?

</details>

<details>
<summary>Solution</summary>

There is only one checklist, made when Python read the `def` line. Copying it in `tick` would tick a copy that
nobody keeps, so the change would be lost. The copy belongs where a site is created:

```python
def new_site(name, checklist=None):
    return {"name": name, "checklist": dict(checklist or {"robin": False, "wren": False})}
```

`dict(...)` makes a new dictionary for the default **and** for a checklist the caller passes in. Without it,
two sites made from the same given checklist would share again.

</details>

## The story so far

Each volunteer now has a list of their own, with the right times, and the filters do what their names say. The
sightings are still loose tuples: nothing explains that the second element is a count. Lesson 06 looks at the
collections Python offers, and lesson 10 gives a sighting a proper type.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| `None` as default | Safe, and everybody recognises it | An `if` in the body, and `| None` in the type |
| A sentinel | `None` stays a real value | One more name to explain |
| Return a new list | No surprises for the caller | A copy each time; matters for very long lists |
| Keyword-only options | Calls explain themselves | Slightly longer calls |
| `*args`, `**kwargs` | Accepts anything | Misspelled options pass without an error |

## Check yourself

**1. `def add(item, basket=[])` is called three times with one item each. How many baskets exist?**

<details>
<summary>Answer</summary>

One. It was made when Python read the `def` line, and after three calls it holds three items.

</details>

**2. Why is `def wait(seconds=5)` safe, although its default is also made only once?**

<details>
<summary>Answer</summary>

A number cannot be changed. The body can give the name `seconds` a new value, but that does not touch the
stored default.

</details>

**3. A test calls `record("robin")` once and passes. What would have found the fault?**

<details>
<summary>Answer</summary>

A second call in the same test, with a check that its result holds only the second bird. Faults that need a
history stay hidden from tests that call once.

</details>

**4. Three buttons are made in a loop with `lambda: open_page(number)`. All three open page 3. Why?**

<details>
<summary>Answer</summary>

The lambda looks up `number` when the button is pressed. The loop has ended by then, and `number` is 3. Make
the function in a helper that takes `number` as a parameter.

</details>

**5. What does the star do in `def save(path, *, overwrite=False)`?**

<details>
<summary>Answer</summary>

Everything after it must be given by name. `save("a.csv", True)` raises a `TypeError`, and
`save("a.csv", overwrite=True)` works. The reader of the call can see what is switched on.

</details>

**6. A colleague says the type checker would have caught all this. Is that right?**

<details>
<summary>Answer</summary>

No. `[]` is a perfectly good `list`, and `datetime.now()` is a perfectly good `datetime`. The types are right
and the moment is wrong. A linter with the B rules finds it, and so does a test with two calls.

</details>

## Key points

- `def` runs once and evaluates the defaults then. The body runs at each call.
- Use only unchangeable values as defaults. Otherwise use `None` and create the value inside.
- A lambda keeps the name of an outside variable, not its value.
- Put options after `*`, so that calls can be read.
- Test with two calls. Ruff's B rules find these faults before you do.

## Read more

- [Defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
- [Why are default values shared between objects?](https://docs.python.org/3/faq/programming.html#why-are-default-values-shared-between-objects)
- [PEP 661: sentinel values](https://peps.python.org/pep-0661/)
- [Ruff's bugbear rules](https://docs.astral.sh/ruff/rules/#flake8-bugbear-b)

To check everything in this lesson automatically: `bash lessons/05-functions/verify.sh`
# 03. Names, values and operators

[Previous: How Python runs](../02-how-python-runs/README.md) | [Course home](../../README.md) | [Next: Control flow and comprehensions](../04-control-flow-comprehensions/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 01 and 02, and another programming language

**After this lesson you can** read every operator and most punctuation in a Python file; say how many objects
a piece of code creates; predict what `or`, `is`, `//` and `+=` do in the cases that surprise people; and
recognise three faults that neither the linter nor the type checker reports.

## In plain words

Imagine a table with a few objects on it: a stone, a basket, a book. You write names on paper tags and tie
each tag to an object with a piece of string. When you say "basket", you follow the string.

You can tie two tags to the same basket. If somebody puts an apple in, both tags lead to a basket with an
apple. Nobody made a second basket; there was only a second tag. You can also untie a tag and fasten it to
something else. The basket does not notice.

Some objects can be changed, like the basket. Others cannot, like the stone. If you want a different stone, you
have to pick up another one and move the tag.

Python works exactly like this. Many languages let you think of a variable as a box that holds a value, so
copying a variable gives you two boxes. In Python there are no boxes, only objects and tags. Most surprises in
this chapter come from somebody who tied a second tag and thought it was a second basket.

## Words you will meet

| Word | Meaning |
|---|---|
| Object | A value in memory. Everything in Python is one: numbers, text, lists, functions |
| Name | A tag tied to an object. What other languages call a variable |
| Binding | Tying a name to an object. `=` does this and nothing else |
| Alias | A second name for the same object |
| Immutable | An object that can never change, such as a number, text or a tuple |
| Shallow copy | A new outer object whose contents are shared with the original |
| Truthy, falsy | Whether an object counts as true or false in an `if` |
| f-string | Text with an `f` in front, in which `{...}` is replaced by a value |

## The problem

Every evening the bird count fills in one form per site. South bay writes a note: "too dark to look for owls".
The next morning north bay has the same note, although its volunteers searched for owls and are sure there were
none. The form also says that the owls at north bay were "not counted".

Nothing crashed, and the code calls `.copy()`, so whoever wrote it had thought about sharing.

## The first draft

The prompt:

> Write a small script for our bird count that fills in the evening form for two sites. Each form has a robin
> count, an owl count that may be missing, and a list of notes. Print the forms and say whether the full route
> was walked.

The answer, from [draft.py](draft.py):

```python
BLANK_FORM = {"site": "", "robins": 0, "owls": None, "notes": []}
ROUTE_KM = 0.8


def fill_in(site, robins, owls=None):
    """Return a completed copy of the blank form."""
    form = BLANK_FORM.copy()
    form["site"] = site
    form["robins"] = robins
    form["owls"] = owls
    return form


north = fill_in("north bay", 12, 0)
south = fill_in("south bay", 8)
south["notes"].append("too dark to look for owls")

for form in (north, south):
    owls = form["owls"] or "not counted"
    notes = ", ".join(form["notes"]) or "none"
    print(f"{form['site']}: robins {form['robins']}, owls {owls}, notes: {notes}")

walked = 0.0
for leg in (0.4, 0.3, 0.1):
    walked += leg
print(f"walked {walked:.1f} of {ROUTE_KM} km, full route: {walked >= ROUTE_KM}")
```

If a symbol or word is new to you, look it up in the two tables that follow under "How it works". Run the
program from the top folder of the repository:

```bash
uv run python lessons/03-names-values-operators/draft.py
```

```text
north bay: robins 12, owls not counted, notes: too dark to look for owls
south bay: robins 8, owls not counted, notes: too dark to look for owls
walked 0.8 of 0.8 km, full route: False
```

There are three separate faults. The last line even contradicts itself. Try to explain each before you go on.

<details>
<summary>What is wrong with it</summary>

1. **`.copy()` copies one level.** Both forms are new, but their `notes` entry is tied to the one list inside
   `BLANK_FORM`. A note for one is a note for all, and for every form made later.
2. **`form["owls"] or "not counted"`** asks "is it truthy?", not "is it missing?". Zero is falsy, so "we looked
   and saw none" turns into "not counted".
3. **`walked >= ROUTE_KM`** compares fractions that the computer cannot store exactly. The sum is a tiny bit
   below 0.8, and `:.1f` hides that from the reader.

</details>

## How it works

### A map for reading

| Symbol | Meaning | Lesson |
|---|---|---|
| `form.copy()` | The dot takes something that belongs to an object, here its function `copy` | 10 |
| `copy()`, `fill_in("a", 3)` | Brackets after a name **call** it. Without them you only name the function | 05 |
| `notes[0]`, `form["site"]` | Square brackets after a name look something up: by position from 0, or by key | 06 |
| `[1, 2]`, `{"a": 1}`, `{1, 2}`, `(1, 2)` | Written on their own: a list, a dictionary, a set, a tuple | 06 |
| `[x for x in items]` | A comprehension: a loop that builds a list | 04 |
| `items[1:3]` | A slice: part of a list or text | 06 |
| `x: int`, `-> str` | Type hints: what goes in, what comes out | 09 |
| `*`, `**`, `/` between parameters | How arguments may be given | 05 |
| `@name` above a function | A decorator | 14 |
| `# text`, `"""text"""` | A comment; text over several lines, often documentation | 08 |

| Words you will see | Meaning | Lesson |
|---|---|---|
| `import csv`, `from csv import reader` | Make another module, or one thing from it, available | 02 |
| `if`, `elif`, `else` | Decide | 04 |
| `for`, `while`, `break`, `continue` | Repeat, stop, go on with the next round | 04 |
| `match`, `case` | Choose by the shape of a value | 04, 11 |
| `def`, `return` | Define a function; end it and hand back a value | 05 |
| `lambda` | A small function without a name | 05 |
| `class` | Define a type of your own | 10 |
| `try`, `except`, `finally` | Run something that may fail; what to do then; what to do in any case | 13 |
| `raise ValueError("...")` | Report an error and leave | 13 |
| `with open(path) as file:` | Use something and have it closed afterwards | 13 |
| `yield` | Hand out one value and pause | 12 |
| `async`, `await` | Work that waits, without blocking the rest | 17 |
| `assert` | Stop if this is not true; mostly in tests | 21 |
| `del`, `pass` | Remove a name or an entry; do nothing | 06, 04 |

### Indentation is the syntax

Python has no braces. A line that ends in a colon opens a block, and the block lasts as long as the lines are
indented, by four spaces per level. So the position of a line is part of its meaning. From
[indent.py](indent.py), where `counts` is `[3, 0, 5]`:

```python
for count in counts:
    if count == 0:
        print("nothing here")
    total += count
print("after the loop:", total)
```

The program then repeats this with `total += count` four spaces further to the right.

```bash
uv run python lessons/03-names-values-operators/indent.py
```

```text
nothing here
after the loop: 8
nothing here
after the loop: 0
```

In the second loop that line belongs to the `if`, so it only ever adds zeros. When a pasted snippet behaves
oddly, look at the left edge first. A statement ends with the line, but inside brackets of any kind you may break
lines freely.

### A name is a tag, and `=` ties it

From [names.py](names.py):

```python
north = ["robin", "wren"]
same = north
own = north.copy()
same.append("owl")
print(north, own)
print(same is north, own is north, own == ["robin", "wren"])

same += ["jay"]
print("after += :", north)
same = same + ["gull"]
print("after = +:", north)
```

```bash
uv run python lessons/03-names-values-operators/names.py
```

```text
['robin', 'wren', 'owl'] ['robin', 'wren']
True False True
after += : ['robin', 'wren', 'owl', 'jay']
after = +: ['robin', 'wren', 'owl', 'jay']
5 6
'tuple' object does not support item assignment
(['robin', 'owl'], 'north bay')
```

`same = north` made a second tag, so `append` through one name shows through the other. `is` answers whether
two names lead to the same object; `==` answers whether the objects are equal.

Now the two ways to extend a list. `same += ["jay"]` **changes the list**, and `north` sees it.
`same = same + ["gull"]` **makes a new list** and moves the tag `same` to it, so `north` has no gull. In most
languages the first is only short for the second. For a Python list it is not.

The fifth line, `5 6`, shows the same thing with a number: `other = count`, then `other += 1`. A number cannot
be changed, so `+=` has to make a new one and move the tag. Aliases of immutable objects are harmless.

The last two lines are a favourite puzzle. `visit = (["robin"], "north bay")` is a tuple, which is immutable,
with a list in it. `visit[0] += ["owl"]` raises an error **and** the owl is in the list. `+=` first changes the
list, which works, and then tries to store the result in the tuple, which does not. Immutable means that the
tuple keeps its strings tied to the same objects. The objects themselves may still change.

### Copying, and how deep

[copies.py](copies.py) makes a form with a list in it, a shallow copy and a deep copy, then changes the shallow
one:

```python
form = {"site": "north bay", "notes": []}
shallow = form.copy()
deep = deepcopy(form)

shallow["site"] = "south bay"
shallow["notes"].append("windy")
```

```bash
uv run python lessons/03-names-values-operators/copies.py
```

```text
form:    {'site': 'north bay', 'notes': ['windy']}
shallow: {'site': 'south bay', 'notes': ['windy']}
deep:    {'site': 'north bay', 'notes': []}
```

`shallow["site"] = ...` ties an entry of the new dictionary to another text, which the original does not
notice. `shallow["notes"].append(...)` follows the string to the shared list.

![The names north and south are each tied to a form of their own. The notes entry of both forms leads to one shared list, which holds the text too dark to look for owls.](images/shared-notes.png)

`list(x)`, `x[:]`, `dict(x)` and `x.copy()` are all shallow. `copy.deepcopy(x)` copies everything it can reach,
sometimes more than you want. Often the best repair is neither: [fixed.py](fixed.py) has no template to copy and
builds a new form, with a new `[]`, on every call:

```python
def fill_in(site, robins, owls=None):
    """Return a new form with a notes list of its own."""
    return {"site": site, "robins": robins, "owls": owls, "notes": []}
```

```bash
uv run python lessons/03-names-values-operators/fixed.py
```

```text
north bay: robins 12, owls 0, notes: none
south bay: robins 8, owls not counted, notes: too dark to look for owls
walked 800 of 800 m, full route: True
```

### `==` for values, `is` for `None`

Use `is` for `None`, for sentinels (lesson 05) and almost nothing else. The danger is that `is` often gives the
right answer by accident. [identity.py](identity.py) makes the same number twice, from text, and asks whether
that is one object or two:

```bash
uv run python lessons/03-names-values-operators/identity.py
```

```text
256 True
257 True
1024 True
1025 False
True False
```

Python prepares small whole numbers once and hands out the same object each time. That is a detail of the
interpreter, not a promise. Books say that it stops at 256, and with Python 3.14 it did. In 3.15 the limit is
1024. A test like `count is limit` that failed at 257 last year now fails at 1025, further away from your test
data. Python warns only when the number is written in the code, as in `count is 300`. The last line of the output
is two equal texts that are not the same object.

> **If you know C#:** `==` on lists and dictionaries compares their contents in Python. `is` is
> `ReferenceEquals`, not a type test. The type test is `isinstance(x, str)`.

### The basic values

| Type | How it looks | Remember |
|---|---|---|
| `int` | `42`, `1_000_000`, `0xff`, `0b101` | No upper limit. `2**1000` simply works |
| `float` | `0.8`, `1e-3` | 64 bits, about 15 reliable digits |
| `bool` | `True`, `False` | Capital letters. Also a number: `True + True` is 2 |
| `str` | `"robin"`, `'robin'`, `"""several lines"""` | No type for a single character. Immutable |
| `bytes` | `b"robin"` | Raw data, not text (lesson 06) |
| `NoneType` | `None` | "No value". There is exactly one |
| `Decimal` | `Decimal("0.80")` | Exact decimal fractions, for money. Needs an import |

Fractions deserve a closer look. [floats.py](floats.py) adds the draft's three legs in different ways:

```bash
uv run python lessons/03-names-values-operators/floats.py
```

```text
loop:    0.7999999999999999
sum():   0.8
rounded: 0.8
close?   True
Decimal: 0.8
from float: 0.1000000000000000055511151231257827021181583404541015625
whole numbers have no limit: 1267650600228229401496703205376
```

A `float` cannot store 0.1 exactly; line six shows what it stores. That is true in nearly every language. What
we did not expect are lines one and two: **the same three numbers, two different totals**. Since Python 3.12,
`sum()` corrects for the small rounding errors, and a loop does not. So an assistant that replaces the draft's loop
with `sum(legs)` turns the answer into `True`, and the comparison is as fragile as before. It only fails for other
numbers.

What to do instead, in order of preference:

1. Count in whole units: metres, cents, seconds. `fixed.py` does this.
2. Use `Decimal`, made **from text**. `Decimal(0.1)` faithfully copies the inexact float, as line six shows.
3. Compare with a tolerance: `math.isclose(walked, 0.8)`.

### The operators

[operators.py](operators.py) prints examples with an f-string trick: `{7 / 2 = }` shows the expression and its
value.

```bash
uv run python lessons/03-names-values-operators/operators.py
```

```text
7 / 2 = 3.5, 6 / 2 = 3.0, 7 // 2 = 3, 7 % 2 = 1, 2 ** 10 = 1024
-7 // 2 = -4, -7 % 2 = 1, divmod(17, 5) = (3, 2)
int(-3.7) = -3, round(2.5) = 2, round(3.5) = 4
'ab' * 3 = 'ababab', [0] * 3 = [0, 0, 0], [1] + [2] = [1, 2]
3 < 5 < 9 = True, 1 == 1.0 = True, '1' == 1 = False
'ow' in 'owl' = True, 'owl' in ['owls'] = False, 'x' not in 'owl' = True
0 or 5 = 5, 3 and 5 = 5, '' or 'none' = 'none', not 0 = True
6 & 3 = 2, 6 | 3 = 7, 6 ^ 3 = 5, 1 << 4 = 16
flock
walrus: 14
```

**Arithmetic**

| Operator | Meaning | Surprise |
|---|---|---|
| `/` | Division | Always gives a `float`, even `6 / 2` |
| `//` | Division, rounded **down** | `-7 // 2` is -4, not -3 |
| `%` | Remainder | Has the sign of the right side: `-7 % 2` is 1. In C#, Java and JavaScript it is -1 |
| `**` | Power | `^` is something else, see below |
| `+`, `*` on text and lists | Join, repeat | `"3" + 4` is a `TypeError`; nothing is converted for you |

There is no `++`: write `x += 1`. `round` sends an exact half to the even neighbour, so 2.5 becomes 2.

**Comparison**

| Operator | Meaning | Surprise |
|---|---|---|
| `==`, `!=` | Equal, not equal | `"1" == 1` is `False`, without a warning |
| `<`, `<=`, `>`, `>=` | Order | `"1" < 1` is a `TypeError` |
| `a < b < c` | Both comparisons | Works as in mathematics |
| `is`, `is not` | The same object | For `None` |
| `in`, `not in` | Contained in | In a text: part of it. In a list: a whole item. In a dictionary: a key |

**Logic**

| Operator | Meaning | Surprise |
|---|---|---|
| `not x` | `True` or `False` | |
| `a and b` | `a` if it is falsy, otherwise `b` | Gives back one of the two values, not necessarily a `bool` |
| `a or b` | `a` if it is truthy, otherwise `b` | The same. This is why `x or "default"` works, and why it swallows 0 |
| `a if test else b` | One value or the other | The test stands in the middle. C# and JavaScript write `test ? a : b` |

`and` and `or` stop as soon as the answer is certain, so the right side may never run.

**Assignment**

| Form | Meaning |
|---|---|
| `x = 5` | Bind a name. It is a statement, not a value: `if x = 5` is a syntax error |
| `x += 1`, also `-=`, `*=`, `//=`, `\|=` and so on | Change in place if the object can, otherwise make a new one |
| `(n := len(birds))` | The "walrus": bind **and** return the value, inside a larger expression |
| `x: int = 5` | Binding with a type hint. Python does not check it (lesson 09) |

`&`, `|`, `^`, `~`, `<<` and `>>` work on the bits of whole numbers. More often you will see `|` with another
meaning: it combines sets, merges dictionaries (lesson 06), and in a type hint `str | None` means "text or
nothing". Never use `&` and `|` in place of `and` and `or`.

### Which goes first

From tightest to loosest: `**`, then the minus sign, then `* / // %`, then `+ -`, then the bit operators, then
**all** comparisons including `in` and `is`, then `not`, `and`, `or`, then `if ... else`, and last `:=`.

[precedence.py](precedence.py) begins with the classic, and then prints four expressions:

```python
habitat = "meadow"

if habitat == "reeds" or "marsh":
    print("wet, says the first test")
if habitat in ("reeds", "marsh"):
    print("wet, says the second test")
```

```bash
uv run python lessons/03-names-values-operators/precedence.py
```

```text
wet, says the first test
-2 ** 2 = -4
not 1 == 2 = True
True or True and False = True
1 < 2 == True = False, (1 < 2) == True = True
```

A meadow is wet, because the test reads `(habitat == "reeds") or ("marsh")`, and a text that is not empty is
truthy. The last line is chaining where nobody expects it: `1 < 2 == True` means `1 < 2 and 2 == True`.

You need not memorise the order. Put brackets around any mixture of `and` and `or`, and never compare with `True`:
write `if ready`, not `if ready == True`.

### What counts as true

Any object can stand in an `if`. [truth.py](truth.py) tries some:

```bash
uv run python lessons/03-names-values-operators/truth.py
```

```text
       0 False
     0.0 False
      '' False
      [] False
      {} False
    None False
     '0' True
 'False' True
     [0] True
      -1 True
2 2
```

Zero, everything empty, `None` and `False` are falsy. The rest is truthy, including the texts `"0"` and `"False"`
from a settings file. `if notes:` is the usual way to say "if there are any notes". When zero or empty is a real
answer, ask the question you mean: `if owls is None`.

### Text with values in it

[formats.py](formats.py) shows the f-string codes you will meet:

```python
print(f"{bird} {count}")
print(f"{km:.2f} km, {share:.1%}, {count:,} birds")
print(f"[{bird:<8}] [{bird:>8}] [{bird:^8}] [{count:08d}]")
print(f"{bird!r} {count = } {count:x} {{braces}}")
print("%s %d" % (bird, count), "{} {}".format(bird, count))
```

```bash
uv run python lessons/03-names-values-operators/formats.py
```

```text
robin 1234
3.14 km, 25.6%, 1,234 birds
[robin   ] [   robin] [ robin  ] [00001234]
'robin' count = 1234 4d2 {braces}
robin 1234 robin 1234
```

After the colon, `.2f` means two decimals, `.1%` a percentage, `,` a comma between thousands, `<8`, `>8` and `^8`
left, right and centred in eight columns, and `x` hexadecimal. `!r` prints a value as you would write it in code,
which makes an empty text or a trailing space visible. Formatting rounds what you **see**, never what is stored.
The last line has the two older ways, `%` and `.format()`: read them, but write f-strings.

### Unpacking

A comma on the left of `=` takes a sequence apart. From [unpack.py](unpack.py):

```python
bird, count = "robin", 3
low, high = high, low
first, *others = ["robin", "wren", "owl"]
name, (latitude, longitude) = ("north bay", (54.1, 13.4))
start = end = 0
```

```bash
uv run python lessons/03-names-values-operators/unpack.py
```

```text
robin 3
2 9
robin ['wren', 'owl']
north bay 13.4
1 0
```

The second line swaps two names without a helper, because the right side is finished before anything on the left
is bound. The star collects the rest in a list. If the numbers of names and items differ, you get a `ValueError`.
A name `_` means "I have to take this, and I will not use it".

### Plain form, Pythonic form

Both are correct. The right one says more directly what is meant.

| Plain | Pythonic |
|---|---|
| `temp = a; a = b; b = temp` | `a, b = b, a` |
| `if x != None:` | `if x is not None:` |
| `if n >= 1 and n <= 5:` | `if 1 <= n <= 5:` |
| `if h == "reeds" or h == "marsh":` | `if h in ("reeds", "marsh"):` |
| `if len(notes) == 0:` | `if not notes:` |
| `"Site " + name + ": " + str(n)` | `f"Site {name}: {n}"` |

### What a name tells you

| Looks like | Used for |
|---|---|
| `bird_count`, `BirdCount` | Variables, functions and modules; classes |
| `ROUTE_KM` | A constant. A promise between people; Python lets you change it |
| `_helper` | Internal, please do not use from outside. Not enforced either |
| `__init__` | Has a special meaning to Python ("dunder"). Do not invent your own |

## Let the tools find it

```bash
uv run ruff check --isolated lessons/03-names-values-operators/draft.py
uv run ty check lessons/03-names-values-operators/draft.py
```

```text
All checks passed!
All checks passed!
```

Three faults and no finding. Every line is legal, common, and right in some other program, so reading and a test
are your only defence. The tools do find neighbours of these faults: `ty` reports `habitat == "reeds" or "marsh"`
as always true, and Ruff reports `Decimal(0.1)`.

## Design guidance

- **Give each thing its own list.** Build a new object instead of copying a template and changing it.
- **Decide what "missing" is, and use `None` for it.** Never 0, -1 or an empty text.
- **Count in whole units** wherever a total will be compared or paid.
- **Name the unit:** `route_m`, `wait_seconds`. Types do not tell metres from kilometres.
- **Do not reuse built-in names** such as `list`, `id`, `sum` or `type` for your own values.

## Reviewing AI-written code

1. At every `.copy()`, `dict(x)` or `list(x)`: is there a list or dictionary inside?
2. At every `x or default`: can `x` be 0, empty or `False`, and is that a real answer?
3. At every `==`, `>=` or `<` with a fraction: what if the value is off in the sixteenth digit?
4. At every `+=` on something that came from outside: who else holds it?

A follow-up prompt that names the property: *"Show with a test that changing one returned form never changes
another form or the template, and that a count of 0 is reported as 0."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| A change appears in a second place | An alias, or a shallow copy | Build a new object, or `deepcopy` |
| A zero is reported as missing | `x or default` | `default if x is None else x` |
| `0.7999999999999999` | Binary fractions | Whole units, or `Decimal` from text |
| A condition is always true | `x == "a" or "b"` | `x in ("a", "b")` |
| `is` works in tests and fails later | Identity of small numbers | `==` |

## Break it, then fix it

[broken.py](broken.py) keeps one row per site and one column per day. Two robins were seen at the first site on
the first day:

```python
SITES = 3
DAYS = 2

counts = [[0] * DAYS] * SITES
counts[0][0] += 2
```

```bash
uv run python lessons/03-names-values-operators/broken.py
```

```text
site 1: [2, 0]
site 2: [2, 0]
site 3: [2, 0]
```

Six robins. There are two `*` in the line that builds the table. Only one of them is a problem. Which one, and
why is the other harmless?

<details>
<summary>Hint</summary>

How many lists exist after that line? Test it with `counts[0] is counts[1]`.

</details>

<details>
<summary>Solution</summary>

`*` repeats the tags, not the objects. `[[0] * DAYS] * SITES` makes one row and ties three tags to it. The inner
`[0] * DAYS` also repeats a tag, but it leads to a number. A number cannot change, so sharing it does no harm.

```python
counts = [[0] * DAYS for _ in range(SITES)]
```

The expression in front of `for` runs once per site and makes a new row each time. Lesson 04 explains this form.

</details>

## The story so far

Each site has a form with notes of its own, a zero stays a zero, and the route is measured in metres. You can
now read single lines. Lesson 04 adds the lines that decide and repeat.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| `deepcopy` | Complete independence | Time and memory, and it copies things you meant to share |
| Building a new object | Clear, and nothing hidden is shared | A line per field |
| `Decimal` | Exact decimal fractions | Slower, and it does not mix with `float` |
| `x or default` | Short | Swallows 0 and empty values |

## Check yourself

**1. `a = [1, 2]`, then `b = a`, then `b = b + [3]`. What is `a`?**

<details>
<summary>Answer</summary>

Still `[1, 2]`. `b + [3]` makes a new list, and `=` moves the tag `b` to it. With `b += [3]` the shared list
would have changed, and `a` would be `[1, 2, 3]`.

</details>

**2. A setting is read with `retries = config.get("retries") or 3`. Which value can a user never choose?**

<details>
<summary>Answer</summary>

Zero. It is falsy, so `or` replaces it with 3. Write `config.get("retries", 3)`, which uses 3 only when the
entry does not exist.

</details>

**3. What do `-9 // 4` and `-9 % 4` give?**

<details>
<summary>Answer</summary>

-3 and 3. `//` rounds down, away from zero for a negative number. The two always fit together:
`-3 * 4 + 3` is -9 again.

</details>

**4. Why is `start = end = 0` fine, and `mine = yours = []` not?**

<details>
<summary>Answer</summary>

Both tie two tags to one object. A 0 cannot change, so nobody notices. A list can, and an `append` through one
name shows up under the other.

</details>

## Key points

- A name is a tag on an object. `=` moves a tag and never copies.
- `.copy()` copies one level. Lists inside are shared.
- `or` replaces 0 and empty values too. For "missing", ask `is None`.
- `+=` changes a list in place and gives a number a new object.
- Compare fractions in whole units. `is` belongs to `None`.

## Read more

- [Data model: objects, values and types](https://docs.python.org/3/reference/datamodel.html#objects-values-and-types)
- [Operator precedence](https://docs.python.org/3/reference/expressions.html#operator-precedence)
- [Floating-point arithmetic: issues and limitations](https://docs.python.org/3/tutorial/floatingpoint.html)
- [Format specification mini-language](https://docs.python.org/3/library/string.html#format-specification-mini-language)

To check everything in this lesson automatically: `bash lessons/03-names-values-operators/verify.sh`

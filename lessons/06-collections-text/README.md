# 06. Collections and text: choose the right container, then trust its contents

[Previous: Functions](../05-functions/README.md) | [Course home](../../README.md) | [Next: Projects with uv](../07-projects-uv/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 03 to 05

**After this lesson you can** choose between list, tuple, dictionary and set by what you do most often; read any
slice and any `sorted` call; explain why two texts that look the same are not equal; and turn bytes into text
without losing letters.

## In plain words

Somebody has collected stamps for years. The best ones sit in an album, in a fixed order, and you can turn to
page 12. Others lie in envelopes with a country written on each: to find Norway you take the Norway envelope,
and you do not leaf through anything. For swapping there is a small box with one example of each stamp. All you
ever ask it is "do I have this one already?".

Album, envelopes and box hold the same stamps. What differs is the question each one answers quickly. A
collector who keeps thousands of stamps in one album and leafs through it for every "do I have this?" is not
wrong, only slow, and slower with every new page.

There is a second difficulty. Two stamps can look identical and still be different issues; the paper has
another watermark. You only see it when you hold them against the light. Text in a computer is like that. The
same bird name can be stored in two ways that look exactly alike on the screen, and Python will put them in two
different envelopes.

## Words you will meet

| Word | Meaning |
|---|---|
| Key | What you look something up by in a dictionary |
| Hashable | Usable as a key or in a set. For the built-in types: those whose value never changes |
| Slice | A part of a sequence: `birds[1:3]` |
| View | A live window on a dictionary, such as `counts.keys()`; it shows later changes |
| Bytes | Raw data: a row of numbers from 0 to 255 |
| Encoding | The table that says which bytes stand for which character, usually UTF-8 |
| Code point | The number Unicode gives to a character or part of one |
| Normalisation | Bringing text that can be stored in several ways to one of them |
| Regular expression | A small language that describes patterns in text |

## The problem

Volunteers write one line per sighting, "bird;count", in several languages. A script adds them up per species.
For the reeds it reports six species. The volunteers saw three.

When you look at the list, two of the species have the same name, and one is a heron nobody has seen.

## The first draft

The prompt:

> Read the sightings of one site from a file such as reeds.csv, one 'bird;count' per line. Volunteers mix upper
> and lower case. Add up per species, tell me if nobody saw a heron, and print how many species there were.

The answer, from [draft.py](draft.py):

```python
path = Path(__file__).with_name("reeds.csv")
site = path.name.rstrip(".csv")

totals = defaultdict(int)
for line in path.read_text(encoding="utf-8").splitlines():
    bird, count = line.split(";")
    totals[bird.strip().lower()] += int(count)

print(f"site: {site}")
if totals["heron"] == 0:
    print("nobody saw a heron")
print(f"{len(totals)} species: {', '.join(sorted(totals))}")
```

`Path(__file__).with_name(...)` finds the data file next to the program. [reeds.csv](reeds.csv) looks like this:

```bash
cat lessons/06-collections-text/reeds.csv
uv run python lessons/06-collections-text/draft.py
```

```text
Goéland;4
goéland;2
Weißstorch;1
WEISSSTORCH;2
wren;3
site: reed
nobody saw a heron
6 species: goéland, goéland, heron, weissstorch, weißstorch, wren
```

Goéland is French for gull. Weißstorch is German for white stork, and a person without the key for `ß`, or with
caps lock on, writes it with `SS`. There are three species in the file. The draft goes wrong in four places. One
of them is above the list, in the first line of the output.

<details>
<summary>What is wrong with it</summary>

1. **`rstrip(".csv")`** does not remove an ending. It removes any of the characters `.`, `c`, `s` and `v` from the
   right for as long as it finds one. The `s` of `reeds` goes too.
2. **The two goélands are stored differently.** One `é` is a single character. The other is an `e` followed by an
   accent.
3. **`lower()` keeps the `ß`.** It is a lower-case letter already, so `weißstorch` and `weissstorch` stay apart.
4. **`totals["heron"]` creates a heron.** Asking a `defaultdict` for a missing key adds the key.

</details>

## How it works

### The containers, and the question each one answers

| Type | Written | Order | Can change | Best at |
|---|---|---|---|---|
| `list` | `["wren", "owl"]` | As added | Yes | A sequence of similar things |
| `tuple` | `("north bay", 54.1)` | As written | No | A few fields that belong together |
| `dict` | `{"wren": 3}` | As added | Yes | Finding a value by its key |
| `set` | `{"wren", "owl"}` | None | Yes | "Is it in there?", no duplicates |
| `frozenset` | `frozenset(x)` | None | No | A set used as a key |
| `frozendict` | `frozendict(wren=3)` | As added | No | A dictionary nobody may change. New in 3.15, no import |
| `deque` | `deque(x, maxlen=3)` | As added | Yes | Adding and removing at both ends |
| `Counter` | `Counter(birds)` | As added | Yes | Counting. A missing key counts as 0 |
| `defaultdict` | `defaultdict(list)` | As added | Yes | Grouping |
| `namedtuple` | `namedtuple("Sighting", "bird number")` | As written | No | A tuple with names. Older code; today a dataclass (lesson 10) |

`deque`, `Counter`, `defaultdict` and `namedtuple` come from the module `collections`. [kinds.py](kinds.py) tries
the corners:

```python
print(birds[0], place[1], counts["owl"], len(unique), "owl" in unique)
print(type({}), type(set()), type((1)), type((1,)))
```

```bash
uv run python lessons/06-collections-text/kinds.py
```

```text
wren 54.1 1 2 True
<class 'dict'> <class 'set'> <class 'int'> <class 'tuple'>
'frozendict' object does not support item assignment
frozendict({'wren': 3, 'owl': 1})
cannot use 'list' as a dict key (unhashable type: 'list')
deque(['tern', 'wren', 'owl'], maxlen=3) [('wren', 2)]
Sighting(bird='owl', number=2) 2
```

The second line has two traps for readers. `{}` is an empty **dictionary**; the empty set is `set()`. And
`(1)` is just a number in brackets: the **comma** makes a tuple, as in `(1,)`. A forgotten or an extra comma at
the end of a line is a classic: `limit = 5,` is a tuple.

A key must be hashable. Text, numbers, and tuples of these are. Lists are not, because a key that changes could
never be found again.

A set has no order that you can rely on. For texts it even changes from one run to the next:

```bash
uv run python lessons/06-collections-text/order.py
uv run python lessons/06-collections-text/order.py
```

```text
owl, kite, jay, robin, wren
owl, kite, robin, jay, wren
```

Yours will be different again. A report built from a set therefore looks "changed" every time. Print
`sorted(...)`. Dictionaries do keep the order in which keys were added.

### The price of the wrong container

`x in birds` looks the same for a list and a set. A list has to be read from the start until the item turns up.
A set computes from the item where it must be, and looks there. [measure.py](measure.py) asks both for an item
that is not there:

```bash
uv run python lessons/06-collections-text/measure.py
```

```text
     10 items: the list takes 3 times as long as the set
  1,000 items: the list takes 249 times as long as the set
100,000 items: the list takes 24,978 times as long as the set
```

Your numbers will differ, but not the pattern: the gap grows with the size. For ten items, choose what reads
best. For a check inside a loop over thousands, build the set once, before the loop:
`known = set(official_names)`.

| What you do most often | Use |
|---|---|
| Go through everything, in order | `list` |
| "Is it in there?" | `set` |
| Find something by name or number | `dict` |
| Take from the front, add at the back | `deque`. `list.pop(0)` moves all the other items each time |
| Count, or find the most frequent | `Counter` |
| Keep a few different fields together | Dataclass, or a tuple if it is only passed on |

### Slices

`sequence[start:stop:step]` works for lists, tuples and text. The start is included and the stop is not. From
[slices.py](slices.py), where `birds` is `["gull", "tern", "plover", "wren", "owl"]`:

```python
print(birds[0], birds[-1], birds[1:3], birds[:2], birds[-2:])
print(birds[::2], birds[::-1])
print(birds[3:99], birds[4:1], "plover"[1:4])
```

```bash
uv run python lessons/06-collections-text/slices.py
```

```text
gull owl ['tern', 'plover'] ['gull', 'tern'] ['wren', 'owl']
['gull', 'plover', 'owl'] ['owl', 'wren', 'plover', 'tern', 'gull']
['wren', 'owl'] [] lov
IndexError: list index out of range
5 ['gull', 'tern', 'jay']
['gull', 'avocet', 'wren']
```

| Slice | Reads as |
|---|---|
| `x[:n]`, `x[n:]` | The first n; everything after the first n |
| `x[-n:]`, `x[:-n]` | The last n; all but the last n. Careful: with n = 0, `x[-0:]` is everything |
| `x[::2]`, `x[::-1]` | Every second one; backwards |
| `x[:]` | A shallow copy |
| `x[a:b] = [...]` | Replaces that part, even with a different number of items |

The third line is worth a thought. A single index outside the list, `birds[99]`, is an error. A **slice** outside
the list is not: it gives what there is, perhaps nothing. So `line[10:20]` on a line that is too short yields an
empty text, not a message.

A slice of a list is a new list. The fifth line shows that adding to it leaves the original at five items.

### Dictionaries

From [dicts.py](dicts.py), in the order of the output:

```python
counts = {"gull": 4, "tern": 2}
names = counts.keys()
counts["owl"] = 1
print(names, "owl" in counts, list(counts.items())[0])
print(counts.get("wren"), counts.get("wren", 0), counts.pop("tern"), counts)

print(counts | {"owl": 5, "jay": 1})
print(names - {"gull"}, names & {"gull", "wren"})
```

```bash
uv run python lessons/06-collections-text/dicts.py
```

```text
dict_keys(['gull', 'tern', 'owl']) True ('gull', 4)
None 0 2 {'gull': 4, 'owl': 1}
{'gull': 4, 'owl': 5, 'jay': 1}
{'owl'} {'gull'}
{'g': ['gull', 'goose'], 't': ['tern']}
0 1 {'heron': 0}
None False 1
```

| Form | Meaning |
|---|---|
| `d[key]` | The value, or a `KeyError` when it is missing |
| `d.get(key)`, `d.get(key, 0)` | The value, or `None`; the value, or 0 |
| `key in d` | Is there such a key? No need for `d.keys()` |
| `d.keys()`, `d.values()`, `d.items()` | Views. `names` above was made before the owl arrived, and shows it |
| `d.pop(key)`, `del d[key]` | Remove, with or without returning the value |
| `a \| b`, `a \|= b`, `{**a, **b}` | Merge. The right side wins. The last form is older |
| `d.setdefault(key, [])` | The value; if there is none, store `[]` first and return that |

Prefer `d[key]` when the key **must** exist. A `KeyError` in the right place is better than a `None` that causes
trouble ten lines later.

Now the invented heron. The last two lines of the output come from this:

```python
seen = defaultdict(int)
print(seen["heron"], len(seen), dict(seen))
print(seen.get("wren"), "wren" in seen, len(seen))
```

Reading `seen["heron"]` stores a zero. That is what a `defaultdict` is for: `seen[bird] += 1` and
`groups[letter].append(bird)` work without preparation. But a question should not change the data. Ask with `in`
or `.get`, or use a `Counter`, which answers 0 for a missing key and adds nothing.

### Sorting

`sorted(x)` returns a new list. `x.sort()` changes the list and returns `None`, so `x = x.sort()` throws your
data away. From [sorting.py](sorting.py):

```python
print(sorted(rows))
print(sorted(rows, key=lambda row: row[1], reverse=True))
print(sorted(["10", "9", "41"]), sorted(["10", "9", "41"], key=int))
print(sorted(["wren", "Owl", "gull"]), sorted(["wren", "Owl", "gull"], key=str.casefold))
```

```bash
uv run python lessons/06-collections-text/sorting.py
```

```text
[('dunes', 9), ('harbour', 230), ('reeds', 41), ('woods', 41)]
[('harbour', 230), ('woods', 41), ('reeds', 41), ('dunes', 9)]
['10', '41', '9'] ['9', '10', '41']
['Owl', 'gull', 'wren'] ['gull', 'Owl', 'wren']
None ['owl', 'wren']
```

`key` is a function that is called once per item and returns what to compare. Tuples are compared field by
field, so `key=lambda row: (row[0], row[1])` sorts by the first and, where that is equal, by the second. Sorting
is **stable**: items that compare as equal keep their order. The woods stand before the reeds because they did
in the input.

Lines three and four show that text is compared character by character. `"10"` comes before `"9"`, and every
capital letter comes before every small one. Real alphabetical order for people, with `é` next to `e`, depends
on the language and needs a library.

### Working with text

A text never changes. Every method returns a new one, and forgetting to use the result is a frequent mistake.
From [text.py](text.py):

```python
line = "  Robin; wren ;OWL;; "

print(line.strip().split(";"))
print("a  b   c".split(), "a  b".split(" "))
print([part.strip().lower() for part in line.split(";") if part.strip()])
print(" | ".join(["robin", "wren"]), "north=12=x".partition("="))
print("robin.csv".removesuffix(".csv"), "robin".replace("r", "R"), "robin".find("x"))
print("robin".startswith(("ro", "wr")), "12".isdigit(), "7".zfill(3), "wren".upper())

bird = "robin"
bird.upper()
print(bird)
```

```bash
uv run python lessons/06-collections-text/text.py
```

```text
['Robin', ' wren ', 'OWL', '', '']
['a', 'b', 'c'] ['a', '', 'b']
['robin', 'wren', 'owl']
robin | wren ('north', '=', '12=x')
robin Robin -1
True True 007 WREN
robin
'str' object does not support item assignment
C:\new
line C:\new\nline
```

- `split()` without an argument splits at any amount of space and drops empty parts. `split(" ")` does neither.
- `join` belongs to the **separator**: `", ".join(birds)`. All items must be text.
- `strip`, `lstrip` and `rstrip` take a **collection of characters**. For a fixed beginning or end, use
  `removeprefix` and `removesuffix`. For a file name, `path.stem` is better still.
- `find` returns -1 when there is nothing. That is truthy, so `if text.find("x"):` is wrong. Use `in`.
- The last output shows `\n` in an ordinary text, where it starts a new line, and in a raw text `r"C:\new"`,
  where a backslash is only a backslash. Use raw texts for patterns and Windows paths.

You may have read that `+=` on text in a loop is slow. We measured it with 50,000 pieces, in
[adding.py](adding.py):

```bash
uv run python lessons/06-collections-text/adding.py
```

```text
+= and nothing else:        10 times join
+= with a second reference: 1,845 times join
```

The first number is modest, because Python extends the text in place as long as nobody else holds it. The second
loop also keeps the previous text in a variable. One harmless-looking name, and every step copies everything
written so far: thousands of times the work, and the longer the text, the worse. `"".join(parts)` never depends on
this, so make it your habit.

### Letters are not as simple as they look

[letters.py](letters.py) holds two `é` against the light:

```python
short = "é"
long = normalize("NFD", short)
print(short, long, short == long, len(short), len(long))
print(normalize("NFC", long) == short)
```

```bash
uv run python lessons/06-collections-text/letters.py
```

```text
é é False 1 2
True
SS False True
3 b'\xf0\x9f\x91\xa9'
```

Unicode allows both: one code point for the finished letter, or a letter followed by a separate accent. Which
one you get depends on the keyboard, the program and the operating system. `normalize("NFC", text)` joins letter
and accent, and `"NFD"` takes them apart. Which you choose matters less than choosing one.

The third line is the stork: `"ß".upper()` is `"SS"`, `lower()` does not bring the two spellings together, and
`casefold()` does. Use `casefold()` to **compare**, and `lower()` only to display. The last line is a scientist
emoji: one picture, three code points, so `len` counts something other than what a reader sees.

![Two spellings of goéland, with é as one character and as two, go through three steps. Step 1: strip removes spaces. Step 2: casefold removes upper and lower case. Step 3: normalize joins letter and accent. Step 4: both arrive at one key with the total 6.](images/one-key.png)

[fixed.py](fixed.py) puts this in one function and uses it wherever a name becomes a key:

```python
def bird_key(name: str) -> str:
    """Return one spelling for every way to write the same name."""
    return normalize("NFC", name.strip().casefold())
```

```bash
uv run python lessons/06-collections-text/fixed.py
```

```text
site: reeds
nobody saw a heron
3 species: goéland, weissstorch, wren
```

The three species are right, so we fed `fixed.py` worse files. An earlier version of it called a line `heron;0` a
sighting, because the key existed. Now a species counts only when its total is above 0. A line that is not
"bird;count" raises a `ValueError`, and so does a count such as `2,5` or `-2`. And `utf-8-sig` as the
encoding drops the invisible mark that some programs write at the start of a file, which would otherwise become
part of the first bird's name.

The key is for comparing. If you want to print "Weißstorch", store the original spelling next to it.

### Bytes and text

A file or a network gives you bytes. Text needs an encoding. From [encodings.py](encodings.py):

```bash
uv run python lessons/06-collections-text/encodings.py
```

```text
b'Gr\xc3\xbcnfink' 9
Grünfink GrÃ¼nfink
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xfc in position 2: invalid start byte
Gr�nfink
```

`"Grünfink"` has eight letters and nine bytes, because `ü` takes two in UTF-8. Decoded with the wrong table
(`cp1252`, common in older Windows files) it becomes `GrÃ¼nfink`, **without an error**. When you see `Ã` in a
report, somebody has read UTF-8 with the wrong table. The other way round gives a `UnicodeDecodeError`, which is
the better outcome. `errors="replace"` silences it and destroys the letter for good.

Since Python 3.15, `open` and `read_text` use UTF-8 unless you say otherwise. Before, it depended on the
computer, so write `encoding="utf-8"` in code that must also run on older versions.

### Patterns and templates

A regular expression finds text by its shape. You need little to read most of them, as in
[patterns.py](patterns.py):

```bash
uv run python lessons/06-collections-text/patterns.py
```

```text
[('robin', '3'), ('wren', '12')]
2026 05
None wren: ##
```

The first line is `re.findall(r"(\w+): (\d+)", report)`: `\w` is a letter, digit or underscore, `\d` a digit, `+`
"one or more", `*` "any number", `?` "maybe", `[abc]` "one of these", and brackets mark the parts you want back.
`re.search` looks anywhere and `re.fullmatch` requires the whole text to fit; for checking input you want the
second. Both return `None` when nothing fits. Before you accept a clever pattern, ask whether `split` or
`partition` would do.

You may also meet text with a `t` in front. A **t-string**, new in Python 3.14, is written like an f-string but
does not produce text. [templates.py](templates.py) prints `('Seen: ', '') ('<b>owl</b>',)`: the fixed parts and
the values, still separate. A library that makes web pages or database queries can then treat the values with
suspicion. For your own messages it brings nothing, you cannot simply print it, and not every library accepts it
yet. Know what it is, and keep writing f-strings.

```bash
uv run python lessons/06-collections-text/templates.py
```

```text
Seen: <b>owl</b>
('Seen: ', '') ('<b>owl</b>',)
```

## Plain form, Pythonic form

| Plain | Pythonic |
|---|---|
| `if bird not in d: d[bird] = 0`, then `d[bird] += 1` | `Counter(birds)` |
| `if k in d: v = d[k]` and `else: v = 0` | `v = d.get(k, 0)` |
| A loop that adds unseen items to a list | `set(birds)`, or `list(dict.fromkeys(birds))` to keep the order |
| `s = ""`, then `s += x + ", "` | `", ".join(items)` |
| `text[0:4] == "bird"` | `text.startswith("bird")` |
| `row[0]`, `row[1]` all over the place | `site, count = row` |

## Let the tools find it

```bash
uv run ruff check --isolated lessons/06-collections-text/draft.py
uv run ty check lessons/06-collections-text/draft.py
```

```text
All checks passed!
All checks passed!
```

Ruff does have a rule for `rstrip(".csv")`, B005, and it is on by default. It is silent here, because it only
reports texts with a **repeated** character: it finds `.rstrip(".txt")` and not `.rstrip(".csv")`. A green result
means "none of the patterns I know", not "correct". What the linter reliably finds in this area are smaller
things, such as `list()` inside `sorted()`, `.keys()` that is not needed, and duplicates in a written set.

## Design guidance

- **Choose by the most frequent question**, not by habit. "Is it in there?" is the one people get wrong.
- **Clean text once, at the border.** One function makes keys, and everything else uses its result.
- **Decode early, encode late.** Inside the program there is only text.
- **Return simple types.** A caller expects a `dict`; a `defaultdict` that grows when read is a trap to hand on.
- **When a tuple needs a comment** to explain its third field, it wants to be a dataclass.

## Reviewing AI-written code

1. Is there an `in` on a list inside a loop?
2. Is a `defaultdict` read anywhere, or returned to somebody else?
3. Does each `strip`, `lstrip` or `rstrip` with an argument really mean a set of characters?
4. Where names or addresses are compared: `casefold` and one normal form?
5. Is every sorted column a number, or text that looks like one?
6. Is a set printed, saved or compared as text without `sorted`?

A follow-up prompt: *"Write tests in which the same name arrives in two Unicode forms, with ß and with SS, and
with spaces around it. All must be counted as one species. Asking for a species must not change the totals."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Letters missing at the end of a name | `rstrip` with an ending | `removesuffix`, `Path.stem` |
| Two equal-looking entries | Two Unicode forms, or a trailing space | Normalise; print with `!r` |
| Entries appear that nobody added | A `defaultdict` was asked | `in`, `.get`, or `Counter` |
| 9 comes before 41 | Numbers sorted as text | `key=int`, or convert on reading |
| `GrÃ¼n` instead of `Grün` | UTF-8 read with another encoding | `encoding="utf-8"` |
| A list is suddenly `None` | `x = x.sort()` | `x = sorted(x)` |
| Output changes from run to run | A set was printed | `sorted(...)` |
| `unhashable type: 'list'` | A list used as a key | A tuple |

## Break it, then fix it

[broken.py](broken.py) should print the busiest sites first, and sites with the same number in alphabetical
order:

```python
lines = ["woods,41", "dunes,9", "harbour,230", "reeds,41"]

rows = [line.split(",") for line in lines]
rows.sort(key=lambda row: row[1], reverse=True)
```

```bash
uv run python lessons/06-collections-text/broken.py
```

```text
dunes      9
woods     41
reeds     41
harbour  230
```

The least busy site is on top. Repair the order, then the ties. The second part needs an idea, because one
column goes down and the other goes up.

<details>
<summary>Hint</summary>

What type is `row[1]`? For the ties: `key` may return a tuple, and a number has a minus sign.

</details>

<details>
<summary>Solution</summary>

`split` returns text, and `"9"` is greater than `"41"`. Convert once, when you read, and sort by a tuple:

```python
rows = [(site, int(count)) for site, count in (line.split(",") for line in lines)]
rows.sort(key=lambda row: (-row[1], row[0]))
```

The negative number turns the first column round, so no `reverse=True` is needed, and the names stay in
alphabetical order. You can also sort twice, first by name and then by number with `reverse=True`. That works
because sorting is stable, and it is the way out when a column is not a number.

</details>

## The story so far

The count reads files from several countries, finds each species once, and invents no herons. All of it is still
a folder of scripts that depends on what happens to be installed. Lesson 07 makes a project of it.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| `set` for look-ups | Speed that does not depend on size | No order, no duplicates, only hashable items |
| `defaultdict` | Grouping in one line | Reading can add entries |
| `d[key]` | A missing key is noticed at once | An exception to think about |
| Normalising names | One entry per species | The original spelling is lost unless you keep it |
| Regular expressions | Powerful in one line | Hard to read and to test |

## Check yourself

**1. What do `type({})` and `type((3))` give?**

<details>
<summary>Answer</summary>

`dict` and `int`. An empty set is `set()`, and a tuple with one item is `(3,)`.

</details>

**2. What is `"birds.svc.csv".rstrip(".csv")`?**

<details>
<summary>Answer</summary>

`"bird"`. From the right, every character that is `.`, `c`, `s` or `v` is removed, until the `d` stops it.
`removesuffix(".csv")` gives `"birds.svc"`.

</details>

**3. A loop checks 20,000 names with `if name in official`, where `official` is a list of 10,000. What do you
change?**

<details>
<summary>Answer</summary>

One line before the loop: `official = set(official)`. The loop stays as it is.

</details>

**4. `line[10:20]` gives an empty text for some lines. Why no error?**

<details>
<summary>Answer</summary>

A slice returns what there is. If the format promises twenty characters, check the length yourself.

</details>

**5. Two names look the same on the screen, and `==` says `False`. What do you do first?**

<details>
<summary>Answer</summary>

Print them so that differences show: `ascii(name)` writes every special character as a code, and `len` often
differs. Usual causes are two Unicode forms, a space at the end, or a letter from another alphabet.

</details>

**6. When is a `KeyError` better than `.get()`?**

<details>
<summary>Answer</summary>

When the key must be there. The error names the key and the line. `.get()` returns `None`, and the failure
appears somewhere else, later.

</details>

## Key points

- List to go through, dictionary to find, set to ask "is it in there?".
- Reading a `defaultdict` can change it. Ask with `in`.
- Compare text after `strip`, `casefold` and `normalize`, in one function.
- `strip` takes characters, `removesuffix` takes an ending.
- Text and bytes are different things, and an encoding stands between them.

## Read more

- [Data structures](https://docs.python.org/3/tutorial/datastructures.html)
- [The collections module](https://docs.python.org/3/library/collections.html)
- [Sorting techniques](https://docs.python.org/3/howto/sorting.html)
- [Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)
- [PEP 814: frozendict](https://peps.python.org/pep-0814/)

To check everything in this lesson automatically: `bash lessons/06-collections-text/verify.sh`

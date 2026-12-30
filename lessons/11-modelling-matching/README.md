# 11. Modelling and matching: a slot for each kind, and none for nonsense

[Previous: Classes, dataclasses and protocols](../10-classes-dataclasses-protocols/README.md) | [Course home](../../README.md) | [Next: Iterators and generators](../12-iterators-generators/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 04, 09 and 10

**After this lesson you can** describe data so that contradictions cannot be written down; read and write `match` with
all its patterns; avoid the pattern that accepts everything by accident; and make the type checker tell you which
functions you forgot when a new case appears.

## In plain words

Shops and banks have machines that sort coins. You pour in a handful. The coins roll along a rail with slots of growing
size, and each coin drops through the first slot it fits. Behind each slot is a tube for one kind of coin. A
button or a foreign coin fits nowhere and falls into a tray at the front, where you can see it.

Two things make the machine good. After the sorting, nobody has to ask again what a coin in the third tube is. And
what does not belong is given back at once, and not counted as something else.

Now imagine that the first slot is a little too wide. Every coin drops into the first tube. The machine runs
smoothly, makes the right noise, and reports a pile of coins, all of the same kind.

This lesson builds such a machine for data: one slot for each kind of visit, a tray for whatever does not fit. The
slot that is too wide exists in Python as well. It looks like an ordinary name.

## Words you will meet

| Word | Meaning |
|---|---|
| Model | The types you choose to describe your data |
| State | One situation a thing can be in: planned, done, cancelled |
| Enum | A type with a fixed list of named values |
| Pattern | The part after `case`: a shape that a value may have |
| Capture | A plain name in a pattern; it accepts any value and stores it under that name |
| Guard | An extra condition after a pattern: `case int(n) if n < 0` |
| Exhaustive | Covering every possible case |
| Parse | To turn loose data into an exact type, or to refuse it |

## The problem

A visit to a site is planned, done or cancelled. The data arrives as dictionaries with a `status`. A planned visit
has a date, a finished one has counts, a cancelled one has a reason.

Nothing says that in the code. A dictionary can be cancelled **and** have counts. It can be done and have none. It
can have the status `canceled`, with one "l". Each function that receives it has to think of all this again, and
sooner or later one does not.

## The first draft

The prompt:

> We get visits as dictionaries with a status: planned, done or cancelled. Write a function that turns one visit
> into a line for the weekly report. Use match, and avoid magic strings.

The answer, from [draft.py](draft.py):

```python
PLANNED = "planned"
DONE = "done"
CANCELLED = "cancelled"

visits = [
    {"site": "north bay", "status": "done", "counts": {"robin": 3, "wren": 4}},
    {"site": "south bay", "status": "planned", "date": "2 June"},
    {"site": "mill pond", "status": "cancelled", "reason": "fog", "counts": {"robin": 1}},
    {"site": "long wall", "status": "cancelled", "reason": "storm"},
    {"site": "old quay", "status": "canceled", "reason": "no boat"},
]


def status_line(visit):
    """Describe one visit for the weekly report."""
    match visit:
        case {"status": DONE, "counts": counts}:
            return f"done, birds seen: {sum(counts.values())}"
        case {"status": PLANNED, "date": date}:
            return f"planned for {date}"
        case {"status": CANCELLED, "reason": reason}:
            return f"cancelled because of {reason}"
        case _:
            return "unknown status"
```

```bash
uv run python lessons/11-modelling-matching/draft.py
uv run ty check --output-format concise lessons/11-modelling-matching/draft.py
```

```text
north bay: done, birds seen: 7
south bay: planned for 2 June
mill pond: done, birds seen: 1
long wall: cancelled because of storm
old quay: cancelled because of no boat
All checks passed!
```

Four of the five lines look right, all of them by luck. The visit to the mill pond was cancelled in
the fog, after one robin, and is reported as done. And how did `canceled`, with one "l", become a cancelled visit?

<details>
<summary>What is wrong with it</summary>

1. **`DONE` in the pattern is not compared with anything.** A bare name in a pattern is a capture. It means "take
   whatever stands here and call it `DONE`". So the first case fits every visit that has counts, the second every
   visit that has a date, and the third every visit that has a reason. The status plays no part.
2. **A misspelled status goes unnoticed.** Even with working comparisons, `case _` would turn it into a polite
   "unknown status" in a report that nobody reads closely.
3. **The data may contradict itself.** Cancelled, with counts: what does that mean? The function decides, by the order
   of its cases, and nobody knows that it did.

</details>

## How it works

### Count what you can write down

Many drafts describe a visit as one class with flags and optional fields: `done: bool`, `cancelled: bool`,
`date: str | None`, `counts: dict | None`, `reason: str | None`. [states.py](states.py) writes down every
combination of present and absent, and asks which ones make sense:

```bash
uv run python lessons/11-modelling-matching/states.py
```

```text
rows you can write: 32
rows that make sense: 3
```

Twenty-nine of 32 rows are nonsense, and all of them are legal. Every function that takes such an object has to
ask itself what "done and cancelled" might mean. Each further flag doubles the number.

A good model turns this round. It has as many shapes as there are situations. Then nobody checks for nonsense,
because it cannot be written.

### One class for each kind

From [fixed.py](fixed.py):

```python
@dataclass(frozen=True)
class Planned:
    date: str


@dataclass(frozen=True)
class Done:
    counts: frozendict[str, int]


@dataclass(frozen=True)
class Cancelled:
    reason: str


type Outcome = Planned | Done | Cancelled
```

An `Outcome` is **one of** three things, and each has exactly the fields that belong to it. There is no place to
write a reason on a finished visit. `frozendict`, new in Python 3.15, is a dictionary that cannot change
(lesson 06).

If you know C#, this is what union types in C# 15 do. In Python, the `|` is a promise that the type checker watches.
The running program does not.

### `match` looks at the shape

`match` compares a value with one pattern after the other and runs the first that fits. It is more than a chain of
`==`, because a pattern can look inside. The program [patterns.py](patterns.py) has one of each kind:

```python
def kind(value):
    match value:
        case None | "":
            return "nothing"
        case bool():
            return "yes or no"
        case int(number) if number < 0:
            return f"below zero: {number}"
        case int() | float():
            return "a number"
        case [first, *rest]:
            return f"a sequence: {first}, then {len(rest)} more"
        case {"bird": str(bird)}:
            return f"a dictionary with the bird {bird}"
        case {}:
            return "some other dictionary"
        case _:
            return "something else"
```

```bash
uv run python lessons/11-modelling-matching/patterns.py
```

```text
''                               nothing
True                             yes or no
-3                               below zero: -3
2.5                              a number
[7, 8, 9]                        a sequence: 7, then 2 more
('wren',)                        a sequence: wren, then 0 more
{'bird': 'robin', 'count': 2}    a dictionary with the bird robin
{'count': 2}                     some other dictionary
'wren'                           something else
```

| Pattern | Fits | Remember |
|---|---|---|
| `"done"`, `3`, `None` | An equal value | `None`, `True` and `False` are compared with `is` |
| `A \| B` | Either of them | An "or" pattern |
| `int()`, `Planned(date)` | An object of that class, and its parts | The brackets are needed: `int` alone is a capture |
| `[first, *rest]` | A list, a tuple or another sequence | Text does **not** count as a sequence here |
| `{"bird": name}` | A dictionary with **at least** this key | Further keys are ignored |
| `{}` | **Every** dictionary, not only the empty one | It follows from the line above |
| `... if number < 0` | Only when the guard is true as well | Otherwise the next case is tried |
| `_` | Everything | Stores nothing |

The order counts. `bool()` stands before `int()`, because `True` is also an `int`. If the two were swapped, `True`
would be "a number".

### The slot that is too wide

Now the fault of the draft, on its own. [capture.py](capture.py):

```python
DONE = "done"


def is_done(visit):
    match visit:
        case {"status": DONE}:
            print("  DONE is now", repr(DONE))
            return True
    return False


print(is_done({"status": "lost"}))
```

The rest of the file runs a `match` that has `case DONE:` directly, followed by a second case.

```bash
uv run python lessons/11-modelling-matching/capture.py
```

```text
  DONE is now 'lost'
True
SyntaxError: name capture 'DONE' makes remaining patterns unreachable
```

A bare name in a pattern never reads a variable. It **writes** one. The constant at the top is not consulted. Inside
the function a new `DONE` appears, with the value `"lost"`.

The last line is the part that surprised us. Python knows this mistake and refuses it, with a good message. But only
if the name stands alone in the `case` and another case follows. One level deeper, inside a dictionary, a list or a
class pattern, the same mistake passes without a word. That is where real data has its status.

Two ways to compare with a value do work:

- **Write the literal:** `case {"status": "done"}`. In a pattern this is not a magic string. It is the clearest thing
  you can write.
- **Use a name with a dot:** `case {"status": Status.DONE}`. A dot tells Python to look the value up.

### Enums: a fixed list of values

When a value is one word from a list and carries no further data, use an enum. [enums.py](enums.py) compares the two
common kinds with text from outside:

```python
class Plain(Enum):
    DONE = "done"


class Status(StrEnum):
    PLANNED = "planned"
    DONE = "done"


row = {"status": "done"}
print("Enum equals the text:   ", Plain.DONE == row["status"])
print("StrEnum equals the text:", Status.DONE == row["status"])
print("in an f-string:         ", f"{Plain.DONE} / {Status.DONE}")
print("from the text:          ", repr(Status(row["status"])))
```

```bash
uv run python lessons/11-modelling-matching/enums.py
```

```text
Enum equals the text:    False
StrEnum equals the text: True
in an f-string:          Plain.DONE / done
from the text:           <Status.DONE: 'done'>
ValueError: 'canceled' is not a valid Status
```

The first line is a quiet trap. A member of a plain `Enum` is never equal to its text, so `if visit["status"] ==
Plain.DONE` is always false, without an error. A `StrEnum` member **is** text. It can be compared, printed and
written to JSON.

Better than comparing is converting. `Status("done")` gives the member, and `Status("canceled")` raises an error at
the place where the wrong word came in.

You will also meet `Literal["planned", "done"]` (lesson 09). It suits a parameter with two or three options. An enum
suits a list that many places use, or that you want to loop over.

### Parse at the border, match inside

Now the machine is complete. First the sorting, once, where the data comes in. A small function takes the site out of
the row and passes the other fields on:

```python
def parse_outcome(fields: Mapping[object, object]) -> Outcome:
    """Sort the fields into one kind, or refuse them."""
    match fields:
        case {"status": "planned", "date": str(date), **rest} if not rest:
            return Planned(date)
        case {"status": "done", "counts": dict(counts), **rest} if not rest:
            return Done(frozendict({bird: parse_count(count) for bird, count in counts.items()}))
        case {"status": "cancelled", "reason": str(reason), **rest} if not rest:
            return Cancelled(reason)
        case _:
            raise ValueError("fits no kind of visit")
```

Each pattern asks for the right word, the right key, and the right type behind it. `**rest` collects the keys that the
pattern does not name, and the guard `if not rest` refuses them. Without it, a dictionary pattern ignores further keys,
and data would vanish in silence. `parse_count` is the strict helper from lesson 09: no `null`, no `true`, no 2.9, no
-5, and always a `ValueError`, so one bad row cannot end the whole report.

Behind this function, everything is one of three known shapes:

```python
def status_line(outcome: Outcome) -> str:
    match outcome:
        case Planned(date):
            return f"planned for {date}"
        case Done(counts):
            return f"done, birds seen: {sum(counts.values())}"
        case Cancelled(reason):
            return f"cancelled because of {reason}"
        case _:
            assert_never(outcome)
```

![Four steps. Step 1: a row arrives as a dictionary. Step 2: parse_outcome looks at status, keys and types. Step 3: the row ends in exactly one place, as Planned, Done or Cancelled, or it is rejected with an error. Step 4: status_line receives one of three known shapes.](images/sorting.png)

```bash
uv run python lessons/11-modelling-matching/fixed.py
```

```text
north bay: done, birds seen: 7
south bay: planned for 2 June
REJECTED, fits no kind of visit: {'site': 'mill pond', 'status': 'cancelled', 'reason': 'fog', 'counts': {'robin': 1}}
long wall: cancelled because of storm
REJECTED, fits no kind of visit: {'site': 'old quay', 'status': 'canceled', 'reason': 'no boat'}
```

Two rows lie in the tray at the front, and each asks a question that a person has to answer. Was the mill pond
cancelled or done? If a cancelled visit may have counts, `Cancelled` needs a field for them. Until somebody decides, the
robin is neither counted nor lost. The old quay needs one more "l".

### Let the checker find the forgotten case

What is `assert_never` for? A month later, visits can be postponed. [postponed.py](postponed.py) adds the fourth kind
and has two functions that nobody has adapted. One ends in `assert_never`, the other in a guess:

```python
def with_net(outcome: Outcome) -> str:
    match outcome:
        case Planned(date):
            return f"planned for {date}"
        case Cancelled(reason):
            return f"cancelled because of {reason}"
        case _:
            assert_never(outcome)


def with_guess(outcome: Outcome) -> str:
    match outcome:
        case Planned(date):
            return f"planned for {date}"
        case _:
            return "cancelled"


print(with_guess(Postponed("9 June")))
```

```bash
uv run python lessons/11-modelling-matching/postponed.py
uv run ty check --output-format concise lessons/11-modelling-matching/postponed.py
```

```text
cancelled
lessons/11-modelling-matching/postponed.py:30:13: error[type-assertion-failure] Type `Postponed & ~Planned & ~Cancelled` is not equivalent to `Never`
Found 1 diagnostic
```

Read the message as "at this point, a `Postponed` can still arrive". The checker follows the narrowing from lesson 09:
after two cases, one kind is left over. `assert_never` says "nothing should be left", and the checker contradicts.

`with_guess` gets no message. Its `case _` covers the new kind, wrongly, and forever. **In a `match` over your own
kinds, `case _` with a real answer switches off the best check you have.**

If the program runs without a checker, `assert_never` raises an error when it is reached. It is loud either way.

### Numbers that are not the same kind of number

A site has the number 14, a visit has the number 14, and a function takes one of them. `NewType` gives them different
types for the checker, at no cost while running. From [ids.py](ids.py):

```python
SiteId = NewType("SiteId", int)
VisitId = NewType("VisitId", int)


def cancel(visit: VisitId) -> str:
    return f"visit {visit} cancelled"


site = SiteId(14)
print(cancel(site))
print(type(site))
```

```bash
uv run python lessons/11-modelling-matching/ids.py
uv run ty check --output-format concise lessons/11-modelling-matching/ids.py
```

```text
visit 14 cancelled
<class 'int'>
lessons/11-modelling-matching/ids.py:12:14: error[invalid-argument-type] Argument to function `cancel` is incorrect: Expected `VisitId`, found `SiteId`
Found 1 diagnostic
```

The program cancelled a visit with the number of a site. Only the checker noticed. Use this for identifiers that
travel far. It does not check a value: `SiteId(-5)` is accepted.

### When a plain dictionary is right

Not everything needs a model. A dictionary is the right choice when

- the keys are **data**, not field names: counts per bird, visits per day;
- you only pass the content on, for example from one service to the next, and never look inside;
- it lives for three lines in one function.

The sign that you need a model is a question that comes back: "does this one have a date?" If two functions ask it,
answer it once, in a type.

## Let the tools find it

ty accepted the draft, and so does its strictest setting, because a capture is legal and has a proper type. The hint
comes from a rule about something else, in Ruff's default set:

```bash
uv run ruff check --isolated --select F841 --output-format concise lessons/11-modelling-matching/draft.py
```

```text
lessons/11-modelling-matching/draft.py:21:25: F841 Local variable `DONE` is assigned to but never used
lessons/11-modelling-matching/draft.py:23:25: F841 Local variable `PLANNED` is assigned to but never used
lessons/11-modelling-matching/draft.py:25:25: F841 Local variable `CANCELLED` is assigned to but never used
Found 3 errors.
```

"Assigned to" is the whole story: the pattern writes. Take this message seriously when it points into a `case`. It
disappears as soon as the function uses the name, as `capture.py` does by printing it.

For cases that you forget, ty 1.5 has a rule that is off by default: `--error non-exhaustive-match` reports every
`match` that may fall through. A `case _` satisfies it, so it does not replace `assert_never`.

## Design guidance

- **Ask "which situations are there?" before "which fields are there?"** Then make one class for each situation.
- **No flag that is only meaningful together with another field.** Move both into a class of their own.
- **Enum when only the name matters, union of classes when each kind has its own data.**
- **Parse once and refuse loudly.** A default for unknown input belongs in the parser, written down as a decision.
- **Freeze these classes.** An outcome is a fact. If it changes, make a new one.
- **Do not match where an `if` will do.** One condition needs no `match`.

## Reviewing AI-written models and matches

1. Is there a bare name in a pattern that also exists as a constant? Names in capitals are the giveaway.
2. Is there a class with several `bool` or optional fields? Count the combinations that make sense.
3. What does each `case _` or final `else` return? Would it be right for a kind that does not exist yet?
4. Is text compared with a member of a plain `Enum`?
5. Test each kind with data that would also fit an earlier case.

A follow-up prompt: *"Add a fourth kind, `Postponed`, to the union and change nothing else. The type checker must
report every function that needs a decision. Show me its output."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| The first case that has the right keys always wins | A constant without a dot in a pattern | A literal, or `Status.DONE` |
| `name capture ... makes remaining patterns unreachable` | The same, at the top level of a `case` | The same |
| Every value fits `case int:` | The brackets are missing | `case int():` |
| `True` is handled as a number | `bool` is a kind of `int` | Put `case bool():` first |
| Data disappears while parsing | A dictionary pattern ignores further keys | `**rest` with `if not rest` |
| Non-empty dictionaries land in `case {}` | A dictionary pattern asks for "at least" | `case {**rest} if not rest:` or test with `if` |
| A comparison with an enum is never true | Plain `Enum` against text | `StrEnum`, or convert first |
| A function returns `None` for a new kind | No case fits, and `match` simply ends | `case _: assert_never(...)` |

## Break it, then fix it

[broken.py](broken.py) decides which visits still need volunteers. The status `POSTPONED` was added last week.

```python
def needs_volunteers(status: Status) -> bool:
    match status:
        case Status.PLANNED:
            return True
        case _:
            return False
```

```bash
uv run python lessons/11-modelling-matching/broken.py
uv run ty check --output-format concise lessons/11-modelling-matching/broken.py
```

```text
planned: True
done: False
cancelled: False
postponed: False
All checks passed!
```

A postponed visit will still take place, so it needs volunteers. Do not just repair the answer. Change the function so
that the checker would have pointed at it on the day the status was added. Prove it before you add the missing case.

<details>
<summary>Hint</summary>

Which statuses did the author of `case _` have in mind? Write them out. What is left for `case _` then?

</details>

<details>
<summary>Solution</summary>

Name every case that you have thought about, and let `assert_never` stand for the rest:

```python
def needs_volunteers(status: Status) -> bool:
    match status:
        case Status.PLANNED:
            return True
        case Status.DONE | Status.CANCELLED:
            return False
        case _:
            assert_never(status)
```

Import `assert_never` from `typing`. Now ty reports: ``Type `Literal[Status.POSTPONED]` is not equivalent to
`Never` ``. That is the proof. Then add the decision: `case Status.PLANNED | Status.POSTPONED:`.

The old version was correct on the day it was written. It had no way to say that it was out of date.

</details>

## The story so far

A visit now has one of three shapes, wrong rows are refused at the door, and a new kind of visit makes the checker
list the functions to adapt. All visits still sit in memory at once. Lesson 12 lets them flow through the program one
at a time.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Union of small classes | Contradictions cannot be written | More classes, and a parser |
| One class with optional fields | Short, close to a database row | Every reader checks the combinations |
| Enum | One list of allowed words | No data of its own for each kind |
| `case _` with a default | Never fails | New kinds are handled wrongly, in silence |
| `assert_never` | The checker lists what to change | Works early only if a checker runs |
| `NewType` | Identifiers cannot be mixed up | A conversion wherever they are created |

## Check yourself

**1. What does `case {"status": OPEN}` do if `OPEN = "open"` stands at the top of the file?**

<details>
<summary>Answer</summary>

It fits every dictionary that has a `"status"`, and stores the value in a new variable `OPEN`. The constant is not
read. Write `"open"` or use a name with a dot.

</details>

**2. A class has three `bool` fields and one optional field. How many combinations can be written?**

<details>
<summary>Answer</summary>

Two times two times two times two: 16. If only four situations exist, twelve of them are nonsense that every function
must survive.

</details>

**3. Why can `case _: return "other"` be worse than having no last case at all?**

<details>
<summary>Answer</summary>

It covers every kind that is added later, so neither the checker nor the running program mentions it. Without it, a
checker at least reports that the function may return `None`.

</details>

**4. Does `case [a, b]` fit the text `"ab"`? Does it fit the tuple `(1, 2)`?**

<details>
<summary>Answer</summary>

It does not fit the text: sequence patterns leave text out on purpose. It fits the tuple, and a list of two.

</details>

**5. Counts per bird are kept in a dictionary. Should that become a class?**

<details>
<summary>Answer</summary>

No. The keys are data, and new birds appear at any time. A class is for a fixed set of fields with names that the
code uses.

</details>

## Key points

- Give each situation its own shape. Flags and optional fields allow combinations that mean nothing.
- A bare name in a pattern writes a variable and fits everything. Python refuses it only at the top level.
- Use literals or names with a dot to compare.
- Turn loose data into one of the shapes once, and refuse what fits none.
- `assert_never` makes the checker list the functions that a new kind has left behind.

## Read more

- [The `match` statement](https://docs.python.org/3/reference/compound_stmts.html#the-match-statement)
- [PEP 636: a tutorial for pattern matching](https://peps.python.org/pep-0636/)
- [`enum`](https://docs.python.org/3/library/enum.html)
- [Exhaustiveness checking with `assert_never`](https://typing.python.org/en/latest/guides/unreachable.html)

To check everything in this lesson automatically: `bash lessons/11-modelling-matching/verify.sh`

# 09. Type hints: labels that a checker reads and Python does not

[Previous: Let the tools enforce the style](../08-tools-enforce-style/README.md) | [Course home](../../README.md) | [Next: Classes, dataclasses and protocols](../10-classes-dataclasses-protocols/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 05, 06 and 08

**After this lesson you can** read and write modern type hints; say what a type checker proves and what it only
believes; find the places where an AI assistant made the checker quiet instead of making the code right; and add
hints to an old script without stopping all other work.

## In plain words

Open the fuse box in a house. Next to each fuse there is a small label: "kitchen", "washing machine", "cellar
light". The labels are useful. When a lamp goes dark, you know where to look.

The electricity does not read them. If somebody swapped two labels last year, the current still flows to the
washing machine through the fuse marked "cellar light". Nothing warns you. The mistake shows on the day you
switch off the "cellar light" and touch the wrong wire.

An electrician can walk through the house with a tester and compare every label with the wire behind it. That
visit is separate from living in the house. You have to ask for it, and it is only as good as the labels. If one
of them says "various", the electrician shrugs and walks on.

Type hints are such labels on the parts of a program. Python runs the program and ignores them. A separate tool
compares them with the code. And there is a label that means "various", which switches the comparison off.

## Words you will meet

| Word | Meaning |
|---|---|
| Type hint | A note in the code that says what kind of value belongs here: `count: int` |
| Type checker | A tool that reads hints and code without running them, such as ty or mypy |
| `Any` | The hint that fits everything and allows everything, so nothing is checked |
| `object` | The hint that fits everything and allows almost nothing until you look |
| Union | A hint that lists alternatives, such as "a whole number or `None`" |
| Narrowing | What a checker learns from an `if`: once `None` is ruled out, the number remains |
| `TypedDict` | A description of a dictionary with known keys |
| Type guard | A function that answers "is it this type?" and that the checker believes |
| Cast | An order to the checker: "treat this as that type". Nothing is converted |

## The problem

Two sites send their bird counts as JSON, and one of them stores numbers as text. The team lead asks an assistant to
"add types", so that such mixtures are found early. The types arrive, the checker is green, and everybody relaxes.

The mixture is still there, and so is the wrong answer. What has changed is that people have stopped looking, because
the tool said yes. This lesson is about what that yes means.

## The first draft

The prompt:

> Add type hints to this script. It reads the volunteers' reports as JSON and prints the biggest flock and the
> observer for each site. The type checker must pass.

The heart of the answer, from [draft.py](draft.py):

```python
def biggest_flock(report: Dict[str, Any]) -> int:
    """Return the highest count in one report."""
    return max(report["counts"].values())


def observer_name(report: Dict[str, Any]) -> str:
    """Return the observer, or 'unknown' if nobody signed."""
    return report.get("observer", "unknown")


def find_report(reports: List[Dict[str, Any]], site: str) -> Dict[str, Any]:
    """Find the report of one site."""
    for report in reports:
        if report["site"] == site:
            return report
    return None  # type: ignore
```

And these are the two reports at the top of the file:

```text
{"site": "north bay", "observer": "Ana", "counts": {"robin": 9, "wren": 4}},
{"site": "south bay", "observer": null, "counts": {"robin": "8", "wren": "12"}}
```

`load_reports`, not shown, returns what `json.loads` gives. Ask the checker, then run it:

```bash
uv run ty check --output-format concise lessons/09-type-hints/draft.py
uv run python lessons/09-type-hints/draft.py
```

```text
All checks passed!
north bay: biggest flock 9, seen by Ana
south bay: biggest flock 8, seen by None
```

The second checker of this lesson, mypy, is satisfied as well. Now read the last line of the output again, with
the two reports next to it. Which hints in the code are untrue?

<details>
<summary>What is wrong with it</summary>

1. **`biggest_flock` says `int` and returns `"8"`.** The counts from the south bay are text. As text, `"8"` comes
   after `"12"`, as "b" comes after "a", so `max` picks the wrong bird.
2. **`observer_name` says `str` and returns `None`.** `get("observer", "unknown")` uses the default only if the
   key is **missing**. Here the key exists, with the value `null`.
3. **`find_report` says it always finds a report.** It returns `None` for an unknown site, and `# type: ignore`
   told the checker not to mention it. The caller will crash on `None["counts"]`.
4. **`biggest_flock` crashes for a site that saw no birds**, because `max` refuses an empty collection. No hint can
   say "not empty". That one needs a question: what if there is nothing?

The first two have one cause, the word `Any`. The rest of the lesson explains why. (`Dict` and `List` are only an old
spelling.)

</details>

## How it works

### Python stores the label and moves on

[unchecked.py](unchecked.py):

```python
def add(robins: int, wrens: int) -> int:
    return robins + wrens


print(add(3, 4))
print(add("3", "4"))
print(add.__annotations__)
```

```bash
uv run python lessons/09-type-hints/unchecked.py
```

```text
7
34
{'robins': <class 'int'>, 'wrens': <class 'int'>, 'return': <class 'int'>}
```

The second call breaks the promise twice and returns text. Python kept the hints on the function and did nothing
else with them. If you know C#, do not think of method signatures here: a Python hint is closer to a comment with a
fixed grammar. Some libraries read hints while the program runs, for example Pydantic (lesson 16). That is their
choice, not the language's.

### The checker reads the code without running it

```bash
uv run ty check --output-format concise lessons/09-type-hints/unchecked.py
```

```text
lessons/09-type-hints/unchecked.py:6:11: error[invalid-argument-type] Argument to function `add` is incorrect: Expected `int`, found `Literal["3"]`
lessons/09-type-hints/unchecked.py:6:16: error[invalid-argument-type] Argument to function `add` is incorrect: Expected `int`, found `Literal["4"]`
Found 2 diagnostics
```

Each line gives file, line, column, the name of the rule and the reason. `Literal["3"]` means "exactly the text 3".
A checker reads all the code, including the parts that no test reaches. It knows types, not values.

There are several checkers, and they do not always agree. [differ.py](differ.py) has three small functions:

```python
def untyped():
    return 1 + "one"


def letters(text: str) -> int:
    value = text.strip()
    value = len(value)
    return value


def first_bird(birds: list[str]) -> str:
    return birds[0] if birds else None
```

```bash
uv run ty check --output-format concise lessons/09-type-hints/differ.py
uv run mypy --cache-dir=/dev/null lessons/09-type-hints/differ.py
```

```text
lessons/09-type-hints/differ.py:2:12: error[unsupported-operator] Operator `+` is not supported between objects of type `Literal[1]` and `Literal["one"]`
lessons/09-type-hints/differ.py:12:12: error[invalid-explicit-return] Return type does not match returned value: expected `str`, found `str | None`
Found 2 diagnostics
lessons/09-type-hints/differ.py:7: error: Incompatible types in assignment (expression has type "int", variable has type "str")  [assignment]
lessons/09-type-hints/differ.py:8: error: Incompatible return value type (got "str", expected "int")  [return-value]
lessons/09-type-hints/differ.py:12: error: Incompatible return value type (got "str | None", expected "str")  [return-value]
Found 3 errors in 1 file (checked 1 source file)
```

(`--cache-dir=/dev/null` only keeps mypy from leaving a folder behind.)

| Function | ty | mypy | Why |
|---|---|---|---|
| `untyped` | Finds the error | Silent | By default mypy skips the body of a function without hints |
| `letters` | Accepts it | Two complaints | ty lets a name change its type; for mypy the first value decides |
| `first_bird` | Finds the error | Finds the error | A plain contradiction |

Pick one checker for a project and do not chase the other one's opinion. This course uses ty. Many existing projects
use mypy, and everything below holds for both unless the text says otherwise.

### How to write hints today

Assistants learned from many years of examples, so you will meet several generations of the same hint. Write the
middle column, and recognise the left one.

| Older code | Today | Since Python |
|---|---|---|
| `List[int]`, `Dict[str, int]` | `list[int]`, `dict[str, int]` | 3.9 |
| `from typing import Iterable` | `from collections.abc import Iterable` | 3.9 |
| `Optional[int]` | `int \| None` | 3.10 |
| `Union[int, str]` | `int \| str` | 3.10 |
| `Counts = Dict[str, int]` | `type Counts = dict[str, int]` | 3.12 |
| `T = TypeVar("T")`, then `def first(items: List[T]) -> T` | `def first[T](items: list[T]) -> T` | 3.12 |
| `def merge(self, other: "Site")` | `def merge(self, other: Site)` | 3.14 |

`Optional[int]` never meant "you may leave this argument out". It means "a number or `None`".

The `T` in `def first[T](items: list[T]) -> T` is a placeholder: whatever kind of thing is in the list, the same kind
comes out.

### `Any` is a hole, and it spreads

Now the main fault of the draft. `json.loads` can return anything, so its hint says `Any`. See what happens to
values made from it, in [spread.py](spread.py):

```python
data = json.loads('{"counts": {"robin": "3"}}')
robins = data["counts"]["robin"]
doubled = robins * 2

reveal_type(data)
reveal_type(robins)
reveal_type(doubled)
print("twice as many robins:", doubled)
```

`reveal_type` is a question to the checker: "what do you think this is?" When the program runs, the same function
prints the real type.

```bash
uv run ty check --output-format concise lessons/09-type-hints/spread.py
uv run python lessons/09-type-hints/spread.py
```

```text
lessons/09-type-hints/spread.py:8:13: info[revealed-type] Revealed type: `Any`
lessons/09-type-hints/spread.py:9:13: info[revealed-type] Revealed type: `Any`
lessons/09-type-hints/spread.py:10:13: info[revealed-type] Revealed type: `Any`
Found 3 diagnostics
Runtime type is 'dict'
Runtime type is 'str'
Runtime type is 'str'
twice as many robins: 33
```

Something taken out of an `Any` is `Any`. Something calculated from it is usually `Any` too. It fits every hint, so
`-> int` accepts it, and from there on the checker is **sure** that it holds a number.

`object` also accepts every value, but says: "this can be anything, so look before you use it".
[swapped.py](swapped.py) is the draft with that single word exchanged, `Dict[str, object]` instead of
`Dict[str, Any]`. No line of logic is different:

```bash
uv run ty check --output-format concise lessons/09-type-hints/swapped.py
```

```text
lessons/09-type-hints/swapped.py:17:16: error[missing-attribute] Object of type `object` has no attribute `values`
lessons/09-type-hints/swapped.py:22:12: error[invalid-explicit-return] Return type does not match returned value: expected `str`, found `object`
Found 2 diagnostics
```

We did not expect it to be this exact: the two findings are the two functions with untrue hints. This is the cheapest
review trick in the lesson. **Replace `Any` with `object`, run the checker, and read the list of things that nobody has
checked.**

### Narrowing: the checker reads your `if`

How do you get from `object`, or from `int | None`, to something useful? By asking, in ordinary Python.
From [narrowing.py](narrowing.py):

```python
def next_year(count: int | None) -> int:
    return count + 1


def describe(count: int | None) -> str:
    if count is None:
        return "not counted"
    return f"{count} seen"


def describe_short(count: int | None) -> str:
    return f"{count} seen" if count else "not counted"
```

```bash
uv run ty check --output-format concise lessons/09-type-hints/narrowing.py
uv run python lessons/09-type-hints/narrowing.py
```

```text
lessons/09-type-hints/narrowing.py:2:12: error[unsupported-operator] Operator `+` is not supported between objects of type `int | None` and `Literal[1]`
Found 1 diagnostic
3: 3 seen / 3 seen
0: 0 seen / not counted
None: not counted / not counted
```

`next_year` uses the value without asking and is reported. In `describe`, the `if` returns early for `None`, so
the line below it can only see an `int`. That is narrowing. `isinstance(x, int)`, comparing with a literal, and
`match` (lesson 11) narrow as well.

Now compare the two columns for `0`. "We looked and saw none" is a result, and `describe_short` loses it, because `0`
counts as false in an `if`. The checker accepts both. For numbers and text, write `is None` and not `if count`.

### Ask for little, return something exact

A parameter should name the least that the function needs. From [parameters.py](parameters.py):

```python
def total_of_list(counts: list[float]) -> float:
    return sum(counts)


def total(counts: Iterable[float]) -> float:
    return sum(counts)


def capitals(birds: Sequence[str]) -> list[str]:
    return [bird.title() for bird in birds]


whole_numbers = [3, 7]
print(total_of_list(whole_numbers))
print(total(whole_numbers))
print(capitals(["wren", "robin"]))
print(capitals("wren"))
```

```bash
uv run ty check --output-format concise lessons/09-type-hints/parameters.py
uv run python lessons/09-type-hints/parameters.py
```

```text
lessons/09-type-hints/parameters.py:17:21: error[invalid-argument-type] Argument to function `total_of_list` is incorrect: Expected `list[float]`, found `list[int]`
Found 1 diagnostic
10
10
['Wren', 'Robin']
['W', 'R', 'E', 'N']
```

Two things may surprise you.

A list of `int` is not accepted as a list of `float`, although a single `int` is accepted as a `float`. The reason
is that lists can change. If the function were allowed to take it, it could append `2.5`, and your list of whole
numbers would no longer be one. `Iterable` and `Sequence` have no `append`, so the problem does not exist.

And `capitals("wren")` passes. Text is a sequence of letters, each of which is text, so the hint is satisfied.
Both ty and mypy accept it. Where a single name is a likely mistake, ask for `list[str]`.

| Hint | It promises | Use it when the function |
|---|---|---|
| `Iterable[T]` | You can loop over it, perhaps only once | Loops once |
| `Collection[T]` | Also `len()` and `in`, and looping again | Loops twice, or counts |
| `Sequence[T]` | Also order and `items[0]` | Needs positions |
| `list[T]` | Also `append` | Changes the list |

For results it is the other way round. Return `list[str]`, not `Iterable[str]`, so that callers know what they
hold.

### Describe a dictionary, a choice, a constant

[shapes.py](shapes.py) shows four tools for data that is not a class:

```python
SITES: Final = {"north bay": 14, "south bay": 2}
type Sky = Literal["clear", "fog", "rain"]


class Weather(TypedDict):
    sky: Sky
    wind: int


@overload
def box_number(site: str, *, required: Literal[True]) -> int: ...
@overload
def box_number(site: str, *, required: bool = False) -> int | None: ...
def box_number(site, *, required=False):
    return SITES[site] if required else SITES.get(site)


monday: Weather = {"sky": "clear", "wind": 3}
tuesday: Weather = {"sky": "foggy", "wnid": 4}
print(monday["wind"], type(tuesday), tuesday)
print(box_number("north bay", required=True) + 1)
print(box_number("north bay") + 1)
SITES = {}
```

- **`TypedDict`** lists the keys of a dictionary and the type behind each.
- **`Literal`** allows only the values you list.
- **`Final`** means that the **name** gets no second value. The dictionary behind it can still change.
- **`overload`** describes a function whose result type depends on how you call it. The versions ending in `...`
  are for the checker only. The last `def` does the work. If you need more than two or three, write two functions.

```bash
uv run ty check --output-format concise lessons/09-type-hints/shapes.py
uv run python lessons/09-type-hints/shapes.py
```

```text
lessons/09-type-hints/shapes.py:21:20: error[missing-typed-dict-key] Missing required key 'wind' in TypedDict `Weather` constructor
lessons/09-type-hints/shapes.py:21:28: error[invalid-argument-type] Invalid argument to key "sky" with declared type `Sky` on TypedDict `Weather`: value of type `Literal["foggy"]`
lessons/09-type-hints/shapes.py:21:37: error[unknown-typed-dict-constructor-key] Unknown key "wnid" for TypedDict `Weather`
lessons/09-type-hints/shapes.py:24:7: error[unsupported-operator] Operator `+` is not supported between objects of type `int | None` and `Literal[1]`
lessons/09-type-hints/shapes.py:25:1: error[invalid-assignment] Reassignment of `Final` symbol `SITES` is not allowed: Symbol later reassigned here
Found 5 diagnostics
3 <class 'dict'> {'sky': 'foggy', 'wnid': 4}
15
15
```

The running program noticed none of it. A `TypedDict` is an ordinary dictionary. It protects a dictionary that
**you** write in code, not one that arrives from outside.

### Claims that nobody checks

Three tools overrule the checker. Each has honest uses, and each is what an assistant reaches for when the prompt says
"the type checker must pass".

- **`cast(int, value)`** converts nothing. It returns the same object and tells the checker to call it an `int`.
- **A `TypeIs` function** is a type guard, a test you write yourself. The checker believes its answer and does not
  look at how it was reached.
- **`# type: ignore`** hides every finding on its line, including those that appear next year. ty also has its own
  form, `# ty: ignore[rule-name]`, and the rule name keeps the hole small.

[smells.py](smells.py) uses the first two, and both lie:

```python
def is_count(value: object) -> TypeIs[int]:
    return isinstance(value, int | str)


def twice(value: object) -> int:
    if is_count(value):
        return value * 2
    return 0


def twice_with_cast(value: object) -> int:
    return cast(int, value) * 2
```

```bash
uv run ty check --output-format concise lessons/09-type-hints/smells.py
uv run python lessons/09-type-hints/smells.py
```

```text
All checks passed!
24 1212
24 1212
```

Twice twelve is 1212, and all checks passed. When you see one of the three in a draft, ask what the checker said
before it was added. That message is usually the real bug report.

### Hints are evaluated late

Until Python 3.13, a hint was calculated when Python reached the `def`. A class could not mention itself without
quotation marks, and many files began with `from __future__ import annotations` for that reason. Since
Python 3.14, a hint is calculated only when somebody asks for it. From [lazy.py](lazy.py):

```python
class Sighting:
    def merge(self, other: Sighting) -> Sighting:
        return self


def record(bird: str, count: itn) -> Sighting:
    return Sighting()


print("recorded:", type(record("robin", 3)).__name__)
try:
    print(record.__annotations__)
except NameError as error:
    print("NameError:", error)
```

```bash
uv run python lessons/09-type-hints/lazy.py
uv run ty check --output-format concise lessons/09-type-hints/lazy.py
```

```text
recorded: Sighting
NameError: name 'itn' is not defined
lessons/09-type-hints/lazy.py:6:30: error[unresolved-reference] Name `itn` used when not defined
Found 1 diagnostic
```

The quotation marks are gone, but there is a price. On Python 3.13, a misspelled hint like this one stopped the program
at the `def`. Now it runs until something reads the hints, which may be a web framework in production. Run the
checker, and you read them first.

### The repair: check once, where the data comes in

A hint cannot know what a stranger will send. So look at the data in one place, at the border, and give it an
honest type there. From [fixed.py](fixed.py):

```python
class Report(TypedDict):
    site: str
    observer: str | None
    counts: dict[str, int]


def parse_count(value: object) -> int:
    """Accept 12 and "12". Everything else is a ValueError."""
    if isinstance(value, bool) or not isinstance(value, int | str):
        raise ValueError(f"a count must be a whole number, not {value!r}")
    count = int(value)
    if count < 0:
        raise ValueError(f"a count cannot be negative: {count}")
    return count


def parse_report(data: object) -> Report:
    """Turn unknown data into a report, or say why it is none."""
    if not isinstance(data, dict):
        raise ValueError(f"a report must be an object, not {data!r}")
    site, observer, counts = data.get("site"), data.get("observer"), data.get("counts")
    if not isinstance(site, str) or not isinstance(observer, str | None) or not isinstance(counts, dict):
        raise ValueError(f"a report needs a site, an observer or null, and counts: {data!r}")
    return Report(site=site, observer=observer, counts={bird: parse_count(count) for bird, count in counts.items()})
```

Both parameters are `object`, so the functions have to look. A bare `int(value)` would not be enough: it turns `true`
into 1 and 2.9 into 2, accepts -5, and answers `null` with a `TypeError`. Here every bad value gives the same kind of
error, next to the data and not three functions later. After this border the hints are true, and the rest can be short:

```python
def biggest_flock(report: Report) -> int:
    return max(report["counts"].values(), default=0)


def observer_name(report: Report) -> str:
    return report["observer"] or "unknown"


def find_report(reports: list[Report], site: str) -> Report | None:
    return next((report for report in reports if report["site"] == site), None)
```

`next(..., None)` takes the first match, or `None` if there is none. The hint of `find_report` admits that, so the
checker forces the caller to deal with it.

![Two lanes with four steps each. Upper lane: a report holds counts as text, json.loads returns Any, biggest_flock promises an int while the checker stays silent, and the program prints 8. Lower lane: the same report goes through parse_report, which takes object and must look, biggest_flock receives real numbers, and the program prints 12.](images/any-or-object.png)

```bash
uv run ty check --output-format concise lessons/09-type-hints/fixed.py
uv run python lessons/09-type-hints/fixed.py
```

```text
All checks passed!
north bay: biggest flock 9, seen by Ana
south bay: biggest flock 12, seen by unknown
old quay: no report
```

The checker prints the same sentence as at the start. This time it is worth something. For thirty fields, let a
library do this from the hints: see [lesson 16](../16-http-validation/README.md).

## Let the tools find it

Neither checker is at its strictest by default. Both can be told to report the place where an `Any` leaves a
function that promised something better:

```bash
uv run ty check --error unsound-return --output-format concise lessons/09-type-hints/draft.py
uv run mypy --strict --cache-dir=/dev/null lessons/09-type-hints/draft.py
```

```text
lessons/09-type-hints/draft.py:26:12: error[unsound-return] Unsound return statement: `Any` is not a subtype of `str`
Found 1 diagnostic
lessons/09-type-hints/draft.py:16: error: Returning Any from function declared to return "list[dict[str, Any]]"  [no-any-return]
lessons/09-type-hints/draft.py:21: error: Returning Any from function declared to return "int"  [no-any-return]
lessons/09-type-hints/draft.py:26: error: Returning Any from function declared to return "str"  [no-any-return]
Found 3 errors in 1 file (checked 1 source file)
```

On this file mypy's strict mode finds more. Swapping in `object` found both faults with either tool.

Ruff reports the old spelling (`UP006`, `UP035`) without being asked. Two useful groups have to be switched on:
`ANN` for missing hints, and `PGH003` for ignore comments without a rule name:

```bash
uv run ruff check --isolated --select PGH003,ANN --output-format concise lessons/09-type-hints/draft.py lessons/09-type-hints/differ.py
```

```text
lessons/09-type-hints/differ.py:1:5: ANN201 Missing return type annotation for public function `untyped`
lessons/09-type-hints/draft.py:34:18: PGH003 Use specific rule codes when ignoring type issues
Found 2 errors.
```

What none of these runs finds: a zero treated as "nothing", text passed where a list of texts was meant, a guard
that lies, and outside data that does not match its `TypedDict`.

## Design guidance

- **Hint the borders first:** function parameters and results. Inside a function the checker works out most types.
- **Use `object` for "I do not know yet"** and `Any` only when you mean "stop checking here". Write down why.
- **Parse once.** Outside the border function, no code should test whether a count is text.

**Adding hints to an old code base.** Do it in slices, and keep each slice green:

1. Run the checker on everything as it is, and fix only the findings that are real bugs.
2. Put it into the automatic checks, so that nothing gets worse. ty has a `--baseline` option that remembers old
   findings (a preview feature today). With mypy you can switch single modules to strict.
3. Hint the functions that read files, requests and databases, and give each a parsing function.
4. Then hint the functions that most other code calls, and every function that you change anyway.

## Reviewing AI-written type hints

1. Search the change for `Any`, `cast`, `ignore`, and bare `dict` or `list`. Each needs a reason.
2. Where does the data come from? Is there one function between the outside and the first exact hint?
3. Can any path return `None` while the hint denies it? Look at `.get(...)`, at early returns and at loops that
   may find nothing.
4. Does an `if value:` treat `0` or `""` as missing?
5. Replace `Any` with `object` and run the checker. Read what appears.

A follow-up prompt: *"No `Any`, `cast` or `ignore` may be left in this file. Data from `json.loads` may be used only
after a function that takes `object` has checked it. Show me which input it rejects."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| The checker is green and the output is wrong | `Any` came in at the border | `object`, and a parsing function |
| `Operator + is not supported` with `int \| None` | A possible `None` is used without asking | `if x is None:` and a decision |
| `None` in the output although `.get` has a default | The key exists, with the value `None` | `data.get("x") or "unknown"`, or parse it |
| `Expected list[float], found list[int]` | Lists can change, so the types must match exactly | `Iterable[float]` or `Sequence[float]` |

## Break it, then fix it

[broken.py](broken.py) sums up the counts of a site:

```python
def summary(counts: Iterable[int]) -> str:
    return f"{sum(counts)} birds in {sum(1 for _ in counts)} flocks"


print(summary([9, 4]))
print(summary(int(word) for word in "8 12".split()))
```

```bash
uv run python lessons/09-type-hints/broken.py
uv run ty check --output-format concise lessons/09-type-hints/broken.py
```

```text
13 birds in 2 flocks
20 birds in 0 flocks
All checks passed!
```

Twenty birds in no flocks. Change **only the hint**, so that the checker points at the call that cannot work. Then
repair that call.

<details>
<summary>Hint</summary>

How often does `summary` walk through `counts`? Which row of the table in "Ask for little" promises that? The second
call passes a generator, which can be walked through once (lesson 12).

</details>

<details>
<summary>Solution</summary>

`Iterable` promises one walk, and the function needs two. The first `sum` uses the generator up, and the second
finds nothing. `Collection` promises that you can walk again:

```python
from collections.abc import Collection


def summary(counts: Collection[int]) -> str:
    return f"{sum(counts)} birds in {len(counts)} flocks"
```

Now ty reports the second call: it expected a `Collection[int]` and found a `GeneratorType[int, None, None]`. Make
it a list with square brackets: `summary([int(word) for word in "8 12".split()])`.

</details>

## The story so far

The reports now enter through one function, and behind it the hints are true. A `Report` is still a dictionary,
with square brackets, quoted keys and functions lying around it. Lesson 10 puts data and the functions that belong
to it together, and asks when that is worth it.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Hints everywhere | Better completion, safe renaming, early errors | More text; discipline to keep it honest |
| `object` at the border | The checker forces you to look | A parsing function to write |
| `Any` | Quick, fits everything | Every value that comes from it is unchecked |
| `TypedDict` | Fits existing JSON code, no conversion | No methods, no check while running |

## Check yourself

**1. `def add(a: int, b: int)` is called with two pieces of text. What does Python do?**

<details>
<summary>Answer</summary>

It runs the function, and `+` joins the texts. Hints are stored, not enforced. Only a checker, or a library that
reads hints on purpose, objects.

</details>

**2. What is the difference between `Any` and `object` for a value you know nothing about?**

<details>
<summary>Answer</summary>

Both accept every value. With `Any` you may then do everything, unchecked. With `object` you may do almost nothing
until an `isinstance` or a similar test has narrowed it.

</details>

**3. `data.get("wind", 0)` returned `None`. How is that possible?**

<details>
<summary>Answer</summary>

The key `"wind"` is there, with the value `None`, for example from a JSON `null`. The second argument of `get` is
used only when the key is missing.

</details>

**4. Your checker is green. Name two faults it can still have missed.**

<details>
<summary>Answer</summary>

Any two of these: a value that came from `Any`; a wrong `cast` or type guard; a line with `# type: ignore`; a zero
handled as "missing"; wrong data from outside; a correct type with a wrong value.

</details>

## Key points

- Python stores hints and does not check them. A checker reads them and does not run the code.
- A green checker says that the code agrees with its labels. It does not say that the labels are true.
- `Any` spreads from value to value. `object` makes you look first.
- Compare with `is None`, not with truth, when zero or empty text is a real answer.
- Turn outside data into an honest type once, at the border.
- `cast`, `ignore` and hand-written guards are claims. Ask what they silence.

## Read more

- [The `typing` module](https://docs.python.org/3/library/typing.html)
- [Annotations and how they are evaluated](https://docs.python.org/3/library/annotationlib.html#annotation-semantics)
- [Rules of the ty checker](https://docs.astral.sh/ty/reference/rules/)
- [mypy: using it with an existing code base](https://mypy.readthedocs.io/en/stable/existing_code.html)

To check everything in this lesson automatically: `bash lessons/09-type-hints/verify.sh`

# 08. Let the tools remember the style

[Previous: Projects with uv](../07-projects-uv/README.md) | [Course home](../../README.md) | [Next: Type hints](../09-type-hints/README.md)

**Time:** 60 to 75 minutes | **You need:** lessons 03 to 07

**After this lesson you can** stop learning style rules by heart; set up a formatter and a linter that work in
your editor, before a commit and in the build; modernise an old file in minutes; switch single rules off for a
stated reason; and say what a clean result does **not** tell you.

## In plain words

Before a choir sings, somebody plays one note, and everybody tunes to it. Nobody argues whether this A is a
beautiful A. It is the common one, and without it forty good voices sound bad together.

The tuning takes a minute and needs no talent. That is the point: once it is done, the conductor can spend the
rehearsal on the music, on tempo and expression, and not on "you there, a little higher".

Code written by several people, some of them machines, needs a common note as well. How many spaces, which
quotes, in which order the imports stand: any answer will do as long as everybody has the same. So let a program
play the note.

But a choir that is perfectly in tune can still sing the wrong song. No tuning fork notices. Keep that in mind
when a tool tells you that all checks have passed.

## Words you will meet

| Word | Meaning |
|---|---|
| PEP 8 | The style guide for Python, written for the standard library and used nearly everywhere |
| Pythonic | Using the language the way its experienced users expect |
| Formatter | A program that rewrites the layout of code and never its meaning |
| Linter | A program that reads code and reports suspicious or outdated patterns |
| Rule | One pattern a linter looks for, with a code such as `F401` |
| Safe and unsafe fix | A repair meant to keep the behaviour; one that may change it |
| Suppression | A comment that silences one rule in one place |
| Docstring | The text in triple quotes at the start of a module, class or function |
| Pre-commit hook | A check that runs by itself when you commit |

## The problem

A team receives a script from an assistant. It has type hints, docstrings, short functions and four spaces
everywhere. The review takes three minutes, mostly about names. The report goes out: one starling at the reeds.

The volunteers at the reeds counted twelve hundred.

## The first draft

The prompt:

> Write a script that reads our sightings file, adds up the birds per site and prints a report. Clean code,
> please: follow PEP 8, use type hints and docstrings.

The answer, from [draft.py](draft.py):

```python
import csv
import sys
from typing import Dict, List, Optional


def read_sightings(path: str) -> List[List[str]]:
    """Read the file and return one list of fields per sighting."""
    f = open(path, "r")
    lines = f.read().splitlines()[1:]
    f.close()
    return [line.split(",") for line in lines]


def totals_per_site(rows: List[List[str]], only: Optional[str] = None) -> Dict[str, int]:
    """Return the number of birds per site, highest total first."""
    totals: Dict[str, int] = {}
    for i in range(len(rows)):
        site = rows[i][0]
        if only == None or site == only:
            try:
                totals[site] = totals.get(site, 0) + int(rows[i][2])
            except:
                pass
    return totals


if __name__ == "__main__":
    for site, total in totals_per_site(read_sightings(sys.argv[1])).items():
        print("%-10s %6d" % (site, total))
```

```bash
cat lessons/08-tools-enforce-style/sightings.csv
uv run python lessons/08-tools-enforce-style/draft.py lessons/08-tools-enforce-style/sightings.csv
```

```text
site,bird,count
dunes,curlew,14
harbour,gull,230
reeds,starling,"1,200"
reeds,bittern,1
dunes,plover,41
dunes          55
harbour       230
reeds           1
```

Look for two kinds of fault: what makes the result wrong, and what only makes the code old-fashioned. One line
of documentation is untrue as well.

<details>
<summary>What is wrong with it</summary>

1. **`except: pass` throws a row away.** `split(",")` cuts `"1,200"` in two, `int('"1')` fails, and the failure
   is swallowed. The module `csv`, which would read this correctly, is imported and never used.
2. **The docstring says "highest total first".** Nothing sorts. The report is in the order of the file.
3. **The style is ten years old:** `List` and `Optional`, `%` formatting, `range(len(rows))`, `== None`,
   `open` without `with`.

</details>

## How it works

### PEP 8 on one page

| Subject | The agreement | Who takes care of it |
|---|---|---|
| Indentation | 4 spaces, never tabs | Formatter |
| Line length | 79 in PEP 8; many teams choose 88 to 120 | Formatter |
| Spaces | `x = 1`, `f(a, b)`, `f(size=1)`, `x[1:3]` | Formatter |
| Blank lines | Two around functions and classes, one around methods | Formatter |
| Quotes | PEP 8: be consistent. Ruff: double quotes | Formatter |
| Imports | At the top: standard library, packages, your own; one block each | Linter, repaired automatically |
| Names | `snake_case`, `PascalCase` for classes, `UPPER_CASE` for constants | Linter, if you ask for it |
| `None` | `is None`, never `== None` | Linter, if you ask for it (more below) |
| Comments | Say why. The code already says what | You |
| Consistency | Within a file it matters more than any single rule here | You |

PEP 8 asks you to break it when following it makes code worse, or when the code around it does something else.

You need to **recognise** all this when reading. You need not produce it by hand.

### What "Pythonic" means, judged by examples

The word is used for two things: "uses the language well", and, less helpfully, "short". Compare:

| Before | After | Verdict |
|---|---|---|
| `for i in range(len(birds)):` with `birds[i]` | `for bird in birds:` | Better: one thing less that can be wrong |
| `if len(birds) == 0:` | `if not birds:` | Usual. Not when `birds` may be `None` and that means something else |
| `get_total()`, `set_total()` around one field | A plain attribute, `site.total` | Better: a property can be added later without changing callers |
| `f = open(p)` and `f.close()` | `with open(p) as f:` | Better: closes after an error too |
| `if key in d: x = d[key]` and an `else` | `x = d.get(key, 0)` | Better, if 0 is a true answer |
| Six lines with a loop and two conditions | One comprehension with two `for` and two `if` | Worse: short and unreadable |
| `for b in birds: print(b)` | `[print(b) for b in birds]` | Worse: builds a list to throw away |
| A class with one method and no data | A function | Better, unless a library demands the class |

So the test is not length. It is: **can the reader see the intention without simulating the code?**

### Two commands

Ruff contains a formatter and a linter. They do different jobs:

```bash
uv run ruff format --isolated --line-length 120 --check lessons/08-tools-enforce-style/draft.py
uv run ruff check --isolated --output-format concise lessons/08-tools-enforce-style/draft.py
```

```text
1 file already formatted
lessons/08-tools-enforce-style/draft.py:7:8: F401 [*] `csv` imported but unused
lessons/08-tools-enforce-style/draft.py:9:1: UP035 `typing.Dict` is deprecated, use `dict` instead
lessons/08-tools-enforce-style/draft.py:9:1: UP035 `typing.List` is deprecated, use `list` instead
lessons/08-tools-enforce-style/draft.py:12:34: UP006 [*] Use `list` instead of `List` for type annotation
lessons/08-tools-enforce-style/draft.py:12:39: UP006 [*] Use `list` instead of `List` for type annotation
lessons/08-tools-enforce-style/draft.py:14:9: SIM115 Use a context manager for opening files
lessons/08-tools-enforce-style/draft.py:20:27: UP006 [*] Use `list` instead of `List` for type annotation
lessons/08-tools-enforce-style/draft.py:20:32: UP006 [*] Use `list` instead of `List` for type annotation
lessons/08-tools-enforce-style/draft.py:20:50: UP045 [*] Use `X | None` for type annotations
lessons/08-tools-enforce-style/draft.py:20:75: UP006 [*] Use `dict` instead of `Dict` for type annotation
lessons/08-tools-enforce-style/draft.py:22:13: UP006 [*] Use `dict` instead of `Dict` for type annotation
lessons/08-tools-enforce-style/draft.py:28:13: E722 Do not use bare `except`
lessons/08-tools-enforce-style/draft.py:28:13: S110 `try`-`except`-`pass` detected, consider logging the exception
lessons/08-tools-enforce-style/draft.py:35:15: UP031 Use format specifiers instead of percent format
Found 14 errors.
[*] 8 fixable with `--fix`.
```

`--isolated` means "ignore all settings files", so you see the same as we do. In a project you leave it out.

The layout is perfect, and there are fourteen findings. A **formatter** has one output for each program and
nothing to discuss. A **linter** has opinions: `F401` hints at the real fault (why import `csv` and not use
it?), and `E722` with `S110` points straight at it. The letters name the family a rule comes from: `F` for
unused and undefined names, `UP` for outdated syntax, `SIM` for simplifications, `B` for likely bugs, `S` for
security. `uv run ruff rule E722` explains any rule, with an example.

`[*]` marks what `--fix` repairs by itself.

### What is on by default, and what is not

If you have used Ruff before, or if your assistant has, this part is probably out of date in your head. Until
version 0.15 the default was a careful set of 59 rules. Version 0.16, in July 2026, raised that to over 400.
[count_rules.sh](count_rules.sh) asks Ruff itself:

```bash
bash lessons/08-tools-enforce-style/count_rules.sh
bash lessons/08-tools-enforce-style/count_rules.sh --select E,F,I,B,UP
```

```text
407
147
```

The second line is the surprise. `select = ["E", "F", "I", "B", "UP"]` is a setting from countless articles, and
assistants like to write it. It used to **add** rules. Now it **replaces** 407 rules by 147. To add to the
defaults, use `extend-select`.

And something went missing in the new set:

```bash
uv run ruff check --isolated --select E711 --output-format concise lessons/08-tools-enforce-style/draft.py
```

```text
lessons/08-tools-enforce-style/draft.py:25:20: E711 Comparison to `None` should be `cond is None`
Found 1 error.
1 unsafe fix available with `--fix --unsafe-fixes`.
```

`== None` is the first thing PEP 8 purists correct, the old default found it, and none of the 407 rules
reports it. Look at the fourteen findings again: line 25 is not among them.

| On by default in 0.17 | Off by default |
|---|---|
| `F401`, `F841` unused imports and variables | `E711`, `E712`, `E721` comparing with `None`, `True`, types |
| `I001` order of imports | `E501` line too long (the formatter wraps what it can) |
| `B006`, `B008`, `B023` the traps of lesson 05 | `B905` `zip` without `strict=` (lesson 04) |
| `E722`, `S110`, `BLE001` swallowed errors | `N` names, apart from invalid module names |
| `UP...` outdated syntax | `D` docstrings, `ANN` missing type hints |
| `RUF100` suppressions that are not needed | `S101` `assert`, `T201` `print` |

The [full list](https://docs.astral.sh/ruff/default-rules/) is long; you do not have to read it. Know how to ask
instead of remembering, because the set will change again.

### Before and after: an old file

[legacy.py](legacy.py) has the marks of a long life: Python 2 leftovers, a class because there was always a
class, names in another language's style.

```python
# -*- coding: utf-8 -*-
from __future__ import print_function
import sys, os
from collections import OrderedDict
from typing import List

class SightingManager(object):
    def __init__(self, fileName):
        self.fileName = fileName
        self.totals   = OrderedDict()

    def getTotals( self ):
        return self.totals

    def loadFile( self ):
        handle = open(self.fileName, 'r')
        rows = handle.readlines()
        handle.close()
        for i in range(1, len(rows)):
            parts = rows[i].strip().split(',')
            if not parts[0] in self.totals.keys():
                self.totals[parts[0]] = 0
            self.totals[parts[0]] = self.totals[parts[0]] + int(parts[2])

    def printReport( self ):
        for key in sorted(list(self.totals.keys())):
            if self.totals[key] != None and self.totals[key] > 0 :
                print("{0}: {1} birds".format(key, self.totals[key]))
```

Work on a copy. First the linter with `--fix`, then the formatter, because fixes can leave untidy lines:

```bash
mkdir .scratch-08
cp lessons/08-tools-enforce-style/legacy.py .scratch-08/legacy.py
uv run ruff check --isolated --fix --output-format concise .scratch-08/legacy.py
uv run ruff format --isolated .scratch-08/legacy.py
cat .scratch-08/legacy.py
```

```text
.scratch-08/legacy.py:14:18: SIM115 Use a context manager for opening files
.scratch-08/legacy.py:19:20: SIM118 Use `key in dict` instead of `key in dict.keys()`
.scratch-08/legacy.py:24:20: C414 Unnecessary `list()` call within `sorted()`
Found 10 errors (7 fixed, 3 remaining).
2 unsafe fixes available with `--fix --unsafe-fixes`.
1 file reformatted
import sys
from collections import OrderedDict


class SightingManager:
    def __init__(self, fileName):
        self.fileName = fileName
        self.totals = OrderedDict()

    def getTotals(self):
        return self.totals

    def loadFile(self):
        handle = open(self.fileName, "r")
        rows = handle.readlines()
        handle.close()
        for i in range(1, len(rows)):
            parts = rows[i].strip().split(",")
            if not parts[0] in self.totals.keys():
                self.totals[parts[0]] = 0
            self.totals[parts[0]] = self.totals[parts[0]] + int(parts[2])

    def printReport(self):
        for key in sorted(list(self.totals.keys())):
            if self.totals[key] != None and self.totals[key] > 0:
                print(f"{key}: {self.totals[key]} birds")


if __name__ == "__main__":
    manager = SightingManager(sys.argv[1])
    manager.loadFile()
    manager.printReport()
```

Check that it still does the same:

```bash
uv run python .scratch-08/legacy.py lessons/08-tools-enforce-style/last_year.csv
rm -r .scratch-08
```

```text
dunes: 48 birds
harbour: 198 birds
reeds: 2 birds
```

Two commands removed the coding line, the `__future__` import, unused imports, `object`, `.format()` and the
uneven spacing. What stayed is the **design**: a class with a getter, a hand-made CSV reader, camelCase, and an
index loop. No tool renames a public method for you, since other files may use it.

The rest is judgement, and it took a person or an assistant with a clear order. [fixed.py](fixed.py) is what
remains of both programs:

```python
def parse_count(text: str) -> int:
    """Return a whole number such as 41 or 1,200. Any other text raises ValueError."""
    if not re.fullmatch(r"[0-9]+|[1-9][0-9]{0,2}(,[0-9]{3})+", text):
        raise ValueError(f"not a count: {text!r}")
    return int(text.replace(",", ""))


def totals_per_site(path: Path) -> Counter[str]:
    """Return the number of birds per site. A row that cannot be read raises ValueError."""
    totals: Counter[str] = Counter()
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file, restval=""):
            if None in row:
                raise ValueError(f"too many fields: {row}")
            totals[row["site"]] += parse_count(row["count"])
    return totals
```

```bash
uv run python lessons/08-tools-enforce-style/fixed.py lessons/08-tools-enforce-style/sightings.csv
```

```text
reeds        1201
harbour       230
dunes          55
```

Why the pattern? The obvious repair is `int(text.replace(",", ""))`. It finds the starlings, and it turns `2,5`
into 25 birds without an error. The pattern accepts a comma only in front of three digits. `None in row` catches a
`1,200` that somebody typed without quotes: it arrives as two fields, and the reader would otherwise count one bird.

One more observation. Give `legacy.py` the new file with `"1,200"`, and it stops with a `ValueError` that names
the bad value. The ugly program is honest, and the tidy one from the assistant was not. Style and correctness
are two different questions.

### Safe fixes, unsafe fixes, and a safe one that breaks a program

`--fix` applies only fixes that Ruff calls **safe**. `--unsafe-fixes` adds those that can change behaviour or
drop a comment. `list(x)[0]`, for example, becomes `next(iter(x))`. That is faster, but with nothing in `x` it
raises `StopIteration` where there was an `IndexError`. Look at unsafe fixes with `--diff` before you take them.

"Safe" refers to the file Ruff is looking at. The folder [project](project) has a module with helpers, and a
report that takes everything from there:

```python
# common.py
from statistics import mean

# report.py
from common import mean, share
```

```bash
cp -r lessons/08-tools-enforce-style/project .scratch-08
uv run python .scratch-08/report.py
uv run ruff check --fix .scratch-08
uv run ruff check .scratch-08
uv run python .scratch-08/report.py
rm -r .scratch-08
```

```text
mean: 95 share of the harbour: 81%
Found 1 error (1 fixed, 0 remaining).
All checks passed!
Traceback (most recent call last):
  File "/workspaces/Modern-Python/.scratch-08/report.py", line 3, in <module>
    from common import mean, share
ImportError: cannot import name 'mean' from 'common' (/workspaces/Modern-Python/.scratch-08/common.py)
```

`common.py` does not use `mean`, so the import went away as unused. The linter is satisfied, and the program no
longer starts. The best repair is to import `mean` in `report.py` from where it lives. If the module really is
meant to pass names on, say so: `__all__ = ["mean", "share"]` in `common.py`. Ruff respects it, and so do
readers. And run your tests **after** `--fix`, as you would after any other change.

### Choosing rules in `pyproject.toml`

[project/pyproject.toml](project/pyproject.toml) holds the settings. Ruff finds the nearest file by itself:

```toml
[project]
name = "bird-report"
version = "1.0.0"
requires-python = ">=3.15"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
extend-select = [
    "E711", "E712", "E713", "E721",  # comparisons that the defaults no longer check
    "B",                             # all of bugbear, not only the default part
    "N",                             # naming
    "S",                             # security
    "PGH004",                        # a noqa must name its rule
]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]  # tests are made of assert
```

`requires-python` matters more than it looks: Ruff proposes only syntax that this version understands. Without
it, Ruff 0.17 assumes 3.11 and reports the built-in `frozendict` as an undefined name.

`per-file-ignores` is for a **kind of file**: tests, generated code, scripts. For a single line, use a
suppression with the code **and the reason**:

```python
from statistics import mean  # noqa: F401  report.py imports it from here
```

Newer versions also accept `# ruff: ignore[F401]`, at the end of the line or on the line above. `# noqa` without
a code silences everything on that line, including the fault somebody adds next year. The exercise is about
that.

### Three places, one set of rules

![Step 1: on save, the editor formats and fixes. Step 2: on commit, a hook checks the changed files. Step 3: the build checks everything and cannot be skipped. Step 4: in review, a person asks whether the answer is right and the docstring true.](images/four-places.png)

**1. On save.** The dev container has the Ruff extension. In VS Code, `.vscode/settings.json` needs:

```json
{
  "[python]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.codeActionsOnSave": {
      "source.fixAll.ruff": "explicit",
      "source.organizeImports.ruff": "explicit"
    }
  }
}
```

This is where the promise of this lesson comes true. Type `x={'a':1}` and save. You see the right form every
time, and after some weeks you write it yourself.

**2. On commit**, for example with [pre-commit](https://pre-commit.com), in `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
```

A hook is a convenience: everybody can skip it, and it must be installed once per clone. Keep `rev` equal to the
version in your lock file, or the two will disagree.

**3. In the build**, which nobody can skip. These lines only check, they change nothing:

```yaml
      - run: uv run ruff format --check
      - run: uv run ruff check --output-format github
```

If you can afford only one of the three, take the build.

### An old code base

A thousand findings on the first day lead to one result: the tool is switched off. Go in steps.

1. **Format everything in one commit** that contains nothing else. List that commit in a file
   `.git-blame-ignore-revs`. GitHub then skips it in the blame view, and so does Git once you set
   `blame.ignoreRevsFile`, so the real authors stay visible.
2. **Look at the numbers** with `uv run ruff check --statistics`, and take the family with the least trouble.
3. **Freeze what exists.** New code must be clean, old findings are marked:

```bash
mkdir .scratch-08
cp lessons/08-tools-enforce-style/draft.py .scratch-08/draft.py
uv run ruff check --isolated --add-noqa="old code" .scratch-08/draft.py
grep noqa .scratch-08/draft.py
uv run ruff check --isolated .scratch-08/draft.py
rm -r .scratch-08
```

```text
Added 8 noqa directives.
import csv  # noqa: F401 old code
from typing import Dict, List, Optional  # noqa: UP035 old code
def read_sightings(path: str) -> List[List[str]]:  # noqa: UP006 old code
    f = open(path, "r")  # noqa: SIM115 old code
def totals_per_site(rows: List[List[str]], only: Optional[str] = None) -> Dict[str, int]:  # noqa: UP006, UP045 old code
    totals: Dict[str, int] = {}  # noqa: UP006 old code
            except:  # noqa: E722, S110 old code
        print("%-10s %6d" % (site, total))  # noqa: UP031 old code
All checks passed!
```

4. **Clean up when you touch a file.** Search for `old code`. `RUF100` tells you when a mark is no longer needed.

The marks do not repair anything. The program above still loses the starlings, now with a green result. Read the
`E722` and `S110` entries before you freeze them, not after.

### Docstrings

A docstring stands first in a module, class or function. Editors show it, `help()` prints it, and assistants
read it. The first line says in one sentence what a caller gets. Then, if needed, what is not obvious:

```python
def parse_count(text: str) -> int:
    """Return a whole number such as 41 or 1,200. Any other text raises ValueError."""
```

Types are already in the signature, so do not repeat them. What belongs here is what the signature cannot say:
units, errors, whether an argument is changed, what "nothing found" looks like. Ruff's `D` rules check that a
docstring exists and has the usual form.

## Let the tools find it, and what no tool finds

Repair all fourteen findings in the draft in the most obvious way: `except ValueError: continue`, `with open`,
new type names. Ruff will be content, and the reeds still have one starling. What no linter sees:

- **A wrong result.** It has never seen your data.
- **A docstring that is not true.** "Highest total first" is a well-formed sentence.
- **A misleading name.** `average` that holds a sum passes every rule.
- **Missing code:** the check nobody wrote, the case nobody thought of.
- **Whether the class should exist at all.**

These are the subjects of a review. The tools buy you the time for them.

## Settings as instructions for an assistant

An assistant that can run commands uses the same tools as you do, and rules in a file work better than wishes in
a prompt. "Write clean code" can mean anything. "The command must pass" cannot. A few lines in `AGENTS.md`:

```markdown
## Before you say that you are done
- Run `uv run ruff check --fix`, `uv run ruff format` and the tests, in this order.
- Do not change the settings in `pyproject.toml` to make a finding disappear.
- A suppression names its rule and a reason. Never write a bare `# noqa`.
- Never catch an exception only to ignore it.
```

The second and third lines are there because a tool that is told to reach "no findings" will find the shortest
way, just as a person in a hurry would. In a review, look at the settings file and at new suppressions first.

## Design guidance

- **Agree once, then stop discussing.** Take the formatter's layout, even where you would do it differently.
- **Extend the defaults.** Replace them only if you want fewer rules, and know that you do.
- **Pin the version** in the lock file. A new minor version of Ruff may change the default rules.
- **Every exception needs a reason,** next to the exception.
- **Do not mix** formatting and changes of behaviour in one commit. Nobody can review the mixture.

## Reviewing AI-written code

1. Did the settings or the ignore lists change? Why?
2. Which suppressions are new, and is each reason true?
3. Is there an `except` that does nothing?
4. Does each docstring say what the code does **now**?
5. Did the tests run after the automatic fixes?

A follow-up prompt: *"For every except block and every noqa in this change, show an input that reaches it, and
what the user sees then. Remove the ones you cannot justify."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Fewer findings after adding `select` | It replaces the defaults | `extend-select` |
| `ImportError` after `--fix` | An import that another file used | `__all__`, or import from the source |
| `Undefined name` for a new built-in | No `requires-python` | Set it in `pyproject.toml` |
| Editor and build disagree | Two versions of Ruff | One version, from the lock file |
| `Unused noqa directive` | The problem is gone, or the rule is off | Delete the comment |
| Huge difference in a small pull request | The first save formatted the whole file | Format everything once, on its own |
| Clean result, wrong numbers | The question was never the linter's | A test |

## Break it, then fix it

In [broken.py](broken.py) a volunteer typed the hours as "2,5", with a comma, as is usual in many countries:

```python
def read_hours(text):
    try:
        return float(text)
    except:  # noqa
        return 1.0


birds = 120
hours = read_hours("2,5")
print(f"{birds / hours:.0f} birds per hour")
```

```bash
uv run python lessons/08-tools-enforce-style/broken.py
uv run ruff check --isolated lessons/08-tools-enforce-style/broken.py
```

```text
120 birds per hour
All checks passed!
```

It should be 48. Find a Ruff option that shows what is hidden, and a rule that forbids hiding it like this. Then
repair the function.

<details>
<summary>Hint</summary>

`uv run ruff check --help` has a section on suppressions. The rule is mentioned in the settings above.

</details>

<details>
<summary>Solution</summary>

`--ignore-noqa` shows `E722 Do not use bare except`, and `--extend-select PGH004` reports the `# noqa` without a
code. Writing `# noqa: E722` would satisfy the rule and leave the fault. The real one is that a value nobody
understood became 1.0. So accept what you know, and let everything else fail:

```python
def read_hours(text):
    """Return the hours. The decimal sign may be a comma or a point."""
    return float(text.replace(",", "."))
```

No `try` is needed: `float` raises a `ValueError` for text that is not a number. Note that the comma means
something else here than in `parse_count`, and only a person knows that. The caller knows which form the text came from, and can tell the volunteer.

</details>

## The story so far

The starlings are back, and the layout is no longer a topic. Lesson 07 made the project installable. This
lesson gave it a common note, played by the editor, the commit and the build. What the tools cannot check yet is
whether a function gets the kind of value it expects. That is what type hints are for, in lesson 09.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Formatter without options | No discussions | Some lines you would have laid out better |
| Default rules | Nothing to maintain | They change with new versions |
| Many extra rules | More faults found | More false alarms, and a temptation to silence them |
| Safe fixes on save | No effort | An "unused" import may be used elsewhere |
| Freezing old findings | New code is clean from today | Marks that hide real faults until somebody reads them |

## Check yourself

**1. What is the difference between `ruff format` and `ruff check --fix`?**

<details>
<summary>Answer</summary>

The first changes only the layout. The second repairs reported patterns, which means it changes code: it removes
imports and rewrites expressions.

</details>

**2. A colleague adds `select = ["E", "F"]` "to be stricter". What happens in Ruff 0.17?**

<details>
<summary>Answer</summary>

The project loses most of its rules, because `select` replaces the default set. `extend-select` adds.

</details>

**3. `ruff check` passes. Name three faults that may still be there.**

<details>
<summary>Answer</summary>

For example: a wrong calculation, a false docstring, a misleading name, a missing case, or anything behind a
suppression.

</details>

**4. Why do assertions need an exception for `tests/*` in the settings above?**

<details>
<summary>Answer</summary>

`S101` reports every `assert`, because Python skips them when started with `-O`, so they are no protection in a
program. In tests, `assert` is the normal tool.

</details>

**5. When is `# noqa` acceptable?**

<details>
<summary>Answer</summary>

When the rule is right in general and wrong here, and the comment names the rule and the reason. Otherwise
repair the code, or change the settings for everybody.

</details>

**6. An assistant reports "all checks pass now". What do you look at first?**

<details>
<summary>Answer</summary>

At how it got there: changes in `pyproject.toml`, new suppressions, and `except` blocks. Then at a result with
real data.

</details>

## Key points

- Let the formatter decide the layout, and do not learn it by heart.
- Ruff 0.17 checks about 400 rules by default. `select` replaces them, `extend-select` adds.
- Even a safe fix looks at one file only. Run the tests afterwards.
- A suppression names its rule and a reason.
- A clean result does not mean a right answer or a true docstring.

## Read more

- [PEP 8: style guide for Python code](https://peps.python.org/pep-0008/)
- [PEP 257: docstring conventions](https://peps.python.org/pep-0257/)
- [The Ruff linter](https://docs.astral.sh/ruff/linter/) and [its default rules](https://docs.astral.sh/ruff/default-rules/)
- [Ruff in your editor](https://docs.astral.sh/ruff/editors/setup/)

To check everything in this lesson automatically: `bash lessons/08-tools-enforce-style/verify.sh`

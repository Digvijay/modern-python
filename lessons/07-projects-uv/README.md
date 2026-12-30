# 07. Projects with uv: write down what you need

[Previous: Collections and text](../06-collections-text/README.md) | [Course home](../../README.md) | [Next: Tools enforce style](../08-tools-enforce-style/README.md)

**Time:** 75 to 90 minutes | **You need:** lesson 01, and the idea of an import from lesson 02

**After this lesson you can** turn a loose script into a project that runs on another person's computer; say
what `pyproject.toml`, `uv.lock` and `.venv` are each for; upgrade a package on purpose instead of by
accident; notice a package that works only because something else brought it along; and check a package name
that an assistant suggested before you install it.

## In plain words

A teacher designs a science experiment and wants thirty schools to repeat it. She sends each school a kit.

First she writes what the experiment **needs**: a battery of at least nine volts, some copper wire, a lamp.
Then somebody at the warehouse picks real articles and writes a **packing list**: this battery, by this maker,
with this article number, weighing this much. Every box is packed from that list, and every school can check
its box against it. Whoever opens box number seventeen finds the same things as in box number one.

One day she improves the experiment and takes a magnet from her own drawer. It works beautifully. She does not
write it down. In thirty schools the experiment now fails, and hers is the only classroom where nobody can see
why.

A Python project has the same three things: the needs, the packing list and the box. The tool `uv` writes the
list and packs the box. Writing down the magnet is still your job.

## Words you will meet

| Word | Meaning |
|---|---|
| Project | A folder with a `pyproject.toml`; the unit you share, test and run |
| Dependency | A package your code needs in order to run |
| Transitive dependency | A package that one of your dependencies needs |
| Version specifier | The rule for acceptable versions, such as `>=4.10` |
| Resolve | Choose one exact version of every package so that all rules are met |
| Lock file | `uv.lock`: the result of resolving, with a fingerprint of every file |
| Sync | Make the environment match the lock file |
| Dependency group | A named list of packages for development only, such as `dev` |
| `src` layout | Your package lies in `src/`, so it can be imported only after it is installed |
| Inline script metadata | A comment at the top of one file that lists what the file needs |

## The problem

The bird report is a loose file, [loose/report.py](loose/report.py). It needs the package `humanize`, which
prints 12400 as 12,400. On your computer it works, because you installed that package at some time. Clara
wants to run it. She gets `No module named 'humanize'`. She installs it, gets a newer version than yours, and
now wonders whether a difference in the numbers comes from her data or from her packages.

"Works on my machine" is the normal result when nobody has written down what the machine contains.

## The first draft

The prompt:

> Turn my script report.py into a proper Python project with tests, so that other volunteers can run it with
> uv. Files in the old format, before 2.9, should be refused.

The answer is the folder [draft](draft/): a `pyproject.toml`, a package in `src/birdreport`, a test, and a
short [main.py](draft/main.py). This is the project file:

```toml
[project]
name = "birdreport"
version = "0.1.0"
description = "Prints the yearly bird count"
dependencies = [
    "humanize",
    "pytest",
]
```

The [module that does the work](draft/src/birdreport/report.py) starts like this:

```python
import humanize
from packaging.version import Version

OLDEST = Version("2.9")
```

`Version` compares version numbers correctly: 2.10 is newer than 2.9, although as text it comes first. A
sensible choice. And [main.py](draft/main.py) begins with:

```python
import sys

sys.path.append("src")

from birdreport.report import render
```

Work in a copy, outside the course's own project. The first line makes sure that uv does not touch the
course's environment, `UV_PYTHON` asks for 3.15 whatever else is installed, and `course` remembers the way
back:

```bash
unset UV_PROJECT_ENVIRONMENT UV_NO_SYNC
export UV_PYTHON=3.15
course=$PWD
rm -rf ~/practice/07
mkdir -p ~/practice
cp -r lessons/07-projects-uv ~/practice/07
cd ~/practice/07/draft
uv run main.py counts.txt
uv run pytest -q
```

```text
Using CPython 3.15.2 interpreter at: /usr/local/bin/python3.15
Creating virtual environment at: .venv
warning: No `requires-python` value found in the workspace. Defaulting to `>=3.15`.
Installed 6 packages in 194ms
north bay     12,400
mill pond      3,100
old quarry       950
warning: No `requires-python` value found in the workspace. Defaulting to `>=3.15`.
.                                                                        [100%]
1 passed in 0.02s
```

The report is right and the test passes. You typed no install command: `uv run` made an environment, filled it
and started the program. Before you call it done, look at the two pieces of code above once more. Which
package is used and not listed? And what does `"src"` mean if you start from somewhere else?

<details>
<summary>What is wrong with it</summary>

1. **`packaging` is imported and not declared.** It is there only because `pytest` happens to need it.
2. **`pytest` is listed as something the report needs.** Every volunteer installs a test tool. The day
   somebody corrects that, fault 1 breaks the program.
3. **`sys.path.append("src")`** is a path relative to the folder you are in. The program can be imported from
   exactly one place.
4. **There is no `[build-system]`,** so the project itself is never installed. That is why fault 3 was needed.
5. **`requires-python` is missing.** uv says so on every command. The project does not say which Pythons it
   supports.
6. **Bad input is not handled, and the refusal of old files is not tested.** Forget the file name, and you get
   a traceback with `IndexError`. An empty file, or an empty last line, ends in one with
   `not enough values to unpack`. A count of -5 is printed as if it were real.

</details>

## How it works

### Three things: the needs, the list, the box

![Three things in one project. Step 1: you write pyproject.toml, which says what you need, with rules such as humanize at least 4.10. Step 2: uv lock resolves these rules and writes uv.lock, with exact versions and fingerprints. Step 3: uv sync makes the environment .venv match the lock file. You edit the first, commit the first two, and can delete the third at any time.](images/needs-list-box.png)

| | `pyproject.toml` | `uv.lock` | `.venv` |
|---|---|---|---|
| Says | What you need, and which versions are acceptable | What was chosen, exactly | What is installed here |
| Written by | You, often through `uv add` | uv | uv |
| In version control | Yes | Yes | Never |
| If you lose it | You have lost knowledge | You get new choices, perhaps different ones | Nothing; make it again |

`pyproject.toml` is a standard file that every Python tool reads. `uv.lock` belongs to uv. You write rules, uv
makes choices.

### A project from nothing

`uv init` makes one. Look at what is inside:

```bash
cd ~/practice/07
uv init --quiet first
find first -name .git -prune -o -type f -print | sort
cat first/pyproject.toml
```

```text
first/.gitignore
first/.python-version
first/README.md
first/pyproject.toml
first/src/first/__init__.py
[project]
name = "first"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.15"
dependencies = []

[project.scripts]
first = "first:main"

[build-system]
requires = ["uv_build>=0.14.0,<0.15.0"]
build-backend = "uv_build"
```

Three parts deserve a word. `requires-python` says which Pythons are allowed. `[project.scripts]` makes a
command called `first`, which calls the function `main` in the package `first`. `[build-system]` says how to
turn the project into something installable. Older texts, and many assistants, show a `uv init` that creates
only a `main.py`. uv has created this fuller form since version 0.12.

`.python-version` contains `3.15`. It is the version uv uses here for daily work. `requires-python` is the
promise to others. They answer different questions, and both can be right with different numbers.

Now add a package. We ask for an old version on purpose:

```bash
cd first
uv add --quiet "humanize==4.10.0"
uv run python -c 'import humanize; print(humanize.intcomma(12400))'
uv tree
```

```text
12,400
Resolved 2 packages in 0.70ms
first v0.1.0
└── humanize v4.10.0
```

`uv add` did three things: it wrote a line into `pyproject.toml`, resolved everything into `uv.lock`, and
updated `.venv`. `uv remove` is the reverse. With them the three never disagree.

### Which versions are acceptable

| You write | Meaning | When |
|---|---|---|
| `humanize` | Any version | Rarely; uv add writes a lower limit for you |
| `humanize>=4.10` | This one or newer | The normal case: you know what you need at least |
| `humanize>=4.10,<5` | Newer, but not the next big one | When you know, or have good reason to expect, that 5 breaks you |
| `humanize~=4.10` | The same as `>=4.10,<5` | A short form; easy to misread |
| `humanize==4.10.0` | Only this one | To hold back a version that is broken for you, with a comment |
| `tzdata; sys_platform == "win32"` | Only on Windows | A package needed on one system |

People often write `==` everywhere "for safety". In a project with a lock file that adds nothing: the lock
file already fixes every version. It only makes upgrades harder. Rules in `pyproject.toml` should say what you
**know**.

### What the lock file promises

Loosen the rule, and see what happens to the installed version:

```bash
sed -i 's/humanize==4.10.0/humanize>=4.10/' pyproject.toml
uv lock
uv run --quiet python -c 'from importlib.metadata import version; print(version("humanize"))'
```

```text
Resolved 2 packages in 3.52s
4.10.0
```

Still 4.10.0, although much newer versions exist and the rule now allows them. That is the point of a lock
file. **It changes when you ask, not when the world changes.** Tomorrow, on another computer, `uv sync`
installs 4.10.0 again. Now ask:

```bash
uv lock --upgrade-package humanize
```

```text
Resolved 2 packages in 3.89s
Updated humanize v4.10.0 -> v4.17.0
```

The second promise is about content. The lock file stores a fingerprint, a SHA-256 hash, of each file it
chose. Damage the fingerprint in a copy, as if somebody had swapped the file on the server:

```bash
cp uv.lock good.lock
sed -i -E '/name = "humanize"/,/^\[\[package/ s/sha256:[0-9a-f]{4}/sha256:0000/g' uv.lock
rm -rf .venv
uv sync --locked 2>&1 | grep -E "error|cause|Expected|Computed|sha256"
mv good.lock uv.lock
```

```text
error: Failed to download `humanize==4.17.0`
  cause: Hash mismatch for `humanize==4.17.0`
         Expected:
           sha256:0000899527760efe18011944f882df4970943b4cdff7b5a0ba7fed43a576ef98
         Computed:
           sha256:02d0899527760efe18011944f882df4970943b4cdff7b5a0ba7fed43a576ef98
hint: `humanize` (v4.17.0) was included because `first` (v0.1.0) depends on `humanize`
```

So the list promises **the same files for everybody**, on Windows, macOS and Linux. It does not promise that
these files are good. A harmful package that you locked is reinstalled faithfully. Programs outside Python
that a package may call are not on the list at all.

Two options matter in automation. `--locked` stops with an error if `uv.lock` no longer fits `pyproject.toml`,
which is what you want in checks on a server. `--frozen` uses the list without comparing at all.

### `uv run` adds, `uv sync` also removes

Back to the draft. Take the test tool out of the needs of the report and put it where it belongs, in a group
for development. This is a good change, and any reviewer would ask for it:

```bash
cd ~/practice/07/draft
uv remove --quiet pytest
uv add --quiet --dev pytest
uv run --quiet --no-dev main.py counts.txt
```

```text
north bay     12,400
mill pond      3,100
old quarry       950
```

`--no-dev` means "without the development packages", and the report works. It seems that the change is safe.
Now do what a new volunteer's computer does:

```bash
uv sync --quiet --no-dev
uv run --quiet --no-dev main.py counts.txt
```

```text
Traceback (most recent call last):
  File "/home/vscode/practice/07/draft/main.py", line 5, in <module>
    from birdreport.report import render
  File "/home/vscode/practice/07/draft/src/birdreport/report.py", line 4, in <module>
    from packaging.version import Version
ModuleNotFoundError: No module named 'packaging'
```

The same command, twice, with different results. The reason is a deliberate difference between two commands.
`uv sync` makes the environment **exactly** match the list and removes everything else. `uv run` only makes
sure that everything on the list is there, and leaves extra packages alone. Your environment still held
`packaging` from before, so the first run succeeded by accident.

This hides more than one kind of mistake. A package you once tried with `uv pip install` stays, too, and your
code can come to depend on it without a word from anybody. A test that means something starts from nothing:

```bash
uv run --isolated --quiet --no-dev main.py counts.txt 2>&1 | tail -n 1
```

```text
ModuleNotFoundError: No module named 'packaging'
```

`--isolated` uses a fresh, temporary environment. It takes a second or two, because uv keeps downloaded
packages in a cache. Run it before you say "it works".

The rule that prevents the fault is short: **if your code imports it, your `pyproject.toml` lists it**,
whether or not something else brings it along.

### Groups for the tools

What the program needs belongs in `dependencies`. What *you* need to work on it, such as pytest, ruff and ty,
belongs in a group:

```toml
[dependency-groups]
dev = ["pytest>=9.2"]
```

The group `dev` is installed by default on your computer and left out with `--no-dev`, for example on a
server. It never reaches people who install your package. You may meet an older place,
`[project.optional-dependencies]`. That one is for extras offered to users, as in `httpx[http2]`, and not for
your tools.

### Imports that work from one place only

The draft had a second fault, which shows when you start it from the folder above:

```bash
cd ~/practice/07
uv run --quiet --project draft --with packaging draft/main.py draft/counts.txt
```

```text
Traceback (most recent call last):
  File "/home/vscode/practice/07/draft/main.py", line 5, in <module>
    from birdreport.report import render
ModuleNotFoundError: No module named 'birdreport'
```

(`--with packaging` lends it the missing package for this one run, so that we see only this fault.) Lesson 02
explained where Python looks for modules: next to the started file, in the standard library, in
`site-packages`. The package is in none of these. `sys.path.append("src")` adds "the folder `src` below
wherever I am now", which is right in one folder and wrong in all others. The test file needed the same line.
Whenever you see `sys.path` in a draft, something is not installed that should be.

The clean answer is to **install your own project** into its environment. That is what the `[build-system]`
part is for. With it, `uv sync` installs your package in *editable* form: `site-packages` gets a note that
points to your `src` folder, so imports work from everywhere and your edits count at once.

Why the extra folder `src`? If the package lay directly in the project folder, `import birdreport` would also
succeed without being installed, as long as you start from there. Tests would pass while the installed version
is broken. With `src`, an import works only if the installation works. Lesson 25 shows a case where that
matters.

### The repair

The folder [fixed](fixed/) has this project file:

```toml
[project]
name = "birdreport"
version = "0.1.0"
description = "Prints the yearly bird count"
requires-python = ">=3.15"
dependencies = [
    "humanize>=4.10",
    "packaging>=26",
]

[project.scripts]
birdreport = "birdreport.cli:main"

[dependency-groups]
dev = ["pytest>=9.2"]

[build-system]
requires = ["uv_build>=0.14.0,<0.15.0"]
build-backend = "uv_build"
```

`main.py` is gone. A small module, [cli.py](fixed/src/birdreport/cli.py), holds `main`, and no file touches
`sys.path`. The [report](fixed/src/birdreport/report.py) now skips empty lines. It refuses a file without
counts, a site that is listed twice, and anything that is not a site and a whole number, with the line number.
Test it the hard way: from a foreign folder, in a fresh environment, without the tools:

```bash
cd ~/practice/07/fixed
uv run --quiet pytest -q
cd /
uv run --quiet --isolated --no-dev --project ~/practice/07/fixed birdreport ~/practice/07/fixed/counts.txt
```

```text
............                                                             [100%]
12 passed in 0.04s
north bay     12,400
mill pond      3,100
old quarry       950
```

The course's folder has no `uv.lock` here, so that you can watch uv write one. In your own project, commit it.

### One file, and still written down

Not everything deserves a project. A single file can carry its needs in a comment at the top.
`uv add --script` writes it:

```bash
cd ~/practice/07
uv add --quiet --script tool.py "humanize>=4.10"
head -n 6 tool.py
uv run --quiet tool.py 2025-12-27 2026-12-27
```

```text
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "humanize>=4.10",
# ]
#
The last count was 1 year ago
```

To Python this is a comment. To uv, and to other tools that follow the same standard, it is a small project
file. Send this one file to somebody who has uv, and `uv run tool.py` does the rest, in an environment of its
own. If the result must stay the same for years, `uv lock --script tool.py` writes a lock file next to it.

This is a very good form for the scripts an assistant writes for you. Ask for it: *"as a single file with
inline script metadata"*.

### Tools you only run

`uvx` runs a program from a package without adding it to anything:

```bash
uvx ruff@0.17.8 --version
```

```text
ruff 0.17.8
```

Name the version when it matters. For a tool the project relies on, prefer the `dev` group, because then the
lock file covers it.

### What the project promises about Python

`requires-python` is a promise in two directions. uv reads it to choose a Python, and refuses a wrong one. It
also resolves packages so that they work on **every** version you allow. If you promise 3.10, the lock file
may hold several versions of one package, an older one for the older Pythons. For `numpy` we got three: 2.2.6
for 3.10, 2.4.6 for 3.11 and 2.5.5 for the rest. What uv does not do is check that your **code** keeps the
promise. The exercise below is about that.

### If you meet `requirements.txt` and pip

Many projects, and most answers on the internet, use a text file with one package per line:

```text
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

This works, and you should be able to read it. The one file is used sometimes for the needs and sometimes for
the packing list, and nothing says which. `pip freeze > requirements.txt` writes everything that is installed,
including things you tried once. Uninstalling a line from the file uninstalls nothing from the environment.
pip has begun to write a lock file in a standard format, `pylock.toml`, which uv can also export.

To move over, run `uv init --bare` in the project and then `uv add -r requirements.txt`. To serve a system
that wants the old format, `uv export` writes it. Without the option used here, it also contains the
fingerprints:

```bash
cd ~/practice/07/fixed
uv export --quiet --no-dev --no-hashes --no-emit-project
```

```text
# This file was autogenerated by uv via the following command:
#    uv export --no-dev --no-hashes --no-emit-project
humanize==4.17.0
    # via birdreport
packaging==26.4
    # via birdreport
```

And if a plain `pip install` in a uv project seems to do nothing: environments made by uv contain no pip, so
your shell found another one, for another Python. Lesson 01 took that apart. In a project, use `uv add`.

### Names that do not exist

An assistant writes `import sqlite3` and then tells you to install `sqlite3`. That module comes with Python:

```bash
cd ~/practice/07/first
uv add sqlite3 2>&1 | grep -E "cause: Because|hint: The"
```

```text
  cause: Because sqlite3 was not found in the package registry and your project depends on sqlite3, we can conclude that your project's requirements are unsatisfiable.
hint: The module `sqlite3` is included in the Python standard library and usually should not be added as a dependency
```

Two other cases are worse. First, the name you **import** and the name you **install** are chosen separately:

| You write in code | You install |
|---|---|
| `import yaml` | `pyyaml` |
| `import PIL` | `pillow` |
| `import bs4` | `beautifulsoup4` |
| `import sklearn` | `scikit-learn` |
| `import dateutil` | `python-dateutil` |

Second, language models invent package names that sound right. The same invented name tends to come up again
for other people, and anybody may register a free name on PyPI and wait. Installing is enough to run its code,
because building some packages runs a script by their author. So "it installed without an error" does not mean
"it was the right one".

Before you add a name you do not know, open its page on pypi.org. Does it link to a source repository that
looks alive? How long has it existed? Does the project's own documentation tell you to install this very name?
One minute is enough. uv can also wait for you. This setting in `pyproject.toml` ignores everything published
in the last seven days, a time in which many harmful uploads are found and removed:

```toml
[tool.uv]
exclude-newer = "7 days"
```

### Upgrading without fear

1. Start with a clean state in version control and tests that pass.
2. `uv lock --upgrade-package humanize` for one package, or `uv lock --upgrade` for all.
3. Read the lines `Updated ... -> ...`. For a change of the first number, read that project's notes.
4. `uv run --isolated pytest`.
5. Commit `uv.lock` on its own. If something breaks later, you can undo exactly this step.

Small steps every few weeks are easier than one large step every two years.

> **If you know .NET:** `pyproject.toml` plays the part of the `.csproj`, and `uv.lock` that of
> `packages.lock.json`. NuGet picks the **lowest** version that satisfies the rules; uv picks the **highest**,
> so without the lock file two people get different versions much sooner.

## Let the tools find it

Imports that are not declared can be found by reading the code. `deptry` compares the two lists. Run it on the
draft:

```bash
cd ~/practice/07/draft
uvx deptry@0.25.1 --no-ansi . 2>&1 | grep DEP
```

```text
main.py:5:1: DEP001 'birdreport' imported but missing from the dependency definitions
src/birdreport/report.py:4:1: DEP003 'packaging' imported but it is a transitive dependency
```

A type checker and a linter help with the promise about Python versions, because both read `requires-python`
from the project file. No tool can tell you whether a package is the one you meant.

For every project, these two commands belong in the automatic checks on the server: `uv lock --check`, which
fails if the list is out of date, and `uv run --isolated pytest`.

## Design guidance

- **Every import is declared.**
- **Lower limits you know, upper limits only with a reason,** and a comment that says which.
- **Commit `uv.lock`** for anything you run. Lesson 25 explains the case of a library.
- **Tools go into the `dev` group,** and never into `dependencies`.
- **Install your own project.** If you need `sys.path`, `PYTHONPATH` or "start it from this folder", the
  project is not installed.
- **Few dependencies.** Each one brings its own needs, its own upgrades and its own authors. `uv tree` shows
  what a single line costs.

## Reviewing an AI-written project

1. Compare the imports with `dependencies`, name by name.
2. Look up every package name you do not know. Is it real, alive and the right one?
3. Is `requires-python` there, and is it true?
4. Search for `sys.path`, `PYTHONPATH` and `pip install` in code and README.
5. Are test tools in `dev`? Is `uv.lock` part of the change?
6. Run it in a fresh environment from another folder.

Do not accept "it works". Write: *"Show the output of the command run with `uv run --isolated --no-dev`, from
a folder outside the project."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Works for you, `No module named` for others | Undeclared package, still in your environment | `uv add` it; test with `--isolated` |
| `No module named` for **your own** package | The project is not installed | Add `[build-system]`, use `src/` |
| `uv add` changed the course's or another environment | `UV_PROJECT_ENVIRONMENT` is set, or you are inside another project | Unset it; look at the folder |
| `uv init` adds a line to a project above | uv found a `pyproject.toml` further up and made a workspace | `uv init --no-workspace` |
| `The lockfile needs to be updated` | `pyproject.toml` was edited, the list was not | `uv lock`, and commit both |
| A new version is out, and you do not get it | The lock file does its job | `uv lock --upgrade-package NAME` |
| `No solution found` | Two rules exclude each other | Read the sentence uv prints; loosen the rule that is yours |

## Break it, then fix it

The folder [broken](broken/) prints which site is counted on which day. It says that it supports Python 3.10
and newer, so that "as many volunteers as possible" can use it. It works here:

```bash
cd ~/practice/07/broken
uv run --quiet --python 3.15 routes
```

```text
Saturday: north bay
Sunday: mill pond
```

A volunteer has Debian's Python 3.13, which the project allows:

```bash
uv run --quiet --python 3.13 routes 2>&1 | tail -n 1
```

```text
NameError: name 'frozendict' is not defined. Did you mean: 'frozenset'?
```

There are two honest repairs. Name both, say what each costs, and carry out one. How could the project have
found this without a volunteer?

<details>
<summary>Hint</summary>

`frozendict` is new in Python 3.15. One repair changes the promise and the other changes the code. For the
last question, ask a linter from inside the folder:

```bash
uvx ruff@0.17.8 check --select F --output-format concise
```

</details>

<details>
<summary>Solution</summary>

**Change the promise.** With `requires-python = ">=3.15"`, uv refuses at once and says why:

```bash
sed -i 's/">=3.10"/">=3.15"/' pyproject.toml
uv run --quiet --python 3.13 routes
```

```text
error: The requested interpreter resolved to Python 3.13.5, which is incompatible with the project's Python requirement: `>=3.15` (from `project.requires-python`)
```

A volunteer without `--python 3.13` notices nothing: uv downloads a suitable Python by itself. That makes this
the cheaper repair for a program you run with uv.

**Change the code.** Use an ordinary `dict`, or `types.MappingProxyType` for a read-only view. Then the
promise can stay, but you have to keep it: run the tests on 3.10 as well as on 3.15. That is the right way for
a library with users you do not control.

Ruff would have found it, because it reads `requires-python` and knows when each name was added:
`F821 Undefined name frozendict. Consider specifying requires-python = ">= 3.15"`.

</details>

At the end, go back to the course and remove the practice folder:

```bash
cd "$course"
rm -rf ~/practice/07
```

Close this terminal afterwards and continue in a new one, where the course's environment is set again.

## The story so far

The report is a project. Clara types one command, gets the same versions as you, and never sees `sys.path`.
What it needs is written down, including the package that used to come along by chance. The code itself still
has no guard against small faults and mixed styles. Lesson 08 adds the tools for that, in the `dev` group you
have just made.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| A project | Repeatable, testable, installable | A folder and a few files |
| One file with inline metadata | Easy to send, nothing to set up | No own modules, no tests beside it |
| Wide rules, such as `>=4.10` | Upgrades and other packages fit | You rely on the lock file for sameness |
| `==` everywhere | The versions are visible in one file | Conflicts, and upgrades that nobody does |
| Wide `requires-python` | More people can run it | Older packages on the older Pythons, and tests on every version |
| `exclude-newer` | Protection against fresh harmful uploads | Urgent repairs also arrive a week late, unless you make an exception |

## Check yourself

**1. You delete `.venv` and `uv.lock`. What have you lost?**

<details>
<summary>Answer</summary>

With `.venv`, nothing. With `uv.lock`, the exact choices: uv will resolve again and may pick newer versions
than the ones you tested. If it was committed, bring it back from there.

</details>

**2. Your code imports `packaging`, and pytest brings it along anyway. Why declare it?**

<details>
<summary>Answer</summary>

Because pytest is not installed on the server, and because pytest may stop needing it. What your code imports
is your need, and you should decide about its version.

</details>

**3. Everything works with `uv run`, and fails after `uv sync`. What do you suspect?**

<details>
<summary>Answer</summary>

A package that is installed but not on the list. `uv run` leaves it in place and `uv sync` removes it. Find
the import that fails and declare its package.

</details>

**4. Does a lock file protect you from a harmful package?**

<details>
<summary>Answer</summary>

Only from a file that was swapped later. If the package was harmful when you locked it, you install exactly
that, everywhere. The protection is in the choice of the package.

</details>

## Key points

- You write needs, uv writes the list and fills the box. Commit the first two.
- A lock file changes when you ask. It promises the same files, not good ones.
- `uv run` leaves extra packages in place. Prove your work with `--isolated`.
- Declare what you import. Install your own project instead of bending `sys.path`.
- Look at a package before you add it. Assistants invent names.

## Read more

- [uv: working on projects](https://docs.astral.sh/uv/guides/projects/)
- [uv: locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)
- [Version specifiers](https://packaging.python.org/en/latest/specifications/version-specifiers/)
- [Inline script metadata](https://packaging.python.org/en/latest/specifications/inline-script-metadata/)
- [src layout against flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)

To check everything in this lesson automatically: `bash lessons/07-projects-uv/verify.sh`

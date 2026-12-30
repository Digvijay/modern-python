# 02. How Python runs: from a text file to a result

[Previous: Which Python](../01-which-python/README.md) | [Course home](../../README.md) | [Next: Names, values and operators](../03-names-values-operators/README.md)

**Time:** 60 to 75 minutes | **You need:** lesson 01

**After this lesson you can** follow a program from the text file to the running instructions; predict what an
`import` does, and what it does the second time; explain why one file can run twice in one program; say which
errors appear before the start and which only when a line is reached; and cut start-up time with one word that
is new in Python 3.15.

## In plain words

Picture a live interpreter at a conference. The speaker talks, and the interpreter in the booth says each
sentence in the other language as it comes. Nobody waits for a translated book.

That has consequences. Before the speech starts, the interpreter glances through the manuscript. If a page is
torn or a sentence breaks off in the middle, she says so at once and does not begin. But she does not check
whether every person mentioned exists. If the speaker thanks a colleague who does not exist, this is noticed
when that sentence is reached, and perhaps never, if the speaker skips it.

She also works sensibly. For texts that are read out at every meeting she keeps her notes, so next time she
starts faster. And when the same phrase comes for the thousandth time, she no longer thinks about it. She has
a short form ready.

Python treats your files like this: a quick look at the grammar, notes that are kept, then sentence after
sentence, and shortcuts for what repeats. Most surprises for people from compiled languages come from here.

## Words you will meet

| Word | Meaning |
|---|---|
| Module | One Python file, seen as a unit that others can import |
| Script | A file you start directly: `python report.py` |
| Bytecode | The simple instructions Python translates your text into before it runs them |
| `__pycache__` | The folder where Python keeps the bytecode of imported modules |
| `__name__` | A variable in every module: its name, or `"__main__"` in the file you started |
| Lazy import | An import that loads the module when it is first used; new in Python 3.15 |
| Reference count | How many names and containers hold an object; at zero it is freed |
| Garbage collector | The part of Python that finds objects that only point to each other |
| GIL | A lock that lets one thread at a time run Python code in the ordinary build |
| JIT compiler | Turns often used bytecode into machine code while the program runs |

## The problem

After the bird count, some sites are counted again. A small module chooses them. Another script draws the
winning ticket for the volunteers, and it uses one function of that module. The ticket is supposed to be
random. This year the winner is number 122. In the rehearsal the week before it was also number 122.

The script that draws the ticket is correct. It asks for a random number between 1 and 1000 and prints it. The
cause is in the other file, in a line that nobody called.

## The first draft

The prompt:

> Write a module that picks the busiest sites for a second count, plus one surprise site. It must refuse a
> wrong number of sites, and it can ask a web service for the weather at a site. Other scripts will import it.

The answer, from [draft.py](draft.py):

```python
import csv
import random

import httpx

random.seed(2026)  # the same surprise site on every run

with open("sites.csv", encoding="utf-8") as file:
    SITES = {row["site"]: int(row["birds"]) for row in csv.DictReader(file)}


def busiest(how_many):
    """Return the sites with the most birds."""
    assert 0 < how_many <= len(SITES), "not that many sites"
    return sorted(SITES, key=SITES.get, reverse=True)[:how_many]


def surprise():
    """Return one more site, chosen at random."""
    return random.choice(list(SITES))


def weather(site):
    """Ask the weather service about a site."""
    return httpx.get("https://weather.example/today", params={"site": site}).json()


if __name__ == "__main__":
    print("count again:", busiest(2))
    print("and also:", surprise())
```

It is tidy. It even has the `if __name__` line at the end that experienced people ask for. Start it from its
own folder:

```bash
(cd lessons/02-how-python-runs && uv run python draft.py)
```

```text
count again: ['north bay', 'mill pond']
and also: north bay
```

That looks right. Keep the second line in mind; we come back to it. Now [raffle.py](raffle.py), which imports
the draft and then draws a ticket with `random.randint(1, 1000)`. Run it twice:

```bash
(cd lessons/02-how-python-runs && uv run python raffle.py && uv run python raffle.py)
```

```text
busiest site: north bay
winning ticket: 122
busiest site: north bay
winning ticket: 122
```

And once from the top folder of the repository:

```bash
uv run python lessons/02-how-python-runs/raffle.py
```

```text
Traceback (most recent call last):
  File "/workspaces/modern-python/lessons/02-how-python-runs/raffle.py", line 5, in <module>
    import draft
  File "/workspaces/modern-python/lessons/02-how-python-runs/draft.py", line 12, in <module>
    with open("sites.csv", encoding="utf-8") as file:
         ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'sites.csv'
```

The line `import draft` crashed because a data file is missing. Look for six faults. Three of them have the
same root: something happens when the module is **imported** that should happen when it is **used**.

<details>
<summary>What is wrong with it</summary>

1. **`random.seed(2026)` runs at import.** It sets the one shared random generator of the whole program. Every
   program that imports this module gets the same "random" numbers on every run.
2. **`sites.csv` is read at import**, from the folder you happen to be in. Nobody can import the module
   without that file, not even to call `weather`.
3. **`assert` guards the input.** One option of Python removes every `assert`. Then `busiest(-1)` returns
   three sites without complaint. You will see it below.
4. **`httpx` is loaded every time**, for one function that most programs never call. It makes the start many
   times slower.
5. **The surprise is no surprise.** `surprise` may name a site that is already on the list, and in the first
   output it does: north bay appears twice.
6. **Whatever comes in is believed.** A count of -5 or a site that is listed twice goes through, and `weather`
   treats an error page as an answer.

</details>

## How it works

### From text to instructions

Python does not run your text. It first translates the whole file into **bytecode**, a list of small
instructions, and then a loop inside the interpreter carries them out one after another. The module `dis`
shows them. [steps.py](steps.py) looks at a function with one line, `return total + count`, before and after a
thousand calls:

```bash
uv run python lessons/02-how-python-runs/steps.py
```

```text
as compiled:
  4           RESUME                   0

  5           LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (total, count)
              BINARY_OP                0 (+)
              RETURN_VALUE
after 1000 calls with whole numbers:
  4           RESUME_CHECK             0

  5           LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (total, count)
              BINARY_OP_ADD_INT        0 (+)
              RETURN_VALUE
```

You do not need to learn this language. Read it once to see the shape: fetch two values, apply `+`, return.
The number on the left is the line in your file.

`BINARY_OP` is a general plus. It has to find out each time what it is adding: numbers, texts, lists. After
some calls Python has noticed that it was always whole numbers and has put in `BINARY_OP_ADD_INT`, which
checks quickly and adds. If a text arrives one day, it goes back to the general form. This happens in every
CPython since 3.11, without any switch.

![A file runs in five steps. Step 1: Python reads the text. Step 2: it translates the whole file to bytecode, and a grammar mistake stops the program here, before any output. Step 3: the bytecode of imported modules is kept in __pycache__. Step 4: the instructions run one by one, and a misspelled name stops the program here, only if its line is reached. Step 5: instructions that repeat are replaced by faster ones.](images/five-steps.png)

### `__pycache__` keeps the notes

Translating takes time, so Python stores the bytecode of every **imported** module. [once.py](once.py) imports
[helper.py](helper.py), and it does so twice:

```python
print("start of once.py")

import helper
import helper

print("a site from helper:", helper.SITE)
```

```bash
uv run python lessons/02-how-python-runs/once.py
ls lessons/02-how-python-runs/__pycache__
```

```text
start of once.py
helper is running
a site from helper: north bay
draft.cpython-315.pyc
helper.cpython-315.pyc
```

The file name contains the version, so 3.13 and 3.15 do not disturb each other. Python compares the date and
size of your `.py` file with those noted in the `.pyc` file and translates again after a change. You never
have to delete this folder to make a change take effect. Do not commit it either. It saves only the
translation; the program does not run faster because of it. `once.py` itself is not there: the file you start
is translated each time.

### `import` runs a file, once

Look at the output again. `import helper` is written twice, and `helper is running` appears once.

An import does three things. It finds the file. It **runs it, from top to bottom**, like any program. And it
gives you the result under a name. The finished module is stored in a dictionary, `sys.modules`. The second
`import helper`, in this file or any other, finds it there and only gives you the name.

So a module's top level is a program. `def` lines and constants are harmless there, because running them just
creates functions and values. Everything else, such as reading a file, setting a seed, opening a connection or
printing, happens to everybody who imports you, at a moment they do not choose. That is the root of three of
the draft's faults.

Where does Python look? In the folders listed in `sys.path`. The first entry is the folder **of the script you
started**; then come the standard library and `site-packages`. The folder you are standing in plays no part,
unless you use `-m` or `-c`. Note the difference: imports are searched from the script's folder,
`open("sites.csv")` from the folder you are in. The traceback above shows both: `draft` was found and
`sites.csv` was not.

### The file you start has two names

Every module knows its own name in `__name__`. In the file you start, the name is `"__main__"` instead. That
is what the well-known last lines use:

```python
if __name__ == "__main__":
    main()
```

The two names have a consequence that is easy to miss. [tally.py](tally.py) keeps a total.
[north_bay.py](north_bay.py) does `import tally` and adds 40 birds to it. Here is the core of `tally.py`:

```python
total = 0


def add(birds):
    global total
    total += birds


if __name__ == "__main__":
    import north_bay

    north_bay.report()
    print("total:", total)
```

```bash
uv run python lessons/02-how-python-runs/tally.py
```

```text
running tally.py as __main__
running tally.py as tally
north bay reported 40, tally.total is 40
total: 0
```

One file, and it ran twice. You started it under the name `__main__`. Then `north_bay` asked for a module
called `tally`. `sys.modules` had no `tally`, only a `__main__`, so Python loaded the file again. Now there
are two modules with two variables `total`. The birds went into one, and the last line printed the other.

There is no error, just a wrong number. The remedy is a rule: **the file you start should hold nothing that
others import.** Put shared things in a module of their own, and let a small script import it.

### When a name collides

Python takes the first match on `sys.path`, and your script's folder comes first. A file of yours can
therefore hide a module of the standard library. In the folder [clash](clash/), somebody named a helper
`random.py`:

```bash
uv run python lessons/02-how-python-runs/clash/pick.py
```

```text
Traceback (most recent call last):
  File "/workspaces/modern-python/lessons/02-how-python-runs/clash/pick.py", line 3, in <module>
    print(random.choice(["north bay", "mill pond"]))
          ^^^^^^^^^^^^^
AttributeError: module 'random' has no attribute 'choice' (consider renaming '/workspaces/modern-python/lessons/02-how-python-runs/clash/random.py' since it has the same name as the standard library module named 'random' and prevents importing that standard library module)
```

Recent versions explain the cause in the message; older ones stop after `'choice'`. Popular victims are
`random.py`, `calendar.py`, `email.py`, `test.py` and `types.py`. When a module seems to lack something it
surely has, print `random.__file__`.

### Which errors come when

A compiled language checks much before the program starts. Python checks the grammar of a file, because it
must translate all of it, and nothing else:

```bash
uv run python -c 'print("first line")
print("second line"'
```

```text
  File "<string>", line 2
    print("second line"
         ^
SyntaxError: '(' was never closed
```

`first line` was not printed. The whole text was refused. A misspelled **name** is another matter.
[typo.py](typo.py) has one in a branch that is used only with the option `--strict`:

```bash
uv run python lessons/02-how-python-runs/typo.py
uv run python lessons/02-how-python-runs/typo.py --strict
```

```text
reading the counts
done
reading the counts
Traceback (most recent call last):
  File "/workspaces/modern-python/lessons/02-how-python-runs/typo.py", line 5, in <module>
    pritn("strict mode")
    ^^^^^
NameError: name 'pritn' is not defined. Did you mean: 'print'?
```

| Mistake | A C# compiler | Python |
|---|---|---|
| A bracket is missing | Refuses to build | Refuses to start that file |
| A name is misspelled | Refuses to build | Fails when the line is reached |
| A method does not exist | Refuses to build | Fails when the line is reached |
| A wrong type is passed | Refuses to build | Fails somewhere inside, or gives a wrong result |
| An imported module is missing | Refuses to build | Fails at the import; with a lazy import, at first use |

"It started" therefore proves little: you know nothing about the lines that did not run. That is why this
course uses a linter and a type checker from lesson 08 on: they read the lines that did not run.

### The option that removes your checks

`assert condition, "message"` stops the program if the condition is false. It is meant for yourself: a claim
that can only be false if the code has a bug. Python's option `-O` leaves all of them out of the bytecode. The
draft used one to check what callers pass in:

```bash
cd lessons/02-how-python-runs
uv run python -c 'import draft; print(draft.busiest(-1))' 2>&1 | tail -n 1
uv run python -O -c 'import draft; print(draft.busiest(-1))'
cd ../..
```

```text
AssertionError: not that many sites
['north bay', 'mill pond', 'south bay']
```

You ask for minus one site and get three: a slice up to `-1` means "all but the last". The environment
variable `PYTHONOPTIMIZE` does the same, and it may be set in a container image that somebody else made. For
input, use an `if` and `raise ValueError(...)`. Keep `assert` for tests, where pytest relies on it, and for
claims about your own code.

### Start-up time, and lazy imports

Every import at the top of a file is paid for at every start. [startup.py](startup.py) starts four small
programs nine times each and compares the fastest runs with an empty program:

```bash
uv run python lessons/02-how-python-runs/startup.py
```

```text
an empty program            1.0
import httpx               12.8
lazy import httpx           0.8
lazy import, then use it   19.8
```

The 0.8 is noise: the lazy import costs too little to measure this way. In three rounds on a busy machine,
importing `httpx` made the start 13 to 39 times as long. Python itself was ready in about 15 milliseconds, and
`httpx` added more than 100. For a server that is nothing. For a command that somebody types fifty times a
day, or a function in the cloud that starts for each request, it is the largest part of the waiting.

Which module costs the time? `-X importtime` prints each import with its own time and its total, in
microseconds. Sorted by total, the expensive ones are at the end:

```bash
uv run python -X importtime -c 'import httpx' 2>&1 | sort -t '|' -k 2 -n | tail -n 6
```

```text
import time:       869 |      83420 |         httpx._models
import time:      6348 |     102436 |       logging
import time:       897 |     174359 |       httpx._auth
import time:      1001 |     282363 |     httpx._client
import time:       262 |     320947 |   httpx._api
import time:     27502 |     387946 | httpx
```

The word `lazy` is new in Python 3.15:

```python
lazy import httpx
```

The name `httpx` exists at once, and the module is loaded when the name is **first used**. A run that never
asks for the weather never pays. Before 3.15, people moved the import into the function; you will see that in
a lot of code, and it works the same way. `lazy` keeps all imports visible at the top.

What you must know about it:

- It is allowed only at the top level of a module, not in functions or `try` blocks.
- A missing module is reported at the first use, perhaps an hour after the start, and not at once. The error
  shows both places.
- If a module is imported **for what it does** while it loads, a lazy import never does it. The exercise below
  is such a case.

`python -X lazy_imports=all` treats every import of a program that way. Use it to measure what you could gain,
not as a permanent setting.

### Faster loops: the JIT compiler

CPython also contains a compiler that turns often used bytecode into machine code during the run. Its state in
3.15 is still **experimental**. The project reports 7 to 8 percent on average on Linux with Intel or AMD
processors, and 11 to 12 percent on Macs with Apple's. Single programs range from slower to twice as fast.

Whether your Python contains it depends on who built it. The one in this container does not:

```bash
uv run python -c 'import sys; print("has a JIT:", sys._jit.is_available())'
```

```text
has a JIT: False
```

The 3.15.3 that uv downloads has one, and it was switched off when we looked; `PYTHON_JIT=1` turns it on.

### How memory is given back

You never free memory in Python. Two mechanisms do it. The first is a counter on each object: how many names
and containers hold it. When the counter reaches zero, the object is freed **at that moment**. The second
exists for objects that hold each other, where the counters never reach zero. A garbage collector looks for
such groups from time to time. [memory.py](memory.py) shows both:

```bash
uv run python lessons/02-how-python-runs/memory.py
```

```text
one name, then none
  freed: robin
two photos that point to each other
  both names are gone, nothing was freed
the garbage collector runs
  freed: left wing
  freed: right wing
```

Because the first mechanism is so prompt, a file that is no longer used is usually closed at once in CPython,
and people rely on it. PyPy, from lesson 01, has no such counters and closes it some time later. Use `with`
for files and connections; lesson 13 explains it.

### The GIL, honestly

In the ordinary build of CPython, a lock called the GIL lets only one thread run Python code at any moment.
Threads still help when a program mostly **waits**, for a network or a disk, because the lock is released
during the wait. They do not make a **calculation** faster, however many processor cores you have. For that
you use several processes, or the separate free-threaded build that has no such lock. The GIL does not make
your own code safe: a thread can be interrupted between reading a value and writing it back. Lesson 18
measures all of this.

> **If you know C#:** the .NET compiler checks types and names for the whole project and then the runtime
> turns the result into machine code; Python translates each file when it is needed and checks only its
> grammar. So what a C# build tells you before the start, you have to ask a linter, a type checker and tests
> for.

### Ways to start Python

| Command | What it does | Use it for |
|---|---|---|
| `python file.py` | Runs a file; imports are searched from **its** folder | Scripts |
| `python -m package.module` | Finds a module like an import does, and runs it; the search starts in the current folder | Tools, and programs inside a package |
| `python -c "..."` | Runs the text | One question, one answer |
| `python` | Opens the REPL: type a line, see its value | Trying things out; `exit` ends it |
| `python -i file.py` | Runs the file, then opens the REPL with its variables | Looking around after a failure |

### The repair

The module is now [recount.py](recount.py). It offers functions and does nothing on import. The core of it:

```python
SITES_FILE = Path(__file__).with_name("sites.csv")


def busiest(sites: dict[str, int], how_many: int) -> list[str]:
    """Return the sites with the most birds."""
    if not 0 < how_many <= len(sites):
        raise ValueError(f"cannot choose {how_many} of {len(sites)} sites")
    return sorted(sites, key=sites.__getitem__, reverse=True)[:how_many]


def surprise(sites: Collection[str], taken: Collection[str], chance: random.Random) -> str:
    """Return one more site that is not taken yet, chosen with the given source of chance."""
    left = [site for site in sites if site not in taken]
    if not left:
        raise ValueError("every site is taken already")
    return chance.choice(left)
```

`Path(__file__)` is the path of this file, so the data is found from any folder. `read_sites`, not shown here,
refuses a negative count, a site that appears twice and a file without sites. A second file holds what is
started, and nobody imports it. [fixed.py](fixed.py):

```python
def main() -> None:
    sites = recount.read_sites(recount.SITES_FILE)
    chosen = recount.busiest(sites, 2)
    print("count again:", chosen)
    print("and also:", recount.surprise(sites, chosen, random.Random(2026)))
    print("httpx is loaded:", "httpx" in sys.modules)
```

`random.Random(2026)` is a generator of its own. It repeats its choices, as the author of the draft wanted,
and leaves everybody else's chance alone:

```bash
uv run python lessons/02-how-python-runs/fixed.py
```

```text
count again: ['north bay', 'mill pond']
and also: south bay
httpx is loaded: False
```

And the prize? [fixed_raffle.py](fixed_raffle.py) is the raffle on top of the new module. Run it twice:

```bash
uv run python lessons/02-how-python-runs/fixed_raffle.py
uv run python lessons/02-how-python-runs/fixed_raffle.py
```

```text
busiest site: north bay
winning ticket: 745
busiest site: north bay
winning ticket: 900
```

Your numbers will be others, and that is the point.

## Let the tools find it

A linter and a type checker read the lines that did not run. Ruff finds the misspelled name even without
options, and the type checker ty reports it too. The `assert` it reports only if you ask for that rule:

```bash
uv run ruff check --isolated --select F --output-format concise lessons/02-how-python-runs/typo.py
uv run ruff check --isolated --select S101 --output-format concise lessons/02-how-python-runs/draft.py
```

```text
lessons/02-how-python-runs/typo.py:5:5: F821 Undefined name `pritn`
Found 1 error.
lessons/02-how-python-runs/draft.py:18:5: S101 Use of `assert` detected
Found 1 error.
```

Rule S101 reports every `assert`, so projects switch it off for their tests. We also ran ruff with every rule
it has. It did not mention the seed, nor that a file is read at import. For those there is a simple test: go
to a folder that has nothing to do with the project, import the module, and see whether anything happens.

```bash
lesson=$PWD/lessons/02-how-python-runs
quiet() { (cd / && PYTHONPATH=$lesson uv run --project "$lesson" python -c "import $1; print('$1 is quiet')"); }
quiet recount
quiet draft 2>&1 | tail -n 1
```

```text
recount is quiet
FileNotFoundError: [Errno 2] No such file or directory: 'sites.csv'
```

## Design guidance

- **At the top level of a module: imports, constants, `def` and `class`.** Everything that reads, writes,
  connects or prints goes into a function.
- **Keep the script thin.** The file you start should call something from a module and hold nothing others
  need.
- **Give functions what they need as arguments:** the sites, the source of chance, the path. They get easier
  to test at the same time.
- **Find data files from `__file__`** or, in an installed package, with `importlib.resources` (lesson 25).
  Take paths the user chooses from the command line.
- **Measure before you make imports lazy.** Start with the one that `-X importtime` puts last.
- **Do not name files after standard modules.**

## Reviewing AI-written modules

1. Read only the lines without indentation. What happens if somebody imports this?
2. Does it change something shared: `random.seed`, `os.chdir`, `locale.setlocale`, `logging.basicConfig`,
   `sys.path`?
3. Is an `assert` checking anything that comes from outside?
4. Would it still work from another folder?
5. Which heavy imports are needed by only one function?

Ask for a proof instead of a promise: *"Write a test that imports this module from an empty folder and checks
that nothing is printed, no file is opened, and `random` gives different numbers in two runs."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Importing a file starts its work | Code at the top level | A `main` function and the `__name__` line |
| `module 'x' has no attribute 'y'`, although it must | Your own file is called `x.py` | Rename it; print `x.__file__` |
| A shared variable has two different values | The file runs as `__main__` and as a module | Move the variable to a module of its own |
| `partially initialized module` (circular import) | Two modules import each other at the top | Move the shared part to a third module |
| `No such file` depends on where you start | A relative path means the current folder | `Path(__file__).with_name(...)` |
| Checks vanish in production | `assert` under `-O` | `if` and `raise` |

## Break it, then fix it

[broken.py](broken.py) prints today's route. The extra site for this year is added by the module
[extra_sites.py](extra_sites.py), when it is imported. Somebody asked an assistant to speed up the start, and
now the site is missing:

```python
from registry import SITES

lazy import extra_sites  # start-up was slow, so an assistant made the imports lazy

print("sites to visit:", SITES)
```

```bash
uv run python lessons/02-how-python-runs/broken.py
```

```text
sites to visit: ['north bay']
```

No error, one site instead of two. Explain it. Then find a repair that still works if somebody makes the
import lazy again next year.

<details>
<summary>Hint</summary>

A lazy import loads the module when its name is first used. Where is `extra_sites` used in this program?

</details>

<details>
<summary>Solution</summary>

Nowhere. The module was imported only for its side effect, `SITES.append("mill pond")`, and a name that is
never used is never loaded. Removing the word `lazy` brings the site back, but the import still looks unused,
and the next clean-up will delete it.

Better, give the side effect a name. In `extra_sites.py`:

```python
def register(sites):
    sites.append("mill pond")
```

and in the program:

```python
from registry import SITES

lazy import extra_sites

extra_sites.register(SITES)
print("sites to visit:", SITES)
```

Now the call loads the module, lazy or not, and a reader can see that something is added.

</details>

Python left two folders with bytecode. They are harmless and ignored by git. If you like, remove them:

```bash
rm -rf lessons/02-how-python-runs/__pycache__ lessons/02-how-python-runs/clash/__pycache__
```

## The story so far

The recount module can be imported by anybody, from any folder, without a side effect, and starts at once. The
raffle is random again, as two runs have shown. You know what Python does with a file. Next comes what is in
the file: names, values and the operators that join them, in lesson 03.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Work in functions, not at import | Anybody can import, tests are easy | A `main` and some arguments to pass |
| `lazy import` | A start that costs only what is used | A missing module is noticed late; needs Python 3.15 |
| Import inside a function | The same, in every version | Imports are spread over the file |
| `assert` | Short, says what you believe | Can be switched off, so never for input |
| A seed of its own, `random.Random(2026)` | Repeatable, and no effect on others | One more object to pass around |

## Check yourself

**1. A module is imported in five files. How often does its top level run?**

<details>
<summary>Answer</summary>

Once per program. The first import runs it and stores the module in `sys.modules`; the others get the stored
one. The exception is the file you started, which can run a second time under its own name.

</details>

**2. A program with a misspelled function name has run every night for a year. How is that possible?**

<details>
<summary>Answer</summary>

Python looks up a name when the line runs. That line was in a branch that was never reached, for example the
one that handles an error. A linter finds it in a second.

</details>

**3. Is it dangerous to delete `__pycache__`? Does it ever help?**

<details>
<summary>Answer</summary>

Neither. Python makes it again at the next import. It notices changed files by itself, so deleting the folder
rarely solves anything.

</details>

**4. Why does `random.seed(1)` at the top of a library module annoy its users?**

<details>
<summary>Answer</summary>

It sets the generator that the whole program shares, as a side effect of an import. Draws, samples and
shuffles elsewhere become the same on every run. A library should use a `random.Random` object of its own.

</details>

**5. Someone reports that `lazy import pandas` "fixed" a missing package. What really happened?**

<details>
<summary>Answer</summary>

The error moved. The package is still missing, and the program will now fail at the first use of `pandas`,
possibly in the middle of its work. A quick failure at the start was better.

</details>

## Key points

- Python translates a whole file to bytecode, checks only its grammar, and then runs it line by line.
- `import` runs a file once and remembers it. Keep the top level free of actions.
- The file you start is called `__main__`. Do not import from it.
- `assert` can be switched off. Check input with `if` and `raise`.
- `lazy import` delays the loading, and also the error and every side effect.

## Read more

- [What's New in Python 3.15: lazy imports](https://docs.python.org/3/whatsnew/3.15.html#whatsnew315-lazy-imports)
- [Command line and environment](https://docs.python.org/3/using/cmdline.html)
- [The import system](https://docs.python.org/3/reference/import.html)
- [`__main__`: the top-level code environment](https://docs.python.org/3/library/__main__.html)
- [`dis`: disassembler for Python bytecode](https://docs.python.org/3/library/dis.html)

To check everything in this lesson automatically: `bash lessons/02-how-python-runs/verify.sh`

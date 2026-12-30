# 25. Packaging and shipping: prove what is in the jar

[Previous: Security](../24-security/README.md) | [Course home](../../README.md) | [Next: Reviewing AI code](../26-reviewing-ai-code/README.md)

**Time:** 75 to 90 minutes | **You need:** lesson 07

**After this lesson you can** build a package, look inside it and prove that it works on a computer that has
never seen your source folder; decide which versions to pin in an application and which to leave open in a
library; choose between a package, a single file and a container; and check your dependencies for known holes.

## In plain words

You make jam. In your kitchen everything is at hand: fruit, sugar, the big spoon, and the recipe on the wall.
When a neighbour comes by, you hand her a taste straight from the pot. It is excellent.

Then you want to send twenty jars to a market in another town. Now other things matter. Is the jar closed?
Does the label say what is inside, from which year, and what somebody with an allergy must know? Did you
remember to fill **all** of them? Tasting from the pot again answers none of this. You have to take one
finished jar, carry it to a table that is not in your kitchen, open it there, and eat.

And the year on the label counts. Whoever bought the jar marked 2026 expects the same jam from every jar
marked 2026. If you improve the recipe, you print a new label. You do not refill old jars.

A Python package is such a jar. Your source folder is the kitchen, and your tests usually taste from the pot.
This lesson carries the jar to another table.

## Words you will meet

| Word | Meaning |
|---|---|
| Distribution | The files you hand out, as opposed to the folder you work in |
| Wheel | A `.whl` file: a zip archive that is ready to be installed |
| Source distribution (sdist) | A `.tar.gz` with the source, from which a wheel can be built |
| Build backend | The tool that makes both, named in `[build-system]` |
| Metadata | Name, version, needs and licence, stored inside the package |
| Entry point | The line that turns a function into a command |
| Package data | Files that are not Python but belong to the package, such as a table of names |
| Index | A server that offers packages; the public one is PyPI |
| Trusted publishing | Uploading from an automated job without a stored password |
| Container image | A file system with your program and all it needs, which runs the same on any host |

## The problem

Several groups of volunteers need the same small table: common bird names and scientific names. You put it
into a package with a function and a command. The tests pass and the build prints no error. Ben installs it,
types `birdnames`, and gets a traceback: a file is missing.

You try the same command and it works. You both use version 0.2.0. The difference is where the code comes
from: yours runs from the source folder, and his from the package.

## The first draft

The prompt:

> Package our bird name lookup as a library with a small command line tool, so that other volunteers' projects
> can install it. Add tests, and make the build reproducible.

The answer is the folder [draft](draft/). Its [project file](draft/pyproject.toml), a little shortened:

```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "birdnames"
version = "0.2.0"
description = "Common and scientific names of birds"
requires-python = ">=3.13"
dependencies = [
    "tabulate==0.9.0",
]

[project.scripts]
birdnames = "birdnames.cli:main"

[tool.setuptools.packages.find]
where = ["src"]
```

The table is a file next to the code, and [names.py](draft/src/birdnames/names.py) reads it:

```python
NAMES_FILE = Path(__file__).parent / "names.csv"


def load():
    """Return a dictionary from common to scientific names."""
    with open(NAMES_FILE, encoding="utf-8", newline="") as file:
        return {row["common"]: row["scientific"] for row in csv.DictReader(file)}
```

A `src` folder, an entry point, a test, a fixed version: it follows the advice of lesson 07. Work in a copy,
with Python 3.15 whatever else is installed, and try it:

```bash
unset UV_PROJECT_ENVIRONMENT UV_NO_SYNC
export UV_PYTHON=3.15
course=$PWD
rm -rf ~/practice/25
mkdir -p ~/practice
cp -r lessons/25-packaging-shipping ~/practice/25
cd ~/practice/25/draft
uv run --quiet pytest -q
uv run --quiet birdnames
uv build --quiet && echo "built without an error"
```

```text
.                                                                        [100%]
1 passed in 0.01s
common      scientific
----------  -----------------------
robin       Erithacus rubecula
wren        Troglodytes troglodytes
grey heron  Ardea cinerea
built without an error
```

The test is green, the command works and the package is built. Now carry the jar to another table. Make an
empty environment, install the finished file and use it:

```bash
uv venv --quiet --python 3.15 ~/practice/25/table
uv pip install --quiet --python ~/practice/25/table dist/*.whl
~/practice/25/table/bin/birdnames 2>&1 | tail -n 1
```

```text
FileNotFoundError: [Errno 2] No such file or directory: '/home/vscode/practice/25/table/lib/python3.15/site-packages/birdnames/names.csv'
```

There are more faults in the draft, and this error is not a hint for them. Ask the command for its version,
and think about what happens to a project that needs a newer `tabulate`.

```bash
uv run --quiet birdnames --version
uv version
```

```text
0.1.0
birdnames 0.2.0
```

<details>
<summary>What is wrong with it</summary>

1. **`names.csv` is not in the package.** This build backend, configured like this, packs only Python files.
   Neither the build nor the test says so, because the test reads the source folder.
2. **`tabulate==0.9.0` in a library.** It forbids every other version to everybody who installs the library.
   "Make the build reproducible" was a wish about your build, not about other people's projects.
3. **The version is written in two places,** `pyproject.toml` and `__init__.py`, and they already differ. A
   bug report with "version 0.1.0" now sends you to the wrong code.
4. **The build is not reproducible,** although the prompt asked for it. Building twice gives two different
   files, as you will see.
5. **The label is half empty.** It has one line of description and no longer text, no README. It names no
   licence, so nobody knows whether they may use the package.

</details>

## How it works

### What a build makes

`uv build` makes two files. Look at the draft's:

```bash
ls dist
python3 -m zipfile -l dist/birdnames-0.2.0-py3-none-any.whl | awk '{print $1}'
```

```text
birdnames-0.2.0-py3-none-any.whl
birdnames-0.2.0.tar.gz
File
birdnames/__init__.py
birdnames/cli.py
birdnames/names.py
birdnames-0.2.0.dist-info/METADATA
birdnames-0.2.0.dist-info/WHEEL
birdnames-0.2.0.dist-info/entry_points.txt
birdnames-0.2.0.dist-info/top_level.txt
birdnames-0.2.0.dist-info/RECORD
```

There is no `names.csv`. You could have seen it before anybody else did.

The **wheel** is an ordinary zip file. Installing means unpacking it into `site-packages` and creating the
commands. None of your code runs during that. Its name is a label with fixed fields:

| Part | Here | Meaning |
|---|---|---|
| Name and version | `birdnames-0.2.0` | What it is |
| Python | `py3` | Any Python 3; with compiled code, for example `cp315` |
| Binary interface | `none` | It contains no compiled code |
| Platform | `any` | Any system; otherwise for example `win_amd64` |

The **sdist** is the source, for people who want to build themselves and for systems without a matching wheel.
Building it runs a script, which is one more reason why installers prefer wheels.

![From the source folder to somebody else's computer in four steps. Step 1: in the source folder the tests pass, and names.csv lies next to the code. Step 2: uv build packs a wheel. Step 3: the wheel is installed in an empty environment. Step 4 has two endings: the fixed package works, the draft misses names.csv. Only step 4 tells them apart.](images/other-table.png)

### Data files, and how to read them

Which files go into the wheel is decided by the **build backend**, and backends differ. With setuptools,
Python files are found and data files must be named. The backend `uv_build`, which `uv init` chooses, takes
everything in the package folder. Neither rule is better. The first forgets, and the second may pack too much,
which is the exercise of this lesson. In both cases the answer is the same: look inside.

The folder [fixed](fixed/) uses `uv_build`. Its code asks the package system for the file instead of computing
a path:

```python
from importlib.resources import files


def load() -> dict[str, str]:
    """Return a dictionary from common to scientific names."""
    text = files("birdnames").joinpath("names.csv").read_text(encoding="utf-8")
    return {row["common"]: row["scientific"] for row in csv.DictReader(text.splitlines())}
```

`files("birdnames")` means "the place where the package `birdnames` is", even if that is not a folder on a
disk. You will see such a case below.

### Prove it on another table

The check you did by hand fits into one line. `--no-project` tells uv to forget the project you are standing
in, and `--with` puts the finished file into an environment that exists only for this command. `--clear`
empties `dist` before the build. Without it the files of older versions stay, `dist/*.whl` then stands for two
files, and uv takes the second for the program to run:

```bash
cd ~/practice/25/fixed
uv build --quiet --clear
uv run --quiet --isolated --python 3.15 --no-project --with dist/*.whl smoke.py
uv run --quiet --isolated --python 3.15 --no-project --with dist/*.tar.gz smoke.py
```

```text
birdnames 0.2.0 works when installed
birdnames 0.2.0 works when installed
```

[smoke.py](fixed/smoke.py) looks up one bird, runs the command `birdnames`, and compares the version it
reports. It lies outside `src`, so it cannot find the source by accident. Tests of the source folder are still
useful and fast. They answer another question.

We also built twice and compared the files. With this backend they were identical, byte for byte:

```bash
sha256sum dist/*.whl | cut -c 1-16
uv build --quiet --out-dir again
sha256sum again/*.whl | cut -c 1-16
rm -r again
cd ../draft
uv build --quiet --out-dir again
cmp dist/*.whl again/*.whl > /dev/null || echo "the draft gives two different files"
cd ../fixed
```

```text
6b6a74ac29296291
6b6a74ac29296291
the draft gives two different files
```

The draft's backend writes the time of the build into the archive. If you must stay with it, set the variable
`SOURCE_DATE_EPOCH` to a fixed time. In our test the wheels were then identical, and the source archives still
were not.

That is what "reproducible build" means: the same source gives the same file, so anybody can check that a
published package was made from the source it claims. It has nothing to do with pinning somebody else's
`tabulate`.

### One version, written once

A version is a promise about change. Most projects use three numbers, `major.minor.patch`: the last for
repairs, the middle for additions, the first for changes that break something for users. It is an agreement
between people; no tool enforces it. Below 1.0 almost anything may change.

Keep the number in `pyproject.toml` only, and let code ask for it:

```python
from importlib.metadata import version

version("birdnames")
```

`uv version --bump minor` changes it. Now there is one place, and the command agrees. Build again, and the old
version leaves `dist`:

```bash
uv version --bump minor 2>&1 | tail -n 1
uv run --quiet birdnames --version
uv build --quiet --clear
ls dist
```

```text
birdnames 0.2.0 => 0.3.0
0.3.0
birdnames-0.3.0-py3-none-any.whl
birdnames-0.3.0.tar.gz
```

**Never publish different content under the same version.** Others have locked the fingerprint of the old
file. PyPI does not allow it anyway: a file name that was used once cannot be used again, even after you
delete it. If a release is broken, *yank* it, which hides it from new installs without breaking old ones, and
publish the next number.

### What the label says

The metadata travels inside the wheel, in the file `METADATA`. Everything in it comes from `[project]`:

```bash
python3 -c '
import glob, zipfile
wheel = zipfile.ZipFile(glob.glob("dist/*.whl")[0])
name = next(name for name in wheel.namelist() if name.endswith("METADATA"))
print(*wheel.read(name).decode().splitlines()[:9], sep="\n")'
```

```text
Metadata-Version: 2.4
Name: birdnames
Version: 0.3.0
Summary: Common and scientific names of birds
License-Expression: MIT
License-File: LICENSE
Classifier: Private :: Do Not Upload
Requires-Dist: tabulate>=0.9
Requires-Python: >=3.13
```

- **`Requires-Python`** makes installers skip this package on an older Python. If it is missing, people on old
  versions get a package that crashes.
- **`License-Expression`** matters more than it looks. Without a licence, others may not use your code, even
  if they can read it. The MIT licence demands that its text travels with the code, so `license-files` packs
  [LICENSE](fixed/LICENSE) too.
- **`Private :: Do Not Upload`** is a safety catch: PyPI refuses a package with this line. Put it into
  everything that must never become public. It does not protect you on other servers.

The fixed package also contains an empty file, `py.typed`. It tells type checkers that they may trust the type
hints in here. Without it, mypy refuses to use them in every project that installs the package. We tried ty
and pyright too: they read the hints anyway.

### Applications pin, libraries leave room

This is where the second fault bites. Ben's project uses your library and needs a newer `tabulate` itself.
First with the draft, then with the fixed one:

```bash
cd ~/practice/25
uv init --quiet ben
cd ben
uv add --quiet ../draft/dist/*.whl
uv add "tabulate>=0.10" 2>&1 | grep -A 1 "cause: Because"
uv remove --quiet birdnames
uv add --quiet ../fixed/dist/*.whl "tabulate>=0.10" && echo "solved"
```

```text
  cause: Because only birdnames==0.2.0 is available and birdnames==0.2.0 depends on tabulate==0.9.0, we can conclude that all versions of birdnames depend on tabulate==0.9.0.
         And because your project depends on birdnames and tabulate>=0.10, we can conclude that your project's requirements are unsatisfiable.
solved
```

An environment holds one version of each package. If two libraries insist on different ones, there is no
solution, and Ben can do nothing about it. So:

| | An application | A library |
|---|---|---|
| Who chooses the exact versions | You | The project that uses it |
| In `pyproject.toml` | Lower limits | Lower limits, upper ones only for a known break |
| `uv.lock` | Commit it, and install from it with `--locked` | Commit it for your own tests; users never see it |
| `requires-python` | The one version you run | As wide as you test |

`uv.lock` is not inside the wheel. Whoever installs your package gets the rules and not your choices. For an
application that must be the same everywhere, ship the project with its lock file, or a container.

### More than one Python

A library promises a range of Pythons, so test it on both ends. uv makes a fresh environment for each:

```bash
cd ~/practice/25/fixed
for python in 3.13 3.15; do
  echo "Python $python"
  uv run --quiet --isolated --python $python pytest -q | tail -n 1
done
```

```text
Python 3.13
3 passed in 0.02s
Python 3.15
3 passed in 0.03s
```

The price of a range is that you may use only what the oldest one knows: no `frozendict`, and no
`lazy import`. An application can take 3.15 and enjoy it.

### One file to hand over: zipapp

Python can run a zip file. The module `zipapp` from the standard library makes one from a folder. Put the
package **and its dependencies** in that folder first:

```bash
cd ~/practice/25
uv pip install --quiet --target bundle fixed/dist/*.whl
python3 -m zipapp bundle -m birdnames.cli:main -p "/usr/bin/env python3" -o birdnames.pyz
./birdnames.pyz | tail -n 1
/usr/bin/python3 birdnames.pyz | tail -n 1
```

```text
grey heron  Ardea cinerea
grey heron  Ardea cinerea
```

One file of about 160 KB, with no installation. It runs on the container's 3.15 and on Debian's 3.13. This is
also the case mentioned earlier: the table is now **inside a zip file**. `files(...)` can read it there. The
draft's `open(Path(__file__).parent / ...)` cannot, even if the file had been packed; we tried it, and it
fails with `NotADirectoryError`.

The limits: the other computer needs a suitable Python, and packages with compiled code, such as pydantic, do
not work from inside a zip file.

### Known holes in your dependencies

You ship other people's code with yours, and some of it will turn out to have security faults. Public
databases list them. `uv audit` compares your lock file with such a database. Here is a project with an old
version of a popular package:

```bash
uv init --quiet old
cd old
uv add --quiet "jinja2==3.1.2"
uv audit --preview-features audit-command 2>&1 | grep -E "^Found|has [0-9]+"
```

```text
Found 5 known vulnerabilities and no adverse project statuses in 2 packages
jinja2 3.1.2 has 5 known vulnerabilities:
```

The command ends with an error code, so it can stop an automated check. uv calls it experimental, which is why
it wants the extra option. `pip-audit` is an older tool for the same job. Your number may be higher, since new
faults are found every month. That is also the reason to run it **every week** and not only when you change
something.

A finding is a question and not yet a verdict. Read which function is affected and whether you call it.
Usually the upgrade is quicker than the discussion. And an empty list means "nothing known", which is less
than "safe".

### Containers

A web service or a nightly job is usually shipped as a container image, because then Python and the system
libraries travel with it. There is no Docker in this lab, so **we did not build the following file**. It
follows uv's documentation. [Dockerfile](Dockerfile), for the report of lesson 07. That folder has no
`uv.lock`, so run `uv lock` there first:

```dockerfile
# Stage 1: build the environment. Nothing here reaches the final image unless it is copied.
FROM python:3.15-slim-trixie AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY . .
RUN uv sync --locked --no-dev --no-editable

# Stage 2: only Python and the finished environment, run by an ordinary user.
FROM python:3.15-slim-trixie
RUN useradd --create-home --uid 10001 app
COPY --from=build /app/.venv /app/.venv
USER app
CMD ["/app/.venv/bin/birdreport", "/data/counts.txt"]
```

What to look for, line by line:

- **Two stages.** The second starts empty and receives only the finished environment. uv, caches and source
  stay behind.
- **The lock file first, the code later.** Docker keeps the result of each line and repeats only from the
  first change on. When you edit code, the packages are not installed again.
- **`--locked`** stops the build if the list is out of date. `--no-dev` leaves the test tools out.
- **`--no-editable`.** Lesson 07 said that your project is installed as a note pointing to `src`. In the
  second stage there is no `src`, so the real files must be in the environment.
- **The same path in both stages,** `/app/.venv`. Lesson 01 showed why an environment must not move.
- **`USER app`.** An intruder who takes over the program is not the administrator of the container.
- **The full path in `CMD`,** as a list. The program receives the stop signal itself, and no activation is
  needed. The counts are not in the image. Whoever starts it must lend it the folder, with
  `docker run -v "$PWD:/data:ro" IMAGE`.

Add a file `.dockerignore` with at least `.venv`, `.git` and `.env`. Otherwise `COPY . .` takes your own
environment along, and your secrets.

### Publishing, in outline

We describe this and do not run it, because a published name is public and permanent.

1. **Try the test server first.** [TestPyPI](https://test.pypi.org/) is a separate copy of PyPI for practice,
   with separate accounts.
2. **Use trusted publishing.** On PyPI you name one repository and one workflow file that may upload this
   package. The job gets a permission that lasts for minutes. There is no password that could be stolen from a
   settings page.
3. **Let a job upload, not a laptop.** What is published then comes from a commit that everybody can see.

The heart of such a workflow for GitHub Actions. The job that uploads is separate from the one that builds, so
that the code of your build tools never runs where the upload permission is:

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    permissions: { contents: read }
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv build
      - run: uv run --isolated --python 3.15 --no-project --with dist/*.whl smoke.py
      - uses: actions/upload-artifact@v7
        with: { name: dist, path: dist/ }
  publish:
    needs: build
    runs-on: ubuntu-latest
    environment: pypi
    permissions: { id-token: write }
    steps:
      - uses: astral-sh/setup-uv@v10.4.2
      - uses: actions/download-artifact@v8
        with: { name: dist, path: dist/ }
      - run: uv publish
```

For real use, replace each tag by the full commit number of that action, because a tag can be moved.

The everyday checks, for every change, are shorter: `uv lock --check`, then the linter and the type checker,
then the tests on the oldest and the newest Python, then the build and the smoke test. Add `uv audit` on a
weekly timer.

> **If you know .NET:** a wheel is roughly a NuGet package, and `[project]` is the part of the `.csproj` that
> describes it. A counterpart to `dotnet publish --self-contained` is not built in. Separate tools such as
> PyInstaller do it; more often a container brings the Python along.

## Let the tools find it

No tool compares the wheel with what your code opens at run time. The smoke test does. What tools can check:

```bash
cd ~/practice/25/draft
python3 -m zipfile -l dist/*.whl | grep -c "names.csv"
uvx --quiet twine@7.0.0 check dist/*.whl
```

```text
0
Checking dist/birdnames-0.2.0-py3-none-any.whl: PASSED with warnings
WARNING  `long_description_content_type` missing. defaulting to `text/x-rst`.
WARNING  `long_description` missing.
```

`twine check` examines the label only: does the description on the index page render, is a field missing? It
passes a package that cannot start. With `--strict` it fails, because of the missing description. The first
command is the honest one: zero.

## Design guidance

- **Test the thing you ship.** Install the wheel into an empty environment in every automated run.
- **Look inside** before the first release and whenever you add a new kind of file.
- **Say things once:** the version in `pyproject.toml`, the dependencies there as well, and nothing repeated
  in code.
- **A library promises little and keeps it:** few dependencies, wide limits, a range of Pythons that is
  tested.
- **An application fixes everything:** the lock file, the Python version, and the base image.
- **Choose the simplest form that reaches your users.** A script with inline metadata (lesson 07) for a
  colleague with uv, a zipapp for one with only Python, a wheel for programmers, a container for a server.
- **Never put a secret into a package or an image.** Both can be opened by whoever has them, and deleting a
  file in a later line of a Dockerfile does not remove it from the earlier layer.

## Reviewing an AI-written package

1. Build it and list the contents. Is anything missing? Is there anything that should not be there?
2. Install it into an empty environment, leave the folder, and run it.
3. Is it a library with `==`, or an application without a lock file?
4. In how many places does the version appear?
5. In a Dockerfile: one stage or two, which user, is the lock file respected, what does `COPY . .` take along?
6. Is a password for the package index stored anywhere?

A request that is worth the time: *"Add a check that builds the wheel, installs it into an empty environment
outside the repository, and calls every command and every function that opens a file."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| `FileNotFoundError` in `site-packages` | A data file was not packed | List the wheel; configure the backend or change it |
| `NotADirectoryError` with a `.pyz` file | A path computed from `__file__` | `importlib.resources.files` |
| `No solution found`, blaming your library | An exact pin in a library | Lower limits only |
| `ImportError` when the command starts | The entry point names a function that does not exist; our build with `uv_build` succeeded all the same | Run each command in the smoke test |
| The upload is refused, the file exists already | The version was used before | A new version |
| mypy says `missing library stubs or py.typed marker` | No `py.typed` in the package | Add the empty file |
| The image starts on your computer, not on the server | It was built for another processor | Build for the server's platform |
| Every small edit reinstalls all packages in the image | The code is copied before the lock file | Copy the lock file first |

## Break it, then fix it

[broken](broken/) is a package that tells how many nest boxes are in use. It builds, installs and gives the
right answer:

```bash
cd ~/practice/25/broken
uv build --quiet --clear
uv run --quiet --isolated --python 3.15 --no-project --with dist/*.whl python -c "import nestboxes; print(nestboxes.in_use())"
```

```text
2
```

You are about to publish it. Rare birds breed in some of these boxes. Look into both files that were built,
say what is wrong, and repair it so that **neither** file has the problem.

<details>
<summary>Hint</summary>

```bash
python3 -m zipfile -l dist/*.whl | grep csv
tar -tzf dist/*.tar.gz | grep csv
```

</details>

<details>
<summary>Solution</summary>

The commands of the hint show this:

```text
nestboxes/boxes.csv                            1980-01-01 00:00:00           28
nestboxes/exact-places.csv                     1980-01-01 00:00:00          124
nestboxes-1.0.0/src/nestboxes/boxes.csv
nestboxes-1.0.0/src/nestboxes/exact-places.csv
```

`exact-places.csv` contains the position of each nest. The build backend packs everything in the package
folder, and nobody had asked for this file. The draft shipped too little. This one ships too much, which is
worse: after publishing you cannot take it back.

Move the file out of the package:

```bash
mkdir private
mv src/nestboxes/exact-places.csv private/
uv build --quiet --clear
python3 -m zipfile -l dist/*.whl | grep -c exact-places
tar -tzf dist/*.tar.gz | grep -c exact-places
```

```text
0
0
```

The backend also has an option `wheel-exclude`. An assistant will probably propose it, and it is only half a
repair: the file then disappears from the wheel and stays in the source distribution. `source-exclude` covers
both. Moving the file is still better, because it does not depend on a list that somebody has to keep up to
date.

</details>

When you are done:

```bash
cd "$course"
rm -rf ~/practice/25
```

Use a new terminal for the next lesson, because this one has forgotten the course's environment.

## The story so far

The bird names can be installed by any group, with their own version of `tabulate`, and the number on the
label is the number in the command. You have opened the jar on another table, more than once. One lesson is
left. It collects the questions from all the others into one way of reading code that somebody, or something,
wrote quickly.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| A wheel | Everybody's tools can install it | The user needs Python and an installer |
| A zipapp | One file, nothing to install | No compiled packages, a suitable Python must be there |
| A container | The same system everywhere | Large files, a registry, and updates of the base image |
| Wide limits in a library | It fits into many projects | A new version of a dependency may break you first |
| A wide range of Pythons | More users | No new language features, more tests |
| Publishing on PyPI | One command to install | Public and permanent, and people will rely on it |

## Check yourself

**1. All tests pass, and the installed package cannot find its table. How can both be true?**

<details>
<summary>Answer</summary>

The tests ran against the source folder, where the table lies. The package was built without it. Install the
wheel into an empty environment and test that.

</details>

**2. Your library works only with `tabulate` 0.9 and newer. What do you write, and why not `==`?**

<details>
<summary>Answer</summary>

`tabulate>=0.9`. An exact version would clash with every project that needs another one, and only the author
of the library can remove such a clash.

</details>

**3. Does your `uv.lock` protect the people who install your library?**

<details>
<summary>Answer</summary>

No. It is not part of the wheel. It fixes the versions for your own work and tests. Their project has a lock
file of its own.

</details>

**4. You find a typing mistake in version 1.4.0, published an hour ago. May you replace the file?**

<details>
<summary>Answer</summary>

No. Others may have locked its fingerprint, and PyPI refuses a file name that was used. Publish 1.4.1.

</details>

**5. Why does the Dockerfile copy `pyproject.toml` and `uv.lock` before the rest?**

<details>
<summary>Answer</summary>

Docker repeats the steps from the first changed line on. Code changes often and dependencies seldom, so the
slow installation is reused as long as these two files stay the same.

</details>

**6. `uv audit` finds nothing. What do you know now?**

<details>
<summary>Answer</summary>

That no fault in these versions is listed today. Faults that nobody has found yet, faults in your own code and
next week's news are not included. Run it regularly.

</details>

## Key points

- Your tests taste from the pot. Open the jar somewhere else before you ship it.
- Read the list of files in the wheel. Look for what is missing and for what must not be there.
- Libraries give limits, applications give exact versions and a lock file.
- A version is written once and never reused.
- Publish from an automated job, without a stored password.

## Read more

- [Python packaging: overview](https://packaging.python.org/en/latest/overview/)
- [uv: building and publishing a package](https://docs.astral.sh/uv/guides/package/) and
  [uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/)
- [uv's build backend: which files are included](https://docs.astral.sh/uv/concepts/build-backend/)
- [PyPI: trusted publishers](https://docs.pypi.org/trusted-publishers/)
- [`importlib.resources`](https://docs.python.org/3/library/importlib.resources.html) and
  [`zipapp`](https://docs.python.org/3/library/zipapp.html)

To check everything in this lesson automatically: `bash lessons/25-packaging-shipping/verify.sh`

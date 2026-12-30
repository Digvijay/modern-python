# 01. Which Python: one word, several answers

[Course home](../../README.md) | [Next: How Python runs](../02-how-python-runs/README.md)

**Time:** 60 to 75 minutes | **You need:** the course's dev container, and nothing else

**After this lesson you can** say which Python a command really starts, and prove it; explain what a virtual
environment is, because you have built one from a link and a text file; read the "externally managed" error
without looking for a way around it; and judge a set-up script written by an assistant.

## In plain words

Think of a house with several clocks. The one in the kitchen is set by radio. The one in the hall belonged to
a grandfather and is an hour behind, because nobody ever changed it for summer. The oven has a clock too, and
it has been wrong since the last power cut.

Ask "what time is it?" and the answer depends on the room you stand in. Each person reads the clock on the
nearest wall. The trouble starts when somebody carefully corrects the clock in the hall and then misses a
train, because the family leaves by the one in the kitchen.

You could try to own only one clock. In a real house that fails: the oven comes with its own, and it needs it.
What works is a habit. For every appointment, say **which clock** it goes by.

A computer has several Pythons in the same way. Some came with the system, some you installed, some a tool
brought along. When you type `python3`, you get the nearest one. When you install a package, you correct one
clock.

## Words you will meet

| Word | Meaning |
|---|---|
| Interpreter | The program that reads and runs Python code; on disk it is a file called `python3` or `python.exe` |
| Implementation | One way of building an interpreter for the language, such as CPython or PyPy |
| Standard library | The modules that come with Python: `json`, `csv`, `sqlite3` and many more |
| Package | Code by somebody else that you install, for example `tabulate` |
| `site-packages` | The folder where one particular Python looks for installed packages |
| `pip` | The older standard installer of packages; it belongs to one Python |
| `uv` | A single tool that installs Pythons and packages and makes environments; the course uses it |
| `PATH` | The list of folders your shell searches, in order, for a command |
| Virtual environment | A folder that makes a Python use its own private `site-packages` |
| Free-threaded build | A CPython that can run Python code on several processor cores at once |

## The problem

The yearly bird count needs a small report every evening. The script exists, and it needs one package,
`tabulate`, to print a neat table. On the server it works when you try it. The next morning the log contains
an error: the package is not installed. You log in, run the script again, and it works.

Both observations are correct. They were made with two different Pythons. Reinstalling the package "to be
sure" will not help, because it goes to the place where it already is.

## The first draft

The prompt:

> Write a setup script for our Debian server that prepares Python with uv for report.py, which needs the
> package tabulate. The report should run from cron every evening at half past nine.

The answer, from [draft.sh](draft.sh):

```text
set -euo pipefail
cd "$(dirname "$0")"

# Create an isolated environment for the project
uv venv --quiet --clear
source .venv/bin/activate

# Install the dependencies
pip install --quiet tabulate

echo "Setup complete."
echo "Add this line with crontab -e:"
echo "30 21 * * * python3 $PWD/report.py >> $PWD/report.log 2>&1"
```

It has strict error handling, a virtual environment and comments. To try it without touching your own files,
make a practice folder first. The course's container tells uv to use one particular environment, so the first
line switches that off for this terminal. The two `export` lines send pip's mistakes to the practice folder
and silence its advice about new versions.

```bash
unset UV_PROJECT_ENVIRONMENT UV_NO_SYNC
export PYTHONUSERBASE=~/practice/01/user-packages
export PIP_DISABLE_PIP_VERSION_CHECK=1
rm -rf ~/practice/01
mkdir -p ~/practice/01
cp lessons/01-which-python/*.sh lessons/01-which-python/*.py ~/practice/01/
cd ~/practice/01
```

Run the draft, and then the report:

```bash
bash draft.sh
python3 report.py
```

```text
  WARNING: The script tabulate is installed in '/home/vscode/practice/01/user-packages/bin' which is not on PATH.
  Consider adding this directory to PATH or, if you prefer to suppress this warning, use --no-warn-script-location.
Setup complete.
Add this line with crontab -e:
30 21 * * * python3 /home/vscode/practice/01/report.py >> /home/vscode/practice/01/report.log 2>&1
Python 3.15.2 at /usr/local/bin/python3
site         birds
---------  -------
north bay       12
mill pond        7
```

It works. But cron, the program that starts jobs at a set time, does not read your shell's settings. It starts
with a very short `PATH`, on Debian usually `/usr/bin:/bin`. You can imitate that. `env -i` starts a command
with no settings except those you name:

```bash
env -i PATH=/usr/bin:/bin python3 ~/practice/01/report.py
```

```text
Python 3.13.5 at /usr/bin/python3
Traceback (most recent call last):
  File "/home/vscode/practice/01/report.py", line 7, in <module>
    from tabulate import tabulate
ModuleNotFoundError: No module named 'tabulate'
```

The same word, `python3`, started another program: another version, in another folder, without the package.
And the environment that the draft made so carefully?

```bash
.venv/bin/python report.py
```

```text
Python 3.15.2 at /home/vscode/practice/01/.venv/bin/python
Traceback (most recent call last):
  File "/home/vscode/practice/01/report.py", line 7, in <module>
    from tabulate import tabulate
ModuleNotFoundError: No module named 'tabulate'
```

Empty as well. Three Pythons, and the only one that has the package is the one nobody meant. Try to say why
before you open the answer. One hint: the warning in the first output already names the wrong folder.

<details>
<summary>What is wrong with it</summary>

1. **`pip` is not the environment's pip.** `uv venv` does not put a `pip` into the environment, because uv
   does not need one. The shell found the next `pip` on the `PATH`, in `/usr/local/bin`, and that one served
   the Python in `/usr/local`. This image has such a second Python. On a plain Debian the script stops at this
   line, because there is no `pip` or because it refuses. That is the kinder failure.
2. **The cron line says `python3`.** Activating changed the `PATH` of the script's own shell, which ended a
   moment later. Cron has its own `PATH` and finds Debian's Python.
3. **No version is asked for.** The environment gets whichever Python uv finds first, today 3.15.
4. **The version of `tabulate` is open as well.** Next year the same script installs something else.
5. **The cron line breaks if the folder's name contains a space,** because the paths have no quotes.
6. **It says "Setup complete" without running the report.** One line at the end, with the environment's
   Python, would have shown the fault while somebody was looking.

</details>

## How it works

### The language, and the programs that run it

Python is a language: a set of rules for what a program means. An **implementation** is a program that follows
those rules. When people say "Python", they nearly always mean CPython, which is written in C, comes from
python.org, and decides in practice what the language is. The others have a purpose of their own:

| Implementation | State in December 2026 | Where it makes sense |
|---|---|---|
| CPython | 3.15.3 | Everything, unless you have a reason |
| PyPy | 8.1.1, for Python 3.12 | Long calculations written in pure Python |
| GraalPy | 25.6.5, for Python 3.13 | Python inside a Java application |
| MicroPython | 1.29, a smaller language of its own | Microcontrollers with very little memory |

The others are behind CPython by two or three releases, so a program that uses a new feature does not run
there. Packages that contain compiled C code may also be missing or slow. When an assistant recommends PyPy
"for speed", ask which Python version it supports and whether your packages do.

### Where all these Pythons come from

We ran everything in this lesson on Linux, in the course's container. The parts on Windows and macOS below
come from the official documentation.

**Linux.** Debian, Ubuntu and Fedora ship a Python because parts of the system are written in it. It is the
oven's clock: it belongs to the appliance. Its version is fixed for the life of the distribution release. You
may use it to run things. Do not install packages into it, and never remove it.

**Windows** has no Python of its own. Python.org now offers the *Python install manager*, also in the
Microsoft Store. It gives you the commands `python` and `py`: `py list` shows what is installed,
`py install 3.15` adds a version, and `py -V:3.15 file.py` picks one. The older installers for one version
each are still published for 3.14 and 3.15. If you have both kinds, `py` and `python` can start different
Pythons: the *launcher* that an older installer brought also calls itself `py` and takes precedence. The
install manager then answers only to `pymanager`. One trap is older than all of this: on a fresh Windows,
typing `python` may open the Store. That is an *app execution alias*, a stand-in that Windows puts on the
`PATH`. You find the switch by searching the Start menu for "Manage app execution aliases".

**macOS.** Apple's developer tools bring a `/usr/bin/python3`, usually older, that belongs to them. The
installer from python.org puts another in `/Library/Frameworks`, with links in `/usr/local/bin`. After that
one, run `Install Certificates.command` from its folder once, or secure connections fail. Homebrew installs
one as well, often because some other program you asked for needs it, and replaces it when that program needs
a newer one.

**Tools that manage versions.** *pyenv* installs many versions side by side and puts small stand-ins on the
`PATH` that choose one for each folder. *conda* installs Python together with non-Python libraries, which has
long made it popular in science. Its licence needs attention: Anaconda's own package collection is not free
for every company. Its terms ask larger commercial organisations to pay, and at the time of writing the limit
is 200 people. The community collection *conda-forge*, for example through the Miniforge installer, does not
have that condition. Read the current terms before you use it at work.

**uv** downloads ready-made builds of CPython, PyPy and GraalPy into a folder of its own, and leaves the rest
of the machine alone. The course uses it.

### `PATH` decides which one answers

When you type a command without a folder, the shell looks through the folders in `PATH` from left to right and
takes the first match. `type -a` shows all matches, in that order:

```bash
echo "$PATH" | tr ':' '\n' | head -n 5
type -a python python3
```

```text
/usr/local/bin
/usr/local/sbin
/usr/sbin
/usr/bin
/sbin
python is /usr/local/bin/python
python3 is /usr/local/bin/python3
python3 is /usr/bin/python3
python3 is /bin/python3
```

This container really has two Pythons: 3.15 in `/usr/local/bin`, put there by the makers of the image, and
Debian's 3.13 in `/usr/bin`. (`/bin` is the same folder under another name.) Your shell stops at the first.
Cron never looks into `/usr/local/bin`, so it gets the second.

What the names tell you:

| You type | You get |
|---|---|
| `python3` | The first Python 3 on the `PATH`, on Linux and macOS |
| `python` on Linux and macOS | The same, or nothing, or on very old systems Python 2; inside an active environment it is the right one |
| `python` on Windows | The recommended command there: the active environment, or else the default Python |
| `python3.15` | That version, if it is there; the safest short name |
| `py` | Windows only: the active environment, or else the default Python, or the one you name with `-V:` |
| `/usr/bin/python3` | Exactly this file; no search takes place |

![The command python3 report.py in three settings. In your terminal PATH starts with /usr/local/bin, Python 3.15 answers and has the package by accident. In cron PATH is /usr/bin and /bin, Debian's 3.13 answers and lacks it. With the environment's Python named by its whole path, no search takes place and the report works everywhere.](images/same-word.png)

So do not ask "which version do I have?". Ask the Python that runs your program to introduce itself:

```bash
python3 -c 'import sys; print(sys.version.split()[0], sys.executable)'
/usr/bin/python3 -c 'import sys; print(sys.version.split()[0], sys.executable)'
```

```text
3.15.2 /usr/local/bin/python3
3.13.5 /usr/bin/python3
```

`sys.executable` is the first thing to print when something is "installed but not found".

### A `pip` belongs to one Python

Every Python has its own `site-packages`. A `pip` puts packages into the one it belongs to. The first line of
its file says which that is:

```bash
head -n 1 "$(command -v pip)"
python3 -m pip --version
```

```text
#!/usr/local/bin/python3.15
pip 26.2.2 from /usr/local/lib/python3.15/site-packages/pip (python 3.15)
```

The word `pip` is searched for on the `PATH`, independently of `python`. Nothing makes sure that the two
match. That is how the draft filled the wrong place. `python3 -m pip` avoids the guess: *start this Python,
and let it run its own pip*. If it has none, you get an error instead of a surprise.

### The error that protects you

Try to install something into Debian's Python. Old answers on the internet do this all the time:

```bash
uv pip install --python /usr/bin/python3 tabulate
```

```text
Using Python 3.13.5 environment at: /usr
error: The interpreter at `/usr` is externally managed, and indicates the following:

         To install Python packages system-wide, try apt install
         python3-xyz, where xyz is the package you are trying to
         install.

         If you wish to install a non-Debian-packaged Python package,
         create a virtual environment using python3 -m venv path/to/venv.
         Then use path/to/venv/bin/python and path/to/venv/bin/pip. Make
         sure you have python3-full installed.
         ...

hint: Consider creating a virtual environment, e.g., with `uv venv`
```

We tried pip as well. It refuses with the same text and calls it `error: externally-managed-environment`. The
message comes from Debian. It is stored in a file called `EXTERNALLY-MANAGED` next to the standard library,
and installers that find such a file refuse to continue.

The reason is simple. System tools import packages from that folder. If you replace one with a newer version,
a tool may stop working, and you will not connect the two events. An assistant may offer
`--break-system-packages`, a real option of pip. The right answer is in the message: make an environment.

### What a virtual environment is, built by hand

An environment is neither a copy of Python nor a virtual machine. It is much less. Build one yourself. Start
with a folder that contains a link to Python, and ask that link where it lives:

```bash
mkdir -p handmade/bin
ln -s /usr/local/bin/python3 handmade/bin/python
handmade/bin/python -c 'import sys; print(sys.prefix)'
```

```text
/usr/local
```

`sys.prefix` is the folder a Python regards as home; packages are searched below it. The link is only another
name for the same Python, so the answer is `/usr/local`. Now add one line of text and ask again:

```bash
echo "home = /usr/local/bin" > handmade/pyvenv.cfg
handmade/bin/python -c 'import sys; print(sys.prefix); print(sys.base_prefix)'
```

```text
/home/vscode/practice/01/handmade
/usr/local
```

That is a virtual environment. When Python starts, it looks for a file named `pyvenv.cfg` beside the place it
was started from, or one folder above. If it finds one, it takes that folder as its home, and keeps using the
standard library of the original, `sys.base_prefix`. Delete the text file, and the same link is an ordinary
Python again.

The real thing has the same parts. `uv venv` or `python3 -m venv .venv` adds the empty `site-packages` folder
and some scripts:

```bash
readlink .venv/bin/python
grep -E "^(home|include)" .venv/pyvenv.cfg
```

```text
/usr/local/bin/python
home = /usr/local/bin
include-system-site-packages = false
```

It follows:

- **It is cheap.** You can delete an environment and make it again. Do that instead of repairing one.
- **It is tied to its original Python**, which must stay where it is.
- **It isolates packages, nothing else.** A program in it can read your files and use the network as before.

### Activating is a convenience

`source .venv/bin/activate` (on Windows `.venv\Scripts\activate`) changes your shell, not the environment. It
puts one folder at the front of the `PATH`:

```bash
(
  source .venv/bin/activate
  echo "$PATH" | tr ':' '\n' | head -n 2
  type python pip
)
type python
```

```text
/home/vscode/practice/01/.venv/bin
/usr/local/bin
python is /home/vscode/practice/01/.venv/bin/python
pip is /usr/local/bin/pip
python is /usr/local/bin/python
```

There is the draft's fault in two lines: the environment's `python`, and somebody else's `pip`. The outer
brackets run the lines in a shell of their own, so the change is gone afterwards.

You rarely need to activate. Started by its full name, `.venv/bin/python` finds `pyvenv.cfg` from its own
location, and all its imports are right. In scripts, cron jobs, services and editor settings, prefer the full
name. One thing it does not do is change the `PATH`. If your program starts `python3` or `pytest` **by name**,
the search begins again:

```bash
.venv/bin/python -c 'import subprocess, sys
for name in ("python3", sys.executable):
    subprocess.run([name, "-c", "import sys; print(sys.prefix)"])'
```

```text
/usr/local
/home/vscode/practice/01/.venv
```

The first child left the environment. Inside a program, start another Python with `sys.executable`, and a tool
with `[sys.executable, "-m", "pytest"]`. `uv run`, which lesson 07 explains, sets the `PATH` as well.

### The repair

[fixed.sh](fixed.sh) names the Python in every line where it matters. Here is its core:

```text
mkdir -p envs
new=$(mktemp -d "envs/$(date +%Y%m%d-%H%M%S)-XXXX")
trap 'rm -rf "$new"' ERR
uv venv --quiet --python 3.15 "$new"
uv pip install --quiet --python "$new" tabulate==0.10.0
"$new/bin/python" report.py

ln -sfn "$new" next
mv -T next current
```

It asks for a version, tells the installer which environment to fill, fixes the version of the package, and
runs the report. The first failure ends the script.

Why the folder with the date? The draft's `--clear` deletes the old environment before the new one is ready.
If the network fails at that moment, a report that worked yesterday is gone. Here each run builds a new
environment beside the old one. Only when the report has run does the link `current` move to it, in one step.
The environment itself never moves. Old ones stay until you delete them, so you can also go back.

The cron line uses `current` with its whole path, in quotes. Run the script, and then ask cron's question
again:

```bash
bash fixed.sh
echo "--- as cron:"
env -i PATH=/usr/bin:/bin ~/practice/01/current/bin/python ~/practice/01/report.py
```

```text
Python 3.15.2 at /home/vscode/practice/01/envs/20261230-030111-ylnc/bin/python
site         birds
---------  -------
north bay       12
mill pond        7

Setup complete. Add this line with crontab -e:
30 21 * * * '/home/vscode/practice/01/current/bin/python' '/home/vscode/practice/01/report.py' >> '/home/vscode/practice/01/report.log' 2>&1
--- as cron:
Python 3.15.2 at /home/vscode/practice/01/current/bin/python
site         birds
---------  -------
north bay       12
mill pond        7
```
### Add Pythons, then take one away

uv can install other Pythons. By default they go to a folder in your home; here we choose the practice folder.
The `t` in `3.15t` asks for a free-threaded build. This downloads about 90 MB:

```bash
export UV_PYTHON_INSTALL_DIR=$PWD/pythons UV_PYTHON_BIN_DIR=$PWD/bin
uv python install --quiet 3.14 3.15t pypy3.12
ls bin
bin/python3.15t -c 'import sys; print("global lock in use:", sys._is_gil_enabled())'
```

```text
pypy3.12
python3.14
python3.15t
global lock in use: False
```

An ordinary CPython lets one thread at a time run Python code, because of a global lock. A free-threaded build
has none. It is officially supported, but still a separate program that you choose on purpose, and some
packages are not ready for it. [Lesson 18](../18-threads-processes/README.md) measures what it brings.

And PyPy? [loop.py](loop.py) counts to ten million, in pure Python. The `2> /dev/null` hides a remark that
PyPy may print about the processor:

```bash
python3 loop.py
bin/pypy3.12 loop.py 2> /dev/null
```

```text
cpython  3.15.2   1.72 seconds
pypy     3.12.15  0.07 seconds
```

At ten million rounds PyPy was between 19 and 50 times faster in every run. With only a hundred thousand
rounds it was 2 to 7 times, because PyPy must first notice the loop and translate it. And this loop is its
best case; a program that waits for files, a database or a network gains nothing.

Now make an environment on top of 3.14, and then remove that Python:

```bash
uv venv --quiet --python 3.14 old-project
old-project/bin/python --version
uv python uninstall --quiet 3.14
old-project/bin/python --version
ls old-project/bin | grep python
```

```text
Python 3.14.11
bash: old-project/bin/python: No such file or directory
python
python3
python3.14
```

"No such file or directory", and the next command lists the file. Both are right. The file is a link, and the
Python it points to is gone. People meet this after an upgrade of the operating system or of Homebrew, in
every project at once. Your code was never in that folder. Make the environment again, on a Python that
exists:

```bash
uv venv --quiet --clear --python /usr/local/bin/python3 old-project
old-project/bin/python --version
```

```text
Python 3.15.2
```

What you have to add again are the packages. That is easy if they are written down somewhere, which is the
subject of [lesson 07](../07-projects-uv/README.md).

### How long a version lives

A new Python appears every October. It gets bug fixes for two years, then only security fixes for three more.
In those last years python.org publishes source code and no more installers:

| Version | First release | State in December 2026 | Support ends |
|---|---|---|---|
| 3.15 | October 2026 | bug fixes | October 2031 |
| 3.14 | October 2025 | bug fixes | October 2030 |
| 3.13 | October 2024 | security fixes only | October 2029 |
| 3.12 | October 2023 | security fixes only | October 2028 |
| 3.11 | October 2022 | security fixes only | October 2027 |
| 3.10 and older | | no support | ended |

The middle number matters: 3.14 to 3.15 brings new features and removes old ones. The last number, 3.15.2 to
3.15.3, brings repairs, and you should take those quickly. A distribution's own Python follows the
distribution's calendar instead.

## Let the tools find it

ShellCheck, a linter for shell scripts, has no objection to the `pip` line in `draft.sh`. It cannot know which
`pip` your shell will find. What helps is making the tools refuse to guess:

```bash
PIP_REQUIRE_VIRTUALENV=1 pip install tabulate
```

```text
ERROR: Could not find an activated virtualenv (required).
```

Put `export PIP_REQUIRE_VIRTUALENV=1` in your shell's start-up file, and a plain `pip` outside an environment
refuses to install.

And there is a question you can always ask uv: *what do you see from there?*

```bash
uv python list --only-installed
```

```text
cpython-3.15.3+freethreaded-linux-aarch64-gnu    pythons/cpython-3.15+freethreaded-linux-aarch64-gnu/bin/python3.15t
cpython-3.15.2-linux-aarch64-gnu                 /usr/local/bin/python3.15
cpython-3.15.2-linux-aarch64-gnu                 /usr/local/bin/python3 -> python3.15
cpython-3.15.2-linux-aarch64-gnu                 /usr/local/bin/python -> python3
cpython-3.13.5-linux-aarch64-gnu                 /usr/bin/python3.13
cpython-3.13.5-linux-aarch64-gnu                 /usr/bin/python3 -> python3.13
pypy-3.12.15-linux-aarch64-gnu                   pythons/pypy-3.12.15-linux-aarch64-gnu/bin/pypy3.12
```

The order is also uv's order of preference: Pythons it installed itself come first. While the free-threaded
build is there, a plain request for `3.15` gets it. That is why the last repair named `/usr/local/bin/python3`
in full.

## Design guidance

- **One environment per project**, called `.venv`, inside the project folder, never in version control.
- **Name the Python in full wherever no human types the command:** cron, services, containers, editor
  settings.
- **Write the wanted version down** in the project, not in a wiki. Lesson 07 shows the two places.
- **Start new work on a version that is still in its bug fix years.** Today that is 3.15 or 3.14.

## Reviewing AI-written set-up instructions

1. For every `python`, `pip` and `python3`: which file would the shell start on **that** machine?
2. Does it mix tools? `uv venv` followed by a bare `pip` is the classic. So is conda followed by pip.
3. Does it rely on an activation that ends with the script, or in another terminal?
4. Does it contain `sudo pip` or `--break-system-packages`?
5. Does it finish by running the real program with the real interpreter?

Then ask for evidence: *"Show that the report runs when no settings are inherited, using `env -i`, and print
`sys.executable` from inside it."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| `ModuleNotFoundError` for a package you installed | Installed for another Python | Print `sys.executable`; install with that one |
| Works in the terminal, fails in cron | Another `PATH`, so another Python | The environment's Python by full name |
| `No such file or directory`, although `ls` shows it | The Python behind the link was removed | Make the environment again |
| `cannot execute: required file not found` from `pip` | The environment folder was moved or renamed | Make it again in the new place |
| `ensurepip is not available` on Debian | The system's `venv` module is a separate package | `uv venv`, or `apt install python3-venv` |
| The editor marks imports as missing, the program runs | The editor uses another interpreter | Select `.venv` in the editor |

## Break it, then fix it

A new season begins. Somebody copies last year's folder, environment included, and adds a package to the copy.
[broken.sh](broken.sh) does that, and even uses `python -m pip`:

```text
python3 -m venv season-2026/.venv
cp -a season-2026 season-2027

source season-2027/.venv/bin/activate
python -m pip install --quiet --disable-pip-version-check tabulate
```

```bash
bash broken.sh
```

```text
season-2026 has tabulate
season-2027 does not have it
```

The package went into **last year's** project, without any message. Find out why, and then repair the script.

<details>
<summary>Hint</summary>

Activating means putting a folder at the front of the `PATH`. Who decides which folder? Look:

```bash
grep "export VIRTUAL_ENV=" season-2027/.venv/bin/activate
head -n 1 season-2027/.venv/bin/pip
```

</details>

<details>
<summary>Solution</summary>

`activate` and `pip` were written when the environment was made, and they contain its full path as plain text:
`season-2026`. The copy still has the old address in it. So activating the copy activates the original, and
`python -m pip` then does exactly what it promises, for the wrong `python`.

Copy the project, not the environment:

```bash
rm -rf season-2027
mkdir season-2027
python3 -m venv season-2027/.venv
season-2027/.venv/bin/python -m pip install --quiet tabulate
season-2027/.venv/bin/python -c 'import sys, tabulate; print(sys.prefix)'
```

```text
/home/vscode/practice/01/season-2027/.venv
```

The full name would also have protected you in the broken copy. Still, do not copy or move environments.
Python's documentation says plainly that they are not made for it.

</details>

When you are finished, go back and remove the practice folder:

```bash
cd - > /dev/null
rm -rf ~/practice/01
```

Then close this terminal and open a new one. The old one has forgotten the course's own environment, and uv
would build a second one.

## The story so far

The evening report runs from cron, with a Python that is named in full and has its own packages. You can tell
any two Pythons apart with one line. What happens after you press Enter, between the text in the file and the
output on the screen, is still a black box. Lesson 02 opens it.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| The system's Python | Already there, gets security fixes with the system | An older version, and you must not install into it |
| uv's Pythons | Any version in seconds, nothing else touched | One more tool; builds made by uv's authors, not by python.org |
| conda | Handles libraries that are not Python | Its own package world; licence terms to read |
| Activating | Short commands while you type | It is easy to forget, and lasts only for that shell |
| Full path to the interpreter | Works from anywhere | Longer lines; programs it starts by name still search the `PATH` |

## Check yourself

**1. A package is installed, and the import fails. What do you print first?**

<details>
<summary>Answer</summary>

`sys.executable`, from inside the failing program. Then install the package with exactly that Python. Until
you know which Python runs, every other step is a guess.

</details>

**2. What are the two things that turn a link to Python into a virtual environment?**

<details>
<summary>Answer</summary>

Its place in a folder, and a text file `pyvenv.cfg` one level above it. Python finds the file when it starts
and takes that folder as its home. Everything else is comfort.

</details>

**3. Why is `python3 -m pip install x` safer than `pip install x`, and when is it still wrong?**

<details>
<summary>Answer</summary>

It ties the installer to one interpreter, so package and program cannot disagree. It is still wrong if
`python3` is not the one you mean, for example outside the environment, or with a copied one as in the
exercise.

</details>

**4. An assistant suggests `pip install --break-system-packages`. What do you answer?**

<details>
<summary>Answer</summary>

No. The option switches off a protection that the system's makers put there, because their own tools use that
Python. Ask for an environment, or for the distribution's package through `apt`.

</details>

## Key points

- "Python" on a computer is several programs. The `PATH` chooses, and other programs have another `PATH`.
- A package is installed for one Python. `sys.executable` tells you which one is running.
- A virtual environment is a folder with a link and a text file. Make it, delete it, never move it.
- Activation changes only your shell. A full path needs no activation.
- Leave the system's Python alone, and finish every set-up script by running the real program.

## Read more

- [Status of Python versions](https://devguide.python.org/versions/)
- [`venv`: how virtual environments work](https://docs.python.org/3/library/venv.html#how-venvs-work)
- [Using Python on Windows](https://docs.python.org/3/using/windows.html) and
  [on macOS](https://docs.python.org/3/using/mac.html)
- [uv: Python versions](https://docs.astral.sh/uv/concepts/python-versions/)
- [Externally managed environments](https://packaging.python.org/en/latest/specifications/externally-managed-environments/)

To check everything in this lesson automatically: `bash lessons/01-which-python/verify.sh`

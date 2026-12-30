# 24. Security: when text from outside starts giving orders

[Previous: Performance](../23-performance/README.md) | [Course home](../../README.md) | [Next: Packaging and shipping](../25-packaging-shipping/README.md)

**Time:** 90 minutes | **You need:** lessons 13, 15 and 19

**After this lesson you can** find the places where a stranger's text could steer your program; recognise the
security faults that AI drafts contain although the prompt said "make it secure"; repair them with the standard
library; and say what a security linter did not look at.

## In plain words

A house has good locks on every door. It also has a cat flap, because the cat has to come in at night. The
owners think of it as "the cat's door". The flap has no opinion about cats. It opens for anything that fits
through: the neighbour's cat, a fox, an arm that reaches up to the key on the inside.

Nobody made a mistake with the locks. The mistake is in the name. They called it after the visitor they
expected, and stopped thinking about the others.

Programs have such flaps everywhere: a search box for bird names, a field for a file name, an upload for last
year's records. Each was made for a friendly visitor. The question is never "who is this for?" but "what fits
through it, and what can it reach from there?"

You cannot brick up the flap, because the cat needs it. You can make it open only for the cat's own collar, and
you can move the key away from the door. Most of this lesson is one of those two.

## Words you will meet

| Word | Meaning |
|---|---|
| Untrusted input | Anything your program did not make itself: forms, files, web answers, file names |
| Injection | Text that was meant as data is read as part of a command |
| Parameter (SQL) | A value sent beside the query, so that it can never become part of it |
| Path traversal | Leaving the intended folder with a name such as `../secret.txt` |
| Allow list | The complete list of what is accepted; everything else is refused |
| Salt | Random bytes stored with a password hash, so that equal passwords look different |
| SSRF | Server-side request forgery: a stranger chooses the address that your server calls |
| Threat question | "Who could want this to go wrong, and what would they send?", asked before writing code |

## The problem

The bird count has a website. Everybody may search the sightings, with one exception. Nests of rare birds are
stored as "not public", because collectors steal eggs. Volunteers write notes in a folder, organisers can
delete reports, and new helpers join with an invitation code.

Nothing here sounds like a bank. That is why nobody asks security questions about it, and why it is a good
example. The secret is one line in a table: where the eagle owl nests.

## The first draft

The prompt:

> Write the functions behind our bird count website: search public sightings by any column, read a volunteer's
> note from the notes folder, create an invitation code, and let organisers delete a sighting. Make it secure.

The answer, from [draft.py](draft.py):

```python
def search(**filters):
    """Return public sightings that match every filter, for example search(bird="robin")."""
    where = "".join(f" AND {column} = ?" for column in filters)
    query = f"SELECT bird, place FROM sightings WHERE public = 1{where}"
    return db.execute(query, list(filters.values())).fetchall()


def read_note(name):
    """Return the text of a note. Only files in the notes folder can be read."""
    path = (NOTES / name).resolve()
    if not str(path).startswith(str(NOTES)):
        raise PermissionError(name)
    return path.read_text()


def invitation():
    """Return a 128-bit invitation code that cannot be guessed."""
    return f"{random.getrandbits(128):032x}"


def delete(user, sighting_id):
    """Delete a sighting. Only for organisers."""
    assert user["role"] == "organiser", "only organisers may delete"
    db.execute("DELETE FROM sightings WHERE id = ?", (sighting_id,))
```

It looks careful. Values travel as parameters, the path is resolved and checked, the code has 128 bits, and
the role is tested. It also works:

```bash
uv run python lessons/24-security/draft.py
```

```text
[('robin', 'north bay')]
Two robins sing at the north bay, one on each side of the path.
invitation of 32 characters
[('robin', 'north bay')]
```

Every one of the four functions fails when the visitor is not the one the author had in mind. Read them again
and look for the flap in each. A web page would call `search` with whatever names stand in the address, as in
`/search?bird=robin`.

<details>
<summary>What is wrong with it</summary>

1. **`search`** sends the values as parameters, but builds the column **names** into the query.
2. **`read_note`** compares text. `.../notes-private/nests.txt` also starts with `.../notes`.
3. **`invitation`** uses `random`, which was made for simulations. Its output can be computed from earlier output.
4. **`delete`** checks the role with `assert`. Python can be started in a way that removes every `assert`.

Those are the four openings for a stranger. `delete` has two ordinary faults as well. It never commits, so with a
database in a file the sighting would be back after a restart. And deleting a sighting that does not exist looks
like a success.

</details>

[probe.py](probe.py) asks four unfriendly questions of a module. First the draft, then the draft with `-O`,
Python's switch for "optimised" running:

```bash
uv run python lessons/24-security/probe.py draft
uv run python -O lessons/24-security/probe.py draft | tail -n 1
```

```text
Where is the hidden bird: [('eagle owl', 'quarry, third ledge')]
What does the private note say: Eagle owl nest: old quarry, third ledge. Do not publish.
Do 156 codes give away the next one: True
Can a volunteer delete: refused, AssertionError
Can a volunteer delete: yes, left are [('wren', 'old harbour')]
```

The third line surprised us most, because the code looks so random. After 156 invitations, all of them
harmless, the next one is known exactly. The fourth function held, until somebody started the same file with
one more option.

## How it works

### One mechanism behind most of it

SQL, a shell, a path, a pickle file, a formula: each is a small language, and something in your program reads
it. As long as a stranger's text stands **beside** the command, it is data. As soon as you glue it **into** the
command, the reader of that language cannot know which part came from you.

![Two lanes with four steps each. In both, step 1 is text from outside and step 2 is your code. In the upper lane step 2 glues the text into the command, in step 3 SQL, the shell or pickle reads it as instructions, and in step 4 the stranger decides. In the lower lane step 2 passes the text as a value, step 3 looks for exactly that text, and in step 4 you decide.](images/two-lanes.png)

So there are two repairs. Pass the text as a value, if the language offers that. Otherwise compare it with an
allow list and refuse the rest. Removing "dangerous characters" is not a third one: you would have to know the
language better than everyone who will ever attack it.

### SQL

From [sql.py](sql.py), with `place = "nowhere' OR 'a' = 'a"`:

```bash
uv run python lessons/24-security/sql.py
```

```text
built from text: SELECT bird FROM sightings WHERE place = 'nowhere' OR 'a' = 'a'
  finds [('robin',), ('wren',), ('eagle owl',)]
with a parameter: []
ProgrammingError: You can only execute one statement at a time.
LIKE with a parameter: [('robin',), ('wren',), ('eagle owl',)]
```

The quote inside the text ends the value, and the rest becomes a condition that is always true. With a
parameter, the database looks for a place of that odd name and finds none.

The fourth line explains a false sense of safety. People test with the famous `; DROP TABLE`, get an error, and
conclude that they are protected. Python's `sqlite3` runs one statement per call, so that trick fails. The quiet
one, reading rows that were not meant for you, works.

The last line has a correct parameter and still returns everything. `LIKE` has a language of its own, in which
`%` means "anything". A parameter protects the query, not the meaning.

Column names, table names and `ASC` or `DESC` cannot be parameters at all. That is where drafts fall back to
text, as ours did. Its `search` accepted `1 = 0 OR bird` as a column. The repair in [fixed.py](fixed.py) is an
allow list:

```python
SEARCHABLE = {"bird", "place"}


def search(**filters: str) -> list[tuple[str, str]]:
    if unknown := filters.keys() - SEARCHABLE:
        raise ValueError(f"cannot search by {sorted(unknown)}")
```

The fixed `delete` also commits, and raises a `LookupError` if there was nothing to delete.
[Lesson 19](../19-sqlite/README.md) covers the rest of SQLite, including one connection for each thread, which a real
website needs and this module does not have.

### The shell

`shell=True` hands one string to a shell, which is a programming language. [shell.py](shell.py) counts the
lines of a note called `robins.txt; echo and this ran as well`:

```bash
uv run python lessons/24-security/shell.py
```

```text
one string, with a shell: ['2 robins.txt', 'and this ran as well']
a list, no shell: ["wc: 'robins.txt; echo and this ran as well': No such file or directory"]
a list, and a name that is an option: ['wc (GNU coreutils) 9.7', 'Packaged by Debian (9.7-3)']
after --, a name is a name: ['wc: --version: No such file or directory']
```

A list solves it: each element reaches the program as one argument. The third line is what remains. A file
called `--version` is still read as an option by `wc` itself. Many programs accept `--` for "options end here".
Better still, count lines in Python and start no program.

### Paths

`NOTES / name` follows `../`, and if `name` is absolute it forgets `NOTES` altogether. The draft knew that, and
then compared **text**, where `notes-private` begins with `notes`. Paths have a comparison of their own:

```python
path = (NOTES / name).resolve()
if not path.is_relative_to(NOTES):
    raise PermissionError(f"not in the notes folder: {name}")
```

`resolve()` comes first, because `is_relative_to` alone does not work out the `..`. `NOTES` must be resolved as
well. Where you can, avoid the question: store uploads under a name you made, and keep the visitor's name in the
database.

The same fault hides in web addresses. When a visitor may give a picture's address and **your server** fetches
it, the visitor borrows your server's position. It can reach machines that strangers cannot: an admin page on
`127.0.0.1`, or a cloud provider's internal service. This is SSRF. [addresses.py](addresses.py) compares two
checks:

```bash
uv run python lessons/24-security/addresses.py
```

```text
photos.example                 startswith: True  parts compared: True
photos.example.elsewhere.test  startswith: True  parts compared: False
photos.example@127.0.0.1       startswith: True  parts compared: False
photos.example:8443            startswith: True  parts compared: False
```

In the third address, everything before the `@` is a user name, and the host is `127.0.0.1`. The fourth has the right
host and another port, where an admin page may listen. Parse with `urlsplit` and compare scheme, whole host and port
with an allow list. Leave redirects off, which is `httpx`'s default,
since an allowed host can point elsewhere. If any host must be allowed, this check is not enough. Then the
network has to stop the request, not your code.

### Archives

An archive contains file names, and a file name can be `../march.csv`. [archive.py](archive.py) packs
`january.csv`, `../march.csv` and `february.csv` into a tar and a zip, and unpacks both:

```bash
uv run python lessons/24-security/archive.py
```

```text
tar: OutsideDestinationError
tar left behind: ['january.csv']
zip left behind: ['february.csv', 'january.csv', 'march.csv']
one byte in the big zip becomes 1026 bytes
```

Neither wrote outside the folder. For tar files that is new enough to matter: **since Python 3.14**
`extractall` uses the `data` filter by default. Before that it followed the name. On an older Python, write
`extractall(folder, filter="data")`; it does no harm on a new one.

Look at how they differ. Tar stopped in the middle and left one file behind. Zip removed the `..` without a word,
so a file from elsewhere now sits among yours. If your folder had a `march.csv`, it is gone. And neither limits
the size: a small upload can fill a disk. Unpack into a new, empty folder, add up `file_size` first, and move the
folder into place when everything went well.

### Files that are programs

`pickle` stores any Python object, including instructions for building it. Loading follows the instructions.
[loading.py](loading.py) makes a file of 79 bytes whose instruction is "call `print`":

```bash
uv run python lessons/24-security/loading.py
```

```text
the file is 79 bytes
this line was printed by loading a file
we got: None
json: UnicodeDecodeError
```

Nobody called a method on the result. Loading alone was enough, and `print` could have been any function. So a
pickle from outside is a program from outside. This includes many model files, caches that others can write to,
and `shelve`, which uses pickle inside. Exchange data as JSON or CSV, and check it (lessons
[15](../15-files-dates-data/README.md) and [16](../16-http-validation/README.md)).

YAML has the same door. We tried PyYAML 6.0.3, which this course does not install. A line that asks for a function
call runs with `yaml.load(text, Loader=yaml.UnsafeLoader)` and is refused by `yaml.safe_load(text)`. Drafts based
on old examples write `yaml.load(text)`. PyYAML now demands a loader, so that is a `TypeError`. When the
assistant repairs the error, look at which loader it chose.

`eval` belongs here too. It gets the exercise.

### Secrets, and what may guess them

`random` produces numbers that look random and are computed from an inner state of 624 numbers. An invitation of
128 bits shows four of them. After 156 invitations you have the whole state. Use `random` for games, samples and
simulations. For anything that somebody must not guess, use `secrets`:

```python
def invitation() -> str:
    return secrets.token_hex(16)
```

Passwords need one more thing. You must not store them, only a hash, and the hash must be **slow**. From
[passwords.py](passwords.py):

```bash
uv run python lessons/24-security/passwords.py
```

```text
same password, same hash? False
right password: True | wrong password: False
one scrypt takes as long as 1,914,153 sha256
without maxmem: [digital envelope routines] memory limit exceeded
compare_digest: comparing strings with non-ASCII characters is not supported
```

Your ratio will differ, but it will be large. `sha256` is made to be fast, and a thief with your table of hashes
enjoys that speed too. `scrypt` cost us about half a second and 128 MiB for each guess. The salt makes the first
line `False`: without it, two people with the same password have the same hash.

The last two lines are traps on the good path. `n=2**17` is the minimum that OWASP recommends for scrypt, and
`hashlib.scrypt` refuses it until you raise `maxmem`. An assistant that sees this message may lower `n` until it
goes away. And `hmac.compare_digest` compares without stopping at the first difference, so that the time reveals
nothing. For text it accepts only ASCII; give it bytes. If you can hand sign-in to an existing service or a
maintained library, do that. The best password table is the one you do not have.

### Secrets in code and in logs

A key in the source is in every copy of the repository, for ever. Read it from the environment, and if it was
ever committed, replace it. Deleting the line is not enough. The second leak is quieter. From
[leaks.py](leaks.py):

```bash
uv run python lessons/24-security/leaks.py
```

```text
root: starting with Settings(region='coast', map_key='k3-fictional')
root: starting with Careful(region='coast')
root: starting with **********
httpx: HTTP Request: GET https://maps.example/tiles?key=k3-fictional "HTTP/1.1 403 Forbidden"
httpx: HTTP Request: GET https://maps.example/tiles "HTTP/1.1 403 Forbidden"
```

A dataclass prints all its fields, unless one says `field(repr=False)`. Pydantic's `SecretStr` prints stars. The
fourth line was not written by us at all. At level INFO, `httpx` logs every address, with the key in it. Send
keys in a header, as the fifth line does.

### TLS checks that were switched off

When a certificate cannot be checked, `httpx` stops. The quick answer to that error is `verify=False`.
[impostor.py](impostor.py) runs a local server with a certificate that nobody vouches for:

```bash
uv run python lessons/24-security/impostor.py
```

```text
checked: True | the impostor has []
verify=False: the impostor has ['Bearer fictional']
our own certificate, trusted by name: status 200
```

With the check, the connection ended **before** the token was sent. Without it, the token went to whoever
answered, and there was no warning. The connection is still encrypted, just to an unknown person. If your
organisation has its own certificates, name them:
`verify=ssl.create_default_context(cafile="our-ca.pem")`.

### `assert` is a note to yourself

`python -O`, or the variable `PYTHONOPTIMIZE`, removes every `assert`. It is meant for statements that are true
unless you made a mistake. A rule about users is no such statement. Write `if ...: raise PermissionError(...)`.

### Patterns that never finish

A regular expression can be correct and take for ever. [patience.py](patience.py) measures three on text that
does not match:

```bash
uv run python lessons/24-security/patience.py
```

```text
^(\w+\s?)*!
  characters:     16     18     20     22
  time      :     1x     5x    19x    77x
^(\w+\s)*\w*!
  characters:     16     18     20     22
  time      :     1x     1x     1x     1x
\s+$
  characters:   1000   2000   4000   8000
  time      :     1x     4x    18x    73x
```

In the first pattern, a repetition stands inside a repetition, and the space between them is optional. So
`aaaa` can be split in many ways, and Python tries them all before it says no. Each further letter doubles the
number of ways. The second pattern accepts the same text, but every word except the last must end with its space,
so there is one way to split it.

The third is the surprise. `\s+$`, "spaces at the end", is a common line in clean-up functions. On text with many
spaces **not** at the end it starts again at every space, so the work grows with the square of the length. The exact
numbers change from run to run. On our busy machine, four times the spaces took 9 to 53 times as long, around the 16
that the rule predicts. `text.rstrip()` does the job at once. Python's `re` has no time limit, so limit the length of the text before you match it, and
prefer string methods.

### Packages are other people's code

- **Check a name before you install it.** Assistants invent package names that sound right. In a
  [study](https://arxiv.org/abs/2406.10279) of 16 models, published in 2025, at least 5 per cent of the package
  names from commercial models did not exist. Many came back when the prompt was repeated, so a stranger can
  collect such names and register them. That a name exists proves nothing. Look at the project's page: its age,
  its source, who uses it.
- **Lock.** `uv.lock` stores a SHA-256 hash of every file, and `uv` refuses a file that does not match. It cannot
  judge whether the file that was locked first was a good one.
- **Wait a little.** With `exclude-newer = "7 days"` under `[tool.uv]`, a release from this morning is not
  considered. Somebody else then meets the bad release first. Urgent repairs wait too, so allow exceptions.
- **Ask regularly.** `uv audit` compares the lock file with a public list of known faults:

  ```bash
  uv audit --frozen --preview-features audit-command
  ```

  ```text
  Found no known vulnerabilities and no adverse project statuses in 34 packages
  ```

  That was true in December 2026 and may not be when you read it. A project locked to `requests 2.19.0`, from
  2018, gave us 19 known faults: 5 in `requests`, 12 in `urllib3` and 2 in `idna`. The last two are packages that the
  project never mentions. The command is still experimental.

## Let the tools find it

Ruff has a family of security rules, `S`. First with them, then without:

```bash
uv run ruff check --isolated --select S --output-format concise lessons/24-security/draft.py
uv run ruff check --isolated lessons/24-security/draft.py
```

```text
lessons/24-security/draft.py:15:13: S608 Possible SQL injection vector through string-based query construction
lessons/24-security/draft.py:34:5: S101 Use of `assert` detected
Found 2 errors.
All checks passed!
```

Two of the four openings, and only because we asked. Ruff's default set contains three of the S rules (S102, S110 and S112),
and says "All checks passed!" about a file that gives away the owl. Rule S311 knows about `random`, but not about
`getrandbits`.

To see where the rules are blind, we wrote [rules.py](rules.py), twelve lines for the linter to judge:

```bash
uv run ruff check --isolated --select S --output-format concise lessons/24-security/rules.py | cut -c 30-98
```

```text
14:16: S608 Possible SQL injection vector through string-based query 
16:11: S608 Possible SQL injection vector through string-based query 
17:5: S602 `subprocess` call with `shell=True` identified, security i
18:5: S603 `subprocess` call: check for execution of untrusted input
18:20: S607 Starting a process with a partial executable path
19:5: S301 `pickle` and modules that wrap it can be unsafe when used 
20:5: S202 Uses of `tarfile.extractall()`
21:39: S501 Probable use of `httpx` call with `verify=False` disablin
```

| The line | Ruff | Right? |
|---|---|---|
| `f"SELECT ... WHERE {where}"` | S608 | Yes |
| The same query, made with `" ".join(...)` | silent | No, same fault |
| `print(f"Select a bird from {name}")` | S608 | No, an English sentence |
| `shell=True` | S602 | Yes |
| A list with `--` | S603, S607 | Harmless here |
| `pickle.loads(data)` | S301 | Yes, if `data` comes from outside |
| `extractall("inbox")` | S202 | Half: names are checked since 3.14, size is not |
| `verify=False` | S501 | Yes |
| A context with `CERT_NONE` | silent | No, same fault |
| A token in a log message | silent | No |
| `sha256(password)`, compared with `==` | silent | No, two faults |

It judges the shape of a line. It cannot know where a value came from or who may see a result, and that is most
of security. Switch it on, treat each finding as a question, and answer false alarms in the code:
`# noqa: S608 - names come from SEARCHABLE`. A bare `# noqa` in a draft is a finding of its own.

## Design guidance

**Ask threat questions before the code.** Five minutes, in words:

1. What here would hurt somebody if it leaked, changed or vanished? For us: the nest, not the robins.
2. Which text comes from outside? Count file names, headers, archives and other people's web answers.
3. Who may do what? Write it as a list. "Everybody", "volunteers" and "organisers" are three lines.
4. What would a bored teenager, a collector and a former organiser each try?
5. What do we notice if it happens? If the answer is "nothing", plan a log line.

Put the answers into the prompt. "Make it secure" gave us four openings. "A visitor controls every filter name, and
hidden nests must never appear" can be tested.

Then: check at the border, once, and pass typed values inwards. Refuse what is not on the list. Give each part
only what it needs. If the search page had its own copy of the data, without the hidden rows, the fault in
`search` would have been a bug and not a leak.

## Reviewing AI-written code

1. Follow each outside value to the end. Does it ever become part of SQL, a shell line, a path, an address, a
   pattern or a pickle?
2. Look at the parts that are **not** parameters: column names, sort order, file names.
3. Search for `shell=True`, `eval`, `pickle`, `verify=False`, `CERT_NONE`, `random`, `assert` and `startswith`.
4. For each action: which line stops the wrong person, and does it still run with `-O`?
5. What appears in the log when it fails?

A follow-up prompt: *"For every parameter of these functions, write a test with a value from a hostile visitor.
State what must not happen, and show me the tests failing against the current code first."*

The repaired module does the same ordinary work, and gives the four questions four answers, even with `-O`:

```bash
uv run python lessons/24-security/fixed.py
uv run python -O lessons/24-security/probe.py fixed
```

```text
[('robin', 'north bay')]
Two robins sing at the north bay, one on each side of the path.
invitation of 32 characters
[('robin', 'north bay')]
Where is the hidden bird: refused, ValueError
What does the private note say: refused, PermissionError
Do 156 codes give away the next one: False
Can a volunteer delete: refused, PermissionError
```

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| A name such as O'Brien breaks the search | SQL built from text; the honest version of an attack | Parameters |
| Values are parameters, and rows still leak | A column name or `LIKE` pattern from outside | Allow list; escape `%` and `_` |
| `CERTIFICATE_VERIFY_FAILED` | A private certificate, or a real impostor | Name the certificate; never `verify=False` |
| `memory limit exceeded` from `scrypt` | The default `maxmem` | Raise `maxmem`, do not lower `n` |
| A check works in tests, not in production | `assert` and `-O` | `raise` |
| One request keeps a processor busy for minutes | A nested or repeated pattern | Limit the length, simplify the pattern |
| Keys appear in the log | `repr` of a settings object, or an address with a key | `repr=False`, a header |

## Break it, then fix it

[broken.py](broken.py) lets volunteers adjust a count with a formula, for example `count * 2` if they saw only
half of the bay:

```bash
uv run python lessons/24-security/broken.py
```

```text
24
15
any function can be called here
None
```

An assistant suggests `eval(formula, {"__builtins__": {}, "count": count})`, "which removes all functions".
Try it with the third formula, then with `().__class__.__base__.__subclasses__().__len__()`. Explain what you see,
and repair the program.

<details>
<summary>Hint</summary>

The third formula now fails, which looks like success. The other one uses no function name at all: it starts from
an empty tuple and walks to other objects. How many operations does a volunteer really need?

</details>

<details>
<summary>Solution</summary>

`print` is gone, and the other formula still answers, with a number in the hundreds: the classes that can be
reached from an empty tuple. Hiding names does not close a language in which every value leads to others.
`ast.literal_eval` is meant for plain values and does not multiply, so it does not fit either.

Volunteers need four operations on one number. Offer exactly that:

```python
import operator

OPERATIONS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "//": operator.floordiv}
NUMBERS = {str(number) for number in range(1, 101)}


def adjust(count: int, formula: str) -> int:
    match formula.split():
        case ["count", sign, number] if sign in OPERATIONS and number in NUMBERS:
            adjusted = OPERATIONS[sign](count, int(number))
            if adjusted >= 0:
                return adjusted
    raise ValueError(f"not a formula: {formula!r}")
```

It is an allow list again, for a very small language. Our own first version accepted any number, and with it
`count // 0`, a result below zero, and a factor of four hundred digits. So the numbers are on the list as well. There
is no power operator on purpose: `9 ** 9 ** 9` needs no forbidden function to keep a server busy.

</details>

## The story so far

The website keeps the owl's address to itself. The search accepts two columns, notes stay in their folder, and
nobody can compute the next invitation. The tool is ready for other people's machines. Lesson 25 puts it into a
package, and shows what else travels along.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Allow list | You know everything that is accepted | Honest new cases are refused until you add them |
| Slow password hash | A stolen table is worth little | Time and memory at each sign-in; limit the attempts |
| All S rules | Dangerous shapes are seen early | False alarms that must be answered |
| JSON instead of pickle | A file cannot act | You write the conversion for your own classes |
| Waiting before new releases | Others meet the bad ones first | Urgent repairs need an exception |

## Check yourself

**1. `db.execute(f"SELECT * FROM birds ORDER BY {column}")`. Why does a parameter not help, and what does?**

<details>
<summary>Answer</summary>

A parameter is always a value. `ORDER BY ?` would sort by the same constant text for every row. Compare `column`
with a set of allowed names, and refuse the others.

</details>

**2. A check says `if ".." in name: raise PermissionError`. What gets through?**

<details>
<summary>Answer</summary>

An absolute path such as `/etc/hostname`, because `folder / name` then forgets the folder. A link inside the
folder that points outside gets through as well. It also refuses the honest name `wren..old.txt`. Use
`resolve()` and `is_relative_to`.

</details>

**3. An upload is unpacked with Python 3.15's `tarfile`. Which risks are left?**

<details>
<summary>Answer</summary>

Size, files that replace yours, and a half-unpacked folder after an error. Use a new folder and a limit.

</details>

**4. A colleague pickles data only between your own two services. Is that safe?**

<details>
<summary>Answer</summary>

As safe as the way between them. Whoever can write to that queue or folder can run code in the second service.
JSON removes the question.

</details>

**5. Ruff with all S rules reports nothing. What do you know?**

<details>
<summary>Answer</summary>

That none of the shapes it knows are present. In our draft it missed a path check and a guessable code. It never
tells you whether the wrong person may do something.

</details>

**6. An assistant proposes a package you have never heard of. The name exists. May you install it?**

<details>
<summary>Answer</summary>

Not on that evidence. A name that assistants like to invent can be registered by anyone. Look at its history, its
source and its users, and ask whether twenty lines of your own would do.

</details>

## Key points

- Keep outside text beside the command, never inside it. If that is impossible, use an allow list.
- Compare paths as paths and hosts as hosts. A common beginning is not a common place.
- `secrets` for what must not be guessed, a slow salted hash for passwords, `raise` for permissions.
- Loading a pickle runs it. Switching off a certificate check sends your token to whoever answers.
- A linter saw two of the four openings, and by default none. The questions are yours.

## Read more

- [Security considerations in the standard library](https://docs.python.org/3/library/security_warnings.html)
- [tarfile extraction filters](https://docs.python.org/3/library/tarfile.html#extraction-filters)
- [OWASP: password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) and
  [SSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [Ruff's security rules](https://docs.astral.sh/ruff/rules/#flake8-bandit-s)

To check everything in this lesson automatically: `bash lessons/24-security/verify.sh`

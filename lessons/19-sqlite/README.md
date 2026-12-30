# 19. SQLite: a database without a server

[Previous: Threads and processes](../18-threads-processes/README.md) | [Course home](../../README.md) | [Next: Web APIs and command lines](../20-web-api-cli/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 10, 13 and 15

**After this lesson you can** store related data with nothing but the standard library; say when a change is really
saved; keep foreign text out of your SQL; recognise the settings that look right and do nothing; and use a query plan to
find out why a query is slow.

## In plain words

A shop used to write its business in a ledger, a thick book with numbered pages. Every entry had its line. Nobody tore out
a page, because the numbers would show it. When goods moved from one account to another, the clerk wrote both lines, and
only then put a signature under them. Without the signature, neither line counted.

The numbers had a second use. Instead of writing the full address of a customer in each line, the clerk wrote "see page
12". That is short, and if the customer moves, one page changes. It works as long as somebody checks that page 12 exists. A
reference to a page that nobody has written is worse than no reference, since it looks so tidy.

A database is such a ledger, and SQLite is one that fits in a single file. The signature is called a commit. The
references are called foreign keys. And here is the odd part: this ledger comes with a clerk who does **not** check the
page numbers unless you ask for it, and who does not mention that your request came at the wrong moment.

## Words you will meet

| Word | Meaning |
|---|---|
| SQL | The language for asking and changing a database |
| Transaction | A group of changes that takes effect completely or not at all |
| Commit and rollback | To make the changes of a transaction final, or to undo them |
| Autocommit | Each statement is its own transaction and is final at once |
| Primary key | The column that identifies a row, such as `id` |
| Foreign key | A column that refers to the primary key of another table |
| Parameter (SQL) | A `?` or `:name` in a query, filled in separately from the text |
| SQL injection | Text from outside that is executed as part of a query |
| Index | A sorted copy of a column that lets the database find rows without reading them all |
| N+1 | One query for a list, and then one more for each item in it |
| Pragma | A command that changes a setting of SQLite |

## The problem

The bird count has outgrown its CSV files. Two people correct the same file, and the later one wins. The name of a site is
typed anew in each row, so "old mill" and "the old mill" have separate totals. A question such as "herons per site in the last five years" needs a new script each time.

A database solves all three, and SQLite is part of Python: no server, no installation, one file. Most phones and browsers
use it. An assistant has seen thousands of examples, many of them older than the current recommendations. Mixing old habits
with new advice gives code that looks better than it is.

## The first draft

The prompt asks for good practice in so many words:

> Store the bird count in SQLite. Use the transaction style that the Python documentation recommends, and foreign keys, so
> that no sighting can belong to an unknown site. I need: add a sighting, search sites by name, totals per site.

The answer, from [draft.py](draft.py):

```python
def connect(path):
    db = sqlite3.connect(path, autocommit=False)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


def add_sighting(db, site_id, bird, count):
    with db:
        db.execute("INSERT INTO sighting (site_id, bird, count) VALUES (?, ?, ?)", (site_id, bird, count))


def find_sites(db, text):
    return db.execute(f"SELECT id, name FROM site WHERE name LIKE '%{text}%'").fetchall()


def totals(db):
    result = {}
    for site_id, name in db.execute("SELECT id, name FROM site").fetchall():
        row = db.execute("SELECT sum(count) FROM sighting WHERE site_id = ?", (site_id,)).fetchone()
        result[name] = row[0] or 0
    return result
```

In the schema, `site_id` is declared as `INTEGER NOT NULL REFERENCES site (id)`. The program creates two sites, with the
numbers 1 and 2, and adds three sightings:

```python
add_sighting(db, 1, "robin", 3)
add_sighting(db, 2, "wren", 5)
add_sighting(db, 12, "heron", 7)
```

```bash
uv run python lessons/19-sqlite/draft.py
```

```text
sites with 'mill': [(2, 'old mill')]
totals: {'north bay': 3, 'old mill': 5}
```

Fifteen birds went in, and the totals show eight. Somebody typed 12 instead of 2. The prompt asked for a database in which
that is impossible, `foreign_keys` was switched on, and there was no error. Read `connect` again. Then look for the three
other faults, which have nothing to do with it.

<details>
<summary>What is wrong with it</summary>

1. **The pragma has no effect.** With `autocommit=False`, a transaction is open from the first moment. SQLite ignores
   `PRAGMA foreign_keys` inside a transaction, without an error. Each of the two lines is good advice. Together, in this
   order, they switch the protection off.
2. **`find_sites` builds SQL from text.** A visitor can type a piece of SQL into the search field.
3. **`totals` asks one question per site.** With 500 sites, that is 501 queries where one would do.
4. **Nobody closes the connection.** `python -X dev` reports `ResourceWarning: unclosed database`. Besides, the two reading
   functions never end their transaction, which can keep other programs from saving.

</details>

## How it works

### Tables, keys, and one connection

A table has columns with types, and each row has a primary key. The site's name stands once in the table `site`, and each
sighting refers to it by number. That is what "relational" means. Renaming the old mill changes one row. In SQL, `SELECT`
asks a question, and `INSERT`, `UPDATE` and `DELETE` change rows. `JOIN` puts matching rows of two tables side by side.

`sqlite3.connect("birds.db")` opens the file, and creates it if it does not exist. So a wrong path gives you a new, empty
database and no error. `":memory:"` gives a database that lives only as long as the connection, which is ideal for trying
things and for tests. `execute` sends one statement and returns a cursor, which you can loop over. Each row is a tuple.

### When is a change final?

All changes belong to a transaction. Until the commit, only your own connection sees them. Python 3.12 introduced the
argument `autocommit`, which decides who opens the transaction:

| Setting | What it does | Status |
|---|---|---|
| `autocommit=False` | A transaction is always open. You commit or roll back | Recommended by the documentation |
| `autocommit=True` | SQLite's own mode: every statement is final at once | For settings, and for writing `BEGIN` yourself |
| Not given | The old way: Python opens a transaction before `INSERT`, `UPDATE`, `DELETE` and `REPLACE`, but not before other statements | Still the default |

You seldom call `commit()` yourself. A connection works with `with`. From [transactions.py](transactions.py):

```python
with db:
    db.execute("INSERT INTO sighting VALUES ('robin')")
print("after a good block:", birds())

try:
    with db:
        db.execute("INSERT INTO sighting VALUES ('wren')")
        print("inside:            ", birds())
        db.execute("INSERT INTO sighting VALUES (NULL)")
except sqlite3.IntegrityError as error:
    print("error:             ", error)
print("after a bad block: ", birds())

print("still open after with:", db.execute("SELECT count(*) FROM sighting").fetchone())
```

```bash
uv run python lessons/19-sqlite/transactions.py
```

```text
after a good block: ['robin']
inside:             ['robin', 'wren']
error:              NOT NULL constraint failed: sighting.bird
after a bad block:  ['robin']
still open after with: (1,)
after closing:      Cannot operate on a closed database.
```

The wren was stored, and it went away again, because its block failed as a whole. That is the "all or nothing" from lesson
13, done for you.

The line "still open" is a surprise for everybody who knows `with open(...)`. For a file, the block closes the file. For a
connection, the block ends the **transaction** and leaves the connection open. To close it, use `contextlib.closing`.
Since Python 3.13 a forgotten connection gives a `ResourceWarning`, which you see with `python -X dev`.

### The setting that does nothing

Now back to the draft. [pragma.py](pragma.py) tries to store a sighting for a site that does not exist, on three
connections:

```bash
uv run python lessons/19-sqlite/pragma.py
```

```text
nothing switched on     foreign_keys is 0: unknown site accepted
autocommit=False        foreign_keys is 0: unknown site accepted
first True, then False  foreign_keys is 1: FOREIGN KEY constraint failed
```

First line: for historical reasons, SQLite does not enforce foreign keys unless each connection asks for it. `REFERENCES`
in the schema is only a remark until then. Second line: the draft. We ran it ourselves before we believed it, since both
lines are recommended everywhere, and no error or warning connects them. Third line: the order that works.

![Two lanes. The draft connects with autocommit=False, which opens a transaction; the pragma is ignored; the heron at site 12 is stored. The repair connects with autocommit=True, so no transaction is open; the pragma takes effect; then autocommit is set to False; the heron at site 12 is refused.](images/order-of-switches.png)

```python
def connect(path: str) -> sqlite3.Connection:
    """Open the database with foreign keys on, and a transaction always open."""
    db = sqlite3.connect(path, autocommit=True)
    db.execute("PRAGMA foreign_keys = ON")  # has no effect inside a transaction
    db.autocommit = False
    return db
```

There is a general lesson here. A setting that can fail silently should be **read back**: `PRAGMA foreign_keys` without a
value returns 0 or 1. Better still is a test that tries to store the forbidden row.

### Text from outside is not SQL

[injection.py](injection.py) has the draft's search and a second one with a parameter:

```python
def by_formatting(text):
    return db.execute(f"SELECT id, name FROM site WHERE name LIKE '%{text}%'").fetchall()


def by_parameter(text):
    return db.execute("SELECT id, name FROM site WHERE name LIKE ?", (f"%{text}%",)).fetchall()
```

The table also has a column `contact`, which no search should show. All addresses are invented. We tried three searches:

```bash
uv run python lessons/19-sqlite/injection.py
```

```text
search: bay
  by_formatting: [(1, 'north bay')]
  by_parameter: [(1, 'north bay')]
search: O'Hara
  by_formatting: OperationalError: near "Hara": syntax error
  by_parameter: [(2, "O'Hara's Point")]
search: nothing' UNION SELECT id, contact FROM site --
  by_formatting: [(1, 'ana@birds.example'), (2, 'ben@birds.example')]
  by_parameter: []
```

The first search is the one everybody tests. The second shows that this is not only about attackers: an apostrophe in an
honest name ends the text early. The third reads the contact addresses, through a search field that was meant for site
names.

With a parameter, SQLite receives the query and the value separately. The value can never become part of the command,
whatever it contains. Use `?` with a tuple, and mind the comma in `(text,)`, or use `:name` with a dictionary. Do not add
quotation marks around the `?`.

Parameters stop injection, not wildcards. In a `LIKE` pattern, a `%` or `_` typed by the user still means "anything", so a
search for `_` finds every site. `fixed.py` compares with `instr(lower(name), lower(?)) > 0`, which knows no wildcards.

A parameter stands for a **value** only, not for the name of a table or a column. If a user may choose the order of a
list, look the column up in a dictionary of allowed names, and never pass on their text.

### Types are looser than you think

In most databases an `INTEGER` column contains integers. From [values.py](values.py):

```python
db.execute("CREATE TABLE loose (count INTEGER)")
db.execute("CREATE TABLE exact (count INTEGER) STRICT")
db.execute("INSERT INTO loose VALUES ('many')")
print("loose:", db.execute("SELECT count, typeof(count) FROM loose").fetchall())
```

```bash
uv run python lessons/19-sqlite/values.py
```

```text
/workspaces/Modern-Python/lessons/19-sqlite/values.py:21: DeprecationWarning: The default date adapter is deprecated as of Python 3.12; see the sqlite3 documentation for suggested replacement recipes
  db.execute("INSERT INTO visit (day) VALUES (?)", (date(2026, 6, 15),))
loose: [('many', 'text')]
exact: cannot store TEXT value in INTEGER column exact.count
stored: 2026-06-14 2026-06-14T03:40:00+00:00
read:   2026-06-14 True
```

An ordinary table takes the word "many" in a number column. Add `STRICT` at the end of `CREATE TABLE`, and SQLite refuses
it. It still turns `'7'` into 7 and `True` into 1, since nothing is lost. `CHECK (count >= 0)` adds rules of your own. Such rules in the database hold for every program that writes to it.

SQLite has no type for dates. Handing a `date` or `datetime` straight to `execute` still works, but this automatic
conversion is deprecated since Python 3.12, hence the warning at the top. Store text that you made yourself:
`when.isoformat()`, in UTC, and read it with `datetime.fromisoformat`. In this form, comparing and sorting in SQL are
correct as well (lesson 15).

### Many rows: it is the commit that costs

How do you insert many rows quickly? The usual answer is `executemany`. We measured three ways, in [speed.py](speed.py):

```bash
uv run python lessons/19-sqlite/speed.py
```

```text
200 rows in a file: a commit per row takes 308 times as long as one transaction
200,000 rows in memory: a loop with execute takes 1.8 times as long as executemany
```

`executemany` is about twice as fast as a loop. That is welcome and hardly matters beside the first number. A commit has to
wait until the disk has really stored the data. That price is the same for one row as for ten thousand. The ratio depends
on your disk: in our runs it was between 20 and over 700.

The draft's `add_sighting` commits each call. For one sighting typed in by a person this is right. For an import, put the
whole file, or batches of some thousand rows, into **one** `with db:` block.

### Why a query is slow, and how to see it

Without help, SQLite reads the whole table to find some rows. An index is a sorted copy of a column that it can search like
a telephone book. `EXPLAIN QUERY PLAN` in front of a query shows which way it goes. [plan.py](plan.py) does this for a table
of 200,000 sightings, before and after `CREATE INDEX sighting_bird ON sighting (bird)`:

```bash
uv run python lessons/19-sqlite/plan.py
```

```text
no index:   SCAN sighting
with index: SEARCH sighting USING INDEX sighting_bird (bird=?)
with lower: SCAN sighting
with LIKE:  SCAN sighting
no case:    SEARCH sighting USING INDEX sighting_any_case (bird>? AND bird<?)
more than 100 times faster with the index: True
```

`SCAN` means every row, `SEARCH` means straight to the right ones. The third line is the same query with
`lower(bird) = ...`. The index holds the birds as they were written, not their lower-case forms, so it is of no use. The
same happens with `LIKE '%heron'`, where the beginning is unknown. Store names in one form, or index `lower(bird)` itself.

The fourth line is `LIKE 'bird 42%'`. The beginning is known, and still SQLite reads every row. `LIKE` ignores upper and lower
case, and an ordinary index does not. The last search uses a second index, on `bird COLLATE NOCASE`, which fits.

The primary key has its own index. A foreign key column has **none** unless you create it.

An index is not free. It takes space, and each insert has to update it. Create one for the columns in your `WHERE` and
`JOIN`, and look at the plan.

### One question instead of 501

[queries.py](queries.py) has 500 sites and counts how many queries the draft's pattern sends, compared with one `JOIN`:

```python
def one_join():
    query = "SELECT name, sum(count) FROM site JOIN sighting ON site_id = site.id GROUP BY site.id"
    return dict(db.execute(query).fetchall())
```

```bash
uv run python lessons/19-sqlite/queries.py
```

```text
one_per_site: 501 queries
one_join: 1 queries
same result: True
time, one_per_site / one_join: 1.3
```

You may have expected a larger difference in time. So did we; our runs gave 1.0 to 1.7. SQLite runs inside your program, and a query costs only
microseconds. On a database server, each query is a journey over the network. With an assumed millisecond per journey, 501
of them are half a second for one page. The pattern is harmless here and expensive the day you move, and it usually hides
in a loop, or behind an ORM. `set_trace_callback`, which this program uses for counting, shows every statement a connection
sends.

Note the word `JOIN`: a site without any sightings does not appear in the result. `LEFT JOIN`, as in [fixed.py](fixed.py),
keeps it, with a total of 0.

### Two programs, one file

Many connections may read at the same time, and one may write. The others wait, five seconds by default, and then get
`database is locked`. [locked.py](locked.py) has two connections, both with `autocommit=False` and a waiting time of one
second. It runs the same steps with SQLite's two ways of keeping its journal:

```bash
uv run python lessons/19-sqlite/locked.py
```

```text
journal mode: delete
  Ben writes while Ana's transaction is open: database is locked (SQLITE_BUSY), after 1 s
  Ana commits while Ben has only read: database is locked (SQLITE_BUSY), after 1 s
  Ben writes after reading: database is locked (SQLITE_BUSY), after 0 s
journal mode: wal
  Ben writes while Ana's transaction is open: database is locked (SQLITE_BUSY), after 1 s
  Ana commits while Ben has only read: ok, after 0 s
  Ben writes after reading: database is locked (SQLITE_BUSY_SNAPSHOT), after 0 s
```

- **Line 1** is expected. Two writers never overlap, so keep write transactions short. No network calls inside.
- **Line 2** is the price of the recommended style. With `autocommit=False`, a `SELECT` also opens a transaction, and it
  stays open until you commit or roll back. Ben has only looked, and Ana cannot save. Put reading into a `with db:` block
  too, and call `fetchall()` inside it.
- In **WAL mode** readers and the writer do not block each other. `PRAGMA journal_mode = WAL` is stored in the file, so it
  has to be set once. It too must be sent outside a transaction, but here SQLite reports an error if you get it wrong.
- **Line 3** is odd at first sight: there is no waiting at all. Ben has read an old state, and Ana has
  changed the data since. Letting him write now could destroy her change, so SQLite refuses at once. A program that reads
  and then writes should ask for the right to write at the start, with `BEGIN IMMEDIATE` on a connection with
  `autocommit=True`. Otherwise it has to roll back and repeat the whole transaction.

A connection belongs to the thread that made it. Give each thread its own. Do not put the file on a network drive; WAL
needs all programs to be on the same computer.

### Rows with names, and "insert or add"

A reader cannot know what `row[3]` is. A row factory turns each row into something better. From [rows.py](rows.py):

```python
@dataclass(frozen=True)
class Tally:
    bird: str
    count: int


def as_tally(cursor, row):
    return Tally(**{column[0]: value for column, value in zip(cursor.description, row, strict=True)})


upsert = """
    INSERT INTO tally (bird, count) VALUES (:bird, :count)
    ON CONFLICT (bird) DO UPDATE SET count = count + excluded.count
    RETURNING count
"""
```

```bash
uv run python lessons/19-sqlite/rows.py
```

```text
robin: +3 makes 3
wren: +2 makes 2
robin: +4 makes 7
[Tally(bird='robin', count=7), Tally(bird='wren', count=2)]
```

The factory matches by column name, so the order in the `SELECT` does not matter. If you only want `row["bird"]`, set
`db.row_factory = sqlite3.Row`.

The statement is called an upsert: insert the row, or update it if the bird is already there. `excluded` is the row that
could not be inserted. The two-step version, first `SELECT` and then `INSERT` or `UPDATE`, has a gap in which another
program can act. The older `INSERT OR REPLACE` **deletes** the old row and writes a new one, so columns you did not mention
are lost.

### When the tables have to change

`CREATE TABLE IF NOT EXISTS` does nothing if a table exists, even if your new version has another column. So a program that
lives longer than one version needs numbered steps. SQLite keeps a number for you in each file, `user_version`. From
[migrate.py](migrate.py):

```python
def migrate(db):
    done = db.execute("PRAGMA user_version").fetchone()[0]
    for number, statement in enumerate(MIGRATIONS[done:], start=done + 1):
        with db:
            db.execute(statement)
            db.execute(f"PRAGMA user_version = {number}")
        print("  applied", number)
```

```bash
uv run python lessons/19-sqlite/migrate.py
```

```text
first start
  applied 1
  applied 2
  applied 3
  version 3
second start
  version 3
```

The change and its number are in the same transaction, so they cannot disagree. Never edit a step that has been released;
add a new one. Copy the file before you migrate, with `db.backup(...)` rather than by copying an open file.

### The repaired version

[fixed.py](fixed.py) puts it together: the `connect` from above, strict tables, a parameter in the search, one `JOIN` for
the totals, and sightings that arrive as a delivery:

```python
def add_sightings(db: sqlite3.Connection, sightings: Iterable[tuple[int, str, int]]) -> None:
    """Add all of them, or none."""
    with db:
        db.executemany("INSERT INTO sighting (site_id, bird, count) VALUES (?, ?, ?)", sightings)
```

Both reading functions end their transaction as well:

```python
def find_sites(db: sqlite3.Connection, text: str) -> list[tuple[int, str]]:
    with db:
        return db.execute("SELECT id, name FROM site WHERE instr(lower(name), lower(?)) > 0", (text,)).fetchall()
```

`with db:` blocks do not nest. If you call `find_sites` inside another `with db:`, its end commits the outer changes too.

The program first stores a robin and a wren. Then it tries a delivery with two owls at site 1 and the herons at site 12:

```bash
uv run python lessons/19-sqlite/fixed.py
```

```text
rejected: FOREIGN KEY constraint failed
sites with 'mill': [(2, 'old mill')]
SiteTotal(name='north bay', birds=3)
SiteTotal(name='old mill', birds=5)
```

The herons were refused, and the owls of the same delivery were not stored either. The volunteer can correct the number and
send the delivery again, without anything being counted twice.

### When SQLite is not enough

SQLite is a serious database, and for a program on one computer often the best one. Move to a server such as PostgreSQL when
several computers must write, when many users write at the same time, when users need different rights, or when the data
must stay available if a machine fails. `sqlite3` code moves with small changes: another driver, another sign for
parameters, stricter types.

An ORM, such as SQLAlchemy, maps tables to classes and writes the SQL for you. It pays off with many tables and many simple
operations. It hides the queries, though, and the 501 above are easy to produce without a visible loop. For a handful of
tables, functions like those in `fixed.py` are enough.

## Let the tools find it

```bash
uv run ruff check --isolated --select S,B --output-format concise lessons/19-sqlite/draft.py
```

```text
lessons/19-sqlite/draft.py:31:23: S608 Possible SQL injection vector through string-based query construction
Found 1 error.
```

`S608` finds SQL that is put together with an f-string, `+` or `%`. Treat each finding as real until you have proved where
every part comes from. The ineffective pragma and the loop of queries remain unseen, and a type checker sees nothing here at
all: for Python, an SQL statement is just a string. A test with one forbidden row finds the first, and counting the
statements finds the second.

## Design guidance

- **One `connect` function** for the whole program, which sets the pragmas in the right order. Nobody else calls
  `sqlite3.connect`.
- **One `with db:` for one unit of work.** The function that knows the whole job owns the transaction; helpers only
  execute.
- **Rules in the schema:** `NOT NULL`, `UNIQUE`, `CHECK`, `REFERENCES`, `STRICT`. They protect the data against the next
  program as well.
- **Name your columns** in `SELECT` and `INSERT`. `SELECT *` breaks quietly when a column is added.
- **Let the database count, sum and sort.** Do not load a table to add it up in Python.
- **Test with `:memory:`** and the same `connect` function.

## Reviewing AI-written database code

1. Find every query with an f-string, `+` or `.format`. Which part could come from outside?
2. Where are foreign keys switched on, and is a transaction already open at that point? Has anybody read the value back?
3. Where is the commit? Follow one insert to the line that makes it final.
4. Is the connection closed? `with db:` does not do it.
5. Is there an `execute` inside a loop? For reading, look for a `JOIN`. For writing, look at where the transaction ends.
6. Do the columns in `WHERE` have an index? Ask for the plan.
7. What happens to users who already have the previous version of the file?

The request that would have saved this draft: *"Write a test that stores a sighting for a site that does not exist, using the
program's own connect function, and assert that it raises IntegrityError and that no row of the same transaction remains."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Rows that refer to nothing | Foreign keys off, or the pragma came inside a transaction | Set it with `autocommit=True`, then read it back |
| Data is gone after a restart | No commit before closing | `with db:` around the writing |
| `ResourceWarning: unclosed database` | `with` on the connection was expected to close it | `contextlib.closing` |
| `Incorrect number of bindings supplied` | `(text)` in place of `(text,)`: each letter became a value | Write the comma |
| `near "...": syntax error` for some names | Text put into the SQL | Parameters |
| `database is locked` after a few seconds | A long write transaction, or a reader that never ends its own | Shorter transactions, WAL mode |
| `database is locked` at once | Read first, then write, and somebody else wrote in between | `BEGIN IMMEDIATE`, or repeat the transaction |
| An import takes minutes | A commit for each row | One transaction for many rows |
| `no such table`, though it exists | Another working folder, so a new empty file was made | An absolute path |

## Break it, then fix it

[broken.py](broken.py) saves three birds, closes the database carefully, and opens it again:

```bash
uv run python lessons/19-sqlite/broken.py
```

```text
saved: 3
found: 0
```

A reviewer says: "It must be the temporary folder." An assistant suggests `autocommit=True`, and then it does work. Explain
what happened, and find a repair that keeps "all or nothing".

<details>
<summary>Hint</summary>

`closing(...)` does one thing, `with db:` does another. Which of the two is missing? And why did the program itself count
three?

</details>

<details>
<summary>Solution</summary>

`closing` closes the connection, and does not commit. With `autocommit=False`, closing rolls back whatever is still open.
The program saw three birds because a connection sees its own uncommitted changes. The two helpers complete each other, and
fit in one line:

```python
def save(path, birds):
    with closing(connect(path)) as db, db:
        db.executemany("INSERT INTO sighting VALUES (?)", [(bird,) for bird in birds])
        print("saved:", db.execute("SELECT count(*) FROM sighting").fetchone()[0])
```

The block now ends in the right order: `db` commits, or rolls back after an exception, and then `closing` closes. With
`autocommit=True`, each insert would be final by itself, and an error at the third bird would leave two behind.

To check such code, open a **second** connection and count there. The first one always believes itself.

</details>

## The story so far

The bird count has a database in which a sighting cannot belong to an unknown site, a search field that only searches, and
imports that succeed or fail as a whole. So far only our own scripts can reach it. Lesson 20 puts a web API and a command
line in front of it.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| SQLite | No server, one file, fast, easy to test | One writer at a time, one computer |
| PostgreSQL | Many writers, rights, high availability | A server to run, a network journey per query |
| `sqlite3` directly | Every query is visible, no dependency | You write mapping and migrations yourself |
| ORM | Less repetition, migrations with a tool | Hidden queries, a large library to learn |
| WAL mode | Readers do not block the writer | Two extra files beside the database while it is in use |

## Check yourself

**1. Why does `PRAGMA foreign_keys = ON` do nothing right after `sqlite3.connect(path, autocommit=False)`?**

<details>
<summary>Answer</summary>

With `autocommit=False` a transaction is open from the start, and SQLite ignores this pragma inside a transaction, without
an error. Connect with `autocommit=True`, send the pragma, then set `db.autocommit = False`.

</details>

**2. What does `with db:` do at the end of the block, and what does it not do?**

<details>
<summary>Answer</summary>

It commits, or rolls back if there was an exception. It does not close the connection. `contextlib.closing` closes, and does
not commit.

</details>

**3. An import of 50,000 rows takes ten minutes. What do you look at first?**

<details>
<summary>Answer</summary>

Where the commits are. One per row means 50,000 waits for the disk. One transaction around the import, or around each batch,
usually solves it. `executemany` helps a little more. Indexes slow down inserts, but far less.

</details>

**4. A screen in the office shows the totals all day. It only reads. Since it was installed, imports fail with `database is
locked`. How can a reader do that?**

<details>
<summary>Answer</summary>

With `autocommit=False`, its first `SELECT` opened a transaction, and nobody ended it. As long as it is open, no other
connection can commit. Read inside `with db:` and fetch all rows there. WAL mode also helps, but a transaction that never ends
would then show the same old totals all day.

</details>

## Key points

- Nothing is saved until the commit. `with db:` commits or rolls back, and `closing` closes. You need both.
- Foreign keys are off by default, and can only be switched on outside a transaction. Read the setting back.
- Values go into parameters, never into the text of the query.
- One transaction for many rows matters far more than `executemany`.
- `EXPLAIN QUERY PLAN` tells you whether an index is used.
- With `autocommit=False`, reading also opens a transaction that you have to end.

## Read more

- [sqlite3](https://docs.python.org/3/library/sqlite3.html), above all
  [transaction control](https://docs.python.org/3/library/sqlite3.html#transaction-control-via-the-autocommit-attribute)
- [SQLite: foreign key support](https://www.sqlite.org/foreignkeys.html)
- [SQLite: write-ahead logging](https://www.sqlite.org/wal.html)
- [SQLite: explain query plan](https://www.sqlite.org/eqp.html)
- [When to use SQLite](https://www.sqlite.org/whentouse.html)

To check everything in this lesson automatically: `bash lessons/19-sqlite/verify.sh`

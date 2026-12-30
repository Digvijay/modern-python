# Capstone: an AI wrote our bird count tool. Make it fit for the count

[Course home](../README.md) | [Glossary](../GLOSSARY.md) | [Previous: Reviewing AI-written code](../lessons/26-reviewing-ai-code/README.md)

**Time:** 4 to 6 hours | **You need:** lessons 03, 05, 06, 13, 15, 19 to 21, 23, 24 and 26

The count is in two weeks. Somebody asked an assistant for a tool that imports the volunteers' files and adds
them up. The answer is in [starter](starter/): a small Python package, tidy, with docstrings and passing tests. The
organisers tried it on one file and liked it.

Then they wrote down what a real count looks like. This is where you come in. Nobody will read your code. A
script plays two weeks of volunteers in about a minute, with quotation marks, wrong dates and second attempts, and
looks at what your tool says.

## The brief

| The organisers say | What the script does |
|---|---|
| "It has to add up." | Imports a clean file and compares the totals, for all sites and for one |
| "The newspaper gets a JSON file." | Compares the export with the totals, then exports to a folder that does not exist |
| "One of us is called Smith, Ana." | Sends fields with commas and quotation marks in them |
| "Our birds have German names, too." | Sends UTF-8 with and without a byte order mark, then a file in another encoding |
| "We looked for the kingfisher and saw none. That is a result." | Sends a count of 0 and looks for it everywhere |
| "There is a place called Fisher's Quay." | Asks for the totals of that site, of a site whose name contains SQL, and of one with an empty name |
| "People press the button twice. And they correct themselves." | Imports the same file again, then a row that corrects the site, the species, the count and the time |
| "I would rather have no file than half a file." | Puts a wrong row in the middle and looks for the rows around it |
| "Nobody sees minus four wrens." | Sends fourteen files, each wrong in a different way, and expects each to be refused |
| "Tell Ben what is wrong with his file." | Reads the exit status and looks for the file and the line in the error output |
| "One bad file must not spoil the evening." | Puts four bad files between two good ones: a wrong row, another encoding, a missing column, a file that is not there |
| "We have friends on the other side of the ocean." | Compares times with different offsets |
| "I mistyped the database, and it said there were no birds." | Asks for totals from a database that does not exist |
| "Last year we had thirty thousand rows." | Compares the work for 4,000 and for 32,000 rows |
| "Somebody has to maintain it." | Runs `ruff check --select E9,F` and `ty check`. This is the only check that looks at your code |

## The contract

Everything else is your decision: files, classes, table layout, libraries of the course. The script only relies on
this.

Your folder contains a package `birdcount`. The script starts it with `python -m birdcount`, from another folder.

| Command | What it does |
|---|---|
| `--db DB import FILE [FILE ...]` | Adds the files to the database `DB`, and creates it if needed |
| `--db DB totals [--site SITE]` | Prints one line for each site and species: site, species and count, separated by tabs. No header. Sorted by site, then species. An unknown site prints nothing, and so does an empty name |
| `--db DB export FILE` | Writes `{"totals": [{"site": ..., "species": ..., "count": ..., "last_seen": ...}, ...]}` in the same order |

**The files.** CSV in UTF-8, with or without a byte order mark. The first line names the columns, in this order:
`report_id,volunteer,site,species,count,seen_at`. Fields may stand in quotation marks, as spreadsheets write them.

- Every row has six fields, and none is empty. `count` is a whole number from 0 to 1,000,000.
- `seen_at` is an ISO 8601 time **with** an offset, such as `2026-01-10T08:30:00+01:00`. Without one, the row is wrong.
- `report_id` identifies a report. If it is already in the database, the new row replaces the old one
  completely. An id that occurs twice in one file is a mistake, and makes the second row a wrong one.

**Wrong files.** A file with a wrong row, a missing column or another encoding is refused as a whole. The other
files of the same command are still imported.

**The answers.** Exit status 0 if everything worked. Status 1 if at least one file was refused or cannot be read, if
the export cannot be written, or if `totals` or `export` find no database; they do not create one. Problems go to the error output, without a traceback. For a
wrong row, one line of the message contains the file's name and the line number, as an editor counts it: the
header is line 1.

`last_seen` is the latest moment at which somebody saw this species at this site, in ISO 8601 with an offset. Any
offset will do, as long as it is the right moment.

## How to start

1. Copy the starter, and use it as the organisers did.

   ```bash
   cp -r capstone/starter capstone/mine
   export PYTHONPATH=capstone/mine
   uv run python -m birdcount --db capstone/mine/count.db import capstone/sample/north-bay.csv
   uv run python -m birdcount --db capstone/mine/count.db totals
   uv run pytest -q capstone/mine
   ```

   ```text
   Imported 5 reports from capstone/sample/north-bay.csv
   North Bay	robin	5
   North Bay	wren	7
   Old Harbour	heron	1
   Old Harbour	wren	4
   ...                                                                      [100%]
   3 passed
   ```

   It looks finished. Git ignores `capstone/mine`, so you can try whatever you like in it.

2. **Before you run the grader, review.** Use the six steps of [lesson 26](../lessons/26-reviewing-ai-code/README.md)
   and write down what you suspect. Finding faults yourself is what you came here to practise, and a list from a
   script takes that away.
3. Grade it. It passes 1 of 15 checks.

   ```bash
   bash capstone/check.sh mine
   ```

4. Compare the result with your list. What did you find that the script did not? What did you miss, and at which
   step of the review?
5. Repair one property at a time. Write a test in `capstone/mine` that fails, make it pass, and grade again. If you
   work with an assistant, and you should try, give it the failing test and the sentence from the brief.

The starter may not deserve every repair. If you decide to rewrite a part, or all of it, that is a legitimate answer.

## If you are stuck

Try the hint before the lesson, and the lesson before the solution.

<details>
<summary>Counts are too high after two files in one command</summary>

Import the files in two separate commands and compare. What does a list remember between two calls of a function?
See [lesson 05](../lessons/05-functions/README.md).

</details>

<details>
<summary>Commas, quotation marks and strange first characters</summary>

A CSV file is not a line with commas in it. Python has a module for this, and an encoding for files that begin with
a byte order mark. What does `errors="ignore"` do to a name?
See [lesson 15](../lessons/15-files-dates-data/README.md) and [lesson 06](../lessons/06-collections-text/README.md).

</details>

<details>
<summary>Fisher's Quay ends in a syntax error, or an empty name prints every site</summary>

Whose quotation mark ends the text in the SQL statement? Pass the name beside the query, not inside it. And "no site
given" is `None`, which is not the same as an empty name.
See [lesson 24](../lessons/24-security/README.md) and [lesson 19](../lessons/19-sqlite/README.md).

</details>

<details>
<summary>Wrong rows get through</summary>

Write down what the contract says about a row, as a list, and check the list in one place, before anything is stored.
`int(float("2.5"))` succeeds. So does cutting off the end of a time that you did not expect. What should happen to a
row with five fields, or with seven? See [lesson 15](../lessons/15-files-dates-data/README.md) and
[lesson 16](../lessons/16-http-validation/README.md).

</details>

<details>
<summary>The kingfisher disappears</summary>

Search for every place where a count stands after `if` or `or`. Three different things can be meant by "nothing"
there. See [lesson 03](../lessons/03-names-values-operators/README.md).

</details>

<details>
<summary>Half a file is in the database</summary>

There are two ways: check everything before you store anything, or undo what you stored. Which one do you get with
`with connection:`, and what does a `finally` with a `commit` do to it?
See [lesson 13](../lessons/13-errors-cleanup/README.md) and [lesson 19](../lessons/19-sqlite/README.md).

</details>

<details>
<summary>The same file again counts twice</summary>

Let the database refuse a second report with the same id, then tell it what to do instead of refusing. SQLite's
`ON CONFLICT` can replace the row. See [lesson 19](../lessons/19-sqlite/README.md).

</details>

<details>
<summary>The exit status is 0, or the message does not name the line</summary>

Follow the error from the place where it happens to the last line of the program. Who catches it, who prints it, and
who tells the shell? See [lesson 13](../lessons/13-errors-cleanup/README.md) and
[lesson 20](../lessons/20-web-api-cli/README.md).

</details>

<details>
<summary>The latest sighting is wrong</summary>

Half past eleven at night in New York is later than two in the morning in Berlin. Convert before you compare, and do
not cut a time in pieces. See [lesson 15](../lessons/15-files-dates-data/README.md).

</details>

<details>
<summary>Eight times the rows take far more than eight times the work</summary>

What does `not in` have to do when the thing on its right is a list? See
[lesson 06](../lessons/06-collections-text/README.md) and [lesson 23](../lessons/23-performance/README.md).

</details>

<details>
<summary>The linter or the type checker complains</summary>

Run them yourself, they say more than the grader shows:
`uv run ruff check --isolated --select E9,F capstone/mine/birdcount` and `uv run ty check capstone/mine/birdcount`. A
warning from `ty` counts as well. See [lesson 08](../lessons/08-tools-enforce-style/README.md) and
[lesson 09](../lessons/09-type-hints/README.md).

</details>

<details>
<summary>A mistyped database</summary>

`sqlite3.connect` creates a file that is not there. Its documentation describes opening by URI, with a mode.
See [lesson 19](../lessons/19-sqlite/README.md).

</details>

## You are done when

- `bash capstone/check.sh mine` reports 15 passed, 0 failed.
- For each line of the brief there is a test of your own that failed before your repair.
- You can explain each part of your tool without looking at it, including the parts an assistant wrote.
- You have compared your work with the [reference solution](solution/). It is one good answer, not the only one:

  ```bash
  bash capstone/check.sh solution
  uv run pytest -q capstone/solution
  ```

## What the script cannot tell you

We tested the script by putting 42 faults into the solution, one at a time. Each failed the check that was meant for
it. Four failed others as well, because their damage shows in several places. A second solution, with a different
design, passes. An earlier version of the script let seven tools through that broke the contract, until a reviewer
wrote them. So a green result is not a verdict on your tool:

- It sends small files, one command after the other. It never runs two imports at the same time, never fills the disk
  and never pulls the plug in the middle of a write. Our own solution passed every check, and then failed when we
  started eight imports at once. Yours may, too.
- It does not judge your messages. "ben.csv, line 4: error" passes, and Ben still does not know what to do.
- It does not judge whether anybody can read your code. A colleague can.
- It checks the brief, and a brief is never complete. Two volunteers may write "Robin" and "robin". Two may report
  the same bird. Neither question is in the table above. Which others would you put to the organisers?

## Where to go next

- **Add a check.** Find a fault that the script does not notice, and write the check for it. Prove it: it passes on
  the solution and fails on your fault. Each check in [check.sh](check.sh) is one small function.
- **Ship it.** Build a wheel, install it somewhere else and run it there
  ([lesson 25](../lessons/25-packaging-shipping/README.md)).
- **Open it to the web.** Let volunteers upload their file ([lesson 20](../lessons/20-web-api-cli/README.md)). Before
  you start, ask the threat questions of [lesson 24](../lessons/24-security/README.md).
- **Do it at work.** Take a small tool that your team trusts. Write its brief as sentences of the people who use it.
  Then test the sentences.

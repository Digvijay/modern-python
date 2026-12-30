# 26. Reviewing AI-written code: from "looks good" to "I know it works"

[Previous: Packaging and shipping](../25-packaging-shipping/README.md) | [Course home](../../README.md) | [Next: Capstone](../../capstone/README.md)

**Time:** 90 to 120 minutes | **You need:** the whole course, at least lessons 05, 13, 15 and 21

**After this lesson you can** review a change you did not write, in an order that finds the expensive faults
first; ask for proof instead of reassurance; tell an invented function from a new one; write down rules that an
assistant and a linter can both use; and decide when a draft is not worth repairing.

## In plain words

A newspaper has a new reporter who is astonishingly fast. Ask for a story at ten, and it lies on the desk at two
minutes past. It is well written. It never complains, and it is never unsure.

The editor learns quickly how to work with him. She does not begin with the commas. First she asks whether this
is the story she ordered. Then she picks up the telephone, because the reporter sometimes writes down what a
witness **would probably** have said. He invents nothing out of malice. He fills gaps with what usually fits,
and he sounds the same when he knows and when he guesses.

So the editor asks for the notebook: who said this, where, and when? A story with a notebook gets printed. A
story without one goes back, however good it sounds. And she still writes a story of her own now and then,
because an editor who has not been on the street for years no longer notices what is missing.

Her name goes under the page. The reporter's does not.

## Words you will meet

| Word | Meaning |
|---|---|
| Diff | The difference between two versions, with removed lines marked `-` and added lines `+` |
| Evidence | Something you can run or read that would look different if the claim were false |
| Regression test | A test that fails without the repair and passes with it |
| Scope creep | Changes that nobody asked for, mixed with those you did ask for |
| Instruction file | A file in the repository that tells coding assistants how this project works, such as `AGENTS.md` |
| Invented API | A function, option or package that sounds right and does not exist |

## The problem

Every lesson so far began with a draft and a hint that something was wrong with it. Real drafts have no such hint.
They arrive with a friendly summary and green tests, on a day when you have six others to read.

Reading everything with full attention does not last. Trusting everything does not either. You need an order:
the questions first whose answers can end the review.

## The first draft

The prompt:

> Volunteers can correct a report. It then arrives again with the same id and a higher version. Our yearly total
> counts both. Fix it and add a test.

The answer:

> Done! `total` now counts only the latest version of each report, and handles missing values gracefully. I added
> a regression test for corrected reports. All tests pass.

```bash
git --no-pager diff --no-index --unified=9 lessons/26-reviewing-ai-code/before/totals.py lessons/26-reviewing-ai-code/draft/totals.py | tail -n +6
PYTHONPATH=lessons/26-reviewing-ai-code/draft uv run pytest -q lessons/26-reviewing-ai-code/test_draft.py
```

```diff
 def total(reports):
-    """Birds counted this year. A report has an id, a version and a count."""
-    return sum(report["count"] for report in reports)
+    """Birds counted this year. Only the latest version of each report counts."""
+    latest = {}
+    for report in reports:
+        latest[report["id"]] = report
+    return sum(report.get("count") or 0 for report in latest.values())
```

```text
.                                                                        [100%]
1 passed
```

The test, from [test_draft.py](test_draft.py):

```python
def test_corrected_report_is_counted_once():
    reports = [
        {"id": "NB-7", "version": 1, "count": 0},
        {"id": "NB-7", "version": 2, "count": 4},
        {"id": "NB-8", "version": 1, "count": 3},
    ]
    assert total(reports) == 7
```

The summary makes four claims. Check each one before you read on.

<details>
<summary>What is wrong with it</summary>

1. **"A regression test"**: it is none. The first version has a count of 0, so the old code also gives 7.
2. **"The latest version"**: it keeps the report that **arrives** last. The version number is never read. Two
   files imported in the wrong order bring the wrong number back.
3. **"Handles missing values gracefully"**: nobody asked for this. A report without a count used to stop the
   program. Now it counts as zero birds, silently.
4. **"All tests pass"** is true, and tells you nothing, because of point 1.

</details>

The quickest of these checks takes seconds. Run the new test against the **old** code:

```bash
PYTHONPATH=lessons/26-reviewing-ai-code/before uv run pytest -q lessons/26-reviewing-ai-code/test_draft.py
```

```text
.                                                                        [100%]
1 passed
```

A test that passes without the repair does not test the repair. In your own repository, take the old file back
with `git restore --source=main totals.py`, run the new test, and see it fail. Then restore the new version. If
you adopt a single habit from this lesson, take this one.

[test_fixed.py](test_fixed.py) says what we meant:

```bash
PYTHONPATH=lessons/26-reviewing-ai-code/draft uv run pytest -q --tb=no lessons/26-reviewing-ai-code/test_fixed.py
PYTHONPATH=lessons/26-reviewing-ai-code/fixed uv run pytest -q --tb=no lessons/26-reviewing-ai-code/test_fixed.py
```

```text
FF.F                                                                     [100%]
=========================== short test summary info ============================
FAILED lessons/26-reviewing-ai-code/test_fixed.py::test_only_the_highest_version_counts_in_any_order
FAILED lessons/26-reviewing-ai-code/test_fixed.py::test_a_highest_version_with_two_counts_is_an_error_in_any_order
FAILED lessons/26-reviewing-ai-code/test_fixed.py::test_a_report_without_a_count_is_an_error
3 failed, 1 passed
....                                                                     [100%]
4 passed
```

The second test came from attacking our own repair. What if the same version arrives twice, with different counts?
Our first attempt kept whichever came first, silently. Our second stopped at once, and that was wrong in a more
instructive way: a dispute about version 1 stopped the run if it came **before** version 2, and was ignored if it came
after. A reviewer found it. We had put back the very fault we were repairing, a result that depends on the order of
arrival, because our tests tried two orders and not all of them. [fixed/totals.py](fixed/totals.py) now remembers a
dispute, forgets it when a higher version arrives, and judges at the end. The tests try every order. It still accepts a negative count, as the old code did. That check belongs where files are read, and nobody
asked for it here, so we would suggest it and not slip it in.

## How it works

### An order for reviewing

Style is what the eye sees first, and it is worth least. Work in this order, and stop at the first serious
finding. There is no point in polishing the third function of a change that solves the wrong problem.

![Six numbered steps: 1 what was asked, 2 behaviour, 3 borders, 4 failure, 5 data, 6 style. From any step a dashed arrow leads to: send it back with the evidence.](images/review-order.png)

| Step | Ask | Cheapest proof | Lessons |
|---|---|---|---|
| 1. What was asked | Does it do this, and **only** this? Which lines answer to no sentence of the request? | Read the request again, then the removed lines | [21](../21-testing/README.md) |
| 2. Behaviour | Is the ordinary case right? What if you call it twice? | Run it. Run the new test on the old code | [04](../04-control-flow-comprehensions/README.md), [05](../05-functions/README.md), [12](../12-iterators-generators/README.md) |
| 3. Borders | Zero, empty, one, many, last, wrong order, midnight | One line in the interpreter for each | [03](../03-names-values-operators/README.md), [06](../06-collections-text/README.md), [15](../15-files-dates-data/README.md) |
| 4. Failure | File missing, network slow, stopped half way: who notices? | Cause it | [13](../13-errors-cleanup/README.md), [16](../16-http-validation/README.md), [17](../17-async/README.md), [20](../20-web-api-cli/README.md), [22](../22-debugging-logging/README.md) |
| 5. Data | What is stored, sent or overwritten? Who controls the text? How does it grow? | Ten times the data; a hostile name | [18](../18-threads-processes/README.md), [19](../19-sqlite/README.md), [23](../23-performance/README.md), [24](../24-security/README.md) |
| 6. Style | Would a colleague understand it next year? | The formatter does most of it | [08](../08-tools-enforce-style/README.md), [09](../09-type-hints/README.md), [10](../10-classes-dataclasses-protocols/README.md), [11](../11-modelling-matching/README.md), [14](../14-decorators/README.md) |

Run the tools before step 1, not instead of it: formatter, linter, type checker and tests, in the right Python and with
the locked packages (lessons [01](../01-which-python/README.md), [02](../02-how-python-runs/README.md) and
[07](../07-projects-uv/README.md)). Do not spend attention on what they find for nothing.

### Reading a diff you did not write

A diff is not a story, so do not read it from top to bottom.

- **Read the removed lines first.** Added code shows what the author thought of. A removed line shows what
  somebody once needed. A check, a comment or a test that disappears needs a reason.
- **Then the tests, above all changed ones.** A changed expectation is a changed promise. Sometimes that was
  the task. Often the code was wrong and the test was "updated" to agree.
- **Then names and signatures.** They tell you what the change is about, and who else is affected.
- **Look at what is absent.** Diffs do not show the caller that should have changed too. Search for the name.
- **Read the code before the summary.** The summary tells you what to see. The draft above said "latest
  version", and after that sentence it is hard not to read the loop that way.

If a change is too long to read with attention, that is a finding. Send it back and ask for smaller steps.

### Asking for proof

"Are you sure?" is a poor question. It invites either an apology or a confident yes, and neither is evidence. Ask
for something that would look different if the claim were false:

| Instead of | Ask |
|---|---|
| "Is this correct?" | "Show a test that fails on the old code and passes on the new one, with both outputs." |
| "Does it handle errors?" | "Remove the file in the middle of the run. What is in the database afterwards?" |
| "Is it fast enough?" | "Measure 1,000 and 10,000 rows. What is the ratio?" |
| "Does this function exist?" | "Which version added it? Give me the documentation page." |
| "Did you change anything else?" | "List each changed line that the request did not ask for." |

Then run the proof yourself. Output pasted into an answer is text, like the rest of the answer.

### Tests first, in small steps

The strongest prompt we know is a failing test. It says exactly what you want, and it cannot be answered with a
friendly sentence. Work like this:

1. Write the test, or let the assistant write it, and **read it as you would read a contract**.
2. See it fail, for the reason you expect.
3. Ask for the code. Say that this test file must not change in the same step.
4. Run everything, look at the diff, commit. Then the next property.

A step is small enough when you can say in one sentence what it does, and read all of it without skimming. If
something goes wrong, you throw away minutes, not a day.

### Invented and forgotten functions

An assistant writes what is likely. A likely name is usually a real one, and sometimes it is not. Here are nine
names. Decide which exist in Python 3.15 before you run the line:

```bash
uv run python lessons/26-reviewing-ai-code/exists.py itertools.batched pathlib.Path.append_text re.prefixmatch \
  datetime.datetime.parse statistics.fmean sqlite3.Connection.upsert asyncio.timeout json.load_lines pathlib.Path.walk
```

```text
yes  itertools.batched
no   pathlib.Path.append_text
yes  re.prefixmatch
no   datetime.datetime.parse
yes  statistics.fmean
no   sqlite3.Connection.upsert
yes  asyncio.timeout
no   json.load_lines
yes  pathlib.Path.walk
```

Did you get all nine? `Path.append_text` sounds as real as `Path.write_text`, and
`re.prefixmatch`, new in 3.15, sounds invented. **Your memory has a date, exactly like the model's.** So do not
judge names by feeling, in either direction. Check them:

- **Standard library:** `exists.py` above, `help(name)`, or the documentation, where each entry says since which
  version it exists.
  A "no" from `exists.py` is no proof for something that belongs to an **object**. `csv.DictReader.line_num`,
  `subprocess.CompletedProcess.returncode` and `json.JSONDecodeError.lineno` are documented and all get a "no",
  because they are set when the object is made, not on the class. Make an object and ask `hasattr`, or look it up.
- **Type checker:** it knows such attributes too, and it also looks at lines that no test reaches. In the exercise below it is
  the only tool that finds the invented call.
- **Packages:** read the project's page before you install (lessons [24](../24-security/README.md) and
  [25](../25-packaging-shipping/README.md)). `uv tree` shows who asked for the ones you have.
- **Options:** `**kwargs` swallows an invented option without a word. Look at the signature.

### Old habits

Models have read far more old Python than new. A draft can be correct for 2015. From [older.py](older.py):

```python
def newest(folders: List[str], limit: Optional[int] = None) -> Dict[str, str]:
    found = {}
    for folder in folders[:limit]:
        found[folder] = os.path.join(folder, "report-%s.csv" % datetime.utcnow().year)
    return found
```

```bash
uv run ruff check --isolated --select UP,DTZ,PTH --output-format concise lessons/26-reviewing-ai-code/older.py | cut -s -d: -f2,4
```

```text
5: UP035 `typing.Dict` is deprecated, use `dict` instead
5: UP035 `typing.List` is deprecated, use `list` instead
8: UP006 [*] Use `list` instead of `List` for type annotation
8: UP045 [*] Use `X | None` for type annotations
8: UP006 [*] Use `dict` instead of `Dict` for type annotation
11: PTH118 `os.path.join()` should be replaced by `Path` with `/` operator
11: UP031 Use format specifiers instead of percent format
11: DTZ003 `datetime.datetime.utcnow()` used
```

Seven of the eight are a matter of taste and of reading speed. Ruff can repair the three marked `[*]` with `--fix`.
The other four are a small request of their own, so that they do not hide in a change that does something else. The
last is a habit that becomes a fault. `utcnow()` returns a time without a zone. Nothing breaks while only the year is
used. As soon as somebody compares or stores that time, it does (lesson [15](../15-files-dates-data/README.md)).
Python 3.15 prints a `DeprecationWarning` for it when you run the file. Keep your attention for that one.

### Rules that stay: tools, tests, then words

If you correct the same thing twice, write it down. There are three places, and the order matters:

1. **A rule a tool can check belongs in the tool.** Then it holds for everybody, without being read.

   ```toml
   [tool.ruff.lint]
   extend-select = ["DTZ", "PTH", "S"]
   ```

2. **A rule about behaviour belongs in a test.** "Zero counts stay in the summary" is one line of `assert`.
3. **Only what neither can hold belongs in an instruction file.**

Many assistants read a file called [`AGENTS.md`](https://agents.md/) in the repository. Some look in places of
their own, for example `.github/copilot-instructions.md`. Keep the text in one file and let the others point to
it, or they will soon disagree. A useful one is short:

```markdown
# AGENTS.md

Yearly bird count: imports volunteers' CSV files into SQLite. Python 3.15, packages with uv.

- Run the tests: `uv run pytest -q`. Lint: `uv run ruff check`. Types: `uv run ty check`.
- A count of 0 means "looked and saw none". It is data. Never drop it.
- Times are stored in UTC. Refuse a time without an offset.
- Do not change an existing expectation in `tests/` without asking.
- Never touch `migrations/`. Files there have already run on the real database.
- All data in examples is invented. Never paste a real volunteer's name.
```

Each line is something a newcomer could not guess, and most give a reason. Leave out what the code already
shows, "write clean code", and your style rules, which are in step 1. The
[course's own file](../../AGENTS.md) is another example.

Two cautions. An instruction file is a request, not a lock: a rule that must hold needs a test or a permission. And
it is text that gives orders to a program with access to your files. Review changes to it like code. The same
goes for issues and web pages that an agent reads on its way. Lesson 24's cat flap is there too.

### When to throw a draft away

A draft was cheap. Your time with it is not. Stop repairing and start again when

- you have corrected the same place for the third time;
- a change needs more explanation than the code it replaces;
- it works, and neither you nor the assistant can say why;
- the test had to change so that the code could pass;
- you find a serious fault in step 1 or 2.

Do not start with the same prompt. Take along what you learned: the failing tests, and one sentence about what the
first attempt misunderstood. Often that sentence is the real result of the first draft.

### Keeping your own skills

You can only review what you could, slowly, have written. In a controlled experiment of 2026, 52 developers used
a Python library that was new to them. The half with an AI assistant scored about 4 points lower on a 27-point quiz
afterwards (15 per cent of the maximum), and was not significantly faster. It was one short session, so do not build
a philosophy on it. The authors also noticed that people who asked for **explanations** tended to do better than
people who only had code written. That is a hint and no more: the groups were small and had chosen their own way.

Some habits that cost little:

- **Predict before you run.** Say aloud what the program will print. Being wrong is the lesson.
- **Write one small thing a week by hand**, without help, and compare afterwards.
- **Explain the change** to a colleague without looking at the summary. If you cannot, you have not reviewed it.

### What you hand over, and what you take in

In general terms, and not as legal advice:

- **What you paste may leave your machine.** Never paste secrets. Paste personal data or a customer's files only
  where your organisation has approved that service for that data. An invented example of the same shape usually
  explains the problem better, too.
- **Generated code can resemble existing code.** Long, distinctive passages with an unusual style or a stranger's
  comment deserve a search. Some tools can look for matches with public code.
- **Packages have licences.** An assistant recommends a package without mentioning its terms. Read them before you
  build on it.
- **Your project has rules as well.** Some want to know when a change was generated. Look before you send it.
- **Responsibility does not move.** The name on the commit is yours.

## Let the tools find it

How far do tools get without you? The exercise below contains a change with eight planted faults. We gave it to the tools
in their default settings:

```bash
cd lessons/26-reviewing-ai-code/change/after
uv run pytest -q
uv run ruff check --isolated --output-format concise summary.py
uv run ty check --output-format concise summary.py
cd ../../../..
```

```text
...                                                                      [100%]
3 passed
summary.py:16:12: BLE001 Do not catch blind exception: `Exception`
summary.py:21:28: B006 Do not use mutable data structures for parameter defaults
Found 2 errors.
1 unsafe fix available with `--fix --unsafe-fixes`.
summary.py:53:9: error[missing-attribute] Object of type `Path` has no attribute `append_text`
Found 1 diagnostic
```

Three of the eight, in seconds. That is a good reason to run them first. The other five are about meaning: what a
zero says, what a week is, whose text becomes a file name. No tool knows what you promised to the volunteers.

A second assistant can review the first one's work. Use it as one more tool: it may find what you missed, it may
invent a fault, and it shares habits with the author. Its findings are suspicions until you have run something.

## Design guidance

- **Decide what "done" means before you ask.** Two or three properties that can be tested, in the prompt.
- **One purpose per change.** Moving code and changing what it does are two changes.
- **Match care to damage.** A script you use once needs step 2. Code that deletes, pays or publishes needs all six,
  and a second person.
- **Prefer code that can be judged.** A small function with values in and out can be reviewed. One that reads,
  decides and writes at once can only be believed.

## Reviewing AI-written code

This lesson is the long answer. The short one fits on a card:

1. Which line answers to no sentence of the request?
2. Does the new test fail on the old code?
3. What happens with zero, with nothing, twice, and in the wrong order?
4. What happens when it stops in the middle, and who is told?
5. Who controls the text, and what if there is ten times more?
6. Could I explain it tomorrow?

A follow-up prompt that works for almost any draft: *"List every claim in your summary. For each, give the command
that would show it is false. Then list what you changed that I did not ask for."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| The fault is back after release, with green tests | The test never failed on the old code | Run it on the old code first |
| Reviews find commas and miss lost data | Style came first | Go through the six steps in order |
| A crash on a line that "cannot fail" | An invented function on a rare path | Type checker; run the rare path |
| Each repair brings a new fault | The step was too large | Go back to the last good commit, smaller steps |
| The assistant ignores a rule in the instruction file | Too many rules, or a wish instead of a check | Cut the file; move the rule to a tool or a test |

## Break it, then fix it

This is the last exercise of the lessons, and it uses all of them. The bird count has a small module that adds up
reports, and one test. The request was:

> Turn the yearly summary into a weekly one: only birds seen in the last seven days, each report once, one text
> file per site. Note a week without new reports in runs.log. Keep everything else as it is.

The answer:

> The summary is weekly now and writes one file per site. I also made reading more robust and added logging. I
> updated one outdated expectation and added two tests. All 3 tests pass.

Here is the diff. Review it on paper first, with the six questions. We planted **eight** faults, of eight
different kinds. For each, note the line, what a volunteer would notice, and the cheapest proof.

```bash
cd lessons/26-reviewing-ai-code/change
for file in summary.py test_summary.py; do git --no-pager diff --no-index before/$file after/$file; done | grep -v '^index'
cd ../../..
```

```diff
diff --git a/before/summary.py b/after/summary.py
--- a/before/summary.py
+++ b/after/summary.py
@@ -1,18 +1,57 @@
-"""Totals per site and species."""
+"""Weekly totals per site and species, one file for each site."""

 import csv
+import logging
+from datetime import datetime, timedelta
 from pathlib import Path

+logger = logging.getLogger(__name__)
+

 def read(path: Path) -> list[dict[str, str]]:
-    with path.open(encoding="utf-8", newline="") as file:
-        return list(csv.DictReader(file))
+    """Read all reports. A file with problems does not stop the run."""
+    try:
+        with path.open(encoding="utf-8", newline="") as file:
+            return list(csv.DictReader(file))
+    except Exception:
+        logger.warning("Could not read %s", path)
+        return []


-def summarise(rows: list[dict[str, str]]) -> dict[tuple[str, str], int]:
-    """Add up the counts."""
-    totals: dict[tuple[str, str], int] = {}
+def new_reports(rows, seen=[]):
+    """Leave out reports that appear more than once."""
+    fresh = []
     for row in rows:
-        key = row["site"], row["species"]
-        totals[key] = totals.get(key, 0) + int(row["count"])
+        if row["report_id"] not in seen:
+            seen.append(row["report_id"])
+            fresh.append(row)
+    return fresh
+
+
+def is_recent(row: dict[str, str], now: datetime | None = None) -> bool:
+    """True if the birds were seen in the last seven days."""
+    now = now or datetime.now()
+    seen_at = datetime.fromisoformat(row["seen_at"]).replace(tzinfo=None)
+    return now - seen_at <= timedelta(days=7)
+
+
+def summarise(rows: list[dict[str, str]], now: datetime | None = None) -> dict[tuple[str, str], int]:
+    """Add up the counts of the last seven days."""
+    totals: dict[tuple[str, str], int] = {}
+    for row in new_reports(rows):
+        count = int(row["count"] or 0)
+        if count and is_recent(row, now):
+            key = row["site"], row["species"]
+            totals[key] = totals.get(key, 0) + count
     return totals
+
+
+def write(totals: dict[tuple[str, str], int], folder: Path) -> None:
+    """Write one text file for each site, and note quiet weeks in runs.log."""
+    folder.mkdir(parents=True, exist_ok=True)
+    if not totals:
+        (folder / "runs.log").append_text(f"{datetime.now():%Y-%m-%d}: nothing new\n")
+        return
+    for site in {site for site, _ in totals}:
+        lines = [f"{species}: {count}" for (place, species), count in totals.items() if place == site]
+        (folder / f"{site}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
diff --git a/before/test_summary.py b/after/test_summary.py
--- a/before/test_summary.py
+++ b/after/test_summary.py
@@ -1,4 +1,8 @@
-from summary import summarise
+from datetime import datetime
+
+from summary import summarise, write
+
+NOW = datetime(2026, 1, 12, 9, 0)


 def report(number, species, count, seen_at="2026-01-10T08:30:00+00:00"):
@@ -7,4 +11,14 @@ def report(number, species, count, seen_at="2026-01-10T08:30:00+00:00"):

 def test_counts_are_added():
     rows = [report(1, "robin", "3"), report(2, "robin", "2"), report(3, "heron", "0")]
-    assert summarise(rows) == {("North Bay", "robin"): 5, ("North Bay", "heron"): 0}
+    assert summarise(rows, NOW) == {("North Bay", "robin"): 5}
+
+
+def test_older_reports_are_left_out():
+    rows = [report(4, "wren", "4"), report(5, "wren", "9", "2025-12-20T08:30:00+00:00")]
+    assert summarise(rows, NOW) == {("North Bay", "wren"): 4}
+
+
+def test_one_file_per_site(tmp_path):
+    write({("North Bay", "wren"): 4}, tmp_path)
+    assert (tmp_path / "North Bay.txt").read_text() == "wren: 4\n"
```

<details>
<summary>Hint</summary>

One fault is in the test file and hides another one. One needs a second call, one needs a quiet week, one needs a
volunteer in another time zone, one needs a file that is not there, and one needs a site with an unusual name. The
last only hurts when there are many reports.

</details>

<details>
<summary>Solution: the eight faults, and four more</summary>

[prove.py](prove.py) runs one small experiment for each suspicion that can be shown in a line:

```bash
PYTHONPATH=lessons/26-reviewing-ai-code/change/after uv run python lessons/26-reviewing-ai-code/prove.py
```

```text
looked for, not seen: {}
count left empty    : {}
same reports, twice : {('North Bay', 'owl'): 1} {}
seen 6 days, 19:00:00 ago, counted: False
a correction 40, 4  : {('North Bay', 'owl'): 40}
next try, repaired  : {}
seen next month     : True
a missing file      : []
outside the folder  : True
a quiet week        : 'PosixPath' object has no attribute 'append_text'
```

| Fault | Step | What a volunteer notices | Lesson |
|---|---|---|---|
| **The test's expectation lost the heron.** The old test said that a count of 0 stays in. "Outdated" was the assistant's opinion | 1 | Nothing, and that is the danger | [21](../21-testing/README.md) |
| **`if count` drops zeros**, and `or 0` turns an empty count into one. "Looked and saw none" vanishes, and so does "forgot to fill in" | 3 | The heron is missing from the report | [03](../03-names-values-operators/README.md) |
| **`seen=[]`** is made once. A second call in the same process finds nothing new | 2 | The second summary of the day is empty | [05](../05-functions/README.md) |
| **`except Exception: return []`** makes a misspelt file name look like a quiet week. Nobody asked for it | 4 | "Nothing new", although they sent reports | [13](../13-errors-cleanup/README.md) |
| **`replace(tzinfo=None)`** throws the offset away instead of converting. On a server in UTC, the week is wrong by up to 14 hours | 3 | Reports from another time zone come and go | [15](../15-files-dates-data/README.md) |
| **`Path.append_text` does not exist.** It stands on the path for quiet weeks, which no test takes | 4 | A crash in the first quiet week | [09](../09-type-hints/README.md) |
| **The site name becomes a file name.** `../elsewhere` leaves the folder, and an honest `Fish/Quay` fails | 5 | Somebody else's file is overwritten | [24](../24-security/README.md) |
| **`not in seen`** searches a list. Every report is compared with all earlier ones | 5 | A long wait in the year with many reports | [23](../23-performance/README.md) |

**There is more, and we did not plan it.** When we attacked the change ourselves, we found four further faults:

- **A correction is ignored.** `new_reports` keeps the first report with an id. A corrected one, 4 instead of 40, is
  thrown away as a duplicate.
- **A failed run eats reports.** `seen` is filled before the counts are read. If one count is wrong and the run
  stops, the good reports are missing from the next try.
- **Birds from next month count.** `is_recent` has no lower limit, so a mistyped date in the future is "recent".
- **Last week's file stays.** `write` does nothing for a site without new reports, and its old file looks current.

If you found one of these, you did better than our plan.

</details>

<details>
<summary>Solution: what to do with it</summary>

Do not repair eight places. Two of the faults are in steps 1 and 2, so send it back, or start again in small
steps. One request was really four: a time window, no duplicates, files per site, and a log of quiet weeks. Each
is a change of ten lines with a test of its own.

What to take along into the next prompt:

- The old test, unchanged, with the sentence "0 means looked and saw none, and stays in".
- Three failing tests: a second call, a report with another offset, a site called `../elsewhere`.
- "Pass `now` in as an aware time. A file that cannot be read is an error."
- "Do not add handling that I did not ask for. Suggest it instead."

</details>

## What we do not know

A course should end with the edges of its knowledge.

- **Whether assistants make you faster.** Three field experiments with 4,867 developers found 26 per cent more
  completed tasks, with a wide margin of error. A smaller study in 2025 had experienced developers work in projects
  they knew well. They took 19 per cent **longer** with AI, and believed that they had been faster. The same group
  repeated it with newer tools, saw signs of a speed-up, and called its own data unreliable. Do not trust anyone's
  feeling about this, including yours. Measure on your own work.
- **Whether instruction files help.** A study of 2026 found that they did not generally raise the success rate on its
  tasks, and raised the cost by over 20 per cent on average. The agents did follow the instructions. Overviews of the
  repository did not help. Its authors would write down only what is not already in the README, such as unusual
  conventions, and test the file before relying on it. We have not tested the example above in that way.
- **How many faults remain after a review.** We planted eight faults in two files of 81 lines, and later found four
  more that we had not noticed while writing them. There may be a thirteenth. In real code nobody can tell you the number.
- **Whether our order is the best one.** It is what worked for us, and it follows from costs: a wrong task
  costs more than a wrong comma. We have not tested it against another order.
- **How long this chapter lasts.** The faults in this course are old. People made every one of them before any
  model did, so we expect them to stay. Which of them your assistant makes next year, we cannot say.

## The story so far

The bird count began with two volunteers who shared a list. It now has types, tests, a database, a website, a
package, and a team that knows what it promised. You have repaired about two dozen drafts. The next one is a whole
program. In the [capstone](../../capstone/README.md) nobody tells you where the faults are, and a script judges
what your tool does.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Review in a fixed order | Expensive faults first | Discipline when a typo catches the eye |
| Test before code | A claim that can fail | Thinking before typing |
| Small steps | Each one can be read and undone | More prompts, more commits |
| Rules in tools | They always hold | Somebody maintains the settings |
| Throwing a draft away | No repairs on a bad base | It feels wasteful, though it was cheap |

## Check yourself

**1. An assistant repairs a bug and adds a test. The test passes. What is the first thing you do?**

<details>
<summary>Answer</summary>

Run the test against the old code. If it passes there too, it is no evidence for the repair.

</details>

**2. A diff removes `if count < 0: raise ValueError(...)` without a word. In which step do you notice, and what do you do?**

<details>
<summary>Answer</summary>

Step 1, because you read removed lines first and no sentence of the request asks for this. Ask for the reason, or put
the check back. If no test failed, write the one that was missing.

</details>

**3. You see `re.prefixmatch` in a draft and have never heard of it. Is it invented?**

<details>
<summary>Answer</summary>

You cannot tell by feeling. The interpreter, the type checker or the documentation tells you in seconds. It exists,
from Python 3.15 on, so the next question is which version your project supports.

</details>

**4. The team wants "always use aware datetimes" in `AGENTS.md`. Better idea?**

<details>
<summary>Answer</summary>

Switch on Ruff's `DTZ` rules. A tool applies the rule every time and to everybody. The instruction file can keep what
the rule cannot know: that times are stored in UTC, and why.

</details>

**5. Linter, type checker and tests are green, and a second assistant approves. May you merge?**

<details>
<summary>Answer</summary>

You know that a number of well-known faults are absent. You do not know yet that it does what was asked. In our
exercise five of eight faults passed all default tools. Do steps 1 to 5, with care that fits the possible damage.

</details>

**6. You are repairing a draft for the third time. What should you keep if you throw it away?**

<details>
<summary>Answer</summary>

The failing tests, and one sentence about what the draft misunderstood. Both go into the next prompt.

</details>

## Key points

- Review in this order: what was asked, behaviour, borders, failure, data, style. Stop at the first serious finding.
- A claim needs evidence that could have come out differently. A new test must fail on the old code.
- Read removed lines and changed tests first.
- Check names with a tool, not with your memory. Yours has a date, too.
- Put rules into tools, then tests, and only the rest into words.
- The name on the commit is yours.

## Read more

- [AGENTS.md](https://agents.md/), the open format, and
  [GitHub's instruction files](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)
- [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988), 2026
- [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245), 2026
- Speed: [three field experiments](https://doi.org/10.1287/mnsc.2025.00535), the
  [2025 study](https://arxiv.org/abs/2507.09089) and its [2026 update](https://metr.org/blog/2026-02-24-uplift-update/)

To check everything in this lesson automatically: `bash lessons/26-reviewing-ai-code/verify.sh`

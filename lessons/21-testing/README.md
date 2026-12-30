# 21. Testing: checks that are able to fail

[Previous: Web API and command line](../20-web-api-cli/README.md) | [Course home](../../README.md) | [Next: Debugging and logging](../22-debugging-logging/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 05 and 13; lesson 14 helps with the `@` lines

**After this lesson you can** write and read pytest tests; tell a test that proves something from one that
cannot fail; replace a server or a clock without fooling yourself; let Hypothesis look for the input you did
not think of; and hand an AI assistant tests that work as a specification.

## In plain words

A new footbridge is finished. Before anybody may cross, engineers park loaded lorries on it and measure how
far the deck bends. The drawings say how far it may bend. That number was worked out **before** the lorries
came, by somebody who did not look at the finished bridge.

There are ways to do this badly. You can drive a bicycle across and write "tested". You can measure how far
the bridge bends and write that number into the drawings, so that it always agrees. You can test a cardboard
model and sign the papers for the real one. You can even forget to switch on the instrument, and read the
missing alarm as good news. All four give you a signed report. None tells you whether the bridge holds.

Tests for software are the same. A test puts a load on the program and compares the result with a number that
came from somewhere else. An assistant produces signed reports very quickly. Your job is to ask of each one:
which fault would make this fail?

## Words you will meet

| Word | Meaning |
|---|---|
| Test | A function that runs a piece of the program and complains when the result is wrong |
| Assertion | The line that compares: `assert result == 5` |
| Parametrised test | One test function that runs once for each row of a table |
| Fixture | A function that prepares something a test needs, and clears it away afterwards |
| Fake | A small working replacement for something expensive, such as a server |
| Mock | An object that accepts any call and remembers it |
| Patching | Replacing a name in a module for the length of one test |
| Coverage | The share of lines that ran during the tests |
| Property-based test | A test that states a rule and lets a tool search for an input that breaks it |
| Mutation | A small deliberate fault, made to see whether a test notices |
| Flaky test | A test that sometimes passes and sometimes fails, with nothing changed |

## The problem

A small module, [report.py](report.py), reads the lines a volunteer sends in, adds up the counts and passes
the totals to the server of the bird count. An assistant wrote it last week. It has tests, all of them pass,
and the coverage report says 100 per cent. On the first morning a volunteer reports three robins and later two
more, and the total says two.

Read it, and keep the three docstrings in mind:

```python
def parse_line(line: str) -> tuple[str, int]:
    """Read "robin; 3" as ("robin", 3). A negative count raises ValueError."""
    bird, count = line.split(";")
    return bird.strip().lower(), int(count)


def totals(lines: list[str]) -> dict[str, int]:
    """Add up the counts for each bird."""
    result: dict[str, int] = {}
    for line in lines:
        bird, count = parse_line(line)
        result[bird] = count
    return result


def send_report(site: str, lines: list[str], server: CountServer) -> int:
    """Send the totals and return how many species the server accepted."""
    answer = server.send(site, totals(lines))
    return answer["accepted"]
```

## The first draft

The prompt, with `report.py` pasted below it:

> Here is report.py. It turns lines like 'robin; 3' into totals per bird and sends them to our server. Write
> pytest tests for it with full coverage. They must not touch the network.

The answer, from [draft.py](draft.py):

```python
def test_parse_line():
    assert parse_line(" Robin ; 3") == ("robin", 3)


def test_parse_line_negative_count():
    try:
        parse_line("robin; -3")
    except ValueError as error:
        assert "negative" in str(error)


def test_totals():
    lines = ["robin; 3", "wren; 5", "robin; 2"]
    expected = {}
    for line in lines:
        bird, count = parse_line(line)
        expected[bird] = count
    assert totals(lines) == expected


def test_send_report():
    server = Mock()
    server.send.return_value = {"accepted": 2}
    assert send_report("north bay", ["robin; 3", "wren; 5"], server) == 2
    server.send.assert_called_once_with("north bay", {"robin": 3, "wren": 5})
```

It has a normal case, an error case, a repeated bird and no network. Run it, and measure the coverage:

```bash
uv run pytest -q --cov=report --cov-report=term-missing lessons/21-testing/draft.py
```

```text
....                                                                     [100%]
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.15.2-final-0 ________________

Name                           Stmts   Miss  Cover   Missing
------------------------------------------------------------
lessons/21-testing/report.py      13      0   100%
------------------------------------------------------------
TOTAL                             13      0   100%
4 passed in 3.42s
```

Now do what the first volunteer does. [first_use.py](first_use.py) calls the same three functions with the real
server class:

```bash
uv run python lessons/21-testing/first_use.py
```

```text
robins should be 5: 2
this should be refused: ('robin', -3)
AttributeError: 'CountServer' object has no attribute 'send'
```

All three functions are wrong, and three of the four tests looked straight at the fault. Why did each of them
pass? Decide before you open the answer.

<details>
<summary>What is wrong with it</summary>

1. **`test_parse_line_negative_count`** has its only `assert` inside `except`. No error was raised, so the
   `assert` never ran. A test that checks nothing passes.
2. **`test_totals`** works out the expected value with the same loop as the function, including its fault: it
   replaces the count where it should add. The two agree, and both are wrong.
3. **`test_send_report`** uses a `Mock`, which has every method you ask for. The real server has `submit`, not
   `send`. The test proves that the code calls the method the code calls.

The coverage figure is correct. Every line did run. Nobody checked what came out.

</details>

## How it works

### pytest from zero

A test is a function. pytest looks in files named `test_*.py` or `*_test.py` for functions whose names begin
with `test_`, calls each one, and reports those that raise an exception. You can also name a file yourself, as
we did with `draft.py`. There is no class to inherit from. [test_first.py](test_first.py) has two tests for
a function that should list each bird once:

```bash
uv run pytest -q lessons/21-testing/test_first.py
```

```text
.F                                                                       [100%]
=================================== FAILURES ===================================
___________________________ test_a_name_appears_once ___________________________

    def test_a_name_appears_once():
        lines = ["robin; 3", "wren; 5", "robin; 2"]
>       assert species(lines) == ["robin", "wren"]
E       AssertionError: assert ['robin', 'wren', 'robin'] == ['robin', 'wren']
E         
E         Left contains one more item: 'robin'
E         Use -v to get more diff

lessons/21-testing/test_first.py:11: AssertionError
```

One dot for a pass, `F` for a failure. The line with `>` failed, and the lines with `E` say why. Plain Python
would only say `AssertionError`. pytest rewrites the `assert` statements of a test file when it loads it, so that
it can show both sides. That is why you need no `assertEqual` and its many relatives.

Write the name as a sentence about behaviour. `test_a_name_appears_once` tells you what broke; `test_species_2`
would not.

Four options cover most days: `-x` stops at the first failure, `-k name` runs the tests whose names match,
`--lf` repeats those that failed last time, and `--pdb` opens the debugger of lesson 22 at the failure.

### One test, many rows, and errors that must happen

[fixed.py](fixed.py) tests the same module. It begins with a table:

```python
@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("robin; 3", ("robin", 3)),
        ("  Robin ;3 ", ("robin", 3)),
        ("grey heron; 1", ("grey heron", 1)),
    ],
)
def test_a_line_becomes_a_bird_and_a_count(line, expected):
    assert parse_line(line) == expected
```

pytest runs this three times and reports each row separately. A loop inside one test would stop at the first
bad row and hide the others. A new case costs one line, which is why you will add it.

For an error, say which one you expect and let pytest do the checking:

```python
def test_a_negative_count_is_refused():
    with pytest.raises(ValueError, match="cannot be negative"):
        parse_line("robin; -3")
```

`pytest.raises` fails when nothing is raised. That is the whole difference from the `try` in the draft. Give it
the narrowest type you can, and a `match`: `pytest.raises(Exception)` is also satisfied by a misspelled name.

```bash
uv run pytest -q --tb=no lessons/21-testing/fixed.py
```

```text
...FFF.F                                                                 [100%]
=========================== short test summary info ============================
FAILED lessons/21-testing/fixed.py::test_a_negative_count_is_refused - Failed...
FAILED lessons/21-testing/fixed.py::test_a_line_without_a_name_is_refused - F...
FAILED lessons/21-testing/fixed.py::test_two_sightings_of_one_bird_are_added
FAILED lessons/21-testing/fixed.py::test_the_server_receives_the_totals - Att...
4 failed, 4 passed in 1.45s
```

`--tb=no` keeps the report short. Three failures are the three faults you know. The fourth is new: `" ; 3"` counts
three birds without a name, and the docstring had not said what should happen. Writing a test makes you ask.

[report_fixed.py](report_fixed.py) repairs the module. We want to try it without changing the lesson, so make a
copy to play in:

```bash
mkdir -p .scratch21
cp lessons/21-testing/{server,draft,fixed}.py .scratch21/
cp lessons/21-testing/report_fixed.py .scratch21/report.py
uv run pytest -q .scratch21/fixed.py
uv run pytest -q --tb=no .scratch21/draft.py
```

```text
........                                                                 [100%]
8 passed in 0.60s
..FF                                                                     [100%]
=========================== short test summary info ============================
FAILED .scratch21/draft.py::test_totals - AssertionError: assert {'robin': 5,...
FAILED .scratch21/draft.py::test_send_report - TypeError: 'Mock' object is no...
2 failed, 2 passed in 0.59s
```

Look at the second result again. The module is right now, and two of the draft's tests go **red**. They defended
the faults. An assistant told to "make the tests pass" will undo the repair in seconds.

### Fixtures, and how long they live

A test often needs something prepared: a folder, a list of volunteers, a database. Write a function with
`@pytest.fixture`, and name it as a parameter of the test. pytest sees the name, calls the function and hands
over the result. If the fixture contains `yield`, the lines after it clean up, as in lesson 13.

Normally each test gets a fresh one. For slow preparation you can ask for one per file with `scope="module"`,
or one per run with `scope="session"`. [test_shared.py](test_shared.py) does this with a list:

```python
@pytest.fixture(scope="module")
def volunteers():
    return ["Ana", "Ben"]


def test_somebody_joins(volunteers):
    volunteers.append("Carla")
    assert len(volunteers) == 3


def test_we_start_with_two(volunteers):
    assert len(volunteers) == 2
```

```bash
uv run pytest -q --tb=line lessons/21-testing/test_shared.py
uv run pytest -q lessons/21-testing/test_shared.py::test_we_start_with_two
```

```text
/workspaces/Modern-Python/lessons/21-testing/test_shared.py:15: AssertionError: assert 3 == 2
1 failed, 1 passed in 7.45s
.                                                                        [100%]
1 passed in 3.51s
```

The second test fails in company and passes alone. It is the shared default list of lesson 05 in other
clothes: both tests hold the same list. Share only what no test changes.

pytest brings useful fixtures of its own. [test_surroundings.py](test_surroundings.py) uses two of them.
`tmp_path` is an empty folder for this one test. `monkeypatch` changes an environment variable, an attribute or
a dictionary entry, and puts everything back when the test ends, also when it fails:

```python
def test_the_address_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("COUNT_SERVER", "https://count.example.org")
    assert server_address() == "https://count.example.org"
```

### The clock is an input

"Days until the count closes" depends on today. If the function calls `date.today()` itself, its test is right
on one day of the year. You might think of replacing `today`:

```bash
uv run pytest -q --tb=line lessons/21-testing/test_surroundings.py
```

```text
/workspaces/Modern-Python/lessons/21-testing/test_surroundings.py:46: TypeError: cannot set 'today' attribute of immutable type 'datetime.date'
1 failed, 5 passed in 2.19s
```

Python does not allow it, because `date` is written in C. The better answer is a change of design: treat the
date as what it is, an input.

```python
def days_left(today):
    """Days until the count closes, on the next 31 January. On that day itself: 0."""
    closing = date(today.year, 1, 31)
    if today > closing:
        closing = date(today.year + 1, 1, 31)
    return (closing - today).days


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 12, 30), 32),
        (date(2027, 1, 31), 0),
        (date(2027, 2, 1), 364),
    ],
)
def test_days_left_looks_forward(today, expected):
    assert days_left(today) == expected
```

Only the outermost layer of the program asks the real clock. The three dates earn their place: without the `if`,
30 December gives -333 and 1 February gives -1, and a test that uses the last day alone passes. Random numbers and
new IDs can be passed in the same way.

### Patching replaces a name, not a function

Sometimes you cannot change the design. Then `unittest.mock.patch` swaps a name for the length of a `with`
block. Which name? [forecast.py](forecast.py) says `from weather import fetch` and calls `fetch(site)`.
[test_where.py](test_where.py) tries both possible places:

```python
def test_patched_where_it_is_defined():
    with patch("weather.fetch", return_value="fog"):
        assert forecast.headline("north bay") == "FOG"


def test_patched_where_it_is_used():
    with patch("forecast.fetch", return_value="fog"):
        assert forecast.headline("north bay") == "FOG"
```

```bash
uv run pytest -q --tb=line lessons/21-testing/test_where.py
```

```text
/workspaces/Modern-Python/lessons/21-testing/test_where.py:8: AssertionError: assert 'REAL WEATHER FOR NORTH BAY' == 'FOG'
1 failed, 1 passed in 1.20s
```

![Step 1: the import gives forecast its own name for the function. Step 2: a test patches one of the two names. Step 3, if it was weather.fetch: the real function is called. Step 3, if it was forecast.fetch: the fake answers.](images/two-names.png)

After `from weather import fetch` there are two names for one function, and `headline` uses the one in
`forecast`. Patching `weather.fetch` changes a name nobody looks at any more. The rule: **patch the name in the
module that uses it.**

Python 3.15 adds a twist. With a lazy import, the module is loaded and the name is filled in at first use.
[forecast_lazy.py](forecast_lazy.py) differs in one word, `lazy from weather import fetch`, and
[test_leak.py](test_leak.py) patches the "wrong" place, `weather.fetch`:

```bash
uv run pytest -q --tb=line lessons/21-testing/test_leak.py
```

```text
/workspaces/Modern-Python/lessons/21-testing/test_leak.py:12: AssertionError: assert 'FOG' == 'REAL WEATHER FOR NORTH BAY'
1 failed, 1 passed in 0.79s
```

The first test passes, so the wrong place seems to work. The second test uses **no patch at all** and still
gets fog. The first use of `fetch` happened inside the `with` block, so Python looked it up there, found the
fake and stored it in `forecast_lazy` for good. `patch` put `weather.fetch` back and knows nothing of the other
name. The fake answers for the rest of the run. With lazy imports, the wrong place does not just miss, it leaks.

### Mocks that say yes to everything

[spelling.py](spelling.py) calls a plain `Mock` and one made from the real class:

```python
loose = Mock()
strict = create_autospec(CountServer, instance=True)
```

```bash
uv run python lessons/21-testing/spelling.py
```

```text
loose.send('north bay', {})        accepted
strict.send('north bay', {})       AttributeError: Mock object has no attribute 'send'
strict.submit('north bay')         TypeError: missing a required argument: 'totals'
strict.submit('north bay', {})     accepted
loose.submit.called_once_with(1)   AttributeError: 'called_once_with' is not a valid assertion. Use a spec for the mock if 'called_once_with' is meant to be an attribute
```

`create_autospec` copies the methods and their parameters from the real class, so a misspelled method or a
missing argument fails. `patch("forecast.fetch", autospec=True)` does the same for a patched name. Plain mocks refuse
only names that look like misspelled assertions, as the last line shows.

`fixed.py` uses a fake instead. A fake can drift away from the real class, so a second test compares the two:

```python
class FakeServer:
    """Remembers what it was given. It never calls the real server."""

    def __init__(self, accepted):
        self.accepted = accepted
        self.received = []

    def submit(self, site, totals):
        self.received.append((site, totals))
        return {"accepted": self.accepted}


def test_the_fake_is_called_like_the_real_server():
    assert list(signature(FakeServer.submit).parameters) == list(signature(CountServer.submit).parameters)
```

It does not inherit from `CountServer`, because every method you forget to replace would then reach the real server.
The test sends three lines with two species and lets the fake accept **one**. Three different numbers show which of
them the function returns.

A mock checks **how** the code talks to its neighbour. A fake checks **what comes of it**, and survives a change of
the inside. Prefer a fake for something you own, and a mock with a spec for the outermost edge.

### Let a tool look for the input

You test the inputs you thought of. The fault sits in the one you did not. Hypothesis turns this round: you
state a rule, it invents the inputs. [test_shares.py](test_shares.py) contains a function you will see in many
reports:

```python
def shares(counts):
    """Each bird's share of the total, in whole per cent."""
    total = sum(counts.values())
    return {bird: round(100 * count / total) for bird, count in counts.items()}
```

Three robins and one wren give 75 and 25, and an example test passes. The rule is that shares add up to 100:

```python
birds = st.sampled_from(["robin", "wren", "owl", "heron"])
some_counts = st.dictionaries(birds, st.integers(1, 1000), min_size=1)


@given(some_counts)
def test_plain_shares_add_up(counts):
    assert sum(shares(counts).values()) == 100
```

```bash
uv run pytest -q lessons/21-testing/test_shares.py | grep -E "case:|counts=|: assert|passed"
```

```text
E       AssertionError: assert 99 == 100
E       Failing test case: test_plain_shares_add_up(
E           counts={'robin': 1, 'wren': 1, 'owl': 1},
1 failed, 2 passed in 3.88s
```

Three birds, one of each: 33 + 33 + 33 is 99. Hypothesis first stumbles over something large and messy, then
**shrinks** it to the smallest case that still fails. The repaired version, `fair_shares`, hands the missing points to the birds with the largest
remainders, and the rule holds.

A search covers only what the strategy offers. `some_counts` begins at 1. Let it begin at 0, a normal report, and
`shares` divides by zero when no bird was seen. So `fair_shares` is tested with `any_counts`, which includes zeros and
an empty report, and its rule says what happens then: `100 if total else 0`.

Good rules to look for: writing and reading back gives the original; the order of the input does not matter; the
fast version agrees with the slow one. Do not repeat the calculation. That would be `test_totals` again.

### Coverage, and breaking the code by hand

Coverage tells you which lines **no** test has touched. That is all it knows. The draft reached 100 per cent with
three broken functions, also with `--cov-branch`, which asks whether each `if` went both ways. Use the figure to find
holes, never as a goal: an assistant told to reach 90 per cent will reach it.

The question "would a test notice?" has a direct answer. Break something and look. In the copy we made, let
`parse_line` refuse a count of zero as well:

```bash
sed -i 's/count < 0/count <= 0/' .scratch21/report.py
uv run pytest -q .scratch21/fixed.py
```

```text
........                                                                 [100%]
8 passed in 0.96s
```

Nothing notices. Our good tests have a hole: nobody wrote down that zero is allowed, and "we looked and saw no
wren" is a normal report. Add the row and try again:

```bash
sed -i '/grey heron; 1/a\        ("wren; 0", ("wren", 0)),' .scratch21/fixed.py
uv run pytest -q --tb=line .scratch21/fixed.py
rm -r .scratch21 .coverage
```

```text
E   ValueError: a count cannot be negative: 'wren; 0'
1 failed, 8 passed in 2.85s
```

This is mutation testing by hand: turn `<` into `<=`, a plus into a minus, delete a line, return early.

### Tests that change their mind

[test_order.py](test_order.py) collects names in a set and compares the result with a list. Run it with two
different seeds:

```bash
PYTHONHASHSEED=1 uv run pytest -q --tb=line lessons/21-testing/test_order.py
PYTHONHASHSEED=2 uv run pytest -q --tb=line lessons/21-testing/test_order.py
```

```text
1 passed in 0.53s
/workspaces/Modern-Python/lessons/21-testing/test_order.py:6: AssertionError: assert ['wren', 'robin'] == ['robin', 'wren']
1 failed in 0.75s
```

Python scrambles the hashes of text at every start, for security, so the order of a set of names differs from run
to run. The usual reaction, "run it again", trains everybody to ignore red. Look for the source: the order of a set,
the clock, `sleep` with a guess, shared data, the network. Here, `sorted(...)` is enough.

### Tests as the specification

Tests are the most precise prompt there is. Turn the order round: write the names and the table yourself, then
let the assistant write the function.

> Write `parse_line` so that the tests in fixed.py pass. Do not change the tests. If two of them contradict each
> other, or a case is missing, stop and tell me.

Keep one case back and try it afterwards. Code written to satisfy visible tests sometimes satisfies only those.
If the assistant writes both, read the tests **first**. They are the part you sign.

## Let the tools find it

Ruff has a family of rules for pytest:

```bash
uv run ruff check --isolated --select PT --output-format concise lessons/21-testing/draft.py
uv run ty check --output-format concise lessons/21-testing/report.py
```

```text
lessons/21-testing/draft.py:18:9: PT017 Found assertion on exception `error` in `except` block, use `pytest.raises()` instead
Found 1 error.
lessons/21-testing/report.py:23:14: error[missing-attribute] Object of type `CountServer` has no attribute `send`
Found 1 diagnostic
```

The linter finds the first fault. The type checker finds the third in the module itself, so run it before you write
tests. No tool finds the second. "The expected value repeats the mistake" takes a reader.

pytest itself warns about one more classic, `assert (total == 5, "wrong total")`. The brackets make a tuple, a
tuple with something in it counts as true, and the test always passes.

## Design guidance

- **Get the expected value from outside:** by hand, from the specification, from a slower method you trust.
- **Test behaviour through the front door.** A test that knows the private helpers breaks at every tidy-up.
- **Push the clock, chance, files and network to the edge,** and pass their results in as ordinary values.
- **For every repaired bug, first write the test that fails.** Seeing it red is the proof that it works.

Settings go into `pyproject.toml`, since pytest 9 in the table `[tool.pytest]`; the older name
`[tool.pytest.ini_options]` still works.

## Reviewing AI-written tests

1. For each test: which fault in the code would turn it red? If you cannot name one, delete it or repair it.
2. Where does the expected value come from? Is there a loop or a formula in the test?
3. Is there an `assert` that may never run, in an `except`, an `if`, or a loop over a list that may be empty?
4. Does each mock have a spec, and is each name patched where it is used?
5. Break the function in one place and run them. This takes a minute and settles most arguments.

A follow-up prompt that names a property to prove: *"For each test, give me a one-line change to report.py that
makes this test, and as few others as possible, fail. If there is none, say so and replace the test."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| `no tests ran` | The file or the function has the wrong name | `test_*.py`, and functions that start with `test_` |
| Passes alone, fails in the full run | Something shared: a wide fixture, a module variable, a leaked patch | Fresh data per test |
| The patch has no effect | The name was patched where it is defined | Patch it in the module that uses it |
| A fake answers in tests that use none | A lazy import was filled in during a patch | Patch at the point of use |
| Tests go red after a correct repair | They had copied the fault | Compare them with the specification |
| `fixture 'x' not found` | A misspelled parameter, or a fixture that lives in another file | Put shared fixtures in `conftest.py` |

## Break it, then fix it

[broken.py](broken.py) writes to every volunteer who has not reported yet, and to nobody else. Its test passes:

```bash
uv run pytest -q lessons/21-testing/broken.py
```

```text
.                                                                        [100%]
1 passed in 0.45s
```

The function is wrong. Read the test and find out what it does **not** look at. Repair the test first, watch it
fail, and only then repair the function.

<details>
<summary>Hint</summary>

One message was sent. Who got it?

</details>

<details>
<summary>Solution</summary>

The test counts messages and never looks at the address. With one volunteer who has reported and one who has not,
the right function and its exact opposite both send one message. Give the mock a spec, use two late volunteers, so
that right and opposite also differ in number, and compare all calls:

```python
from unittest.mock import call, create_autospec


def test_late_volunteers_are_reminded():
    mailer = create_autospec(Mailer, instance=True)
    volunteers = [
        {"email": "ana@example.org", "reported": True},
        {"email": "ben@example.org", "reported": False},
        {"email": "carla@example.org", "reported": False},
    ]
    remind(volunteers, mailer)
    text = "Please send us your bird count"
    assert mailer.send.call_args_list == [call("ben@example.org", text), call("carla@example.org", text)]
```

It fails and names Ana. Now repair the function with `if not person["reported"]`, and it passes.

</details>

## The story so far

The report module adds up, refuses what it should refuse and talks to the real server. Its tests know why they
exist. But tests answer questions you have thought of. When the program misbehaves in a way nobody expected, you need
to see what it is doing. That is lesson 22.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Plain example tests | Easy to read, exact | Only the cases you thought of |
| Property-based tests | Finds what you did not think of | Slower, and rules are harder to invent |
| Mock with a spec | Small, no code to maintain | Knows how the code calls, not whether it works |
| Fake | Survives changes of the inside | A little program of its own |
| A coverage target | Shows untouched code | Invites tests that check nothing |

## Check yourself

**1. `expected = [parse_line(line) for line in lines]` stands in a test for a function that uses `parse_line`. What
is the danger?**

<details>
<summary>Answer</summary>

If `parse_line` is wrong, the expected value is wrong in the same way, and the test passes. Write the expected
list out.

</details>

**2. Module `export` says `from clock import now`. Which name do you patch?**

<details>
<summary>Answer</summary>

`export.now`. That is the name the code looks up. `clock.now` would be right if the module said `import clock` and
called `clock.now()`.

</details>

**3. Coverage rises from 70 to 95 per cent after an assistant "improves the tests". What do you know now?**

<details>
<summary>Answer</summary>

More lines run without raising an exception. Whether anybody checks their results is a different question. Break
three of the newly covered lines and see.

</details>

**4. You repair a bug and two old tests fail. What now?**

<details>
<summary>Answer</summary>

Read them against the specification. Either your repair broke something, or these tests had written the bug down as
correct. Do not edit either side until you know which.

</details>

## Key points

- A test is worth something if you can name the fault that makes it fail.
- The expected value must not come from the code under test, or from a copy of it.
- Expect errors with `pytest.raises`, not with `try`.
- Patch the name where it is used. With lazy imports, the wrong place leaks into other tests.
- Give every mock a spec, or use a fake and compare its signature with the real class.
- Coverage finds code nobody ran. Breaking the code finds tests nobody needs.

## Read more

- [pytest: how to write and report assertions](https://docs.pytest.org/en/stable/how-to/assert.html)
- [pytest: fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- [unittest.mock: where to patch](https://docs.python.org/3/library/unittest.mock.html#where-to-patch)
- [Hypothesis documentation](https://hypothesis.readthedocs.io/en/latest/)
- [PEP 810: explicit lazy imports](https://peps.python.org/pep-0810/)

To check everything in this lesson automatically: `bash lessons/21-testing/verify.sh`

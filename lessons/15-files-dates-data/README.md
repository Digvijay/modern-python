# 15. Files, dates and data: check everything at the border

[Previous: Decorators](../14-decorators/README.md) | [Course home](../../README.md) | [Next: HTTP and validation](../16-http-validation/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 06, 12 and 13

**After this lesson you can** read and write text, CSV, JSON and TOML without losing characters or rows; explain why a
file needs an encoding and a time needs a zone; calculate with dates across a clock change; and clean messy data so that
you can say afterwards what was rejected, and why.

## In plain words

At an airport every traveller passes a desk. The officer looks at the passport, asks the questions that the passport
does not answer, and enters the person in the system in one fixed form. Behind the desk nobody asks for papers again.
Everybody inside has been checked once, and all records look the same.

The desk has two duties that are easy to forget. An officer who cannot read a name does not leave out the difficult
letters and wave the person through. And somebody who is turned away gets a reason and a line in the book. "Three people
did not arrive" is no use to anybody; "row five, date unreadable" is.

Files are your travellers. Whatever comes from outside carries text written by somebody else, under rules you have to
know: which alphabet, which order of day and month, whose clock. Ask at the desk, convert there, and let only proper
values in. Most of the strange data found deep inside a program came through a border where nobody asked.

## Words you will meet

| Word | Meaning |
|---|---|
| Byte | A number from 0 to 255; the only thing a file contains |
| Encoding | The rule that turns text into bytes and back, such as UTF-8 |
| Byte order mark | Three invisible bytes that some programs put in front of UTF-8 text |
| CSV | Text with one record per line and commas between the fields |
| Path | The name and place of a file, as an object from `pathlib` |
| Naive datetime | A date and time without a time zone |
| Aware datetime | A date and time that knows its zone, so that it means one exact moment |
| UTC | The common reference time, without summer time |
| Offset | The difference from UTC at one moment: `+02:00` |
| ISO 8601 | The standard way to write dates as text: `2026-06-14T05:40:00+02:00` |

## The problem

The volunteers of the bird count send a file from a program that was written twenty years ago. Names come out with
letters missing. One heron was seen in March, though the count is in June. The website lists a nightjar at a quarter past
eleven at night; the volunteer says it was a quarter past nine.

None of this caused an error. Every value was a proper string, a proper date, a proper number. They were only not the
ones the volunteer had written.

## The first draft

The prompt:

> The volunteers' sightings come as a CSV export from an old program. Clean them up: bring the dates into one format,
> convert the times to UTC, leave out broken rows, and print JSON for the website.

The answer, from [draft.py](draft.py):

```python
FORMATS = ["%Y-%m-%d %H:%M", "%m/%d/%Y %H:%M", "%d/%m/%Y %H:%M"]


def parse_time(text):
    """Try the known formats in turn."""
    for pattern in FORMATS:
        try:
            return datetime.strptime(text, pattern).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise ValueError(f"unknown date format: {text}")


def clean(path):
    rows = []
    with open(path, encoding="utf-8", errors="ignore") as file:
        for row in csv.DictReader(file):
            try:
                row["when"] = parse_time(row["when"]).isoformat()
                row["count"] = int(row["count"])
            except ValueError:
                continue
            rows.append(row)
    return rows
```

It uses the `csv` module, an explicit encoding, and times with a zone. Much of it is exactly what good guides recommend.
This is the export, [volunteers.csv](volunteers.csv). The volunteers live in Sweden, and the old program writes the day
first. (If your editor shows odd signs in the names, that belongs to the story.)

```text
site,observer,when,bird,count
north bay,"Lind, Ana",2026-06-14 05:40,robin,3
old mill,Zoë Müller,14/06/2026 21:15,nightjar,2
south marsh,Björn Ek,03/06/2026 06:10,heron,1
south marsh,Björn Ek,15/06/2026 06:20,heron,four
north bay,Zoë Müller,2026-06-14 05:55,wren,
```

```bash
uv run python lessons/15-files-dates-data/draft.py lessons/15-files-dates-data/volunteers.csv
```

```text
{"site": "north bay", "observer": "Lind, Ana", "when": "2026-06-14T05:40:00+00:00", "bird": "robin", "count": 3}
{"site": "old mill", "observer": "Zo Mller", "when": "2026-06-14T21:15:00+00:00", "bird": "nightjar", "count": 2}
{"site": "south marsh", "observer": "Bjrn Ek", "when": "2026-03-06T06:10:00+00:00", "bird": "heron", "count": 1}
```

Compare the output with the file, line by line. How many faults can you find? In a file of ten thousand rows, which of
them would you have noticed?

<details>
<summary>What is wrong with it</summary>

1. **`errors="ignore"` deletes letters.** The file is not UTF-8. Instead of reporting that, the draft drops each byte it
   cannot read, and Zoë Müller becomes "Zo Mller".
2. **The format list guesses.** `03/06/2026` fits the month-first pattern, so 3 June becomes 6 March. `14/06/2026` does
   not fit, falls through to the next pattern, and is right. In one and the same column, some rows are read one way and
   some the other.
3. **`replace(tzinfo=timezone.utc)` does not convert.** It writes "UTC" on a time from a Swedish watch. Every time on the
   website is two hours off.
4. **Rejected rows vanish.** Five rows went in and three came out. Nobody is told.
5. **One short row stops the import.** If a line ends early, `DictReader` fills the missing fields with `None`. Then `strptime`
   raises a `TypeError`, which `except ValueError` does not catch, and all good rows are lost. This file has no such line. The
   next one may.

</details>

## How it works

### Paths are objects

A path is more than a string: it has a name, an ending and a folder. `pathlib` knows these parts, and `/` joins paths with
the right separator for your system. From [paths.py](paths.py):

```python
report = Path("reports") / "2026" / "north-bay.csv"
print(report)
print("name:", report.name, "| stem:", report.stem, "| suffix:", report.suffix, "| parent:", report.parent)
print("as JSON:", report.with_suffix(".json"))
print("a trap:", Path("reports") / "/2026")

here = Path(__file__).parent
print("CSV files next to this program:", [path.name for path in sorted(here.glob("*.csv"))])
```

```bash
uv run python lessons/15-files-dates-data/paths.py
```

```text
reports/2026/north-bay.csv
name: north-bay.csv | stem: north-bay | suffix: .csv | parent: reports/2026
as JSON: reports/2026/north-bay.json
a trap: /2026
CSV files next to this program: ['awkward.csv', 'volunteers.csv']
```

Two details to keep. If the right-hand side starts with a slash, it **replaces** everything before it. That matters when
the right-hand side comes from a user (lesson 24). And a relative path starts at the folder you run the command from, not
at the folder of the program. `Path(__file__).parent` is the way to find files that lie next to the code.

For small files, `path.read_text()` and `path.write_text(text)` do everything in one call.

### Text needs an encoding

A file contains bytes. Which letter a byte stands for is an agreement, and the file does not say which one was used. From
[encodings.py](encodings.py), first the same name in two encodings, and then the volunteers' file read in different ways:

```bash
uv run python lessons/15-files-dates-data/encodings.py
```

```text
utf-8:  b'Zo\xc3\xab'
cp1252: b'Zo\xeb'
'utf-8' codec can't decode byte 0xeb in position 88: invalid continuation byte
ignore:        Zo Mller
replace:       Zo� M�ller
cp1252:        Zoë Müller
the reverse:   ZoÃ«
byte order mark: ['\ufeffsite', 'count']
utf-8-sig:       ['site', 'count']
```

UTF-8 needs two bytes for `ë`. The old Windows encoding `cp1252` needs one, and that one is not legal UTF-8. So Python
raises a `UnicodeDecodeError`. That error is a gift: it proves that your assumption is wrong. Assistants often "fix" it
with `errors="ignore"`, which makes the error go away and the letters with it. The right answer is to find out the real
encoding from whoever made the file.

The reverse mistake seldom raises anything. Nearly every byte means something in `cp1252`, so UTF-8 text read that way gives `ZoÃ«`. When
you see such pairs of odd letters, UTF-8 was read as something else.

Since **Python 3.15, UTF-8 is the default** for `open`, `read_text` and `write_text` on every system. In earlier versions
the default came from the computer's settings, so a script that worked on Linux could fail on Windows. Still write
`encoding="utf-8"` in code that somebody may run with an older Python. If you need the computer's own encoding, say
`encoding="locale"`.

The last two lines show a trap from spreadsheets. Some programs put a byte order mark in front of the text. It is
invisible in an editor, and it sticks to the first column name: `row["site"]` raises a `KeyError` although you can see the
column. `encoding="utf-8-sig"` removes it, and does no harm when it is absent.

### CSV is not "split at the commas"

Fields may contain commas, quotation marks and even line breaks, if they stand in quotes. From
[csv_rules.py](csv_rules.py):

```python
line = 'north bay,"Lind, Ana",3,"wet\r\nand ""very"" windy"\r\n'
print("split: ", line.split(","))
print("csv:   ", next(csv.reader(io.StringIO(line, newline=""))))
```

The second half of the program writes two rows, first as recommended, and then as `open(path, "w")` does it on Windows:

```bash
uv run python lessons/15-files-dates-data/csv_rules.py
```

```text
split:  ['north bay', '"Lind', ' Ana"', '3', '"wet\r\nand ""very"" windy"\r\n']
csv:    ['north bay', 'Lind, Ana', '3', 'wet\r\nand "very" windy']
newline="":   b'robin,3\r\nwren,2\r\n'
on Windows:   b'robin,3\r\r\nwren,2\r\r\n'
read back:    [['robin', '3'], [], ['wren', '2'], []]
```

`split` gives five fields instead of four, and the count is suddenly in another column.

The rest is about line ends. Unix ends a line with `\n`, Windows with `\r\n`. In text mode Python translates them: `\r\n`
becomes `\n` when reading, and `\n` becomes the system's own form when writing. The `csv` module writes `\r\n` itself. On
Windows the translation then adds a second `\r`, and the file gets an empty row after each real one. So **always open CSV
files with `newline=""`**, for reading and for writing. It means "no translation, please".

Everything in a CSV file is text. `row["count"]` is `"3"`, and `"3" * 2` is `"33"`. `csv.DictReader` gives you a dictionary
per row, named after the header. That is safer than counting columns.

### JSON: what goes in is not what comes out

JSON has objects, lists, text, numbers, `true`, `false` and `null`. Python has more, so something has to give. From
[json_limits.py](json_limits.py):

```python
before = {"sites": ("bay", "mill"), "per_day": {14: 9, 15: 12}, "mean": float("nan")}
text = json.dumps(before)
print(text)
print(json.loads(text))
print("the same as before:", json.loads(text) == before)

for value in ({"day": date(2026, 6, 14)}, {"birds": {"robin"}}):
    try:
        json.dumps(value)
    except TypeError as error:
        print(error, *error.__notes__, sep=", ")
print(json.dumps({"day": date(2026, 6, 14)}, default=str))
```

```bash
uv run python lessons/15-files-dates-data/json_limits.py
```

```text
{"sites": ["bay", "mill"], "per_day": {"14": 9, "15": 12}, "mean": NaN}
{'sites': ['bay', 'mill'], 'per_day': {'14': 9, '15': 12}, 'mean': nan}
the same as before: False
Object of type date is not JSON serializable, when serializing dict item 'day'
Object of type set is not JSON serializable, when serializing dict item 'birds'
{"day": "2026-06-14"}
```

- Tuples come back as lists.
- **Keys become text.** After loading, `per_day[14]` is a `KeyError`. No warning is given.
- `NaN` is not legal JSON. Python writes it anyway, and other programs refuse the file. `allow_nan=False` turns that into
  an error on your side, where you can still do something.
- Dates and sets raise a `TypeError`. The note that says where they are is there since Python 3.14. Convert them yourself,
  with `value.isoformat()` and `sorted(...)`. `default=str` converts **anything** nobody thought of, including things that
  should not be in the file.

`ensure_ascii=False` keeps `ë` readable instead of writing `\u00eb`. Both are correct JSON. For checking the shape of JSON
that comes from outside, lesson 16 uses pydantic.

### TOML for settings

People edit settings by hand, and JSON has no comments. TOML has, and it knows dates. `tomllib` reads it.
[settings.toml](settings.toml) contains among other things `season = { first = 2026-06-01, last = 2026-06-30 }`, and
[read_settings.py](read_settings.py) loads it:

```python
with Path(__file__).with_name("settings.toml").open("rb") as file:
    settings = tomllib.load(file)
```

```bash
uv run python lessons/15-files-dates-data/read_settings.py
```

```text
{'first': datetime.date(2026, 6, 1), 'last': datetime.date(2026, 6, 30)}
05:30:00 400
```

Open the file with `"rb"`, for bytes: TOML is always UTF-8, and `tomllib` decodes it itself. There is no function for
writing TOML in the standard library.

### Large files and temporary files

`read_text()` puts the whole file in memory. For a large one, loop over the open file, or over a `csv.DictReader`, and
handle one row at a time. Lesson 12 measures the difference. Results that take long to produce belong in a file beside the
target that is renamed at the end, as lesson 13 shows.

For files that only live for a moment, use [temporary.py](temporary.py)'s pattern:

```python
with TemporaryDirectory(prefix=".scratch-", dir=".") as folder:
    note = Path(folder) / "note.txt"
    note.write_text("only for a moment\n", encoding="utf-8")
    print("inside: ", note.exists())
print("outside:", note.exists())
```

```bash
uv run python lessons/15-files-dates-data/temporary.py
```

```text
inside:  True
outside: False
```

The folder gets a name that nobody else uses, and it disappears with everything in it, after an exception as well. Without
`dir`, it is made in the system's folder for temporary files. Never invent a fixed name such as `temp.csv`: two runs at
the same time would write into each other's file.

### A time without a zone is not a moment

"Fourteenth of June, twelve o'clock" happens at different moments in Stockholm and in Tokyo. A Python `datetime` without a
`tzinfo` is called naive. One with it is aware. From [naive_aware.py](naive_aware.py):

```python
naive = datetime(2026, 6, 14, 12, 0)
aware = datetime(2026, 6, 14, 12, 0, tzinfo=UTC)
print("naive:", naive, "| aware:", aware)
print("equal?", naive == aware)
try:
    print(naive < aware)
except TypeError as error:
    print("TypeError:", error)

print("same moment:", aware.astimezone(ZoneInfo("Europe/Stockholm")), "| equal?", end=" ")
print(aware == aware.astimezone(ZoneInfo("Europe/Stockholm")))
print("this computer thinks the naive one is", naive.astimezone(UTC))
```

The variable `TZ` tells a program on Linux in which zone the computer stands. Run the same program in two places:

```bash
TZ=Europe/Stockholm uv run python lessons/15-files-dates-data/naive_aware.py
echo
TZ=Asia/Tokyo uv run python lessons/15-files-dates-data/naive_aware.py | tail -n 1
```

```text
naive: 2026-06-14 12:00:00 | aware: 2026-06-14 12:00:00+00:00
equal? False
TypeError: can't compare offset-naive and offset-aware datetimes
same moment: 2026-06-14 14:00:00+02:00 | equal? True
this computer thinks the naive one is 2026-06-14 10:00:00+00:00

this computer thinks the naive one is 2026-06-14 03:00:00+00:00
```

`<` refuses to compare the two kinds. `==` answers `False` without complaint, which is worse: a search for "the same time"
finds nothing. And the last line depends on where the computer stands. Code like this is right on your laptop and wrong on
the server, which usually runs in UTC.

`datetime.utcnow()` gives exactly such a naive value: the time in UTC, without saying so. It is deprecated since Python
3.12 and gives a `DeprecationWarning`. Older example code is full of it, so assistants still write it. Use
`datetime.now(UTC)`.

To attach a zone and to convert are two different operations:

| You have | You write | What happens |
|---|---|---|
| A naive time, and you know its zone | `time.replace(tzinfo=ZONE)` | The clock reading stays, the label is added |
| An aware time, and you want another zone | `time.astimezone(UTC)` | The moment stays, the clock reading changes |

The draft used the first where it needed the first **and then** the second.

### Two nights a year break your arithmetic

A volunteer counts owls from ten in the evening until six in the morning. How long is that? We tried it for the two nights
in which the clocks change. From [clock_change.py](clock_change.py):

```python
def show(start, end):
    print(f"{start:%d %B %H:%M} to {end:%d %B %H:%M}")
    print("  end - start:       ", end - start)
    print("  the same, in UTC:  ", end.astimezone(UTC) - start.astimezone(UTC))
```

```bash
uv run python lessons/15-files-dates-data/clock_change.py
```

```text
28 March 22:00 to 29 March 06:00
  end - start:        8:00:00
  the same, in UTC:   7:00:00
24 October 22:00 to 25 October 06:00
  end - start:        8:00:00
  the same, in UTC:   9:00:00
a time that never was: 2026-03-29 02:30:00+01:00 -> 2026-03-29 03:30:00+02:00
a time that came twice: 00:30:00 and 01:30:00 in UTC
tomorrow, same time: 2026-03-29 22:00:00+02:00
24 hours later:      2026-03-29 23:00:00+02:00
```

Both times are aware, with a proper zone. Still, `end - start` is wrong by an hour. When both have **the same** `tzinfo`
object, Python subtracts the clock readings and ignores the zone. That is documented, and few people know it.
Addition works the same way: `+ timedelta(days=1)` means "tomorrow at the same time on the clock", which that night is 23
hours later.

So decide which question you are asking. For **elapsed time**, convert to UTC first. For **calendar** questions such as
"every day at seven", stay in the local zone.

In spring half past two did not exist, and Python accepts it anyway. In autumn it came twice. `fold=1` selects the second
one. The offsets of `fold=0` and `fold=1` differ in exactly these two cases, which gives a short test for both. If the moment
matters, ask for the offset together with the time.

### Dates as text

Write dates in the ISO form, and only in that form. From [formats.py](formats.py):

```bash
uv run python lessons/15-files-dates-data/formats.py
```

```text
isoformat: 2026-06-14T03:40:00+00:00
read back: True
'2026-06-14'       2026-06-14 00:00:00
'20260614T0340Z'   2026-06-14 03:40:00+00:00
'14/06/2026'       ValueError: Invalid isoformat string: '14/06/2026'
'2026-6-14'        ValueError: Invalid isoformat string: '2026-6-14'
```

`isoformat()` writes it and `datetime.fromisoformat()` reads it, with a `Z` for UTC as well. A date without a time becomes
midnight, and naive. For any other form use `strptime` with **one** pattern that you know to be right. Never try patterns
in turn when more than one can fit. Since Python 3.15, `strptime` also refuses a pattern with a day but no year. It used to
assume 1900, a year without a 29 February.

For storage there are two simple rules:

- **Something that has happened:** store it in UTC. ISO text in UTC also sorts correctly as text.
- **Something planned for a place:** store the local time and the name of the zone, `Europe/Stockholm`. If the rules for
  summer time change, "nine o'clock at the village hall" is still nine o'clock.

An offset such as `+02:00` is not a zone. It says how the clock stood at one moment, not what it does in winter.

### The repaired script

![Five steps. A file arrives as bytes. Decoding needs the encoding. Splitting into fields needs the rules of CSV. Converting needs the date order and the time zone. Then a row is accepted with real values, or rejected with its line number and a reason.](images/at-the-border.png)

[fixed.py](fixed.py) asks those questions one after the other. Two functions decide about a single row:

```python
def parse_time(text: str) -> datetime:
    """Read ISO order, or the day-first order of the old program. Return UTC."""
    pattern = "%d/%m/%Y %H:%M" if "/" in text else "%Y-%m-%d %H:%M"
    local = datetime.strptime(text, pattern).replace(tzinfo=ZONE)
    if local.utcoffset() != local.replace(fold=1).utcoffset():
        raise ValueError(f"{text}: the clocks changed, so this time never was, or came twice")
    return local.astimezone(UTC)


def clean_row(row: dict[str, str]) -> dict[str, str | int]:
    """Return the row with real values, or raise ValueError with the reason."""
    if None in row:
        raise ValueError("too many fields")
    if empty := [name for name in COLUMNS if not row[name].strip()]:
        raise ValueError(f"nothing in {', '.join(empty)}")
    count = row["count"].strip()
    if not (count.isascii() and count.isdigit()):
        raise ValueError(f"{count!r} is not a count")
    return {**row, "when": parse_time(row["when"]).isoformat(), "count": int(count)}
```

The loop keeps a list of what it turned away:

```python
        reader = csv.DictReader(file, restval="", strict=True)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"unexpected header: {reader.fieldnames}")
        for row in reader:
            try:
                rows.append(clean_row(row))
            except (ValueError, OverflowError) as error:
                rejected.append(f"line {reader.line_num}: {error}")
```

```bash
uv run python lessons/15-files-dates-data/fixed.py lessons/15-files-dates-data/volunteers.csv
```

```text
{"site": "north bay", "observer": "Lind, Ana", "when": "2026-06-14T03:40:00+00:00", "bird": "robin", "count": 3}
{"site": "old mill", "observer": "Zoë Müller", "when": "2026-06-14T19:15:00+00:00", "bird": "nightjar", "count": 2}
{"site": "south marsh", "observer": "Björn Ek", "when": "2026-06-03T04:10:00+00:00", "bird": "heron", "count": 1}
3 rows accepted, 2 rejected
  line 5: 'four' is not a count
  line 6: nothing in count
```

`restval=""` gives a short row empty text in place of `None`. `DictReader` puts surplus fields under the key `None`, which
explains the odd-looking `None in row`. [awkward.csv](awkward.csv) has six rows: one short, one too long, a count of -4, two
times from the nights of the clock change, and a good one at the end. The draft first, then the repaired version:

```bash
uv run python lessons/15-files-dates-data/draft.py lessons/15-files-dates-data/awkward.csv 2>&1 | tail -n 1
echo
uv run python lessons/15-files-dates-data/fixed.py lessons/15-files-dates-data/awkward.csv
```

```text
TypeError: strptime() argument 1 must be str, not None

{"site": "old mill", "observer": "Ana", "when": "2026-06-14T03:30:00+00:00", "bird": "wren", "count": 6}
1 rows accepted, 5 rejected
  line 2: nothing in when, bird, count
  line 3: too many fields
  line 4: '-4' is not a count
  line 5: 2026-03-29 02:30: the clocks changed, so this time never was, or came twice
  line 6: 2026-10-25 02:30: the clocks changed, so this time never was, or came twice
```

`reader.line_num` is the line in the file, so the volunteer can find the row. Accepted plus rejected equals the rows that came
in; print that sum every time. If the header is wrong, a quotation mark is never closed, or a byte does not fit the encoding, no
row can be trusted, and the script refuses the **whole file**. What it still does not see is a legal but unlikely value. A check
against the season in `settings.toml` would have caught the heron in March.

### When a dataframe library is the right tool

Libraries such as pandas and Polars hold a table in memory, column by column. They are excellent for questions about whole
columns: join two tables, average per site and week, draw a chart. They are a large dependency for a script that checks each
row, and they do not remove the questions of this lesson. A dataframe reader also needs the encoding, the date order and the zone, and if you do not say
them, it guesses. A reasonable division: check at the border with plain code, analyse with a dataframe.

## Let the tools find it

```bash
uv run ruff check --isolated --select DTZ,B,S,PLW --output-format concise lessons/15-files-dates-data/draft.py lessons/15-files-dates-data/naive_aware.py
```

```text
lessons/15-files-dates-data/naive_aware.py:4:9: DTZ001 `datetime.datetime()` called without a `tzinfo` argument
Found 1 error.
```

The `DTZ` rules find naive times, `now()` without a zone, and `utcnow()`. Switch them on in every project that handles
times. The draft passes: each of its values has a zone, only the wrong one. No tool knows where the volunteers live, which
encoding an old program used, or that 03/06 means June. If you develop with a Python older than 3.15,
`python -X warn_default_encoding` reports each `open` without an encoding.

What finds these faults is a sample of real data with awkward rows, and a comparison of what came in with what went out.

## Design guidance

- **Convert at the edge.** Inside the program use `date`, `datetime`, `int` and `Path`, not their text.
- **Aware everywhere, UTC inside, local for people.** Convert for display as the last step.
- **Give the clock as an argument.** A function with a parameter `now` can be tested at midnight and on 29 February.
- **Write down the agreement** on a file: encoding, separator, date order, zone. Put it in the settings, not in the code.
- **Reject with line number, value and reason.** Decide how many rejected rows are too many, and stop then.
- **Keep the original file.** Cleaning rules change; you will want to run them again.
- **Do not repair silently.** Turning "four" into 4 may be fine, if the report says so.

## Reviewing AI-written data code

1. Which encoding, and who said so? Is there an `errors="ignore"` or `errors="replace"`?
2. Is there a list of date formats that is tried in turn? Which values fit two of them?
3. For each `datetime`: where does its zone come from? Is it attached, or converted?
4. Is there a subtraction of two local times?
5. CSV opened with `newline=""`? Any `split(",")`?
6. Rows in, rows out, rows rejected: does the program print all three?

Awkward values get further than general wishes: *"Add tests with these inputs: a name with ë in cp1252, the date 03/06/2026, a
sighting at 02:30 on the night of the clock change, a count of -4, and a row that ends after two fields. For each one, assert the exact output or
the exact reason for rejecting it."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| `UnicodeDecodeError: 'utf-8' codec can't decode byte` | The file has another encoding | Find out which; pass `encoding=` |
| `ZoÃ«` instead of `Zoë` | UTF-8 was read as cp1252 | `encoding="utf-8"` |
| `KeyError: 'site'`, though the column is there | A byte order mark on the first name | `encoding="utf-8-sig"` |
| Empty rows between the rows, on Windows | CSV opened without `newline=""` | Add it when reading and writing |
| Dates up to the 12th are wrong, later ones right | Month-first tried before day-first | One known pattern |
| All times are off by the same one or two hours | `replace(tzinfo=...)` where a conversion was needed | `replace` with the real zone, then `astimezone(UTC)` |
| A night is 8 hours long, but should be 7 or 9 | Local times subtracted | Convert both to UTC first |
| `ZoneInfoNotFoundError` on Windows | The system has no list of time zones | Add the package `tzdata` |
| `TypeError: strptime() argument 1 must be str, not None` | A CSV row with too few fields | `restval=""`, then reject empty fields |
| `KeyError: 14` after loading JSON | Number keys became text | Convert keys with `int` after loading |

## Break it, then fix it

Who saw the first bird of the day? Two countries sent their times, each with the correct offset. [broken.py](broken.py)
sorts them:

```bash
uv run python lessons/15-files-dates-data/broken.py
```

```text
2026-06-14T04:40:00+01:00 Ben, near Leeds
2026-06-14T05:10:00+02:00 Ana, near Malmö
2026-06-14T06:05:00+02:00 Zoë, near Uppsala
first: Ben, near Leeds
```

Ben did not see the first bird. Find out who did, and by how many minutes. Then repair the program so that this cannot
happen again when the times are stored in a file.

<details>
<summary>Hint</summary>

What type are the values that `sorted` compares? Write down each time in UTC.

</details>

<details>
<summary>Solution</summary>

The times are text, and text is compared character by character. The offset stands at the end and is never reached. In
UTC, Ana's time is 03:10 and Ben's is 03:40, so Ana was half an hour earlier.

```python
from datetime import UTC, datetime

moments = [(datetime.fromisoformat(when).astimezone(UTC), who) for when, who in sightings]
for when, who in sorted(moments):
    print(when.isoformat(), who)
print("first:", min(moments)[1])
```

Aware values with different offsets compare correctly even without `astimezone`. The conversion is for storage: once all
times are written in UTC with the same format, sorting the text gives the right order too. That is why a database or a
file should hold only UTC for things that have happened.

</details>

## The story so far

The volunteers' file now arrives complete, with the right letters, in one time, and with a list of rows to send back. The
questions about the old program are answered in one place. In lesson 16 the data no longer comes from a file, but from a
server on the network, and the desk needs stricter rules.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| CSV | Opens in every spreadsheet | No types, no agreed encoding, quoting rules |
| JSON | Nested data, every language reads it | No dates, no comments, text keys only |
| TOML | Comments, real dates, good for people | Python only reads it, not meant for much data |
| UTC in storage | Comparisons and arithmetic are correct | A conversion for each display |
| Strict parsing | Wrong rows are found on the first day | Somebody has to answer the questions |
| Dataframe library | Fast questions about whole tables | Large dependency, everything in memory, guesses types |

## Check yourself

**1. A file gives a `UnicodeDecodeError`. Why is `errors="ignore"` a bad repair?**

<details>
<summary>Answer</summary>

It deletes every byte that does not fit. The names change, two different names can become the same, and nobody is told.
The error says that the assumed encoding is wrong. Find the right one.

</details>

**2. What is the difference between `time.replace(tzinfo=ZONE)` and `time.astimezone(ZONE)`?**

<details>
<summary>Answer</summary>

`replace` keeps the clock reading and says "this reading is from that zone". `astimezone` keeps the moment and calculates
what a clock in that zone shows. For data from a local clock you need the first, and then the second to get to UTC.

</details>

**3. Your laptop shows the right times. After deployment, all are two hours off. What is the first thing to look for?**

<details>
<summary>Answer</summary>

Naive datetimes. Python interprets them in the zone of the computer, and the server probably runs in UTC. Look for `now()`
without an argument, `utcnow()`, and `strptime` without a zone attached.

</details>

**4. A reminder should ring at 07:00 on every day of the count. Store it in UTC?**

<details>
<summary>Answer</summary>

No. It is a calendar rule for one place. Store `07:00` and `Europe/Stockholm`, and calculate the moment for each day. A
fixed UTC time would ring at six or at eight after a clock change.

</details>

## Key points

- A file contains bytes. Know the encoding, and never use `errors="ignore"` to get rid of an error.
- Read and write CSV with the `csv` module and `newline=""`.
- JSON turns tuples into lists and all keys into text, and it cannot hold dates.
- Use aware datetimes. Attach the zone the data came from, then convert to UTC.
- Convert to UTC before you calculate elapsed time.
- Rows in equals rows accepted plus rows rejected. Print all three.

## Read more

- [Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)
- [csv](https://docs.python.org/3/library/csv.html) and [json](https://docs.python.org/3/library/json.html)
- [datetime](https://docs.python.org/3/library/datetime.html) and [zoneinfo](https://docs.python.org/3/library/zoneinfo.html)
- [PEP 686: UTF-8 by default](https://peps.python.org/pep-0686/)
- [PEP 495: times that happen twice](https://peps.python.org/pep-0495/)

To check everything in this lesson automatically: `bash lessons/15-files-dates-data/verify.sh`

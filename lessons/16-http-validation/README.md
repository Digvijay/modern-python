# 16. HTTP and validation: what other people's servers really send

[Previous: Files, dates and data](../15-files-dates-data/README.md) | [Course home](../../README.md) | [Next: Async](../17-async/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 10, 13 and 15

**After this lesson you can** call a web API with limits on time, size and attempts; notice an answer that
means "no"; retry without doing the work twice; turn JSON from outside into your own types with pydantic; and
test all of it without a network.

## In plain words

You come home from a trip and the customs officer hands you a form. What is in the parcel, how many pieces,
what are they worth, where do they come from. The officer does not dislike you. She has simply never seen the
parcel before, and once it has passed her desk nobody in the country will look inside again.

So the questions are asked at the border, all of them, once. An empty field is sent back, not filled in with
a guess. "Some" is not a number of pieces. A date in the wrong place is noticed now, while the traveller is
still standing there and can answer.

After the desk, the goods are repacked. The foreign box with its foreign labels stays behind, and the
contents travel on in a standard crate that every warehouse in the country can handle. If the foreign maker
changes its box next year, only the officer needs new instructions.

A program that fetches data from another program has such a border. This lesson is about building the desk,
and about the parcels that arrive late, twice, or empty.

## Words you will meet

| Word | Meaning |
|---|---|
| Status code | The three-digit result of an HTTP request: 2xx worked, 4xx you made a mistake, 5xx the server did |
| Timeout | The longest wait you accept before you give up |
| Connection pool | Open connections that a client keeps and uses again |
| Idempotent | Doing it twice has the same effect as doing it once |
| Idempotency key | A label for one piece of work, so that the receiver recognises a repeat |
| Jitter | A random part in a waiting time, so that many clients do not return together |
| Pagination | Delivering a long list in pieces, with a pointer to the next piece |
| Validation | Checking that data has the shape and limits you expect |
| Lax and strict mode | Whether a validator may convert a value, or must refuse it |
| Alias | The name a field has outside, when it differs from yours |
| Transport | The part of an HTTP client that really sends bytes, and that a test can replace |

## The problem

The bird count sends its totals to a regional register, and reads back what the register holds. The script
ran every night in May without an error. In June somebody compares the numbers by hand. The register has
eight sightings, the script reported three, and the register has every report twice.

No exception was raised. The log says `report sent: True`. Each request did what the code asked for. The code
never asked whether the answer was a "yes".

## The first draft

The prompt:

> Write a script that downloads all bird sightings for 2026 from the regional register (a paginated JSON API),
> adds up the birds per site, and sends the totals back as our report. The network is unreliable, so make it
> robust.

The heart of the answer, from [draft.py](draft.py):

```python
def fetch_sightings(base_url, year):
    """Download every page of sightings for one year."""
    sightings = []
    page = 1
    while True:
        response = httpx.get(f"{base_url}/v1/sightings", params={"year": year, "page": page}, timeout=10)
        items = response.json().get("items", [])
        if not items:
            break
        sightings.extend(items)
        page += 1
    return sightings


def send_report(base_url, totals):
    """Send the totals, trying up to three times."""
    for attempt in range(3):
        try:
            httpx.post(f"{base_url}/v1/reports", json=totals, timeout=1)
            return True
        except httpx.HTTPError:
            time.sleep(2**attempt)
    return False
```

The totals are added up with `totals[sighting["site"]] += sighting.get("count") or 0`.

The other side is [register.py](register.py), a small server from the standard library that each program in
this lesson starts and stops by itself. It behaves like a real one: it is busy once, and slow once. When it
stops, it prints what it received.

```bash
uv run python lessons/16-http-validation/draft.py
```

```text
3 sightings
  north bay: 10
  mill pond: 1
report sent: True
register: 8 sightings on file, 2 report(s) received
```

Five sightings are missing and a report has arrived twice. Look for the reasons before you open the answer.
Some of the faults are not visible in this output.

<details>
<summary>What is wrong with it</summary>

1. **Nobody looks at the status code.** Page 2 was answered with `503` and the body
   `{"error": "busy, try again"}`. That is valid JSON without `items`, so `.get("items", [])` turns "come back
   later" into "that was the last page". The loop ends, politely.
2. **The same is true for the report.** `send_report` returns `True` for every answer, also for a 422 or a 500.
3. **The report is sent again after a timeout.** The register had stored the first one and was slow to say so.
   The draft cannot know that, and sends a second.
4. **Nothing is checked.** A count of -4, the text `"7"` or a sighting from another year is added, or fails
   somewhere later. A server that ignores `page` would keep the loop running for ever.
5. **`or 0` changes the meaning of a missing count.** The register says `null` for an owl that was heard but
   not counted. The owl is on the lost page 2. Had it arrived, the draft would have reported zero owls.
6. **Every call opens a new connection.** That costs time on every page, as we will measure.

Note also what "robust" covers: the sending is retried, where a repeat does harm. The reading is not, where a
repeat would be harmless.

</details>

## How it works

### An answer is not a success

An HTTP client raises an error when it gets **no** answer: no connection, or a timeout. An answer that says
"no" is still an answer. `httpx.get` returns it like any other, and you have to look:

| Status | It means | What to do |
|---|---|---|
| 200, 201, 204 | Done | Read the body. 204 has none |
| 400, 422 | Your request is wrong | Stop. A repeat gets the same answer |
| 401, 403 | You are unknown, or not allowed | Stop |
| 404 | No such thing | Sometimes a normal result, often a wrong address |
| 429 | Too many requests | Wait, then try again. A `Retry-After` header may say how long |
| 500 | The server has a fault | It may have done half the work. Repeat only what is safe to repeat |
| 502, 503, 504 | Busy or unreachable just now. The work may still have been done | Wait, then try again. A `POST` only with a key, as explained below |

`response.raise_for_status()` turns everything except 2xx into an `httpx.HTTPStatusError`, and returns the
response otherwise. That includes redirects, which httpx does not follow unless you ask for it. One call after
each request would have saved the draft from the first two faults. If you know C#, this is
`EnsureSuccessStatusCode`, and it is forgotten just as often.

The deeper lesson is about `.get("items", [])`. A default says: "if this is missing, carry on". Use it for
things that may be missing. A page without `items` is not an empty page. It is something you did not expect.

### A timeout of one second that took five

httpx sets a timeout of 5 seconds by itself. The widely used `requests` library sets none, and may wait for
ever. So far so good. But what is being timed? [clock.py](clock.py) asks for `/drip`, which sends a 13-byte
answer one byte at a time, with 0.4 seconds between them:

```python
with running() as base_url, httpx.Client(base_url=base_url, timeout=1) as client:
    start = time.perf_counter()
    answer = client.get("/drip").json()
    print(f"timeout=1 gave {answer} after {time.perf_counter() - start:.0f} seconds")
```

```bash
uv run python lessons/16-http-validation/clock.py
```

```text
timeout=1 gave {'count': 12} after 5 seconds
our own deadline: no complete answer in 1 seconds, got 4 bytes
the same deadline with slow headers: {"count": 12} after 5 seconds
asyncio.timeout(1): stopped before the headers were complete
```

The timeout limits how long the client waits for the **next piece** of data. Each byte came in time, so the
clock started again with every byte. (The number of bytes in the second line varies a little.) A slow or hostile
server can hold your program for hours this way.

There is one number for four waits: `connect`, `write`, `read` and `pool`, the wait for a free connection. You
can set them apart with `httpx.Timeout(5, connect=2)`. None of them limits the whole request. To limit the
**body**, read it in pieces and look at the clock yourself. The second line of the output comes from this function
in [fixed.py](fixed.py):

```python
def read_all(response: httpx.Response, *, seconds: float = 10, limit: int = 5_000_000) -> bytes:
    """Read the body as it was sent, but give up after so many seconds or bytes. The headers are here already."""
    encoding = response.headers.get("Content-Encoding", "identity")
    if encoding.lower() != "identity":
        raise ValueError(f"asked for an answer without compression, got {encoding}")
    deadline = time.monotonic() + seconds
    body = bytearray()
    for chunk in response.iter_raw():
        body += chunk
        if len(body) > limit:
            raise ValueError(f"answer is larger than {limit} bytes")
        if time.monotonic() > deadline:
            raise TimeoutError(f"no complete answer in {seconds} seconds, got {len(body)} bytes")
    return bytes(body)
```

It needs a response that is still arriving. `client.stream("GET", path)` gives you one, where `client.get` first
loads the whole answer into memory. For large files, write each chunk to disk, and memory use stays flat.

The function has two edges that you should know, and a reviewer of this course found both in our first version:

- **It starts when the headers are complete.** The third line shows a server that sends its **headers** slowly, one
  line every 0.4 seconds. Our deadline of one second never saw it. A limit for everything has to come from outside
  the request: `asyncio.timeout` in async code, as in the last line (lesson 17), or a separate process that you can
  end (lesson 18).
- **Compressed answers unpack to any size.** httpx asks for compression and unpacks what arrives. A few hundred bytes
  can become 300 MB in a single chunk, before a size check sees them. So `send` below asks for `Accept-Encoding:
  identity`, which means "as it is", `read_all` refuses anything else, and `iter_raw` counts the bytes that really
  came.

### One client, many requests

`httpx.get` opens a connection, sends one request and closes the connection. A `Client` keeps connections open
and uses them again. [reuse.py](reuse.py) asks for the same page 150 times, both ways:

```bash
uv run python lessons/16-http-validation/reuse.py
```

```text
httpx.get each time takes 9 times as long as one client
```

That number moves. With 50 to 500 requests, a dozen runs gave between 3 and 12, on one busy machine and without
encryption. Each `httpx.get` also builds a complete client and loads the certificates it might need. Over a
real network, a new HTTPS connection adds several round trips on top.

A client also holds what all requests have in common: the base address, the timeout, headers. Create one per
service, use it in a `with` block, and pass it to the functions that need it.

You will also meet `httpx2`. It is a fork of httpx by the team behind Pydantic, with the same public interface, and
the test client of Starlette and FastAPI already asks for it (lesson 20). This course stays with httpx because
that is the name in most code you will review today. The
[migration guide](https://pydantic.dev/docs/httpx2/get-started/migration/) describes the move, which is mostly a change of
the import.

### Retry, but know what you repeat

A timeout tells you that you got no answer. It does not tell you that nothing happened.

![Without a key: step 1, the report is sent. Step 2, the register stores it and answers late. Step 3, the client sends again. Step 4, two reports are stored. With an idempotency key, the register recognises the second attempt at step 4 and keeps one report.](images/sent-twice.png)

HTTP has a word for the difference that matters here. A request is **idempotent** when doing it twice leaves
the same result as doing it once. `GET` changes nothing. `PUT` ("the report for June is this") and `DELETE`
end in the same state. `POST` ("here is one more report") does not, so a plain `POST` must not be repeated
blindly.

The way out is to give the work a name, and to send it with every attempt. The receiver keeps the names it has seen.
This needs the server's cooperation. Look for "idempotency" in the API's documentation, and do not assume that a header
helps where nobody reads it.

Many examples use a random key. That covers the attempts of **one run**. If the program is started again, because
somebody was unsure or a scheduler repeated the job, it makes a new key and the report is stored again. Our key is made
from the work itself: the year of the count and the day of the report. A second run today says the same name. Our
register refuses the same name with different totals, as careful servers do, so a corrected report needs a new name and
not a silent repeat.

The repaired program sends everything through one function:

```python
def send(client: httpx.Client, request: httpx.Request, attempts: int = 4) -> bytes:
    """Send a request that is safe to repeat, and return the body. Raise if it never succeeds."""
    request.headers["Accept-Encoding"] = "identity"
    for attempt in range(attempts):
        last = attempt == attempts - 1
        try:
            response = client.send(request, stream=True)
            try:
                if response.status_code not in RETRY or last:
                    return read_all(response.raise_for_status())
            finally:
                response.close()
        except httpx.TransportError, TimeoutError:
            if last:
                raise
        time.sleep(random.uniform(0, 0.2 * 2**attempt))
    raise ValueError("attempts must be at least 1")
```

```python
def send_report(client: httpx.Client, totals: dict[str, int], year: int, report_day: date) -> None:
    key = f"bird-count-{year}-report-{report_day}"  # names the work: the same for every attempt and every run
    send(client, client.build_request("POST", "/v1/reports", json=totals, headers={"Idempotency-Key": key}))
```

Four decisions are hidden in `send`:

- **What is worth repeating:** `RETRY` holds 429, 502, 503 and 504. A 404 will still be a 404.
- **How often:** four attempts, then the error goes to the caller. Endless retries hide an outage.
- **How long to wait:** up to 0.2 seconds, then up to 0.4, then up to 0.8. A server in trouble gets more air. If
  it sends `Retry-After`, obey that instead; we left it out to keep the function short.
- **Why random:** if a hundred volunteers' laptops lose the server at the same moment and all wait exactly one
  second, it gets a hundred requests at once. The random part spreads them. This is **jitter**.

Retry in **one** layer. Three attempts in your function, called by a job that tries three times, started by a
scheduler that tries three times, makes 27 requests to a server that is already struggling.

```bash
uv run python lessons/16-http-validation/fixed.py
```

```text
8 sightings, 1 heard but not counted
  north bay: 19
  mill pond: 5
  old quarry: 16
report sent
register: 8 sightings on file, 1 report(s) received
```

### JSON from outside is a claim

`response.json()` gives you dictionaries and lists. The type checker calls the result `Any`, which means "I
will not check this". Every `item["count"]` later in the program is then a small bet. The place to settle all
bets is the border:

![Step 1: an answer arrives, within limits of time and size. Step 2: the status is checked. Step 3: pydantic checks the shape. Step 4: an adapter turns the outside shape into our own type. Step 5: the program uses only its own Sighting.](images/border.png)

[Pydantic](https://pydantic.dev/docs/validation/latest/) checks data against a class. You write the fields and
their types, and it either gives you an object that fits or raises a `ValidationError`:

```python
class Outside(BaseModel):
    model_config = ConfigDict(strict=True, str_strip_whitespace=True)


Name = Annotated[str, Field(min_length=1, max_length=80), AfterValidator(printable)]


class OutsideSighting(Outside):
    """What the register sends, checked."""

    site: Name
    species: Name
    count: int | None = Field(ge=0, le=1_000_000)
    seen_on: Day = Field(alias="seenOn")
```

`Field` adds limits: `ge=0` means greater than or equal to zero. `Name` is text with rules attached, for use in
several places. `printable` is a small function that refuses line breaks and invisible characters. `Day` is a date
that must be written as `2026-06-06`; the section after next shows why. The **alias** translates between their
`seenOn` and our `seen_on`. And note what `count` says: it may be `null`, but it has no default, so it must be
**present**. "Unknown" and "forgotten" stay two different things.

When something does not fit, the error names the place. [message.py](message.py) feeds in an answer whose
second item has a negative count and a strange date:

```bash
uv run python lessons/16-http-validation/message.py
```

```text
2 validation errors for Page
items.1.count
  Input should be greater than or equal to 0 [type=greater_than_equal, input_value=-4, input_type=int]
    For further information visit https://errors.pydantic.dev/2.14/v/greater_than_equal
items.1.seenOn
  Value error, expected a day as YYYY-MM-DD [type=value_error, input_value='6 June', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/value_error

items.1.count | greater_than_equal
items.1.seenOn | value_error
```

All problems at once, with their position: item 1, counting from 0. The message also contains the value, which
is useful at your desk and dangerous in a log if the field was somebody's address. The last two lines come
from `error.errors(include_input=False)`, which leaves it out.

### Lax, strict, and a year that became 1970

By default pydantic is **lax**: it converts where it sees a way. That is handy for text from a web form or an
environment variable, where everything is a string. For JSON, which has its own numbers and booleans, it can
hide a mistake. [shapes.py](shapes.py) reads the same five texts in both modes. `Strict` is the same model with
`ConfigDict(strict=True)`:

```bash
uv run python lessons/16-http-validation/shapes.py
```

```text
{"count": "7"}
   lax    Lax(count=7, checked=False, at=None)
   strict refused: Input should be a valid integer
{"count": true}
   lax    Lax(count=1, checked=False, at=None)
   strict refused: Input should be a valid integer
{"checked": "off"}
   lax    Lax(count=0, checked=False, at=None)
   strict refused: Input should be a valid boolean
{"at": "2026"}
   lax    Lax(count=0, checked=False, at=datetime.datetime(1970, 1, 1, 0, 33, 46, tzinfo=TzInfo(0)))
   strict Strict(count=0, checked=False, at=datetime.datetime(1970, 1, 1, 0, 33, 46, tzinfo=TzInfo(0)))
{"cuont": 7}
   lax    Lax(count=0, checked=False, at=None)
   strict Strict(count=0, checked=False, at=None)
strict, from JSON text: day=datetime.date(2026, 6, 6)
strict, from a dictionary: Input should be a valid date
```

Three of these deserve a second look.

**`"2026"` became 1 January 1970, 00:33:46, even in strict mode.** A string of digits in a `datetime` field is
read as seconds since 1970. JSON has no type for dates, so strict mode has to accept strings there, and this
is one of the strings it accepts. A `date` field does the same: `"0"` is 1970, and `"1780704000"` is 6 June 2026. That
is why `fixed.py` has a type of its own, `Day`. Its function sees the text **before** pydantic does, and lets only
`YYYY-MM-DD` through. A rule about the **meaning** also helps, as the next section shows.

**`cuont` disappeared.** Unknown fields are ignored by default, and `count` has a default. Together they turn
a typing mistake into a zero. The exercise at the end is about this pair.

**The last two lines contradict each other**, and they are the same data. JSON text has no dates, so
`model_validate_json(text)` accepts `"2026-06-06"` for a `date`. A dictionary could hold a real `date` object,
so strict `model_validate(dictionary)` refuses the string. The usual
`Model.model_validate(response.json())` therefore fails in strict mode, and people switch strict mode off. Use
`Model.model_validate_json(response.content)` instead. It is also one step less.

### Rules that no type can express

A **validator** is a method that sees the value after the type check. It returns the value, perhaps tidied,
or raises `ValueError`. From [rules.py](rules.py):

```python
@field_validator("site")
@classmethod
def tidy_site(cls, value: str) -> str:
    return " ".join(value.lower().split())


@field_validator("at")
@classmethod
def plausible_time(cls, value: datetime) -> datetime:
    if value.year < 2000:
        raise ValueError(f"the count began in 2000, got {value:%Y-%m-%d %H:%M}")
    return value


@model_validator(mode="after")
def ringed_were_caught(self) -> Self:
    if self.ringed > self.caught:
        raise ValueError("more birds ringed than caught")
    return self
```

`field_validator` looks at one field, `model_validator` at the whole record. The model also says
`extra="forbid"`:

```bash
uv run python lessons/16-http-validation/rules.py
```

```text
site='north bay' caught=5 ringed=4 at=datetime.datetime(2026, 6, 6, 5, 10, tzinfo=TzInfo(0))
refused: whole record | Value error, more birds ringed than caught
refused: at | Value error, the count began in 2000, got 1970-01-01 00:33
refused: wether | Extra inputs are not permitted
```

Should you forbid extra fields? For data that **you** define, yes: an unknown field is a mistake. For somebody
else's API, usually not. The register sends a field `ring` that we do not need. If they add another one
tomorrow, that should not stop our nightly job. Ignore what you do not use, and be strict about what you do.

### Two shapes, one meaning

`fixed.py` has two classes for a sighting. `OutsideSighting` describes the register's JSON. `Sighting` is a
plain frozen dataclass (lesson 10) that the rest of the program uses. A method `inside()` turns the first into
the second. That looks like double work until the register publishes version 2 of its API:

```text
version 1   {"site": "mill pond", "species": "owl", "count": null, "seenOn": "2026-06-06"}
version 2   {"place": {"name": "mill pond"}, "species": "owl", "number": {"status": "heard"}, "seenOn": "2026-06-06"}
```

Public APIs put a version in the address, `/v1/` and `/v2/`, so that old clients keep working for a while.
With one class for everything, `count` would have to change in every function. With a border, you write a second outside
shape and its adapter, which is [versions.py](versions.py), and touch nothing else:

```bash
uv run python lessons/16-http-validation/versions.py
```

```text
version 1: 40 birds
version 2: 40 birds
same sightings: True
```

### Follow the pointer, do not guess the end

The draft counted pages itself and stopped at the first empty one. The register had said how to continue: each
page has a field `next`, with a page number or `null`. The repaired loop follows it:

```python
def fetch_sightings(client: httpx.Client, year: int) -> Iterator[Sighting]:
    page: int | None = 1
    while page is not None:
        request = client.build_request("GET", "/v1/sightings", params={"year": year, "page": page})
        answer = Page.model_validate_json(send(client, request))
        sightings = [item.inside() for item in answer.items]
        check_page(page, answer.next, sightings, year)
        yield from sightings
        page = answer.next
```

Our first version had no `check_page`, and a pointer from page 1 to page 1 kept it busy for ever. The function requires
that `next` leads forward, that there are no more than 1,000 pages, and that every sighting belongs to the year we asked
for. The limit matters too: a server whose empty pages always name a next one leads forward and never ends.

This is a generator (lesson 12), so a caller may see two pages before the third one fails. `main` calls
`list(...)` first and reports only when everything has arrived. Half a total that looks like a whole one is
worse than an error.

Page **numbers** have a weakness that your code cannot repair. If somebody deletes a sighting from page 1
while you read it, everything moves up by one, and you miss the first row of page 2. Many APIs therefore send a
**cursor**: an opaque text that means "after this row". Treat it as a parcel ticket and send it back unchanged.

### A test without a server

httpx separates the client from the **transport** that moves the bytes. `MockTransport` replaces it with a
function that takes a request and returns a response. [test_fixed.py](test_fixed.py) builds a client that gives
prepared answers in order and remembers what it was asked. The most important test in this lesson:

```python
def test_every_attempt_carries_the_same_key():
    client, seen = client_for(httpx.ReadTimeout("late"), httpx.Response(201, json={"stored": True}))
    fixed.send_report(client, {"mill pond": 4}, 2026, DAY)
    assert json.loads(seen[1].content) == {"mill pond": 4}
    assert len({request.headers["Idempotency-Key"] for request in seen}) == 1
```

```bash
uv run pytest -q -p no:cacheprovider lessons/16-http-validation/test_fixed.py
```

```text
...................                                                      [100%]
19 passed in 2.23s
```

A timeout on demand is hard to get from a real server and trivial here. Ten of the tests send nonsense, such as `true` as
a count, and others send an endless list and a compressed answer. This works because the functions receive their client. Code that calls `httpx.get` directly leaves you with patching (lesson 21). Keep one test
against the real service as well: a mock answers what **you** believe the other side sends.

## Let the tools find it

```bash
uv run ruff check --isolated --select B,S,F --output-format concise lessons/16-http-validation/draft.py
```

```text
All checks passed!
```

No rule in these families looks for a status that nobody checked. Ruff's `S113` finds `timeout=None` in httpx,
and a missing timeout in `requests`. That is all the help you get. The type checker is silent too, because
`response.json()` is `Any`.

What does help is a type at the border. After `Page.model_validate_json(...)`, the checker knows every field
again. If you write `sighting.count + 1`, `ty` tells you that `count` may be `None`. The owl cannot become a
zero by accident any more. In `main`, `sighting.count or 0` is a decision, and the first line of the output
reports how many were not counted.

## Design guidance

- **Check the status in one place**, in the function that sends. Nobody should have to remember it.
- **Validate once, at the border,** then trust your own types. Do not carry dictionaries around.
- **Strict for JSON, lax for strings.** Forms, headers and environment variables are always text.
- **A default is a statement about the world.** Give one only if "missing" really has that meaning.
- **Repeat only what is idempotent**, or what carries a key the server honours.

## Reviewing AI-written HTTP code

1. After each request: where is the status checked? What happens with a 503 that has a JSON body?
2. Which `.get(..., default)` hides a missing field? What would be reported if the field were renamed?
3. What is retried? For each `POST`: what if the first attempt succeeded and only the answer was lost?
4. How does the page loop end? By the server's word, or by a guess?
5. Does any dictionary from `.json()` leave the function that fetched it?
6. Is there a limit for the whole request, and for its size, if the other side is not under your control?

Ask for evidence next: *"Write a test with a mock transport in which the second page is
answered with 503 every time, and show that the function raises and never returns a partial list."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Too few rows, no error | A failed page was read as an empty one | `raise_for_status()`, and follow `next` |
| The same order, mail or report twice | A `POST` was repeated after a timeout, or the job ran twice | An idempotency key that names the work |
| A request takes minutes with `timeout=5` | The limit is per piece of data | A deadline of your own |
| Dates in January 1970 | A number or digits in a `datetime` field | A validator with a plausible range |
| `Input should be a valid date` for a good date | Strict mode with `response.json()` | `model_validate_json(response.content)` |
| A field is always `None` or 0 | Wrong name, and a default covers it | An alias, and no default |

## Break it, then fix it

[broken.py](broken.py) reads ringing records from a partner. The answer it reads is at the top of the file:
4 robins, 11 wrens and 6 swifts, on two days.

```bash
uv run python lessons/16-http-validation/broken.py
```

```text
birds ringed: 3
days: {'None'}
```

An assistant suggests `ringed_on: date = date.today()`, "so that the date is never empty". What would the
program print then, and why is that worse? Repair it so that 21 birds on two days appear, and so that the next
renamed field cannot pass in silence.

<details>
<summary>Hint</summary>

Compare the names in `ANSWER` with the names in the class, letter by letter. Then ask what each default does
when a name is not found.

</details>

<details>
<summary>Solution</summary>

The partner writes `birdCount` and `ringedOn`. The class looks for `bird_count` and `ringed_on`, finds nothing,
and uses the defaults. With today's date as a default the output would look right and be wrong, and it would
change every day.

```python
from pydantic import BaseModel, ConfigDict, Field


class Ringing(BaseModel):
    model_config = ConfigDict(strict=True)

    species: str
    bird_count: int = Field(alias="birdCount", ge=0)
    ringed_on: date = Field(alias="ringedOn")
```

The aliases repair today's output. Removing the defaults protects tomorrow's: a renamed field now gives
`records.0.birdCount: Field required`. If all fields follow the same pattern,
`ConfigDict(alias_generator=to_camel)` with `from pydantic.alias_generators import to_camel` replaces the
separate aliases.

</details>

## The story so far

The register can be busy, slow or renamed, and the count either gets all eight sightings or says why not. The
nightly script asks for one page after another, and most of its time is spent waiting. When there are thirty
registers to ask, that waiting adds up. Lesson 17 puts it to use.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Retries | Short failures go unnoticed | Longer waits, more load, a danger of doing it twice |
| Strict validation | Mistakes appear at the border | A harmless change on their side can stop you |
| Ignoring extra fields | Their additions do not break you | A misspelled optional field passes |
| Separate outside and inside types | A new API version touches one place | An adapter to write and test |
| A mock transport | Fast tests of rare failures | It proves your belief, not their behaviour |

## Check yourself

**1. A server answers with `503` and a JSON body. Does `httpx.get` raise an error?**

<details>
<summary>Answer</summary>

No. It returns a response with `status_code` 503. Only `raise_for_status()`, or a check of your own, turns it
into an error. Exceptions without your help come from missing answers: no connection, or a timeout.

</details>

**2. Where must the idempotency key be created, inside or outside the retry loop?**

<details>
<summary>Answer</summary>

Outside. A new key for each attempt says "this is new work", and the server stores it again. Better still, make it from
the work itself, so that a second run of the program has the same key.

</details>

**3. `timeout=3` is set, and a download has been running for ten minutes. Is that a fault in httpx?**

<details>
<summary>Answer</summary>

No. The timeout is about the pause between two pieces of data. As long as something arrives every three
seconds, the download may go on. A limit for the whole needs a deadline of your own.

</details>

**4. The model says `count: int | None`, without a default. Which of these pass: `{"count": null}`, `{}`,
`{"count": "3"}`?**

<details>
<summary>Answer</summary>

`null` passes. `{}` fails, because the field has no default and is therefore required. `"3"` passes in lax mode
and becomes 3, and fails in strict mode.

</details>

## Key points

- No exception does not mean success. Check the status, in one place.
- A timeout counts per piece of data. It leaves open whether the work was done.
- Repeat what is idempotent. Give the rest a key that names the work.
- Validate at the border, strict for JSON, and then work with your own types.
- A default plus an ignored field turns a typing mistake into data.

## Read more

- [HTTPX: timeouts](https://www.python-httpx.org/advanced/timeouts/) and [transports](https://www.python-httpx.org/advanced/transports/)
- [Pydantic: strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/) and [the conversion table](https://pydantic.dev/docs/validation/latest/concepts/conversion_table/)
- [RFC 9110: idempotent methods](https://www.rfc-editor.org/rfc/rfc9110#name-idempotent-methods)

To check everything in this lesson automatically: `bash lessons/16-http-validation/verify.sh`

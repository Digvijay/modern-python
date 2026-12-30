# 20. A web API and a command line: one core, two doors

[Previous: SQLite](../19-sqlite/README.md) | [Course home](../../README.md) | [Next: Testing](../21-testing/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 13, 16 and 19

**After this lesson you can** offer the same functions as a command and as a web service; make a command that
works in scripts; stop one user from reading or changing what belongs to another; accept only the fields you
offer; and answer errors without giving away secrets.

## In plain words

A railway station sells tickets in two places. At the window sits a clerk who understands half a sentence and a
pointed finger. Next to it stands a vending machine with buttons and a slot. They look nothing alike, and yet
both sell the same tickets at the same prices, because both ask the same system behind the wall. If the window
had its own price list, there would be two truths within a month.

Now watch what happens when somebody wants to change a booking. "Number 4711, please." A good clerk asks for a
passport **and** checks that booking 4711 is in that name. A careless one looks at the passport, sees that it is
genuine, and hands over booking 4711 to whoever asked. The passport was real. It was just not the right one.

The machine can be careless in its own way. A traveller finds an extra key, types "price: 0", and the machine
prints what it was told.

This lesson builds both the window and the machine, and puts the questions behind the wall.

## Words you will meet

| Word | Meaning |
|---|---|
| Endpoint | One address and method of a web API, such as `GET /sightings/3`, and the function behind it |
| Subcommand | The first word after a program's name: the `add` in `birds add` |
| Exit code | The number a program leaves behind: 0 for success, anything else for failure |
| Standard output, standard error | Two separate streams: one for results, one for messages |
| Authentication | Finding out who is asking |
| Authorization | Deciding whether this person may do this |
| Object-level authorization | The same question for one particular record |
| Over-posting | Sending fields that nobody meant to be changeable |
| Dependency injection | The framework calls a function first and hands its result to yours |
| OpenAPI | A machine-readable description of an API |

## The problem

Volunteers want to correct their sightings from their phones. The coordinator wants to import whole lists from a
terminal. The web service comes first. It asks for a token, refuses strangers, and returns tidy JSON.

Then Ben changes the number in the address from 2 to 1. He sees Ana's sighting with her phone number, and he can
set her count to zero. He has a valid token. Nothing in the code asked whose sighting it is.

## The first draft

The prompt:

> Write a FastAPI service for our bird count. Volunteers have a token. They can read a sighting, correct it, and
> see the current weather at a site. Return JSON errors when something goes wrong.

The important parts of [draft.py](draft.py):

```python
class SightingUpdate(BaseModel):
    volunteer: str | None = None
    phone: str | None = None
    site: str | None = None
    count: int | None = None
    verified: bool | None = None


@app.patch("/sightings/{sighting_id}")
async def update_sighting(sighting_id: int, changes: SightingUpdate, user: str = Depends(current_user)):
    if sighting_id not in SIGHTINGS:
        raise HTTPException(status_code=404, detail="Sighting not found")
    SIGHTINGS[sighting_id].update(changes.model_dump(exclude_unset=True))
    return SIGHTINGS[sighting_id]


@app.get("/weather/{site}")
async def read_weather(site: str, user: str = Depends(current_user)):
    try:
        return {"site": site, "weather": weather.current(site)}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
```

`current_user` checks the token and answers 401 for an unknown one. [attack.py](attack.py) logs in as Ben and
tries a few things:

```bash
uv run python -W "ignore:Using" lessons/20-web-api-cli/attack.py draft
```

```text
read Ana's sighting
   200 {"id":1,"volunteer":"ana","phone":"555-0101","site":"north bay","count":3,"verified":false}
change Ana's sighting
   200 {"id":1,"volunteer":"ana","phone":"555-0101","site":"north bay","count":0,"verified":false}
verify his own
   200 {"id":2,"volunteer":"ben","phone":"555-0102","site":"mill pond","count":7,"verified":true}
report -5 birds
   200 {"id":2,"volunteer":"ben","phone":"555-0102","site":"mill pond","count":-5,"verified":true}
ask for a strange place
   500 {"detail":"no answer from http://weather.internal:9000/now?site=nowhere&key=demo-key-7"}
ten questions about the weather at once: 2.1 s
```

(`-W "ignore:Using"` hides a notice from FastAPI's test client about `httpx2`, a fork of httpx that it prefers.)

Read the six answers. Which of them should not exist?

<details>
<summary>What is wrong with it</summary>

1. **No object-level authorization.** Both endpoints learn who asks and never use it. The parameter `user` is
   there, so it looks checked.
2. **Over-posting.** The update accepts `verified`, which only a coordinator should set, and `volunteer`, which
   gives a sighting to somebody else.
3. **No limits on values.** -5 birds are accepted, and so is `{"count": null}`, which stores no number at all.
4. **A verified sighting stays verified after its count changes.** Look at the fourth answer: -5 birds, and
   `"verified":true`. Somebody confirmed seven.
5. **The error text goes to the caller.** It contains an internal address and a key.
6. **The answer contains the phone number.** The stored record is returned as it is, so every new column becomes
   public.
7. **A blocking call in an `async def` endpoint.** `weather.current` takes 0.2 seconds, and ten requests need two
   seconds, because the whole service stands still each time (lesson 17).
8. **The tokens are in the source code,** and so in the repository, for everybody who can read it.

</details>

## How it works

### The core knows neither HTTP nor the terminal

![Step 1: the command line reads arguments, or the API checks a token and a body. Step 2: both call the core with the volunteer's name. Step 3: the core checks owner and rules, and uses the database. Step 4: the door translates the result into text and an exit code, or into JSON and a status.](images/two-doors.png)

[core.py](core.py) holds everything that is true about the bird count, whoever asks. Its functions take simple
values and return a dataclass. When they refuse something, they raise an exception of their own: `Invalid` or
`NotFound`, both kinds of `Problem`. The message of a `Problem` is written for the caller. No other exception's
message is.

A quick test for the border: if a function in the core mentions a status code, a request or `print`, it is in the
wrong file.

### Whose is it? Ask in the core

The most important function takes the volunteer as a parameter:

```python
def correct(db: sqlite3.Connection, volunteer: str, sighting_id: int, count: int) -> Sighting:
    """Change the count of an own sighting. It has to be verified again afterwards."""
    find(db, volunteer, sighting_id)
    db.execute(
        "UPDATE sightings SET count = ?, verified = 0 WHERE id = ? AND volunteer = ?",
        (_count(count), sighting_id, volunteer),
    )
    return find(db, volunteer, sighting_id)
```

`find` asks the database for this number **and** this volunteer, and raises `NotFound` for everything else. There is no
function that fetches a sighting by its number alone, so nobody can call it by mistake. The owner also stands in
the `WHERE` of the change itself. A check in an endpoint can be forgotten in the next endpoint. A parameter that
the function demands cannot.

Ben gets 404 for Ana's sighting, exactly as for a number that does not exist. A 403, "not allowed", would confirm
that the number is in use. For bird counts that is harmless. For patients or invoices it is not.

This fault has a name, broken object-level authorization, and
[leads OWASP's list of API risks](https://owasp.org/API-Security/editions/2023/en/0x11-t10/). Assistants produce it
easily, because a prompt mentions login and rarely mentions ownership.

### A door that speaks HTTP

[api.py](api.py) translates. This is a complete endpoint:

```python
@app.patch("/sightings/{sighting_id}")
def correct_sighting(sighting_id: int, change: Correction, path: Database, volunteer: Volunteer) -> SightingOut:
    with core.store(path) as db:
        return SightingOut.of(core.correct(db, volunteer, sighting_id, change.count))
```

FastAPI reads the signature. `sighting_id` comes from the address, `change` from the JSON body, and the return type
says what goes out. Three separate models do the work that one shared model did badly in the draft:

```python
class Incoming(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Correction(Incoming):
    count: int = Field(ge=0, le=1_000_000)


class SightingOut(BaseModel):
    """What everybody may see who may see the sighting."""

    id: int
    site: str
    species: str
    count: int
    verified: bool
```

**In:** only what may be changed. There is no `verified` to send. `extra="forbid"` answers with an error where the
default would ignore the field in silence, and `strict` refuses `"7"` and `true` as a count (lesson 16).

**Out:** a list of what may be seen. A new column in the database stays private until somebody adds it here.

`Volunteer` is a **dependency**. FastAPI calls `current_volunteer` first and passes on its result:

```python
Volunteer = Annotated[str, Depends(current_volunteer)]
```

Every endpoint that names a parameter of this type gets a checked name, or is never called. The token is a long random
text from `secrets.token_urlsafe`. The database keeps only its hash, so a stolen copy of the file contains no
usable token. That is a simple scheme that works for a small service. For passwords, or for many organisations, use an
identity provider and do not write your own.

Now the same attack:

```bash
mkdir -p .scratch20
export BIRDS_DB=.scratch20/attack.db
uv run python -W "ignore:Using" lessons/20-web-api-cli/attack.py api
```

```text
read Ana's sighting
   404 {"detail":"you have no sighting 1"}
change Ana's sighting
   404 {"detail":"you have no sighting 1"}
verify his own
   422 {"detail": [{"loc": ["body", "count"], "msg": "Field required"}, {"loc": ["body", "verified"], "msg": "Extra inputs are not permitted"}]}
report -5 birds
   422 {"detail": [{"loc": ["body", "count"], "msg": "Input should be greater than or equal to 0"}]}
weather for 'nowhere' failed: ConnectionError
ask for a strange place
   502 {"detail":"the weather service does not answer"}
ten questions about the weather at once: 0.3 s
```

### Status codes are part of the answer

| Code | Here it means |
|---|---|
| 200, 201 | Here it is; it was created |
| 401 | We do not know you. The header `WWW-Authenticate` says how to identify yourself |
| 404 | You have no such sighting |
| 413 | The body is too large. We set `max_body_size`; without it, FastAPI accepts any size |
| 422 | We understood the JSON, but the values are not acceptable |
| 500 | Our fault. The caller gets no details |
| 502 | A service behind us failed |

The core's exceptions become codes in one place, with `@app.exception_handler(core.NotFound)`. An unexpected
exception becomes a plain `Internal Server Error`, and the details go to the log. Do not catch `Exception` in an
endpoint: you would only make the answer worse.

The log is a place where secrets leak too. The text of a weather error carries the key, and our first version caught only
`ConnectionError`. A `TimeoutError` went past it, became a 500, and wrote the key into the log. So all calls to that service now
go through one small file, [outside.py](outside.py):

```python
def current_weather(site: str) -> str:
    try:
        return weather.current(site)
    except Exception as error:  # any kind: the text of each may contain the key
        reason = type(error).__name__
    raise Unavailable(reason)
```

Here a broad `except` is right. It does not hide a failure. It replaces an error that nobody may read by one that
everybody may.

### An error message that caused an error

FastAPI answers invalid JSON values by itself, with 422. Its standard answer repeats the **input**. That is helpful for
developers, and it sends back whatever was in the field. While testing this chapter we sent a text with half a
character, `"\ud800"`, which JSON can write and UTF-8 cannot. The value was refused. Then the refusal, which contained
the value, could not be encoded, and the answer was 500.

The repair is a handler of our own, which leaves the input out:

```python
@app.exception_handler(RequestValidationError)
def malformed(request: Request, error: RequestValidationError) -> Response:
    """Say where and what, but do not send the input back. json.dumps escapes text that UTF-8 cannot carry."""
    problems = [{"loc": problem["loc"], "msg": problem["msg"]} for problem in error.errors()]
    return Response(json.dumps({"detail": problems}), 422, media_type="application/json")
```

### `def` or `async def`?

Ten questions about the weather took 2.1 seconds in the draft and 0.3 in the repaired service. The function
`weather.current` is the same. The only difference is one word:

- An **`async def`** endpoint runs in the event loop. Everything inside must be awaited. One blocking call stops all
  users.
- A plain **`def`** endpoint runs in a thread from a pool. It may block, and others go on.

So the word `async` in front of ordinary code makes a service slower. Use `async def` only if every wait inside has an
`await`. With `sqlite3`, `requests` or older libraries, write `def`.

### A door for the terminal

[cli.py](cli.py) calls the same functions. `argparse`, from the standard library, turns arguments into values and
writes the help:

```python
    add = commands.add_parser("add", help="add one sighting")
    add.add_argument("site")
    add.add_argument("species")
    add.add_argument("count", type=whole_number)
```

`type` is any function that takes a text and returns a value. Ours accepts digits only, because `int` would also
accept `"1_000"`. A name without dashes is required, and a name with dashes is an option.

```bash
export BIRDS_DB=.scratch20/birds.db
birds="uv run python lessons/20-web-api-cli/cli.py"
$birds volunteer ana > .scratch20/token
$birds add --as ana "north bay" robin 3
printf 'mill pond,wren,7\nmill pond,owl,many\n' | $birds import --as ana
echo "exit code $?"
printf 'mill pond,wren,7\nGrünsee,"swift, common",14\n' | $birds import --as ana
$birds list --as ana
```

```text
1
birds: line 2: 'many' is not a whole number of birds
exit code 1
2 added
   1  north bay    robin          3
   2  mill pond    wren           7
   3  Grünsee      swift, common    14
```

Four habits make a command useful to other programs:

- **Results go to standard output, messages to standard error.** `$birds list --as ana > list.txt` contains
  sightings and nothing else. That is why `2 added` goes to standard error.
- **The exit code tells the truth.** 0 for done, 1 for "I could not do it", 2 for "you called me wrongly", which
  `argparse` uses by itself. `main` returns the number, and `sys.exit(main())` passes it on.
- **It reads standard input,** here with `import` and no file name, so that it can stand behind a `|`.
- **All or nothing.** The first import had one good line, and it was not kept. After a failure you can correct the
  file and run it again without counting the wren twice. (Running a **successful** import again does add everything again.)

Two more details came out of testing. The command reads and checks **all** lines before it opens the database. At first it
wrote each line as it arrived. The first line then locked the database, and while the command waited for the next one, the
web service answered others with a 500, "database is locked". And `list ... | head -2` ends quietly with exit code 0: when
the reader has seen enough, Python raises `BrokenPipeError`, and for a list that is no failure.

The command does not ask for a token. Whoever can open the database file can change it anyway. The rights of the file
protect this door, so `--as` is a statement and not a proof. Never offer such an option over the network.

### Two surprises in argparse

[flags.py](flags.py) has an option that an assistant might write, `type=bool`, and a dangerous one:

```python
parser.add_argument("--keep-names", type=bool, default=True)
parser.add_argument("--delete-all", action="store_true")
```

```bash
uv run python lessons/20-web-api-cli/flags.py
```

```text
['--keep-names', 'False'] Namespace(keep_names=True, delete_all=False)
['--de'] Namespace(keep_names=True, delete_all=True)
['--no-keep-names'] Namespace(keep_names=False, delete_all=False)
['--de']
usage: tidy [-h] [--keep-names | --no-keep-names] [--delete-all]
tidy: error: unrecognized arguments: --de
```

`--keep-names False` keeps the names. `bool("False")` is `True`, as is every text that is not empty. And `--de` deleted
everything: `argparse` accepts any unambiguous beginning of an option. The second half of the program shows the
repairs, `action=argparse.BooleanOptionalAction` and `allow_abbrev=False`.

### Start it, and look at the description

FastAPI describes an application. **Uvicorn** is the server that runs it. `api:app` means "the object `app` in the module
`api`". The settings come from the environment, so the same code runs on your laptop and elsewhere:

```bash
uv run uvicorn --app-dir lessons/20-web-api-cli api:app --port 6201 --log-level warning &
server=$!
until curl -s localhost:6201/openapi.json > .scratch20/openapi.json; do sleep 0.2; done
curl -s localhost:6201/sightings/3 -H "Authorization: Bearer $(cat .scratch20/token)"; echo
curl -s -w ' %{http_code}\n' localhost:6201/sightings/3
jq -c '.components.schemas.Correction' .scratch20/openapi.json
kill $server
```

```text
{"id":3,"site":"Grünsee","species":"swift, common","count":14,"verified":false}
{"detail":"Not authenticated"} 401
{"properties":{"count":{"type":"integer","maximum":1000000.0,"minimum":0.0,"title":"Count"}},"additionalProperties":false,"type":"object","required":["count"],"title":"Correction"}
```

The sighting that came in through the terminal goes out through the web. `/openapi.json` is generated from your types,
and `/docs` shows it as a page to click through. It is also the quickest review of an API: read what each request
**accepts**, and ask whether a stranger should be able to send it.

If `BIRDS_DB` is missing, or names no database, the server stops at the start with a clear message. It opens the file once
to be sure. A service that starts and fails at the
first request is worse, because the person who started it has already left. Uvicorn listens on `127.0.0.1` unless you say
otherwise. On a real network, put HTTPS in front of it: a token in plain text can be read on the way.

### Test the refusals

FastAPI's `TestClient` calls the application without a network. The tests worth having are those about things that must
**not** work. From [test_api.py](test_api.py):

```python
@pytest.mark.parametrize("method, body", [("GET", None), ("PATCH", {"count": 0})])
def test_somebody_elses_sighting_looks_like_none_at_all(clients, method, body):
    ana, ben = clients
    foreign = ben.request(method, "/sightings/1", json=body)
    missing = ben.request(method, "/sightings/999", json=body)
    assert foreign.status_code == missing.status_code == 404
```

```bash
uv run pytest -q -p no:cacheprovider --basetemp=.scratch20/tests lessons/20-web-api-cli/test_api.py 2>&1 | tail -1
rm -rf .scratch20
```

```text
34 passed, 1 warning in 29.76s
```

Two users, one object, every method. When you add an endpoint with a number in its address, add a line to that list.

## Let the tools find it

```bash
uv run ruff check --isolated --select B,BLE,S,F --output-format concise lessons/20-web-api-cli/draft.py
```

```text
lessons/20-web-api-cli/draft.py:29:62: B008 Do not perform function call `Depends` in parameter defaults; instead, perform the call within the function, or read the default from a module-level singleton variable
lessons/20-web-api-cli/draft.py:56:12: BLE001 Do not catch blind exception: `Exception`
lessons/20-web-api-cli/draft.py:57:9: B904 Within an `except` clause, raise exceptions with `raise ... from err` or `raise ... from None` to distinguish them from errors in exception handling
Found 3 errors.
```

`BLE001` points at the right place: the broad `except` that hands out the error text. `B008` concerns the older way to write
`Depends` as a default value. `Annotated`, as in `api.py`, avoids it. Neither Ruff nor the type checker mentions the serious
fault. `ty` and `mypy` accept the draft. Python has no idea that a sighting belongs to somebody. A test with two users does.

## Design guidance

- **Put rules in the core.** Doors translate.
- **Make the owner a required parameter** of every function that reads or changes a record.
- **Separate models** for creating, changing and showing. Never return a stored record as it is.
- **Refuse unknown fields and options.** Silence teaches callers the wrong thing.
- **Write `def` endpoints** unless everything inside is awaited.
- **Try settings at the start,** and stop if one is missing or wrong.
- **Read input first, then open the database.** Never wait for a person or a network inside a transaction.
- **Keep the caller's message and the log apart,** and keep secrets out of both.

## Reviewing AI-written services

1. For each address with an identifier: which line compares the owner? Is there a test with two users?
2. Which fields does each request accept? Would you let a stranger set every one of them?
3. Which fields does each response contain? What happens when a column is added?
4. Search for `str(error)` and `detail=`. Can internal text reach the caller?
5. In each `async def`: is there a call that waits without `await`?
6. For a command: does it fail with a code other than 0, and does its output stay clean in a pipe?

Then ask for proof: *"For every endpoint, write a test in which a second user with a valid token tries the same request,
and expects the answer that a missing record would give."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Users see each other's data | The record is fetched by number alone | The owner in the query |
| A user made himself an administrator | One model for input and storage | A small input model, `extra="forbid"` |
| "database is locked" now and then | A transaction waits for input or for a network | Prepare first, then write |
| All requests are slow when one is | Blocking code in `async def` | `def` |
| An internal address in an error | `detail=str(error)` | A fixed text, details in the log |
| 422 for a request that looks right | A misspelled field, or text in place of a number | Read `loc` in the answer |
| A script goes on after your command failed | It printed an error and ended with 0 | Return 1, `sys.exit(main())` |
| An option set to `False` is true | `type=bool` | `BooleanOptionalAction` |

## Break it, then fix it

[broken.py](broken.py) returns a list of sightings with the places of the nests. It checks the token and filters by
volunteer. Ben asks twice:

```bash
uv run python -W "ignore:Using" lessons/20-web-api-cli/broken.py
```

```text
[{'volunteer': 'ben', 'species': 'wren', 'nest': 'mill pond, ivy'}]
[{'volunteer': 'ana', 'species': 'eagle', 'nest': 'old quarry, third ledge'}]
```

The second answer gives away an eagle's nest. An assistant suggests random identifiers instead of 1, 2, 3, "so that nobody
can guess them". Why does that not help here? Repair the endpoint.

<details>
<summary>Hint</summary>

Ben never sent the number of a sighting. What did he send in the second request, and who believed him?

</details>

<details>
<summary>Solution</summary>

The endpoint has a parameter `volunteer` that overrides the name from the token. Its author probably thought of
coordinators. Random identifiers protect against guessing numbers, and no number was guessed. Remove the parameter:

```python
@app.get("/sightings")
def list_sightings(me: Annotated[str, Depends(current_volunteer)]) -> list[dict]:
    return [sighting for sighting in SIGHTINGS if sighting["volunteer"] == me]
```

If coordinators need the lists of others, give them an endpoint of their own, with a dependency that checks the role. A
name in a request is a wish. Only the token says who is asking.

</details>

## The story so far

Volunteers correct their own counts, and only those. The coordinator imports lists from the terminal, completely or not at
all. Both go through the same rules. We tested refusals with a handful of cases that came to mind. Lesson 21 asks how to
find the ones that do not.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| A separate core | Rules in one place, easy tests | One more file, some translating |
| 404 for foreign records | Nobody learns which numbers exist | Honest users get a vaguer message |
| Refusing unknown fields | Mistakes and attacks become visible | A client with an extra field must change |
| Your own bearer tokens | Simple, no other service | You must hand out, replace and block them yourself |
| `argparse` | Always there | More lines than a package such as Typer |

## Check yourself

**1. A service checks a valid token on every endpoint. Is it safe?**

<details>
<summary>Answer</summary>

Not yet. The token answers who is asking. For each record, the service must also check whether this person may see or change
it.

</details>

**2. Why does the fixed service answer 404 and not 403 for somebody else's sighting?**

<details>
<summary>Answer</summary>

403 would confirm that the record exists. With 404, a foreign record looks like a missing one, and trying numbers teaches
nothing.

</details>

**3. A model for changes has `is_admin: bool | None = None`, "ignored by the frontend". What is the problem?**

<details>
<summary>Answer</summary>

Attackers do not use the frontend. They send the field, and the service stores it. A field that must not be changed must not
be in the input model.

</details>

**4. You change `def` to `async def` "for performance", in an endpoint that uses `sqlite3`. What happens?**

<details>
<summary>Answer</summary>

It gets worse under load. The database call now blocks the event loop, and all other requests wait. As `def`, it ran in a
thread of its own.

</details>

**5. A command prints "Error: file not found" and ends with exit code 0. Who is misled?**

<details>
<summary>Answer</summary>

Every script and every scheduled job that calls it. They look at the exit code, take the failure for a success, and go on.

</details>

## Key points

- Keep the rules in a core that knows neither HTTP nor the terminal.
- A valid token says who asks. Check for each record whether this person may.
- Accept a short list of fields, and return a short list of fields.
- Callers get a plain message. Details go to the log, without secrets.
- For commands: results to standard output, messages to standard error, and an honest exit code.

## Read more

- [FastAPI: concurrency and async](https://fastapi.tiangolo.com/async/) and [request body limits](https://fastapi.tiangolo.com/advanced/request-body-limits/)
- [argparse](https://docs.python.org/3/library/argparse.html)
- [OWASP API1: broken object-level authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)
- [Uvicorn settings](https://uvicorn.dev/settings/)

To check everything in this lesson automatically: `bash lessons/20-web-api-cli/verify.sh`

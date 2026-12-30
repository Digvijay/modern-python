# 14. Decorators: a layer around a function

[Previous: Errors and cleaning up](../13-errors-cleanup/README.md) | [Course home](../../README.md) | [Next: Files, dates and messy data](../15-files-dates-data/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 05, 09, 10 and 13

**After this lesson you can** read any `@something` above a function and say what it does; write a decorator that
keeps the name, the types and the errors of the function inside; spot the decorator that does nothing at all to an
async function; and use `functools.cache` without its traps.

## In plain words

You buy a book as a present. The shop wraps it: paper, a ribbon, a card. The book inside is the same book. The
person who receives it opens the layers from the outside to the inside.

Wrapping is handy because the shop does not need to know the present. The same paper fits a book, a kettle or a
game. But some care is needed. If nobody writes on the outside what is in the parcel, all parcels under the tree
look alike. If a second layer goes over the first, the order of opening is fixed. And if the shop loses the book
while wrapping, the prettiest paper is worth nothing.

One case is special. Sometimes the present is a voucher: "one book, to be delivered on Friday". The shop wraps the
voucher in a minute. If somebody then asks how long the book took, "one minute" is true for the paper and says
nothing about the book.

A decorator is such a wrapping for a function. It adds something before and after, and leaves the function as it is.
The voucher is an async function, and it is where most drafts go wrong.

## Words you will meet

| Word | Meaning |
|---|---|
| Decorator | A function that takes a function and returns one, usually a wrapped version |
| Wrapper | The function that takes the place of the original and calls it |
| `functools.wraps` | A helper that copies name, docstring and more from the original to the wrapper |
| Stacking | Several decorators above one function |
| `ParamSpec` | A placeholder for "the same parameters as that function", written `**P` |
| Cache | A store of earlier results, so that the work is not repeated |
| Coroutine | What a call of an async function returns: work that has not started yet |
| Descriptor | An object in a class that controls reading and writing of an attribute |

## The problem

The station at each site sends its counts over a poor connection. Two wishes come up in every such project: try again
when it fails, and show how long it takes. Neither belongs in the function that fetches the counts, and both are
wanted in many places. That is what decorators are for.

An assistant writes them in seconds. They look like those in a hundred tutorials, where the function inside is an
ordinary one. Here it is async, and neither decorator does its job.

## The first draft

The prompt:

> Write two decorators for our bird count: one prints how long a function takes, the other tries again up to three
> times when the connection fails. Use both on the function that fetches the counts of a site.

The answer, from [draft.py](draft.py):

```python
def timed(func):
    """Print how long a call takes."""

    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.1f} s")
        return result

    return wrapper


def retry(times=3):
    """Try again when the connection fails."""

    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as error:
                    print(f"attempt {attempt} failed: {error}")

        return wrapper

    return decorator


@timed
@retry(times=3)
async def fetch_counts(site):
    """Ask the station at one site for its counts."""
    await asyncio.sleep(0.5)
    reply = replies.pop(0)
```

The station is simulated. It fails on the first request and would answer the second. Each request takes half a
second.

```bash
uv run python lessons/14-decorators/draft.py
```

```text
wrapper took 0.0 s
gave up: no signal
```

It took no time, it gave up after one failure, and its name is not `fetch_counts`. No line says "attempt 1 failed".
What happened to the two decorators? Further faults do not show in this output.

<details>
<summary>What is wrong with it</summary>

1. **Both wrappers treat an async function like an ordinary one.** Calling it only creates a coroutine, the voucher.
   That takes no time and cannot fail. The wrapper returns it and is finished. The work, and the error, come later,
   outside the `try`.
2. **The name is lost.** `timed` prints the name of what it received, and that is the wrapper of `retry`.
3. **After the last failure, `retry` returns `None`.** With an ordinary function, the loop ends, and so does the
   wrapper, without an error. The caller gets "no counts" instead of "no connection".
4. **There are no type hints**, so the type checker knows nothing about `fetch_counts` any more.
5. **The retry is careless.** It asks again at once, without a pause, when the station is already in trouble. And
   `TimeoutError` is not a kind of `ConnectionError`, so a request that times out is tried once.

</details>

## How it works

### `@` is an assignment

A function is a value (lesson 05). So a function can receive another one and return a third. [byhand.py](byhand.py):

```python
def announce(func):
    print("wrapping", func.__name__)

    def wrapper(*args, **kwargs):
        print("  before")
        result = func(*args, **kwargs)
        print("  after")
        return result

    return wrapper


def total(robins, wrens):
    return robins + wrens


total = announce(total)


@announce
def difference(robins, wrens):
    return robins - wrens
```

```bash
uv run python lessons/14-decorators/byhand.py
```

```text
wrapping total
wrapping difference
now the calls
  before
  after
10
  before
  after
4
```

`total = announce(total)` and `@announce` do the same. The second is only a shorter way to write the first. After it,
the name `difference` belongs to the wrapper, and the original lives on inside, held by the closure.

There are two moments again, as in lesson 05. "wrapping" is printed once, when Python reads the file. "before" and
"after" are printed at each call. `*args, **kwargs` accept any arguments and hand them on unchanged. The `return
result` is easy to forget, and then every decorated function returns `None`.

### Write on the outside what is inside

[names.py](names.py) decorates two functions, one with a bare wrapper and one that uses `functools.wraps`:

```python
def careful(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper
```

```bash
uv run python lessons/14-decorators/names.py
```

```text
wrapper(*args, **kwargs): None
wrens(site: str, limit: int = 5): Count the wrens of one site.
```

Without `wraps`, the function has lost its name, its docstring and its parameters. That is more than cosmetics. Logs
name the wrong function, `help()` is empty, and libraries that look at parameters, such as web frameworks, see only
`*args`. Put `@functools.wraps(func)` on every wrapper.

### A decorator with settings has three levels

`@retry(times=3)` is a call. It has to return a decorator, which in turn returns a wrapper. That is why `retry` in the
draft contains two more functions. Read it from the outside in: the settings, the function, the arguments of one
call.

The brackets matter. `@retry` without them passes the function as `times`. The draft raises no error then. Calling the
"function" just returns another function. If a result prints as `<function retry.<locals>...`, look for missing
brackets.

### The layer nearest to the function comes first

[order.py](order.py) puts two layers around a function that turns text into capitals:

```python
@wrap_in("[", "]")
@wrap_in("*", "*")
def label(text):
    return text.upper()
```

```bash
uv run python lessons/14-decorators/order.py
```

```text
[*ROBIN*]
```

The lowest decorator wraps first, so it is the inner layer. A call enters from the top. For `@timed` above `@retry`,
the time includes all attempts. The other way round, each attempt would be timed on its own. Both can be right, so
decide.

### An async function hands out a voucher

Now the main fault. `fetch_counts("north bay")` does not run the function. It returns a coroutine, and the work begins
when somebody awaits it (lesson 17 explains this fully). An ordinary wrapper is long gone by then.

![Two lanes. Upper lane, ordinary wrapper: step 1 the clock starts, step 2 the call returns a coroutine at once, step 3 the wrapper prints 0.0 s and leaves its try block, step 4 the work runs and fails with nobody watching. Lower lane, async wrapper: step 1 the clock starts, step 2 the wrapper awaits the call, step 3 the work runs inside the try block, step 4 the wrapper prints the real time.](images/voucher.png)

The repair is an async wrapper that awaits. From [fixed.py](fixed.py):

```python
def retry[**P, R](
    times: int = 3, *, pause: float = 0.1
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Try an async function again when the connection fails or times out. The last failure is raised."""
    if times < 1:
        raise ValueError(f"times must be at least 1, not {times}")

    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, times):
                try:
                    return await func(*args, **kwargs)
                except (ConnectionError, TimeoutError) as error:
                    print(f"attempt {attempt} failed: {error}")
                    await asyncio.sleep(pause * 2 ** (attempt - 1))
            return await func(*args, **kwargs)

        return wrapper

    return decorator
```

The last attempt stands outside the `try`. If it fails, the caller sees the error. Zero attempts make no sense, so
`times=0` is refused when the file is read. The pause doubles each time. If many clients retry at once, add a random
part, called jitter: [lesson 16](../16-http-validation/README.md) shows it, and which errors an HTTP library raises.

```bash
uv run python lessons/14-decorators/fixed.py
```

```text
attempt 1 failed: no signal
asking the station took 1.1 s
{'robin': 3, 'wren': 7}
fetch_counts - Ask the station at one site for its counts.
attempt 1 failed: no signal
attempt 2 failed: no signal
asking the station took 1.8 s
gave up: no signal
```

The first call needed two attempts of half a second and one pause. The second call fails three times, and says so.
Your times may be a little longer. The clock is a second decorator, explained next. Its label describes the task and
does not repeat the function's name, which would be wrong after the next renaming.

### Often a context manager is the better decorator

"Do something before and after" is also what `with` does (lesson 13). A function made with `@contextmanager` can be
used in both ways, as a block and as a decorator. [blocks.py](blocks.py) compares it with a wrapper written by hand:

```python
@contextmanager
def timed(what):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{what}: {time.perf_counter() - start:.1f} s")


with timed("a block"):
    time.sleep(0.3)


@timed_by_hand
async def first():
    await asyncio.sleep(0.3)


@timed("context manager")
async def second():
    await asyncio.sleep(0.3)
```

```bash
uv run python lessons/14-decorators/blocks.py
```

```text
a block: 0.3 s
by hand: 0.0 s
context manager: 0.3 s
```

The one written by hand makes the draft's mistake. The context manager measures correctly, although nobody wrote a
word about async. **This is new in Python 3.15.** Since then, `@contextmanager` recognises async functions and
generators, and stays open until they are finished. We ran the same file on Python 3.13, and the last line said
`0.0 s`. If your code must also run on older versions, write an async wrapper.

There is less to get wrong in this form: no inner functions, no `wraps`, no `return`. It cannot call the function a
second time, so `retry` has to stay a real decorator.

### Keep the types

A decorator without hints hides everything behind it from the checker. [typed.py](typed.py) wraps two functions, once
without hints and once like this:

```python
def typed[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


@untyped
def double(count: int) -> int:
    return count * 2


@typed
def triple(count: int) -> int:
    return count * 3


print(double("4"))
print(triple("4"))
```

```bash
uv run ty check --output-format concise lessons/14-decorators/typed.py
```

```text
lessons/14-decorators/typed.py:32:14: error[invalid-argument-type] Argument is incorrect: Expected `int`, found `Literal["4"]`
Found 1 diagnostic
```

Both calls are wrong, and only `triple("4")` is reported. `double` has perfect hints, and the untyped decorator above it
makes them worthless. It is the `Any` of lesson 09, in a place where nobody looks.

Read `[**P, R]` as: "`P` stands for all parameters of the function, `R` for its result". What goes in comes out again.

### `functools.cache`, and what it holds on to

`@cache` remembers results. Asked again with the same arguments, it answers from memory. [caching.py](caching.py) uses
it well once, and then in three ways that go wrong:

```python
class Site:
    @cache
    def total(self):
        return 10

    @cached_property
    def average(self):
        return 5
```

```bash
uv run python lessons/14-decorators/caching.py
```

```text
  loading north bay
answers: 9 9
TypeError: unhashable type: 'list'
still in memory: True
still in memory: False
first await: 3
RuntimeError: cannot reuse already awaited coroutine
```

- **Arguments must be hashable.** The cache is a dictionary, and the arguments are its key. Pass a tuple, not a list.
- **On a method, the cache keeps every object alive.** `self` is an argument, so it is part of the key. The program
  deletes the site, and it is "still in memory". `cached_property` stores the result on the object, and both go
  together. (It needs an ordinary object, without `slots=True`.)
- **On an async function, it stores the voucher.** It can be used once. The second `await` fails.
- **It never forgets.** `@cache` has no limit. `@lru_cache(maxsize=1000)` drops what was not used for longest.

Cache only functions whose answer depends on nothing but their arguments: no clock, no file, no database.

### A decorator with a memory

A wrapper can keep notes in the variables around it. [state.py](state.py) has a decorator `once`, which runs a function
on the first call only. The program calls it from four threads at the same time, first without a lock, then with one,
and compares it with `@cache`:

```python
        @functools.wraps(func)
        def wrapper():
            nonlocal done, result
            with guard:
                if not done:
                    result = func()
                    done = True
            return result
```

```bash
uv run python lessons/14-decorators/state.py
```

```text
unguarded: opened 4 times by 4 threads
guarded: opened 1 times by 4 threads
cached: opened 4 times by 4 threads
```

`nonlocal` says that `done` and `result` are the variables of the surrounding function. Without it, the assignments
would create new ones inside `wrapper`. All four threads saw `done` as false, because the first had not finished. With
a lock, the others wait.

The last line is the one to remember. The documentation calls `cache` thread-safe, and that is true: its dictionary is
never damaged. It does **not** promise that the function runs only once. If "only once" matters, for a payment or for
opening a device, use a lock (lesson 18).

### Classes: decorated, and decorating attributes

A decorator can stand above a class. It receives the class and returns it, often after adding something. `@dataclass`
is one. In [classes.py](classes.py), `export` enters a class into a list and returns it unchanged:

```python
def export(cls):
    EXPORTS[cls.__name__.lower()] = cls
    return cls


class NotNegative:
    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        try:
            return vars(instance)[self.name]
        except KeyError:
            raise AttributeError(f"{self.name} has not been set") from None

    def __set__(self, instance, value):
        if value < 0:
            raise ValueError(f"{self.name} must not be negative: {value}")
        vars(instance)[self.name] = value


@export
class Visit:
    robins = NotNegative()
    wrens = NotNegative()
```

```bash
uv run python lessons/14-decorators/classes.py
```

```text
{'visit': <class '__main__.Visit'>}
{'robins': 3, 'wrens': 7}
not set yet
ValueError: wrens must not be negative: -7
```

`NotNegative` is a **descriptor**. It sits in the class, and Python calls its `__get__` and `__set__` whenever
somebody reads or writes the attribute. For a missing value it must raise an `AttributeError`, because `hasattr` and
`getattr` with a default wait for exactly that. A `KeyError` would go straight through them. `property` works this
way. If one rule applies to many attributes, a descriptor saves writing the same property five times. You will read
descriptors in libraries more often than you write them.

### When not to use one

Every decorator hides a step from the reader of the call. It is worth that when the step has **nothing to do with the
task** of the function and is needed in many places: timing, retrying, access checks, caching. If it changes the
arguments or the meaning of the result, call a function openly. If it is needed once, write it in the function, or use
a `with` block.

## Let the tools find it

ty accepts the draft. It can report the place where a decorator erases the types, with a rule that is off by default.
Ruff knows two of the traps. It reports B019 without being asked; RET503 has to be switched on:

```bash
uv run ty check --error dynamic-function-decorator-return --output-format concise lessons/14-decorators/draft.py
uv run ruff check --isolated --select B019,RET503 --output-format concise lessons/14-decorators/caching.py lessons/14-decorators/draft.py
```

```text
lessons/14-decorators/draft.py:41:1: error[dynamic-function-decorator-return] Decorator returns `Unknown`
Found 1 diagnostic
lessons/14-decorators/caching.py:21:5: B019 Use of `functools.lru_cache` or `functools.cache` on methods can lead to memory leaks
lessons/14-decorators/draft.py:25:9: RET503 Missing explicit `return` at the end of function able to return non-`None` value
Found 2 errors.
1 unsafe fix available with `--fix --unsafe-fixes`.
```

B019 finds the cache on a method, and RET503 the retry that ends without a result. For the main fault, a plain wrapper
around an async function, we switched on every rule of both tools, and none reported it. A type hint helps a little:
`retry` in the fixed version asks for a function that returns an `Awaitable`, so using it on an ordinary function is
reported. The opposite mistake needs a test.

## Design guidance

- **`functools.wraps` on every wrapper,** and `[**P, R]` in every signature.
- **Return what the function returned, and let its errors through.** A retry raises the last error.
- **Decide: ordinary or async.** Name it, hint it, and do not try to serve both unless you test both.
- **Use a context manager** if you only need "before" and "after".
- **Catch the exact error.** `except Exception` in a retry repeats programming mistakes three times.
- **Retry only what may safely happen twice.** Reading counts is safe. Sending a report twice is not.
- **Look in `functools` first,** then in a known library, and only then write your own.

## Reviewing AI-written decorators

1. Is the decorated function `async`? Then the wrapper must be `async` as well, with an `await` inside.
2. Is `functools.wraps` there?
3. Follow the last failure. Does it raise, or does the wrapper end without a `return`?
4. Is there a `@cache` on a method, on an async function, or on something that returns a list?
5. If there are two decorators, swap them in your head. Is the order intended?

A follow-up prompt: *"Write a test in which the function fails twice and then succeeds, and one in which it always
fails. Run both with an async function. The first must return the result after three calls, the second must raise
the original error."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| 0.0 seconds for a slow function | A plain wrapper around an async function | `async def wrapper`, `await` |
| A retry never retries | The same, or the error is of another kind | The same, or name the kind |
| Every log line says `wrapper` | `functools.wraps` is missing | Add it |
| A decorated function returns `None` | The wrapper does not return the result | `return func(...)` |
| The result is `<function ...>` | `@retry` without brackets | `@retry()` |
| `cannot reuse already awaited coroutine` | `@cache` on an async function | Cache the result yourself, or use a library for it |
| Memory grows with every object | `@cache` on a method | `cached_property`, or cache a plain function |
| A cached value changes by itself | The function returns a list, and a caller changed it | Return a tuple |

## Break it, then fix it

[broken.py](broken.py) writes the same report twice:

```python
@cache
def birds_of(site):
    return ["wren", "robin"]


def report(site):
    birds = birds_of(site)
    birds.sort()
    birds.insert(0, site.upper())
    return ", ".join(birds)
```

```bash
uv run python lessons/14-decorators/broken.py
```

```text
NORTH BAY, robin, wren
NORTH BAY, NORTH BAY, robin, wren
```

An assistant suggests removing `@cache`. That helps, and makes the program slow again. Find a repair that keeps the
cache and prevents the same mistake in other callers.

<details>
<summary>Hint</summary>

How many lists did `birds_of` make? Who has a reference to it after the first report? What could it return that no
caller can change?

</details>

<details>
<summary>Solution</summary>

There is one list. The cache keeps it and hands **the same one** to every caller, and `report` changes it. Return
something that cannot change, and build a new list where one is needed:

```python
@cache
def birds_of(site: str) -> tuple[str, ...]:
    return ("wren", "robin")


def report(site: str) -> str:
    return ", ".join([site.upper(), *sorted(birds_of(site))])
```

With the hint `tuple[str, ...]`, the checker reports `sort` and `insert` in the old `report` before anything runs. A
copy inside `report` would repair this caller and leave the trap open for the next.

</details>

## The story so far

Fetching counts now survives a poor connection, tells the truth about its duration, and still looks like
`fetch_counts` to people and tools. The answers themselves have not been questioned yet. Lesson 15 reads files that
people have edited by hand.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| A decorator | One line at each use, the task stays readable | A hidden step, one more level in error reports |
| A context manager | Works as a block and as a decorator | Cannot repeat or skip the call |
| A plain call inside the function | Everything visible | Repeated in each function |
| `cache` | Repeated questions cost almost nothing | Memory without a limit, old answers |
| `lru_cache(maxsize=...)` | Limited memory | A limit to choose |
| A lock in the wrapper | The work happens once | Other threads wait |

## Check yourself

**1. What does Python do with `@timed` above `def load():`?**

<details>
<summary>Answer</summary>

It creates the function, calls `timed` with it, and gives the name `load` to whatever `timed` returns. That happens
once, when the `def` is reached.

</details>

**2. A decorator reports 0.0 seconds for a request that takes two. What do you look at first?**

<details>
<summary>Answer</summary>

Whether the function is async and the wrapper is not. The wrapper then measures how long it takes to create the
coroutine.

</details>

**3. `@cache` stands above `@retry`. A call fails for good. Is the failure cached?**

<details>
<summary>Answer</summary>

If the retry raises the error, no: `cache` stores results, not errors. If the retry returns `None` after the last
attempt, yes. Then "no counts" is the answer until the program ends.

</details>

**4. Why does an untyped decorator damage a function that has perfect hints?**

<details>
<summary>Answer</summary>

The name now belongs to the wrapper, and the checker knows nothing about that. `[**P, R]` tells it that the wrapper has
the same parameters and the same result.

</details>

**5. "`functools.cache` is thread-safe, so the function runs only once." Is that right?**

<details>
<summary>Answer</summary>

No. The store is not damaged by several threads, but threads that ask before the first answer is ready all run the
function. In our test, four threads ran it four times.

</details>

## Key points

- `@decorator` is short for `func = decorator(func)`. It runs once, when the `def` is reached.
- An ordinary wrapper around an async function wraps the voucher, not the work.
- `functools.wraps` keeps the name, `[**P, R]` keeps the types, `return` keeps the result.
- For "before and after", use a context manager. Since Python 3.15 it also works on async functions.
- `cache` shares its results, keeps its arguments alive, and does not promise a single run.

## Read more

- [`functools`](https://docs.python.org/3/library/functools.html)
- [Context managers as decorators](https://docs.python.org/3/library/contextlib.html#contextlib.ContextDecorator)
- [How do I cache method calls?](https://docs.python.org/3/faq/programming.html#how-do-i-cache-method-calls)
- [Descriptor guide](https://docs.python.org/3/howto/descriptor.html)

To check everything in this lesson automatically: `bash lessons/14-decorators/verify.sh`

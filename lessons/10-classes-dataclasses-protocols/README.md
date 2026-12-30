# 10. Classes, dataclasses and protocols: one card for each thing

[Previous: Type hints](../09-type-hints/README.md) | [Course home](../../README.md) | [Next: Modelling and matching](../11-modelling-matching/README.md)

**Time:** 75 to 90 minutes | **You need:** lessons 05, 06 and 09

**After this lesson you can** read any ordinary Python class; tell what belongs to one object and what all objects
share; replace getters, setters and "managers" with something shorter; and decide when a dataclass, a function or a
plain dictionary is the better answer.

## In plain words

Think of a wooden box with index cards, one card for each bird site. The cards are printed with the same empty
fields: name, grid reference, birds seen. The printed layout is the **class**. A card that somebody has filled in is
an **object**.

If you write "3 robins" on the card for the north bay, the card for the south bay stays clean. That is the whole
point of having cards.

Now imagine that somebody glued a sheet to the lid of the box, with the heading "birds seen". People who find no such
field on their card write on the sheet in the lid. Everybody writes there, and everybody reads there, and the
sites get mixed up. Python has such a lid. What you write in the class itself, and not on the card, is shared.

And one more thing about boxes. If the cards are sorted by name, do not correct a name on a card and leave the
card where it was. It is still in the box, and nobody will find it.

## Words you will meet

| Word | Meaning |
|---|---|
| Class | The plan from which objects are made |
| Instance | One object made from a class |
| Attribute | A name that belongs to an object: `site.name` |
| Method | A function in a class, called through an object: `site.add(...)` |
| `self` | The object a method was called on; always the first parameter |
| Property | A method that is read like an attribute, without brackets |
| Dataclass | A class whose routine methods Python writes from a list of fields |
| Hash | A number computed from a value, which sets and dictionaries use to find it again |
| Dunder method | A method with two underscores on each side, such as `__eq__`, which Python calls for you |
| Protocol | A description of the methods an object needs, without a common parent class |

## The problem

A script keeps sites as dictionaries. It grows, and somebody asks an assistant for "clean, object-oriented code".
What comes back looks professional: private-looking data, getters, setters, a manager. It also has twice as many
lines, and two sites share one list of birds.

The style comes from Java, where it solves real problems. Python solves the same problems in other ways, and the
borrowed parts bring faults of their own.

## The first draft

The prompt:

> Write clean, object-oriented code for our bird count. A site has a name and a grid reference and collects
> sightings. I need the total per site, and one place where all sites are registered.

The answer, from [draft.py](draft.py), without two short methods:

```python
class Site:
    """A place where volunteers count birds."""

    name: str = ""
    grid_ref: str = ""
    sightings: list[tuple[str, int]] = []

    def __init__(self, name: str, grid_ref: str):
        self.name = name
        self.grid_ref = grid_ref

    def set_name(self, name: str) -> None:
        self.name = name

    def add_sighting(self, bird: str, count: int) -> None:
        self.sightings.append((bird, count))

    def get_total(self) -> int:
        return sum(count for _, count in self.sightings)

    def __eq__(self, other) -> bool:
        return self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)


class SiteManager:
    """Registers the sites of the count."""

    def __init__(self):
        self.sites = set()

    def add_site(self, site: Site) -> None:
        self.sites.add(site)

    def has_site(self, site: Site) -> bool:
        return site in self.sites

    def get_site_names(self) -> list[str]:
        return sorted(site.get_name() for site in self.sites)
```

The program registers two sites, adds 3 robins in the north and 7 wrens in the south, and then renames the north
site:

```bash
uv run python lessons/10-classes-dataclasses-protocols/draft.py
```

```text
north total: 10
south total: 10
sites: ['north cove', 'south bay']
is the north site registered? False
```

Three birds became ten. And the last two lines contradict each other: the north cove is in the list of names, and it
is not registered. Find the line behind each fault. Two more faults do not show in the output.

<details>
<summary>What is wrong with it</summary>

1. **`sightings = []` stands in the class**, so there is one list for all sites. `__init__` gives each site a name
   and a grid reference of its own, and forgets the list.
2. **The hash depends on the name, and the name can change.** After the renaming, the set looks for the site in the
   wrong place.
3. **Two different sites with the same name count as one.** `__eq__` and `__hash__` look only at the name. Register a
   second "mill pond" with another grid reference, and the set drops it without a word.
4. **`__eq__` trusts its argument.** `north == None` does not answer `False`. It crashes, because `None` has no
   `name`.
5. `SiteManager` is a set with longer names, and `get_name` and `set_name` do nothing that `site.name` does not do.

</details>

## How it works

### `self` is the card you are holding

[first.py](first.py):

```python
class Site:
    def __init__(self, name):
        self.name = name
        self.sightings = []

    def add(self, bird, count):
        self.sightings.append((bird, count))


north = Site("north bay")
north.add("robin", 3)
Site.add(north, "wren", 7)
print(north.name, north.sightings)
print(vars(north))
print(north)
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/first.py
```

```text
north bay [('robin', 3), ('wren', 7)]
{'name': 'north bay', 'sightings': [('robin', 3), ('wren', 7)]}
<__main__.Site object at 0xfc151a854c20>
```

`Site("north bay")` makes an empty object and passes it to `__init__`, which fills it in. There is no `new`.

The two ways to add a bird do the same. `north.add("robin", 3)` is the short form of `Site.add(north, "robin", 3)`:
Python puts the object in front as the first argument, and by convention that parameter is called `self`. If you
forget it, you get the puzzling message `add() takes 2 positional arguments but 3 were given`.

`vars(north)` shows what an ordinary object is underneath: a small dictionary of its own attributes. An assignment to
`self.something` writes into it. That also means that a typing mistake, `self.nmae = "x"`, silently creates a new
attribute.

### Reading looks further than writing

When you read `north.sightings`, Python looks on the object first. If it finds nothing there, it looks in the class,
and then in the classes above. When you **write** an ordinary attribute, `north.sightings = ...`, it writes on the
object. (Properties, further down, are the exception: the class decides what happens.)

![Reading north.sightings. Step 1: the program asks for the attribute. Step 2: Python looks on the object, which only has a name and a grid reference. Step 3: it looks in the class and finds one list. Every site ends at that same list.](images/lookup.png)

So a value in the class serves as a fallback for all objects. For a number that works. For a list it does not,
as [shared.py](shared.py) shows:

```python
class Site:
    visits = 0
    birds = []

    def visit(self, bird):
        self.visits += 1
        self.birds += [bird]


north, south = Site(), Site()
north.visit("robin")
north.visit("wren")
print("north:", north.visits, north.birds)
print("south:", south.visits, south.birds)
print("on the north object:", vars(north))
print("on the south object:", vars(south))
print("one list for both:", north.birds is south.birds)
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/shared.py
```

```text
north: 2 ['robin', 'wren']
south: 0 ['robin', 'wren']
on the north object: {'visits': 2, 'birds': ['robin', 'wren']}
on the south object: {}
one list for both: True
```

The two lines in `visit` look alike. Both read a value from the class, and both write the result on the object. The
difference is in between. For a number, `+=` makes a **new** number. For a list, it extends the list **in place** and
gives back the same list. So the north object gets an attribute `birds` of its own, and that is only a second way to
reach the shared list. The south bay was never visited, has nothing on its own card, and shows two birds.

This is the shared default of lesson 05 in a new place. The rule: in the class body, write only constants and
methods. Everything that belongs to one object gets its value in `__init__`.

### Attributes first, properties when you need them

In Java or C#, you hide a field behind methods or properties from the start, because changing it later breaks the
callers. In Python, you start with a plain attribute. If a rule appears later, you turn the attribute into a
**property**, and no caller has to change. From [properties.py](properties.py):

```python
class Visit:
    def __init__(self, counts, wind):
        self.counts = counts
        self.wind = wind

    @property
    def total(self):
        return sum(self.counts)

    @property
    def wind(self):
        return self._wind

    @wind.setter
    def wind(self, value):
        if value < 0:
            raise ValueError(f"wind cannot be negative: {value}")
        self._wind = value
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/properties.py
```

```text
12 4
visit.wind = -1: wind cannot be negative: -1
visit.total = 5: property 'total' of 'Visit' object has no setter
visit.total(): 'int' object is not callable
```

`total` is computed at each reading, so it cannot be out of date. `wind` checks each new value, including the one in
`__init__`. The underscore in `_wind` is a request, "please do not touch from outside". Python does not enforce it.

The last message appears when somebody writes brackets after a property. `visit.total` is already the number, and
`()` tries to call that number. Keep properties cheap: a reader does not expect `site.report` to open a file.

### Equal, and findable

By default, two objects are equal only if they are the same object. `__eq__` changes that. As soon as a class has an
`__eq__`, sets and dictionaries need a matching `__hash__`: **equal objects must have equal hashes, and the hash must
not change** while the object is in a set or is a key. [lost.py](lost.py) breaks the second half:

```python
north = Site("north bay")
sites = {north}
print("before:", north in sites)
north.name = "north cove"
print("after:", north in sites)
print("but it is there:", [site is north for site in sites])
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/lost.py
```

```text
before: True
after: False
but it is there: [True]
```

The set contains exactly this object and denies it. It filed the object under the hash of the old name and now
looks under the hash of the new one. That was the fourth line of the draft's output.

If you write `__eq__` without `__hash__`, Python makes the objects unusable in sets, with the message
`unhashable type`. That is a protection, not an obstacle. The way out is seldom to add a `__hash__`. Use a value
that never changes as a dictionary key, here the grid reference.

### A dataclass writes the routine parts

`__init__`, a readable `__repr__` for printing, `__eq__`: always the same work. The decorator `@dataclass` writes
them from a list of fields. From [records.py](records.py):

```python
@dataclass(frozen=True, slots=True, kw_only=True)
class Sighting:
    bird: str
    count: int = 1
    tags: list[str] = field(default_factory=list)


robin = Sighting(bird="robin", count=3)
print(robin)
print(robin == Sighting(bird="robin", count=3))
for attempt in ('Sighting("robin", 3)', 'setattr(robin, "count", 4)', 'Sighting(bird="wren", count="many")'):
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/records.py
```

```text
Sighting(bird='robin', count=3, tags=[])
True
TypeError: Sighting.__init__() takes 1 positional argument but 3 were given
FrozenInstanceError: cannot assign to field 'count'
Sighting(bird='wren', count='many', tags=[])
```

| Setting | Effect | Choose it when |
|---|---|---|
| `frozen=True` | Attributes get no new value; the object can be hashed if its fields can | The object is a fact, such as a sighting |
| `slots=True` | Only the listed attributes exist, so a misspelled one raises an error; also saves memory. The price: no `cached_property`, no weak references | There are many objects, or misspelling hurts |
| `kw_only=True` | Fields must be named in the call | More than two or three fields |
| `field(default_factory=list)` | Makes a new list for each object | The default can change |

Look at the last line of the output. The dataclass uses the hint `int` to find the field, and does not check it.
Lesson 09 explained why.

If you know C#, a frozen dataclass is the nearest relative of a `record`, with one difference: a plain `@dataclass`
can be changed.

### The guard has two gaps

A dataclass refuses `birds: list[str] = []`, which would be the fault of the draft again. Many people conclude that
shared defaults cannot happen in a dataclass. We tried two variations, in [gaps.py](gaps.py):

```python
@dataclass
class Accepted:
    name: str
    log: Log = Log()
    birds = []


north, south = Accepted("north"), Accepted("south")
north.log.lines.append("fog")
north.birds.append("robin")
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/gaps.py
```

```text
ValueError: mutable default <class 'list'> for field birds is not allowed: use default_factory
south log: ['fog']
south birds: ['robin']
```

The first line comes from a class with `birds: list[str] = []`. The other two got past the guard. It recognises
defaults that cannot be hashed, such as lists, dictionaries and sets. An object of your own class can be hashed, so
`Log()` passes. And `birds = []` has no type hint. **Without a hint it is not a field**, only a shared attribute of
the class, and the guard never sees it.

### Class methods, static methods, inheritance

[kinds.py](kinds.py) has the remaining pieces you will meet when reading:

```python
class Count:
    def __init__(self, bird, number):
        self.bird = bird
        self.number = number

    @classmethod
    def from_text(cls, text):
        bird, number = text.split(":")
        return cls(bird, int(number))

    @staticmethod
    def is_plausible(number):
        return 0 <= number < 10_000

    def describe(self):
        return f"{self.number} {self.bird}"


class NightCount(Count):
    def __init__(self, bird, number, moon="half"):
        super().__init__(bird, number)
        self.moon = moon

    def describe(self):
        return f"{super().describe()} by {self.moon} moon"
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/kinds.py
```

```text
Count -> 2 owl
NightCount -> 2 owl by half moon
False
```

- **`@classmethod`** receives the class instead of an object. Its main use is a second way to create objects, such as
  `from_text`. Called on `NightCount`, it makes a `NightCount`.
- **`@staticmethod`** receives neither. A plain function next to the class is usually simpler.
- **`class NightCount(Count)`** takes over everything from `Count` and may replace parts. `super()` reaches the
  version above. If you forget `super().__init__(...)`, `bird` and `number` do not exist.

Inheritance ties two classes tightly together. Use it for "is a special kind of", and seldom more than one level
deep. For "has a", put one object into another: a site **has** sightings. That is called composition.

### Protocols: what it can do, not where it comes from

A function that stores sightings needs something with a `save` method. It does not care what kind of thing. A
**protocol** says that. From [stores.py](stores.py):

```python
class Store(Protocol):
    def save(self, bird: str, count: int) -> None: ...


class MemoryStore:
    def __init__(self) -> None:
        self.rows: list[tuple[str, int]] = []

    def save(self, bird: str, count: int) -> None:
        self.rows.append((bird, count))


class ScreenStore:
    def save(self, bird: str) -> None:
        print(bird)


def record(store: Store) -> None:
    store.save("robin", 3)
```

`MemoryStore` does not mention `Store`. It fits because it has the right method. The older tool, an **abstract base
class**, asks for a declaration: `class FileStore(BaseStore)`. In the file, `FileStore` misspells `save` as `safe`.

```bash
uv run python lessons/10-classes-dataclasses-protocols/stores.py
uv run ty check --output-format concise lessons/10-classes-dataclasses-protocols/stores.py
```

```text
[('robin', 3)]
TypeError: ScreenStore.save() takes 2 positional arguments but 3 were given
TypeError: Can't instantiate abstract class FileStore without an implementation for abstract method 'save'
lessons/10-classes-dataclasses-protocols/stores.py:39:32: error[invalid-argument-type] Argument to function `record` is incorrect: Expected `Store`, found `ScreenStore`
lessons/10-classes-dataclasses-protocols/stores.py:39:56: error[abstract-class-instantiation] Cannot instantiate `FileStore` with unimplemented abstract method `save`
Found 2 diagnostics
```

| | Protocol | Abstract base class |
|---|---|---|
| Who declares the relation | Nobody; the shape decides | The class, by inheriting |
| Who checks | The type checker | Python as well, when an object is made |
| Shared code | Rarely | Yes, ordinary methods in the base |
| Good for | A parameter, a fake in a test, foreign classes | A family of classes that you own |

If you know C#, a protocol is an interface that a class can fulfil without knowing about it.

### Dunder methods worth knowing

Python's own syntax calls methods with special names. You write them, and you do not call them yourself.
[dunders.py](dunders.py) has a class `Logbook` with `__repr__` (how it prints), `__len__` (for `len(book)`) and
`__iter__` (for loops, `sorted` and `in`). The program then decides whether to use a book or make a new one:

```python
for name, book in {"full": Logbook("robin"), "empty": Logbook(), "missing": None}.items():
    print(name, "->", "use it" if book else "make a new one")
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/dunders.py
```

```text
Logbook(2 lines) 2 ['robin', 'wren'] True
full -> use it
empty -> make a new one
missing -> make a new one
```

An empty logbook counts as false, because an object with a `__len__` of 0 does. Adding `__len__` to a class can
therefore change every `if book:` in the program. Write `if book is not None:` when you mean "is there one".

### Stop writing classes

[fixed.py](fixed.py) does the job of the draft:

```python
@dataclass(frozen=True, slots=True)
class Sighting:
    bird: str
    count: int


@dataclass(slots=True)
class Site:
    name: str
    grid_ref: Final[str]
    sightings: list[Sighting] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(sighting.count for sighting in self.sightings)


def by_grid_ref(sites: Iterable[Site]) -> dict[str, Site]:
    """File the sites under their grid reference. Refuse a second site with the same one."""
    found: dict[str, Site] = {}
    for site in sites:
        if site.grid_ref in found:
            raise ValueError(f"{site.grid_ref} already belongs to {found[site.grid_ref].name}")
        found[site.grid_ref] = site
    return found


north = Site("north bay", "NB14")
south = Site("south bay", "SB02")
sites = by_grid_ref([north, south])
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/fixed.py
```

```text
north total: 3
south total: 7
sites: ['north cove', 'south bay']
is the north site registered? True
Site(name='north cove', grid_ref='NB14', sightings=[Sighting(bird='robin', count=3)])
```

The manager is gone. Its job was "find a site", and that is a dictionary with one rule: no two sites under one
reference. A plain `{site.grid_ref: site for ...}` would let the later site replace the earlier one in silence.

The key must not change, or the dictionary keeps using the old one. `Final` says so, and the type checker reports
an assignment to `north.grid_ref`. Python itself would allow it. Drafts are full of classes that are something else in
disguise:

| You see | It is really | Write |
|---|---|---|
| `SiteManager` with `add`, `get`, `has` | A dictionary | `sites = {}` |
| `TotalCalculator(counts).calculate()` | A function | `total(counts)` |
| A class with only static methods | A module | Functions in a file |
| `get_name()`, `set_name()` | An attribute | `site.name` |
| A class with one object for the whole program | Module-level values | Create it once and pass it on |

A class earns its place when data and behaviour belong together **and** there are several of the thing, or when a
rule about the data has to hold at all times.

## Let the tools find it

The type checker accepts the draft: every type is right. Ruff finds the sharing, in both forms:

```bash
uv run ruff check --isolated --select RUF008,RUF009,RUF012 --output-format concise lessons/10-classes-dataclasses-protocols/draft.py lessons/10-classes-dataclasses-protocols/gaps.py
```

```text
lessons/10-classes-dataclasses-protocols/draft.py:11:40: RUF012 Mutable default value for class attribute
lessons/10-classes-dataclasses-protocols/gaps.py:13:28: RUF008 Do not use mutable default values for dataclass attributes
lessons/10-classes-dataclasses-protocols/gaps.py:21:16: RUF009 Do not perform function call `Log` in dataclass defaults
lessons/10-classes-dataclasses-protocols/gaps.py:22:13: RUF012 Mutable default value for class attribute
Found 4 errors.
```

Ruff 0.17 reports all three without being asked; `--select` only keeps the output short here. We found no rule for the
changing hash or for a manager that should be a dictionary. Those are yours to see.

## Design guidance

- **Start with a function and a dictionary.** Move to a dataclass when the same keys travel together through several
  functions.
- **Make facts frozen, and things that live changeable.** A sighting is a fact. A site changes.
- **Give every changeable thing a key that never changes**, and look it up by that.
- **Ask for a protocol, not for a class,** when a function needs only one or two methods.
- **Prefer "has a" to "is a".**

## Reviewing AI-written classes

1. Look at the class body above `__init__`. Is there a list, a dictionary or an object after an `=`?
2. Make **two** objects, change one, print the other.
3. Is there a `__hash__`? Can any value that it uses change?
4. Which methods only return or set a value? Delete them.
5. Could a dictionary or a function replace the whole class? Look at names ending in Manager, Helper, Handler and
   Calculator first.

A follow-up prompt: *"Show with a test that two sites never share data, and that a site can still be found after its
name was changed. Then remove every method that only reads or sets an attribute."*

## Common mistakes

| What you see | Likely cause | Fix |
|---|---|---|
| Objects show each other's data | A list or an object in the class body | `__init__`, or `field(default_factory=...)` |
| `takes 1 positional argument but 2 were given` | `self` is missing in the definition | Add it as the first parameter |
| `'int' object is not callable` | Brackets after a property | `site.total` |
| `unhashable type: 'Site'` | `__eq__` without `__hash__`, as in a plain dataclass | Use a fixed key, or `frozen=True` |
| An object is in a set and cannot be found | A value used in the hash has changed | Key it by something constant |
| `has no attribute 'bird'` in a subclass | `super().__init__(...)` is missing | Call it first |
| A new attribute appears after a typing mistake | Ordinary objects accept any name | `slots=True`, and a type checker |

## Break it, then fix it

[broken.py](broken.py) starts this year's site as a copy of last year's. `replace` makes a new object with some
fields changed.

```python
@dataclass(frozen=True)
class Site:
    name: str
    birds: list[str]


last_year = Site("north bay 2025", ["robin"])
this_year = replace(last_year, name="north bay 2026")
this_year.birds.append("owl")
```

```bash
uv run python lessons/10-classes-dataclasses-protocols/broken.py
```

```text
Site(name='north bay 2025', birds=['robin', 'owl'])
Site(name='north bay 2026', birds=['robin', 'owl'])
```

The class is frozen, and last year's result has changed. Repair the class so that this cannot happen, and so that
the attempt fails loudly.

<details>
<summary>Hint</summary>

What exactly does `frozen=True` protect: the name `birds` on the object, or the list behind it? How many lists are
there?

</details>

<details>
<summary>Solution</summary>

Frozen means that no attribute gets a new value. The list behind the attribute can still change, and `replace` passes
the same list on. Give a frozen class only unchangeable parts:

```python
@dataclass(frozen=True)
class Site:
    name: str
    birds: tuple[str, ...]


last_year = Site("north bay 2025", ("robin",))
this_year = replace(last_year, name="north bay 2026", birds=(*last_year.birds, "owl"))
```

A tuple has no `append`, so the old line now raises an `AttributeError`. As a bonus, the object can be hashed. For a
dictionary, Python 3.15 offers `frozendict` (lesson 06).

</details>

## The story so far

Sites and sightings have names, types and a printed form, and no two sites share a list. A visit can still be
described in contradictory ways: cancelled, with a total, and planned for next week. Lesson 11 makes such a visit
impossible to write down.

## Trade-offs

| Choice | You gain | You pay |
|---|---|---|
| Plain dictionary | Nothing to define, ready for JSON | Misspelled keys, no completion |
| Dataclass | Named fields, printing, comparing | A definition to maintain |
| Frozen dataclass | Safe to share, can be a key | A new object for each change |
| Protocol | No tie between the classes | Only a checker sees a missing method early |
| Abstract base class | Python itself refuses incomplete classes | Every class must inherit |
| Inheritance | Shared code | A change above reaches everything below |

## Check yourself

**1. A class body contains `visits = 0`. Two objects run `self.visits += 1`. Do they disturb each other?**

<details>
<summary>Answer</summary>

No. Each reads the 0 from the class and writes its own number on the object. With a list and `+=` or `append`, they
would share.

</details>

**2. Why does Python not need `get_name()` "in case the rule changes later"?**

<details>
<summary>Answer</summary>

An attribute can become a property later, and `site.name` stays the same for every caller.

</details>

**3. An object is stored in a set, then one of its fields changes, and the set no longer finds it. Why?**

<details>
<summary>Answer</summary>

Its hash is computed from that field. The set looks in the place for the new hash, while the object lies in the place
for the old one.

</details>

**4. In a dataclass, somebody writes `tags = []`. No error appears. Is it safe?**

<details>
<summary>Answer</summary>

No. Without a type hint it is no field, so the dataclass does not check it, and all objects share the list. Write
`tags: list[str] = field(default_factory=list)`.

</details>

**5. A test needs a fake store. `Store` is a protocol. What must the fake inherit from?**

<details>
<summary>Answer</summary>

Nothing. It needs a `save` method with matching parameters and result.

</details>

## Key points

- The class body is shared by all objects. What belongs to one object is set in `__init__`.
- Reading looks on the object, then in the class. Writing an ordinary attribute goes to the object, but `+=` on a
  shared list changes that list first.
- Start with attributes. A property can replace one later without any change for callers.
- A hash must not depend on something that changes.
- A dataclass refuses `[]` as a default, but not your own objects, and it ignores names without a hint.
- Many classes in a draft are a function or a dictionary in disguise.

## Read more

- [Classes](https://docs.python.org/3/tutorial/classes.html)
- [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- [Special method names](https://docs.python.org/3/reference/datamodel.html#special-method-names)
- [Protocols, in the typing specification](https://typing.python.org/en/latest/spec/protocol.html)

To check everything in this lesson automatically: `bash lessons/10-classes-dataclasses-protocols/verify.sh`

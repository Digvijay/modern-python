#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
types() { uv run ty check --output-format concise "$@"; }
lint() { uv run ruff check --no-cache --isolated --select RUF008,RUF009,RUF012 --output-format concise "$@"; }
run() { uv run python - <<<"$1"; }

check "the draft's sites share their sightings" says "north total: 10
south total: 10" py draft.py
check "and a renamed site is lost" says "is the north site registered? False" py draft.py
check "the type checker accepts the draft" types draft.py
check "comparing its site with None crashes" says "'NoneType' object has no attribute 'name'" run "
from draft import Site
Site('north bay', 'NB14') == None"
check "a method call passes the object first" says "[('robin', 3), ('wren', 7)]" py first.py
check "a forgotten self gives a puzzling count" says "add() takes 2 positional arguments but 3 were given" run "
class Site:
    def add(bird, count): ...
Site().add('robin', 3)"
check "+= makes an own number but changes the shared list" says "south: 0 ['robin', 'wren']
on the north object: {'visits': 2, 'birds': ['robin', 'wren']}
on the south object: {}
one list for both: True" py shared.py
check "a property is written through the class, not on the object" says "{'_wind': 4}" run "
class Visit:
    @property
    def wind(self): return self._wind
    @wind.setter
    def wind(self, value): self._wind = value
visit = Visit()
visit.wind = 4
print(vars(visit))"
check "the draft takes two sites with one name for one" says "sites: 1" run "
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from draft import Site
print('sites:', len({Site('mill pond', 'MP01'), Site('mill pond', 'MP07')}))"
check "slots cost the cached property" says "No '__dict__' attribute" run "
from dataclasses import dataclass
from functools import cached_property
@dataclass(slots=True)
class Site:
    @cached_property
    def total(self): return 1
Site().total"
check "and weak references" says "cannot create weak reference" run "
import weakref
from dataclasses import dataclass
@dataclass(slots=True)
class Site: ...
weakref.ref(Site())"
check "a property checks, refuses and is no method" says "visit.wind = -1: wind cannot be negative: -1
visit.total = 5: property 'total' of 'Visit' object has no setter
visit.total(): 'int' object is not callable" py properties.py
check "a set loses an object whose hash changed" says "after: False
but it is there: [True]" py lost.py
check "__eq__ alone makes objects unhashable" says "unhashable type: 'Site'" run "
class Site:
    def __eq__(self, other): return True
{Site()}"
check "a frozen dataclass refuses changes" says "FrozenInstanceError: cannot assign to field 'count'" py records.py
check "but does not check types" says "Sighting(bird='wren', count='many', tags=[])" py records.py
check "slots refuse a misspelled attribute" says "has no attribute 'cuont'" run "
from dataclasses import dataclass
@dataclass(slots=True)
class Sighting:
    count: int
Sighting(3).cuont = 4"
check "a dataclass refuses a list as default" says "mutable default <class 'list'> for field birds is not allowed" py gaps.py
check "but shares an object and a field without a hint" says "south log: ['fog']
south birds: ['robin']" py gaps.py
check "a class method makes the right class" says "NightCount -> 2 owl by half moon" py kinds.py
check "a protocol needs no inheritance" says "[('robin', 3)]" py stores.py
check "an abstract class cannot be made incomplete" says "Can't instantiate abstract class FileStore" py stores.py
check "ty finds both faulty stores" says "Found 2 diagnostics" types stores.py
check "an empty object with __len__ counts as false" says "empty -> make a new one" py dunders.py
check "ruff finds the shared list in the draft" says "draft.py:11:40: RUF012" lint draft.py
default_rules() { uv run ruff check --no-cache --isolated --output-format concise gaps.py; }
for rule in RUF008 RUF009 RUF012; do check "ruff $rule finds a gap, by default" says "$rule" default_rules; done
check "the fixed version keeps sites apart" says "north total: 3
south total: 7" py fixed.py
check "and finds a renamed site" says "is the north site registered? True" py fixed.py
check "it refuses a second site with the same reference" says "ValueError: NB14 already belongs to north bay" run "$(sed 's/"SB02"/"NB14"/' fixed.py)"
mkdir -p .verify-work
{ cat fixed.py; echo 'north.grid_ref = "XX"'; } >.verify-work/moved.py
check "ty reports a change of the key" says "Cannot assign to final attribute \`grid_ref\`" types .verify-work/moved.py
rm -rf .verify-work
check "ruff has nothing to say about it" lint fixed.py
check "nor has ty" types fixed.py
check "the exercise changes last year" says "Site(name='north bay 2025', birds=['robin', 'owl'])" py broken.py
check "a tuple makes the attempt fail" says "'tuple' object has no attribute 'append'" run "$(sed 's/list\[str\]/tuple[str, ...]/; s/\["robin"\]/("robin",)/' broken.py)"
rm -rf __pycache__
finish

import asyncio
import gc
import weakref
from functools import cache, cached_property


@cache
def load(site):
    print("  loading", site)
    return len(site)


print("answers:", load("north bay"), load("north bay"))
try:
    load(["north bay"])
except TypeError as error:
    print("TypeError:", error)


class Site:
    @cache
    def total(self):
        return 10

    @cached_property
    def average(self):
        return 5


for use in (lambda site: site.total(), lambda site: site.average):
    site = Site()
    use(site)
    watcher = weakref.ref(site)
    del site
    gc.collect()
    print("still in memory:", watcher() is not None)


@cache
async def fetch():
    return 3


async def main():
    print("first await:", await fetch())
    try:
        await fetch()
    except RuntimeError as error:
        print("RuntimeError:", error)


asyncio.run(main())

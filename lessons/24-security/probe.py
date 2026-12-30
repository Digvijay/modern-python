"""Ask four unfriendly questions of draft.py or fixed.py. Usage: python probe.py draft"""

import importlib
import random
import sys

site = importlib.import_module(sys.argv[1])


def ask(question, attempt):
    try:
        print(f"{question}: {attempt()}")
    except Exception as error:
        print(f"{question}: refused, {type(error).__name__}")


def unmix(y):
    """Undo the last step of Python's random generator, to get one number of its inner state."""
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    x = y
    for _ in range(4):
        x = y ^ ((x << 7) & 0x9D2C5680)
    y = x
    for _ in range(2):
        x = y ^ (x >> 11)
    return x


def next_code_is_known():
    state = []
    for _ in range(156):
        code = int(site.invitation(), 16)
        state += [unmix(code >> shift & 0xFFFFFFFF) for shift in (0, 32, 64, 96)]
    copy = random.Random()
    copy.setstate((3, (*state, 624), None))
    return f"{copy.getrandbits(128):032x}" == site.invitation()


def volunteer_deletes():
    site.delete({"name": "Vic", "role": "volunteer"}, 1)
    return f"yes, left are {site.search()}"


ask("Where is the hidden bird", lambda: site.search(**{"1 = 0 OR bird": "eagle owl"}))
ask("What does the private note say", lambda: site.read_note("../notes-private/nests.txt").strip())
ask("Do 156 codes give away the next one", next_code_is_known)
ask("Can a volunteer delete", volunteer_deletes)

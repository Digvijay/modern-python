"""Which of these names exist in this Python? Usage: python exists.py NAME..."""

import pkgutil
import sys

for name in sys.argv[1:]:
    try:
        pkgutil.resolve_name(name)
    except (ImportError, AttributeError):
        print(f"no   {name}")
    else:
        print(f"yes  {name}")

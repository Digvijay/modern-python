#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
export RUFF_NO_CACHE=true PYTHONDONTWRITEBYTECODE=1
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated "$@"; }

check "the draft shares the notes" says "north bay: robins 12, owls not counted, notes: too dark" py draft.py
check "the draft contradicts itself about the route" says "walked 0.8 of 0.8 km, full route: False" py draft.py
check "the fixed version keeps zero and its own notes" says "north bay: robins 12, owls 0, notes: none" py fixed.py
check "and knows that the route was walked" says "walked 800 of 800 m, full route: True" py fixed.py
check "indentation decides what belongs to the if" says "after the loop: 8
nothing here
after the loop: 0" py indent.py
check "+= changes the shared list, = + does not" says "after += : ['robin', 'wren', 'owl', 'jay']
after = +: ['robin', 'wren', 'owl', 'jay']" py names.py
check "+= on a list in a tuple fails and still changes it" says "does not support item assignment
(['robin', 'owl'], 'north bay')" py names.py
check "a shallow copy shares the inner list" says "form:    {'site': 'north bay', 'notes': ['windy']}" py copies.py
check "a deep copy does not" says "deep:    {'site': 'north bay', 'notes': []}" py copies.py
check "small numbers are shared up to 1024 in 3.15" says "257 True
1024 True
1025 False" py identity.py
check "equal texts can be two objects" says "True False" py identity.py
check "a loop and sum() give different totals" says "loop:    0.7999999999999999
sum():   0.8" py floats.py
check "// rounds down and % follows the right side" says "-7 // 2 = -4, -7 % 2 = 1" py operators.py
check "round sends a half to the even number" says "round(2.5) = 2, round(3.5) = 4" py operators.py
check "'or' with a text is always true" says "wet, says the first test" py precedence.py
check "and 'in' is not" silent_about "wet, says the second test" py precedence.py
check "comparisons chain" says "1 < 2 == True = False" py precedence.py
check "the text 0 is truthy" says "'0' True" py truth.py
check "format codes work as shown" says "3.14 km, 25.6%, 1,234 birds" py formats.py
check "a star collects the rest" says "robin ['wren', 'owl']" py unpack.py
check "x++ is a syntax error" says "SyntaxError" py -c "x = 1; x++"
check "'is' with a number in the code gives a warning" says "SyntaxWarning" py -c "x = 1; x is 300"
check "ruff finds nothing in the draft" lint draft.py
check "the type checker finds nothing in it either" uv run ty check draft.py
check "the type checker finds the condition that is always true" says "always truthy" uv run ty check precedence.py
check "ruff reports a Decimal made from a float" says "RUF032" lint floats.py
check "the fixed version is clean" lint fixed.py
check "the exercise is broken as described" says "site 3: [2, 0]" py broken.py
finish

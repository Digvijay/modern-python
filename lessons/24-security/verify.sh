#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
lint() { uv run ruff check --isolated --select S --output-format concise "$@"; }
finds() { [[ "$(lint "$1" | grep -oE ' S[0-9]{3} ' | tr -d '\n')" == "$2" ]] || { lint "$1"; return 1; }; }

check "the draft gives away a hidden sighting" says "Where is the hidden bird: [('eagle owl'" py probe.py draft
check "and a note from another folder" says "private note say: Eagle owl nest" py probe.py draft
check "156 codes give away the next one" says "give away the next one: True" py probe.py draft
check "assert stops a volunteer" says "Can a volunteer delete: refused, AssertionError" py probe.py draft
check "until Python runs with -O" says "Can a volunteer delete: yes" py -O probe.py draft
check "the fixed version refuses all four, even with -O" says "Where is the hidden bird: refused, ValueError
What does the private note say: refused, PermissionError
Do 156 codes give away the next one: False
Can a volunteer delete: refused, PermissionError" py -O probe.py fixed
check "the draft never commits a deletion, the fixed version does" py -c "
import draft, fixed
for module in (draft, fixed):
    module.delete({'role': 'organiser'}, 2)
assert draft.db.in_transaction and not fixed.db.in_transaction"
check "the fixed version notices a sighting that does not exist" says "LookupError: there is no sighting 99" py -c "import fixed; fixed.delete({'role': 'organiser'}, 99)"
check "a deletion that fails leaves the other sightings alone" py - <<'EOF'
import fixed
everything = fixed.search()
for wrong in (99, -1, None, "1 OR 1=1"):
    try:
        fixed.delete({"role": "organiser"}, wrong)
    except LookupError:
        assert fixed.search() == everything and len(everything) == 2, wrong
    else:
        raise SystemExit(f"accepted {wrong!r}")
fixed.delete({"role": "organiser"}, 2)
try:
    fixed.delete({"role": "organiser"}, 2)
except LookupError:
    assert fixed.search() == [("robin", "north bay")]
EOF
check "it refuses strange note names" py - <<'EOF'
import fixed
for name in ("", ".", "..", "/etc/hostname", "missing.txt", "a\0b", "x" * 300):
    try:
        fixed.read_note(name)
    except (OSError, ValueError):
        continue
    raise SystemExit(f"accepted {name!r}")
EOF
check "draft and fixed version do the ordinary job alike" diff <(py draft.py) <(py fixed.py)
check "a parameter finds nothing where text finds all" says "with a parameter: []" py sql.py
check "LIKE with a parameter still understands %" says "LIKE with a parameter: [('robin',), ('wren',), ('eagle owl',)]" py sql.py
check "a shell runs the second command" says "['2 robins.txt', 'and this ran as well']" py shell.py
check "a name can be an option without a shell" says "an option: ['wc (GNU coreutils)" py shell.py
check "comparing scheme, host and port sees what startswith misses" says "photos.example                 startswith: True  parts compared: True
photos.example.elsewhere.test  startswith: True  parts compared: False
photos.example@127.0.0.1       startswith: True  parts compared: False
photos.example:8443            startswith: True  parts compared: False" py addresses.py
check "strange addresses are refused, not a crash" py - <<'EOF'
from addresses import allowed
assert allowed("https://PHOTOS.example:443/a")
for url in ("", "http://photos.example/", "https://photos.example:0/", "https://photos.example:x/", "https://photos.example:99999/",
            "https://photos.example\\@127.0.0.1/", "https://[::1]/", "https://[/", "//photos.example/", "file:///etc/hostname"):
    assert not allowed(url), url
EOF
check "tar refuses by default and stops half way" says "tar: OutsideDestinationError
tar left behind: ['january.csv']" py archive.py
check "zip renames without a word" says "zip left behind: ['february.csv', 'january.csv', 'march.csv']" py archive.py
check "loading a pickle calls a function" says "this line was printed by loading a file" py loading.py
check "scrypt's default memory limit refuses the recommended cost" says "without maxmem: [digital envelope routines] memory limit exceeded" py passwords.py
check "equal passwords get different hashes" says "same password, same hash? False" py passwords.py
check "a password that is too short is refused" says "at least 8 characters" py -c "import passwords; passwords.protect('')"
check "one scrypt costs more than 10,000 sha256" py - <<'EOF'
import hashlib, timeit
from passwords import protect
fast = min(timeit.repeat(lambda: hashlib.sha256(b"x").digest(), number=1000)) / 1000
assert timeit.timeit(lambda: protect("robin2026"), number=1) > 10_000 * fast
EOF
check "httpx logs a key in the address, not in a header" says 'tiles?key=k3-fictional "HTTP/1.1 403 Forbidden"
httpx: HTTP Request: GET https://maps.example/tiles "HTTP' py leaks.py
check "verify=False hands the token to an impostor" says "the impostor has []
verify=False: the impostor has ['Bearer fictional']" py impostor.py
check "nested repetition and trailing spaces grow faster than the text" py - <<'EOF'
import re, timeit
def cost(pattern, text):
    return min(timeit.repeat(lambda: re.search(pattern, text), number=1, repeat=3))
assert cost(r"^(\w+\s?)*!", "a" * 22) > 10 * cost(r"^(\w+\s?)*!", "a" * 16)
assert cost(r"\s+$", " " * 8000 + "x") > 16 * cost(r"\s+$", " " * 1000 + "x")
EOF
check "ruff's S rules find two of the draft's four faults" finds draft.py " S608  S101 "
# From standard input, because files on some mounted folders look executable, which ruff reports as well.
check "and by default none" bash -c "uv run ruff check --isolated - <draft.py"
check "they miss and misjudge what the table says" finds rules.py " S608  S608  S602  S603  S607  S301  S202  S501 "
check "the fixed version is quiet" lint fixed.py
check "the type checker accepts the fixed version" uv run ty check fixed.py passwords.py
check "the exercise is broken as described" says "any function can be called here" py broken.py
check "the solution in the chapter calculates, and refuses nonsense" py - <<'EOF'
import re
from pathlib import Path

names = {}
exec(re.search(r"```python\n(import operator.*?)```", Path("README.md").read_text(), re.S)[1], names)
adjust = names["adjust"]
assert (adjust(12, "count * 2"), adjust(12, "count + 3"), adjust(12, "count - 12")) == (24, 15, 0)
for formula in ("", "count", "count // 0", "count - 100", "count * -1", "count * " + "9" * 400, "print(1)", "count ** 9"):
    try:
        adjust(12, formula)
    except ValueError:
        continue
    raise SystemExit(f"accepted {formula!r}")
EOF
check "removing the built-ins does not close eval" py -c 'assert eval("().__class__.__base__.__subclasses__().__len__()", {"__builtins__": {}}) > 100'
finish

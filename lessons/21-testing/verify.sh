#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
export COVERAGE_FILE=.verify-work/coverage
tests() { uv run pytest -q -p no:cacheprovider --tb=short "$@"; }
rm -rf .verify-work && mkdir .verify-work
trap 'rm -rf .verify-work .hypothesis' EXIT

check "the draft's tests all pass" says "4 passed" tests draft.py
check "with full coverage" says "13      0   100%" tests --cov=report --cov-report=term draft.py
check "with full branch coverage too" says "13      0      2      0   100%" tests --cov=report --cov-branch --cov-report=term draft.py
check "and yet all three functions are wrong" says "robins should be 5: 2
this should be refused: ('robin', -3)
AttributeError: 'CountServer' object has no attribute 'send'" uv run python first_use.py
check "pytest shows both sides of an assertion" says "Left contains one more item: 'robin'" tests test_first.py
check "good tests find the three faults" says "4 failed, 4 passed" tests fixed.py

cp server.py draft.py fixed.py .verify-work/ && cp report_fixed.py .verify-work/report.py
check "and accept the repaired module" says "8 passed" tests .verify-work/fixed.py
check "two of the draft's tests reject the repair" says "2 failed, 2 passed" tests .verify-work/draft.py
sed -i 's/return answer\["accepted"\]/return len(lines)/' .verify-work/report.py
check "and notice a wrong return value" says "1 failed, 7 passed" tests .verify-work/fixed.py
cp report_fixed.py .verify-work/report.py
sed -i 's/count < 0/count <= 0/' .verify-work/report.py
check "a mutation survives the good tests" says "8 passed" tests .verify-work/fixed.py
sed -i '/grey heron; 1/a\        ("wren; 0", ("wren", 0)),' .verify-work/fixed.py
check "until a row for zero is added" says "1 failed, 8 passed" tests .verify-work/fixed.py

check "a shared list makes the second test fail" says "assert 3 == 2" tests test_shared.py
check "which passes alone" says "1 passed" tests test_shared.py::test_we_start_with_two
check "date.today cannot be patched" says "cannot set 'today' attribute of immutable type" tests test_surroundings.py
check "the days are counted in December, on 31 January and on 1 February" says "3 passed" tests test_surroundings.py -k looks_forward
check "the fake never reaches the real server" uv run python -c "
import fixed
fixed.CountServer.submit = None
server = fixed.FakeServer(accepted=1)
assert not isinstance(server, fixed.CountServer) and server.submit('x', {}) == {'accepted': 1}"
check "zero sightings break the plain shares" says "ZeroDivisionError" uv run python -c "import test_shares; test_shares.shares({'robin': 0})"
check "and not the repaired ones" uv run python -c "
from test_shares import fair_shares
assert fair_shares({'robin': 0, 'wren': 0}) == {'robin': 0, 'wren': 0} and fair_shares({}) == {}
assert fair_shares({'robin': 0, 'wren': 5}) == {'robin': 0, 'wren': 100}"
check "patching where a name is defined has no effect" says "test_patched_where_it_is_defined - A" tests test_where.py
check "patching where it is used works" tests test_where.py::test_patched_where_it_is_used
check "a lazy import keeps the fake after the patch" says "assert 'FOG' == 'REAL WEATHER FOR NORTH BAY'" tests test_leak.py
check "and the same test passes alone" tests test_leak.py::test_with_the_real_one
uv run python spelling.py > .verify-work/spelling.txt
check "a plain mock accepts a wrong name" says "loose.send('north bay', {})        accepted" cat .verify-work/spelling.txt
check "one with a spec does not" says "Mock object has no attribute 'send'" cat .verify-work/spelling.txt
tests test_shares.py > .verify-work/shares.txt
check "Hypothesis finds the smallest failing count" says "counts={'robin': 1, 'wren': 1, 'owl': 1}" cat .verify-work/shares.txt
check "and nothing against the repaired shares" says "1 failed, 2 passed" cat .verify-work/shares.txt
check "the order of a set depends on the seed (1)" env PYTHONHASHSEED=1 uv run pytest -q -p no:cacheprovider test_order.py
check "the order of a set depends on the seed (2)" fails env PYTHONHASHSEED=2 uv run pytest -q -p no:cacheprovider test_order.py
check "ruff finds the assertion that never runs" says "PT017" uv run ruff check --isolated --select PT draft.py
check "the type checker finds the wrong method" says "has no attribute \`send\`" uv run ty check report.py
check "and accepts the repaired files" uv run ty check report_fixed.py
check "the exercise passes although the function is wrong" says "1 passed" tests broken.py
python3 - > .verify-work/exercise.py <<'END'
import re
from pathlib import Path

[solution] = re.findall(r"```python\n(.*?)```", Path("README.md").read_text(encoding="utf-8").split("<summary>Solution</summary>")[1], re.S)
imports, test = solution.split("\n\n\n", 1)
print(imports, Path("broken.py").read_text(encoding="utf-8").split("def test_")[0].split("\n\n", 1)[1], test, sep="\n")
END
check "the test of the solution names the wrong person" says "ana@example.org" tests .verify-work/exercise.py
sed -i 's/if person\["reported"\]/if not person["reported"]/' .verify-work/exercise.py
check "and accepts the repaired function with two late volunteers" says "1 passed" tests .verify-work/exercise.py
finish

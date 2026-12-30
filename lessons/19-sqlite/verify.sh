#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }

check "the draft shows two sites and looks right" says "totals: {'north bay': 3, 'old mill': 5}" py draft.py
orphan() { py -B -c "
import draft
print('without a site:', draft.db.execute('SELECT bird FROM sighting WHERE site_id NOT IN (SELECT id FROM site)').fetchall())"; }
check "but it stored a heron at a site that does not exist" says "without a site: [('heron',)]" orphan
check "and never closed its connection" says "ResourceWarning: unclosed database" py -X dev draft.py
in_file() { uv run python -B - 2>&1 <<EOF
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import $1 as program
with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    path = str(Path(folder, "birds.db"))
    ana = program.connect(path)
    with ana:
        if "$1" == "fixed":
            ana.executescript(program.SCHEMA)
        ana.execute("INSERT INTO site (name, contact) VALUES ('north bay', 'x')")
    print("search for _:", program.find_sites(ana, "_"))
    program.totals(ana)
    ben = sqlite3.connect(path, autocommit=False, timeout=0.2)
    try:
        with ben:
            ben.execute("INSERT INTO sighting (site_id, bird, count) VALUES (1, 'owl', 1)")
        print("ben has saved")
    except sqlite3.OperationalError as error:
        print("ben:", error)
    ben.close()
    ana.close()
EOF
}
check "reading in the draft stops another program from saving" says "ben: database is locked" in_file draft
check "reading in the fixed version does not" says "ben has saved" in_file fixed
check "an underscore is a wildcard in the draft" says "search for _: [(1, 'north bay')]" in_file draft
check "and an ordinary character in the fixed version" says "search for _: []" in_file fixed
check "the fixed version refuses the unknown site" says "rejected: FOREIGN KEY constraint failed" py fixed.py
check "and the owl of the same delivery" says "SiteTotal(name='north bay', birds=3)" py fixed.py
check "the pragma does nothing inside a transaction" says "autocommit=False        foreign_keys is 0: unknown site accepted" py pragma.py
check "and works before one is opened" says "first True, then False  foreign_keys is 1: FOREIGN KEY" py pragma.py
check "with rolls back a failed block" says "after a bad block:  ['robin']" py transactions.py
check "with does not close the connection" says "still open after with: (1,)" py transactions.py
check "a formatted search shows the contacts" says "by_formatting: [(1, 'ana@birds.example')" py injection.py
check "a formatted search fails for O'Hara" says 'by_formatting: OperationalError: near "Hara"' py injection.py
check "an INTEGER column accepts text" says "loose: [('many', 'text')]" py values.py
check "a STRICT table does not" says "exact: cannot store TEXT value in INTEGER column" py values.py
check "handing over a date is deprecated" says "DeprecationWarning: The default date adapter" py values.py
check "an upsert adds to the old value" says "robin: +4 makes 7" py rows.py
check "a row becomes a dataclass by name" says "Tally(bird='robin', count=7)" py rows.py
many_slower() { py speed.py | tee /dev/stderr | awk '/commit per row/ { exit !($11 > 5) }'; }
check "a commit per row is many times slower" many_slower
check "an index turns a scan into a search" says "no index:   SCAN sighting
with index: SEARCH sighting USING INDEX" py plan.py
check "a function around the column switches it off" says "with lower: SCAN sighting" py plan.py
check "LIKE needs an index that ignores case" says "with LIKE:  SCAN sighting
no case:    SEARCH sighting USING INDEX sighting_any_case" py plan.py
check "and the index is far faster" says "faster with the index: True" py plan.py
check "one query per site means 501 queries" says "one_per_site: 501 queries
one_join: 1 queries
same result: True" py queries.py
check "an open reader stops a commit" says "Ana commits while Ben has only read: database is locked" py locked.py
check "but not in WAL mode" says "Ana commits while Ben has only read: ok" py locked.py
check "migrations run once" says "second start
  version 3" py migrate.py
check "ruff finds the query made with an f-string" says "S608" uv run ruff check --isolated --select S,B --output-format concise draft.py
check "and nothing in the fixed version" uv run ruff check --isolated --select S,B fixed.py
check "the type checker accepts the fixed version" uv run ty check fixed.py
check "the exercise loses everything" says "saved: 3
found: 0" py broken.py
finish

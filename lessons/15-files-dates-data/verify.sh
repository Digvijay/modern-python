#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
py() { uv run python "$@"; }
draft() { py draft.py volunteers.csv; }
fixed() { py fixed.py volunteers.csv; }

check "the draft loses letters from a name" says '"observer": "Zo Mller"' draft
check "reads 3 June as 6 March" says '"when": "2026-03-06T06:10:00+00:00"' draft
check "calls local time UTC" says '"when": "2026-06-14T05:40:00+00:00"' draft
check "and does not mention the rejected rows" silent_about "reject" draft
check "the fixed version keeps the name" says '"observer": "Zoë Müller"' fixed
check "reads 3 June as 3 June, two hours earlier in UTC" says '"when": "2026-06-03T04:10:00+00:00"' fixed
check "and reports what it rejected" says "3 rows accepted, 2 rejected
  line 5: 'four' is not a count
  line 6: nothing in count" fixed
check "a short row stops the draft" says "TypeError: strptime() argument 1 must be str, not None" py draft.py awkward.csv
check "the fixed version keeps the good row after five bad ones" says '"bird": "wren", "count": 6}
1 rows accepted, 5 rejected' py fixed.py awkward.csv
check "and gives a reason for each" says "  line 2: nothing in when, bird, count
  line 3: too many fields
  line 4: '-4' is not a count
  line 5: 2026-03-29 02:30: the clocks changed, so this time never was, or came twice
  line 6: 2026-10-25 02:30: the clocks changed" py fixed.py awkward.csv
check "an empty file is refused as a whole" says "the file was not imported: unexpected header: None" py fixed.py /dev/null
check "a second absolute path replaces the first" says "a trap: /2026" py paths.py
check "one letter has different bytes in two encodings" says "utf-8:  b'Zo\\xc3\\xab'
cp1252: b'Zo\\xeb'" py encodings.py
check "a byte order mark sticks to the first column name" says "['\\ufeffsite', 'count']" py encodings.py
check "split breaks a quoted field, csv does not" says "'Lind, Ana', '3'" py csv_rules.py
check "without newline=\"\" Windows gets empty rows" says "[['robin', '3'], [], ['wren', '2'], []]" py csv_rules.py
check "JSON turns number keys into text" says "'per_day': {'14': 9, '15': 12}" py json_limits.py
check "and refuses a date, saying where" says "when serializing dict item 'day'" py json_limits.py
check "TOML has real dates" says "datetime.date(2026, 6, 1)" py read_settings.py
check "a temporary folder removes itself" says "outside: False" py temporary.py
check "naive and aware are never equal" says "equal? False" py naive_aware.py
in_zone() { TZ=$1 uv run python naive_aware.py; }
check "a naive time is one moment in Stockholm" says "naive one is 2026-06-14 10:00:00+00:00" in_zone Europe/Stockholm
check "and another in Tokyo" says "naive one is 2026-06-14 03:00:00+00:00" in_zone Asia/Tokyo
check "subtracting local times ignores the clock change" says "  end - start:        8:00:00
  the same, in UTC:   7:00:00" py clock_change.py
check "in autumn as well" says "  the same, in UTC:   9:00:00" py clock_change.py
check "fromisoformat reads a Z" says "read back: True" py formats.py
check "and refuses day-first dates" says "Invalid isoformat string: '14/06/2026'" py formats.py
check "utcnow is deprecated" says "DeprecationWarning: datetime.datetime.utcnow() is deprecated" py -c "from datetime import datetime; datetime.utcnow()"
check "strptime refuses a day without a year" says "ValueError: Day of month directive" py -c "from datetime import datetime; datetime.strptime('14/06', '%d/%m')"
check "UTF-8 is the default even in a C locale" says "utf-8" env LC_ALL=C uv run python -c "print(open('settings.toml').encoding.lower())"
lint() { uv run ruff check --isolated --select DTZ,B,S,PLW --output-format concise "$@"; }
check "ruff finds nothing in the draft" lint draft.py
check "but knows a naive datetime" says "DTZ001" lint naive_aware.py
check "the type checker accepts the fixed version" uv run ty check fixed.py
check "the exercise names the wrong person" says "first: Ben" py broken.py
finish

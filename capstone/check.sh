#!/usr/bin/env bash
# Grades a bird count tool by what it does with files, not by what its code looks like.
# Usage: bash capstone/check.sh [starter|solution|mine|PATH_TO_YOUR_DIRECTORY]
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
source "$root/scripts/lib.sh"

target=${1:-starter}
[[ -d "$target/birdcount" ]] || target="$here/$target"
[[ -d "$target/birdcount" ]] || { echo "No package named birdcount in: $target"; exit 2; }
target=$(cd "$target" && pwd)

# Every file of this run lives here. Git ignores the name, and the folder goes away at the end.
work="$root/.scratch-capstone-$$"
mkdir "$work" || exit 2
trap 'rm -rf "$work"' EXIT
cd "$work" || exit 2
export PYTHONPATH=$target PYTHONDONTWRITEBYTECODE=1
python=$(uv run --project "$root" python -c 'import sys; print(sys.executable)') || exit 2

# Each check starts with an empty database, and shows what the tool printed when the check fails.
db=none.db
fresh() { db="${FUNCNAME[1]}.db"; }
tool() { timeout 120 "$python" -m birdcount --db "$db" "$@"; }

# csv FILE ROW...: writes a report with a header and these rows.
csv() {
  local file=$1
  shift
  { echo "report_id,volunteer,site,species,count,seen_at"; printf '%s\n' "$@"; } >"$file"
}
noon=2026-01-10T12:00:00+00:00

# refuses FILE...: the import must end with status 1, a message on the error output and no traceback.
refuses() {
  local status
  tool import "$@" 2>errors.txt
  status=$?
  if [[ $status -ne 1 ]]; then echo "exit status $status after importing $*, expected 1"; cat errors.txt; return 1; fi
  if [[ ! -s errors.txt ]]; then echo "no message on the error output after importing $*"; return 1; fi
  if grep -q Traceback errors.txt; then echo "a volunteer would see a traceback:"; cat errors.txt; return 1; fi
}
# totals_are EXPECTED [args...]: compares the printed totals, with | for a tab and a space between lines.
totals_are() {
  local expected=$1 found
  shift
  found=$(tool totals "$@" 2>errors.txt)
  [[ "$found" == "$(tr '|~' '\t\n' <<<"$expected")" ]] && return
  printf 'expected totals:\n%s\nfound:\n%s\n' "$(tr '|~' '\t\n' <<<"$expected")" "${found:-nothing}"
  cat errors.txt
  return 1
}
# exported FILE EXPRESSION: reads the JSON file and checks a Python expression about `rows`, a list of dictionaries.
exported() {
  "$python" - "$1" "$2" <<'EOF'
import json, sys
from datetime import datetime
from pathlib import Path

rows = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["totals"]
if not eval(sys.argv[2], {"rows": rows, "datetime": datetime}):
    sys.exit(f"not true: {sys.argv[2]}\nin the export: {rows}")
EOF
}

imports_and_reports() {
  fresh
  csv plain.csv "P-1,Ana,South Bay,wren,4,$noon" "P-2,Ana,North Bay,wren,7,$noon" "P-3,Ben,North Bay,robin,2,$noon" \
    "P-4,Ben,North Bay,wren,1,$noon"
  tool import plain.csv && totals_are "North Bay|robin|2~North Bay|wren|8~South Bay|wren|4" &&
    totals_are "South Bay|wren|4" --site "South Bay"
}
export_matches() {
  fresh
  csv export.csv "E-1,Ana,South Bay,wren,4,$noon" "E-2,Ana,North Bay,wren,7,$noon"
  tool import export.csv && tool export out.json &&
    exported out.json '[(r["site"], r["species"], r["count"]) for r in rows] == [("North Bay", "wren", 7), ("South Bay", "wren", 4)]' ||
    return 1
  tool export no-such-folder/out.json 2>errors.txt
  [[ $? -eq 1 ]] && ! grep -q Traceback errors.txt || { echo "exporting to a folder that does not exist:"; cat errors.txt; return 1; }
}
quoted_fields() {
  fresh
  csv quoted.csv "Q-1,\"Smith, Ana\",\"Mill Pond, east side\",heron,2,$noon" "Q-2,\"Ben \"\"the owl\"\" Hill\",North Bay,wren,3,$noon"
  tool import quoted.csv
  totals_are "Mill Pond, east side|heron|2~North Bay|wren|3"
}
letters_survive() {
  fresh
  csv plain8.csv "L-1,Zoë,Käfertal,Mönchsgrasmücke,2,$noon"
  { printf '\xef\xbb\xbf'; echo "report_id,volunteer,site,species,count,seen_at"; echo "L-2,Jiří,Käfertal,Mönchsgrasmücke,3,$noon"; } >bom.csv
  tool import plain8.csv
  tool import bom.csv
  { echo "report_id,volunteer,site,species,count,seen_at"; printf 'L-3,Ana,K\xe4fertal,wren,1,%s\n' "$noon"; } >latin1.csv
  tool import latin1.csv
  totals_are "Käfertal|Mönchsgrasmücke|5" && tool export letters.json &&
    exported letters.json '[(r["site"], r["species"]) for r in rows] == [("Käfertal", "Mönchsgrasmücke")]'
}
zero_counts() {
  fresh
  csv zero.csv "Z-1,Ana,North Bay,kingfisher,0,$noon" "Z-2,Ana,North Bay,robin,3,$noon"
  tool import zero.csv
  totals_are "North Bay|kingfisher|0~North Bay|robin|3" && tool export zero.json &&
    exported zero.json '[(r["species"], r["count"]) for r in rows] == [("kingfisher", 0), ("robin", 3)]'
}
any_site_name() {
  fresh
  csv names.csv "S-1,Ana,Fisher's Quay,heron,2,$noon" "S-2,Ana,North Bay,robin,3,$noon"
  tool import names.csv
  totals_are "Fisher's Quay|heron|2" --site "Fisher's Quay" && totals_are "" --site "x' OR 'a' = 'a" &&
    totals_are "" --site ""
}
known_reports_replace() {
  fresh
  csv first.csv "T-1,Ana,North Bay,robin,3,$noon" "T-2,Ana,North Bay,wren,50,$noon"
  csv corrected.csv "T-2,Ana,South Bay,dunnock,5,2026-01-10T15:00:00+00:00"
  tool import first.csv
  tool import first.csv || { echo "the second import of the same file failed"; return 1; }
  totals_are "North Bay|robin|3~North Bay|wren|50" || { echo "after the same file twice"; return 1; }
  tool import corrected.csv
  totals_are "North Bay|robin|3~South Bay|dunnock|5" || { echo "after a correction of site, species, count and time"; return 1; }
  tool export corrected.json &&
    exported corrected.json 'datetime.fromisoformat(rows[1]["last_seen"]) == datetime.fromisoformat("2026-01-10T15:00:00+00:00")'
}
all_or_nothing() {
  fresh
  csv before.csv "A-1,Ana,North Bay,robin,3,$noon"
  csv half.csv "A-2,Ben,North Bay,robin,5,$noon" "A-3,Ben,North Bay,robin,many,$noon" "A-4,Ben,North Bay,robin,7,$noon"
  tool import before.csv
  tool import half.csv
  totals_are "North Bay|robin|3"
}
wrong_values_refused() {
  fresh
  local number=0 row
  csv good.csv "W-0,Ana,North Bay,starling,1000000,$noon"
  tool import good.csv
  for row in "W-1,Ana,Bad,minus,-4,$noon" "W-1,Ana,Bad,fraction,2.5,$noon" "W-1,Ana,Bad,no count,,$noon" \
    "W-1,Ana,Bad,too many,1000001,$noon" ",Ana,Bad,no id,2,$noon" "W-1,,Bad,no volunteer,2,$noon" "W-1,Ana,,no site,2,$noon" \
    "W-1,Ana,Bad,,2,$noon" "W-1,Ana,Bad,no offset,2,2026-01-10T12:00:00" "W-1,Ana,Bad,no such day,2,2026-02-30T12:00:00+00:00" \
    "W-1,Ana,Bad,seven fields,2,$noon,surprise" "W-1,Ana,Bad,five fields,2"; do
    number=$((number + 1))
    csv "wrong$number.csv" "$row"
    refuses "wrong$number.csv" || { echo "the row was: $row"; return 1; }
  done
  csv same-id.csv "W-1,Ana,Bad,first,2,$noon" "W-1,Ana,Bad,second,3,$noon"
  refuses same-id.csv || { echo "it contains the same report_id twice"; return 1; }
  no_count_column
  refuses columns.csv || { echo "it has no column named count"; return 1; }
  totals_are "North Bay|starling|1000000"
}
no_count_column() { printf 'report_id,volunteer,site,species,seen_at\nN-1,Ana,Bad,no count column,%s\n' "$noon" >columns.csv; }
refusal_is_reported() {
  fresh
  csv ben.csv "R-1,Ben,North Bay,robin,5,$noon" "R-2,Ben,North Bay,robin,6,$noon" "R-3,Ben,North Bay,robin,many,$noon"
  refuses ben.csv || return 1
  { grep -F ben.csv errors.txt | grep -qw 4; } || { echo "stderr does not name ben.csv and line 4:"; cat errors.txt; return 1; }
}
files_are_independent() {
  fresh
  csv one.csv "I-1,Ana,North Bay,robin,3,$noon"
  csv bad.csv "I-2,Ben,North Bay,robin,many,$noon"
  { echo "report_id,volunteer,site,species,count,seen_at"; printf 'I-3,Ben,K\xe4fertal,robin,1,%s\n' "$noon"; } >latin1.csv
  no_count_column
  csv last.csv "I-4,Cleo,North Bay,robin,4,$noon"
  refuses one.csv bad.csv latin1.csv columns.csv nobody.csv last.csv
  local reported=$?
  totals_are "North Bay|robin|7" && return $reported
}
moments_compared() {
  fresh
  # 23:30 in New York is later than 02:00 the next day in Berlin.
  csv zones.csv "M-1,Ana,North Bay,owl,1,2026-01-10T23:30:00-05:00" "M-2,Ben,North Bay,owl,1,2026-01-11T02:00:00+01:00"
  tool import zones.csv
  tool export zones.json &&
    exported zones.json 'datetime.fromisoformat(rows[0]["last_seen"]) == datetime.fromisoformat("2026-01-11T04:30:00+00:00")'
}
mistyped_database() {
  local command status
  db=mistyped.db
  for command in "totals" "export mistyped.json"; do
    # shellcheck disable=SC2086
    tool $command 2>errors.txt
    status=$?
    [[ $status -eq 1 ]] || { echo "exit status $status from '$command' on a database that does not exist, expected 1"; return 1; }
    [[ -s errors.txt ]] && ! grep -q Traceback errors.txt || { echo "no clear message:"; cat errors.txt; return 1; }
  done
  [[ ! -e mistyped.db ]] || { echo "an empty database was created"; return 1; }
}
# Compares processor time, not the clock, so a busy machine does not matter much.
work_grows_evenly() {
  "$python" - <<'EOF'
import resource, subprocess, sys


def cost(name, count):
    with open(f"{name}.csv", "w", encoding="utf-8") as file:
        print("report_id,volunteer,site,species,count,seen_at", file=file)
        for n in range(count):
            print(f"G-{n},Ana,Site {n % 40},robin,{n % 9},2026-01-10T12:{n % 60:02}:00+00:00", file=file)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    command = [sys.executable, "-m", "birdcount", "--db", f"{name}.db", "import", f"{name}.csv"]
    subprocess.run(command, check=True, timeout=120, stdout=subprocess.DEVNULL)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return after.ru_utime - before.ru_utime


small, large = cost("small", 4_000), cost("large", 32_000)
print(f"8 times the rows took {large / small:.1f} times the work")
sys.exit(large / small > 16)
EOF
}
tools_are_quiet() {
  uv run --project "$root" ruff check --isolated --no-cache --quiet --select E9,F --output-format concise "$target/birdcount" &&
    uv run --project "$root" ty check --project "$target" --python "$python" --output-format concise "$target/birdcount"
}

echo "Checking $target"
check "a clean file is imported and reported" imports_and_reports
check "the JSON export says the same as the totals" export_matches
check "commas and quotes inside a field are text" quoted_fields
check "names keep their letters, and unreadable files are refused" letters_survive
check "a count of zero is kept" zero_counts
check "a site name is a name, whatever it contains" any_site_name
check "the same file again changes nothing, a correction replaces" known_reports_replace
check "a file with a wrong row leaves nothing behind" all_or_nothing
check "wrong rows are refused, each of them" wrong_values_refused
check "a refusal is reported: status 1, file and line" refusal_is_reported
check "one bad file does not harm the others" files_are_independent
check "times are compared as moments" moments_compared
check "a mistyped database is an error, not an empty result" mistyped_database
check "eight times the rows is not sixty times the work" work_grows_evenly
check "linter and type checker have nothing to say" tools_are_quiet
finish

#!/usr/bin/env bash
# Checks the claims of the chapter.
cd "$(dirname "$0")"
source ../../scripts/lib.sh
work=$(cd ../.. && pwd)/.scratch20-verify
rm -rf "$work"
mkdir -p "$work"
server=
trap '[[ -z $server ]] || kill $server 2>/dev/null; rm -rf "$work"' EXIT

py() { uv run python -W "ignore:Using" "$@"; }
birds() { BIRDS_DB=$work/birds.db uv run python cli.py "$@"; }
exits() { local want=$1; shift; "$@" >/dev/null 2>&1; [[ $? -eq $want ]]; }
stdout_only() { "$@" 2>/dev/null; }
below() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a < b) }' || { echo "$1 is not below $2"; return 1; }; }
seconds() { grep -oE 'at once: [0-9.]+' <<<"$1" | cut -d' ' -f3; }
import_text() { printf "$1" | birds import --as ana; }
tests() { uv run pytest -q -p no:cacheprovider --basetemp="$work/tests" test_api.py; }
without_setting() { env -u BIRDS_DB uv run uvicorn api:app --port 6202; }
solution() {
  sed -e 's/, volunteer: str | None = None//' -e '/wanted = volunteer or me/d' -e 's/== wanted/== me/' broken.py | py -
}

stranger() { { cat broken.py; echo 'print(ben.get("/sightings", headers={"X-Token": "guess"}).status_code)'; } | py -; }

draft=$(py attack.py draft)
export BIRDS_DB=$work/attack.db
fixed=$(py attack.py api 2>&1)
unset BIRDS_DB
check "in the draft, Ben reads and changes Ana's sighting" says 'change Ana'"'"'s sighting
   200 {"id":1,"volunteer":"ana","phone":"555-0101","site":"north bay","count":0' echo "$draft"
check "verifies his own" says '"count":7,"verified":true' echo "$draft"
check "and learns a key" says "key=demo-key-7" echo "$draft"
check "in the fixed service, Ana's sighting does not exist for him" says 'change Ana'"'"'s sighting
   404 {"detail":"you have no sighting 1"}' echo "$fixed"
check "he cannot verify" says "Extra inputs are not permitted" echo "$fixed"
check "neither the answer nor the log contains the key" silent_about "demo-key" echo "$fixed"
check "a plain def endpoint serves ten callers faster" below "$(seconds "$fixed")" "$(seconds "$draft")"

birds volunteer ana >"$work/token"
check "the command adds a sighting and prints its number" says "1" birds add --as ana "north bay" robin 3
check "a wrong line stops the whole import" says "birds: line 2: 'many' is not a whole number of birds" import_text 'mill pond,wren,7\nmill pond,owl,many\n'
check "with exit code 1" exits 1 import_text 'mill pond,wren,7\nmill pond,owl,many\n'
check "and nothing of it is kept" silent_about "wren" birds list --as ana
check "a correct import works" says "2 added" import_text 'mill pond,wren,7\nGrünsee,"swift, common",14\n'
check "its message stays out of standard output" silent_about "added" stdout_only import_text 'mill pond,heron,1\n'
check "wrong use ends with exit code 2" exits 2 birds add --as ana "north bay" robin -3
check "an empty import is an error" exits 1 import_text ''
check "a misspelled name is an error" exits 1 birds list --as anna

flags=$(py flags.py 2>&1)
check "type=bool reads False as true" says "['--keep-names', 'False'] Namespace(keep_names=True" echo "$flags"
check "argparse completes --de to --delete-all" says "['--de'] Namespace(keep_names=True, delete_all=True)" echo "$flags"
check "allow_abbrev=False stops that" says "unrecognized arguments: --de" echo "$flags"

BIRDS_DB=$work/birds.db uv run uvicorn api:app --port 6203 --log-level warning >"$work/log" 2>&1 &
server=$!
for _ in $(seq 100); do curl -s localhost:6203/openapi.json >"$work/openapi.json" && break; sleep 0.2; done
check "the service shows what the command stored" says '"site":"Grünsee"' curl -s localhost:6203/sightings -H "Authorization: Bearer $(cat "$work/token")"
check "a stranger gets 401" says "401" curl -s -w ' %{http_code}' localhost:6203/sightings
check "OpenAPI lists only count for a correction" says '["count"]' jq -c '.components.schemas.Correction.properties | keys' "$work/openapi.json"
kill $server
wait $server 2>/dev/null
server=
listing=$(birds list --as ana | head -1; echo "exit codes ${PIPESTATUS[*]}")
check "a list may be cut short" says "exit codes 0 0" echo "$listing"
check "with a wrong BIRDS_DB the service does not start" says "there is no database" env BIRDS_DB="$work/typo.db" uv run uvicorn api:app --port 6202
check "without BIRDS_DB the service does not start" says "set BIRDS_DB to the database file" without_setting

check "the tests pass" tests
check "ruff does not notice the missing owner check" silent_about "sighting_id" uv run ruff check --isolated --output-format concise draft.py
check "the type checker accepts the programs" uv run ty check api.py cli.py core.py draft.py
check "the exercise is broken as described" says "old quarry, third ledge" py broken.py
check "the solution keeps the nest secret" silent_about "old quarry" solution
check "and still answers Ben" says "mill pond, ivy" solution
check "a wrong token gives 401" says "401" stranger
finish

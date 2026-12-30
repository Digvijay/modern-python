#!/usr/bin/env bash
# A new season starts: copy last year's folder, then add a package to the copy.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf season-2026 season-2027

mkdir season-2026
python3 -m venv season-2026/.venv
cp -a season-2026 season-2027

source season-2027/.venv/bin/activate
python -m pip install --quiet --disable-pip-version-check tabulate
deactivate

for season in season-2026 season-2027; do
  if "$season/.venv/bin/python" -c "import tabulate" 2> /dev/null; then
    echo "$season has tabulate"
  else
    echo "$season does not have it"
  fi
done

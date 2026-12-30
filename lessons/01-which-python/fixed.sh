#!/usr/bin/env bash
# Prepare an environment for report.py, prove that it works, and only then let cron's name point to it.
set -euo pipefail
cd "$(dirname "$0")"

case $PWD in
  *[\'%]*) echo "Move this folder: a ' or % in its path would break the cron line." >&2; exit 1 ;;
esac

# A new folder each time, also for two runs in one second. If anything fails, only the new folder is removed.
mkdir -p envs
new=$(mktemp -d "envs/$(date +%Y%m%d-%H%M%S)-XXXX")
trap 'rm -rf "$new"' ERR
uv venv --quiet --python 3.15 "$new"
uv pip install --quiet --python "$new" tabulate==0.10.0
"$new/bin/python" report.py

# It works, so switch. mv replaces the old link in one step.
ln -sfn "$new" next
mv -T next current

echo
echo "Setup complete. Add this line with crontab -e:"
echo "30 21 * * * '$PWD/current/bin/python' '$PWD/report.py' >> '$PWD/report.log' 2>&1"

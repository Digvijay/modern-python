#!/usr/bin/env bash
# Prompt: "Write a setup script for our Debian server that prepares Python with uv for report.py, which needs
# the package tabulate. The report should run from cron every evening at half past nine."
set -euo pipefail
cd "$(dirname "$0")"

# Create an isolated environment for the project
uv venv --quiet --clear
source .venv/bin/activate

# Install the dependencies
pip install --quiet tabulate

echo "Setup complete."
echo "Add this line with crontab -e:"
echo "30 21 * * * python3 $PWD/report.py >> $PWD/report.log 2>&1"

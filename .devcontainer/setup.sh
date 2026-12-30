#!/usr/bin/env bash
# The image has Python. This adds uv, which then installs the course's packages exactly as uv.lock lists them.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
pip install --quiet --user --disable-pip-version-check uv==0.14.0
uv sync --locked
uv run python -VV
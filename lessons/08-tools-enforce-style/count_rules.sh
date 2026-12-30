#!/usr/bin/env bash
# Print how many rules Ruff uses with the given options.
uv run ruff check --isolated --show-settings "$@" "$(dirname "$0")/draft.py" |
  sed -n '/linter.rules.enabled/,/^]/p' | grep -c '('

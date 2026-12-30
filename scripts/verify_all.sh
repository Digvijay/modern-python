#!/usr/bin/env bash
# Runs verify.sh for every lesson, or only the ones named.   Usage: bash scripts/verify_all.sh [NN-name ...]
set -uo pipefail
cd "$(dirname "$0")/../lessons"
lessons=("$@")
[[ $# -gt 0 ]] || lessons=(*/)
failed=()
for lesson in "${lessons[@]}"; do
  lesson=${lesson%/}
  echo "== $lesson"
  start=$SECONDS
  timeout 1500 bash "$lesson/verify.sh" || failed+=("$lesson")
  echo "($((SECONDS - start)) seconds)"
done
echo
if [[ ${#failed[@]} -gt 0 ]]; then
  echo "Failed: ${failed[*]}"
  exit 1
fi
echo "All ${#lessons[@]} lessons passed."

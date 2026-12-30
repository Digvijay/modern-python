# Shared helpers for every lesson's verify.sh. Source it, do not run it.
set -uo pipefail
# Programs print numbers and dates in the reader's language. The checks expect one format.
unset LC_ALL
export LANG=C.UTF-8
passed=0
failed=0

# check "what should be true" command [args...]: passes when the command succeeds.
check() {
  local what=$1 output
  shift
  if output=$("$@" 2>&1); then
    echo "PASS  $what"
    passed=$((passed + 1))
  else
    echo "FAIL  $what"
    echo "$output" | tail -n 8 | sed 's/^/      /'
    failed=$((failed + 1))
  fi
}

# says TEXT command [args...]: succeeds when the output contains TEXT, whatever the exit code.
says() {
  local text=$1 output
  shift
  output=$("$@" 2>&1)
  [[ "$output" == *"$text"* ]] || { echo "$output"; return 1; }
}

# silent_about TEXT command [args...]: succeeds when the output does not contain TEXT.
silent_about() {
  local text=$1 output
  shift
  output=$("$@" 2>&1)
  [[ "$output" != *"$text"* ]] || { echo "$output"; return 1; }
}

# fails command [args...]: succeeds when the command does not.
fails() { ! "$@"; }

finish() {
  echo
  echo "$passed passed, $failed failed."
  [[ $failed -eq 0 ]]
}
#!/bin/sh
# Runs every suite against the real JSFX, in the EEL2 interpreter in
# tests/eel.py (Python 3 with numpy and Pillow), after the case check: all
# at once, then how each went. A suite that fails, crashes or isn't there
# fails the run (its output is shown), and this ends with 1.
cd "$(dirname "$0")/.." || exit 1

out=$(mktemp -d) || exit 1
trap 'rm -rf "$out"' EXIT
fail=0
python3 tools/case_check.py || fail=1

suites="test_eelc test_eq test_voice test_listen test_ui test_look"
for s in $suites; do
  # each suite's own exit code, not that of anything it is piped into
  ( python3 "tests/$s.py" > "$out/$s" 2>&1; echo $? > "$out/$s.code" ) &
done
wait
for s in $suites; do
  if [ "$(cat "$out/$s.code" 2>/dev/null)" = 0 ]; then
    printf '%-16s %s\n' "$s.py" "$(tail -n 1 "$out/$s")"
  else
    fail=1
    printf '%-16s FAILED\n' "$s.py"
    cat "$out/$s"
  fi
done

[ $fail = 0 ] || echo "Some tests failed."
exit $fail

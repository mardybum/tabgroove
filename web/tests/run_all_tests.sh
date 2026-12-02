#!/bin/bash
# Runs the LMMS web build tests against a running COOP/COEP server.
# Usage: run_all_tests.sh <base_url> [chrome|firefox]   e.g. run_all_tests.sh http://127.0.0.1:8732 firefox
# Needs a Python with Playwright (PY=..., default: python3) and LMMS demo files for the project test.
set -u
BASE=${1:?base url}; export BROWSER=${2:-chrome}
HERE="$(cd "$(dirname "$0")" && pwd)"; PY=${PY:-python3}
OUT=$(mktemp -d); DEMOS="${LMMS_DEMOS:-$HERE/../../build/repro/src/data/projects/demos}"   # tree from scripts/repro-prepare.sh
pass=0; fail=0
run() { local name=$1; shift; local line; line=$("$@" 2>&1 | grep '^RESULT' | tail -1)
  case "$line" in "RESULT PASS"*) pass=$((pass+1)); echo "PASS $name";; *) fail=$((fail+1)); echo "FAIL $name: ${line:-no result}";; esac; }
cd "$OUT"
run load_play   timeout 300 "$PY" "$HERE/test_lmms.py"   "$BASE/index.html" 120 "$OUT/shot"
run beat_edit   timeout 400 "$PY" "$HERE/test_beat.py"   "$BASE/index.html" "$OUT"
run wav_export  timeout 300 "$PY" "$HERE/test_export.py" "$BASE/index.html?project=/data/projects/shorties/DirtyLove.mmpz" "$OUT/export.wav"
run persist     timeout 300 "$PY" "$HERE/test_persist.py" "$BASE/index.html?project=/data/projects/templates/default.mpt"
run save_reopen timeout 400 "$PY" "$HERE/test_save.py"   "$BASE" "$OUT"
run ladspa_project timeout 300 "$PY" "$HERE/test_project_file.py" "$BASE" "$DEMOS/Farbro-Tectonic.mmpz" "$OUT/farbro"
echo "browser=$BROWSER pass=$pass fail=$fail (artifacts: $OUT)"
[ "$fail" -eq 0 ]

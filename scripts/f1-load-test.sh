#!/bin/bash
# F1 check under load: busy loops on 3 cores while f1_loop.py loads the page N times. Heavy: run when nothing else is building.
HERE="$(cd "$(dirname "$0")/.." && pwd)"
pids=$("$HERE/scripts/cpu-load.sh" 3 600); trap 'kill $pids 2>/dev/null' EXIT; sleep 2; uptime
timeout 480 "${PY:-python3}" "$HERE/web/tests/f1_loop.py" "$1" "${2:-10}"
kill $pids 2>/dev/null; uptime

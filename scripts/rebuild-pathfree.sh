#!/bin/bash
# Rebuild deps, Qt and LMMS with -ffile-prefix-map so no build-machine paths end up in the wasm.
# Qt goes to its own prefix (the shared JSPI Qt stays untouched). Run under the heavy lock.
set -euo pipefail
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
TOOLS="${LMMS_TOOLCHAINS:-$ROOT/../toolchains}"
BASE="$(cd "$ROOT/.." && pwd)"
export EMCC_CFLAGS="-ffile-prefix-map=$BASE=/src -ffile-prefix-map=$HOME=/home"
export QT_PREFIX=$TOOLS/qt-6.12.1-wasm-jspi-mt-pathfree LMMS_QT=$TOOLS/qt-6.12.1-wasm-jspi-mt-pathfree
echo "step deps $(date +%T)"; "$ROOT/scripts/build-deps.sh" > "$ROOT/build/pf-deps.log" 2>&1
echo "step zlib $(date +%T)"; "$ROOT/scripts/build-zlib.sh" > "$ROOT/build/pf-zlib.log" 2>&1
echo "step qt $(date +%T)"; "$ROOT/scripts/build-qt-wasm-jspi.sh" pathfree > "$ROOT/build/pf-qt.log" 2>&1
echo "step lmms-configure $(date +%T)"; LMMS_BLD="$ROOT/build/lmms-pf" "$ROOT/scripts/configure-lmms.sh" > "$ROOT/build/pf-configure.log" 2>&1
echo "step lmms-build $(date +%T)"; source "${EMSDK:-$HOME/emsdk}/emsdk_env.sh" >/dev/null 2>&1
cmake --build "$ROOT/build/lmms-pf" --parallel 3 > "$ROOT/build/pf-lmms.log" 2>&1
echo "PATHFREE_DONE $(date +%T)"

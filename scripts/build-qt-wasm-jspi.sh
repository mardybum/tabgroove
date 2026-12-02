#!/bin/bash
# Build Qt 6.12.1 qtbase+qtsvg for wasm, static, threads, wasm-exceptions, JSPI.
# Usage: build-qt-wasm-jspi.sh <experiment-id>
set -euo pipefail
EXP=${1:?exp id}
QTV=6.12.1
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # this port folder (scripts/, src/, build/)
TOOLS="${LMMS_TOOLCHAINS:-$ROOT/../toolchains}"
SRC=$ROOT/src
BLD=$ROOT/build/qt-$EXP
PREFIX=${QT_PREFIX:-$TOOLS/qt-$QTV-wasm-jspi-mt}
HOST=$ROOT/qt-host/$QTV/gcc_64
source "${EMSDK:-$HOME/emsdk}/emsdk_env.sh" >/dev/null 2>&1
export CCACHE_DIR="${CCACHE_DIR:-$ROOT/../.ccache}"
mkdir -p "$BLD/qtbase" "$BLD/qtsvg"
cd "$BLD/qtbase"
"$SRC/qtbase-everywhere-src-$QTV/configure" \
  -qt-host-path "$HOST" -platform wasm-emscripten -prefix "$PREFIX" \
  -static -release -ccache \
  -feature-thread -feature-wasm-exceptions -feature-wasm-jspi \
  -no-feature-sql -qt-libpng -qt-freetype -qt-zlib -nomake examples -nomake tests \
  > configure.log 2>&1
cmake --build . --parallel 3 > build.log 2>&1
cmake --install . > install.log 2>&1
cd "$BLD/qtsvg"
"$PREFIX/bin/qt-configure-module" "$SRC/qtsvg-everywhere-src-$QTV" > configure.log 2>&1
cmake --build . --parallel 3 > build.log 2>&1
cmake --install . > install.log 2>&1
echo "QT_WASM_DONE $PREFIX"

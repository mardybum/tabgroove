#!/bin/bash
# zlib for the threaded wasm build (ZynAddSubFX reads compressed banks). The zlib in the shared emsdk
# cache may be built without atomics, which the threaded link rejects (seen as a --shared-memory link error).
set -euo pipefail
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
TOOLS="${LMMS_TOOLCHAINS:-$ROOT/../toolchains}"
source "${EMSDK:-$HOME/emsdk}/emsdk_env.sh" >/dev/null 2>&1
PREFIX=$TOOLS/lmms-deps-wasm-mt; WORK=$ROOT/build/deps; mkdir -p "$WORK"
F=$WORK/zlib-1.3.1.tar.xz
[ -f "$F" ] || curl -fsSL --retry 3 -o "$F" https://github.com/madler/zlib/releases/download/v1.3.1/zlib-1.3.1.tar.xz
echo "38ef96b8dfe510d42707d9c781877914792541133e1870841463bfa73f883e32  $F" | sha256sum -c -
rm -rf "$WORK/zlib-1.3.1"; tar -xf "$F" -C "$WORK"; cd "$WORK/zlib-1.3.1"
CFLAGS="-O2 -pthread -fwasm-exceptions" emconfigure ./configure --prefix="$PREFIX" --static
emmake make -j3 libz.a; emmake make install
echo "ZLIB_DONE"

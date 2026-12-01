#!/bin/bash
# Fetch Qt 6.12.1 qtbase + qtsvg sources, verify, extract, apply this port's qtbase patch, and install a
# host Qt 6.12.1 (needed for moc/rcc/uic when cross-compiling) with aqtinstall. Then run build-qt-wasm-jspi.sh.
set -euo pipefail
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
QTV=6.12.1; SRC=$ROOT/src; mkdir -p "$SRC"; cd "$SRC"
declare -A SUM=(
  [qtbase]=cd837bb9fd631e20439a04eaa0c2f252f19ad92fdf5adf10229d0fbc2fab2d53
  [qtsvg]=6a7157a9a0556a129ae6582c7fbe57a0d6c0b83083cfcbd38d5d4a93b30c46e1
)
for m in qtbase qtsvg; do
  f=$m-everywhere-src-$QTV.tar.xz
  [ -f "$f" ] || curl -fsSL --retry 3 -O "https://download.qt.io/official_releases/qt/6.12/$QTV/submodules/$f"
  echo "${SUM[$m]}  $f" | sha256sum -c -
  rm -rf "$m-everywhere-src-$QTV"; tar -xf "$f"
done
patch -d "qtbase-everywhere-src-$QTV" -p1 < "$ROOT/patches/qtbase-0001-emsdk7-cfgdir.patch"
python3 -m venv "$ROOT/.venv-aqt" && "$ROOT/.venv-aqt/bin/pip" -q install aqtinstall
"$ROOT/.venv-aqt/bin/aqt" install-qt linux desktop $QTV linux_gcc_64 -O "$ROOT/qt-host"
echo "QT_SOURCES_READY"

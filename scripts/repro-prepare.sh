#!/bin/bash
# Reproducibility check, step 1: fresh LMMS checkout at the pinned upstream commit + this port's patch
# series + the submodules the web build needs, then configure into a separate build directory.
# Step 2 (heavy, run under the box's build lock): cmake --build "$LMMS_BLD" --parallel 3
set -euo pipefail
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
UPSTREAM_COMMIT=7ecfabeb63497b347e87fb7b5627808a86469f01
R=${REPRO_DIR:-$ROOT/build/repro}
rm -rf "$R"; mkdir -p "$R"; cd "$R"
git init -q src && cd src
git remote add origin https://github.com/LMMS/lmms.git
git fetch -q --depth 1 origin "$UPSTREAM_COMMIT" && git checkout -q FETCH_HEAD
git -c user.name=repro -c user.email=repro@invalid am -q "$ROOT"/patches/lmms/*.patch
for m in src/3rdparty/ringbuffer src/3rdparty/hiir/hiir plugins/LadspaEffect/swh/ladspa \
         plugins/LadspaEffect/tap/tap-plugins plugins/LadspaEffect/cmt/cmt plugins/LadspaEffect/calf/veal \
         plugins/ZynAddSubFx/zynaddsubfx plugins/FreeBoy/game-music-emu plugins/Sid/resid/resid; do
  git submodule update -q --init --depth 1 "$m"
done
echo "tree: $(git rev-parse --short HEAD) on upstream $(git rev-parse --short HEAD~$(ls "$ROOT"/patches/lmms/*.patch | wc -l))"
LMMS_SRC="$R/src" LMMS_BLD="$R/build" "$ROOT/scripts/configure-lmms.sh" > "$R/configure.log" 2>&1
grep -E "static plugins|static LADSPA" "$R/configure.log"
echo "REPRO_CONFIGURED $R/build"

#!/bin/bash
# Configure LMMS (patched tree) against the JSPI Qt and the wasm deps.
set -euo pipefail
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # this port folder (scripts/, src/, build/)
TOOLS="${LMMS_TOOLCHAINS:-$ROOT/../toolchains}"
source "${EMSDK:-$HOME/emsdk}/emsdk_env.sh" >/dev/null 2>&1
SRC=${LMMS_SRC:-$ROOT/src/lmms-upstream}
BLD=${LMMS_BLD:-$ROOT/build/lmms}
QT=${LMMS_QT:-$TOOLS/qt-6.12.1-wasm-jspi-mt}
DEPS=$TOOLS/lmms-deps-wasm-mt
export PKG_CONFIG_PATH=$DEPS/lib/pkgconfig PKG_CONFIG_LIBDIR=$DEPS/lib/pkgconfig
export CCACHE_DIR="${CCACHE_DIR:-$ROOT/../.ccache}"
PLUGINS=${PLUGINS:-"AudioFileProcessor Kicker TripleOscillator Amplifier BassBooster BitInvader Bitcrush Compressor CrossoverEQ Delay Dispersion DualFilter DynamicsProcessor Eq Flanger FrequencyShifter GranularPitchShifter LOMM LadspaEffect Lb302 Monstro MultitapEcho Nes Organic PeakControllerEffect ReverbSC Sfxr SlewDistortion SpectrumAnalyzer StereoEnhancer StereoMatrix Vectorscope Vibed Watsyn WaveShaper FreeBoy Sid"}   # ZynAddSubFx left out: GPL-2.0-only, cannot be combined with Qt's GPL-3.0-only wasm parts
"$QT/bin/qt-cmake" -S "$SRC" -B "$BLD" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$DEPS" -DCMAKE_FIND_ROOT_PATH="$DEPS;$QT" \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DWANT_QT6=ON -DPLUGIN_LIST="$PLUGINS" \
  -DWANT_ALSA=OFF -DWANT_CALF=ON -DWANT_CAPS=ON -DWANT_CARLA=OFF -DWANT_CMT=ON -DWANT_JACK=OFF -DWANT_WEAKJACK=OFF \
  -DWANT_LV2=OFF -DWANT_SUIL=OFF -DWANT_MP3LAME=OFF -DWANT_OGGVORBIS=ON -DWANT_PULSEAUDIO=OFF -DWANT_PORTAUDIO=OFF \
  -DWANT_SNDIO=OFF -DWANT_SDL=OFF -DWANT_SF2=OFF -DWANT_GIG=OFF -DWANT_SID=ON -DWANT_STK=OFF -DWANT_SWH=ON \
  -DWANT_TAP=ON -DWANT_VST=OFF -DWANT_VST_32=OFF -DWANT_VST_64=OFF -DWANT_WINMM=OFF \
  "$@"

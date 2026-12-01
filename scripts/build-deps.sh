#!/bin/bash
# LMMS deps for wasm32 + pthreads + wasm-exceptions (must match the JSPI Qt).
# Idea for FFTW tick counter fix taken from Musical-sh/lmms-web (GPL-2.0-or-later), rewritten here.
set -euo pipefail
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # this port folder (scripts/, src/, build/)
TOOLS="${LMMS_TOOLCHAINS:-$ROOT/../toolchains}"
source "${EMSDK:-$HOME/emsdk}/emsdk_env.sh" >/dev/null 2>&1
PREFIX=$TOOLS/lmms-deps-wasm-mt
WORK=$ROOT/build/deps
JOBS=3
export CFLAGS="-O2 -pthread -fwasm-exceptions" CXXFLAGS="-O2 -pthread -fwasm-exceptions"
export CCACHE_DIR="${CCACHE_DIR:-$ROOT/../.ccache}"
mkdir -p "$WORK" "$PREFIX"
fetch() { local url=$1 sum=$2 file="$WORK/${1##*/}"
  [ -f "$file" ] || curl -fsSL --retry 3 -o "$file" "$url"
  echo "$sum  $file" | sha256sum -c - >&2
  tar -xf "$file" -C "$WORK"; }
cmake_lib() { local src=$1 name=$2; shift 2
  emcmake cmake -S "$src" -B "$WORK/build-$name" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$PREFIX" -DBUILD_SHARED_LIBS=OFF -DCMAKE_PREFIX_PATH="$PREFIX" \
    -DCMAKE_FIND_ROOT_PATH="$PREFIX" -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache "$@"
  cmake --build "$WORK/build-$name" -j $JOBS; cmake --install "$WORK/build-$name"; }

fetch https://github.com/libsndfile/libsamplerate/releases/download/0.2.2/libsamplerate-0.2.2.tar.xz 3258da280511d24b49d6b08615bbe824d0cacc9842b0e4caf11c52cf2b043893
cmake_lib "$WORK/libsamplerate-0.2.2" samplerate -DBUILD_TESTING=OFF -DLIBSAMPLERATE_EXAMPLES=OFF -DLIBSAMPLERATE_INSTALL=ON
fetch https://downloads.xiph.org/releases/ogg/libogg-1.3.5.tar.xz c4d91be36fc8e54deae7575241e03f4211eb102afb3fc0775fbbc1b740016705
cmake_lib "$WORK/libogg-1.3.5" ogg -DINSTALL_DOCS=OFF -DBUILD_TESTING=OFF
fetch https://downloads.xiph.org/releases/vorbis/libvorbis-1.3.7.tar.xz b33cc4934322bcbf6efcbacf49e3ca01aadbea4114ec9589d1b1e9d20f72954b
cmake_lib "$WORK/libvorbis-1.3.7" vorbis
fetch https://downloads.xiph.org/releases/flac/flac-1.4.3.tar.xz 6c58e69cd22348f441b861092b825e591d0b822e106de6eb0ee4d05d27205b70
cmake_lib "$WORK/flac-1.4.3" flac -DBUILD_CXXLIBS=OFF -DBUILD_PROGRAMS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_TESTING=OFF -DBUILD_DOCS=OFF -DINSTALL_MANPAGES=OFF -DWITH_OGG=ON -DWITH_STACK_PROTECTOR=OFF
fetch https://downloads.xiph.org/releases/opus/opus-1.5.2.tar.gz 65c1d2f78b9f2fb20082c38cbe47c951ad5839345876e46941612ee87f9a7ce1
cmake_lib "$WORK/opus-1.5.2" opus -DOPUS_BUILD_PROGRAMS=OFF -DOPUS_BUILD_TESTING=OFF -DOPUS_STACK_PROTECTOR=OFF -DOPUS_DISABLE_INTRINSICS=ON -DOPUS_INSTALL_PKG_CONFIG_MODULE=ON -DOPUS_INSTALL_CMAKE_CONFIG_MODULE=ON
fetch https://github.com/libsndfile/libsndfile/releases/download/1.2.2/libsndfile-1.2.2.tar.xz 3799ca9924d3125038880367bf1468e53a1b7e3686a934f098b7e1d286cdb80e
cmake_lib "$WORK/libsndfile-1.2.2" sndfile -DBUILD_PROGRAMS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_TESTING=OFF -DBUILD_REGTEST=OFF -DENABLE_EXTERNAL_LIBS=ON -DENABLE_MPEG=OFF -DENABLE_CPACK=OFF -DENABLE_PACKAGE_CONFIG=ON -DINSTALL_PKGCONFIG_MODULE=ON -DINSTALL_MANPAGES=OFF
fetch https://www.fftw.org/fftw-3.3.10.tar.gz 56c932549852cddcfafdab3820b0200c7742675be92179e59e6215b340e26467
( cd "$WORK/fftw-3.3.10"
  grep -q "undef HAVE_TICK_COUNTER" kernel/timer.c || sed -i 's|^#  include "cycle.h"$|&\n#  ifdef __EMSCRIPTEN__\n#    undef HAVE_TICK_COUNTER\n#  endif|' kernel/timer.c
  grep -q "undef HAVE_TICK_COUNTER" kernel/timer.c
  emconfigure ./configure --prefix="$PREFIX" --enable-float --enable-static --disable-shared --disable-fortran --disable-threads --disable-openmp --disable-mpi --disable-doc
  emmake make -j $JOBS; emmake make install )
echo "DEPS_DONE $PREFIX"; find "$PREFIX" -name '*.a' | sort

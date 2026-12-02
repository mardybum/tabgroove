# Tabgroove

Unofficial browser build of [LMMS](https://github.com/LMMS/lmms), the free music studio.
Not affiliated with or endorsed by the LMMS project.

Live: https://tabgroove.vercel.app

Tabgroove is LMMS 1.3.0-alpha (upstream commit `7ecfabeb63497b347e87fb7b5627808a86469f01`) compiled to
WebAssembly with Qt 6.12.1 and Emscripten 7.0.1, plus a small patch series. It runs the real LMMS user
interface in a browser tab: open a demo, play it, edit beats and notes, export a WAV file, save projects in
the browser.

## What works

Checked with automated Playwright tests (`web/tests/`) in headless Chrome 156 and Firefox 159:

- LMMS window opens, demo project loads and plays with sound (sound checked by output level, not by ear)
- changing a beat in the Pattern Editor changes the audio
- File > Export renders a WAV and the browser downloads it
- projects and settings stay in the browser (IndexedDB) across reloads; Save As and reopening work
- 37 native instruments and effects (including FreeBoy and Sid) and 120 LADSPA libraries
  (CAPS, CMT, TAP, SWH, Calf/veal)

Load time to a ready window: about 6 s cold at 50 Mbit/s with Brotli (headless Chrome, median of 5).

Browsers: needs WebAssembly JSPI and cross-origin isolation, so a current Chrome or Edge (137+) or
Firefox (153+). Playwright WebKit 27.2 boots it but gave no live audio in headless tests; real Safari is
untested. Click once after the window appears to enable sound.

## Known issues

- ZynAddSubFX is not included: LMMS's ZynAddSubFX fork is GPL-2.0-only, and this module contains Qt parts
  that are GPL-3.0-only, which cannot be combined. Projects that use it load without those tracks and say so.
  (The patches still contain the in-process web support for it, for builds that do not need Qt's GPL-3.0 parts.)
- Some old demo projects report missing samples with old relative paths (e.g. `samples/empty.wav`).
- F1: Firefox headless occasionally started without sound or did not finish loading under heavy CPU load
  (once in about 36 runs); cause not found yet.
- Not built: SoundFont player (Sf2), Xpressive, GIG, Patman, Stk, VST/Carla/LV2, MIDI import/export.

## What was patched

LMMS normally loads its plugins as separate shared libraries and runs some of them in a second process;
a browser has neither, so every instrument, effect and LADSPA library is linked into one wasm module with a
generated registry instead of a directory scan, and the LADSPA libraries get per-library symbol prefixes
because they were written as separate files. Sound comes from a new audio device that renders into a ring
buffer in shared memory, which an AudioWorklet plays; Qt runs with threads and JSPI so LMMS's modal dialogs
work unchanged. Small web changes: no root check (Emscripten reports uid 0), no signal socket, working
directory created without asking, WAV export as a browser download, projects in IndexedDB.
The deployed module was built from these patches applied to upstream `7ecfabe` (local tree `f011027`); the
source tarball on the release page was made from a fresh checkout with the same patches (`ed8b868`), so the
tree hashes differ while the content is the same.

Patches against upstream LMMS: `patches/lmms/` (apply with `git am`). Qt: `patches/qtbase-0001-emsdk7-cfgdir.patch`
(Qt 6.12.1 cannot read the emsdk 7 config path otherwise).

## Build

Needs Linux, git, curl, Emscripten 7.0.1 (`EMSDK` set), cmake, ninja, ccache, perl with XML::Parser and
List::MoreUtils, Python 3 with venv/pip (for aqtinstall). All steps keep sources in `src/`, builds in `build/`, toolchains in `../toolchains/`.

1. `scripts/fetch-qt.sh` downloads and verifies Qt 6.12.1 qtbase/qtsvg, applies the Qt patch and installs a
   host Qt with aqtinstall.
2. `scripts/build-qt-wasm-jspi.sh release` builds static Qt for wasm (threads, wasm exceptions, JSPI); the
   argument only names the build directory (`build/qt-release`).
3. `scripts/build-deps.sh` and `scripts/build-zlib.sh` build libsndfile (with FLAC, Ogg, Vorbis, Opus),
   FFTW, libsamplerate and zlib for wasm.
4. `scripts/repro-prepare.sh` (deletes and recreates `build/repro`) checks out upstream LMMS at the pinned commit, applies `patches/lmms/`,
   fetches the needed submodules and configures into `build/repro/build`; then
   `cmake --build build/repro/build --parallel 3`.
The deployed module was built with `scripts/rebuild-pathfree.sh` (same steps, with
`-ffile-prefix-map` so no build-machine paths end up in the wasm; Qt's own install prefix string remains).
5. `LMMS_BLD=build/repro/build web/stage.sh` puts the site into `build/web`; serve it with COOP/COEP headers,
   e.g. `python3 web/serve.py build/web 8080`, and open http://127.0.0.1:8080/.

Steps 4 and 5 were rerun from a fresh checkout and passed the test suite; steps 1 to 3 are the scripts used on
the build machine. Tests: `web/tests/run_all_tests.sh http://127.0.0.1:8080 chrome` (needs Playwright).

## License

The deployed module is distributed under the GNU GPL version 3 (`LICENSE-GPL-3.0.txt`): LMMS is
GPL-2.0-or-later (`COPYING`), but the module also contains GPL-3.0-or-later and GPL-3.0-only parts (LMMS's
ringbuffer library, Qt's wasm platform plugin). The patches and scripts in this repository are
GPL-2.0-or-later like LMMS. Third-party components and their licenses: `web/licenses/index.txt`.
Source tarballs of the patched LMMS tree, Qt and the libraries are attached to the GitHub release.

Demo projects in the site: "Surrender-Main" by Peter Asplund (https://lmms.io/lsp/489) and "Crunk(Demo)",
both Artistic License 2.0; "DirtyLove" and "Skiessi-222", CC BY-SA (see `web/licenses/LMMS-demo-projects.txt`).
Screenshots in `press/` (`tabgroove-*.png`) show only the LMMS interface and Surrender-Main (`press/CREDITS.md`).

LMMS is a project of the LMMS developers. "LMMS" is used here only to describe what this build is based on.

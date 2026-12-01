#!/bin/bash
# Stage the LMMS web build into build/web (serve it with COOP/COEP headers, e.g. serve.py)
set -e
ROOT="${LMMS_PORT_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
B=${LMMS_BLD:-$ROOT/build/lmms}; W=$ROOT/web; O=${LMMS_WEB_OUT:-$ROOT/build/web}
mkdir -p "$O"; cp "$B"/lmms.{js,wasm,data} "$B"/qtloader.js "$W"/audio.js "$W"/persist.js "$W"/lmms-audio-worklet.js "$O"/
cp "$W"/index.html.in "$O"/index.html; rm -f "$O"/qtlogo.svg
rm -rf "$O/licenses"; cp -r "$W/licenses" "$O/licenses"

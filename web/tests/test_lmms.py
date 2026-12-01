# Headless Chrome check for the LMMS web build. Usage: python test_lmms.py <url> [timeout_s] [shotprefix]
# Waits for the LMMS window, presses play (Space), checks audio from the AudioWorklet. Prints RESULT <CODE>.
import sys, json, time
from playwright.sync_api import sync_playwright
url = sys.argv[1]; tmo = float(sys.argv[2]) if len(sys.argv) > 2 else 90
shot = sys.argv[3] if len(sys.argv) > 3 else "shot"
logs = []
with sync_playwright() as p:
    b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True, firefox_user_prefs={"media.autoplay.default": 0, "media.autoplay.blocking_policy": 0})
         if __import__("os").environ.get("BROWSER") == "firefox" else
         p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"]))
    pg = b.new_page(viewport={"width": 1366, "height": 800})
    pg.on("console", lambda m: logs.append(m.text))
    pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)))
    t0 = time.time(); pg.goto(url)
    ready = None
    while time.time() - t0 < tmo:
        st = pg.evaluate("() => ({iso: crossOriginIsolated, ready: !!globalThis.lmmsReady, a: globalThis.lmmsAudio || {}})")
        if st["ready"]: ready = time.time() - t0; break
        # dismiss modal dialogs (e.g. "plugin not found") that block project loading
        if time.time() - t0 > 12 and int(time.time() - t0) % 3 == 0:
            # OK buttons of "plugin not found" and "error report" dialogs (keyboard Enter is not delivered)
            for y in range(400, 472, 9): pg.mouse.click(872, y)
        if any(l.startswith("PAGEERROR") or "Aborted" in l for l in logs): break
        time.sleep(1)
    pg.screenshot(path=shot + "-loaded.png")
    a0 = pg.evaluate("() => Object.assign({}, globalThis.lmmsAudio || {})")
    played = False
    if ready is not None:
        time.sleep(3)
        pg.mouse.click(59, 161); played = True  # Song-Editor play button
        time.sleep(8)
        pg.screenshot(path=shot + "-playing.png")
    a1 = pg.evaluate("() => Object.assign({}, globalThis.lmmsAudio || {})")
    b.close()
errs = [l for l in logs if "PAGEERROR" in l or "Aborted" in l or "rror" in l][:8]
if ready is None: code = "FAIL_NO_WINDOW"
elif a1.get("error"): code = "FAIL_AUDIO_INIT"
elif a1.get("rms", 0) < 0.005: code = "FAIL_SILENT"
else: code = "PASS_WINDOW_AND_SOUND"
print("RESULT", code, json.dumps({"ready_s": ready, "audio_before_play": a0, "audio_after_play": a1}), "ERR:", json.dumps(errs)[:800])
print("LOGTAIL", json.dumps(logs[-25:])[:3000])

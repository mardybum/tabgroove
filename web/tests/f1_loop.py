# Known issue F1 (README): repeat page loads and classify the audio start. Usage: f1_loop.py <url> <n>  (BROWSER=firefox|chrome)
import sys, time, json, os, collections
from playwright.sync_api import sync_playwright
url, n = sys.argv[1], int(sys.argv[2]); out = collections.Counter(); rows = []
with sync_playwright() as p:
    for i in range(n):
        b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True, firefox_user_prefs={"media.autoplay.default": 0, "media.autoplay.blocking_policy": 0})
             if os.environ.get("BROWSER") == "firefox" else
             p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"]))
        pg = b.new_page(); pg.set_default_timeout(20000); t0 = time.time(); ready = None; a = {}; hung = None
        try:
            pg.goto(url)
            while time.time() - t0 < 60:
                if pg.evaluate("()=>!!globalThis.lmmsReady"): ready = round(time.time() - t0, 1); break
                time.sleep(0.5)
            time.sleep(3)
            a = pg.evaluate("()=>JSON.parse(JSON.stringify(globalThis.lmmsAudio||{}))")
        except Exception as e:   # evaluate/goto timed out: the page's main thread did not answer for 20 s
            hung = f"{type(e).__name__} after {round(time.time() - t0, 1)} s"
            try: pg.screenshot(path=f"f1-hung-{i}.png", timeout=5000)
            except Exception: pass
        if hung: c = "PAGE_HUNG"; a = {"hung": hung}
        elif ready is None: c = "NO_WINDOW"
        elif a.get("frames", 0) > 0: c = "OK"
        elif a.get("starts", 0) == 0: c = "START_NEVER_CALLED"
        elif "module" not in a.get("t", {}): c = "MODULE_NOT_LOADED"
        elif "node" not in a.get("t", {}): c = "NODE_NOT_CREATED"
        else: c = "NODE_BUT_NO_FRAMES"
        out[c] += 1; rows.append({"i": i, "c": c, "ready": ready, "a": a}); print(i, c, ready, json.dumps(a)[:220], flush=True)
        try: b.close()
        except Exception: pass
print("SUMMARY", dict(out))

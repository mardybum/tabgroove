# Load time in headless Chrome, throttled to 50 Mbit/s down, 20 ms latency. cold = empty cache, warm = reload.
# Usage: measure_load.py <url> <runs>. Prints JSON per run: ms until wasm+data downloaded and ms until lmmsReady.
import sys, json, time
from playwright.sync_api import sync_playwright
url, runs = sys.argv[1], int(sys.argv[2]); out = []
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    for r in range(runs):
        ctx = b.new_context(viewport={"width": 1366, "height": 800}); pg = ctx.new_page()
        cdp = ctx.new_cdp_session(pg); cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 20,
            "downloadThroughput": 50e6 / 8, "uploadThroughput": 10e6 / 8})
        for mode in ("cold", "warm"):
            t0 = time.time(); pg.goto(url)   # warm: second navigation in the same context (HTTP cache), not reload
            ready = None
            while time.time() - t0 < 180:
                if pg.evaluate("()=>!!globalThis.lmmsReady"): ready = time.time() - t0; break
                time.sleep(0.1)
            res = pg.evaluate("()=>performance.getEntriesByType('resource').filter(e=>/lmms\\.(wasm|data)$/.test(e.name)).map(e=>[e.name.split('/').pop(), Math.round(e.responseEnd), e.transferSize])")
            out.append({"run": r, "mode": mode, "ready_ms": round(ready * 1000) if ready else None, "resources": res})
            print(json.dumps(out[-1]), flush=True)
        ctx.close()
    b.close()

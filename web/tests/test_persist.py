# Persistence check: write a file into ~/Documents/lmms/projects through the module FS, let persist.js
# sync it to IndexedDB, reload the page (same browser context), check the file and LMMS's working dir.
# Usage: test_persist.py <url>. Prints RESULT <CODE> {...}
import sys, time, json, os
from playwright.sync_api import sync_playwright
url = sys.argv[1]; info = {}
def wait_ready(pg, t=90):
    t0 = time.time()
    while time.time() - t0 < t:
        if pg.evaluate("()=>!!globalThis.lmmsReady"): return round(time.time() - t0, 1)
        time.sleep(0.5)
with sync_playwright() as p:
    b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True) if os.environ.get("BROWSER") == "firefox"
         else p.chromium.launch(channel="chrome", headless=True))
    ctx = b.new_context(); pg = ctx.new_page()
    pg.goto(url); info["ready1_s"] = wait_ready(pg)
    info["persist1"] = pg.evaluate("()=>({state: lmmsPersist.state, error: lmmsPersist.error})")
    # the module instance is not global; reach FS through the file written by a tiny hook
    info["write"] = pg.evaluate("""async () => {
        const M = globalThis.lmmsModule; if (!M) return 'no module handle';
        M.FS.writeFile('/home/web_user/Documents/lmms/projects/persist-test.txt', 'hello ' + Date.now());
        await new Promise(r => setTimeout(r, 4000));   // > one sync interval
        return 'ok, syncs=' + lmmsPersist.syncs; }""")
    pg.reload(); info["ready2_s"] = wait_ready(pg)
    info["after_reload"] = pg.evaluate("""() => { const M = globalThis.lmmsModule; if (!M) return null;
        const r = {}; try { r.file = M.FS.readFile('/home/web_user/Documents/lmms/projects/persist-test.txt', {encoding: 'utf8'}); } catch (e) { r.file = null; }
        r.home = M.FS.readdir('/home/web_user'); r.workdir = M.FS.readdir('/home/web_user/Documents/lmms'); return r; }""")
    b.close()
ok = info.get("after_reload") and (info["after_reload"].get("file") or "").startswith("hello")
print("RESULT", "PASS_PERSISTED_ACROSS_RELOAD" if ok else "FAIL_NOT_PERSISTED", json.dumps(info))

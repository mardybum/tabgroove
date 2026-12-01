# Load an arbitrary local .mmp/.mmpz in the tab: write it into the persistent home through the module FS,
# reload with ?project=<path>, dismiss load errors, press play, check audio. Usage: test_project_file.py <base> <file> <shotprefix>
import sys, time, json, os, base64
from playwright.sync_api import sync_playwright
base, path, shot = sys.argv[1].rstrip('/'), sys.argv[2], sys.argv[3]; info = {}
dest = "/home/web_user/Documents/lmms/projects/" + os.path.basename(path)
data = base64.b64encode(open(path, 'rb').read()).decode()
def ready(pg, t=120):
    t0 = time.time()
    while time.time() - t0 < t:
        if pg.evaluate("()=>!!globalThis.lmmsReady"): return round(time.time() - t0, 1)
        if time.time() - t0 > 8:
            for y in range(400, 490, 9): pg.mouse.click(872, y)
        time.sleep(1)
with sync_playwright() as p:
    b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True, firefox_user_prefs={"media.autoplay.default": 0, "media.autoplay.blocking_policy": 0})
         if os.environ.get("BROWSER") == "firefox" else
         p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"]))
    ctx = b.new_context(viewport={"width": 1366, "height": 800}); pg = ctx.new_page()
    logs = []; pg.on("console", lambda m: logs.append(m.text[:200])); pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)[:200]))
    pg.goto(base + "/index.html?project=/data/projects/templates/default.mpt"); ready(pg)
    pg.evaluate("""async ([d, b64]) => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
        lmmsModule.FS.writeFile(d, bin); await new Promise(r => setTimeout(r, 4000)); }""", [dest, data])
    pg.goto(base + "/index.html?project=" + dest); time.sleep(7); pg.screenshot(path=shot + "-errors.png")
    info["ready_s"] = ready(pg)
    pg.screenshot(path=shot + "-loaded.png")
    a0 = pg.evaluate("()=>Object.assign({}, lmmsAudio)")
    if info["ready_s"] is not None:
        time.sleep(2); pg.mouse.click(59, 161); time.sleep(3)
        mid = pg.evaluate("()=>Object.assign({}, lmmsAudio)")
        if (mid.get("rms") or 0) < 0.005:   # play button sits elsewhere in this project: Space on the Song-Editor
            info["play_via"] = "space"; pg.mouse.click(500, 126); pg.keyboard.press("Space")
        time.sleep(10)
        pg.screenshot(path=shot + "-playing.png")
    a1 = pg.evaluate("()=>Object.assign({}, lmmsAudio)")
    info["frames_played"] = a1.get("frames", 0) - a0.get("frames", 0)
    info["underruns_during"] = a1.get("underruns", 0) - a0.get("underruns", 0)
    info["rms"] = a1.get("rms"); info["errors"] = [l for l in logs if "PAGEERROR" in l or "Aborted" in l][:3]
    b.close()
ok = info.get("ready_s") is not None and (info.get("rms") or 0) > 0.005 and not info["errors"]
print("RESULT", "PASS_PROJECT_PLAYS" if ok else "FAIL_PROJECT", json.dumps(info))

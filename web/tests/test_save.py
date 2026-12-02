# Save/reopen check: load Surrender-Main, switch on Kick step 3, File > Save As into the persistent home,
# reload the page, open the saved project, export WAV and check the step-3 window is as loud as after the
# edit (beat change survived save + reload). Usage: test_save.py <base_url> <outdir>. Prints RESULT <CODE>.
import sys, time, json, os, wave, math
from playwright.sync_api import sync_playwright
base, outdir = sys.argv[1].rstrip('/'), sys.argv[2]; info = {}
SAVED = "/home/web_user/Documents/lmms/projects/webtest-beat.mmpz"
def ready(pg, t=180, dismiss=True):   # 180 s: a heavy build of another lane can slow the first load a lot
    t0 = time.time()
    while time.time() - t0 < t:
        if pg.evaluate("()=>!!globalThis.lmmsReady"): return round(time.time() - t0, 1)
        if dismiss and time.time() - t0 > 8:
            for y in range(400, 472, 9): pg.mouse.click(872, y)
        time.sleep(1)
def export(pg, path):
    pg.mouse.click(27, 37); time.sleep(1); pg.mouse.click(86, 326); time.sleep(2)
    with pg.expect_download(timeout=60000) as dl: pg.mouse.click(758, 511)
    dl.value.save_as(path)
def rms(path, a, b):
    w = wave.open(path); r = w.getframerate(); w.setpos(int(a * r)); raw = w.readframes(int((b - a) * r)); w.close()
    v = [int.from_bytes(raw[i:i+3], 'little', signed=True) / 8388608 for i in range(0, len(raw), 6)]
    return round(math.sqrt(sum(x * x for x in v) / max(1, len(v))), 4)
with sync_playwright() as p:
    b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True) if os.environ.get("BROWSER") == "firefox"
         else p.chromium.launch(channel="chrome", headless=True))
    ctx = b.new_context(viewport={"width": 1366, "height": 800}, accept_downloads=True); pg = ctx.new_page()
    pg.goto(base + "/index.html"); info["ready1_s"] = ready(pg); time.sleep(1)
    pg.mouse.dblclick(400, 339); time.sleep(2); pg.mouse.click(1071, 278); time.sleep(1)   # Kick step 3 on
    pg.mouse.click(27, 37); time.sleep(1); pg.mouse.click(92, 209); time.sleep(2)          # File > Save As
    pg.mouse.dblclick(640, 421); pg.keyboard.press("Control+A"); pg.keyboard.type(SAVED, delay=10)   # dialog centred above the 22 px page footer
    pg.mouse.click(953, 422); time.sleep(5)                                                 # Save, > 1 sync
    info["title_after_save"] = pg.evaluate("()=>document.title")
    info["persist"] = pg.evaluate("()=>({syncs: lmmsPersist.syncs, error: lmmsPersist.error})")
    pg.goto(base + "/index.html?project=" + SAVED); info["ready2_s"] = ready(pg, dismiss=False)
    info["reopened_listing"] = pg.evaluate("()=>lmmsModule.FS.readdir('/home/web_user/Documents/lmms/projects')")
    pg.screenshot(path=f"{outdir}/reopened.png")
    if info["ready2_s"] is not None:
        export(pg, f"{outdir}/reopened.wav")
        info["rms_step3"] = rms(f"{outdir}/reopened.wav", 0.2098, 0.3147)
        info["rms_step2"] = rms(f"{outdir}/reopened.wav", 0.1049, 0.2098)
    b.close()
ok = info.get("rms_step3", 0) > 0.33   # unedited project: ~0.23, with step 3 on: ~0.36 (test_beat.py)
print("RESULT", "PASS_SAVED_REOPENED_EDIT_KEPT" if ok else "FAIL_SAVE_REOPEN", json.dumps(info))

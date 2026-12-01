# Headless check: File > Export... > Start renders the project and the browser receives a WAV download.
# Usage: test_export.py <url> <out.wav>. Prints RESULT <CODE> {...}
import sys, time, json, wave
from playwright.sync_api import sync_playwright
url, out = sys.argv[1], sys.argv[2]; info = {}
with sync_playwright() as p:
    b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True, firefox_user_prefs={"media.autoplay.default": 0, "media.autoplay.blocking_policy": 0})
         if __import__("os").environ.get("BROWSER") == "firefox" else
         p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"]))
    pg = b.new_page(viewport={"width": 1366, "height": 800}, accept_downloads=True)
    if "--no-picker" in sys.argv: pg.add_init_script("delete window.showSaveFilePicker; window.showSaveFilePicker = undefined;")
    logs = []; pg.on("console", lambda m: logs.append(m.text[:300])); pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)[:300]))
    pg.goto(url); t0 = time.time()
    while not pg.evaluate("()=>!!globalThis.lmmsReady") and time.time() - t0 < 90:
        if time.time() - t0 > 8:   # dismiss a load error report: its OK button sits lower the more lines it has
            for y in range(400, 472, 9): pg.mouse.click(872, y)
        time.sleep(1)
    time.sleep(2); pg.mouse.click(27, 37); time.sleep(1); pg.mouse.click(86, 326); time.sleep(2)
    try:
        with pg.expect_download(timeout=60000) as dl:
            t1 = time.time(); pg.mouse.click(758, 511)
        d = dl.value; d.save_as(out); info["render_and_download_s"] = round(time.time() - t1, 1)
        info["suggested"] = d.suggested_filename
    except Exception as e:
        info["error"] = str(e)[:200]
    info["lastExport"] = pg.evaluate("()=>globalThis.lmmsLastExport || null")
    info["logtail"] = [l for l in logs if "collation" not in l][-6:]
    pg.screenshot(path=out + ".png"); b.close()
code = "FAIL_NO_DOWNLOAD"
if "error" not in info:
    try:
        w = wave.open(out); info.update(channels=w.getnchannels(), rate=w.getframerate(), sampwidth=w.getsampwidth(), seconds=round(w.getnframes() / w.getframerate(), 2)); w.close()
        code = "PASS_WAV_DOWNLOAD" if info["seconds"] > 1 else "FAIL_WAV_EMPTY"
    except Exception as e:
        info["wav_error"] = str(e)[:200]; code = "FAIL_WAV_INVALID"
print("RESULT", code, json.dumps(info))

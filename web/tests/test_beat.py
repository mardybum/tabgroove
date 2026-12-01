# G3 check "Beat aendern": export WAV, toggle one step in the Pattern Editor, export again, compare.
# Usage: test_beat.py <url> <outdir>. Prints RESULT <CODE> {...}
import sys, time, json, hashlib, wave, math
from playwright.sync_api import sync_playwright
url, outdir = sys.argv[1], sys.argv[2]; info = {}
def export(pg, path):
    pg.mouse.click(27, 37); time.sleep(1); pg.mouse.click(86, 326); time.sleep(2)
    with pg.expect_download(timeout=60000) as dl: pg.mouse.click(758, 511)
    dl.value.save_as(path); time.sleep(1)
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]
def rms(path, start, end):
    w = wave.open(path); r = w.getframerate(); w.setpos(int(start * r)); raw = w.readframes(int((end - start) * r)); w.close()
    v = [int.from_bytes(raw[i:i+3], 'little', signed=True) / 8388608 for i in range(0, len(raw), 6)]
    return math.sqrt(sum(x * x for x in v) / max(1, len(v)))
with sync_playwright() as p:
    b = (p.webkit.launch() if __import__("os").environ.get("BROWSER") == "webkit" else p.firefox.launch(headless=True, firefox_user_prefs={"media.autoplay.default": 0, "media.autoplay.blocking_policy": 0})
         if __import__("os").environ.get("BROWSER") == "firefox" else
         p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"]))
    pg = b.new_page(viewport={"width": 1366, "height": 800}, accept_downloads=True)
    pg.goto(url); t0 = time.time()
    while not pg.evaluate("()=>!!globalThis.lmmsReady") and time.time() - t0 < 90:
        if time.time() - t0 > 10:
            for y in (409, 428, 437): pg.mouse.click(877, y); time.sleep(0.3)
        time.sleep(0.5)
    time.sleep(1)
    pg.mouse.dblclick(400, 339); time.sleep(2)   # open the Kick pattern in the Pattern Editor
    clip = {"x": 765, "y": 262, "width": 600, "height": 64}
    pg.screenshot(path=f"{outdir}/beat-before.png", clip=clip)
    info["title_before"] = pg.title()
    info["wav_a"] = export(pg, f"{outdir}/beat-a.wav")
    # switch on step 3 of the first Kick row (steps 24 px wide from x 1011)
    pg.mouse.click(1071, 278); time.sleep(1.5)
    pg.screenshot(path=f"{outdir}/beat-after.png", clip=clip)
    info["wav_b"] = export(pg, f"{outdir}/beat-b.wav")
    b.close()
code = "FAIL_NO_CHANGE"
if info["wav_a"] != info["wav_b"]:
    # step 3 at 143 BPM, 16 steps per bar: 0.2098..0.3147 s
    info["rms_step3_a"] = round(rms(f"{outdir}/beat-a.wav", 0.2098, 0.3147), 4)
    info["rms_step3_b"] = round(rms(f"{outdir}/beat-b.wav", 0.2098, 0.3147), 4)
    info["rms_step2_a"] = round(rms(f"{outdir}/beat-a.wav", 0.1049, 0.2098), 4)
    info["rms_step2_b"] = round(rms(f"{outdir}/beat-b.wav", 0.1049, 0.2098), 4)
    code = "PASS_BEAT_CHANGED_AUDIO_DIFFERS"
print("RESULT", code, json.dumps(info))

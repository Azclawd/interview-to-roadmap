#!/usr/bin/env python3
"""Render the demo film in both shapes, with sound, captions and posters, then check it.

Only needed to change the film, not to use the skill. Needs ffmpeg, tesseract, numpy and
Playwright with Chromium.   python3 make_film.py [render] [graphic] [check]
"""
import json
import re
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
FPS, RATE = 30, 48000
SHAPES = {"16x9": (1920, 1080), "vertical": (1080, 1920)}
POSTER_AT = 4.5
CAPTIONS = [
    (0.2, 4.9, "All five praised our AI scheduler. So should we build it?"),
    (5.0, 9.0, "First, separate kind words from evidence."),
    (9.2, 12.3, "59 strong quotes, 26 weak, 22 set aside."),
    (12.4, 15.6, "Then tie every claim to exact quotes."),
    (15.7, 19.3, "The one that disagrees stays visible."),
    (19.4, 22.4, "A plain prompt gave good advice too. But no claim linked to a quote."),
    (22.5, 26.1, "The skill adds quote IDs, privacy, a verdict and a backlog."),
    (26.2, 29.2, "A blind reviewer argues the opposite. HOLD."),
    (29.3, 33.1, "The trial was too short, so the roadmap changed. SHIP."),
    (33.2, 36.2, "Out comes a backlog you can import, into Jira, Trello and others."),
    (36.3, 39.3, "Not building: the AI scheduling assistant."),
    (39.4, 42.9, "No quote, no claim. interview-to-roadmap, a free Claude skill."),
]


def open_page(browser, shape):
    width, height = SHAPES[shape]
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto((HERE / "film.html").as_uri())
    page.evaluate("document.fonts.ready")
    return page


def film(shape):
    from playwright.sync_api import sync_playwright
    target = HERE / f"_{shape}.tmp.mp4"
    encoder = subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
         "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
         "-b:v", "10500k", "-minrate", "10500k", "-maxrate", "10500k", "-bufsize", "21000k", "-x264-params", "nal-hrd=cbr", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(target)],
        stdin=subprocess.PIPE)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = open_page(browser, shape)
        for frame in range(round(page.evaluate("END") * FPS)):
            page.evaluate(f"draw({frame / FPS})")
            encoder.stdin.write(page.screenshot(type="jpeg", quality=92))
        page.evaluate(f"draw({POSTER_AT})")
        page.screenshot(path=str(OUT / f"poster-{shape}.png"))
        browser.close()
    encoder.stdin.close()
    if encoder.wait():
        raise SystemExit(f"encoding {shape} failed")
    return target


def cue_times():
    """Every moment something appears, read from the page, so sound follows picture."""
    html = (HERE / "film.html").read_text()
    cues = []
    for start, body in re.findall(r'class="scene"[^>]*data-a="([\d.]+)"[^>]*>(.*?)</section>', html, re.S):
        cues += [(max(0, float(start) + float(t)), "tick") for t in re.findall(r'data-t="(-?[\d.]+)"', body)]
        cues += [(float(start) + float(t), "mark") for t in re.findall(r'data-[hs]="([\d.]+)"', body)]
    return cues


def soundtrack(path, seconds):
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    mix = np.zeros(n)
    chords = [(146.83, 220.0, 293.66), (130.81, 196.0, 329.63), (174.61, 220.0, 261.63), (146.83, 196.0, 246.94)]
    for i in range(int(seconds // 5) + 1):
        env = np.clip((t - i * 5 + 1) / 1.6, 0, 1) * np.clip((i * 5 + 6 - t) / 1.6, 0, 1)
        for k, f in enumerate(chords[i % 4]):
            mix += env * 0.05 * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.003 * t + k))
    for beat in np.arange(0, seconds, 0.625):
        s = int(beat * RATE)
        u = np.arange(min(int(0.3 * RATE), n - s)) / RATE
        mix[s:s + len(u)] += 0.12 * np.sin(2 * np.pi * (58 + 40 * np.exp(-u * 40)) * u) * np.exp(-u * 13)
    for when, kind in cue_times():
        s = int(when * RATE)
        u = np.arange(min(int(0.5 * RATE), n - s)) / RATE
        f = 659.25 if kind == "mark" else 440
        mix[s:s + len(u)] += (0.12 if kind == "mark" else 0.05) * np.sin(2 * np.pi * f * u) * np.exp(-u * 11)
    mix *= np.clip(t / 0.3, 0, 1) * np.clip((seconds - t) / 1.5, 0, 1)
    pcm = (mix / np.abs(mix).max() * 0.7 * 32767).astype("<i2")
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(pcm.tobytes())


def loudness(path):
    result = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                             "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(result[result.rindex("{"):result.rindex("}") + 1])


def stamp(seconds, comma=True):
    ms = round(seconds * 1000)
    text = f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"
    return text.replace(".", ",") if comma else text


def render():
    with ProcessPoolExecutor(2) as pool:
        silent = dict(zip(SHAPES, pool.map(film, SHAPES)))
    seconds = float(re.search(r"END = (\d+)", (HERE / "film.html").read_text()).group(1))
    raw = HERE / "_sound.wav"
    soundtrack(raw, seconds)
    m = loudness(raw)
    level = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
             f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    for shape, path in silent.items():
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(path), "-i", str(raw), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-af", level, "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                        str(OUT / f"demo-{shape}.mp4")], check=True)
        path.unlink()
    raw.unlink()
    (OUT / "captions.srt").write_text("\n".join(
        f"{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n" for i, (a, b, text) in enumerate(CAPTIONS, 1)), encoding="utf-8")
    (OUT / "captions.vtt").write_text("WEBVTT\n\n" + "\n".join(
        f"{stamp(a, False)} --> {stamp(b, False)}\n{text}\n" for a, b, text in CAPTIONS), encoding="utf-8")


def graphic():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.goto((HERE / "before-after.html").as_uri())
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(OUT / "before-after.png"))
        browser.close()


def check():
    """The same three checks a motion studio would run: no frozen stretches, right loudness, legible text."""
    from playwright.sync_api import sync_playwright
    failed = []

    def report(ok, text):
        print(("PASS  " if ok else "FAIL  ") + text)
        if not ok:
            failed.append(text)

    for shape, (width, height) in SHAPES.items():
        path = OUT / f"demo-{shape}.mp4"
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration",
                                          "-of", "json", str(path)], capture_output=True, text=True).stdout)
        video = info["streams"][0]
        length = float(info["format"]["duration"])
        report((video["width"], video["height"]) == (width, height) and 30 <= length <= 45, f"{shape}: {width}x{height}, {length:.1f}s")
        frozen = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-vf", "freezedetect=n=-60dB:d=0.5", "-an", "-f", "null", "-"],
                                capture_output=True, text=True).stderr.count("freeze_start")
        report(frozen == 0, f"{shape}: {frozen} frozen stretches of half a second or more")
        m = loudness(path)
        report(abs(float(m["input_i"]) + 14) <= 1 and float(m["input_tp"]) <= -1, f"{shape}: {m['input_i']} LUFS, peak {m['input_tp']} dBTP")
    probes = {4.5: "should we build it", 11.8: "wrote off", 18.5: "disagrees", 25.3: "Ready to import", 32.5: "19 checks passed",
              38.5: "Trello", 42.5: "no claim"}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for shape in SHAPES:
            page = open_page(browser, shape)
            smallest = 999
            for at, words in probes.items():
                page.evaluate(f"draw({at})")
                size, low = page.evaluate("""() => {
                  const parse = c => c.match(/[\\d.]+/g).map(Number), lum = c => { const v = c.slice(0,3).map(x => (x/=255) <= .03928 ? x/12.92 : ((x+.055)/1.055)**2.4); return .2126*v[0]+.7152*v[1]+.0722*v[2]; };
                  let size = 999, low = 99;
                  for (const e of document.querySelectorAll('.scene *, .foot *')) {
                    if (!e.offsetParent || ![...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())) continue;
                    size = Math.min(size, parseFloat(getComputedStyle(e).fontSize));
                    let bg = [233,238,236], n = e; while (n && n !== document.body) { const s = getComputedStyle(n), b = s.backgroundImage !== 'none' ? [255,225,74] : parse(s.backgroundColor); if (b.length < 4 || b[3] > 0) { bg = b; break; } n = n.parentElement; }
                    let a = 1; for (let m = e; m && m !== document.body; m = m.parentElement) a *= +getComputedStyle(m).opacity;
                    const fg = parse(getComputedStyle(e).color).slice(0,3).map((c, i) => c*a + bg[i]*(1-a));
                    const [x, y] = [lum(fg), lum(bg)].sort((p, q) => q - p); low = Math.min(low, (x+.05)/(y+.05));
                  }
                  return [size, low]; }""")
                smallest = min(smallest, size)
                report(low >= 3, f"{shape} {at}s: lowest contrast {low:.1f} to 1") if low < 3 else None
                # Black and white first, or the reader takes a highlighted line for a picture.
                still = HERE / "_still.png"
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(at), "-i", str(OUT / f"demo-{shape}.mp4"), "-frames:v", "1",
                                "-vf", "format=gray,lut=y=if(gt(val\\,128)\\,255\\,0)", str(still)], check=True)
                read = " ".join(subprocess.run(["tesseract", str(still), "-", "--psm", "11"], capture_output=True, text=True).stdout.split())
                still.unlink()
                squash = lambda s: re.sub(r"\W", "", s.lower())
                report(squash(words) in squash(read), f"{shape} {at}s: a text reader can read \"{words}\" from the finished film")
            report(smallest >= 28, f"{shape}: smallest text {smallest:g}px")
        browser.close()
    print("VERDICT: " + ("HOLD" if failed else "SHIP"))
    return not failed


if __name__ == "__main__":
    steps = sys.argv[1:] or ["render", "check"]
    if "render" in steps:
        render()
    if "render" in steps or "graphic" in steps:
        graphic()
    if "check" in steps and not check():
        raise SystemExit(1)

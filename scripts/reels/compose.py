"""Renders a recording with captions, voice and music: compose.py reel|reel-tall|training[-fr|-it|-rm|-de] OUTPUT.mp4
With step ids, or all, after the output: still pictures instead of the video.

The captions are part of the picture. There are no subtitle files and no subtitle tracks.
"""
import json
import math
import os
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import music
from texts import LANGS, load

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
KIND = sys.argv[1] if len(sys.argv) > 1 else "reel"
TALL, REEL = "-tall" in KIND, KIND.startswith("reel")
LANG = KIND.split("-")[-1] if KIND.split("-")[-1] in LANGS else "en"
SUFFIX = "" if LANG == "en" else f"-{LANG}"
WORDS = load(LANG).CARDS
W, H = (1080, 1920) if TALL else (1920, 1080)
FPS, RATE, FADE = 30, 48000, 8
BG, TEAL, SOFT = (11, 13, 18), (100, 220, 205), (205, 210, 220)
OK, BAD, NEW, LOST = (110, 215, 140), (255, 120, 110), (120, 185, 255), (255, 190, 90)

RECORDING = json.loads((BUILD / KIND / "timeline.json").read_text(encoding="utf-8"))
WIN, STEPS = RECORDING["size"], RECORDING["steps"]
SAY = json.loads((BUILD / f"{'reel' if REEL else 'training'}{SUFFIX}.json").read_text(encoding="utf-8"))
LEAD = .12 if REEL else .05         # silence before the voice of a step

at = 0
for s in STEPS:
    if s["card"]:
        s["len"] = int((SAY[s["id"]]["d"] + LEAD + .6 + (2.2 if s["card"] in ("outro", "cta") else 0)) * FPS)
    else:
        s["len"] = max(sum(f[4] for f in s["frames"]), int((SAY[s["id"]]["d"] + LEAD + .4) * FPS))
    s["at"] = at
    at += s["len"]
TOTAL = at

VH = 1202 if TALL else 990          # the window
VW = round(VH * WIN[0] / WIN[1])
VX, VY = (W - VW) // 2, 300 if TALL else 0
CAPTION_Y = 1835 if TALL else 1034


@lru_cache(None)
def font(size, name="seguisb"):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}.ttf", size)


@lru_cache(None)
def logo(height):
    im = Image.open(HERE.parents[1] / "assets/logo.png").convert("RGBA")
    im = im.crop((130, 7, 1215, 1215))
    return im.resize((round(height * im.width / im.height), height), Image.LANCZOS)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def text(im, xy, s, f, fill=(255, 255, 255), anchor="mm", alpha=1.0):
    if alpha <= 0:
        return
    b = ImageDraw.Draw(im).textbbox(xy, s, font=f, anchor=anchor)
    b = (int(b[0]) - 2, int(b[1]) - 2, int(b[2]) + 3, int(b[3]) + 3)
    part = im.crop(b)
    drawn = part.copy()
    ImageDraw.Draw(drawn).text((xy[0] - b[0], xy[1] - b[1]), s, font=f, fill=fill, anchor=anchor)
    im.paste(Image.blend(part, drawn, min(1, alpha)), b[:2])


def panel(im, box, fill=(24, 28, 38), outline=(70, 82, 110), radius=22):
    ImageDraw.Draw(im).rounded_rectangle(box, radius, fill=fill, outline=outline, width=2)


# ---- the window ----
@lru_cache(4)
def shot(name):
    return Image.open(BUILD / KIND / name).convert("RGB").resize((VW, VH), Image.LANCZOS)


@lru_cache(None)
def mask():
    m = Image.new("L", (VW * 2, VH * 2))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, VW * 2 - 1, VH * 2 - 1), 24, fill=255)
    return m.resize((VW, VH), Image.LANCZOS)


@lru_cache(None)
def pointer():
    k, s = 4, 34
    im = Image.new("RGBA", (s * k, s * k))
    d = ImageDraw.Draw(im)
    p = [(x * k, y * k) for x, y in ((2, 2), (2, 25), (7.6, 20), (11.5, 28.5), (15.8, 26.6), (12, 18.4), (19.5, 18.2))]
    d.polygon(p, fill="white")
    d.line(p + p[:2], fill=(15, 20, 35, 255), width=6, joint="curve")
    return im.resize((s, s), Image.LANCZOS)


def window(step, frame, t):
    name, cx, cy, click, _ = frame
    z = VH / WIN[1]
    im = Image.new("RGB", (W, H), BG)
    v = shot(name).copy()
    d = ImageDraw.Draw(v, "RGBA")
    for x, y, w, h, a, b in step["hl"]:
        al = ease((t - a) / .3) * (1 if b is None else ease((b - t) / .3))
        if al > 0:
            d.rounded_rectangle((x * z, y * z, (x + w) * z, (y + h) * z), 9, outline=(255, 160, 60, int(255 * al)), width=4)
    px, py = cx * z, cy * z
    if click:
        q = click / 12
        r = 10 + 34 * q
        d.ellipse((px - r, py - r, px + r, py + r), outline=(255, 190, 80, int(255 * (1 - q))), width=5)
    v.paste(pointer(), (int(px) - 2, int(py) - 2), pointer())
    im.paste(v, (VX, VY), mask())
    return im


# ---- captions, at the very bottom ----
def wrap(s, f, width):
    if f.getlength(s) <= width:
        return [s]
    words = s.split()
    return min(([" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))),
               key=lambda p: max(map(f.getlength, p)))


def caption(im, step, t):
    for a, b, s in SAY[step["id"]]["cues"]:
        if a + LEAD - .05 <= t < b + LEAD + .24:
            size = 48 if TALL else 38
            lines = wrap(s, font(size), 1000) if TALL else [s]
            while max(font(size).getlength(x) for x in lines) > W - 70:
                size -= 1
            for i, line in enumerate(lines):
                text(im, (W / 2, CAPTION_Y + (i - (len(lines) - 1) / 2) * 62), line, font(size))


# ---- cards ----
@lru_cache(None)
def backdrop():
    """The window, dark and out of focus"""
    step = next(s for s in STEPS if s["id"] in ("r_verify", "t_ver5"))
    im = Image.open(BUILD / KIND / step["frames"][-1][0]).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS).crop((0, 0, W, H))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(float) * .30
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    a *= (.4 + .6 * np.clip(np.sqrt((x / .9) ** 2 + (y / 1.1) ** 2), 0, 1))[..., None]
    im = Image.fromarray(np.clip(a + np.array(BG) * .7, 0, 255).astype("uint8"))
    ImageDraw.Draw(im).rectangle((0, 1735 if TALL else 990, W, H), fill=BG)
    return im


def poster(im, t, sub, small=(), url=None, pop=True):
    y = dict(logo=620, name=1000, sub=1140, url=1240, small=1350) if TALL else dict(logo=300, name=610, sub=715, url=790, small=868)
    big = logo(660 if TALL else 500)
    a = ease(t / .45) if pop else 1
    m = big.getchannel("A").point(lambda v: int(v * a))
    im.paste(big.convert("RGB"), (W // 2 - big.width // 2, y["logo"] - big.height // 2), m)
    text(im, (W / 2, y["name"]), "hash-turbo", font(150 if TALL else 124, "segoeuib"), alpha=ease((t - .2) / .35) if pop else 1)
    text(im, (W / 2, y["sub"]), sub[0], font(58 if TALL else 50), TEAL, alpha=ease((t - sub[1]) / .4))
    if url is not None:
        text(im, (W / 2, y["url"]), "github.com/baddonkey/hash-turbo", font(48 if TALL else 42), alpha=ease((t - url) / .4))
    for i, (line, start) in enumerate(small):
        text(im, (W / 2, y["small"] + i * (50 if TALL else 40)), line, font(33 if TALL else 28, "segoeui"), SOFT, alpha=ease((t - start) / .4))


SYSTEMS = "Windows  ·  Linux  ·  macOS"


def card(step, t):
    im = backdrop().copy()
    kind = step["card"]
    cues = SAY[step["id"]]["cues"]
    if kind == "title":
        poster(im, t, (WORDS["tagline"], .8),
               ((WORDS["start"], 1.6), (SYSTEMS, cues[2][0]), (WORDS["invented"], cues[2][0] + 1)))
    elif kind == "meet":
        poster(im, t, (WORDS["fingerprint"], cues[1][0]))
    elif kind == "outro":
        poster(im, t, (SYSTEMS, cues[1][0]), ((f"{WORDS['free']}  ·  {WORDS['manual']}", cues[2][0]),), url=cues[1][0] + 1, pop=False)
    elif kind == "cta":
        poster(im, t, (SYSTEMS, .4), ((WORDS["free"], 1.3), (WORDS["demo"], 1.6)), url=.9)
    elif kind == "platforms":
        names = ("Windows", "Linux", "macOS")
        for i, (name, start) in enumerate(zip(names, (.9, 1.6, 2.3))):
            a = ease((t - start) / .35)
            x, y = (W / 2, 620 + i * 300) if TALL else (400 + i * 560, 500)
            w, h = 330 if TALL else 230, 105
            layer = im.copy()
            panel(layer, (x - w, y - h, x + w, y + h), (0, 90, 80), TEAL)
            text(layer, (x, y), name, font(88 if TALL else 78, "segoeuib"))
            im = Image.blend(im, layer, a)
    elif kind == "hook":
        rows = list(HOOK)
        x, y, w, h = (60, 420, 960, 150) if TALL else (460, 110, 1000, 118)
        panel(im, (x, y, x + w, y + h * len(rows) + 30))
        for i, name in enumerate(rows):
            top = y + 15 + i * h
            a = ease((t - .08 * i) / .3)
            ImageDraw.Draw(im).rounded_rectangle((x + 40, top + h / 2 - 28, x + 80, top + h / 2 + 28), 6,
                                                 fill=tuple(int(24 + (c - 24) * a) for c in (214, 222, 238)))
            text(im, (x + 115, top + h / 2), name, font(42 if TALL else 38, "segoeui"), anchor="lm", alpha=a)
            text(im, (x + w - 45, top + h / 2), "?", font(52, "segoeuib"), LOST, anchor="rm", alpha=ease((t - cues[1][0] - .1 * i) / .25))
    elif kind == "fingerprint":
        for i, (word, digest) in enumerate(step["pairs"]):
            a = ease((t - (cues[1][0] if i == 0 else cues[2][0]) - .2) / .4)
            layer = im.copy()
            y = 180 + i * 370
            panel(layer, (180, y, 1740, y + 290))
            text(layer, (240, y + 75), word, font(56), anchor="lm")
            text(layer, (1680, y + 75), "SHA-256", font(34), SOFT, anchor="rm")
            for k in range(2):
                text(layer, (240, y + 160 + k * 62), digest[k * 32:k * 32 + 32], font(50, "consola"), OK if i == 0 else LOST, anchor="lm")
            im = Image.blend(im, layer, a)
    elif kind == "damage":
        start, end = cues[1][0], cues[1][1]
        rows = zip(("photos / lake.jpg", "music / demo song.wav", "documents / todo.txt"), WORDS["damage"], (BAD, LOST, NEW))
        for i, (name, what, color) in enumerate(rows):
            a = ease((t - start - .4 - i * (end - start - .8) / 3) / .35)
            layer = im.copy()
            y = 190 + i * 220
            panel(layer, (260, y, 1660, y + 170))
            text(layer, (330, y + 85), name, font(50, "segoeui"), anchor="lm")
            text(layer, (1590, y + 85), what, font(50), color, anchor="rm")
            im = Image.blend(im, layer, a)
    elif kind == "terminal":
        im = terminal(im, step, t)
    return im


HOOK = ("lake.jpg", "harbour.jpg", "clip 01.mp4", "demo song.wav", "manual.pdf", "notes.txt", "mountain.jpg")


def terminal(im, step, t):
    size = 29 if TALL else 34
    x, y, w, h = (30, 480, 1020, 900) if TALL else (200, 90, 1520, 820)
    panel(im, (x, y, x + w, y + h), (8, 9, 12), (70, 82, 110))
    for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        ImageDraw.Draw(im).ellipse((x + 28 + i * 34, y + 24, x + 46 + i * 34, y + 42), fill=c)
    f = font(size, "consola")
    top, clock = y + 90, .3
    for prompt, line in step["lines"]:
        if prompt:
            shown = line[:max(0, int((t - clock) * 38))]
            if t >= clock:
                text(im, (x + 34, top), "$", f, TEAL, anchor="lm")
                if shown:
                    text(im, (x + 34 + f.getlength("$ "), top), shown, f, anchor="lm")
            clock += len(line) / 38 + .25
        elif t >= clock:
            color = next((c for w_, c in (("FAILED", BAD), ("MISSING", LOST), ("NEW", NEW), ("OK", OK)) if f": {w_}" in line), SOFT)
            while line and f.getlength(line) > w - 68:
                line = line[:-2] + "…"
            text(im, (x + 34, top), line, f, color, anchor="lm")
        top += size * 1.5
    if top > y + h + size:
        raise SystemExit(f"The terminal is too small for {step['id']}")
    return im


# ---- rendering ----
def frame_at(step, i):
    for f in step["frames"]:
        i -= f[4]
        if i < 0:
            return f
    return step["frames"][-1] if step["frames"] else None


def render(step, i):
    t = i / FPS
    im = card(step, t) if step["card"] else window(step, frame_at(step, i), t)
    caption(im, step, t)
    return im


def still_key(step, i):
    """The same key means the same picture. None: always draw it."""
    t = i / FPS
    if step["card"]:
        return None
    f = frame_at(step, i)
    cue = [k for k, (a, b, _) in enumerate(SAY[step["id"]]["cues"]) if a + LEAD - .05 <= t < b + LEAD + .24]
    glow = [round(ease((t - a) / .3) * (1 if b is None else ease((b - t) / .3)), 3) for *_, a, b in step["hl"]]
    return f[:4], cue, glow


def segment(n):
    """One step as a video of its own. The steps are rendered in parallel."""
    step, path = STEPS[n], BUILD / f"segment-{KIND}-{n:02}.mp4"
    before = render(STEPS[n - 1], STEPS[n - 1]["len"] - 1) if n else None
    con = av.open(str(path), "w")
    vs = con.add_stream("libx264", rate=FPS)
    vs.width, vs.height, vs.pix_fmt, vs.time_base = W, H, "yuv420p", Fraction(1, FPS)
    vs.options = {"crf": "19", "preset": "medium", "tune": "animation", "threads": "2"}
    c = vs.codec_context
    c.color_range, c.colorspace, c.color_primaries, c.color_trc = 1, 1, 1, 1
    key = im = None
    for i in range(step["len"]):
        k = still_key(step, i)
        if im is None or k is None or k != key:
            im, key = render(step, i), k
        out = Image.blend(before, im, ease((i + 1) / (FADE + 1))) if before and i < FADE else im
        vf = av.VideoFrame.from_ndarray(np.asarray(out), format="rgb24").reformat(format="yuv420p", dst_colorspace="ITU709")
        vf.pts, vf.time_base = i, Fraction(1, FPS)
        for p in vs.encode(vf):
            con.mux(p)
    for p in vs.encode(None):
        con.mux(p)
    con.close()
    return path


def sound():
    n = int(TOTAL / FPS * RATE) + 1
    if not (BUILD / f"wav{SUFFIX}/{STEPS[0]['id']}.wav").exists():       # no voice for this language, only music
        x = music.make(n / RATE + .1, REEL)[:, :n]
        x[:, -RATE:] *= np.linspace(1, 0, RATE)
        return (x * .30).astype("float32")
    voice = np.zeros(n)
    for s in STEPS:
        with wave.open(str(BUILD / f"wav{SUFFIX}/{s['id']}.wav")) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
            rate = w.getframerate()
        x = x[:len(x) // 2 * 2]
        spectrum = np.fft.rfft(x)                   # 24 to 48 kHz
        assert rate * 2 == RATE
        x = np.fft.irfft(np.concatenate([spectrum, np.zeros(len(x) // 2)]), len(x) * 2) * 2
        i = int((s["at"] / FPS + LEAD) * RATE)
        voice[i:i + len(x)] += x[:n - i]
    loud = np.abs(voice) > .02
    voice *= 10 ** (-17 / 20) / np.sqrt((voice[loud] ** 2).mean())
    voice = np.clip(np.tanh(voice * .95), -.93, .93)
    env = np.convolve(loud.astype(float)[::480], np.ones(40) / 40, "same")
    env = np.interp(np.arange(n), np.arange(len(env)) * 480, np.minimum(1, env * 3))
    tune = np.zeros((2, n))
    if REEL:
        x = music.make(n / RATE)
        tune[:, :x.shape[1]] = x * .30
    else:
        x = music.make(STEPS[0]["len"] / FPS + 5, False)
        tune[:, :x.shape[1]] += x * .22
        x = music.make(STEPS[-1]["len"] / FPS + 1, False)
        x[:, :RATE] *= np.linspace(0, 1, RATE)
        tune[:, n - x.shape[1]:] += x * .22
    return np.clip(tune * (1 - .62 * env) + voice, -.97, .97).astype("float32")


def join(paths, dest):
    """Copies the encoded steps into one file and adds the sound"""
    snd = sound()
    con = av.open(dest, "w", options={"movflags": "+faststart"})
    first = av.open(str(paths[0]))
    vs = con.add_stream_from_template(first.streams.video[0])
    first.close()
    aus = con.add_stream("aac", rate=RATE, layout="stereo")
    aus.bit_rate = 192000
    done = 0
    for step, path in zip(STEPS, paths):
        with av.open(str(path)) as part:
            v = part.streams.video[0]
            shift = round(Fraction(step["at"], FPS) / v.time_base)
            for p in part.demux(v):
                if p.dts is None:
                    continue
                p.pts, p.dts, p.stream = p.pts + shift, p.dts + shift, vs
                now = float(p.pts * v.time_base)
                con.mux(p)
                while done + 1024 <= snd.shape[1] and done / RATE <= now:
                    a = av.AudioFrame.from_ndarray(np.ascontiguousarray(snd[:, done:done + 1024]), format="fltp", layout="stereo")
                    a.sample_rate, a.pts, a.time_base = RATE, done, Fraction(1, RATE)
                    done += 1024
                    for q in aus.encode(a):
                        con.mux(q)
    for q in aus.encode(None):
        con.mux(q)
    con.close()


def main():
    dest, only = sys.argv[2], sys.argv[3:]
    print(KIND, W, H, round(TOTAL / FPS, 1), "s", flush=True)
    if only:
        when = float(os.environ.get("AT", ".85"))
        for s in STEPS:
            if "all" in only or s["id"] in only:
                render(s, int(s["len"] * when)).save(f"{dest}_{s['id']}.png")
        return
    Path(dest).parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", max(1, (os.cpu_count() or 4) // 4)))) as pool:
        paths = list(pool.map(segment, range(len(STEPS))))
    join(paths, dest)
    for p in paths:
        p.unlink()
    print("done", dest, round(os.path.getsize(dest) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()

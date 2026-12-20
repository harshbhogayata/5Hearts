"""Finish the prologue animatic: glow, letterbox, cards and subtitles on the rendered frames, a
synthesized soundtrack (the heartbeat under everything, the crowd, the fire, the machine, the
choir, the falling note, the waves), then one MP4.

    python3 Scripts/blender/prologue/post_prologue.py            # after prologue.py has rendered frames
    options: --size 1280x720  --no-audio  --keep (keep the processed frames)

Reads Renders/blender/prologue/timeline.json and frames/; writes prologue_animatic.mp4 there.
The five-note theme isn't written yet (MUS-01), so the title plays over the heartbeat and waves only.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfilt

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
DIR = os.path.join(REPO, "Renders", "blender", "prologue")
FONT = "/usr/share/fonts/truetype/dejavu/"


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


TL = json.load(open(os.path.join(DIR, "timeline.json")))
FPS, END = TL["fps"], TL["end"]
W, H = (int(v) for v in opt("--size", "1280x720").split("x"))
BAR = int(round((H - W / 2.39) / 2))  # letterbox bars for a 2.39:1 picture
SR = 44100


# ============================================================================ pictures
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT, name), size)


F_SUB = font("DejaVuSans.ttf", int(H * 0.036))
F_WHISPER = font("DejaVuSans-Oblique.ttf", int(H * 0.032))
F_PLACE = font("DejaVuSerif.ttf", int(H * 0.04))
F_TITLE = font("DejaVuSerif.ttf", int(H * 0.085))


def alpha_for(t, t0, t1, fade=0.6):
    if t < t0 or t > t1:
        return 0.0
    return max(0.0, min(1.0, (t - t0) / fade, (t1 - t) / fade))


def spaced(text, n=1):
    return (" " * n).join(text)


def draw_text(img, text, f, xy, a, anchor="mm", fill=(240, 232, 220)):
    if a <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((xy[0] + 2, xy[1] + 2), text, font=f, fill=(0, 0, 0, int(160 * a)), anchor=anchor)
    d.text(xy, text, font=f, fill=(*fill, int(255 * a)), anchor=anchor)
    img.alpha_composite(layer)


def bloom(img):
    """Let the fire, the beam and the chains glow a little past their edges."""
    a = np.asarray(img).astype(np.float32) / 255.0
    lum = a.max(axis=2)
    mask = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * a
    m = Image.fromarray((mask * 255).astype(np.uint8))
    b1 = np.asarray(m.filter(ImageFilter.GaussianBlur(W / 110))).astype(np.float32) / 255.0
    b2 = np.asarray(m.filter(ImageFilter.GaussianBlur(W / 40))).astype(np.float32) / 255.0
    out = 1 - (1 - a) * (1 - 0.55 * b1) * (1 - 0.35 * b2)  # screen blend
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def frame_at(t, src):
    if src is not None:
        img = bloom(Image.open(src).convert("RGB").resize((W, H - 2 * BAR), Image.LANCZOS))
        canvas = Image.new("RGB", (W, H), (0, 0, 0))
        canvas.paste(img, (0, BAR))
    else:
        canvas = Image.new("RGB", (W, H), (0, 0, 0))
    # fades: black at the start, up on the white city, a cut to black before the title
    k = 1.0
    if t < 5.0:
        k = 0.0
    elif t < 7.0:
        k = (t - 5.0) / 2.0
    elif t >= 152.0:
        k = 0.0
    elif t > 151.4:
        k = max(0.0, (152.0 - t) / 0.6)
    if k < 1.0:
        canvas = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), canvas, k)
    img = canvas.convert("RGBA")
    for c in TL["cards"]:
        a = alpha_for(t, c["t0"], c["t1"], 0.9)
        if c["kind"] == "place":
            draw_text(img, c["text"], F_PLACE, (int(W * 0.06), H - BAR - int(H * 0.06)), a, "ls")
        else:
            draw_text(img, spaced(c["text"], 2), F_TITLE, (W // 2, H // 2), a, "mm", (236, 226, 210))
    for ln in TL["lines"]:
        a = alpha_for(t, ln["t0"], ln["t1"], 0.25)
        f = F_WHISPER if ln.get("kind") == "whisper" else F_SUB
        draw_text(img, ln["text"], f, (W // 2, H - BAR // 2), a, "mm")
    return img.convert("RGB")


def pictures(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    src = sorted(glob.glob(os.path.join(DIR, "frames", "f_*.png")))
    n = int(round(END * FPS))
    for i in range(n):
        t = i / FPS
        s = src[i] if i < len(src) and t < 152.0 else None
        frame_at(t, s).save(os.path.join(out_dir, f"p_{i:05d}.jpg"), quality=94)
        if i % 240 == 0:
            print(f"pictures {i}/{n}", flush=True)
    return n


# ============================================================================ sound
rng = np.random.default_rng(11)
N = int(END * SR)
tt = np.arange(N) / SR


def band(x, lo=None, hi=None, order=4):
    if lo and hi:
        sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, btype="high", fs=SR, output="sos")
    else:
        sos = butter(order, hi, btype="low", fs=SR, output="sos")
    return sosfilt(sos, x)


def env(points):
    """A piecewise-linear envelope from (time, level) points."""
    ts, vs = zip(*points)
    return np.interp(tt, ts, vs)


def noise():
    return rng.standard_normal(N)


def slow_am(rate=0.7, depth=0.6):
    k = int(END * rate) + 2
    return 1 - depth + depth * np.interp(tt, np.linspace(0, END, k), rng.random(k))


def heartbeat():
    out = np.zeros(N)
    for b in TL["beats"]:
        for off, f0, amp, dur in ((0.0, 58, 1.0, 0.16), (0.27, 49, 0.62, 0.13)):
            i0 = int((b + off) * SR)
            n = int(dur * SR)
            if i0 + n >= N:
                continue
            x = np.arange(n) / SR
            e = np.exp(-x / (dur * 0.28)) * (1 - np.exp(-x / 0.004))
            body = np.sin(2 * np.pi * f0 * x) + 0.45 * np.sin(2 * np.pi * 2 * f0 * x) + 0.2 * np.sin(2 * np.pi * 3.1 * f0 * x)
            out[i0:i0 + n] += amp * e * body
    lvl = env([(0, 0.55), (5, 0.6), (37, 0.55), (100, 0.6), (106, 0.75), (117, 0.8), (128, 1.0), (152, 1.0), (156, 0.6), (159, 0.0), (END, 0)])
    return out * lvl


def crowd(lowpass_from=117.0):
    x = band(noise(), 250, 2600) * slow_am(1.3, 0.55)
    murmur = band(noise(), 180, 700) * slow_am(0.5, 0.5)
    distant = env([(0, 0), (5, 0.10), (33, 0.12), (40, 0.22), (52, 0.18), (60, 0.12), (64.6, 0.12), (65.4, 0.45), (67.5, 0.25),
                   (70, 0.15), (106, 0.15), (106.5, 0.03), (112.4, 0.03), (113.2, 0.75), (117, 0.7), (118.5, 0.12),
                   (142, 0.12), (146, 0.35), (151.5, 0.3), (152, 0.0), (END, 0)])
    sig = (0.7 * x + 0.5 * murmur) * distant
    under = band(sig, hi=900)  # as if underwater, or inside her head
    mix = env([(0, 1), (lowpass_from, 1), (118.5, 0), (142, 0), (146, 0.7), (END, 0.7)])
    return mix * band(sig, hi=3500) + (1 - mix) * under + 0.4 * band(sig, hi=500) * env([(0, 1), (8, 0.4), (END, 0.4)])


def fire():
    brown = np.cumsum(noise())
    brown = band(brown - np.convolve(brown, np.ones(4410) / 4410, mode="same"), 30, 700)
    brown /= np.max(np.abs(brown)) + 1e-9
    crackle = np.zeros(N)
    idx = rng.integers(0, N, 9000)
    crackle[idx] = rng.standard_normal(9000)
    crackle = band(crackle, 1200, 6000)
    e = env([(0, 0), (36.8, 0), (38.2, 0.9), (43, 0.75), (47, 1.0), (52, 0.55), (60, 0.3), (74, 0.35), (78, 0.6),
             (88, 0.8), (95.5, 1.0), (96.5, 0.6), (100, 0.5), (105, 0.2), (106, 0.0), (END, 0)])
    return e * (0.9 * brown + 0.5 * crackle)


def machine():
    ph = np.cumsum(2 * np.pi * (38 + 3 * np.sin(2 * np.pi * 0.31 * tt)) / SR)
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    grind = band(saw, hi=400) * (0.6 + 0.4 * band(noise(), hi=6))
    scrape = band(noise(), 1400, 3800) * slow_am(3.0, 0.8)
    e = env([(0, 0), (52.3, 0), (53.5, 0.8), (58.5, 0.7), (59.5, 0.1), (60, 0.0), (68.1, 0.0), (68.4, 0.9), (69.4, 0.9),
             (70.0, 0.15), (74, 0.05), (82, 0.0), (END, 0)])
    return e * (0.8 * grind + 0.25 * scrape)


def impacts():
    out = np.zeros(N)
    for t0, f_a, f_b, dur, amp in ((69.4, 90, 28, 2.6, 1.0), (88.5, 70, 30, 1.6, 0.5), (95.5, 140, 50, 0.9, 0.6)):
        i0 = int(t0 * SR)
        n = int(dur * SR)
        x = np.arange(n) / SR
        f = f_a * (f_b / f_a) ** (x / dur)
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
        burst = band(rng.standard_normal(n), 60, 2500) * np.exp(-x / 0.15)
        out[i0:i0 + n] += amp * np.exp(-x / (dur * 0.35)) * (tone + 0.6 * burst)
    return out


def pressure():  # the scream with no sound: a swell felt more than heard
    e = env([(0, 0), (75.8, 0), (77.2, 1.0), (80.5, 0.6), (82, 0.0), (END, 0)])
    return e * (np.sin(2 * np.pi * 31 * tt) + 0.5 * np.sin(2 * np.pi * 46.5 * tt)) * 0.5


def choir():
    """A wordless choir: detuned voices through vowel-like formants. 'Slightly wrong' at the cheer."""
    def voices(freqs, detune):
        x = np.zeros(N)
        for f in freqs:
            for d in (-detune, 0, detune):
                ph = np.cumsum(2 * np.pi * f * (1 + d + 0.002 * np.sin(2 * np.pi * 5.1 * tt + f)) / SR)
                x += (2 * ((ph / (2 * np.pi)) % 1.0) - 1)
        return band(x, 300, 900, 2) + 0.6 * band(x, 1000, 1400, 2)
    a = voices([110, 130.8, 164.8, 220], 0.003) * env([(0, 0), (76.7, 0), (79, 0.5), (95, 0.7), (100, 0.6), (104, 0.0), (END, 0)])
    b = voices([116.5, 138.6, 174.6, 233.1], 0.011) * env([(0, 0), (113.0, 0), (114.5, 0.35), (117, 0.3), (118.5, 0.0), (END, 0)])
    return 0.045 * (a + b)


def falling_note():
    i0, dur = int(100.0 * SR), 7.5
    n = int(dur * SR)
    x = np.arange(n) / SR
    f = 62 * (24 / 62) ** (x / dur)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    out = np.zeros(N)
    out[i0:i0 + n] = s * np.minimum(1, x / 0.8) * np.exp(-x / 5.0)
    return out


def waves():
    x = band(noise(), 120, 2200)
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * tt / 6.5 - 1.2) ** 3
    return x * swell * env([(0, 0), (152.5, 0), (157, 0.5), (END, 0.55)])


def soundtrack(path):
    parts = {
        "heartbeat": (heartbeat(), 0.9),
        "crowd": (crowd(), 0.35),
        "fire": (fire(), 0.45),
        "machine": (machine(), 0.3),
        "impacts": (impacts(), 0.55),
        "pressure": (pressure(), 0.35),
        "choir": (choir(), 1.0),
        "falling": (falling_note(), 0.5),
        "waves": (waves(), 0.12),
    }
    mono = sum(sig * g for sig, g in parts.values())
    side = band(noise(), 200, 4000) * 0.0
    left, right = mono + side, mono - side
    # a little width on the crowd and fire
    wide = 0.12 * band(crowd(), 250, 2600)
    left, right = left + wide, right - wide
    st = np.stack([left, right], axis=1)
    st /= np.max(np.abs(st)) / 0.89
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


# ============================================================================ main
def main():
    tmp = os.path.join(DIR, "post_frames")
    n = pictures(tmp)
    audio = None
    if "--no-audio" not in sys.argv:
        audio = soundtrack(os.path.join(DIR, "prologue_sound.wav"))
        print("sound written", flush=True)
    out = os.path.join(DIR, "prologue_animatic.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "p_%05d.jpg")]
    if audio:
        cmd += ["-i", audio]
    cmd += ["-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    if "--keep" not in sys.argv:
        shutil.rmtree(tmp)
    print("wrote", out, n, "frames")


if __name__ == "__main__":
    main()

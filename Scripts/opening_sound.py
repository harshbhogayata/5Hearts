"""A made-from-scratch rough sound bed for the opening cut: a slow heartbeat under everything, dry wind, a low crowd,
the machine grinding up out of the ground, and the needle's blow. No samples and no music: the theme isn't written yet.

    python3 Scripts/opening_sound.py out.wav
Shot timings come from Scripts/prologue_shots.py, the same as Scripts/unreal/make_sequence.py.
"""
import math
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prologue_shots as ps  # noqa: E402

SR = 44100
rng = np.random.default_rng(7)


def spans():
    out, t = {}, 0.0
    for s in ps.shots():
        if s["time"]:
            d = 4.5 if s["name"] in ("Cam_A2", "Cam_Strike") else s["time"][1] - s["time"][0]
            out[s["name"]] = (t, t + d)
            t += d
    return out, t


def main(path):
    sp, end = spans()
    n = int(end * SR)
    t = np.arange(n) / SR
    env = lambda pts: np.interp(t, [p[0] for p in pts], [p[1] for p in pts])  # noqa: E731

    def band(lo, hi, seed_shift=0):
        """Noise between two pitches, with soft edges."""
        f = np.fft.rfft(rng.standard_normal(n))
        hz = np.fft.rfftfreq(n, 1 / SR)
        g = 1 / (1 + (lo / np.maximum(hz, 1e-3)) ** 6) / (1 + (hz / hi) ** 6)
        x = np.fft.irfft(f * g, n)
        return x / (np.std(x) + 1e-9)

    def sway(rate, depth, ph=0.0):
        return 1 - depth + depth * (0.5 + 0.5 * np.sin(2 * math.pi * rate * t + ph + 1.7 * np.sin(2 * math.pi * rate * 0.37 * t)))

    r0, r1 = sp["Cam_Rise"]
    hit = sp["Cam_A2"][0] + 1.4
    left, right = np.zeros(n), np.zeros(n)

    def add(x, g, pan=0.0):
        nonlocal left, right
        left += x * g * (1 - max(0, pan))
        right += x * g * (1 + min(0, pan))

    # heartbeat: two soft thuds, quicker once the machine moves
    beat, k = np.zeros(n), 1.0
    while k < end - 0.8:
        for dt, a in ((0.0, 1.0), (0.27, 0.62)):
            i = int((k + dt) * SR)
            m = min(n - i, int(0.42 * SR))
            q = np.arange(m) / SR
            beat[i:i + m] += a * np.sin(2 * math.pi * (46 * q + 9 * (1 - np.exp(-q * 22)))) * np.exp(-q * 11) * np.minimum(1, q * 260)
        k += 1.55 if k < r0 else (1.10 if k < hit else 0.86)
    add(beat, 0.62)
    # wind across an empty square, and a large tired crowd in two loose halves
    out = [(0, 0.0), (2.5, 1), (sp["Cam_Crowd"][0], 0.7), (sp["Cam_Grains"][0], 0.25), (sp["Cam_King"][0], 1.3), (r0, 1.0), (end, 0.8)]
    add(band(180, 700) * sway(0.11, 0.7) * env(out), 0.030, -0.3)
    add(band(260, 1100) * sway(0.08, 0.8, 2.0) * env(out), 0.022, 0.3)
    cr = [(0, 0.0), (3, 0.35), (sp["Cam_Crowd"][0], 1.0), (sp["Cam_Grains"][0], 0.35), (sp["Cam_King"][0], 0.15), (r0, 0.5), (r0 + 2, 1.2), (hit, 1.0), (hit + 0.5, 1.7), (end, 1.2)]
    add(band(220, 620) * sway(1.9, 0.45) * sway(0.43, 0.5) * env(cr), 0.030, -0.45)
    add(band(260, 760) * sway(2.3, 0.45, 1.1) * sway(0.37, 0.5, 2.2) * env(cr), 0.030, 0.45)
    # the machine: stone on stone, a groan that climbs, and the clank of each ring letting go
    up = env([(0, 0), (r0 - 0.4, 0), (r0 + 0.6, 1), (r1 - 1, 0.9), (r1 + 1, 0.25), (hit - 0.1, 0.25), (hit, 0.0), (end, 0.0)])
    add(band(28, 120) * sway(7.0, 0.5) * up, 0.13)
    add(band(300, 1500) * sway(5.3, 0.8) * sway(0.9, 0.6) * up, 0.020, 0.2)
    ph = np.cumsum(38 + 22 * np.clip((t - r0) / (r1 - r0), 0, 1)) / SR * 2 * math.pi
    add((np.sin(ph) + 0.5 * np.sin(2.01 * ph) + 0.25 * np.sin(2.98 * ph)) * up * sway(0.6, 0.5), 0.085)
    for j, at in enumerate((r0 + 0.1, r0 + 3.9, r0 + 4.6, r0 + 5.3)):
        i = int(at * SR)
        q = np.arange(min(n - i, int(3.2 * SR))) / SR
        c = sum(a * np.sin(2 * math.pi * f * (1 - 0.06 * j) * q) * np.exp(-q * d) for f, a, d in ((71, 1, 1.6), (118, 0.7, 2.1), (193, 0.5, 3.0), (311, 0.3, 4.4), (467, 0.2, 6.0)))
        x = np.zeros(n)
        x[i:i + len(q)] = c * np.minimum(1, q * 500)
        add(x, 0.075, (-0.4, 0.3, -0.2, 0.4)[j])
    # the blow: a held breath, then everything
    hush = env([(0, 1), (hit - 0.9, 1), (hit - 0.35, 0.25), (hit - 0.01, 0.12), (hit, 1), (end, 1)])
    left, right = left * hush, right * hush
    i = int(hit * SR)
    q = np.arange(n - i) / SR
    boom = np.sin(2 * math.pi * (30 * q + 16 * (1 - np.exp(-q * 9)))) * np.exp(-q * 1.1)
    crack = band(900, 7000)[i:] * np.exp(-q * 16) * 0.30 + band(60, 400)[i:] * np.exp(-q * 2.2) * 0.34
    ring = sum(a * np.sin(2 * math.pi * f * q + p) for f, a, p in ((523.3, 0.4, 0), (524.6, 0.4, 1), (784.9, 0.22, 2), (1046.0, 0.12, 0.5))) * np.minimum(1, q * 1.2) * np.exp(-q * 0.10)
    x = np.zeros(n)
    x[i:] = boom * 0.95 + crack
    add(x, 0.75)
    x[i:] = ring
    add(x, 0.055)
    st = np.stack([left, right], 1)
    st = np.tanh(st * 1.25)
    st *= env([(0, 0), (1.0, 1), (end - 1.2, 1), (end, 0)])[:, None]
    st *= 0.89 / np.abs(st).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    print("sound", path, round(end, 1), "s; needle at", round(hit, 1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "opening.wav")

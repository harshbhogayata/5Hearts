"""Paints the prologue's sky as two HDR panoramas for Unreal, matched to A1 v2: a dark wine-red sky, brightest
low in the west, with long torn cloud; and a separate, almost neutral one that lights the stone. A real red sky
would turn the white city orange, and in A1 the stone is cool grey, so the two are kept apart on purpose.

    python3 Scripts/unreal/make_dusk_sky.py            # writes Renders/sky/T_DuskSky.hdr and T_DuskLight.hdr
Needs numpy and OpenCV. Direction in the picture: the middle column is north, left of it is west, row 0 is up.
"""
import math
import os
import sys

import cv2
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Renders", "sky")
W, H = 4096, 2048


def tile_noise(n=1024, octaves=8, seed=3, gain=0.52):
    """Periodic cloud noise: random grids of doubling detail, smoothly enlarged and added."""
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        k = 4 << o
        if k > n:
            break
        g = rng.random((k, k), np.float32)
        g = np.pad(g, 2, mode="wrap")
        s = n // k
        big = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2 * s:-2 * s, 2 * s:-2 * s]
        out += amp * big
        tot += amp
        amp *= gain
    return out / tot


def sample(tex, u, v):
    n = tex.shape[0]
    return cv2.remap(tex, ((u % 1.0) * n).astype(np.float32), ((v % 1.0) * n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def sky():
    lon = (np.arange(W, dtype=np.float32) + 0.5) / W * 2 * np.pi - np.pi      # 0 = north, negative = west
    lat = np.pi / 2 - (np.arange(H, dtype=np.float32) + 0.5) / H * np.pi
    lon, lat = np.meshgrid(lon, lat)
    x, y, z = np.sin(lon) * np.cos(lat), np.cos(lon) * np.cos(lat), np.sin(lat)     # x east, y north, z up
    sun = np.array([math.sin(math.radians(-62)), math.cos(math.radians(-62)), 0.02])    # it set in the north-west
    west = np.clip(0.5 + 0.5 * (x * sun[0] + y * sun[1]), 0, 1)
    up = np.clip(z, 0, 1)
    c = lambda *v: np.array(v, np.float32)  # noqa: E731
    horizon = mix(c(0.105, 0.030, 0.035), c(0.62, 0.075, 0.040), west ** 5)
    zenith = mix(c(0.050, 0.011, 0.015), c(0.080, 0.012, 0.014), west ** 2)
    base = mix(horizon, zenith, up ** 0.42)
    # long cloud on a high flat layer, dragged from west to east, lit from below on its western edges
    t = 1.0 / (up + 0.055)
    px, py = x * t, y * t
    a, b = tile_noise(seed=3), tile_noise(seed=11)
    ang = math.radians(12)
    qx, qy = px * math.cos(ang) + py * math.sin(ang), -px * math.sin(ang) + py * math.cos(ang)
    wx = sample(b, qx * 0.020 + 0.3, qy * 0.035) - 0.5
    wy = sample(b, qx * 0.017 + 0.7, qy * 0.040 + 0.4) - 0.5
    dens = lambda ox, oy: (0.66 * sample(a, (qx + ox) * 0.034 + wx * 0.12, (qy + oy) * 0.110 + wy * 0.22)  # noqa: E731
                           + 0.34 * sample(b, (qx + ox) * 0.150 + wx * 0.25, (qy + oy) * 0.360))
    d = dens(0, 0)
    edge = np.clip((d - dens(-0.9, 0.25)) * 9, -1, 1)
    cover = smooth(0.40, 0.58, d) * smooth(-0.01, 0.05, z)
    lit = np.clip(0.30 + 0.75 * edge, 0, 1) * west ** 3.2 * (1 - 0.62 * up)
    rim = np.clip(edge, 0, 1) * (0.35 + 0.65 * west)
    cloud = mix(base * 0.30 + c(0.006, 0.003, 0.004) + rim[..., None] * c(0.085, 0.018, 0.020), c(0.84, 0.118, 0.056), np.clip(lit, 0, 1))
    img = mix(base, cloud, cover * 0.92)
    thin = smooth(0.50, 0.80, sample(b, qx * 0.05, qy * 0.32 + wy)) * (1 - cover) * west ** 2 * (1 - up) * 0.5
    img = mix(img, c(0.85, 0.12, 0.06), thin * 0.55)
    haze = np.exp(-np.clip(z, 0, 1) * 26)
    img = mix(img, mix(c(0.075, 0.040, 0.044), c(0.40, 0.085, 0.060), west ** 4), haze * 0.75)
    under = mix(mix(c(0.075, 0.040, 0.044), c(0.40, 0.085, 0.060), west ** 4), c(0.045, 0.026, 0.028), smooth(0.02, 0.30, -z))
    img = np.where(z[..., None] < 0, under, img)         # the haze carries on below the skyline, so no dark strip shows past the last houses
    # thin smoke standing over the far districts and leaning east, as in A1
    e = np.degrees(lat)
    lo = np.degrees(lon)
    for k, (az, tall, wide, lean, thick) in enumerate(((-31, 6.5, 0.55, 9.0, 0.50), (-14, 4.0, 0.40, 6.0, 0.42), (24, 7.5, 0.60, 11.0, 0.46), (61, 5.0, 0.45, 8.0, 0.40),
                                                       (-78, 6.0, 0.50, 8.0, 0.40), (142, 5.0, 0.6, 8.0, 0.4), (-150, 4.2, 0.5, 8.0, 0.4))):
        q = np.clip((e + 0.6) / (tall * 1.5), 0, 1)
        slow = sample(a, lo * 0.030 + k * 0.31, e * 0.05 - q * 0.2) - 0.5          # the wind bends the whole column
        curl = sample(b, lo * 0.10 + k * 0.17, e * 0.13) - 0.5                       # and it rolls as it climbs
        fine = sample(a, lo * 0.34 + k * 0.23, e * 0.40) - 0.5
        off = lo - az - lean * q ** 1.7 - (slow * 9.0 + curl * 5.5 + fine * 1.6) * q
        half = wide * (0.5 + 7.5 * q ** 0.85)
        d = np.exp(-np.abs(off / half) ** 2.0) * smooth(-0.8, 0.0, e) * (1 - q) ** 1.5 * np.clip(0.9 + 2.6 * curl + 2.2 * fine, 0.0, 1.5)
        img = mix(img, img * 0.22 + c(0.012, 0.008, 0.009), np.clip(d * thick * 1.5, 0, 0.8))
    dust = 1 - np.exp(-img[..., :1] / 0.02)              # measured against A1: smoke greys the red a little everywhere
    img = img + dust * c(0.0, 0.017, 0.022)
    return img.astype(np.float32), west, z


def light(west, z):
    """What falls on the stone: soft cool grey from above, a little rose from the west, dark below."""
    c = lambda *v: np.array(v, np.float32)  # noqa: E731
    up = np.clip(z, 0, 1)
    img = mix(c(0.73, 0.640, 0.680), c(0.37, 0.325, 0.348), up ** 0.5)          # walls need as much as the paving
    img = img + west[..., None] ** 6 * (1 - up[..., None]) * c(1.30, 0.44, 0.31)
    img = np.where(z[..., None] < 0, c(0.17, 0.140, 0.138), img)
    return cv2.GaussianBlur(cv2.resize(img.astype(np.float32), (512, 256), interpolation=cv2.INTER_AREA), (0, 0), 6)


def tonemap(img, stops=0.0):
    v = np.clip(img * 2 ** stops, 0, None)
    v = (v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14)
    return (np.clip(v, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    s, west, z = sky()
    cv2.imwrite(os.path.join(OUT, "T_DuskSky.hdr"), s[..., ::-1])
    cv2.imwrite(os.path.join(OUT, "T_DuskLight.hdr"), light(west, z)[..., ::-1])
    if "--preview" in sys.argv:
        cv2.imwrite(os.path.join(OUT, "preview.jpg"), tonemap(cv2.resize(s[: H // 2 + 60], (1500, 405), interpolation=cv2.INTER_AREA))[..., ::-1])
    print("sky written to", os.path.abspath(OUT))

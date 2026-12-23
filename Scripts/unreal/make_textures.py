"""Makes the prologue's surface textures from scratch: weathered limestone, plaster, old cast bronze, and a shared
sheet of large stains. Every texture tiles without a seam. No downloads and no licences to track.

    python3 Scripts/unreal/make_textures.py [--size 4096] [--preview]     # writes Renders/textures/*.png

Each surface has two pictures: _C (colour, with how smooth it is in the alpha) and _N (the direction of every bump
in red and green, the crevices in blue, the height in the alpha). T_Grime holds four different big stains, one per channel.
"""
import os
import sys

import cv2
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Renders", "textures")
N = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 4096


def grid(k, ky, rng):
    """A k by ky sheet of random dots, enlarged smoothly to full size so that it still repeats."""
    g = np.pad(rng.random((ky, k), np.float32), 3, mode="wrap")
    i = np.arange(N, dtype=np.float32) + 0.5
    x, y = np.meshgrid(i * (k / N) + 2.5, i * (ky / N) + 2.5)
    return cv2.remap(g, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def fbm(seed, first=4, octaves=8, gain=0.5, stretch=1):
    """Cloudy noise that repeats. stretch > 1 draws it out downward."""
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((N, N), np.float32), 1.0, 0.0
    for o in range(octaves):
        k = first << o
        if k > N // 2:
            break
        out += amp * grid(k, max(2, k // stretch), rng)
        tot += amp
        amp *= gain
    out /= tot
    lo, hi = (float(v) for v in np.percentile(out[::8, ::8], (1, 99)))
    return np.clip((out - lo) / (hi - lo), 0, 1)


def warp(img, dx, dy):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    return cv2.remap(np.ascontiguousarray(img), ((x + dx) % N).astype(np.float32), ((y + dy) % N).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cells(seed, n):
    """Distance to the nearest and the second nearest of n scattered points, on a sheet that repeats."""
    rng = np.random.default_rng(seed)
    s = N // 4
    p = rng.random((n, 2)) * s
    img = np.full((s * 3, s * 3), 255, np.uint8)
    lab = np.zeros((s * 3, s * 3), np.int32)
    del lab
    for ox in range(3):
        for oy in range(3):
            q = (p + (ox * s, oy * s)).astype(int)
            img[q[:, 1], q[:, 0]] = 0
    d, l = cv2.distanceTransformWithLabels(img, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    edge = (np.abs(cv2.Laplacian(l.astype(np.float32), cv2.CV_32F)) > 0).astype(np.uint8)
    e = cv2.distanceTransform(1 - edge, cv2.DIST_L2, 5)
    c = slice(s, 2 * s)
    up = lambda v: cv2.resize(v[c, c], (N, N), interpolation=cv2.INTER_LINEAR) * 4  # noqa: E731
    ident = cv2.resize(((l[c, c] % 9973) * 0.6180339 % 1).astype(np.float32), (N, N), interpolation=cv2.INTER_NEAREST)
    return up(d), up(e), ident


def blur(x, r):
    p = int(r * 3) + 2
    y = cv2.copyMakeBorder(x, p, p, p, p, cv2.BORDER_WRAP)
    return cv2.GaussianBlur(y, (0, 0), r)[p:-p, p:-p]


def normal(h, metres, tall):
    """Turn a height sheet (0 to 1, tall metres high) into bump directions."""
    px = metres / N
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * tall / (2 * px)
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * tall / (2 * px)
    n = np.stack([-gx, -gy, np.ones_like(h)], 2)
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def save(name, col, smooth, h, metres, tall, ao_r=14):
    n = normal(h, metres, tall)
    ao = np.clip(1 - (blur(h, ao_r * N / 4096) - h) * 3.2, 0, 1)
    b = lambda v: (np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)  # noqa: E731
    srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.clip(col, 1e-5, 1), 1 / 2.4) - 0.055)
    cv2.imwrite(os.path.join(OUT, name + "_C.png"), cv2.merge([b(srgb[..., 2]), b(srgb[..., 1]), b(srgb[..., 0]), b(smooth)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    cv2.imwrite(os.path.join(OUT, name + "_N.png"), cv2.merge([b(ao), b(n[..., 1] * 0.5 + 0.5), b(n[..., 0] * 0.5 + 0.5), b(h)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    print(name, "done", flush=True)


def tone(stops, t):
    """Colour along a list of (position, rgb)."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][k] for s in stops]).astype(np.float32) for k in range(3)], 2)


def limestone():
    """Four metres of pale, bedded limestone a few hundred years old: pits, shell holes, hairline cracks and flaked skin."""
    w1, w2 = fbm(1, 4, 6), fbm(2, 4, 6)
    bed = warp(fbm(3, 2, 8, 0.55, stretch=1).T, (w1 - .5) * N * .02, (w2 - .5) * N * .05)      # layers laid down in water
    fine, grit = fbm(4, 64, 6, 0.62), fbm(5, 512, 3, 0.7)
    broad = fbm(6, 4, 7)
    pits = step(0.70, 0.90, fbm(7, 96, 4, 0.55)) * step(0.35, 0.75, fbm(8, 8, 5))
    small = step(0.76, 0.93, fbm(9, 256, 3, 0.6)) * (0.35 + 0.65 * step(0.3, 0.7, fbm(10, 12, 4)))
    ridge = 1 - np.abs(2 * warp(fbm(11, 5, 7, 0.52), (w2 - .5) * N * .06, (w1 - .5) * N * .06) - 1)
    crack = step(0.975, 0.998, ridge) * step(0.45, 0.62, fbm(12, 5, 4))
    flake_m = warp(fbm(13, 6, 7, 0.55), (w1 - .5) * N * .05, 0)
    flake = step(0.60, 0.625, flake_m)                                                      # where the old skin has come off
    h = 0.62 + 0.10 * (broad - .5) + 0.07 * (bed - .5) + 0.07 * (fine - .5) + 0.05 * (grit - .5) - 0.30 * pits - 0.14 * small - 0.42 * crack - 0.13 * flake * (0.8 + 0.4 * fine)
    t = np.clip(0.52 + 0.55 * (broad - .5) + 0.35 * (bed - .5) + 0.22 * (fine - .5) + 0.16 * (grit - .5), 0, 1)
    c = tone([(0, (0.30, 0.275, 0.245)), (0.35, (0.46, 0.435, 0.40)), (0.65, (0.60, 0.575, 0.54)), (1, (0.71, 0.69, 0.655))], t)
    dirt = np.clip(0.75 * pits + 0.5 * small + 0.95 * crack + 0.35 * step(0.55, 0.62, flake_m) * (1 - flake), 0, 1)[..., None]
    c = c * (1 - 0.62 * dirt) + np.array((0.16, 0.13, 0.105), np.float32) * 0.62 * dirt
    c = c * (1 + 0.13 * flake[..., None])                                                   # fresh stone is paler
    lich = (step(0.66, 0.80, fbm(14, 24, 5, 0.6)) * step(0.55, 0.8, fbm(15, 5, 4)))[..., None] * 0.35
    c = c * (1 - lich) + np.array((0.235, 0.225, 0.185), np.float32) * lich
    save("T_Limestone", c, np.clip(0.20 + 0.10 * (broad - .5) - 0.10 * pits - 0.06 * flake + 0.05 * (grit - .5), 0, 1), h, 4.0, 0.030)


def plaster():
    """Four metres of lime plaster over rough stone, blown off in patches."""
    w1, w2 = fbm(21, 4, 6), fbm(22, 4, 6)
    trowel = warp(fbm(23, 8, 6, 0.55), (w1 - .5) * N * .10, (w2 - .5) * N * .03)
    fine, broad = fbm(24, 96, 6, 0.6), fbm(25, 3, 7)
    d, e, ident = cells(26, 420)
    lost_m = warp(fbm(27, 5, 8, 0.55), (w2 - .5) * N * .06, (w1 - .5) * N * .06)
    lost = step(0.665, 0.680, lost_m)
    rubble = 0.32 * step(2, 26 * N / 4096, e) + 0.12 * (ident - .5) + 0.10 * (fine - .5)
    ridge = 1 - np.abs(2 * warp(fbm(28, 6, 7, 0.52), (w1 - .5) * N * .08, (w2 - .5) * N * .08) - 1)
    crack = step(0.972, 0.996, ridge) * step(0.42, 0.62, fbm(29, 4, 4)) * (1 - lost)
    skin = 0.80 + 0.07 * (trowel - .5) + 0.04 * (fine - .5) + 0.05 * (broad - .5) - 0.35 * crack
    h = skin * (1 - lost) + (0.18 + rubble) * lost
    c = tone([(0, (0.36, 0.335, 0.30)), (0.5, (0.56, 0.53, 0.485)), (1, (0.70, 0.675, 0.635))], np.clip(0.55 + 0.75 * (broad - .5) + 0.25 * (trowel - .5) + 0.15 * (fine - .5), 0, 1))
    under = tone([(0, (0.17, 0.15, 0.125)), (1, (0.44, 0.40, 0.35))], np.clip(0.25 + 0.55 * ident * step(2, 20, e) + 0.3 * fine, 0, 1))
    rim = (step(0.62, 0.665, lost_m) * (1 - lost))[..., None]
    c = c * (1 - lost[..., None]) + under * lost[..., None]
    c = c * (1 - 0.30 * rim) * (1 - 0.6 * crack[..., None])
    save("T_Plaster", c, np.clip(0.16 + 0.10 * (broad - .5) - 0.08 * lost, 0, 1), h, 4.0, 0.055, 22)


def bronze():
    """Three metres of sand-cast bronze: casting grain, hammer dents, scratches, and green where water has sat.
    Smoothness is in the colour's alpha. How much is still bare metal is worked out from the colour in the material."""
    w1, w2 = fbm(41, 4, 6), fbm(42, 4, 6)
    grain, grit = fbm(43, 128, 5, 0.62), fbm(44, 700, 2, 0.7)
    broad, mid = fbm(45, 3, 7), warp(fbm(46, 10, 7, 0.56), (w1 - .5) * N * .05, (w2 - .5) * N * .05)
    d, e, ident = cells(47, 900)
    dent = np.clip(1 - d / ((10 + 26 * ident) * N / 1024 / 2), 0, 1) ** 2 * (ident > 0.55)
    rng = np.random.default_rng(48)
    scr = np.zeros((N, N), np.uint8)
    for _ in range(900):
        x, y = rng.integers(0, N, 2)
        a, l = rng.normal(0.15, 0.55), rng.integers(N // 60, N // 9)
        q = (int(x + l * np.cos(a)), int(y + l * np.sin(a)))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                cv2.line(scr, (int(x + ox), int(y + oy)), (q[0] + ox, q[1] + oy), int(rng.integers(50, 190)), 1, cv2.LINE_AA)
    scr = scr.astype(np.float32) / 255
    run = warp(fbm(49, 24, 7, 0.55, stretch=8), (w1 - .5) * N * .02, 0) * step(0.35, 0.8, fbm(50, 6, 5))
    drip = warp(fbm(52, 40, 7, 0.6, stretch=20), (w1 - .5) * N * .015, 0)
    film = step(0.42, 0.95, mid * 0.45 + drip * 0.60) * (0.35 + 0.65 * grain)                    # a thin bloom nearly everywhere
    crust = step(0.63, 0.86, mid * 0.60 + run * 0.30 + drip * 0.26) * (0.4 + 0.8 * grain)       # thick only where water sat
    green = np.clip(0.42 * film + 0.80 * crust, 0, 1)
    pit = step(0.74, 0.92, fbm(51, 180, 4, 0.6)) * (0.3 + 0.7 * green)
    h = 0.6 + 0.16 * (grain - .5) + 0.07 * (grit - .5) + 0.12 * (broad - .5) - 0.26 * dent - 0.10 * scr - 0.26 * pit + 0.08 * green * (grain - .2)
    t = np.clip(0.36 + 0.42 * (broad - .5) + 0.40 * (mid - .5) + 0.26 * (drip - .5) + 0.22 * (grain - .5), 0, 1)
    c = tone([(0, (0.085, 0.050, 0.028)), (0.4, (0.21, 0.125, 0.064)), (0.75, (0.37, 0.225, 0.110)), (1, (0.52, 0.335, 0.165))], t)
    c = c * (1 + 0.55 * scr[..., None]) * (1 - 0.35 * pit[..., None])
    g = tone([(0, (0.060, 0.078, 0.062)), (0.6, (0.120, 0.158, 0.128)), (1, (0.215, 0.268, 0.222))], np.clip(grain * 0.7 + 0.3 * mid, 0, 1))
    gm = (green * 0.88)[..., None]
    c = c * (1 - gm) + g * gm
    s = np.clip(0.60 + 0.16 * (broad - .5) - 0.18 * (grain - .5) - 0.44 * green - 0.25 * pit + 0.10 * scr, 0.04, 0.85)
    save("T_Bronze", c, s, h, 3.0, 0.012, 10)


def grime():
    """R: soot and rain running down. G: broad cloudy stains. B: splashes and drips. A: soft dust."""
    w1 = fbm(61, 4, 6)
    a = warp(fbm(62, 32, 8, 0.58, stretch=16), (w1 - .5) * N * .02, 0) * (0.45 + 0.55 * fbm(63, 4, 6))
    b = warp(fbm(64, 3, 8, 0.56), (w1 - .5) * N * .08, (fbm(65, 4, 5) - .5) * N * .08)
    c = step(0.55, 0.80, fbm(66, 40, 6, 0.55, stretch=4)) * step(0.4, 0.75, fbm(67, 6, 5))
    d = fbm(68, 12, 8, 0.62)
    k = lambda v: (np.clip(v, 0, 1) * 255).astype(np.uint8)  # noqa: E731
    cv2.imwrite(os.path.join(OUT, "T_Grime.png"), cv2.merge([k(c), k(b), k(a), k(d)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    print("T_Grime done", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv[1:] if a in ("limestone", "plaster", "bronze", "grime")]
    for f in (limestone, plaster, bronze, grime):
        if not only or f.__name__ in only:
            f()
    if "--preview" in sys.argv:                      # each one under a low light, to judge it by eye
        rows = []
        for n in ("T_Limestone", "T_Plaster", "T_Bronze"):
            p = os.path.join(OUT, n)
            if not os.path.exists(p + "_C.png"):
                continue
            c = cv2.resize(cv2.imread(p + "_C.png", -1), (900, 900), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            m = cv2.resize(cv2.imread(p + "_N.png", -1), (900, 900), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            nx, ny = m[..., 2] * 2 - 1, m[..., 1] * 2 - 1
            nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.01, 1))
            L = np.array((-0.62, -0.55, 0.56))
            dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
            spec = np.clip(nx * -0.35 + ny * -0.31 + nz * 0.88, 0, 1) ** (6 + 90 * c[..., 3]) * c[..., 3] ** 2 * 1.6
            v = c[..., :3] ** 2.2 * (dif * 1.7 + 0.32)[..., None] * m[..., :1] + (spec[..., None] * c[..., :3] if "Bronze" in n else 0)
            rows.append((np.clip(v, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
        cv2.imwrite(os.path.join(OUT, "preview.jpg"), np.hstack(rows))

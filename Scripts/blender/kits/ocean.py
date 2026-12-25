"""Real water, worked out once and used everywhere: waves, the net of light they throw on the sea floor, and how water and air eat colour.

- waves: a wind-driven spectrum (Tessendorf's method) in three tiling patches, swell to ripple, with sharpened crests.
- caustics: sunlight traced through those same waves, by bending 60 million rays at the surface and counting where they land.
- water_light: what lies between the eye and the sea floor. Red dies first, then green, so near things keep their colour and far ones go
  turquoise, then blue. The light in between is added along each ray, shadowed by whatever stands above, so shafts are true volumes.
All of it is numpy, and the numbers (absorption, scattering, wave spectrum) are the ones to copy into Unreal's water.
"""
import math

import numpy as np

SIGMA_A = np.array([0.100, 0.0150, 0.0070])   # absorbed per metre, red green blue: clear tropical water
SIGMA_S = np.array([0.0060, 0.0078, 0.0095])  # scattered per metre
GLOW = 0.27                                     # how much of that light reaches the eye, set by eye against the reference


def patch(n, size, wind, direction, seed, lo=None, hi=None, height=None, chop=0.9):
    """One tile of sea: height and sideways push, n x n over `size` metres. lo and hi cut the wavelengths it holds."""
    rng = np.random.default_rng(seed)
    k1 = 2 * np.pi * np.fft.fftfreq(n, size / n)
    kx, ky = np.meshgrid(k1, k1, indexing="ij")
    k = np.hypot(kx, ky)
    k[0, 0] = 1e-6
    L = wind ** 2 / 9.81
    w = np.array([math.cos(direction), math.sin(direction)])
    c = (kx * w[0] + ky * w[1]) / k
    P = np.exp(-1 / (k * L) ** 2) / k ** 4 * (0.12 + 0.88 * c ** 2) * np.where(c < 0, 0.25, 1.0)
    if lo:
        P = P * (k < 2 * np.pi / lo)
    if hi:
        P = P * (k > 2 * np.pi / hi)
    P[0, 0] = 0
    h = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) * np.sqrt(P / 2)
    H = np.fft.ifft2(h)
    s = H.real.std()
    g = (height or 0.05) / s
    dx, dy = (np.fft.ifft2(-1j * q / k * h).real * g * chop for q in (kx, ky))
    return dict(size=size, h=(H.real * g).astype(np.float32), dx=dx.astype(np.float32), dy=dy.astype(np.float32))


def look(t, x, y, size):
    """Read a tile at world places, smoothly, repeating."""
    n = t.shape[0]
    u, v = x / size * n, y / size * n
    i, j = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
    fu, fv = (u - i).astype(np.float32), (v - j).astype(np.float32)
    i0, j0, i1, j1 = i % n, j % n, (i + 1) % n, (j + 1) % n
    if t.ndim == 3:
        fu, fv = fu[..., None], fv[..., None]
    return (t[i0, j0] * (1 - fu) + t[i1, j0] * fu) * (1 - fv) + (t[i0, j1] * (1 - fu) + t[i1, j1] * fu) * fv


class Sea:
    """Jaladhi's harbour sea on a golden morning: a slow swell, wind waves on it, ripples on those."""

    def __init__(self, seed=3, swell=0.16, chop=0.055, ripple=0.0085, direction=2.5):
        self.p = [patch(512, 137.0, 9.0, direction, seed, lo=6.0, height=swell), patch(512, 23.0, 5.0, direction + 0.5, seed + 1, lo=0.45, hi=7.0, height=chop),
                  patch(512, 4.1, 3.0, direction - 0.4, seed + 2, lo=0.03, hi=0.6, height=ripple)]

    def at(self, x, y, fade=None):
        """Height and push at places. fade: how far away each is, so waves too small for the mesh are left to the shader."""
        z, dx, dy = 0.0, 0.0, 0.0
        for q, wl in zip(self.p, (30.0, 3.0, 0.3)):
            f = 1.0 if fade is None else np.clip(1.6 - fade / wl, 0, 1)
            z = z + f * look(q["h"], x, y, q["size"])
            dx, dy = dx + f * look(q["dx"], x, y, q["size"]), dy + f * look(q["dy"], x, y, q["size"])
        return z, dx, dy

    def caustic(self, depth=6.0, sun=(0.3, 0.1, 0.95), size=11.0, n=768, k=7, height=0.021, seed=11):
        """Trace the sun through a tile of the wind waves (ripples left out: they only blur it) and count the rays on a floor
        `depth` metres down. 1.0 is even light."""
        w = patch(1024, size, 4.0, 0.8, seed, lo=0.75, hi=4.5, height=height, chop=0)["h"]
        s = -np.asarray(sun, float) / np.linalg.norm(sun)
        m = n * k
        g = (np.arange(m) + 0.5) / m * size
        out = np.zeros(n * n)
        gx_, gy_ = (np.roll(w, -1, 0) - np.roll(w, 1, 0)) / (2 * size / 1024), (np.roll(w, -1, 1) - np.roll(w, 1, 1)) / (2 * size / 1024)
        for a in np.array_split(g, 16):
            x, y = np.meshgrid(a, g, indexing="ij")
            nn = np.stack([-look(gx_, x, y, size), -look(gy_, x, y, size), np.ones_like(x)], -1)
            nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
            c = -(nn @ s)
            r = 1 / 1.333
            t = r * s + (r * c - np.sqrt(1 - r * r * (1 - c * c)))[..., None] * nn
            d = depth / -t[..., 2]
            px, py = (np.floor((q + t[..., i] * d) / size * n).astype(np.int64) % n for i, q in ((0, x), (1, y)))
            out += np.bincount((px * n + py).ravel(), minlength=n * n)
        out = out.reshape(n, n)
        return (out / out.mean()).astype(np.float32)


def refracted(sun):
    """The sun's direction (toward it) once it is under water."""
    s = np.asarray(sun, float) / np.linalg.norm(sun)
    h = s[:2] / 1.333
    return np.array([*h, math.sqrt(1 - h @ h)])


def water_light(rgb, pos, cam, sun, beams, shadow=None, steps=48, far=150.0, sun_col=(1.0, 0.80, 0.55), sun_power=3.0, sky=(0.10, 0.30, 0.40), g=0.48, seed=1):
    """Put the water in: rgb is the lit scene with no water, pos where each pixel lands (nan or far for open water)."""
    H, W = rgb.shape[:2]
    d = pos - cam
    dist = np.linalg.norm(d, axis=-1)
    v = d / np.maximum(dist, 1e-6)[..., None]
    dist = np.minimum(dist, far)
    s = refracted(sun)
    ext = SIGMA_A + SIGMA_S
    T = np.exp(-ext * dist[..., None]).astype(np.float32)
    cosg = v @ s
    phase = 0.30 + 0.30 * (1 - g * g) / np.power(1 + g * g - 2 * g * cosg, 1.5)
    rng = np.random.default_rng(seed)
    jit = rng.random((H, W)).astype(np.float32)
    acc = np.zeros((H, W, 3), np.float32)
    # steps bunch near the eye, where shafts are seen best
    e = (np.arange(steps + 1) / steps) ** 1.6
    for i in range(steps):
        t = dist * (e[i] + (e[i + 1] - e[i]) * jit)
        dt = dist * (e[i + 1] - e[i])
        p = cam + v * t[..., None]
        z = np.minimum(p[..., 2], -0.02)
        up = -z / s[2]
        sx, sy = p[..., 0] + s[0] * up, p[..., 1] + s[1] * up  # where this light came through the surface
        b = look(beams[0], sx, sy, beams[1])
        if shadow is not None:
            b = b * shadow(sx, sy, z)
        direct = np.asarray(sun_col) * sun_power * b[..., None] * np.exp(-ext * up[..., None]) * phase[..., None]
        amb = np.asarray(sky) * np.exp(-(SIGMA_A * 0.9) * (-z)[..., None])
        acc += (np.exp(-ext * t[..., None]) * SIGMA_S * dt[..., None] * (direct + amb) * GLOW).astype(np.float32)
    # the light in the water is soft by nature: smooth out the sampling grain, but not across the edges of near things
    ld = np.log(np.maximum(dist, 0.05))
    num, den = np.zeros_like(acc), np.zeros((H, W, 1), np.float32)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            q, l_ = np.roll(acc, (dy, dx), (0, 1)), np.roll(ld, (dy, dx), (0, 1))
            w_ = (np.exp(-((l_ - ld) / 0.25) ** 2) * math.exp(-(dx * dx + dy * dy) / 9.0)).astype(np.float32)[..., None]
            num += q * w_
            den += w_
    return rgb * T + num / den


# ---------------------------------------------------------------------------- pictures
def agx(x, contrast=1.0, sat=1.12, gain=1.0):
    """A film-like curve (after Troy Sobotka's AgX, Benjamin Wrensch's fit): bright colours roll off to pale instead of clipping."""
    M = np.array([[0.842479062253094, 0.0423282422610123, 0.0423756549057051], [0.0784335999999992, 0.878468636469772, 0.0784336], [0.0792237451477643, 0.0791661274605434, 0.879142973793104]])
    I = np.array([[1.19687900512017, -0.0528968517574562, -0.0529716355144438], [-0.0980208811401368, 1.15190312990417, -0.0980434501171241], [-0.0990297440797205, -0.0989611768448433, 1.15107367264116]])
    x = np.maximum(x * gain, 1e-10) @ M
    x = np.clip((np.log2(x) + 12.47393) / (4.026069 + 12.47393), 0, 1)
    x2, x4 = x * x, x ** 4
    y = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232
    y = np.power(np.maximum(y, 0), 1.0 + 0.35 * contrast)
    lum = (y @ [0.2126, 0.7152, 0.0722])[..., None]
    y = lum + (y - lum) * (1 + (sat - 1) + 0.30 * contrast)
    return np.clip(y @ I, 0, 1)


def blur(a, r):
    """A soft blur by repeated boxes."""
    r = max(1, int(r))
    for ax in (0, 1):
        for _ in range(3):
            p = np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in range(a.ndim)], mode="edge")
            c = np.cumsum(p, ax, dtype=np.float64)
            a = ((np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def bloom(x, k=0.10, knee=1.0):
    b = np.maximum(x - knee, 0)
    b = np.minimum(b, 12)
    w = x.shape[1]
    return x + k * (0.5 * blur(b, w / 400) + 0.3 * blur(b, w / 120) + 0.2 * blur(b, w / 35))

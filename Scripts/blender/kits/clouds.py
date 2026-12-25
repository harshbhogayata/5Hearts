"""A real sky: heaped morning clouds marched through a volume of noise, lit by the low sun, golden on one side and blue in the shade."""
import math

import numpy as np

import ocean as O


def noise3(n, cells, seed, octaves=3):
    """Tiling smooth noise in a cube, 0 to 1."""
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((n, n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        g = rng.random((c, c, c), np.float32)
        t = np.arange(n) / n * c
        i = t.astype(int)
        f = (t - i).astype(np.float32)
        f = f * f * (3 - 2 * f)
        for ax in range(3):
            sh = [1, 1, 1]
            sh[ax] = n
            fr = f.reshape(sh)
            g = np.take(g, i % c, ax) * (1 - fr) + np.take(g, (i + 1) % c, ax) * fr
        out += amp * g
        tot += amp
        amp *= 0.5
    return out / tot


def worley(n, cells, seed):
    """Tiling puffs: 1 at scattered centres, falling off between them."""
    rng = np.random.default_rng(seed)
    p = rng.random((cells, cells, cells, 3))
    g = (np.arange(n) + 0.5) / n * cells
    X = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).astype(np.float32)
    c0 = np.floor(X).astype(int)
    best = np.full((n, n, n), 9.0, np.float32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                c = c0 + [i, j, k]
                q = c + p[c[..., 0] % cells, c[..., 1] % cells, c[..., 2] % cells]
                best = np.minimum(best, ((X - q) ** 2).sum(-1))
    return np.clip(1 - np.sqrt(best), 0, 1)


def tri(v, p):
    n = v.shape[0]
    q = p * n
    i = np.floor(q).astype(np.int32)
    f = (q - i).astype(np.float32)
    a, b = i % n, (i + 1) % n
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    x0, y0, z0, x1, y1, z1 = a[..., 0], a[..., 1], a[..., 2], b[..., 0], b[..., 1], b[..., 2]
    return ((v[x0, y0, z0] * (1 - fx) + v[x1, y0, z0] * fx) * (1 - fy) + (v[x0, y1, z0] * (1 - fx) + v[x1, y1, z0] * fx) * fy) * (1 - fz) + \
           ((v[x0, y0, z1] * (1 - fx) + v[x1, y0, z1] * fx) * (1 - fy) + (v[x0, y1, z1] * (1 - fx) + v[x1, y1, z1] * fx) * fy) * fz


class Sky:
    BASE, TOP = 1100.0, 5200.0

    def __init__(self, sun, seed=7, cover=0.47):
        self.sun, self.cover = np.asarray(sun, float), cover
        w = 0.62 * worley(64, 4, seed) + 0.26 * worley(64, 8, seed + 1) + 0.12 * worley(64, 16, seed + 2)
        q = 0.85 * noise3(64, 5, seed + 3, 5) + 0.50 * w
        self.shape = np.clip((q - q.mean()) / (4.2 * q.std()) + 0.5, 0, 1).astype(np.float32)
        self.map = noise3(64, 5, seed + 4, 3)[:, :, 7]
        self.fine = (0.6 * worley(48, 6, seed + 5) + 0.4 * worley(48, 12, seed + 6)).astype(np.float32)

    def density(self, p, fine=True):
        h = (p[..., 2] - self.BASE) / (self.TOP - self.BASE)
        m = O.look(self.map, p[..., 0], p[..., 1], 26000.0)
        away = np.hypot(p[..., 0], p[..., 1])
        m = m - 0.20 * np.clip(1 - (away - 7000) / 8000, 0, 1)  # open sky overhead, heaps toward the rim
        tall = np.clip((m - (1 - self.cover) + 0.10) * 5.0, 0, 1)  # how high each heap has grown
        env = np.clip(h * 14, 0, 1) * np.clip((tall - h) * 1.7, 0, 1)
        s = tri(self.shape, p / 4300.0)
        d = np.clip(s - (0.93 - 0.60 * env), 0, 1) * (env > 0)
        if fine:
            e = 0.62 * tri(self.fine, p / 1250.0) + 0.38 * tri(self.fine, p / 430.0 + 0.37)   # billows on billows
            d = np.clip(d - 0.46 * (1 - e) * np.clip(1.25 - d * 1.7, 0, 1), 0, 1) * 1.25
        return d * 0.030

    def colour(self, d):
        """The clear air behind the clouds: deep above, peach at the rim, brightest toward the sun."""
        up = np.clip(d[..., 2], 0, 1)[..., None]
        t = np.clip((d @ self.sun) * 0.5 + 0.5, 0, 1)[..., None]
        zen, mid, rim = np.array([0.060, 0.120, 0.36]), np.array([0.46, 0.25, 0.36]), np.array([1.25, 0.46, 0.22])
        c = mid + (zen - mid) * (1 - np.exp(-up * 3.2))
        c = c + (rim - c) * np.exp(-up * 5.0) * (0.55 + 0.45 * t)
        c = c + np.array([2.4, 1.05, 0.34]) * (t ** 26) * np.exp(-up * 2.2)
        return c + np.array([3.0, 1.7, 0.7]) * t ** 420 + np.array([60, 40, 20]) * (t > 0.99985)

    def march(self, d, steps=44, seed=1):
        """Sky light for directions d (n, 3)."""
        out = np.zeros(d.shape, np.float32)
        for part in np.array_split(np.arange(len(d)), max(1, len(d) // 60000)):
            v = d[part]
            z = np.maximum(v[:, 2], 0.012)
            t0, t1 = self.BASE / z, np.minimum(self.TOP / z, 60000.0)
            ok = t1 > t0
            j = np.random.default_rng(seed + part[0]).random(len(part)).astype(np.float32)
            T, L = np.ones(len(part), np.float32), np.zeros((len(part), 3), np.float32)
            cos = v @ self.sun
            ph = 0.55 * (1 - 0.45) / (1 + 0.45 - 0.9 * cos * 0.9) ** 1.5 + 0.55 + 1.6 * np.clip(cos, 0, 1) ** 24
            dt = np.maximum(0, t1 - t0) / steps
            far = np.exp(-t0 / 26000.0)
            for i in range(steps):
                p = v * (t0 + (i + j) * dt)[:, None]
                den = self.density(p) * ok
                hit = (den > 1e-5) & (T > 0.02)
                if not hit.any():
                    continue
                q, tau = p[hit], np.zeros(hit.sum(), np.float32)
                for s in (90.0, 260.0, 620.0, 1300.0):
                    tau += self.density(q + self.sun * s, fine=s < 300) * s * 0.75
                h = (q[:, 2] - self.BASE) / (self.TOP - self.BASE)
                lit = (0.80 * np.exp(-tau) + 0.20 * np.exp(-tau * 0.22)) * (1 - 0.65 * np.exp(-den[hit] * 260))
                a = 1 - np.exp(-den[hit] * dt[hit])
                c = lit[:, None] * ph[hit, None] * np.array([5.6, 2.35, 1.0]) + (0.30 + 0.45 * h)[:, None] * np.array([0.34, 0.26, 0.44])
                L[hit] += (T[hit] * a)[:, None] * c
                T[hit] *= 1 - a
            bg = self.colour(v)
            cl = L * far[:, None] + ((1 - T) * (1 - far))[:, None] * bg
            out[part] = cl + T[:, None] * bg
        return out

    def dome(self, w=1536, h=768):
        """The whole sky as a picture Blender can light the world with (0 longitude is +X... see jaladhi_water_shot)."""
        lon = (np.arange(w) + 0.5) / w * 2 * math.pi - math.pi
        lat = math.pi / 2 - (np.arange(h // 2) + 0.5) / h * math.pi
        A, E = np.meshgrid(lon, lat)
        d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
        up = self.march(d, 26).reshape(h // 2, w, 3)
        low = up[-1:].repeat(h - h // 2, 0) * np.linspace(0.8, 0.25, h - h // 2)[:, None, None]
        return np.concatenate([up, low]).astype(np.float32)

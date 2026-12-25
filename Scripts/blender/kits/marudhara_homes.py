"""Homes on Marudhara: shells. Lapped bands that slide back, a wound shell that gains a chamber with each child, seed towers that drink the
wind, buds of scales, limpets holding on. The queen's court keeps its glaze like a mirror; the poor platform mends with what other cities threw away.

From the scripts and the world rules: overlapping pale ceramic shells angled away from the sun, no windows, surfaces that draw back; homes
that ride level in cradles while the deck tilts; dew fins and gutters into dented tanks with a family's stripes; a cup on every sill; on the
poor platform deck plate for walls, an engine hatch for a door and a gear wheel for a step. No palaces, no kiosks, no carved lattice.

Each home stands on z = 0, faces -y, and comes back as (Maker, info) with info: r (half width, half depth), h (height).
rich: 1 the court, 0.5 a trade street, 0 the poor platform.
"""
import math

import numpy as np

from homes_make import UP, Maker, bez, move, rot, size, unit
from jaladhi_homes import facing, jar, pick, plate, ring

COURT = [(0.86, 0.83, 0.77), (0.84, 0.76, 0.70), (0.76, 0.82, 0.78), (0.88, 0.85, 0.80)]
TRADE = [(0.64, 0.60, 0.53), (0.62, 0.53, 0.44), (0.54, 0.57, 0.52), (0.62, 0.54, 0.41), (0.66, 0.63, 0.58), (0.56, 0.54, 0.54)]
POOR = [(0.46, 0.38, 0.29), (0.50, 0.44, 0.36), (0.38, 0.29, 0.21), (0.55, 0.51, 0.45), (0.36, 0.35, 0.31), (0.47, 0.34, 0.24)]
CLOTHS = [(0.36, 0.075, 0.040), (0.46, 0.235, 0.060), (0.060, 0.080, 0.170), (0.46, 0.385, 0.270), (0.200, 0.045, 0.065), (0.055, 0.150, 0.145), (0.40, 0.145, 0.060), (0.28, 0.21, 0.15)]
TINTS = [(0.50, 0.24, 0.17), (0.30, 0.40, 0.36), (0.17, 0.20, 0.31), (0.56, 0.36, 0.15), (0.30, 0.19, 0.14), (0.52, 0.31, 0.28), (0.24, 0.32, 0.38)]
IRON = (0.20, 0.165, 0.135)
BRASS = (0.50, 0.30, 0.10)


def tones(r, rich):
    a = COURT if rich > 0.8 else TRADE if rich > 0.3 else POOR
    if rich > 0.3:                       # one shell, one maker: its bands belong together
        c = np.array(pick(r, a))
        return [tuple(c), tuple(c * 0.93), tuple(np.clip(c * 1.05, 0, 0.92))]
    return [pick(r, a) for _ in range(4)]


def bands(mk, S, n, v0, v1, cols, rich, flare=0.09, lap=0.35, u0=0.0, u1=1.0, thick=0.024, m=130, lift=None, chip=None, skip=()):
    """Lapped shell bands. S(u, v, k): u along the body, v across it, k how far out from the axis (1 = the body). Each band's lip rides over
    the next one's root. Poor shells are in more pieces, from more than one house, with the edges broken."""
    r = mk.r
    chip = (0.0 if rich > 0.8 else 0.06 if rich > 0.3 else 0.34) if chip is None else chip
    tint, per, much = np.array(pick(r, TINTS)), r.uniform(5, 14), r.uniform(0.25, 0.60)
    if rich > 0.8:
        tint, much = tint * 0.45 + 0.50, 0.8
    e = np.linspace(u0, u1, n + 1)
    e[1:-1] += r.normal(0, 0.05 if rich > 0.3 else 0.12, n - 1) / n * (u1 - u0)
    for i in range(n):
        if i in skip:
            continue
        cuts = np.linspace(v0, v1, 2) if rich > 0.8 else np.concatenate([[v0], np.sort(r.uniform(v0 + 0.2, v1 - 0.2, 1 if rich > 0.3 else r.integers(1, 4))), [v1]])
        up = 0.0 if lift is None else lift(i)
        for a, b in zip(cuts[:-1], cuts[1:]):
            if rich <= 0.3 and r.random() < 0.16:       # gone: a piece of deck plate stands in for it
                u_, v_ = np.meshgrid(np.linspace(e[i], e[i + 1] + 0.02, 6), np.linspace(a, b, 14), indexing="ij")
                mk.grid("plate", S(u_, v_, 1.03 + 0 * u_), mk.vary(pick(r, [(0.30, 0.20, 0.13), (0.22, 0.22, 0.19), (0.34, 0.14, 0.07), (0.14, 0.21, 0.21)])), 0.03)
                continue
            k = max(5, int(m * (b - a) / (v1 - v0)))
            t = np.linspace(0, 1, 15)
            w = e[i + 1] - e[i]
            v = np.linspace(a - (0.02 if a > v0 else 0), b + (0.02 if b < v1 else 0), k)
            T, V = np.meshgrid(t, v, indexing="ij")
            end = w * (1 + lap * 0.45) + w * 0.03 * np.sin(V * 5 + i)
            if chip:                                    # the lip: nibbled all along, and here and there a real piece gone
                x = np.linspace(v0, v1, 400)
                nib = np.convolve(np.clip(r.normal(0, 1, 400), 0, None) ** 1.5, np.ones(3) / 3, "same") * 0.05
                for _ in range(r.poisson(2.5 if rich > 0.3 else 5)):
                    c_, h_ = r.uniform(v0, v1), r.uniform(0.03, 0.10) * (v1 - v0)
                    nib = np.maximum(nib, np.clip(1 - np.abs(x - c_) / h_, 0, 1) ** 0.6 * r.uniform(0.15, 0.7) * (1 + 0.3 * np.sin(x * 40 + c_)))
                end = end - np.minimum(np.interp(v, x, nib)[None] * min(chip * 6, 1.3) * w * 0.55, w * 0.7)
            U = e[i] - w * lap * 0.35 + T * (end + w * lap * 0.35)
            out = 1 + flare * T ** 1.6 + up + (r.normal(0, 0.012) if rich < 0.8 else 0)
            P = S(U, V, out)
            c = mk.vary(cols[0 if r.random() < 0.6 else r.integers(len(cols))], 0.03 if rich > 0.8 else 0.07)
            if rich <= 0.3:
                tint = np.array(pick(r, TINTS)) if r.random() < 0.6 else tint
            g = np.clip(1.15 - 1.25 * T, 0, 1) * 0.9 + 0.12 + 0.50 * np.clip(np.sin(T * per + V * 0.5 + 2 * np.sin(V * 2.3)) * 1.6 - 0.5, 0, 1)      # deep colour at the root, growth lines, a pale lip
            g = np.clip(g * much, 0, 0.92)[..., None]
            mk.grid("shell", P, (c * (1 - g) + tint * g).reshape(-1, 3), thick)
            if rich > 0.8:
                mk.tube("shell" if r.random() < 0.5 else "steel", P[-1], thick * 0.62, np.asarray(cols[0]) * 0.90 if r.random() < 0.5 else BRASS, 7)
            else:                                       # clamps the size of a hand hold each lip down
                ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[-3], axis=0), axis=1))])
                for x in np.arange(r.uniform(0.2, 0.6), ln[-1] - 0.1, r.uniform(0.7, 1.1)):
                    j = int(np.searchsorted(ln, x))
                    if 0 < j < P.shape[1] - 1 and P[-1, j, 2] > 0.2:
                        d_ = unit(P[-1, j] - P[-5, j])
                        e_ = unit(P[-3, j + 1] - P[-3, j - 1])
                        nn = unit(np.cross(d_, e_))
                        nn = nn * np.sign(np.dot(nn, P[-3, j] - S(np.array([[U[-3, j]]]), np.array([[V[-3, j]]]), 0.5)[0, 0]) or 1)
                        q = P[-1, j]
                        mk.plank("steel", q - d_ * 0.16 + nn * 0.022, q + d_ * 0.05 + nn * 0.012, 0.055, 0.016, mk.vary(IRON, 0.2), up=nn, n=3)
                        mk.plank("steel", q + d_ * 0.045 + nn * 0.012, q + d_ * 0.045 - nn * 0.07, 0.055, 0.016, IRON, up=d_, n=2)


def entrance(mk, r, rich, w=1.0, h=1.95, shade=True, curtain=True, step=True):
    """A way in, under a visor of small shells that draws down when the sun turns. A raised sill keeps the sand out."""
    c = min(w / 2 - 0.02, 0.46)
    cols = tones(r, rich)
    P = ring(w, h, c, 11)
    rows = [P * [0.96, 0.99, 1] - [0, 0, 0.75], P - [0, 0, 0.30], P * [1.04, 1.01, 1] + [0, 0, 0.0], P * [1.20, 1.05, 1] + [0, -0.03, 0.16], P * [1.34, 1.09, 1] + [0, -0.05, 0.13], P * [1.36, 1.10, 1] + [0, -0.05, -0.12]]
    mk.grid("shell", np.array(rows), mk.vary(cols[0], 0.03))
    plate(mk, "dark", P * [0.96, 0.99, 1], (0, 0, 0), -0.74)
    if r.random() < 0.5:
        plate(mk, "glow", ring(w * 0.30, h * 0.18, 0.1) + [w * 0.12, h * 0.55, 0], (0.50, 0.22, 0.06), -0.72)
    if rich > 0.8:
        mk.tube("steel", rows[3] + [0, 0, 0.02], 0.028, BRASS, 7, caps=False)
    if curtain:
        cc = pick(r, CLOTHS)
        s = r.choice([-1, 1])
        a, b = np.array([-w / 2 * s, h * 0.93, -0.16]), np.array([w * r.uniform(-0.15, 0.35) * s, h * 0.95, -0.16])
        u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 12))
        z = np.sin(u * 22 + 2 * v) * 0.05 * (0.4 + v)
        x = a[0] + (b[0] - a[0]) * u * (1 - 0.35 * np.sin(np.pi * v * 0.9))
        P_ = np.stack([x, h * 0.94 - (h * 0.88) * v, -0.16 + z], -1)
        C = np.broadcast_to(mk.vary(cc), P_.shape).copy()
        C[-3:-1] = pick(r, CLOTHS)
        mk.grid("cloth", P_, C.reshape(-1, 3))
    mk.plank("shell" if rich > 0.3 else "steel", (-w * 0.66, 0.05, 0.12), (w * 0.66, 0.05, 0.12), 0.40, 0.16, mk.vary(cols[0]), up=(0, 1, 0), n=3)
    if shade:   # the visor
        n = 3 if rich > 0.3 else 2
        for i in range(n):
            t0, t1 = 12 + 26 * i, 12 + 26 * i + 34
            T, A = np.meshgrid(np.radians(np.linspace(t0, t1, 7)), np.linspace(0.02, math.pi - 0.02, 26), indexing="ij")
            R = w * (0.86 + 0.05 * i)
            q = np.stack([R * np.cos(A), h * 0.60 + R * 0.98 * np.sin(A) * np.cos(T * 0.55) + 0.10, 0.02 + R * np.sin(A) * np.sin(T) * 1.05], -1)
            mk.grid("shell", q[:, ::-1], mk.vary(cols[i % len(cols)], 0.05), 0.035)
            mk.tube("shell" if rich < 0.8 else "steel", q[-1], 0.025, np.asarray(cols[0]) * 0.8 if rich < 0.8 else BRASS, 6)
        for s in (-1, 1):
            with mk.at(move(s * w * 0.92, h * 0.60 + 0.10, 0.03), rot((0, 1, 0), 90 * s)):
                mk.lathe("steel", [(0.10, -0.03), (0.10, 0.07), (0.05, 0.10), (0.001, 0.10)], BRASS if rich > 0.8 else IRON, 14)
    with mk.at(move(r.choice([-1, 1]) * (w * 0.80 + 0.38), h * 0.52, 0.0)):
        sill(mk, r, rich)
    del step


def slot(mk, r, rich, w=0.8, h=0.20, cup=None):
    """Gills: a few short raked slits that let the air through and keep the sun out. No windows on Marudhara."""
    n = int(r.integers(3, 7))
    c = tones(r, rich)
    k = r.choice([-1, 1]) * r.uniform(8, 24)
    for i in range(n):
        x, ln = (i - (n - 1) / 2) * 0.20, (0.34 + 0.24 * math.sin(math.pi * (i + 0.7) / (n + 0.4))) * w / 0.8
        with mk.at(move(x, 0.03 * i, 0), rot((0, 0, 1), k)):
            P = ring(0.075, ln, 0.037, 5) - [0, ln / 2, 0]
            plate(mk, "dark", P, (0, 0, 0), 0.015)
            t = np.linspace(-0.5, 0.5, 9)
            q = np.stack([0.045 + 0 * t, t * ln * 1.12, 0.02 + 0.075 * np.cos(np.pi * t) ** 0.7], -1)
            mk.grid("shell", np.array([q + [0.075, 0, -0.10 * 0 - 0.05], q + [0.03, 0, 0.0], q + [-0.025, 0, 0.012]]), mk.vary(np.array(c[0]) * 0.92, 0.04), 0.018)
    del h, cup


def sill(mk, r, rich):
    """A shelf by the door, its edge raised against the tilt, and on it the cup that catches the dew."""
    c = tones(r, rich)
    a = np.linspace(0, math.pi, 15)
    q = lambda k, z: np.stack([0.42 * k * np.cos(a), 0 * a + z, 0.30 * k * np.sin(a)], -1)  # noqa: E731
    mk.grid("shell", np.array([q(0.4, -0.30), q(0.9, -0.06), q(1.0, 0.05), q(0.93, 0.05), q(0.88, -0.02), q(0.01, -0.02)]), mk.vary(c[0], 0.04), 0.0)
    for x in (r.uniform(-0.25, -0.05), r.uniform(0.08, 0.25)):
        with mk.at(move(x, -0.02, 0.13), rot((1, 0, 0), -90)):
            mk.lathe("rough" if rich < 0.8 else "steel", [(0.03, 0), (0.055, 0.06), (0.06, 0.11), (0.05, 0.11), (0.03, 0.02)], pick(r, [(0.40, 0.17, 0.08), (0.12, 0.22, 0.24)]) if rich < 0.8 else BRASS, 12)


def fins(mk, r, P, N_, rich, h=0.42):
    """Dew fins: thin standing blades in a comb, and the gutter that takes what they gather."""
    c = tones(r, rich)
    n = len(P)
    t = unit(np.gradient(P, axis=0))
    for i in range(n):
        s = h * (0.55 + 0.45 * math.sin(math.pi * (i + 0.5) / n)) * (1 if rich > 0.3 else r.uniform(0.5, 1.1))
        a = unit(np.cross(t[i], N_[i]))
        q = np.array([[P[i] - a * 0.15, P[i] - a * 0.10 + N_[i] * s * 0.7, P[i] + a * 0.05 + N_[i] * s], [P[i] + a * 0.17, P[i] + a * 0.17 + N_[i] * s * 0.6, P[i] + a * 0.10 + N_[i] * s * 1.0]])
        mk.grid("shell" if rich > 0.3 or r.random() < 0.5 else "steel", q, mk.vary(c[0] if rich > 0.3 else (0.30, 0.26, 0.21), 0.06), 0.012, smooth=False)
    mk.tube("steel", P + N_ * 0.04, 0.035, BRASS if rich > 0.8 else IRON, 6)


def hatch(mk, r, k=0.78):
    """A dead engine's hatch for a front door, and a gear wheel to step up on."""
    a = np.linspace(0, 2 * np.pi, 41)
    C = lambda q, z: np.stack([q * np.cos(a), k + q * np.sin(a), 0 * a + z], -1)  # noqa: E731
    mk.grid("steel", np.array([C(k * 0.86, -0.5), C(k * 0.86, 0.05), C(k * 0.96, 0.10), C(k * 1.10, 0.10), C(k * 1.14, 0.03), C(k * 1.14, -0.3)]), mk.vary((0.26, 0.20, 0.15)))
    plate(mk, "dark", C(k * 0.86, 0), (0, 0, 0), -0.45)
    for t in np.linspace(0, 2 * np.pi, 13)[:-1]:
        with mk.at(move(k * 1.03 * math.cos(t), k + k * 1.03 * math.sin(t), 0.09)):
            mk.lathe("steel", [(0.045, 0), (0.045, 0.035), (0.001, 0.04)], IRON, 6, smooth=False)
    mk.push(move(-k * 0.98, 0, 0.12), rot((0, 1, 0), -r.uniform(38, 80)), move(k * 0.98, 0, 0))
    mk.grid("plate", np.array([C(0.001, 0.10), C(k * 0.5, 0.09), C(k * 0.80, 0.03), C(k * 0.93, 0.0), C(k * 0.93, -0.07), C(0.001, -0.05)]), mk.vary(pick(r, [(0.16, 0.24, 0.24), (0.38, 0.12, 0.05), (0.34, 0.28, 0.20)])))
    mk.tube("steel", C(k * 0.26, 0.17), 0.025, IRON, 7, caps=False)
    for t in (0.5, 2.6, 4.7):
        mk.tube("steel", [(0, k, 0.10), (k * 0.26 * math.cos(t), k + k * 0.26 * math.sin(t), 0.17)], 0.016, IRON, 5)
    mk.pop()


def gear(mk, r, p, R=0.55, h=0.16):
    n = 16
    a = np.linspace(0, 2 * np.pi, n * 4 + 1)
    q = R * np.where((np.arange(n * 4 + 1) % 4) < 2, 1.0, 0.86)
    with mk.at(move(*p)):
        C = lambda k, z: np.stack([k * np.cos(a), k * np.sin(a), 0 * a + z], -1)  # noqa: E731
        mk.grid("steel", np.array([C(q, 0), C(q, h), C(R * 0.72, h), C(R * 0.70, h - 0.03), C(R * 0.3, h - 0.03), C(R * 0.28, h), C(0.001, h)]), mk.vary((0.24, 0.17, 0.12)), smooth=False)


def tank(mk, r, p, h=1.3, R=0.42, lie=False):
    """A family's water, dented, with its stripes."""
    c = [pick(r, CLOTHS), (0.60, 0.54, 0.43)]
    base = mk.vary((0.34, 0.29, 0.23))
    with mk.at(move(*p), *([rot((0, 1, 0), 90), move(-R, 0, -h / 2)] if lie else [rot((1, 0, 0), r.normal(0, 2))])):
        a = np.linspace(0, 2 * np.pi, 33)
        zs = np.concatenate([[0.0], np.linspace(0.02, h - 0.02, 21), [h + 0.02, h + 0.10, h + 0.13]])
        d = r.uniform(0, 6.28)
        rows, C = [], []
        s0 = r.uniform(0.25, 0.5) * h
        for z in zs:
            k = R * (1 if 0.0 < z < h else 0.92 if z <= 0 or z < h + 0.05 else 0.55 if z < h + 0.12 else 0.001)
            q = k * (1 - 0.13 * np.exp(-((np.cos(a - d) - 1) / 0.12) ** 2) * math.exp(-((z - h * 0.55) / 0.22) ** 2)) + 0.012 * (abs((z / h * 4) % 1 - 0.5) > 0.44)
            rows.append(np.stack([q * np.cos(a), q * np.sin(a), 0 * a + z], -1))
            w = (z - s0) / 0.09
            C.append(np.tile(c[int(w) % 2] if 0 <= w < 5 else base, (33, 1)))
        mk.grid("plate", np.array(rows), np.array(C).reshape(-1, 3))


# ---------------------------------------------------------------------------- the homes
def lapped(seed, rich=0.5, L=None, B=None):
    """Low and long, five to eight lapped bands, like something that curls up when it's frightened."""
    mk = Maker(seed)
    r = mk.r
    L, B, H = L or r.uniform(6.5, 9.5), B or r.uniform(2.1, 2.8), r.uniform(2.9, 3.7)
    skew = r.uniform(-0.12, 0.12)
    R = lambda u: np.clip(np.sin(np.pi * np.clip(0.07 + 0.86 * u + skew * u * (1 - u), 0.005, 0.995)), 0.02, 1) ** 0.62  # noqa: E731
    S = lambda u, v, k: np.stack([L * (u - 0.5) * 1.0 + 0 * v, -B * R(u) * k * np.sign(np.cos(v)) * np.abs(np.cos(v)) ** 0.8, H * R(u) * k * np.abs(np.sin(v)) ** 0.9], -1)  # noqa: E731
    cols = tones(r, rich)
    n = int(r.integers(5, 9))
    o = r.integers(1, n - 1)
    bands(mk, S, n, 0, math.pi, cols, rich, 0.10, lift=lambda i: 0.05 if i == o else 0.0)
    for sx in (0, 1):
        a, q = np.meshgrid(np.linspace(0, math.pi, 30), np.linspace(0.001, 1.04, 8))
        k = R(float(sx))
        mk.grid("shell", np.stack([(L / 2 + 0.55 * np.sqrt(np.clip(1 - (q / 1.05) ** 2, 0, 1))) * (1 if sx else -1), -B * k * q * np.cos(a), H * k * q * np.abs(np.sin(a)) ** 0.9], -1), mk.vary(cols[-1], 0.04))
    dx = L * r.uniform(-0.15, 0.15)
    y = -B * float(R(np.array(dx / L + 0.5))) * 1.02
    with mk.at(facing((dx, y - 0.10, 0.05), (0, -1, 0))):
        if rich < 0.3 and r.random() < 0.6:
            hatch(mk, r)
        else:
            entrance(mk, r, rich)
    if rich < 0.3:
        gear(mk, r, (dx + 0.1, y - 0.95, 0))
    for s in (-1, 1):
        x = dx + s * L * 0.27
        if abs(x) < L * 0.42:
            v = 0.62
            u = x / L + 0.5
            p = S(np.array([u]), np.array([v]), 1.10)[0]
            with mk.at(facing(p, (0, -1, 0.35))):
                slot(mk, r, rich)
    u = np.linspace(0.18, 0.82, 26)
    P = S(u, 0 * u + 1.62, 1.09)
    fins(mk, r, P, np.tile(UP, (26, 1)), rich, 0.40)
    return mk, dict(r=(L / 2, B), h=H)


def bud(seed, rich=0.5):
    """A tall closed bud of pointed scales. In the cool of the evening the family leans them open, row by row."""
    mk = Maker(seed)
    r = mk.r
    W, H = r.uniform(1.9, 2.6), r.uniform(5.0, 7.5)
    lean, bulge = r.uniform(-0.5, 0.5), r.uniform(0.16, 0.32)
    pr = lambda z: W * np.clip(np.sin(np.pi * np.clip(bulge + (0.97 - bulge) * np.clip(z, 0, 1) ** 1.05, 0, 1)), 0, 1) ** 0.85  # noqa: E731
    cols = tones(r, rich)
    tint = np.array(pick(r, TINTS)) * (0.45 if rich > 0.8 else 1) + (0.5 if rich > 0.8 else 0)
    z, a = np.meshgrid(np.linspace(0, 0.985, 30), np.linspace(0, 2 * np.pi, 41), indexing="ij")
    mk.grid("shell", np.stack([pr(z) * 0.93 * np.cos(a) + lean * z ** 2, pr(z) * 0.93 * np.sin(a), H * z], -1), np.array(cols[0]) * 0.42)
    rows, z = int(r.integers(7, 11)), 1.02
    dz = 1.0 / rows
    op = r.integers(1, rows - 2) if r.random() < 0.7 else -1
    for j in range(rows):
        zt = 1.0 - j * dz
        q = max(float(pr(np.array(zt - dz * 0.6))), 0.35)
        n = max(5, int(2 * np.pi * q / r.uniform(0.95, 1.15)))
        for i in range(n):
            if rich < 0.3 and r.random() < 0.10:
                continue
            c = (i + 0.5 * (j % 2)) * 2 * np.pi / n + r.normal(0, 0.02)
            u, v = np.meshgrid(np.linspace(0, 1, 20), np.linspace(-1, 1, 21), indexing="ij")
            br = 1 - (0.0 if rich > 0.8 else 1.0) * u ** 5 * np.interp(v, np.linspace(-1, 1, 25), np.clip(r.normal(-0.2, 0.9, 25), 0, None) * r.choice([0.06, 0.12, 0.45], p=[0.6, 0.3, 0.1]))
            wd = np.clip(1 - np.clip((u - 0.42) / 0.58, 0, 1) ** 1.7, 0.0, 1) * np.pi / n * 1.22
            zz = np.clip(zt + dz * 0.35 - u * br * dz * 2.0 * r.uniform(0.94, 1.06), 0.0, 0.995)
            lift = 0.05 + (0.16 + (0.55 if j == op else 0.0) + (r.uniform(0, 0.25) if rich < 0.3 else 0)) * u ** 2 + 0.05 * (1 - v ** 2)
            k = pr(zz) + lift
            aa = c + wd * v
            P = np.stack([k * np.cos(aa) + lean * zz ** 2, k * np.sin(aa), H * zz], -1)
            g = np.clip(np.clip(1.1 - 1.3 * u, 0, 1) + 0.5 * (np.abs(v) < 0.10), 0, 0.85)[..., None]
            cc = mk.vary(cols[0 if r.random() < 0.7 else r.integers(len(cols))], 0.06)
            mk.grid("shell", P, (cc * (1 - g) + tint * g).reshape(-1, 3), 0.018)
    with mk.at(facing((0, -float(pr(np.array(0.12))) - 0.22, 0.05), (0, -1, 0))):
        (hatch if rich < 0.3 and r.random() < 0.4 else lambda m_, k_: entrance(m_, k_, rich))(mk, r)
    top = np.array([lean, 0, H])
    mk.tube("steel", [top - [0, 0, 0.3], top + [0, 0, 0.7]], 0.03, IRON if rich < 0.8 else BRASS, 6)
    for i in range(3):
        with mk.at(move(*(top + [0, 0, 0.15 + 0.2 * i]))):
            mk.lathe("steel", [(0.02, 0), (0.24 - 0.06 * i, 0.05), (0.02, 0.07)], IRON if rich < 0.8 else BRASS, 12)
    del z
    return mk, dict(r=(W, W), h=H)


def beetle(seed, rich=0.5):
    """A round lapped back with two wing cases it can lift, and cloth stretched between them for a porch."""
    mk = Maker(seed)
    r = mk.r
    W, D, H = r.uniform(2.6, 3.3), r.uniform(2.6, 3.2), r.uniform(2.8, 3.6)
    cols = tones(r, rich)
    S = lambda u, v, k: np.stack([W * k * np.cos(v) * np.sin(np.pi * (0.04 + 0.46 * u)) ** 0.75, D * (1.0 - 1.75 * u) * (0.9 + 0.1 * k), H * k * np.sin(v) * np.sin(np.pi * (0.04 + 0.46 * u)) ** 0.75], -1)  # noqa: E731
    bands(mk, S, int(r.integers(4, 7)), 0, math.pi, cols, rich, 0.09)
    f = S(np.full(40, 1.0), np.linspace(0, math.pi, 40), 1.0)
    c = np.array([0, f[0, 1] + 0.35, H * 0.3])
    mk.grid("shell", np.array([f, f * [0.93, 1, 0.94] + [0, 0.16, 0], c + (f - c) * 0.5 + [0, 0.25, 0], c + (f - c) * 0.001]), mk.vary(np.array(cols[0]) * 0.75))
    with mk.at(facing((0, f[0, 1] + 0.10, 0.05), (0, -1, 0))):
        (hatch if rich < 0.3 and r.random() < 0.5 else lambda m_, q: entrance(m_, q, rich, shade=False))(mk, r)
    op = r.uniform(26, 50)
    tips = []
    for s in (-1, 1):       # wing cases, hinged at the back, swung up and forward
        a, t = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 1, 22), indexing="ij")
        v = math.pi / 2 - s * (0.03 + a * 1.12)
        u = 0.18 + 0.98 * t
        P = S(np.minimum(u, 1.0), v, 1.16) + np.stack([0 * u, -np.maximum(u - 1.0, 0) * D * 1.7, 0 * u], -1)
        k = np.sqrt(np.clip(1 - np.clip((t - 0.62) / 0.38, 0, 1) ** 2, 0.0, 1))
        mid = P[8:9]
        P = mid + (P - mid) * (0.12 + 0.88 * k[..., None])
        h = P[:, 0].mean(0) * [0.4, 1, 1.0]
        m = move(*h) @ rot((1, 0, 0), -op * 0.62) @ rot((0, 1, 0), s * op * 0.75) @ move(*(-h))
        P = P @ m[:3, :3].T + m[:3, 3]
        mk.grid("shell", P if s < 0 else P[::-1], mk.vary(cols[1 if len(cols) > 1 else 0], 0.04), 0.026)
        mk.tube("shell" if rich < 0.8 else "steel", np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:]]), 0.045 if rich > 0.8 else 0.016, np.array(cols[0]) * 0.7 if rich < 0.8 else BRASS, 7)
        mk.tube("steel", [P[8, 12], S(np.array([0.8]), np.array([math.pi / 2 - s * 0.55]), 1.02)[0]], 0.05, IRON if rich < 0.8 else BRASS, 7)
        tips.append((P[8, -1], P[14, 14]))
    (a, b), (c_, d) = tips
    shade(mk, r, [a, c_, c_ * 0.35 + d * 0.65 + [0.3, -0.4, -0.5], a * 0.35 + b * 0.65 + [-0.3, -0.4, -0.5]], pick(r, CLOTHS), (np.array(pick(r, CLOTHS)), 7) if r.random() < 0.6 else None, 0.10)
    for s in (-1, 1):
        p = S(np.array([0.62]), np.array([math.pi / 2 - s * 1.25]), 1.10)[0]
        with mk.at(facing(p, (s, -0.2, 0.2))):
            slot(mk, r, rich)
    return mk, dict(r=(W, D), h=H * 1.25)


def wound(seed, rich=0.5):
    """A wound shell. Each child who grows up here builds the next chamber on, larger than the last."""
    mk = Maker(seed)
    r = mk.r
    turns = r.uniform(1.25, 1.55)
    R0 = r.uniform(2.6, 3.4)
    W = r.uniform(1.25, 1.6)
    b = 0.205
    th = lambda u: -math.pi / 2 - 0.55 + (1 - u) * -turns * 2 * np.pi  # noqa: E731
    rad = lambda u: R0 * np.exp(-b * (1 - u) * turns * 2 * np.pi)  # noqa: E731
    cz = R0 * 0.98

    def S(u, v, k=1.0):      # u from the first small chamber to the mouth, v round the tube
        u = np.asarray(u, float)
        a, q = th(np.minimum(u, 1.0)), rad(u)
        t = 0.44 * q * k
        c = q * 0.62
        rr = c + t * np.cos(v)
        ov = np.maximum(u - 1.0, 0)
        return np.stack([W * (0.35 + 0.65 * q / R0) * k * np.sin(v), rr * np.cos(a) - ov * 5.5, np.maximum(cz + rr * np.sin(a), 0.0)], -1)
    cols = tones(r, rich)
    n = int(r.integers(13, 18))
    bands(mk, S, n, 0, 2 * math.pi, cols, rich, 0.13, lap=0.5, u0=0.05, u1=1.0, m=44, chip=0.0 if rich > 0.3 else 0.12)
    v = np.linspace(0, 2 * np.pi, 60)
    P = S(np.full(60, 1.0), v, 1.12)
    c = P.mean(0)
    f = np.array([P * [1.10, 1, 1.04] + [0, -0.40, 0], P + [0, -0.16, 0], P * [0.92, 1, 0.96] + [0, 0.05, 0]])
    mk.grid("shell", f, mk.vary(cols[0], 0.03), 0.026)
    mk.tube("shell" if rich < 0.8 else "steel", f[0], 0.06 if rich > 0.8 else 0.018, np.array(cols[0]) * 0.7 if rich < 0.8 else BRASS, 8, caps=False)
    w = c + (f[2] - c) * 1.0 + [0, 0.10, 0]
    mk.grid("shell", np.array([w, c + (w - c) * 0.5 + [0, 0.25, 0], c + (w - c) * 0.001 + [0, 0.3, 0]]), mk.vary(np.array(cols[0]) * 0.8))
    with mk.at(facing((0, c[1] + 0.02, 0.05), (0, -1, 0))):
        entrance(mk, r, rich, 0.92, 1.80, shade=False)
    for u in (0.90, 0.80, 0.68):      # a slot to each grown child's room
        for s in (-1, 1):
            p = S(np.array([u]), np.array([math.pi / 2 * s]), 1.10)[0]
            if p[2] > 0.9:
                with mk.at(facing(p, (s, 0, 0.0))):
                    slot(mk, r, rich, 0.55 * float(rad(u) / R0) + 0.2, 0.15)
    u = np.linspace(0.62, 0.86, 24)
    P = S(u, 0 * u, 1.10)
    N_ = unit(P - [0, 0, cz])
    fins(mk, r, P, N_, rich, 0.42)
    return mk, dict(r=(W, R0), h=cz + R0 * 0.85)


def tower(seed, rich=0.5, H=None):
    """A tall wound spire of lapped whorls. Its open top turns to the wind and swallows it, and the cool falls through the rooms below."""
    mk = Maker(seed)
    r = mk.r
    H, R = H or r.uniform(8, 13), r.uniform(1.6, 2.3)
    lean, tw = r.uniform(-0.6, 0.6), r.choice([-1, 1]) * r.uniform(0.5, 1.2)
    p_ = r.uniform(0.75, 1.3)
    ax = lambda u: np.stack([lean * u ** 2 + 0.16 * np.sin(5 * u + seed), 0.12 * np.cos(4 * u), H * u], -1)  # noqa: E731
    rr = lambda u: R * (1.02 - 0.72 * np.clip(u, 0, 1.1) ** p_)  # noqa: E731

    def S(u, v, k=1.0):
        a = v + tw * u * 3
        uu = u + 0.022 * np.sin(v + 1)      # whorls sit aslant
        q = rr(uu) * k * (1 + 0.05 * np.cos(3 * v))
        P = ax(uu)
        return np.stack([P[..., 0] + q * np.cos(a), P[..., 1] + q * np.sin(a), P[..., 2]], -1)
    cols = tones(r, rich)
    n = int(H / r.uniform(0.85, 1.25))
    # built from the top down, so every whorl sheds onto the one below
    bands(mk, lambda u, v, k: S(1 - u, -v, k), n, 0, 2 * math.pi, cols, rich, 0.16, lap=0.4, m=48)
    t = ax(np.array([1.0]))[0]
    q = float(rr(1.0)) * 1.25
    a, s = np.meshgrid(np.linspace(-0.35, math.pi + 0.35, 26), np.linspace(0, 1, 12), indexing="ij")     # the wind scoop
    bend = s * 1.75
    P = np.stack([t[0] + q * np.cos(a) * (1 + 0.45 * s), t[1] + q * np.sin(a) * np.cos(bend * 0.8) - q * 1.5 * (1 - np.cos(bend)) + q * 0.2, t[2] - 0.3 + q * 2.3 * np.sin(bend * 0.86) + q * 0.5 * np.sin(a) * np.sin(bend)], -1)
    mk.grid("shell", P, mk.vary(cols[0], 0.03), 0.026)
    mk.tube("shell" if rich < 0.8 else "steel", P[:, -1], 0.06 if rich > 0.8 else 0.02, np.array(cols[0]) * 0.7 if rich < 0.8 else BRASS, 7)
    with mk.at(facing((0.0, -R * 1.10 - 0.02, 0.05), (0, -1, 0))):
        (hatch if rich < 0.3 and r.random() < 0.4 else lambda m_, k_: entrance(m_, k_, rich))(mk, r)
    if rich < 0.3:
        gear(mk, r, (0.1, -R * 1.1 - 0.75, 0))
    z = 0.30
    while z < 0.88:
        a = -math.pi / 2 + r.uniform(-1.3, 1.3)
        k = float(rr(z)) * 1.12
        c = ax(np.array([z]))[0]
        with mk.at(facing(c + [k * math.cos(a), k * math.sin(a), 0], (math.cos(a), math.sin(a), 0.12))):
            slot(mk, r, rich, min(0.9, k * 0.9), 0.17)
        z += r.uniform(0.10, 0.18)
    if r.random() < 0.75:          # a ledge with a cloth, half way up
        z = r.uniform(0.32, 0.5)
        c, k = ax(np.array([z]))[0], float(rr(z)) * 1.08
        a = np.linspace(-math.pi / 2 - 0.9, -math.pi / 2 + 0.9, 22)
        o = lambda q_, h: np.stack([c[0] + q_ * np.cos(a), c[1] + q_ * np.sin(a), 0 * a + c[2] + h], -1)  # noqa: E731
        mk.grid("shell", np.array([o(k, -0.45), o(k + 0.8, -0.08), o(k + 0.95, 0.10), o(k + 0.88, 0.10), o(k + 0.80, 0.0), o(k, 0.0)]), mk.vary(cols[-1], 0.04), 0.03)
        e1, e2 = o(k + 0.8, 0)[2], o(k + 0.8, 0)[-3]
        for e in (e1, e2):
            mk.tube("steel", [e, e + [0, 0, 1.75]], 0.022, IRON, 6)
        f1, f2 = o(k, 2.3)[3], o(k, 2.3)[-4]
        shade(mk, r, [f1, f2, e2 + [0, -0.1, 1.75], e1 + [0, -0.1, 1.75]], pick(r, CLOTHS), None, 0.08)
        mk.hang(e1 + [0, 0, 0.7], e2 + [0, 0, 0.7], 0.75, pick(r, CLOTHS), folds=5, wind=0.05)
    return mk, dict(r=(R, R), h=H + q * 1.6)


def limpets(seed, rich=0.5):
    """Three to six small cones holding on to each other. Cousins."""
    mk = Maker(seed)
    r = mk.r
    n, at = int(r.integers(3, 7)), []
    for i in range(n):
        R = r.uniform(1.6, 2.4) * (1 if i == 0 else r.uniform(0.55, 0.85))
        for _ in range(60):
            p = np.zeros(2) if i == 0 else np.array([r.uniform(-4.2, 4.2), r.uniform(-1.2, 2.4)])
            if all(np.linalg.norm(p - q[0]) > 0.72 * (R + q[1]) for q in at) and (i == 0 or any(np.linalg.norm(p - q[0]) < 1.02 * (R + q[1]) for q in at)):
                break
        at.append((p, R))
        H = R * r.uniform(1.15, 1.75)
        cols = tones(r, rich)
        ribs_, off = int(r.integers(14, 24)), r.normal(0, 0.16, 2) * R
        a, u = np.meshgrid(np.linspace(0, 2 * np.pi, 161), np.concatenate([[0.001], np.linspace(0.06, 1, 30)]), indexing="ij")
        rib = 1 + (0.055 * np.abs(np.cos(a * ribs_ / 2)) - 0.02) * np.minimum(u * 2, 1)
        k = R * u * rib * (1 + 0.03 * np.sin(3 * a))
        step = 0.045 * np.sin(np.clip(u, 0, 1) * 26)
        P = np.stack([p[0] + k * np.cos(a) + off[0] * (1 - u), p[1] + k * np.sin(a) + off[1] * (1 - u), H * (1 - u ** 1.35) + step * u - 0.02], -1)
        c0, c1 = np.array(cols[0]), np.array(cols[0]) * (0.93 if rich > 0.8 else 0.62)
        t = (np.sin(u * 19 + r.uniform(0, 6)) > 0.35)[..., None] * 0.8
        mk.grid("shell", P, (c0 * (1 - t) + c1 * t).reshape(-1, 3), 0.026)
        if i < 4 and p[1] < 0.8:
            with mk.at(facing((p[0], p[1] - R * 0.92, 0.05), (0, -1, 0))):
                if i == 0:
                    entrance(mk, r, rich, 0.9, 1.7)
                elif rich < 0.3:
                    hatch(mk, r, 0.55)
                else:
                    entrance(mk, r, rich, 0.75, 1.35, shade=r.random() < 0.5)
    w = max(abs(p[0]) + R for p, R in at)
    return mk, dict(r=(w, 2.4), h=at[0][1] * 1.5)


def fan(seed, rich=0.8):
    """A round low hall with a great ribbed fan at its back, to throw shade over the door from the high sun."""
    mk = Maker(seed)
    r = mk.r
    R, H = r.uniform(2.4, 3.0), r.uniform(5.2, 7.5)
    cols = tones(r, rich)
    S = lambda u, v, k: np.stack([R * k * np.cos(v) * np.sin(0.12 + 1.42 * u), R * 0.92 * k * np.sin(v) * np.sin(0.12 + 1.42 * u), R * 0.92 * k * np.cos(0.12 + 1.42 * u) + 0.12], -1)  # noqa: E731
    bands(mk, S, 5, 0, 2 * math.pi, cols, rich, 0.07, m=56)
    a, u = np.meshgrid(np.linspace(-1.25, 1.25, 150), np.linspace(0.0, 1, 40), indexing="ij")
    rib = np.abs(np.cos(a * 11))
    L_ = H * (0.93 + 0.07 * rib) * (1 - 0.10 * np.abs(a) ** 2)
    curl = 2.6 * u ** 2.6
    P = np.stack([np.sin(a) * L_ * u * 0.80, R * 0.78 + 0.9 * u - curl - 0.16 * rib * u, 0.2 + np.cos(a) * L_ * u * 0.98], -1)
    c0, c1 = np.array(cols[0]), np.array(cols[1]) * (0.97 if rich > 0.8 else 0.72)
    t = (np.sin(u * 24) > 0.5)[..., None] * 0.8
    mk.grid("shell", P, (c0 * (1 - t) + c1 * t).reshape(-1, 3), 0.030)
    mk.tube("steel" if rich > 0.8 else "shell", P[:, -1], 0.05, BRASS if rich > 0.8 else np.array(cols[0]) * 0.85, 7)
    with mk.at(facing((0, -R * 1.03 - 0.05, 0.05), (0, -1, 0))):
        entrance(mk, r, rich, 1.15, 2.05)
    for s in (-1, 1):
        a = -math.pi / 2 + s * 0.8
        with mk.at(facing((R * 1.0 * math.cos(a), R * 0.94 * math.sin(a), 1.4), (math.cos(a), math.sin(a), 0.35))):
            slot(mk, r, rich)
    return mk, dict(r=(R * 1.3, R), h=H)


def mended(seed, rich=0.0):
    """What the poor platform builds: half of somebody's broken shell, deck plate where the rest was, a duct for a chimney, cloth for a wall."""
    mk = Maker(seed)
    r = mk.r
    L, B, H = r.uniform(4.6, 6.6), r.uniform(1.8, 2.4), r.uniform(2.7, 3.6)
    sag = r.uniform(-0.25, 0.25)
    S = lambda u, v: np.stack([L * (u - 0.5), -B * np.sign(np.cos(v)) * np.abs(np.cos(v)) ** 0.7 * (1 - 0.25 * (2 * u - 1) ** 4), (H + sag * np.sin(3 * u * np.pi)) * np.abs(np.sin(v)) ** 0.8 * (1 - 0.22 * (2 * u - 1) ** 4)], -1)  # noqa: E731
    k = r.uniform(0.40, 0.62)
    f = lambda u, v, q: S(u, v) * np.stack([1 + 0 * u, q + 0 * u, q + 0 * u], -1)  # noqa: E731
    bands(mk, f, int(r.integers(3, 5)), 0, math.pi, [pick(r, POOR), pick(r, POOR), pick(r, POOR)], 0, 0.12, u0=0.0, u1=k, chip=0.35)
    mk.patches("plate", S, (k - 0.04, 1.0, 0, math.pi), [pick(r, [(0.30, 0.22, 0.15), (0.24, 0.24, 0.21), (0.36, 0.16, 0.08), (0.16, 0.22, 0.22)]) for _ in range(3)] + [pick(r, POOR)], 1.0, lift=0.03, seam="rivet", gone=0.02)
    for u in (k, 0.99, r.uniform(k + 0.1, 0.9)):
        v = np.linspace(0, math.pi, 30)
        mk.tube("steel", S(np.full(30, u), v) * [1, 1.03, 1.02], 0.05, mk.vary(IRON), 7)
    for sx in (0, 1):
        a, q = np.meshgrid(np.linspace(0, math.pi, 24), np.linspace(0.001, 1.0, 6))
        e = S(np.full_like(a, float(sx)), a)
        c = np.array([e[0, 0, 0], 0, 0.8])
        P = c + (e - c) * q[..., None]
        P[..., 0] += (0.25 * (1 - q ** 2)) * (1 if sx else -1)
        mk.grid("cloth" if r.random() < 0.5 else "plate", P, mk.vary(pick(r, CLOTHS) if r.random() < 0.5 else (0.30, 0.24, 0.17)))
    dx = L * (k - 0.5) + r.uniform(0.6, 0.9)
    with mk.at(facing((dx, -B - 0.08, 0.10), (0, -1, 0))):
        hatch(mk, r, r.uniform(0.70, 0.85))
    gear(mk, r, (dx + 0.1, -B - 0.75, 0))
    with mk.at(facing((-L * 0.24, -B * 0.96, 1.35), (0, -1, 0.15))):
        slot(mk, r, 0, 0.8, 0.22)
    p = np.array([L * 0.30, 0.3, H * 0.9])     # a length of dead duct, elbowed into the wind
    mk.tube("plate", bez([p - [0, 0, 0.4], p + [0, 0, 0.8], p + [0.1, -0.15, 1.35], p + [0.1, -0.85, 1.6]], 14), 0.26, mk.vary((0.33, 0.27, 0.20)), 14, caps=False)
    x0 = -L * 0.5 + 0.2
    a, b = np.array([x0, -B * 0.80, H * 0.72]), np.array([dx - 0.9, -B * 0.80, H * 0.76])
    c, d = np.array([dx - 0.7, -B - 1.7, 2.05]), np.array([x0 - 0.2, -B - 1.6, 1.95])
    shade(mk, r, [a, b, c, d], pick(r, CLOTHS), (np.array(pick(r, POOR)), 6), 0.10)
    for e in (c, d):
        mk.pole((e[0] + r.normal(0, 0.08), e[1], 0), e + [0, 0, 0.1], 0.04, (0.25, 0.19, 0.13), 0.02)
    return mk, dict(r=(L / 2, B), h=H)


KINDS = {}
for _n, _f in dict(lapped=lapped, bud=bud, beetle=beetle, wound=wound, tower=tower, limpets=limpets, fan=fan).items():
    KINDS[_n] = _f
    KINDS["poor_" + _n] = lambda s, f=_f: f(s, 0.0)
    KINDS["court_" + _n] = lambda s, f=_f: f(s, 1.0)
KINDS["mended"] = mended


# ---------------------------------------------------------------------------- what a street needs
def cradle(mk, r, rich, w, d, drop, tilt):
    """A home's own level floor: a deep saucer with a gutter round its lip, riding in two curved rails on stands that lean with the deck. A
    counterweight hangs under it. tilt: the deck's fall across the street, in degrees; drop: from the floor down to the deck."""
    c = tones(r, rich)
    a = np.linspace(0, 2 * np.pi, 65)
    e = lambda k, z: np.stack([w * k * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.75, d * k * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.75, 0 * a + z], -1)  # noqa: E731
    base = np.array(c[0]) * (0.95 if rich > 0.3 else 0.8)
    prof = np.array([(0.80, 0.0), (1.0, 0.0), (1.02, 0.12), (1.05, 0.12), (1.07, 0.0), (1.04, -0.14), (0.86, -0.34), (0.55, -0.55), (0.02, -0.62)])
    ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(prof[:, 0]) * w, np.diff(prof[:, 1])))])
    ln /= ln[-1]

    def Sa(u, v):
        k_, z_ = np.interp(v, ln, prof[:, 0]), np.interp(v, ln, prof[:, 1])
        return np.stack([w * k_ * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** 0.75, d * k_ * np.sign(np.sin(u)) * np.abs(np.sin(u)) ** 0.75, z_], -1)
    mk.grid("steel", np.array([e(1.02, 0.10), e(1.06, 0.10), e(1.06, -0.10), e(1.0, -0.16)]), mk.vary((0.20, 0.155, 0.115)))
    mk.patches("shell" if rich > 0.3 else "plate", lambda u, v: Sa(-u, v), (0, 2 * math.pi, 0.0, 0.93), [tuple(base * 0.9), tuple(base * 0.75), (0.34, 0.27, 0.20)], 1.0, lift=0.010, thick=0.015, seam="rivet", res=0.14)
    y = -d
    while y < d:                                       # the floor: old deck boards and plate
        k_ = r.uniform(0.16, 0.30)
        x_ = w * max(1 - (abs(y + k_ / 2) / d) ** (1 / 0.375), 0.02) ** 0.375 * 0.99
        mk.plank("plate" if r.random() < 0.35 else "wood", (-x_, y + k_ / 2, 0.01 + r.normal(0, 0.006)), (x_, y + k_ / 2, 0.01 + r.normal(0, 0.006)), k_ * 0.97, 0.03, mk.vary(pick(r, [(0.27, 0.205, 0.145), (0.22, 0.17, 0.125), (0.32, 0.26, 0.19)]), 0.15), n=3)
        y += k_
    mk.tube("steel", e(1.095, 0.03), 0.030, BRASS if rich > 0.8 else IRON, 7, caps=False)
    t = math.radians(tilt)
    for x in (-0.55 * w, 0.55 * w):
        q = np.linspace(-1.05, 1.05, 24)
        R = d * 1.05
        P = np.stack([0 * q + x, R * np.sin(q), 0.28 - R * 0.62 * np.cos(q)], -1)
        P[:, 2] = np.maximum(P[:, 2], -drop + 0.12)
        mk.tube("steel", P, 0.10, mk.vary(IRON), 9, flat=1.5)
        for s in (-1, 1):
            y = s * R * 0.62
            zz = -drop + y * math.tan(t)
            mk.plank("plate", (x - 0.35, y, zz - 0.2), (x - 0.08, y, -0.30), 0.34, 0.09, mk.vary((0.28, 0.22, 0.16)), up=(0, 1, 0), n=2)
            mk.plank("plate", (x + 0.35, y, zz - 0.2), (x + 0.08, y, -0.30), 0.34, 0.09, mk.vary((0.28, 0.22, 0.16)), up=(0, 1, 0), n=2)
            with mk.at(move(x - 0.16, y, -0.30), rot((0, 1, 0), 90)):
                mk.lathe("steel", [(0.001, 0), (0.17, 0), (0.17, 0.32), (0.001, 0.32)], BRASS if rich > 0.3 else IRON, 16)
    s = r.choice([-1, 1])
    p = np.array([s * w * 0.98, -d * 0.55, -0.10])
    ln = min(drop * 0.55, 0.9)
    for i in range(int(ln / 0.09)):       # the counterweight on its chain
        with mk.at(move(*(p - [0, 0, 0.09 * i])), rot(UP, 90 * (i % 2))):
            b = np.linspace(0, 2 * np.pi, 11)
            mk.tube("steel", np.stack([0.035 * np.cos(b), 0 * b, 0.065 * np.sin(b)], -1), 0.011, IRON, 5, caps=False)
    with mk.at(move(*(p - [0, 0, ln + 0.42]))):
        mk.lathe("steel", [(0.001, 0), (0.16, 0.05), (0.21, 0.16), (0.16, 0.30), (0.05, 0.38), (0.04, 0.44), (0.001, 0.44)], mk.vary((0.22, 0.15, 0.10)), 16)


def nomad(mk, at, yaw, h=None, step=0.12, load=None):
    """Someone in layered desert cloth: three lapped capes to the shin, a deep hood, and often something to carry."""
    r = mk.r
    h = h or r.uniform(1.52, 1.80)
    dye, bare = np.array(pick(r, CLOTHS)), np.array(pick(r, [(0.46, 0.41, 0.33), (0.30, 0.24, 0.18), (0.40, 0.33, 0.24), (0.20, 0.155, 0.12)]))      # one dye to a person, the rest is undyed and dusty
    dye = dye * 0.8 + np.array((0.30, 0.22, 0.14)) * 0.2
    col = [mk.vary(q, 0.08) for q in ([bare, dye, bare * 0.85] if r.random() < 0.5 else [dye * 0.75, bare, dye])]
    dark = (0.045, 0.032, 0.026)
    with mk.at(move(*at), rot(UP, math.degrees(yaw)), move(0, 0, 0)):
        for o in (-1, 1):
            f = np.array([o * step, o * 0.10, 0.03])
            mk.tube("cloth", [f + [0, 0, 0.04], [o * step * 0.4 + 0.04, o * 0.10, 0.27 * h], [0, o * 0.07, 0.5 * h]], [0.05, 0.075, 0.11], dark, 8)
            mk.tube("rough", [f + [-0.08, 0, 0], f + [0.05, 0, 0.02], f + [0.17, 0, -0.005]], [0.045, 0.052, 0.035], (0.12, 0.07, 0.04), 7)
        a = np.linspace(0, 2 * math.pi, 37)
        ph = r.uniform(0, 6)
        for z0, z1, r0, r1, c in ((0.09, 0.80, 0.255, 0.130, col[0]), (0.50, 0.84, 0.235, 0.115, col[1])):
            rows, C = [], []
            for t in np.linspace(0, 1, 18):
                q, w = z0 + (z1 - z0) * t, r0 + (r1 - r0) * t ** 0.75
                fold = 1 + (1 - t) * (0.13 * np.sin(a * 6 + ph + z0 * 40) + 0.06 * np.sin(a * 11 + ph))
                rows.append(np.stack([np.cos(a) * w * 0.80 * fold * h / 1.7 - 0.07 * (1 - t) ** 2, np.sin(a) * w * fold * h / 1.7, 0 * a + q * h + 0.03 * (1 - t) * np.sin(a * 3 + ph)], -1))
                C.append(np.tile(col[1] * 0.8 if 0.04 < t < 0.09 else c, (37, 1)))
            mk.grid("cloth", np.array(rows), np.array(C).reshape(-1, 3))
        for o in (-1, 1):   # arms, under the cape
            up_ = load == "jar" and o == 1
            e, w_ = ([0.03, o * 0.30, 0.92 * h], [0.02, o * 0.10, 1.06 * h]) if up_ else ([0.10, o * 0.27, 0.58 * h], [0.26, o * 0.16, 0.56 * h])
            mk.tube("cloth", bez([[0, o * 0.15, 0.79 * h], e, w_], 9), np.linspace(0.075, 0.05, 9), col[0], 9)
            with mk.at(move(*w_)):
                mk.lathe("rough", [(0.001, -0.045), (0.035, -0.02), (0.035, 0.03), (0.001, 0.05)], (0.21, 0.115, 0.065), 9)
        u, v = np.meshgrid(np.linspace(0.0, math.pi, 13), np.linspace(0, 2 * math.pi, 25), indexing="ij")
        sph = np.stack([np.cos(u), np.sin(u) * np.cos(v), np.sin(u) * np.sin(v)], -1)
        mk.grid("rough", sph * [0.095, 0.078, 0.115] + [0.015, 0, 0.925 * h], (0.20, 0.11, 0.062))
        # one long head cloth: over the brow, down round the neck and across the shoulders
        ang, t = np.meshgrid(np.linspace(0, 2 * np.pi, 33), np.linspace(0, 1, 16), indexing="ij")
        rad = np.interp(t, [0, 0.08, 0.25, 0.45, 0.62, 0.72, 0.85, 1.0], [0.004, 0.065, 0.118, 0.128, 0.112, 0.105, 0.165, 0.235])
        zz = np.interp(t, [0, 0.08, 0.25, 0.45, 0.62, 0.72, 0.85, 1.0], [1.075, 1.068, 1.025, 0.945, 0.885, 0.855, 0.825, 0.775]) * h
        front = np.clip(np.cos(ang), 0, 1) ** 3 * (t > 0.27) * (t < 0.60)
        rad = rad * (1 + 0.05 * np.sin(ang * 7 + ph) * t) + 0.012
        q = np.stack([np.cos(ang) * rad * (1.12 - 0.62 * front) - 0.03 * (t < 0.6) - 0.03 * np.sin(np.pi * t), np.sin(ang) * rad, zz], -1)
        mk.grid("cloth", q, mk.vary(col[2] if r.random() < 0.5 else bare, 0.05), 0.0)
        if load == "jar":
            mk.lathe("cloth", [(0.05, 1.065 * h), (0.10, 1.085 * h), (0.05, 1.105 * h)], col[1], 14)
            jar(mk, r, (0.0, 0.0, 1.095 * h), 0.40, (0.21, 0.095, 0.055))
        elif load == "bundle":
            with mk.at(move(-0.24, 0, 0.66 * h), rot((0, 1, 0), 8)):
                mk.lathe("cloth", [(0.001, -0.28), (0.18, -0.22), (0.22, 0.0), (0.17, 0.22), (0.001, 0.27)], pick(r, CLOTHS), 16, 0.06)


def cart(mk, r, p, yaw, tilt=(0, 0)):
    """Two wheels off something else, a shell for a tub, water jars and a cloth."""
    with mk.at(move(*p), rot(UP, yaw), rot((1, 0, 0), tilt[0]), rot((0, 1, 0), tilt[1])):
        a = np.linspace(0, 2 * np.pi, 37)
        for s in (-1, 1):
            C = lambda k, y: np.stack([k * np.cos(a), 0 * a + s * 0.62 + y, 0.48 + k * np.sin(a)], -1)  # noqa: E731, B023
            mk.grid("steel", np.array([C(0.48, -0.04), C(0.48, 0.04), C(0.41, 0.04), C(0.41, -0.04), C(0.48, -0.04)]), mk.vary(IRON))
            for t in np.linspace(0, np.pi, 6)[:-1]:
                d = np.array([math.cos(t), 0, math.sin(t)]) * 0.42
                mk.tube("steel", [np.array([0, s * 0.62, 0.48]) - d, np.array([0, s * 0.62, 0.48]) + d], 0.018, IRON, 5)
        mk.tube("steel", [(0, -0.7, 0.48), (0, 0.7, 0.48)], 0.035, IRON, 7)
        u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 2 * np.pi, 41), indexing="ij")
        k = 0.45 + 0.55 * u ** 0.6
        mk.grid("shell", np.stack([1.0 * k * np.cos(v) * (1 + 0.03 * np.cos(v * 9) * u), 0.52 * k * np.sin(v), 0.55 + 0.42 * u], -1), mk.vary(pick(r, TRADE)), 0.03)
        for s in (-1, 1):
            mk.pole((0.7, s * 0.36, 0.72), (2.1, s * 0.30, 0.55), 0.03, (0.24, 0.17, 0.11), 0.01, lash=False)
        for x, y in ((-0.55, -0.15), (-0.5, 0.2), (-0.1, 0.0), (0.25, -0.18), (0.3, 0.2), (0.62, 0.0)):
            jar(mk, r, (x, y, 0.70), r.uniform(0.45, 0.68), pick(r, [(0.27, 0.135, 0.080), (0.34, 0.225, 0.140), (0.10, 0.125, 0.130), (0.20, 0.095, 0.060)]))


def props(mk, r, w, d, drop):
    """The poor platform's floor: whatever was flat, on whatever was tall. One old rail still does its work."""
    y = -d
    while y < d:
        k = r.uniform(0.25, 0.6)
        x0, x1 = -w * r.uniform(0.85, 1.12), w * r.uniform(0.85, 1.12)
        mk.plank("plate" if r.random() < 0.55 else "wood", (x0, y + k / 2, -0.04 + r.normal(0, 0.015)), (x1, y + k / 2, -0.04 + r.normal(0, 0.015)), k * 1.03, 0.05, mk.vary(pick(r, [(0.28, 0.20, 0.13), (0.22, 0.19, 0.15), (0.32, 0.15, 0.08), (0.24, 0.17, 0.11)])), n=3)
        y += k
    for x in np.linspace(-w * 0.85, w * 0.85, 4):
        for y in (-d * 0.88, d * 0.7):
            q = r.integers(4)
            a, b = np.array([x + r.normal(0, 0.25), y + r.normal(0, 0.12), -drop - 0.5]), np.array([x, y, -0.06])
            if q == 0:
                mk.tube("plate", [a, b], 0.17, mk.vary((0.30, 0.22, 0.15)), 14)
            elif q == 1:
                z = -drop - 0.4
                while z < -0.12:
                    with mk.at(move(x + r.normal(0, 0.05), y + r.normal(0, 0.05), z)):
                        h = r.uniform(0.14, 0.3)
                        mk.lathe(pick(r, ["steel", "shell", "plate"]), [(0.001, 0), (0.26, 0), (0.27, h * 0.5), (0.25, h), (0.001, h)], mk.vary(pick(r, POOR + [IRON])), 14, 0.03)
                    z += h
            else:
                mk.pole(a, b, 0.08, (0.22, 0.16, 0.11), 0.02)


def scrap(mk, r, p, n=9, k=1.0):
    """What was thrown away elsewhere and kept here: broken lips of shell, a gear, a length of duct, plate, a dented drum."""
    for _ in range(n):
        q = np.asarray(p, float) + [r.normal(0, 0.55) * k, r.normal(0, 0.8) * k, 0.05 + abs(r.normal(0, 0.16)) * k]
        s = r.uniform(0.3, 0.8) * k
        with mk.at(move(*q), rot(r.normal(0, 1, 3), r.uniform(0, 180))):
            t = r.integers(5)
            if t <= 1:
                u, v = np.meshgrid(np.linspace(0, 1.1, 8), np.linspace(-0.8, 0.8, 9), indexing="ij")
                e = 1 + 0.15 * np.sin(v * 9 + r.uniform(0, 6)) * (u > 1)
                mk.grid("shell", np.stack([s * np.sin(u) * np.cos(v) * e, s * np.sin(u) * np.sin(v) * e, s * np.cos(u)], -1), mk.vary(pick(r, POOR)), 0.03)
            elif t == 2:
                gear(mk, r, (0, 0, 0), s * 0.6, 0.09)
            elif t == 3:
                mk.tube("plate", bez([(-s, 0, 0), (0, 0.1 * s, 0.05), (s * 0.7, 0, 0.4 * s)], 9), 0.12 * k, mk.vary((0.30, 0.21, 0.14)), 12, caps=False)
            else:
                mk.grid("plate", np.array([[(-s, -s * 0.5, 0), (0, -s * 0.5, 0.08), (s, -s * 0.4, 0)], [(-s, s * 0.5, 0.05), (0, s * 0.6, 0.02), (s * 0.8, s * 0.5, 0.1)]]), mk.vary(pick(r, [(0.32, 0.15, 0.08), (0.24, 0.23, 0.20), (0.14, 0.20, 0.20)])), 0.025)


def shade(mk, r, c, col, stripes=None, sag=0.05, wind=(0.0, 0.0, 0.0), ties=2):
    """A cloth tied up by its corners and a few points along the edges, and left to hang: simulated, then hemmed, frayed and patched."""
    import dressed as DR
    c = np.asarray(c, float)
    a, b = np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[3] - c[0])
    n, m = int(np.clip(a / 0.11, 14, 60)), int(np.clip(b / 0.11, 14, 60))
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    P = c[0] * ((1 - u) * (1 - v))[..., None] + c[1] * (u * (1 - v))[..., None] + c[2] * (u * v)[..., None] + c[3] * ((1 - u) * v)[..., None]
    pin = np.zeros((n, m))
    for i in (0, -1):
        for j in (0, -1):
            pin[i, j] = 1
    for q in range(1, ties):
        pin[(n - 1) * q // ties, 0] = pin[(n - 1) * q // ties, -1] = 1
    i = np.arange(n * m).reshape(n, m)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    q, _ = DR.drape(P.reshape(-1, 3), f, pin.ravel(), c - [0, 0, 60], np.array([[0, 1, 2, 3]]), grow=sag, frames=45, wind=wind, stiff=0.7, more=0)
    q = q.reshape(n, m, 3)
    C = np.tile(mk.vary(col, 0.05), (n, m, 1))
    if stripes is not None:
        C[(np.floor(v * stripes[1] + 0.02 * np.sin(u * 30)) % 2) > 0] = stripes[0]
    fade = 1 + 0.5 * np.clip(q[..., 2] - np.median(q[..., 2]), -0.2, 0.4)[..., None]
    mk.grid("cloth", q, (C * fade).reshape(-1, 3))
    for _ in range(r.integers(1, 4)):                 # patches
        x, y, k = r.integers(2, n - 7), r.integers(2, m - 7), r.integers(3, 6)
        g = q[x:x + k + 1, y:y + k + 1]
        mk.grid("cloth", g + [0, 0, 0.012], mk.vary(pick(r, CLOTHS), 0.1))
    for e, inn, cc in ((q[0], q[1], C[0]), (q[-1], q[-2], C[-1]), (q[:, 0], q[:, 1], C[:, 0]), (q[:, -1], q[:, -2], C[:, -1])):
        out = unit(e - inn)
        for j in range(len(e) - 1):                   # threads and tatters along the hem
            for _ in range(5):
                t = r.random()
                p = e[j] * (1 - t) + e[j + 1] * t
                ln = r.exponential(0.05) + 0.02
                mk.tube("rope", [p, p + out[j] * ln * 0.6 - UP * ln * 0.4, p + out[j] * ln * 0.8 - UP * ln * 1.2 + r.normal(0, 0.012, 3)], [0.0028, 0.0022, 0.0010], cc[j] * 0.9, 3, caps=False)
        for j in range(0, len(e) - 2):
            if r.random() < 0.16:
                w = r.uniform(0.08, 0.30)
                mk.grid("cloth", np.array([e[j:j + 3], e[j:j + 3] + out[j:j + 3] * w * 0.5 - UP * w * 0.4, (e[j:j + 3] * [[0.7], [1], [1]] + e[j + 1] * [[0.3], [0], [0]]) + out[j:j + 3] * w * 0.6 - UP * w]), cc[j])
    for i_, j_ in np.argwhere(pin > 0):               # a gathered eye of rope at every tie
        mk.lash(np.array([q[i_, j_] + [0, 0, 0.06], q[i_, j_], q[i_, j_] - [0, 0, 0.06]]), np.array([0.02, 0.025, 0.02]), 0.5, turns=3)
    return q

"""Homes on Jaladhi, made from what the sea gives back: boats turned over for roofs, a bow stood on end, ship's boilers, a wheelhouse, an
engine's great ring, a diving bell in a net, ribs under sailcloth, and timber that was never straight.

From the scripts: tin roofs, stilts, ladders and a painted door (C1 352, 425); repairs that show, sealant scars and somebody's door for a patch
(character look, C2 1626); painted eyes so the boat can find its way home (C1 1342); divers' marks scratched on what they bring up (C1 199);
fish lanterns for the festival. Reference: chapters-01-02/Refs/04-Neelas-House-Exterior-From-Water.jpg.

Each home stands on z = 0, faces -y, and comes back as (Maker, info) with info: r (half width, half depth), h (height), pipe (chimney top).
"""
import math

import numpy as np

from homes_make import UP, Maker, bez, move, rot, size, unit

HULLS = [(0.42, 0.40, 0.36), (0.30, 0.29, 0.28), (0.36, 0.17, 0.11), (0.20, 0.27, 0.29), (0.48, 0.44, 0.37), (0.17, 0.16, 0.18), (0.44, 0.27, 0.16)]
PAINTS = [(0.50, 0.075, 0.045), (0.045, 0.16, 0.34), (0.06, 0.26, 0.25), (0.50, 0.30, 0.08), (0.50, 0.47, 0.39), (0.12, 0.22, 0.10), (0.36, 0.13, 0.20), (0.055, 0.075, 0.16)]
TINS = [(0.24, 0.30, 0.29), (0.13, 0.30, 0.29), (0.33, 0.31, 0.28), (0.30, 0.14, 0.09), (0.40, 0.37, 0.31), (0.12, 0.18, 0.26)]
WOODS = [(0.17, 0.130, 0.095), (0.235, 0.200, 0.155), (0.125, 0.096, 0.072), (0.27, 0.245, 0.200)]
CLOTHS = [(0.60, 0.17, 0.08), (0.66, 0.36, 0.11), (0.10, 0.16, 0.30), (0.58, 0.52, 0.42), (0.13, 0.28, 0.27), (0.42, 0.10, 0.12), (0.62, 0.47, 0.25)]
BONE = (0.52, 0.485, 0.41)
LAMP = (1.0, 0.50, 0.16)


def pick(r, a):
    return a[r.integers(len(a))]


def facing(p, n, up=UP):
    """A frame to draw in on a wall: x to the right, y up, z out of the wall."""
    z = unit(n)
    x = unit(np.cross(up, z))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, p
    return m


def ring(w, h, c, n=9):
    """A rounded rectangle, w by h with corner radius c, standing on y = 0."""
    c = min(c, w / 2 - 1e-3, h / 2 - 1e-3)
    q = []
    for cx, cy, a in ((w / 2 - c, h - c, 0), (-w / 2 + c, h - c, 90), (-w / 2 + c, c, 180), (w / 2 - c, c, 270)):
        t = np.radians(np.linspace(a, a + 90, n))
        q.append(np.stack([cx + c * np.cos(t), cy + c * np.sin(t), 0 * t], -1))
    q = np.concatenate(q)
    return np.concatenate([q, q[:1]])


def plate(mk, kind, P, col, z=0.0, dome=0.0):
    """Fill a closed outline."""
    c = P[:-1].mean(0)
    rows = [c + (P - c) * k + np.array([0, 0, z + dome * (1 - k * k)]) for k in (1.0, 0.96, 0.7, 0.35, 0.001)]
    mk.grid(kind, np.array(rows)[::-1], col)


def door(mk, r, w=0.86, h=1.86, col=None, depth=0.34, corner=0.3, ajar=False, marks=True):
    """A ship's door: a cast frame on a short neck, a painted plank or plate leaf, worn where hands go."""
    P = ring(w + 0.16, h + 0.14, corner + 0.07)
    P[:, 1] -= 0.07
    mk.grid("plate", np.array([P - [0, 0, depth], P]), pick(r, HULLS))
    mk.tube("steel", P, 0.065, mk.vary(BONE), 9, caps=False)
    mk.tube("steel", ring(w + 0.02, h, corner) - [0, 0, 0.02], 0.03, mk.vary(BONE), 7, caps=False)
    col = pick(r, PAINTS) if col is None else col
    if ajar:
        plate(mk, "dark", ring(w, h, corner), (0, 0, 0), -depth * 0.8)
        plate(mk, "glow", ring(w * 0.9, h * 0.9, corner), np.array(LAMP) * 0.35, -depth * 0.78)
        mk.push(move(-w / 2, 0, 0), rot((0, 1, 0), -r.uniform(50, 80)), move(w / 2, 0, 0))
    n = 5
    for i in range(n):  # leaf, board by board
        x0, x1 = -w / 2 + w * i / n + 0.004, -w / 2 + w * (i + 1) / n - 0.004
        xs = np.linspace(x0, x1, 3)
        top = np.array([min(h, h - corner + math.sqrt(max(corner ** 2 - max(0, abs(x) - w / 2 + corner) ** 2, 0))) for x in xs])
        bot = h - top
        ys = np.linspace(0, 1, 9)[:, None]
        X = np.broadcast_to(xs, (9, 3))
        mk.grid("paint", np.stack([X, bot + (top - bot) * ys, np.full((9, 3), 0.004 * r.normal() - 0.03)], -1), mk.vary(col, 0.07), 0.03)
    for y in (0.3, h - 0.42):
        mk.grid("steel", np.array([[(-w * 0.44, y, -0.015), (w * 0.30, y, -0.015)], [(-w * 0.44, y + 0.07, -0.015), (w * 0.28, y + 0.07, -0.015)]]), (0.13, 0.10, 0.08), 0.012, False)
    mk.tube("steel", bez([(w * 0.34, h * 0.42, 0.0), (w * 0.35, h * 0.45, 0.06), (w * 0.35, h * 0.55, 0.06), (w * 0.34, h * 0.58, 0.0)], 9), 0.018, (0.36, 0.20, 0.09), 6)
    if marks and r.random() < 0.7:  # the family's diving mark, scratched and rubbed with chalk
        k = r.integers(3)
        t = np.linspace(0, 1, 14)
        L_ = [np.stack([-0.16 + 0.32 * t, 0.05 * np.sin(t * 12.5)], -1)] if k == 0 else [bez([(0.06, 0.12), (0.06, -0.06), (-0.04, -0.12), (-0.10, -0.02)], 14)] if k == 1 else [np.array([(-0.14 + o, -0.07), (-0.02 + o, 0.07)]) for o in (0, 0.16)] + [np.array([(-0.14 + o, 0.07), (-0.02 + o, -0.07)]) for o in (0, 0.16)]
        for q in L_:
            q = np.column_stack([q[:, 0], q[:, 1] + h * 0.74, np.full(len(q), -0.018)])
            mk.tube("rough", q, 0.009, (0.75, 0.72, 0.64), 4)
    if ajar:
        mk.pop()


def window(mk, r, w=0.42, h=0.42, corner=0.21, lit=None, depth=0.14, frame=None):
    P = ring(w, h, corner)
    P[:, 1] -= h / 2
    mk.grid("plate", np.array([P * [1.18, 1.18, 1] - [0, 0, depth], P * [1.12, 1.12, 1]]), pick(r, HULLS))
    mk.tube("steel", P * [1.10, 1.10, 1], 0.035, mk.vary(frame or BONE), 8, caps=False)
    lit = r.random() < 0.6 if lit is None else lit
    plate(mk, "glow" if lit else "glass", P, mk.vary(np.array(LAMP) * r.uniform(0.35, 0.9), 0.05), -0.03, 0.03)
    if r.random() < 0.6:
        for a in ((0, -h / 2, 0), (0, h / 2, 0)), ((-w / 2, 0, 0), (w / 2, 0, 0)):
            mk.tube("steel", np.array(a, float), 0.013, (0.25, 0.22, 0.18), 5)


def tin(mk, r, surf, nu, nv, cols=None, over=0.10, tufts=True):
    """A roof of odd tin sheets on surf(u, v), u along the ridge, v down the slope: ribbed, lapped, corners lifting."""
    cols = cols or [pick(r, TINS), pick(r, TINS), pick(r, TINS)]
    us = np.linspace(0, 1, nu + 1) + np.concatenate([[0], r.normal(0, 0.16 / nu, nu - 1), [0]])
    for i in range(nu):
        vs = np.linspace(0, 1, nv + 1) + np.concatenate([[0], r.normal(0, 0.2 / nv, nv - 1), [r.normal(0, 0.05)]])
        for j in range(nv - 1, -1, -1):
            a, b = us[i] - 0.05 / nu, us[i + 1] + 0.08 / nu
            c, d = vs[j] - over / nv, vs[j + 1] + over / nv
            e = surf(np.array([a, b, a]), np.array([c, c, d]))
            wide = np.linalg.norm(e[1] - e[0])
            m = max(9, int(wide / 0.021))
            s, t = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, 8), indexing="ij")
            sk = r.normal(0, 0.03, 2)
            P = surf(a + (b - a) * (s + sk[0] * (t - 0.5)), c + (d - c) * (t + sk[1] * (s - 0.5)))
            N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
            N *= np.sign(N[..., 2:].mean() + 1e-9)
            edge = np.maximum(np.abs(2 * s - 1), np.abs(2 * t - 1)) ** 8
            up = 0.016 * np.sin(s * wide * 2 * np.pi / 0.13) + 0.012 + 0.014 * ((i % 2) + 0.7 * (nv - 1 - j)) + edge * r.uniform(-0.02, 0.09) * (t > 0.5) * (s > 0.5) * (r.random() < 0.5)
            mk.grid("tin", P + N * up[..., None], mk.vary(pick(r, cols), 0.13), 0.004)
    if tufts:  # stones, a tyre of rope and a spar to hold it down
        for _ in range(r.integers(1, 4)):
            q = surf(np.array([r.uniform(0.1, 0.9)]), np.array([r.uniform(0.15, 0.85)]))[0]
            mk.push(move(*q), rot((1, 0, 0), r.uniform(0, 90)))
            a = np.linspace(0, 2 * np.pi, 9)
            z = np.linspace(-1, 1, 6)
            k = r.uniform(0.07, 0.13)
            mk.grid("rough", np.array([np.stack([k * math.sqrt(max(1 - q_ * q_, 1e-4)) * np.cos(a) * 1.3, k * math.sqrt(max(1 - q_ * q_, 1e-4)) * np.sin(a), 0 * a + 0.08 + k * q_], -1) for q_ in z]), (0.20, 0.19, 0.17))
            mk.pop()


def pipe(mk, r, p, h=1.3, k=0.075):
    """A stove pipe with an elbow and a tin hat."""
    p = np.asarray(p, float)
    a = p + [0, 0, -0.3]
    b = p + [r.normal(0, 0.12), r.normal(0, 0.12), h]
    mk.tube("tin", bez([a, p + [0, 0, h * 0.4], b], 9), k, mk.vary((0.10, 0.085, 0.075)), 10)
    with mk.at(move(*(b + [0, 0, 0.12]))):
        mk.lathe("tin", [(k * 2.4, -0.05), (0.001, 0.10)], (0.17, 0.10, 0.07), 12)
        for o in (0, 2.1, 4.2):
            mk.tube("steel", [(k * math.cos(o), k * math.sin(o), -0.16), (k * 1.8 * math.cos(o), k * 1.8 * math.sin(o), -0.02)], 0.007, (0.1, 0.08, 0.07), 4)
    return b


def strakes(mk, r, H, u0, u1, cols, n=7, m=30, gone=0.04):
    """Lapped planking over a hull surface H(u, s), s from gunwale to gunwale."""
    e = np.linspace(-1, 1, 2 * n + 1)
    for i in range(2 * n):
        joints = np.unique(np.concatenate([[u0], np.sort(r.uniform(u0 + 0.12, u1 - 0.12, r.integers(1, 3))), [u1]]))
        for a, b in zip(joints[:-1], joints[1:]):
            q = r.random()
            if q < gone:
                continue
            s0, s1 = (e[i], e[i + 1] + 0.02) if e[i] < -1e-6 else (e[i + 1], e[i] - 0.02)
            u, s = np.meshgrid(np.linspace(a + 0.002, b - 0.002, max(5, int(m * (b - a) / (u1 - u0)))), np.linspace(s0, s1, 4), indexing="ij")
            P = H(u, s)
            N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
            c = H(np.full_like(u, (u0 + u1) / 2), 0 * s) - UP * 1.0
            N *= np.sign((N * (P - c)).sum(-1).mean())
            up = 0.045 * (1 - np.linspace(0, 1, 4))[None, :] + r.normal(0, 0.006)
            mk.grid("tin" if q < 0.10 else "paint" if q < 0.9 else "wood", P + N * up[..., None], mk.vary(pick(r, cols) if q > 0.10 else pick(r, TINS), 0.10), 0.028)


def eye(mk, H, u, s, k=0.36, out=0.06, flip=1):
    """The eye on a bow, so the boat can find its way home."""
    a, t = np.meshgrid(np.linspace(0, 2 * np.pi, 33), np.linspace(0, 1, 6), indexing="ij")
    du = 0.02
    p = H(np.array([u, u + du, u]), np.array([s, s, s + du]))
    x, y = unit(p[1] - p[0]) * flip, unit(p[2] - p[0]) * np.sign((p[2] - p[0])[2] or 1)
    n = unit(np.cross(p[1] - p[0], p[2] - p[0]))
    n *= np.sign((n * (p[0] - H(np.array([0.5]), np.array([0.0]))[0] + UP * 1.2)).sum())
    for rx, ry, col, o in ((1.18, 0.62, (0.03, 0.028, 0.03), 0.0), (1.0, 0.46, (0.72, 0.68, 0.56), 0.006), (0.36, 0.36, (0.03, 0.028, 0.03), 0.012), (0.10, 0.10, (0.7, 0.66, 0.55), 0.018)):
        sx, sy = np.cos(a) * t * rx, np.sin(a) * t * ry * (np.abs(np.sin(a)) ** 0.5 if rx > 0.5 else 1)
        mk.grid("paint", p[0] + (x * sx[..., None] + y * sy[..., None]) * k + n * (out + o), col)


def boards(mk, r, x0, x1, top, bot, at, cols, w=0.17, t=0.03, kind="paint", skip=0.03):
    """Upright boards between bot(x) and top(x), each a little off, at(x, z) giving the place on the wall."""
    x = x0
    while x < x1 - 0.03:
        k = min(w * r.uniform(0.7, 1.35), x1 - x)
        c = x + k / 2
        if r.random() > skip:
            z0, z1 = bot(c) + r.normal(0, 0.03), top(c) + r.normal(0, 0.05)
            if z1 - z0 > 0.1:
                zs = np.linspace(z0, z1, 6)
                P = np.array([at(c, z) for z in zs])
                d = unit(np.array(at(c + 0.05, zs[2])) - np.array(at(c - 0.05, zs[2])))
                n = unit(np.cross(d, UP))
                P = np.stack([P - d * k * 0.485, P + d * k * 0.485], 1) + n * (0.012 * r.normal())
                mk.grid(kind if r.random() < 0.8 else "wood", P, mk.vary(pick(r, cols), 0.12), t, smooth=False)
        x += k


# ---------------------------------------------------------------------------- the homes
def barrel(seed, L=None, R=None, col=None, awn=True):
    """A length of some drowned ship's hull, shut at both ends with whatever fitted. Neela's is one of these."""
    mk = Maker(seed)
    r = mk.r
    L, R = L or r.uniform(4.6, 6.6), R or r.uniform(1.45, 1.95)
    zc = R * 0.62
    cols = [pick(r, HULLS) for _ in range(4)]
    k = r.uniform(0.10, 0.26)
    rad = lambda u: R * (1 - k * np.abs(2 * u - 1) ** 3.2) * (1 + 0.02 * np.sin(9 * u + seed))  # noqa: E731
    S = lambda u, v: np.stack([L * (u - 0.5), -rad(u) * np.cos(v) * 1.02, zc + rad(u) * np.sin(v)], -1)  # noqa: E731
    mk.patches("plate", S, (0, 1, -0.65, math.pi + 0.65), cols, 1.15, seam="stitch" if r.random() < 0.6 else "rivet")
    for sx in (0, 1):  # the ends, bulged
        E_ = lambda u, v, sx=sx: np.stack([(L / 2 + 0.42 * R * np.sqrt(np.clip(1 - u ** 2, 0, 1))) * (1 if sx else -1), -rad(sx) * u * np.cos(v) * (1 if sx else -1), zc + rad(sx) * u * np.sin(v)], -1)  # noqa: E731
        mk.patches("plate", E_, (0.02, 1.0, -0.7, math.pi + 0.7), cols, 1.0, seam="rivet")
        if r.random() < 0.8:
            q = E_(np.array([0.45]), np.array([math.pi * r.uniform(0.35, 0.65)]))[0]
            with mk.at(facing(q, [1 if sx else -1, 0, 0.35])):
                window(mk, r)
    for u in np.linspace(0.03, 0.97, r.integers(3, 6)):  # its ribs, on the outside now
        v = np.linspace(-0.7, math.pi + 0.7, 40)
        q = S(np.full(40, u), v)
        q = q + unit(q - [L * (u - 0.5), 0, zc]) * 0.05
        mk.tube("steel", q, r.uniform(0.05, 0.085), mk.vary(BONE), 8)
    dx = L * r.uniform(-0.16, 0.16)
    with mk.at(facing((dx, -R * 1.02 - 0.10, 0.10), (0, -1, 0))):
        door(mk, r, col=col, ajar=r.random() < 0.25)
    for s in (-1, 1):
        if abs(dx + s * 1.25) < L / 2 - 0.5:
            with mk.at(facing((dx + s * r.uniform(1.1, 1.35), -R * 1.0, zc + r.uniform(0.0, 0.3)), (0, -1, 0.15))):
                window(mk, r, *((0.40, 0.40, 0.2) if r.random() < 0.5 else (0.34, 0.5, 0.14)))
    if awn:  # a tin roof on crooked posts, sagging off the top of it
        y1, dz, b = R + r.uniform(1.0, 1.6), r.uniform(0.25, 0.6), r.uniform(-0.25, 0.25)
        x0, x1 = -L / 2 - r.uniform(-0.6, 0.5), L / 2 - r.uniform(-0.3, 1.2)
        T = lambda u, v: np.stack([x0 + (x1 - x0) * u, 0.5 - (0.5 + y1) * v, zc + R + 0.16 - dz * v - 0.28 * v * v + b * (u - 0.5) - 0.16 * np.sin(np.pi * u) * v + 0.05 * np.sin(7 * u + 3 * v)], -1)  # noqa: E731
        tin(mk, r, T, max(4, int((x1 - x0) / 0.85)), 2)
        for u in (0.05, r.uniform(0.4, 0.6), 0.95):
            q = T(np.array([u]), np.array([0.93]))[0]
            mk.pole((q[0] + r.normal(0, 0.12), q[1] + 0.05, 0.0), q + [0, 0, 0.0], 0.085, pick(r, WOODS), 0.015)
        a, c = T(np.array([0.03]), np.array([0.93]))[0], T(np.array([0.97]), np.array([0.93]))[0]
        mk.pole(a, c, 0.055, pick(r, WOODS), 0.015, lash=False)
    p = pipe(mk, r, (L * r.uniform(-0.35, 0.35), 0.35 * R, zc + R * 0.95))
    return mk, dict(r=(L / 2 + 0.4, R), h=zc + R, pipe=p)


def hull_fn(L, B, D, sheer, z0, full=2.4, bow=1.0):
    """A boat upside down: u from stern to bow, s from one gunwale over the keel to the other."""
    def H(u, s):
        u, s = np.asarray(u, float), np.asarray(s, float)
        t = 2 * u - 1
        w = np.clip(1 - np.abs(t) ** np.where(t > 0, full * 0.85, full * 1.7), 1e-4, 1) ** np.where(t > 0, 0.85, 0.5)
        a = s * math.pi / 2
        y = B * w * np.sign(s) * np.abs(np.sin(a)) ** 0.85
        z = z0 + D * (0.35 + 0.65 * w ** 0.5) * np.maximum(np.cos(a), 0) ** 0.62 - sheer * np.abs(t) ** 2.4 * np.where(t > 0, 1.0, 0.45)
        return np.stack([L * (u - 0.5) + bow * 0.4 * np.clip(t, 0, 1) ** 4 * (1 - np.cos(a)), y, z], -1)
    return H


def upturned(seed, L=None, lift=None, paint=None):
    """A boat turned over for a roof, on rounded walls of patch and plank. Its eye still looks out to sea."""
    mk = Maker(seed)
    r = mk.r
    L = L or r.uniform(6.0, 9.0)
    B, D, z0 = L * r.uniform(0.21, 0.26), L * r.uniform(0.16, 0.21), lift or r.uniform(1.75, 2.15)
    H = hull_fn(L, B, D, r.uniform(0.35, 0.75), z0)
    main = pick(r, PAINTS) if paint is None else paint
    cols = [main, main, main, tuple(0.7 * np.array(main)), pick(r, PAINTS)]
    strakes(mk, r, H, 0.0, 1.0, cols, 7)
    u = np.linspace(0.0, 1.0, 34)
    K = H(u, 0 * u)
    mk.tube("wood", K + [0, 0, 0.05], 0.075, pick(r, WOODS), 8, flat=1.5)
    for s in (-1, 1):
        mk.tube("wood", H(u, 0 * u + s) - [0, 0, 0.03], 0.055, mk.vary(pick(r, PAINTS)), 8)
        eye(mk, H, 0.80, s * 0.50, L * 0.042, 0.075, 1)
    a0, b0 = L * 0.33, B * 0.80   # the room under it, round at the ends
    S = lambda u, v: np.stack([a0 * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** 0.6 * (1 + 0.05 * v), b0 * np.sign(np.sin(u)) * np.abs(np.sin(u)) ** 0.6 * (1 + 0.10 * v), (z0 + 0.25) * v], -1)  # noqa: E731
    if r.random() < 0.55:
        mk.patches("plate", S, (0, 2 * math.pi, 0, 1), [pick(r, HULLS) for _ in range(4)], 1.1, seam="rivet")
    else:
        cols = [pick(r, WOODS), pick(r, WOODS), pick(r, PAINTS)]
        P = S(np.linspace(0, 2 * np.pi, 400), np.full(400, 0.5))
        ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        th = lambda x: np.interp(x, ln, np.linspace(0, 2 * np.pi, 400))  # noqa: E731
        boards(mk, r, 0, ln[-1], lambda x: z0 + 0.25, lambda x: 0.0, lambda x, z: S(np.array(th(x)), np.array(z / (z0 + 0.25))), cols)
    dx = r.uniform(-0.2, 0.2) * a0
    with mk.at(facing((dx, -b0 * 1.06 - 0.10, 0.06), (0, -1, 0))):
        door(mk, r, h=min(1.8, z0 - 0.12), corner=r.choice([0.12, 0.3, 0.42]), ajar=r.random() < 0.3)
    for s in (-1, 1):
        with mk.at(facing((dx + s * a0 * 0.62, -b0 * 1.03, 1.15), (0.25 * s, -1, 0))):
            window(mk, r, 0.5, 0.42, r.choice([0.1, 0.2]))
    for x, y in ((-0.42, -1), (0.40, -1), (-0.42, 1), (0.40, 1)):
        q = H(np.array([0.5 + x * 0.9]), np.array([y * 1.0]))[0]
        mk.pole((q[0] * 1.02, q[1] * 0.95, 0), q - [0, 0, 0.05], 0.08, pick(r, WOODS), 0.015)
    p = pipe(mk, r, H(np.array([0.36]), np.array([0.3]))[0], 1.1)
    return mk, dict(r=(L / 2, B), h=z0 + D, pipe=p)


def bowtower(seed, L=None):
    """The front half of a boat stood on end: a tall narrow house with a pointed head, planked across where its deck was."""
    mk = Maker(seed)
    r = mk.r
    L = L or r.uniform(6.2, 9.0)
    W, D = r.uniform(1.5, 1.9), r.uniform(1.5, 2.0)
    lean = r.uniform(-0.05, 0.05)
    half = lambda t: W * np.clip(1 - np.clip(t, 0, 1) ** 2.3, 1e-4, 1) ** 0.8 * (1 - 0.10 * (1 - t) ** 3)  # noqa: E731

    def H(u, s):   # u up, s from one gunwale round the keel to the other
        u, s = np.asarray(u, float), np.asarray(s, float)
        w = half(u)
        a = s * math.pi / 2
        return np.stack([w * np.sign(s) * np.abs(np.sin(a)) ** 0.9 + lean * L * u ** 1.5, D * (0.45 + 0.55 * w / W) * np.maximum(np.cos(a), 0) ** 0.75 - 0.5 * u ** 3, L * u + 0.10 * np.cos(a) * u], -1)
    main = pick(r, PAINTS)
    strakes(mk, r, H, 0.0, 0.985, [main, main, tuple(0.75 * np.array(main)), pick(r, PAINTS)], 6, gone=0.02)
    u = np.linspace(0, 1, 30)
    mk.tube("wood", H(u, 0 * u) + [0, 0.05, 0], 0.08, pick(r, WOODS), 8)
    for s in (-1, 1):
        mk.tube("wood", H(u, 0 * u + s) - [0, 0.03, 0], 0.06, mk.vary(pick(r, PAINTS)), 8)
        eye(mk, H, 0.70, s * 0.55, 0.30, 0.08, 1)
    xs, zs = lambda z: lean * L * (max(z, 0) / L) ** 1.5, lambda x: 0.0  # noqa: E731
    top = lambda x: L * np.interp(-abs(x), np.maximum.accumulate(-half(np.linspace(0, 1, 200)) + np.linspace(0, 1e-6, 200)), np.linspace(0, 1, 200)) - 0.05  # noqa: E731
    boards(mk, r, -W * 0.97, W * 0.97, top, zs, lambda x, z: np.array([x + xs(z) * 1.0, -0.06 - 0.5 * (max(z, 0) / L) ** 3 - 0.10 * math.cos(x / W * 1.5), z]), [pick(r, WOODS), pick(r, WOODS), pick(r, PAINTS)], 0.20)
    mk.grid('dark', H(np.linspace(0, 0.98, 20)[:, None] * np.ones(5), np.ones((20, 1)) * np.linspace(-1, 1, 5)) * [0.93, 0, 1] + [0, 0.05, 0], (0, 0, 0))
    with mk.at(facing((r.uniform(-0.2, 0.2), -0.30, 0.05), (0, -1, 0))):
        door(mk, r, corner=0.4)
    z = 2.7
    while z < L * 0.80:
        with mk.at(facing((xs(z) + r.uniform(-0.25, 0.25) * half(z / L), -0.30 - 0.5 * (z / L) ** 3, z), (0, -1, 0))):
            window(mk, r, *(((0.46, 0.46, 0.23), (0.42, 0.62, 0.2))[r.integers(2)]))
        z += r.uniform(1.3, 1.9)
    zb = 2.45   # a crooked balcony at the first floor
    if r.random() < 0.75 and L > 6.5:
        w = half(zb / L) * 0.9
        balcony(mk, r, -w, w, -0.2, zb, r.uniform(0.8, 1.1))
    p = pipe(mk, r, H(np.array([0.62]), np.array([0.45 * r.choice([-1, 1])]))[0], 0.9)
    return mk, dict(r=(W, D), h=L, pipe=p)


def balcony(mk, r, x0, x1, y, z, d):
    k = r.normal(0, 0.05)
    n = int((x1 - x0) / 0.17)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        mk.plank("wood", (x, y + 0.1, z + k * x), (x + r.normal(0, 0.02), y - d - r.uniform(0, 0.16), z + k * x - 0.05), 0.155, 0.035, mk.vary(pick(r, WOODS)))
    q = [np.array([x, y - d * 0.93, z + k * x]) for x in (x0 + 0.08, (x0 + x1) / 2 + r.normal(0, 0.1), x1 - 0.08)]
    for a in q:
        mk.pole(a - [0, 0, 0.12], a + [r.normal(0, 0.05), -0.04, r.uniform(0.85, 1.05)], 0.035, pick(r, WOODS), 0.02, lash=False, n=7)
    for h in (0.45, 0.85):
        for a, b in zip(q[:-1], q[1:]):
            mk.rope(a + [0, -0.02, h], b + [0, -0.02, h], 0.07, 0.016)
    for a in (q[0], q[-1]):
        mk.pole((a[0], y + 0.05, z - 0.95), a - [0, 0, 0.06], 0.045, pick(r, WOODS), 0.02, lash=False)
    if r.random() < 0.8:
        mk.hang(q[0] + [0.1, -0.05, 0.85], q[1] + [-0.05, -0.05, 0.85], r.uniform(0.6, 0.95), pick(r, CLOTHS), folds=3)


def wheelhouse(seed):
    """A ship's bridge, cut off and set down: round-fronted, windows leaning out over the water, a funnel for a chimney."""
    mk = Maker(seed)
    r = mk.r
    W, D, H = r.uniform(2.0, 2.7), r.uniform(1.7, 2.3), r.uniform(2.35, 2.7)
    out = r.uniform(0.10, 0.22)
    p_ = r.uniform(2.2, 3.0)

    def S(u, v):   # round the plan, bluff bow to the front; v up
        a = np.asarray(u, float)
        c, s = np.cos(a), np.sin(a)
        k = 1 + out * np.clip(np.asarray(v, float), 0, 2) ** 1.5 * (0.5 - 0.5 * s)
        return np.stack([W * np.sign(c) * np.abs(c) ** (2 / p_) * k, D * np.sign(s) * np.abs(s) ** (2 / p_) * np.where(s < 0, 1.0, 0.75) * k, H * np.asarray(v, float)], -1)
    main = pick(r, PAINTS)
    mk.patches("plate", S, (0, 2 * math.pi, 0, 0.46), [main, main, pick(r, HULLS)], 1.2, seam="rivet")
    mk.patches("plate", S, (0, 2 * math.pi, 0.44, 1.0), [(0.50, 0.47, 0.40), pick(r, HULLS), (0.46, 0.43, 0.36)], 1.3, seam="rivet")
    n = 9
    for i in range(n):  # the windows, all the way round the front
        a = math.pi + math.pi * (i + 0.5) / n
        q, q2 = S(np.array([a]), np.array([0.70]))[0], S(np.array([a + 0.02]), np.array([0.70]))[0]
        q3 = S(np.array([a]), np.array([0.74]))[0]
        nn = np.cross(q2 - q, q3 - q)
        if r.random() < 0.12:
            continue
        with mk.at(facing(q + unit(nn) * 0.05, nn, unit(q3 - q))):
            window(mk, r, 0.52, 0.66, 0.12, depth=0.10, lit=r.random() < 0.7)
    with mk.at(facing((W * r.uniform(-0.12, 0.12), -D * 1.0 - 0.10, 0.05), (0, -1, 0))):
        door(mk, r, h=1.72, corner=0.22, depth=0.4)
    R_ = lambda u, v: np.stack([(W * (1 + out) + 0.42) * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** (2 / p_) * v, (D * (1 + out) + 0.45) * np.sign(np.sin(u)) * np.abs(np.sin(u)) ** (2 / p_) * np.where(np.sin(u) < 0, 1, 0.75) * v, H + 0.10 + 0.34 * (1 - np.clip(v, 0, 2) ** 2.4) + 0.05 * np.sin(3 * u) * v], -1)  # noqa: E731
    mk.patches("tin", R_, (0, 2 * math.pi, 0.02, 1.0), [pick(r, TINS), pick(r, TINS)], 1.5, seam=None)
    q = R_(np.linspace(0, 2 * np.pi, 60), np.ones(60))
    mk.tube("steel", q, 0.05, mk.vary(BONE), 7, caps=False)
    f = np.array([W * r.uniform(0.2, 0.45), D * 0.25, H + 0.35])   # the funnel, raked, banded
    h, c = r.uniform(1.6, 2.4), pick(r, PAINTS)
    P = bez([f - [0, 0, 0.3], f + [0.05, 0.15, h * 0.5], f + [0.1, 0.45, h]], 12)
    mk.tube("plate", P, np.linspace(0.42, 0.36, 12), mk.vary(c), 18, caps=False, flat=1.25)
    mk.tube("plate", P[6:9] + [0, 0, 0.02], 0.41, mk.vary(pick(r, PAINTS)), 18, caps=False, flat=1.25)
    mk.tube("steel", P[-1] + (np.stack([np.cos(np.linspace(0, 6.283, 20)) * 0.37, np.sin(np.linspace(0, 6.283, 20)) * 0.46, 0 * np.linspace(0, 1, 20)], -1)), 0.035, BONE, 7, caps=False)
    m = np.array([-W * 0.35, D * 0.1, H + 0.4])
    top = m + [r.uniform(-0.3, 0.3), 0.3, r.uniform(2.6, 3.8)]
    mk.pole(m - [0, 0, 0.4], top, 0.06, pick(r, WOODS), 0.01)
    for g in ((-W * 1.2, -D), (W * 1.2, -D * 0.6), (-W * 0.6, D * 0.8)):
        mk.rope(top - [0, 0, 0.15], (*g, H + 0.05), 0.05, 0.012)
    return mk, dict(r=(W, D), h=H + 0.4, pipe=P[-1])


def boiler(seed, R=None, H=None):
    """A ship's boiler on its end, or two of them, hooped, with a tin hat."""
    mk = Maker(seed)
    r = mk.r

    def one(R, H, front):
        cols = [pick(r, HULLS) for _ in range(3)] + [pick(r, PAINTS)]
        S = lambda u, v: np.stack([R * (1 + 0.03 * np.sin(np.pi * v)) * np.cos(u), R * (1 + 0.03 * np.sin(np.pi * v)) * np.sin(u), H * v], -1)  # noqa: E731
        mk.patches("plate", S, (0, 2 * math.pi, 0, 1), cols, 1.25, seam="rivet")
        dome = lambda u, v: np.stack([R * np.cos(v) * np.cos(u), R * np.cos(v) * np.sin(u), H + R * 0.55 * np.sin(v)], -1)  # noqa: E731
        hat = r.random() < 0.6
        mk.patches("plate", dome, (0, 2 * math.pi, 0, 1.5), cols, 1.2, seam="rivet")
        for v in np.linspace(0.06, 0.97, r.integers(3, 6)):
            a = np.linspace(0, 2 * np.pi, 48)
            mk.tube("steel", np.stack([(R + 0.09) * np.cos(a), (R + 0.09) * np.sin(a), 0 * a + H * v], -1), r.uniform(0.04, 0.07), mk.vary(BONE if r.random() < 0.6 else (0.17, 0.12, 0.09)), 7, caps=False)
        if hat:
            k, z1, tl = R * r.uniform(1.25, 1.45), H + R * 0.95, r.normal(0, 0.10, 2)
            cone = lambda u, v: np.stack([k * v * np.cos(2 * np.pi * u) + tl[0] * (1 - v), k * v * np.sin(2 * np.pi * u) + tl[1] * (1 - v), z1 - (z1 - H + 0.10) * np.clip(v, 0, 2) ** 1.25 + 0.05 * np.sin(4 * np.pi * u + 1) * v], -1)  # noqa: E731
            tin(mk, r, cone, 13, 1, tufts=False)
        top = H + (R * 0.95 if hat else R * 0.55)
        for i in range(max(1, int(H / 1.7))):
            a, z = -math.pi / 2 + r.uniform(-1.0, 1.0), 1.5 + 1.6 * i + r.uniform(0, 0.3)
            if front and z < 2.1 and abs(a + math.pi / 2) < 0.55:
                a -= 0.8 * np.sign(r.normal())
            if z < H - 0.4:
                with mk.at(facing((R * 1.04 * math.cos(a), R * 1.04 * math.sin(a), z), (math.cos(a), math.sin(a), 0))):
                    window(mk, r, 0.44, 0.44, 0.22)
        return top
    R, H = R or r.uniform(1.35, 1.75), H or r.uniform(3.2, 5.6)
    top = one(R, H, True)
    with mk.at(facing((0, -R * 1.02 - 0.14, 0.06), (0, -1, 0))):
        door(mk, r, depth=0.5, corner=0.42)
    w = R
    if r.random() < 0.6:
        R2, H2, s = R * r.uniform(0.6, 0.8), H * r.uniform(0.45, 0.75), r.choice([-1, 1])
        with mk.at(move(s * (R + R2) * 0.92, 0.35, 0)):
            one(R2, H2, False)
        w = R + R2
    a = -math.pi / 2 + r.choice([-1, 1]) * 1.0
    d = np.array([math.cos(a), math.sin(a), 0])
    mk.ladder(d * (R + 0.55), d * (R + 0.12) + UP * (H + 0.3))
    p = pipe(mk, r, (R * 0.3, R * 0.3, top - 0.25), 1.2)
    return mk, dict(r=(w, R), h=top, pipe=p)


def bigring(seed, R=None):
    """The mouth of a great engine from the drowned age: a cast ring as wide as a room is high, a family living in its throat."""
    mk = Maker(seed)
    r = mk.r
    R, L = R or r.uniform(2.3, 3.0), r.uniform(4.0, 5.4)
    zc = R * 0.72
    cols = [pick(r, HULLS), pick(r, HULLS), (0.40, 0.38, 0.34)]
    S = lambda u, v: np.stack([R * (1.02 - 0.22 * v ** 2) * np.cos(u), -L / 2 + L * v, zc + R * (1.02 - 0.22 * v ** 2) * np.sin(u)], -1)  # noqa: E731
    lo = -0.80
    mk.patches("plate", S, (lo, math.pi - lo, 0.0, 1.0), cols, 1.3, seam="rivet")
    I = lambda u, v: np.stack([R * 0.86 * (1 - 0.1 * v) * np.cos(u), -L / 2 - 0.05 + L * 0.98 * v, zc + R * 0.86 * (1 - 0.1 * v) * np.sin(u)], -1)  # noqa: E731
    mk.patches("plate", lambda u, v: I(math.pi - u, v), (lo, math.pi - lo, 0.0, 1.0), [(0.22, 0.17, 0.12), (0.17, 0.14, 0.11)], 1.4)
    a = np.linspace(lo, math.pi - lo, 60)
    C = lambda k, y: np.stack([R * k * np.cos(a), 0 * a + y, zc + R * k * np.sin(a)], -1)  # noqa: E731
    y = -L / 2
    mk.grid("plate", np.array([C(0.84, y + 0.1), C(0.84, y - 0.16), C(0.90, y - 0.26), C(1.02, y - 0.26), C(1.10, y - 0.12), C(1.10, y + 0.24), C(1.02, y + 0.3)]), mk.vary((0.44, 0.41, 0.35)))
    for k, w in ((0.97, 0.05), (1.10, 0.05)):
        mk.tube("steel", C(k, y - (0.27 if k < 1 else 0.02)), w, mk.vary(BONE), 7)
    for t in np.linspace(lo + 0.08, math.pi - lo - 0.08, 25):  # its teeth
        d = np.array([math.cos(t), 0, math.sin(t)])
        mk.plank("plate", d * R * 0.88 + [0, y - 0.24, zc], d * R * 1.06 + [0, y - 0.24, zc], 0.11, 0.10, mk.vary((0.36, 0.33, 0.28)), up=(0, 1, 0), n=2)
    zf = 0.42
    w = math.sqrt(max((R * 0.84) ** 2 - (zc - zf) ** 2, 0.1))
    n = int(2 * w / 0.2)
    for i in range(n):
        x = -w + 2 * w * (i + 0.5) / n
        mk.plank("wood", (x, y - r.uniform(0.5, 1.0), zf), (x, L / 2 - 0.4, zf), 0.19, 0.04, mk.vary(pick(r, WOODS)))
    P = np.stack([R * 0.80 * np.cos(np.linspace(0, 6.283, 40)), np.full(40, L * 0.30), zc + R * 0.80 * np.sin(np.linspace(0, 6.283, 40))], -1)
    c = P[:-1].mean(0)
    mk.grid("cloth", np.array([c + (P - c) * k for k in (0.001, 0.5, 1.0)]), pick(r, CLOTHS))        # the back room's curtain, lamp behind it
    mk.grid("glow", np.array([[(-w * 0.55, L * 0.29, zf + 0.2), (-w * 0.05, L * 0.29, zf + 0.2)], [(-w * 0.55, L * 0.29, zf + 1.9), (-w * 0.05, L * 0.29, zf + 1.9)]]), np.array(LAMP) * 0.6)
    s = r.choice([-1, 1])
    mk.hang((s * w * 0.15, y + 0.2, zc + R * 0.80), (s * w * 0.98, y + 0.2, zc + R * 0.55), R * 1.05, pick(r, CLOTHS), folds=6)
    q = C(1.0, y - 0.1)
    mk.cloth([q[12] + [0.2, 0, 0.1], q[-13] + [-0.2, 0, 0.1], q[-6] + [-0.7, -1.9, 0.35], q[5] + [0.7, -1.9, 0.35]], pick(r, CLOTHS), 0.35, 18, stripes=(np.array(pick(r, CLOTHS)), 9) if r.random() < 0.5 else None)
    for e in (q[-6] + [-0.7, -1.9, 0.35], q[5] + [0.7, -1.9, 0.35]):
        mk.pole((e[0], e[1], 0), e + [0, 0, 0.12], 0.06, pick(r, WOODS), 0.02)
    p = pipe(mk, r, (R * 0.45, L * 0.2, zc + R * 0.82), 1.2)
    return mk, dict(r=(R * 1.1, L / 2), h=zc + R, pipe=p)


def bell(seed, R=None):
    """A diving bell nobody dives in now, slung in a net from three spars, so it swings a little when the weather turns."""
    mk = Maker(seed)
    r = mk.r
    R = R or r.uniform(1.5, 1.9)
    zc = R + 0.75
    egg = lambda u, v: np.stack([R * np.cos(v) * np.cos(u) * (1 - 0.10 * np.sin(v)), R * np.cos(v) * np.sin(u) * (1 - 0.10 * np.sin(v)), zc + R * 1.12 * np.sin(v)], -1)  # noqa: E731
    c = pick(r, PAINTS)
    mk.patches("plate", egg, (0, 2 * math.pi, -1.45, 1.45), [c, c, pick(r, HULLS), pick(r, HULLS)], 1.1, seam="rivet")
    n = 13
    for i in range(n):  # the net
        for d in (-1, 1):
            t = np.linspace(-1.3, 1.5, 34)
            q = egg(2 * np.pi * i / n + d * t * 1.1, t)
            mk.tube("rope", q + unit(q - [0, 0, zc]) * 0.06, 0.022, mk.vary((0.40, 0.29, 0.16)), 5)
    top = np.array([0, 0, zc + R * 1.12 + 1.5])
    for a in (0.5, 2.55, 4.7):
        d = np.array([math.cos(a), math.sin(a), 0]) * (R + 0.85)
        mk.pole(d, top + d * -0.16 + [0, 0, r.uniform(0.3, 0.9)], 0.10, pick(r, WOODS), 0.02)
    mk.tube("rope", [top - [0, 0, 0.1], (0, 0, zc + R * 1.05)], 0.05, (0.38, 0.27, 0.15), 7)
    a = np.linspace(0, 2 * np.pi, 40)
    for k, h, w in ((1.02, 0.0, 0.08), (0.62, -R * 0.93, 0.07)):
        mk.tube("steel", np.stack([R * k * np.cos(a) * 1.02, R * k * np.sin(a) * 1.02, 0 * a + zc + h], -1), w, mk.vary(BONE), 8, caps=False)
    with mk.at(facing((0, -R * 1.0 - 0.06, zc - 0.62), (0, -1, 0))):
        door(mk, r, 0.95, 1.15, depth=0.35, corner=0.47)
    for a in (-2.6, -0.5, 1.6):
        with mk.at(facing((R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), zc + 0.35), (math.cos(a), math.sin(a), 0.3))):
            window(mk, r, 0.5, 0.5, 0.25)
    mk.ladder((0.1, -R - 1.1, 0), (0.05, -R - 0.12, zc - 0.62), 0.5)
    p = pipe(mk, r, (R * 0.55, 0.2, zc + R * 0.82), 0.9)
    return mk, dict(r=(R + 0.9, R + 0.9), h=top[2], pipe=p)


def ribs(seed, L=None):
    """A wreck's own ribs left standing, skinned to the shoulder in plate and over the top in old sails. Lamps show through at night."""
    mk = Maker(seed)
    r = mk.r
    L, B, H = L or r.uniform(6.0, 8.5), r.uniform(1.9, 2.4), r.uniform(3.4, 4.3)
    w = lambda u: 0.72 + 0.28 * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.8  # noqa: E731
    S = lambda u, v: np.stack([L * (u - 0.5), -B * w(u) * np.sign(np.cos(v)) * np.abs(np.cos(v)) ** 0.62, H * w(u) * np.maximum(np.sin(v), 0) ** 0.9], -1)  # noqa: E731
    n = r.integers(6, 9)
    for u in np.linspace(0, 1, n):
        over = r.uniform(0.05, 0.5) if r.random() < 0.5 else 0
        for s in (0, 1):
            v = np.linspace(0.02, 1.5708 + (0.18 if s else over * 0.4), 22)
            q = S(np.full(22, u), v if s == 0 else math.pi - v)
            q = q + unit(q - [L * (u - 0.5), 0, H * 0.35]) * (0.10 + 0.45 * over * np.linspace(0, 1, 22)[:, None] ** 6)
            mk.tube("plate", q, np.linspace(0.13, 0.07, 22), mk.vary((0.34, 0.30, 0.25)), 8, flat=0.7)
    cols = [pick(r, HULLS) for _ in range(4)]
    for a, b in ((0.02, 0.72), (math.pi - 0.72, math.pi - 0.02)):
        mk.patches("plate", S, (0, 1, a, b), cols, 1.0, seam="stitch", gone=0.03)
    c = pick(r, CLOTHS)
    mk.patches("cloth", lambda u, v: S(u, v) + UP * (-0.10 * np.abs(np.sin(np.pi * (n - 1) * u)))[..., None], (-0.02, 1.02, 0.66, math.pi - 0.66), [c, c, (0.58, 0.52, 0.42), pick(r, CLOTHS)], 1.5, lift=0.03, thick=0.0, seam="stitch")
    dx = r.uniform(-0.15, 0.15) * L
    with mk.at(facing((dx, -B * 1.0 - 0.14, 0.05), (0, -1, 0))):
        door(mk, r, corner=0.36, depth=0.5, ajar=True)
    for s in (-1, 1):
        with mk.at(facing((dx + s * L * 0.25, -B * w(0.5 + s * 0.25) * 0.99, 1.25), (0, -1, 0.1))):
            window(mk, r, 0.5, 0.36, 0.16)
    for sx in (0, 1):  # the ends: a sail laced across
        v = np.linspace(0, math.pi, 25)
        E_ = S(np.full(25, float(sx)), v)
        c_ = np.array([L * (sx - 0.5), 0, H * 0.3])
        mk.grid("cloth", np.array([c_ + (E_ - c_) * k + [0.12 * (1 - k * k) * (1 if sx else -1), 0, 0] for k in (0.001, 0.4, 0.8, 1.0)]), mk.vary(pick(r, CLOTHS)))
    p = pipe(mk, r, (L * 0.28, B * 0.45, H * 0.80), 1.4)
    return mk, dict(r=(L / 2, B), h=H, pipe=p)


def crooked(seed, floors=None):
    """Driftwood and deck boards, one room set on another, each askew, under a tin roof that sags like an old hat."""
    mk = Maker(seed)
    r = mk.r
    floors = floors or int(r.integers(1, 4))
    W, D = r.uniform(1.6, 2.3), r.uniform(1.4, 1.9)
    z, off, w, d = 0.0, np.zeros(2), W, D
    lean = r.normal(0, 0.05, 2)
    for f in range(floors):
        h = r.uniform(2.1, 2.5)
        q = r.normal(0, 0.12, (4, 2)) + [(-w, -d), (w, -d), (w, d), (-w, d)]
        t = q * r.uniform(0.94, 1.12) + r.normal(0, 0.10, (4, 2)) + lean * h * 2
        cols = [pick(r, WOODS), pick(r, WOODS)] + ([pick(r, PAINTS)] * 2 if r.random() < 0.6 else [(0.30, 0.26, 0.20)])
        tilt = r.normal(0, 0.05, 4)
        for i in range(4):
            j = (i + 1) % 4
            a0, a1, b0, b1 = q[i] + off, q[j] + off, t[i] + off, t[j] + off
            ln = np.linalg.norm(a1 - a0)
            at = lambda x, zz, a0=a0, a1=a1, b0=b0, b1=b1, ln=ln, z=z, h=h: np.array([*((a0 + (a1 - a0) * x / ln) * (1 - (zz - z) / h) + (b0 + (b1 - b0) * x / ln) * (zz - z) / h), zz])  # noqa: E731
            boards(mk, r, 0, ln, lambda x, z=z, h=h, k=tilt[i]: z + h + k * x, lambda x, z=z: z - 0.08, at, cols, 0.19)
            mk.pole([*(q[i] + off), z - 0.2], [*(t[i] + off), z + h + 0.12], 0.085, pick(r, WOODS), 0.012)
        if f == 0:
            with mk.at(facing((*(off + [r.uniform(-0.5, 0.5), -d - 0.12]), 0.04), (0, -1, 0))):
                door(mk, r, corner=r.choice([0.03, 0.1, 0.3]), depth=0.25, h=1.75, ajar=r.random() < 0.3)
        else:
            if r.random() < 0.8:
                balcony(mk, r, off[0] - w * 0.9, off[0] + w * 0.75, off[1] - d, z, r.uniform(0.75, 1.1))
            with mk.at(facing((off[0] - w * 0.35, off[1] - d - 0.07, z + 1.25), (0, -1, 0))):
                window(mk, r, 0.6, 0.7, r.choice([0.03, 0.15]))
        with mk.at(facing((off[0] + w * 0.62, off[1] - d - 0.07, z + 1.35), (0, -1, 0))):
            window(mk, r, 0.46, 0.5, 0.05)
        z += h
        off = off + lean * h * 2 + r.uniform(-0.45, 0.45, 2) * [1, 0.4]
        w, d = w * r.uniform(0.72, 1.12), d * r.uniform(0.80, 1.10)
    a, b, sag, k = w + r.uniform(0.35, 0.7), d + r.uniform(0.45, 0.9), r.uniform(0.15, 0.40), r.uniform(-0.35, 0.35)
    o = off - lean * 2
    ridge = r.uniform(-0.35, 0.35)
    if r.random() < 0.5:   # one long swooping slope
        rise = r.uniform(0.7, 1.3)
        T = lambda u, v: np.stack([o[0] - a + 2 * a * u, o[1] + b - 2 * b * v, z + 0.10 + rise * np.clip(1 - v, 0, 2) ** 1.7 - sag * np.sin(np.pi * u) * 0.8 + k * (u - 0.5) + 0.04 * np.sin(6 * u + 4 * v)], -1)  # noqa: E731
        tin(mk, r, T, max(3, int(2 * a / 0.8)), 3)
        for i in np.linspace(0.05, 0.95, 5):
            mk.pole(T(np.array([i]), np.array([0.02]))[0] - [0, 0, 0.09], T(np.array([i]), np.array([0.97]))[0] - [0, 0, 0.09], 0.045, pick(r, WOODS), 0.004, lash=False)
        top = z + rise
    else:
        rise = r.uniform(0.9, 1.6)
        for s in (-1, 1):
            T = lambda u, v, s=s: np.stack([o[0] - a + 2 * a * u, o[1] + ridge + s * v * (b - s * ridge), z + 0.02 + rise * np.clip(1 - v, 0, 2) ** 1.25 - sag * np.sin(np.pi * u) * (1 - 0.4 * v) + k * (u - 0.5) + 0.03 * np.sin(7 * u + s)], -1)  # noqa: E731
            tin(mk, r, T, max(3, int(2 * a / 0.8)), 2)
        x = np.linspace(0, 1, 16)
        mk.tube("tin", np.stack([o[0] - a + 2 * a * x, 0 * x + o[1] + ridge, z + 0.07 + rise - sag * np.sin(np.pi * x) + k * (x - 0.5)], -1), 0.09, mk.vary(pick(r, TINS)), 7)
        for s, xx in ((-1, o[0] - w * 0.98), (1, o[0] + w * 0.98)):    # gables
            boards(mk, r, -d, d, lambda y: z - 0.05 + rise * (1 - min(abs(y - ridge) / (b * 0.98), 1)) ** 1.25, lambda y: z - 0.1, lambda y, zz, xx=xx: np.array([xx, o[1] + y, zz]), [pick(r, WOODS), pick(r, PAINTS)], 0.19)
        top = z + rise
    p = pipe(mk, r, (o[0] + a * 0.45, o[1] + b * 0.3, top - 0.35), 1.2)
    return mk, dict(r=(W, D), h=top, pipe=p)


KINDS = dict(barrel=barrel, upturned=upturned, bowtower=bowtower, wheelhouse=wheelhouse, boiler=boiler, bigring=bigring, bell=bell, ribs=ribs, crooked=crooked)


# ---------------------------------------------------------------------------- what stands round them
def deck(mk, r, x0, x1, y0, y1, z, tilt=0.0, posts=0.0, coral=True):
    """A landing: boards of every length on crooked legs that go down into the sea (posts metres)."""
    n = max(3, int((x1 - x0) / 0.21))
    cols = [pick(r, WOODS), pick(r, WOODS), (0.36, 0.32, 0.26)]
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        if r.random() < 0.03:
            continue
        e = 0.35 * math.sin(i * 0.9 + x0)
        zz = z + tilt * (x - (x0 + x1) / 2) + r.normal(0, 0.007)
        mk.plank("wood" if r.random() < 0.9 else "paint", (x, y0 - r.uniform(0, 0.28) - max(0, e) * 0.5, zz), (x + r.normal(0, 0.015), y1 + r.uniform(0, 0.2), zz), 0.198, 0.045, mk.vary(pick(r, cols) if r.random() < 0.94 else pick(r, PAINTS), 0.14))
    for y in np.linspace(y0 + 0.15, y1 - 0.15, 3):
        mk.pole((x0 - 0.2, y, z - 0.11 - tilt * (x1 - x0) / 2), (x1 + 0.2, y, z - 0.11 + tilt * (x1 - x0) / 2), 0.075, pick(r, WOODS), 0.004, lash=False)
    if posts:
        for x in np.linspace(x0 + 0.2, x1 - 0.2, max(2, int((x1 - x0) / 2.3) + 1)):
            for y in (y0 + 0.2, y1 - 0.2):
                zt = z + tilt * (x - (x0 + x1) / 2)
                a = np.array([x + r.normal(0, 0.18), y + r.normal(0, 0.18), zt - posts])
                P = mk.pole(a, (x, y, zt - 0.02), 0.115, pick(r, WOODS), 0.02)
                if coral:
                    crust(mk, r, P, 0.12)
            mk.pole((x - 0.9, y0 + 0.2, z - posts * 0.55), (x + 0.6, y0 + 0.2, z - 0.15), 0.06, pick(r, WOODS), 0.02, lash=False)


def crust(mk, r, P, k):
    """Weed, barnacle and small bright coral where the tide reaches (z about 0)."""
    q = P[(P[:, 2] > -0.5) & (P[:, 2] < 0.65)]
    if len(q) < 1:
        i = np.argmin(np.abs(P[:, 2]))
        q = P[i:i + 1]
    for c in q[:: max(1, len(q) // 3)]:
        for _ in range(9):
            a = r.uniform(0, 6.28)
            d = np.array([math.cos(a), math.sin(a), r.uniform(-0.2, 0.7)])
            p = c + d * [k, k, 0.5] + [0, 0, r.uniform(-0.3, 0.2)]
            col = pick(r, [(0.34, 0.12, 0.08), (0.36, 0.19, 0.07), (0.20, 0.10, 0.22), (0.40, 0.36, 0.29), (0.07, 0.09, 0.04), (0.06, 0.08, 0.04)])
            if r.random() < 0.55:
                for _ in range(4):
                    e = p + unit(d + r.normal(0, 0.5, 3)) * r.uniform(0.07, 0.17)
                    mk.tube("rough", [p, (p + e) / 2 + r.normal(0, 0.012, 3), e], [0.022, 0.016, 0.010], mk.vary(col), 5)
            else:
                with mk.at(move(*p), rot(r.normal(0, 1, 3), r.uniform(0, 90))):
                    mk.lathe("rough", [(0.036, -0.03), (0.030, 0.0), (0.016, 0.028), (0.009, 0.026), (0.010, 0.01)], mk.vary((0.44, 0.40, 0.33)), 7, 0.12)


def fish(mk, r, p, k=0.42, col=None, yaw=0.0):
    """A paper fish with a flame in it, for the festival."""
    col = col or pick(r, [(1.0, 0.42, 0.10), (1.0, 0.30, 0.10), (0.95, 0.62, 0.20), (0.95, 0.22, 0.12)])
    with mk.at(move(*p), rot(UP, yaw)):
        a = np.linspace(0, 2 * np.pi, 15)
        x = np.linspace(0, 1, 12)
        w = np.sin(np.pi * np.clip(x * 0.93 + 0.05, 0, 1)) ** 0.7 * 0.32
        mk.grid("glow", np.array([np.stack([0 * a + k * (q - 0.5) * 1.5, k * s * 0.75 * np.cos(a), k * s * np.sin(a) * 1.05], -1) for q, s in zip(x, w)]), np.array(col) * 0.55)
        t = np.array([[(0.62, 0, 0.04), (0.98, 0.02, 0.30)], [(0.64, 0, 0.0), (0.86, 0.0, 0.0)], [(0.62, 0, -0.04), (0.98, -0.02, -0.30)]]) * k
        mk.grid("cloth", t, np.array(col) * 0.7)
        mk.tube("rope", [(0, 0, 0.3 * k), (0, 0, 0.3 * k + 0.3)], 0.006, (0.2, 0.15, 0.1), 4)


def washing(mk, r, a, b, n=None, sag=0.35):
    """A line of somebody's clothes: shirts, a child's trousers, a dive skin with patched knees, a sheet."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ln = np.linalg.norm(b - a)
    mk.rope(a, b, sag, 0.012)
    s = unit(b - a)
    on = lambda t: a + (b - a) * t - UP * 4 * sag * t * (1 - t)  # noqa: E731
    x = 0.35
    while x < ln - 0.7:
        k = r.integers(4)
        c = pick(r, CLOTHS + [(0.62, 0.60, 0.54), (0.07, 0.09, 0.14), (0.30, 0.36, 0.42)])
        if k == 0:    # a sheet
            w = r.uniform(0.9, 1.5)
            mk.hang(on(x / ln), on(min((x + w) / ln, 1)), r.uniform(0.9, 1.3), c, folds=3)
        elif k == 1:  # a shirt, arms out
            w = 0.55
            mk.hang(on(x / ln), on((x + w) / ln), 0.72, c, folds=1, wind=0.10)
            for q, d in ((x + 0.03, -1), (x + w - 0.03, 1)):
                p = on(q / ln) - UP * 0.05
                mk.grid("cloth", np.array([[p, p - UP * 0.17], [p + s * d * 0.16 - UP * 0.22, p + s * d * 0.03 - UP * 0.34], [p + s * d * 0.20 - UP * 0.42, p + s * d * 0.06 - UP * 0.46]]), mk.vary(c, 0.05))
        else:         # legs: trousers or a small dive skin
            w = 0.42 if k == 2 else 0.34
            h = 0.85 if k == 2 else 0.62
            mk.hang(on(x / ln), on((x + w) / ln), h * 0.36, c, folds=1, wind=0.02)
            for o in (0.02, w * 0.54):
                p, q = on((x + o) / ln) - UP * h * 0.34, on((x + o + w * 0.42) / ln) - UP * h * 0.34
                mk.hang(p, q, h * 0.66, mk.vary(c, 0.04), folds=1, wind=r.uniform(0.02, 0.10))
        x += w + r.uniform(0.12, 0.5)


def floats(mk, r, p, n=7, k=0.13):
    """Net floats and glass balls on a rope."""
    p = np.asarray(p, float)
    for _ in range(n):
        q = p + r.normal(0, 1, 3) * [k, k * 0.7, k * 1.8] - [0, 0, k * 2]
        s = k * r.uniform(0.7, 1.15)
        with mk.at(move(*q)):
            mk.lathe("paint" if r.random() < 0.7 else "glass", [(0.001, -s), (s * 0.7, -s * 0.7), (s, 0), (s * 0.7, s * 0.7), (0.001, s)], mk.vary(pick(r, PAINTS)), 10)


def net(mk, r, a, b, h):
    """A fishing net hung to dry, drawn as its cords."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ln = np.linalg.norm(b - a)
    n, m = int(ln / 0.17), int(h / 0.17)
    ph = r.uniform(0, 6)
    side = unit(np.cross(b - a, UP))
    on = lambda u, v: a + (b - a) * u - UP * (h * v * (0.75 + 0.25 * math.sin(6 * u + ph)) + 0.25 * math.sin(np.pi * u)) + side * (0.12 * math.sin(9 * u + ph) * v)  # noqa: E731
    c = mk.vary((0.20, 0.24, 0.22) if r.random() < 0.5 else (0.36, 0.26, 0.15))
    for d in (-1, 1):
        for i in range(-m, n + m):
            q = [on((i + d * j) / n, j / m) for j in range(m + 1) if 0 <= (i + d * j) / n <= 1]
            if len(q) > 1:
                mk.tube("rope", q, 0.0055, c, 3, caps=False)
    mk.rope(a, b, 0.25, 0.02)
    floats(mk, r, on(0.5, 0.95), 4, 0.07)


def basket(mk, r, p, k=0.3):
    with mk.at(move(*p)):
        c = mk.vary((0.27, 0.19, 0.11))
        mk.lathe("dark", [(k * 0.70, 0), (k * 0.88, k * 0.5), (k * 0.93, k)], (0, 0, 0), 16)
        a = np.linspace(0, 2 * np.pi, 41)
        for j in range(9):                       # woven: withies in and out of the stakes, no two rounds level
            t = j / 8
            q = k * (0.75 + 0.25 * t ** 0.7) + 0.012 * np.cos(a * 10 + np.pi * j)
            mk.tube("wood", np.stack([q * np.cos(a), q * np.sin(a), k * t + 0.012 * np.sin(a * 2 + j)], -1), k * 0.062, mk.vary(c, 0.15), 5, caps=False)
        for b in np.linspace(0, 2 * np.pi, 21)[:-1]:
            mk.tube("wood", [(k * 0.75 * math.cos(b), k * 0.75 * math.sin(b), 0), (k * 0.93 * math.cos(b), k * 0.93 * math.sin(b), k * 0.5), (k * 1.0 * math.cos(b), k * math.sin(b), k * 1.06)], k * 0.035, c, 5)
        for _ in range(9):
            a, q = r.uniform(0, 6.28), k * 0.6 * math.sqrt(r.random())
            with mk.at(move(q * math.cos(a), q * math.sin(a), k * r.uniform(0.6, 0.95)), rot(r.normal(0, 1, 3), 90)):
                mk.lathe("rough", [(0.001, -0.10), (0.035, -0.03), (0.03, 0.05), (0.002, 0.10)], pick(r, [(0.45, 0.45, 0.42), (0.60, 0.25, 0.15), (0.35, 0.42, 0.45)]), 7)


def jar(mk, r, p, h=0.6, col=None):
    with mk.at(move(*p), rot((1, 0, 0), r.normal(0, 3))):
        w = h * r.uniform(0.28, 0.38)
        mk.lathe("rough", [(w * 0.55, 0), (w * 0.95, h * 0.3), (w, h * 0.5), (w * 0.72, h * 0.80), (w * 0.42, h * 0.9), (w * 0.55, h), (w * 0.45, h), (w * 0.3, h * 0.8)], mk.vary(col or (0.42, 0.19, 0.10)), 18, 0.02)


# ---------------------------------------------------------------------------- for a whole city
def lot(kind, seed, legs, busy=1.0):
    """One home with its own landing, legs, ladder and clutter, ready to be set down anywhere: on stone (short legs) or in the sea (long)."""
    mk, inf = KINDS[kind](seed)
    r = mk.r
    w, d = min(inf["r"][0], 4.0), inf["r"][1]
    front = d + r.uniform(1.0, 1.7)
    a, b = -w * r.uniform(0.7, 1.05), w * r.uniform(0.7, 1.05)
    deck(mk, r, a, b, -front, d * 0.8, 0.0, r.normal(0, 0.012))
    for u in np.linspace(a + 0.3, b - 0.3, 3):
        for v in (-front + 0.25, d * 0.6):
            mk.pole((u + r.normal(0, 0.3), v + r.normal(0, 0.3), -legs * r.uniform(0.85, 1.1)), (u, v, -0.03), 0.12, pick(r, WOODS), 0.014, n=6, lash=r.random() < 0.5)
    if r.random() < 0.7:     # a rail with something hung over it
        q = [np.array([u, -front + 0.12, 0]) for u in np.linspace(a + 0.2, b - 0.2, 4)]
        for p in q:
            mk.pole(p - [0, 0, 0.1], p + [0, 0, 0.98], 0.035, pick(r, WOODS), 0.02, lash=False, n=5)
        for p, p2 in zip(q[:-1], q[1:]):
            mk.rope(p + [0, 0, 0.9], p2 + [0, 0, 0.9], 0.06, 0.016, n=8)
        k = r.integers(3)
        mk.hang(q[k] + [0.1, -0.03, 0.92], q[k + 1] + [-0.1, -0.03, 0.92], r.uniform(0.5, 1.0), pick(r, CLOTHS), folds=3)
    if r.random() < 0.6 * busy:
        washing(mk, r, (a, -front + 0.3, r.uniform(2.2, 2.8)), (b, -front + 0.3, r.uniform(2.2, 2.8)), sag=0.2)
    if r.random() < 0.6 * busy:
        u = r.uniform(a + 0.5, b - 0.5)
        mk.ladder((u, -front - 0.5, -min(legs, 4.5)), (u, -front + 0.02, 0.6), 0.5)
    for _ in range(int(r.integers(1, 5) * busy)):
        p = (r.uniform(a + 0.3, b - 0.3), r.uniform(-front + 0.4, -front + 0.9), 0.03)
        basket(mk, r, p, r.uniform(0.18, 0.27)) if r.random() < 0.4 else jar(mk, r, p, r.uniform(0.4, 0.7))
    if r.random() < 0.5 * busy:
        net(mk, r, (a, -front, 2.3), (a + 2.6, -front, 2.4), 1.7)
    return mk, inf


STREET = ["barrel", "upturned", "boiler", "bigring", "ribs", "wheelhouse", "bowtower", "crooked", "bell", "barrel", "upturned", "ribs", "bowtower", "barrel", "boiler", "wheelhouse"]
TALL = ["bowtower", "boiler", "bell", "bowtower", "crooked"]
WIDE = ["upturned", "ribs", "bigring", "wheelhouse", "upturned", "barrel"]
HOUSES, HALLS, TOWERS = 32, 12, 10


def city_library(keep, mats):
    """Every home of the city, made once. Names are the ones jaladhi_city already places."""
    for i in range(HOUSES):
        k = STREET[i % len(STREET)]
        for legs, tag in ((3.0, "s"), (7.0, "w")):
            keep(f"house{i}{tag}", lot(k, 500 + i, legs)[0].build("h", mats))
    for i in range(HALLS):
        keep(f"hall{i}", lot(WIDE[i % len(WIDE)], 700 + i, 3.5)[0].build("h", mats))
    for i in range(TOWERS):
        keep(f"tower{i}", lot(TALL[i % len(TALL)], 800 + i, 3.5, 0.5)[0].build("h", mats))

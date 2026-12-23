"""The lived-in half of old Mahanagar: eight city houses with real rooms behind their windows, and the plaza's clutter.

The famine shows here (Docs/bible/character-look.md): everything is white city stone and plaster that nobody has had
the strength to mend. Shutters hang open, awnings are patched, carts stand empty. Nothing ornate, nothing medieval.

    python3 Scripts/blender/kits/city_kit.py --preview
    python3 Scripts/blender/kits/city_kit.py --export      # FBX in Renders/blender/city_kit/
Every house stands on z = 0 (its footings go 2 m down) with its street side facing -Y. Metres.
"""
import math
import os
import random
import sys

import bpy  # noqa: I001
import bmesh  # noqa: I001
import numpy as np  # noqa: I001
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fh_common import OUT, reset_scene  # noqa: E402
from machine_kit import bar, pipe, sag  # noqa: E402
from mahanagar_old_kit import (BRONZE, CLOTH, DARK, EDGE, FLOOR, GOLD, PLASTER, SHADE, STONE, WOOD, Mesh, preview_materials)  # noqa: E402

DIR = os.path.join(OUT, "city_kit")
FL = 3.4                                                    # one storey


def wall(mb, at, L, z0, z1, holes, m, rnd, deep=0.42):
    """A thick wall with real openings. holes: (centre, half width, sill, head) in metres along the wall."""
    P = lambda u, o, z: at(u, o, z)  # noqa: E731
    us = sorted({0.0, L} | {h[0] - h[1] for h in holes} | {h[0] + h[1] for h in holes})
    zs = sorted({z0, z1} | {h[2] for h in holes} | {h[3] for h in holes})
    inside = lambda u, z: any(h[0] - h[1] < u < h[0] + h[1] and h[2] < z < h[3] for h in holes)  # noqa: E731
    for a, b in zip(us, us[1:]):
        run = None
        for c, d in zip(zs, zs[1:]):
            if inside((a + b) / 2, (c + d) / 2):
                if run is not None:
                    mb.quad(P(a, 0, run), P(b, 0, run), P(b, 0, c), P(a, 0, c), m)
                    run = None
            elif run is None:
                run = c
        if run is not None:
            mb.quad(P(a, 0, run), P(b, 0, run), P(b, 0, zs[-1]), P(a, 0, zs[-1]), m)
    for c, hw, lo, hi in holes:
        a, b = c - hw, c + hw
        mb.quad(P(a, 0, lo), P(a, -deep, lo), P(a, -deep, hi), P(a, 0, hi), EDGE)
        mb.quad(P(b, -deep, lo), P(b, 0, lo), P(b, 0, hi), P(b, -deep, hi), EDGE)
        mb.quad(P(a, -deep, hi), P(b, -deep, hi), P(b, 0, hi), P(a, 0, hi), EDGE)
        mb.quad(P(a, 0, lo), P(b, 0, lo), P(b, -deep, lo), P(a, -deep, lo), STONE)
        mb.quad(P(a, -deep, lo), P(b, -deep, lo), P(b, -deep, hi), P(a, -deep, hi), DARK)


def lump(mb, at, u0, u1, o0, o1, z0, z1, m):
    """A block fixed to a wall."""
    c = [at(u, o, z) for z in (z0, z1) for u, o in ((u0, o0), (u1, o0), (u1, o1), (u0, o1))]
    mid = sum((Vector(p) for p in c), Vector()) / 8
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)):
        f = [Vector(c[k]) for k in q]
        out = (f[1] - f[0]).cross(f[2] - f[1]).dot(sum(f, Vector()) / 4 - mid) > 0
        mb.quad(*(tuple(p) for p in (f if out else f[::-1])), m)


def awning(mb, at, u0, u1, z, out, rnd):
    """A patched sheet on two poles, sagging in the middle."""
    n, k = 8, 5
    g = [[at(u0 + (u1 - u0) * i / n, 0.05 + out * j / k,
             z - 0.55 * j / k - 0.20 * math.sin(math.pi * i / n) * math.sin(math.pi * (0.25 + 0.75 * j / k)) + rnd.uniform(-0.02, 0.02)) for i in range(n + 1)] for j in range(k + 1)]
    for j in range(k):
        for i in range(n):
            if rnd.random() < 0.05:
                continue
            q = (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
            mb.quad(*q, CLOTH)
            mb.quad(*[(x, y, zz - 0.012) for x, y, zz in reversed(q)], CLOTH)
    for i in range(n):                                                   # a torn hem
        a, b = g[k][i], g[k][i + 1]
        d1, d2 = rnd.uniform(0.08, 0.3), rnd.uniform(0.08, 0.3)
        mb.quad((a[0], a[1], a[2] - d1), (b[0], b[1], b[2] - d2), b, a, CLOTH)
    for i in (0, n):
        p = g[k][i]
        pipe(mb, [(p[0], p[1], 0.0), (p[0], p[1], p[2] + 0.1)], 0.035, WOOD, 5)


def window(mb, at, c, hw, lo, hi, rnd, rich):
    lump(mb, at, c - hw - 0.14, c + hw + 0.14, 0.0, 0.14, lo - 0.13, lo, EDGE)              # sill
    lump(mb, at, c - hw - 0.20, c + hw + 0.20, 0.0, 0.10, hi, hi + 0.24, STONE)              # lintel
    k = rnd.random()
    if k < 0.55:                                                                             # shutters, few of them straight
        for s in (-1, 1):
            if rnd.random() < 0.18:
                continue
            ang = rnd.choice((0.06, 0.2, 0.9, 1.35)) + rnd.uniform(-0.05, 0.15)
            drop = 0.0 if rnd.random() < 0.8 else rnd.uniform(0.06, 0.2)
            u0, w = c + s * hw, hw * 0.98
            a, b = (u0, 0.06), (u0 - s * w * math.cos(ang + math.pi * 0) * 1.0, 0.06 + w * math.sin(ang))
            if ang < 0.5:
                b = (u0 + s * w * math.cos(ang), 0.05 + w * math.sin(ang))
            for t0, t1 in ((0.0, 0.47), (0.53, 1.0)):
                z0, z1 = lo + (hi - lo) * t0 + 0.02 - drop, lo + (hi - lo) * t1 - 0.02 - drop
                q = [at(a[0], a[1], z0), at(b[0], b[1], z0 - drop * 0.4), at(b[0], b[1], z1 - drop * 0.4), at(a[0], a[1], z1)]
                mb.quad(*q, WOOD)
                mb.quad(*q[::-1], WOOD)
    elif k < 0.68:                                                                           # boarded over
        for t in (0.15, 0.42, 0.7):
            z = lo + (hi - lo) * t
            lump(mb, at, c - hw - 0.1, c + hw + 0.1, 0.02, 0.06, z + rnd.uniform(-0.05, 0.05), z + 0.2, WOOD)
    elif k < 0.80:                                                                           # a cloth for a curtain
        n = 5
        for i in range(n):
            a, b = c - hw + 2 * hw * i / n, c - hw + 2 * hw * (i + 1) / n
            mb.quad(at(a, -0.12 + 0.05 * (i % 2), lo + 0.1 + rnd.uniform(0, 0.3)), at(b, -0.12 + 0.05 * ((i + 1) % 2), lo + 0.1 + rnd.uniform(0, 0.3)),
                    at(b, -0.12 + 0.05 * ((i + 1) % 2), hi), at(a, -0.12 + 0.05 * (i % 2), hi), CLOTH)


def block(mb, x0, x1, y0, y1, floors, rnd, base, street=True, m=PLASTER):
    """One mass of a house: four walls with rooms, a plinth, string courses and a parapet that has started to go."""
    sides = ((lambda u, o, z: (x0 + u, y0 - o, z), x1 - x0), (lambda u, o, z: (x1 + o, y0 + u, z), y1 - y0),
             (lambda u, o, z: (x1 - u, y1 + o, z), x1 - x0), (lambda u, o, z: (x0 - o, y1 - u, z), y1 - y0))
    top = base + floors * FL
    for si, (at, L) in enumerate(sides):
        for f in range(floors):
            z = base + f * FL
            n = max(1, int(L / rnd.uniform(2.5, 3.3)))
            holes, kinds = [], []
            for i in range(n):
                c = (i + 0.5) * L / n + rnd.uniform(-0.25, 0.25)
                if rnd.random() < 0.20 or c < 0.9 or c > L - 0.9:
                    continue
                if f == 0 and base == 0:
                    if rnd.random() < (0.45 if si == 0 else 0.15):
                        holes.append((c, rnd.uniform(0.55, 0.75) if rnd.random() < 0.7 else min(1.15, L / n * 0.38), 0.12, rnd.uniform(2.3, 2.7)))
                        kinds.append("door")
                        continue
                    if rnd.random() < 0.45:
                        continue
                hw, lo = rnd.choice((0.38, 0.45, 0.55)), rnd.choice((0.85, 0.95, 1.05))
                holes.append((c, hw, z + lo, z + lo + rnd.choice((1.35, 1.6, 1.75))))
                kinds.append("window")
            z0 = z if (f or base) else -2.0
            wall(mb, at, L, z0, z + FL, holes, m, rnd)
            for (c, hw, lo, hi), kind in zip(holes, kinds):
                if kind == "window":
                    window(mb, at, c, hw, lo, hi, rnd, f)
                    if f and rnd.random() < 0.10:                                            # a small balcony
                        lump(mb, at, c - hw - 0.55, c + hw + 0.55, 0.0, 1.05, lo - 0.98, lo - 0.82, STONE)
                        for u in (c - hw - 0.5, c + hw + 0.5):
                            lump(mb, at, u - 0.06, u + 0.06, 0.0, 1.0, lo - 0.82, lo + 0.12, STONE)
                        lump(mb, at, c - hw - 0.55, c + hw + 0.55, 0.95, 1.05, lo - 0.82, lo + 0.12, STONE)
                else:
                    lump(mb, at, c - hw - 0.24, c + hw + 0.24, 0.0, 0.16, hi, hi + 0.36, STONE)
                    for s in (-1, 1):
                        u = c + s * (hw + 0.13)
                        lump(mb, at, u - 0.12, u + 0.12, 0.0, 0.12, 0.0, hi, STONE)
                    for q in range(2):
                        lump(mb, at, c - hw - 0.3, c + hw + 0.3, 0.0, 0.7 - 0.32 * q, -0.2 + 0.0 * q, 0.02 + 0.10 * q, STONE)
                    if hw > 0.9 or rnd.random() < 0.25:
                        awning(mb, at, c - hw - 0.7, c + hw + 0.7, hi + 0.75, rnd.uniform(1.5, 2.2), rnd)
                    elif rnd.random() < 0.7:
                        lump(mb, at, c - hw, c + hw, -0.30, -0.24, 0.12, hi, WOOD)
        if base == 0:                                                                        # plinth
            lump(mb, at, -0.12, L + 0.12, 0.0, 0.12, -2.0, 0.55, STONE)
        for f in range(1, floors):
            if rnd.random() < 0.55:
                lump(mb, at, -0.06, L + 0.06, 0.0, 0.07, base + f * FL - 0.1, base + f * FL + 0.08, EDGE)
        # parapet, bitten away in places
        lump(mb, at, -0.16, L + 0.16, 0.0, 0.18, top - 0.05, top + 0.14, EDGE)
        u = 0.0
        while u < L:
            w = min(L - u, rnd.uniform(0.7, 1.9))
            h = 1.0 if rnd.random() < 0.8 else rnd.uniform(0.25, 0.8)
            lump(mb, at, u, u + w, -0.26, 0.0, top + 0.14, top + 0.14 + h, m)
            lump(mb, at, u - 0.02, u + w + 0.02, -0.30, 0.04, top + 0.14 + h, top + 0.22 + h, EDGE)
            u += w
        if rnd.random() < 0.6:                                                               # a rainwater pipe
            u = rnd.choice((0.35, L - 0.35))
            pipe(mb, [at(u, 0.14, top - 0.1), at(u, 0.14, base + 0.2 if base else 0.2)], 0.07, BRONZE, 6)
    mb.quad((x0, y0, top + 0.1), (x1, y0, top + 0.1), (x1, y1, top + 0.1), (x0, y1, top + 0.1), FLOOR)
    return top


def roof_life(mb, x0, x1, y0, y1, z, rnd, hut=True):
    z += 0.1
    w, d = x1 - x0, y1 - y0
    if hut and w > 6 and d > 6:
        cx, cy = rnd.uniform(x0 + 2.2, x1 - 2.2), rnd.uniform(y0 + 2.4, y1 - 2.2)
        at = lambda u, o, zz: (cx - 1.5 + u, cy - 1.4 - o, z + zz)  # noqa: E731
        wall(mb, at, 3.0, 0, 2.6, [(1.2, 0.5, 0.05, 2.1)], PLASTER, rnd, 0.25)
        mb.box(cx - 1.5, cx + 1.5, cy - 1.1, cy + 1.5, z, z + 2.6, PLASTER)
        mb.box(cx - 1.7, cx + 1.7, cy - 1.65, cy + 1.7, z + 2.6, z + 2.8, EDGE)
    for _ in range(rnd.randint(1, 3)):                                                       # water jars and tanks, long dry
        x, y = rnd.uniform(x0 + 0.9, x1 - 0.9), rnd.uniform(y0 + 0.9, y1 - 0.9)
        r, h = rnd.uniform(0.35, 0.75), rnd.uniform(0.7, 1.5)
        n = 12
        prof = [(r * 0.7, 0), (r, h * 0.35), (r * 0.95, h * 0.75), (r * 0.6, h), (r * 0.62, h + 0.06), (0.02, h + 0.04)]
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            for i in range(n):
                u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                mb.quad((x + ra * math.cos(u), y + ra * math.sin(u), z + za), (x + ra * math.cos(v), y + ra * math.sin(v), z + za),
                        (x + rb * math.cos(v), y + rb * math.sin(v), z + zb), (x + rb * math.cos(u), y + rb * math.sin(u), z + zb), STONE)
    if rnd.random() < 0.75 and w > 5:                                                        # a washing line with not much on it
        y = rnd.uniform(y0 + 1, y1 - 1)
        a, b = (x0 + 0.6, y, z), (x1 - 0.6, y, z)
        for p in (a, b):
            pipe(mb, [p, (p[0], p[1], z + 2.3)], 0.035, WOOD, 5)
        line = sag((a[0], a[1], z + 2.2), (b[0], b[1], z + 2.2), 0.18, 12)
        pipe(mb, line, 0.012, WOOD, 3)
        for i in range(1, 11):
            if rnd.random() < 0.5:
                p, q = line[i], line[i + 1]
                h = rnd.uniform(0.5, 1.2)
                f = p.lerp(q, 0.12), p.lerp(q, 0.88)
                sw = rnd.uniform(-0.12, 0.12)
                c = [(f[0].x, f[0].y + sw, f[0].z - h), (f[1].x, f[1].y + sw, f[1].z - h * rnd.uniform(0.85, 1)), tuple(f[1]), tuple(f[0])]
                mb.quad(*c, CLOTH)
                mb.quad(*c[::-1], CLOTH)


def house(seed, tall=1.0):
    rnd = random.Random(seed)
    mb = Mesh()
    w, d, f = rnd.uniform(10, 17), rnd.uniform(9, 14), max(2, int(round(rnd.uniform(2, 4) * tall)))
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    top = block(mb, x0, x1, y0, y1, f, rnd, 0.0)
    if rnd.random() < 0.75 and w > 9:                                                        # an upper storey added later
        s = rnd.choice((0, 1))
        a, b = (x0 + 0.3, x0 + w * rnd.uniform(0.45, 0.65)) if s else (x1 - w * rnd.uniform(0.45, 0.65), x1 - 0.3)
        g = rnd.randint(1, 2 if tall < 1.3 else 3)
        t2 = block(mb, a, b, y0 + rnd.uniform(0.3, 2.0), y1 - 0.3, g, rnd, top + 0.1)
        roof_life(mb, a, b, y0 + 2, y1 - 0.3, t2, rnd, False)
        if s:
            roof_life(mb, b + 0.2, x1, y0, y1, top, rnd, False)
        else:
            roof_life(mb, x0, a - 0.2, y0, y1, top, rnd, False)
    else:
        roof_life(mb, x0, x1, y0, y1, top, rnd)
    if rnd.random() < 0.8:                                                                   # a lower wing beside it
        s = rnd.choice((-1, 1))
        ww, dd = rnd.uniform(5, 9), rnd.uniform(6, d)
        a, b = (x1 - 0.02, x1 + ww) if s > 0 else (x0 - ww, x0 + 0.02)
        y = rnd.uniform(y0, y1 - dd) if d > dd else y0
        t3 = block(mb, a, b, y, y + dd, max(1, f - rnd.randint(1, 2)), rnd, 0.0)
        roof_life(mb, a, b, y, y + dd, t3, rnd, False)
    if rnd.random() < 0.6:                                                                   # an outside stair up the back
        n = 18
        for k in range(n):
            mb.box(x0 + 0.5 + 0.3 * k, x0 + 0.8 + 0.3 * k + 0.02, y1, y1 + 1.15, -0.2, 0.19 * (k + 1), STONE)
    return mb


# ------------------------------------------------------------------------------------ the plaza's clutter
def cart():
    """A two-wheeled grain cart, empty, resting on its shafts."""
    mb = Mesh()
    for y in (-0.45, -0.15, 0.15, 0.45):
        bar(mb, (-1.0, y, 0.92), (1.05, y, 0.80), 0.26, 0.05, 0.26, 0.05, WOOD)
    for s in (-1, 1):
        for z in (0.16, 0.38):
            bar(mb, (-1.0, s * 0.62, 0.92 + z), (1.05, s * 0.62, 0.80 + z), 0.04, 0.17, 0.04, 0.17, WOOD)
        for x in (-0.95, 0.0, 1.0):
            bar(mb, (x, s * 0.65, 0.7), (x, s * 0.65, 1.42), 0.07, 0.07, 0.07, 0.07, WOOD)
        bar(mb, (-1.0, s * 0.42, 0.86), (2.75, s * 0.36, 0.12), 0.09, 0.09, 0.07, 0.07, WOOD)
        n = 20
        c = (-0.1, s * 0.82, 0.62)
        rim = [(c[0] + 0.62 * math.cos(2 * math.pi * k / n), c[1], c[2] + 0.62 * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
        for a, b in zip(rim, rim[1:]):
            bar(mb, a, b, 0.09, 0.08, 0.09, 0.08, WOOD)
            m = [tuple(c[i] + (p[i] - c[i]) * 1.075 for i in range(3)) for p in (a, b)]
            bar(mb, m[0], m[1], 0.10, 0.02, 0.10, 0.02, BRONZE)
        for k in range(0, n, 2):
            bar(mb, c, rim[k], 0.05, 0.05, 0.04, 0.04, WOOD)
        pipe(mb, [(c[0], c[1] - 0.12, c[2]), (c[0], c[1] + 0.12, c[2])], 0.10, WOOD, 10)
    pipe(mb, [(-0.1, -0.85, 0.62), (-0.1, 0.85, 0.62)], 0.04, BRONZE, 8)
    bar(mb, (-1.02, -0.6, 1.05), (-1.02, 0.6, 1.05), 0.04, 0.3, 0.04, 0.3, WOOD)
    return mb


def rubble(seed, r=1.6, n=34):
    """Fallen stone in a loose heap: big pieces under, small ones thrown out round the edge."""
    rnd = random.Random(seed)
    mb = Mesh()
    for k in range(n):
        s = (0.55 if k < n * 0.25 else 0.26 if k < n * 0.6 else 0.10) * rnd.uniform(0.6, 1.3)
        q = abs(rnd.gauss(0, 0.42)) if s > 0.2 else rnd.uniform(0.3, 1.5)
        a = rnd.uniform(0, 2 * math.pi)
        c = Vector((r * q * math.cos(a), r * q * math.sin(a), max(0.02, (0.62 - q * 0.62) * r * 0.45 * rnd.uniform(0.2, 1)) + s * 0.25))
        ax = [Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()]
        t = ax[0].cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized()
        ax += [t, ax[0].cross(t)]
        d = [s * rnd.uniform(0.55, 1.1), s * rnd.uniform(0.45, 0.85), s * rnd.uniform(0.35, 0.7)]
        v = {}
        for i in (-1, 1):
            for j in (-1, 1):
                for l in (-1, 1):
                    v[i, j, l] = tuple(c + ax[0] * i * d[0] * rnd.uniform(0.7, 1.05) + ax[1] * j * d[1] * rnd.uniform(0.7, 1.05) + ax[2] * l * d[2] * rnd.uniform(0.7, 1.05))
        m = EDGE if rnd.random() < 0.7 else STONE
        for q_ in (((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
                   ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1))):
            mb.quad(*(v[k_] for k_ in q_), m)
    return mb


def baskets():
    """Empty grain baskets, one kicked over, and a folded sack."""
    mb = Mesh()

    def basket(c, r, h, lay=None):
        n = 14
        T = (lambda p: (c[0] + p[0], c[1] + p[1], c[2] + p[2])) if lay is None else (lambda p: (c[0] + p[2] * math.cos(lay) - p[1] * math.sin(lay), c[1] + p[2] * math.sin(lay) + p[1] * math.cos(lay), c[2] + r + p[0] * 0.98))
        prof = [(0.0, 0.02), (r * 0.72, 0.0), (r * 0.90, h * 0.5), (r, h), (r * 0.94, h), (r * 0.84, h * 0.5), (r * 0.66, 0.05), (0.0, 0.05)]
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            for i in range(n):
                u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                mb.quad(T((ra * math.cos(u), ra * math.sin(u), za)), T((ra * math.cos(v), ra * math.sin(v), za)), T((rb * math.cos(v), rb * math.sin(v), zb)), T((rb * math.cos(u), rb * math.sin(u), zb)), CLOTH)

    basket((0, 0, 0), 0.36, 0.42)
    basket((0.75, 0.2, 0), 0.30, 0.34)
    basket((0.35, -0.75, 0), 0.34, 0.40, 0.7)
    basket((-0.1, 0.85, 0), 0.42, 0.30)
    return mb


def trough():
    """A long stone water trough with a bronze spout. Dry."""
    mb = Mesh()
    for x0, x1, y0, y1, z0, z1, m in ((-2.2, 2.2, -0.55, -0.40, 0, 0.72, STONE), (-2.2, 2.2, 0.40, 0.55, 0, 0.72, STONE), (-2.2, -2.02, -0.42, 0.42, 0, 0.72, STONE),
                                      (2.02, 2.2, -0.42, 0.42, 0, 0.72, STONE), (-2.1, 2.1, -0.45, 0.45, 0, 0.22, SHADE), (-0.55, 0.55, 0.55, 0.95, 0, 1.75, STONE), (-0.65, 0.65, 0.5, 1.0, 1.75, 1.9, EDGE)):
        mb.box(x0, x1, y0, y1, z0, z1, m)
    pipe(mb, [(0, 0.6, 1.25), (0, 0.3, 1.27), (0, 0.18, 1.16)], 0.05, BRONZE, 8)
    return mb


def lamp_post():
    """A slim white post with a hanging oil lamp."""
    mb = Mesh()
    for z0, z1, r0, r1 in ((0, 0.35, 0.26, 0.22), (0.35, 3.1, 0.11, 0.075)):
        n = 10
        for i in range(n):
            u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            mb.quad((r0 * math.cos(u), r0 * math.sin(u), z0), (r0 * math.cos(v), r0 * math.sin(v), z0), (r1 * math.cos(v), r1 * math.sin(v), z1), (r1 * math.cos(u), r1 * math.sin(u), z1), STONE)
    pipe(mb, [(0, 0, 3.05), (0, 0, 3.35), (0, -0.25, 3.5), (0, -0.55, 3.42)], 0.03, BRONZE, 6)
    pipe(mb, [(0, -0.55, 3.42), (0, -0.55, 3.12)], 0.01, BRONZE, 4)
    pipe(mb, [(0, -0.55, 3.12), (0, -0.55, 3.0), (0, -0.55, 2.86)], 0.09, BRONZE, 10)
    mb.box(-0.12, 0.12, -0.67, -0.43, 3.10, 3.14, GOLD)
    return mb


def shelter():
    """A family's lean-to: patched cloth on poles, with a mat, against the kerb."""
    rnd = random.Random(5)
    mb = Mesh()
    awning(mb, lambda u, o, z: (u - 1.7, -o, z), 0, 3.4, 2.1, 2.3, rnd)
    for x in (-1.65, 1.65):
        pipe(mb, [(x, 0, 0), (x, 0, 2.15)], 0.04, WOOD, 6)
    mb.box(-1.3, 1.2, -1.9, -0.3, 0.0, 0.03, CLOTH)
    mb.box(-1.25, -0.75, -0.7, -0.35, 0.03, 0.22, CLOTH)
    return mb


PLAIN = 11                                                   # limestone with no painted-on joints: this piece models its own


def noise(shape, cell, rnd):
    """Smooth random bumps, 0 to 1, on a grid of points; cell is their size in grid steps along each side."""
    gy, gx = (int(n / c) + 3 for n, c in zip(shape, cell))
    g = rnd.random((gy, gx))
    y, x = np.arange(shape[0]) / cell[0], np.arange(shape[1]) / cell[1]
    j, i = y.astype(int), x.astype(int)
    fy, fx = (v - v.astype(int) for v in (y, x))
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
    q = lambda a, b: g[np.ix_(j + a, i + b)]  # noqa: E731
    return (q(0, 0) * (1 - fx) + q(0, 1) * fx) * (1 - fy) + (q(1, 0) * (1 - fx) + q(1, 1) * fx) * fy


class Parapet:
    """The balcony wall the first shot rises over. The camera passes within a metre, so every joint, chip and bite is
    real shape: coping stones on two courses, their edges knocked off, one stone cracked through and one half gone.
    The city side faces -Y; the balcony's floor is z = 0 and the wall's top 1.15."""
    X0, X1, TH, TOP, DOWN, STEP = -8.0, 9.0, 0.72, 1.15, -0.75, 0.025

    def build(self, name, mats, _bevel=0):
        rnd = np.random.default_rng(41)
        h, d = self.TH / 2, self.STEP
        prof = [(-h - 0.05, z) for z in np.arange(self.DOWN, 0.80, d)] + [(-h - 0.05 - 0.07, z) for z in np.arange(0.80, self.TOP - 0.03, d)]
        prof += [(y, self.TOP) for y in np.arange(-h - 0.09, h + 0.09, d)]
        prof += [(h + 0.12, z) for z in np.arange(self.TOP - 0.03, 0.80, -d)] + [(h + 0.05, z) for z in np.arange(0.80, -0.05, -d)]
        P = np.array(prof)
        x = np.arange(self.X0, self.X1, d)
        n, m = len(x), len(P)
        N = np.zeros((m, 2))                                    # which way is out, turning at the corners
        N[:, 0] = np.where(P[:, 0] < -h - 0.04, -1, np.where(P[:, 0] > h + 0.04, 1, 0))
        N[:, 1] = np.where(P[:, 1] >= self.TOP - 1e-6, 1, 0)
        for _ in range(3):
            N[1:-1] = (N[:-2] + N[1:-1] * 2 + N[2:]) / 4
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        cope = P[:, 1] > 0.79
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        corner = np.minimum(np.abs(s - s[np.argmax(P[:, 1] >= self.TOP - 1e-6)]), np.abs(s - s[m - 1 - np.argmax(P[::-1, 1] >= self.TOP - 1e-6)]))
        fb = sum(noise((n, m), (c, c), rnd) * w for c, w in ((34, 0.5), (13, 0.28), (5, 0.14), (2.2, 0.08)))
        dent = (fb - 0.5) * 0.030
        gap = np.zeros((n, m))
        shift = np.zeros((n, m, 3))
        for on, size, lo in ((cope, (1.25, 1.9), 3), (~cope, (0.9, 1.5), 7)):    # each stone sits a little out of line with the next
            cuts = [self.X0 - 0.4]
            while cuts[-1] < self.X1:
                cuts.append(cuts[-1] + rnd.uniform(*size))
            cuts = np.array(cuts)
            k = np.searchsorted(cuts, x, side="right") - 1
            wob = noise((n, m), (9, 9), rnd) * 0.010
            near = np.minimum(x - cuts[k], cuts[np.minimum(k + 1, len(cuts) - 1)] - x)[:, None] + wob - 0.005
            gap = np.where(on[None], np.maximum(gap, np.clip(1 - near / 0.016, 0, 1)), gap)
            j = rnd.normal(0, 1, (len(cuts), 4))
            along = (x - cuts[k] - 0.7)[:, None]
            dy = (j[k, 0][:, None] * 0.010 + j[k, 1][:, None] * 0.007 * along)
            dz = (j[k, 2][:, None] * 0.005 + j[k, 3][:, None] * 0.005 * along) * (P[:, 1] > 0.5)
            shift[..., 1] += np.where(on[None], dy, 0)
            shift[..., 2] += np.where(on[None], dz, 0)
        bed = np.clip(1 - np.abs(P[:, 1] - 0.80) / 0.018, 0, 1)[None] * (0.7 + 0.6 * noise((n, m), (20, 20), rnd))
        bed2 = np.clip(1 - np.abs(P[:, 1] - 0.02) / 0.016, 0, 1)[None] * (P[:, 0] < 0)
        gap = np.maximum(np.maximum(gap, bed), bed2)
        edge = noise((n, 1), (11, 1), rnd) * 0.6 + noise((n, 1), (4, 1), rnd) * 0.4
        side = np.where(P[:, 0] < 0, 0, 1)
        other = noise((n, 1), (15, 1), rnd) * 0.6 + noise((n, 1), (5, 1), rnd) * 0.4
        bite = np.where(side[None] == 0, edge, other)
        size = np.clip(bite - 0.50, 0, 1) * 0.42                  # how much of the corner is gone here
        for at, big, sd in ((-3.1, 0.30, 0), (1.35, 0.24, 1), (2.9, 0.34, 0), (6.0, 0.26, 0)):      # and four great bites
            r = np.exp(-((x - at) / (big * 1.25)) ** 4)[:, None] * big
            size = np.maximum(size, r * (side[None] == sd) * (0.75 + 0.5 * noise((n, m), (7, 7), rnd)))
        chip = np.clip(size - corner[None], 0, None) * 0.72
        rough = chip > 0.006
        chip += rough * (noise((n, m), (3.2, 3.2), rnd) - 0.5) * 0.030 + rough * (noise((n, m), (8, 6), rnd) - 0.5) * 0.045
        crack = np.abs(x[:, None] - (4.35 + 0.35 * (s[None] - 1.9) + 0.18 * (noise((n, m), (9, 9), rnd) - 0.5)))       # one stone split right through
        gap = np.maximum(gap, np.clip(1 - crack / 0.010, 0, 1) * cope[None])
        push = dent - gap * 0.035 - np.clip(chip, 0, None)
        V = np.zeros((n, m, 3))
        V[..., 0] = x[:, None]
        V[..., 1] = P[None, :, 0] + N[None, :, 0] * push + shift[..., 1]
        V[..., 2] = P[None, :, 1] + N[None, :, 1] * push + shift[..., 2]
        idx = np.arange(n * m).reshape(n, m)
        F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        mi = np.where(rough[:-1, :-1] | rough[1:, 1:], EDGE, PLAIN).reshape(-1)
        k0 = n * m
        extra = Mesh()
        extra.box(self.X0, self.X1, h, 5.2, -0.45, 0.0, FLOOR)          # the balcony it guards
        extra.box(self.X0, self.X1, -h - 0.05, 5.2, self.DOWN - 0.35, self.DOWN, STONE)
        for u in np.arange(self.X0 + 1.2, self.X1, 2.6):                 # and what carries it
            for q in range(4):
                extra.box(u - 0.38, u + 0.38, -h + 0.25 + 0.62 * q, 5.2, self.DOWN - 0.35 - 0.62 * (q + 1), self.DOWN - 0.35 - 0.62 * q, STONE)
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in V.reshape(-1, 3)] + list(extra.v), [], [tuple(int(i) for i in f) for f in F] + [tuple(i + k0 for i in f) for f in extra.f])
        for mt in mats:
            me.materials.append(mt)
        me.polygons.foreach_set("material_index", list(int(i) for i in mi) + list(extra.m))
        me.polygons.foreach_set("use_smooth", [True] * len(F) + [False] * len(extra.f))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


PIECES = {**{f"SM_CI_House_{c}": (lambda k=i: house(200 + 7 * k, (1, 1, 0.8, 1.25, 1, 1.6, 0.8, 1.35)[k])) for i, c in enumerate("ABCDEFGH")},
          "SM_CI_Cart": cart, "SM_CI_Rubble_A": lambda: rubble(1), "SM_CI_Rubble_B": lambda: rubble(2, 2.6, 60), "SM_CI_Rubble_C": lambda: rubble(3, 0.9, 20),
          "SM_CI_Baskets": baskets, "SM_CI_Trough": trough, "SM_CI_LampPost": lamp_post, "SM_CI_Shelter": shelter,
          "SM_CI_Parapet": Parapet}


def main():
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    mats = preview_materials()
    mats.append(bpy.data.materials.new("M_MO_LimestonePlain"))
    objs = {}
    for n, fn in PIECES.items():
        o = fn().build(n, mats, 0)
        o.modifiers.clear()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES_ONLY")
        bm.to_mesh(o.data)
        print(f"{n}: {len(bm.faces)} triangles, size {tuple(round(v, 1) for v in o.dimensions)}")
        bm.free()
        objs[n] = o
    if "--export" in sys.argv:
        for o in objs.values():
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, o.name + ".fbx"), use_selection=True, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
        print("exported to", DIR)
    if "--preview" in sys.argv:
        for i, (n, o) in enumerate(objs.items()):
            if "House" in n:
                o.location = (-54 + 31 * (i % 4), 34 * (i // 4), 0)
            else:
                o.location = (-19 + 5.2 * (i - 8), -19, 0)
        sc = bpy.context.scene
        bpy.ops.mesh.primitive_plane_add(size=400)
        w = bpy.data.worlds.new("w")
        sc.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.40, 0.44, 1)
        L = bpy.data.lights.new("s", "SUN")
        L.energy, L.angle, L.color = 2.2, 0.15, (1, 0.78, 0.66)
        lo = bpy.data.objects.new("s", L)
        lo.rotation_euler = (1.0, 0, -0.9)
        sc.collection.objects.link(lo)
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
        cam.location, cam.data.lens = (0, -62, 19), 30
        cam.rotation_euler = (Vector((-4, 6, 5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 20, True
        sc.render.resolution_x, sc.render.resolution_y = 1400, 700
        sc.render.filepath = os.path.join(DIR, "preview.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

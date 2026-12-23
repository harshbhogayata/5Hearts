"""The lived-in half of old Mahanagar: ten city houses with real rooms behind their openings, and the plaza's clutter.

Every house is a small relation of the gates (owner, 23 December 2026: the first ones looked like a modern city). Its
walls lean in and spread at the foot, stone ribs climb them and sweep on up a hollow-backed roof to a short flue, where
the bird's warm air once came out. Openings are tall, narrow and few, or stand behind stone slats. No box blocks, no
rows of windows, no balconies, no pipes. The famine shows in what nobody has had the strength to mend: cracked ribs,
patched awnings, empty carts. Nothing ornate, nothing medieval, no round arches.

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
from machine_kit import bar, pipe  # noqa: E402
from mahanagar_old_kit import (BRONZE, CLOTH, DARK, EDGE, FLOOR, GOLD, PLASTER, SHADE, STONE, WOOD, Mesh, preview_materials)  # noqa: E402

DIR = os.path.join(OUT, "city_kit")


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


def slats(mb, at, c, hw, lo, hi):
    """A screen of upright stone slats: once the glow of the warm rooms came out between them."""
    n = max(2, int(2 * hw / 0.27))
    for i in range(1, n):
        u = c - hw + 2 * hw * i / n
        lump(mb, at, u - 0.045, u + 0.045, -0.26, -0.10, lo, hi, STONE)


def doorway(mb, at, c, hw, hi):
    """A small gate: a flat lintel on two slim ribs that spread at the foot."""
    for sx in (-1, 1):
        prev = None
        for k in range(8):
            z = -0.4 + (hi + 0.55) * k / 7
            f = max(0.0, 1 - max(z, 0) / (hi * 0.62)) ** 2.3
            u, o = c + sx * (hw + 0.13 + 0.55 * f), 0.22 + 0.42 * f
            cur = [at(u - 0.15, 0, z), at(u - 0.15, o, z), at(u + 0.15, o, z), at(u + 0.15, 0, z)]
            if prev:
                for q in range(3):
                    mb.quad(prev[q], prev[q + 1], cur[q + 1], cur[q], STONE)
            prev = cur
    lump(mb, at, c - hw - 0.34, c + hw + 0.34, 0.0, 0.30, hi, hi + 0.34, STONE)


def cell(mb, cx, cy, hx, hy, floors, rnd, roof="sweep", lean=0.07, n=12, rise=None, flue=None, m=PLASTER, open_=0.62, storey=3.3, doors=(0,), cracked=0.12):
    """One room-stack of a house: a rounded plan, leaning walls between ribs, and a roof that sweeps up to its flue or
    lies flat with a low vent in it. Returns the height of the eaves."""
    H = floors * storey + 0.5
    R = min(hx, hy)
    rise = rise if rise is not None else R * rnd.uniform(0.34, 0.56)
    pw = lambda c, h: h * math.copysign(abs(c) ** (2 / 4.6), c)  # noqa: E731
    P = [(pw(math.cos(t), hx), pw(math.sin(t), hy)) for t in (-math.pi / 2 + (i - 0.5) * 2 * math.pi / n for i in range(n))]
    k = lambda z: 1 - lean * max(0.0, z) / H  # noqa: E731
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]
        L = math.dist(A, B)
        nx, ny = (B[1] - A[1]) / L, -(B[0] - A[0]) / L

        def at(u, o, z, A=A, B=B, L=L, nx=nx, ny=ny):
            t, q = u / L, k(z)
            return (cx + (A[0] + (B[0] - A[0]) * t) * q + nx * o, cy + (A[1] + (B[1] - A[1]) * t) * q + ny * o, z)

        for f in range(floors):
            z0, z1 = f * storey, (f + 1) * storey + (0.5 if f == floors - 1 else 0)
            holes, kinds, c = [], [], L / 2 + rnd.uniform(-0.08, 0.08) * L
            if f == 0 and (i in doors or rnd.random() < 0.06) and L > 1.9:
                holes.append((L / 2, 0.55, 0.10, 2.35))
                kinds.append("door")
            elif L > 1.5 and rnd.random() < open_ * (0.55 if f == 0 else 1.0):
                q = rnd.random()
                if q < 0.30 and L > 2.6:                                     # a screened opening
                    lo = z0 + rnd.uniform(0.7, 1.1)
                    holes.append((c, min(0.85, L * 0.27), lo, lo + rnd.uniform(1.3, 1.7)))
                    kinds.append("screen")
                else:                                                         # one tall slit, or two, or three stepping up
                    many = 1 if L < 2.6 else rnd.choice((1, 1, 2, 2, 3))
                    lo, h, step = z0 + rnd.uniform(0.45, 0.8), rnd.uniform(1.7, 2.15), rnd.choice((0, 0, 0.22, -0.22))
                    for j in range(many):
                        o = (j - (many - 1) / 2)
                        holes.append((c + o * 0.80, 0.19, lo + o * step, lo + o * step + h))
                        kinds.append("slit")
            wall(mb, at, L, z0 if f else -2.0, z1, holes, m, rnd, 0.55)
            for (c_, hw, lo, hi), kind in zip(holes, kinds):
                if kind == "door":
                    doorway(mb, at, c_, hw, hi)
                elif kind == "screen":
                    slats(mb, at, c_, hw, lo, hi)
                    lump(mb, at, c_ - hw - 0.2, c_ + hw + 0.2, 0.0, 0.14, hi, hi + 0.26, STONE)
                    lump(mb, at, c_ - hw - 0.12, c_ + hw + 0.12, 0.0, 0.16, lo - 0.14, lo, STONE)
    # the roof
    rf = 0.19 + 0.42 / R
    fl = flue if flue is not None else rnd.uniform(0.5, 1.7)
    scale = lambda q: 1 - q * (1 - rf)  # noqa: E731
    top = lambda q: H + 0.32 + rise * q ** 2.3  # noqa: E731
    ring = lambda sc, z: [(cx + x * sc, cy + y * sc, z) for x, y in P]  # noqa: E731
    e = k(H)

    def band(a, b, mat):
        for i in range(n):
            j = (i + 1) % n
            mb.quad(a[i], a[j], b[j], b[i], mat)

    lip = 1 + 0.34 / R
    band(ring(e, H - 0.02), ring(e * lip, H + 0.10), STONE)
    band(ring(e * lip, H + 0.10), ring(e * lip, H + 0.32), EDGE)
    steps = 7
    if roof == "sweep":
        prev = ring(e * lip, H + 0.32)
        for q in range(1, steps + 1):
            cur = ring(e * scale(q / steps), top(q / steps))
            band(prev, cur, m)
            prev = cur
        z = top(1)
        a, b = ring(e * rf, z), ring(e * rf * 0.86, z + fl)
        band(a, b, m)
        band(b, ring(e * rf * 1.12, z + fl + 0.04), EDGE)
        band(ring(e * rf * 1.12, z + fl + 0.04), ring(e * rf * 1.12, z + fl + 0.30), EDGE)
        band(ring(e * rf * 1.12, z + fl + 0.30), ring(e * rf * 0.72, z + fl + 0.30), EDGE)
        mb.poly(ring(e * rf * 0.72, z + fl + 0.12), DARK)
    else:
        band(ring(e * lip, H + 0.32), ring(e * lip * 0.93, H + 0.95), m)                # the edge leans in, like the walls
        band(ring(e * lip * 0.93, H + 0.95), ring(e * lip * 0.93 - 0.35 / R, H + 0.95), EDGE)
        band(ring(e * lip * 0.93 - 0.35 / R, H + 0.95), ring(e * lip * 0.93 - 0.37 / R, H + 0.2), m)
        mb.poly(ring(e * lip * 0.93 - 0.37 / R, H + 0.2), FLOOR)
        vx, vy, r0 = cx + rnd.uniform(-0.25, 0.25) * hx, cy + rnd.uniform(-0.1, 0.3) * hy, min(1.7, R * 0.3)
        prev = None                                                           # the vent, a tiny riser
        for r, z in ((r0 * 1.5, 0.2), (r0 * 0.95, 0.55), (r0 * 0.62, 1.2), (r0 * 0.45, 2.1), (r0 * 0.40, 2.9)):
            cur = [(vx + r * math.cos(2 * math.pi * i / 8), vy + r * math.sin(2 * math.pi * i / 8), H + z) for i in range(8)]
            if prev:
                for i in range(8):
                    mb.quad(prev[i], prev[(i + 1) % 8], cur[(i + 1) % 8], cur[i], m)
            prev = cur
        mb.poly(prev, DARK)
        for _ in range(rnd.randint(0, 2)):                                     # water jars, long dry
            jar(mb, cx + rnd.uniform(-0.55, 0.55) * hx, cy - rnd.uniform(0.2, 0.55) * hy, H + 0.2, rnd)
    # the ribs: up the wall, and on over the roof
    for i, (x, y) in enumerate(P):
        d = math.hypot(x, y)
        ux, uy = x / d, y / d
        w0 = rnd.uniform(0.17, 0.24)
        path = []
        for j in range(12):
            z = -2.0 + (H + 2.3) * j / 11
            g = max(0.0, 1 - max(z, 0) / min(6.5, H * 0.72)) ** 2.6
            path.append((d * k(z) - 0.12, d * k(z) + 0.24 + min(1.5, R * 0.25) * g, z, w0 + 0.12 * g))
        if roof == "sweep":
            stop = steps if rnd.random() > cracked else rnd.randint(1, 4)      # some have lost their upper half
            path += [(d * e * scale(q / steps) * (1.0 if q else lip) - 0.05, d * e * scale(q / steps) + 0.30, top(q / steps) + (0.24 if q else 0.1), w0 * (1 - 0.35 * q / steps)) for q in range(1, stop + 1)]
            if stop == steps:
                path.append((d * e * rf * 0.9, d * e * rf + 0.22, top(1) + fl * rnd.uniform(0.75, 1.25), w0 * 0.6))
        else:
            path.append((d * e * lip * 0.95, d * e * lip + 0.16, H + 0.30, w0))
        prev = None
        for r0, r1, z, w in path:
            cur = [(cx + ux * r + -uy * s, cy + uy * r + ux * s, z) for r, s in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
            if prev:
                for q in range(3):
                    mb.quad(prev[q], prev[q + 1], cur[q + 1], cur[q], STONE)
            prev = cur
        mb.quad(*prev, EDGE)
    return H


def jar(mb, x, y, z, rnd):
    r, h, n = rnd.uniform(0.35, 0.6), rnd.uniform(0.7, 1.2), 10
    prof = [(r * 0.7, 0), (r, h * 0.35), (r * 0.95, h * 0.75), (r * 0.6, h), (r * 0.62, h + 0.06), (0.02, h + 0.04)]
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        for i in range(n):
            u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            mb.quad((x + ra * math.cos(u), y + ra * math.sin(u), z + za), (x + ra * math.cos(v), y + ra * math.sin(v), z + za),
                    (x + rb * math.cos(v), y + rb * math.sin(v), z + zb), (x + rb * math.cos(u), y + rb * math.sin(u), z + zb), STONE)


def yard(mb, x0, x1, y0, y1, h, rnd):
    """A low leaning wall round a yard, with a gap to walk in by."""
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 4]
        L = math.dist((ax, ay), (bx, by))
        ux, uy = (bx - ax) / L, (by - ay) / L
        at = lambda u, o, z: (ax + ux * u + uy * o, ay + uy * u - ux * o, z)  # noqa: E731, B023
        u = 0.0
        while u < L - 0.1:
            w = min(L - u, rnd.uniform(1.6, 3.2))
            if not (i == 0 and u < L / 2 < u + w):
                lump(mb, at, u, u + w, -0.38, 0.0, -1.5, h * (1 if rnd.random() < 0.85 else rnd.uniform(0.3, 0.8)), PLASTER)
            u += w


def house(kind):
    """The ten houses. The street is toward -Y."""
    rnd = random.Random("old city " + kind)
    mb = Mesh()
    if kind == "A":                                                            # a family house with one good roof, and a yard
        cell(mb, 2.2, 0, 6.3, 5.6, 2, rnd, n=12)
        cell(mb, -6.6, 0.8, 3.4, 4.4, 1, rnd, "flat", n=8)
        awning(mb, lambda u, o, z: (-9.4 + u, -3.8 - o, z), 0, 4.0, 2.5, 1.7, rnd)
    elif kind == "B":                                                          # two roofs of different height, grown together
        cell(mb, -3.6, 0.3, 5.5, 5.9, 3, rnd, n=12)
        cell(mb, 5.6, -0.2, 4.7, 5.2, 2, rnd, n=10)
    elif kind == "C":                                                          # one long low roof with a walled yard beside it
        cell(mb, -2.4, 0, 6.6, 5.2, 1, rnd, n=12, rise=2.7, flue=1.4)
        yard(mb, 4.4, 9.4, -4.8, 4.8, 2.1, rnd)
        jar(mb, 7.4, 2.6, 0, rnd)
    elif kind == "D":                                                          # tall and narrow
        cell(mb, 0.6, 0, 5.2, 4.9, 4, rnd, n=10, lean=0.15, rise=3.0, flue=1.8)
        cell(mb, -7.0, 0.4, 3.0, 3.8, 1, rnd, n=8)
        cell(mb, 7.6, 0.3, 2.6, 3.7, 2, rnd, "flat", n=8)
    elif kind == "E":                                                          # a long house with two flues
        cell(mb, -5.9, 0, 5.9, 6.0, 2, rnd, n=12)
        cell(mb, 5.6, 0.2, 6.2, 5.8, 2, rnd, n=12, rise=2.4)
        cell(mb, -0.2, -3.8, 2.4, 2.2, 1, rnd, "flat", n=8)
    elif kind == "F":                                                          # three stacks climbing
        cell(mb, -5.8, 0.4, 4.9, 5.6, 4, rnd, n=12, lean=0.10)
        cell(mb, 2.0, 0.2, 4.3, 5.4, 3, rnd, n=10)
        cell(mb, 8.2, -0.2, 3.1, 4.8, 1, rnd, "flat", n=8)
    elif kind == "G":                                                          # the smallest: one room above another
        cell(mb, 0, 0, 5.2, 5.2, 2, rnd, n=10, rise=2.3)
    elif kind == "I":                                                          # squeezed in between, so it could only go up
        cell(mb, 0, 0, 3.9, 4.2, 4, rnd, n=8, lean=0.16, rise=2.0, flue=1.2)
    elif kind == "J":                                                          # one flat-roofed room with cloth over the door
        cell(mb, 0, 0.3, 4.9, 4.3, 1, rnd, "flat", n=10)
        awning(mb, lambda u, o, z: (-2.6 + u, -4.2 - o, z), 0, 5.2, 2.7, 1.9, rnd)
    else:                                                                      # H: a broad terrace house, people once slept on its roof
        cell(mb, -1.9, 0, 7.4, 6.0, 3, rnd, "flat", n=14, lean=0.09)
        cell(mb, 7.6, 0.6, 3.6, 4.6, 2, rnd, n=8)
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


PIECES = {**{f"SM_CI_House_{c}": (lambda c=c: house(c)) for c in "ABCDEFGHIJ"},
          "SM_CI_Cart": cart, "SM_CI_Rubble_A": lambda: rubble(1), "SM_CI_Rubble_B": lambda: rubble(2, 2.6, 60), "SM_CI_Rubble_C": lambda: rubble(3, 0.9, 20),
          "SM_CI_Baskets": baskets, "SM_CI_Trough": trough, "SM_CI_LampPost": lamp_post, "SM_CI_Shelter": shelter,
          "SM_CI_Parapet": Parapet}


def finish_and_export(pieces, mats, folder, export):
    """Build every piece, cut it into triangles, and write one FBX each."""
    os.makedirs(folder, exist_ok=True)
    objs = {}
    for n, fn in pieces.items():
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
    if export:
        for o in objs.values():
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=os.path.join(folder, o.name + ".fbx"), use_selection=True, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
        print("exported to", folder)
    return objs


def preview_row(folder, eye, look, mm, size=(1400, 700)):
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=900)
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
    cam.location, cam.data.lens, cam.data.clip_end = eye, mm, 3000
    cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 20, True
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = os.path.join(folder, "preview.png")
    bpy.ops.render.render(write_still=True)


def main():
    reset_scene()
    mats = preview_materials()
    mats.append(bpy.data.materials.new("M_MO_LimestonePlain"))
    objs = finish_and_export(PIECES, mats, DIR, "--export" in sys.argv)
    if "--preview" in sys.argv:
        for i, (n, o) in enumerate(objs.items()):
            o.location = (-54 + 27 * (i % 5), 34 * (i // 5), 0) if "House" in n else (-19 + 5.2 * (i - 10), -19, 0)
        preview_row(DIR, (0, -66, 24), (-4, 8, 5), 30)


if __name__ == "__main__":
    main()

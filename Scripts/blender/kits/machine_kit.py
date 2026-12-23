"""The prologue's ancient machine, rough version: four bronze rings and old glass round a needle.

It's 105 metres across and stands in the pit under the plaza's doors. Every ring is its own piece, centred on
its own axle, so Unreal can turn them one inside another; the needle, the legs, the shaft with its lifting
columns and the beam are separate too. Measurements live in Scripts/machine_layout.py. Everything a person
touches is at true size: the rail is 1.1 m high, the walkway 2.2 m wide, the steps 18 cm.

    python3 Scripts/blender/kits/machine_kit.py --preview     # a test picture from A2's camera
    python3 Scripts/blender/kits/machine_kit.py --export      # FBX per piece, in Renders/blender/machine_kit/
"""
import math
import os
import random
import sys

import bpy  # noqa: I001
import bmesh  # noqa: I001
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import machine_layout as ml  # noqa: E402
from fh_common import OUT, reset_scene  # noqa: E402
from mahanagar_old_kit import Mesh  # noqa: E402

DIR = os.path.join(OUT, "machine_kit")
BRONZE, WORN, GLASS, IRON, BEAM, STONE, DARK, DUST = range(8)
NAMES = ["M_MA_Bronze", "M_MA_Worn", "M_MA_Glass", "M_MA_Iron", "M_MA_Beam", "M_MO_LimestoneRecess", "M_MO_Interior", "M_MA_Dust"]
D = math.radians


class Built(Mesh):
    """Big castings here, small fittings in .fine: only the castings get their edges rounded and rubbed bright."""

    def __init__(self):
        super().__init__()
        self.fine = Mesh()


def fine(mb):
    return getattr(mb, "fine", mb)


def cylp(r, a, z):
    return (r * math.cos(a), r * math.sin(a), z)


def lathe(mb, prof, m, a0=0.0, a1=2 * math.pi, n=360, ends=False):
    """Turn a closed (radius, z) outline round the middle. Listed anticlockwise seen with radius to the right."""
    k = len(prof)
    for i in range(n):
        u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        for j in range(k):
            (r0, z0), (r1, z1) = prof[j], prof[(j + 1) % k]
            mm = m[j] if isinstance(m, (list, tuple)) else m
            mb.quad(cylp(r0, u, z0), cylp(r0, v, z0), cylp(r1, v, z1), cylp(r1, u, z1), mm)
    if ends:
        m0 = m[0] if isinstance(m, (list, tuple)) else m
        mb.poly([cylp(r, a0, z) for r, z in prof], m0)
        mb.poly([cylp(r, a1, z) for r, z in reversed(prof)], m0)


def frame(a, b, up=(0, 0, 1)):
    d = (Vector(b) - Vector(a)).normalized()
    s = d.cross(Vector(up))
    s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    return d, s, s.cross(d)


def rod(mb, a, b, ra, rb, m, n=16, caps=True):
    d, s, t = frame(a, b)
    a, b = Vector(a), Vector(b)
    p = [[tuple(o + r * (math.cos(2 * math.pi * i / n) * s + math.sin(2 * math.pi * i / n) * t)) for i in range(n)] for o, r in ((a, ra), (b, rb))]
    for i in range(n):
        j = (i + 1) % n
        mb.quad(p[0][j], p[0][i], p[1][i], p[1][j], m)
    if caps:
        mb.poly(p[0], m)
        mb.poly(p[1][::-1], m)


def bar(mb, a, b, wa, ha, wb, hb, m, up=(0, 0, 1)):
    """A straight beam with a rectangular section."""
    d, s, t = frame(a, b, up)
    a, b = Vector(a), Vector(b)
    p = [[tuple(o + sx * w / 2 * s + sz * h / 2 * t) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o, w, h in ((a, wa, ha), (b, wb, hb))]
    for i in range(4):
        j = (i + 1) % 4
        mb.quad(p[0][i], p[0][j], p[1][j], p[1][i], m)
    mb.poly(p[0][::-1], m)
    mb.poly(p[1], m)


def rivet(mb, p, nrm, r=0.11, h=0.07, m=BRONZE):
    mb = fine(mb)
    n = Vector(nrm).normalized()
    s = n.cross(Vector((0, 0, 1)))
    s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0))
    t = n.cross(s)
    p = Vector(p)
    lo = [tuple(p + r * (math.cos(k * math.pi / 3) * s + math.sin(k * math.pi / 3) * t)) for k in range(6)]
    hi = [tuple(p + h * n + 0.6 * r * (math.cos(k * math.pi / 3) * s + math.sin(k * math.pi / 3) * t)) for k in range(6)]
    for k in range(6):
        mb.quad(lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k], m)
    mb.poly(hi, m)


def pipe(mb, pts, r, m, n=8):
    """A round pipe or cable along a line of points."""
    mb = fine(mb)
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = d.cross(Vector((0, 0, 1)))
        s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0))
        t = s.cross(d)
        rings.append([tuple(p + r * (math.cos(2 * math.pi * k / n) * s + math.sin(2 * math.pi * k / n) * t)) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            mb.quad(a[j], a[k], b[k], b[j], m)
    mb.poly(rings[0], m)
    mb.poly(rings[-1][::-1], m)


def sag(a, b, drop, n=16):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, k / n) - Vector((0, 0, drop * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]


def chain(mb, a, b, drop, link=0.46, thick=0.055, m=IRON):
    """A real chain: oval links, each a quarter turn from the last, hanging between two points."""
    mb = fine(mb)
    pts = sag(a, b, drop, 60)
    run, at, k = 0.0, [], 0
    total = sum((q - p).length for p, q in zip(pts, pts[1:]))
    count = max(2, int(total / (link * 0.74)))
    seg, acc = 0, 0.0
    for k in range(count):
        want = (k + 0.5) * total / count
        while seg < len(pts) - 2 and acc + (pts[seg + 1] - pts[seg]).length < want:
            acc += (pts[seg + 1] - pts[seg]).length
            seg += 1
        d = pts[seg + 1] - pts[seg]
        at.append((pts[seg] + d.normalized() * (want - acc), d.normalized()))
    for k, (c, d) in enumerate(at):
        s = d.cross(Vector((0, 0, 1)))
        s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0))
        t = s.cross(d)
        if k % 2:
            s, t = t, -s
        U, V, hl, hw = 12, 5, link / 2 - thick, link * 0.30
        grid = []
        for u in range(U):
            a_ = 2 * math.pi * u / U
            ex, ey = math.cos(a_), math.sin(a_)
            mid = c + d * (ex * hw + math.copysign(hl - hw, ex) * (abs(ex) > 0.1)) + s * (ey * hw)
            out = (d * ex + s * ey).normalized()
            grid.append([tuple(mid + out * thick * math.cos(2 * math.pi * v / V) + t * thick * math.sin(2 * math.pi * v / V)) for v in range(V)])
        for u in range(U):
            for v in range(V):
                w, x = (u + 1) % U, (v + 1) % V
                mb.quad(grid[u][v], grid[w][v], grid[w][x], grid[u][x], m)


def wheel(mb, c, axis, r=0.42, m=WORN):
    """A valve's hand wheel, sized for two hands."""
    c, d = Vector(c), Vector(axis).normalized()
    s = d.cross(Vector((0, 0, 1)))
    s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0))
    t = s.cross(d)
    p = [c + r * (math.cos(2 * math.pi * k / 16) * s + math.sin(2 * math.pi * k / 16) * t) for k in range(17)]
    pipe(mb, p, 0.035, m, 6)
    for k in range(0, 16, 4):
        pipe(mb, [c, p[k]], 0.025, m, 5)
    pipe(mb, [c - d * 0.5, c + d * 0.06], 0.06, IRON, 8)


def ladder(mb, a, b, side, out, m=IRON):
    """Rungs 30 cm apart, 45 cm wide."""
    a, b, side, out = Vector(a), Vector(b), Vector(side).normalized(), Vector(out).normalized()
    for s in (-1, 1):
        pipe(mb, [a + side * s * 0.23 + out * 0.2, b + side * s * 0.23 + out * 0.2], 0.03, m, 5)
    n = int((b - a).length / 0.30)
    for k in range(1, n):
        p = a.lerp(b, k / n) + out * 0.2
        pipe(mb, [p - side * 0.23, p + side * 0.23], 0.018, WORN, 4)
        if k % 8 == 4:
            for s in (-1, 1):
                pipe(mb, [p + side * s * 0.23, p + side * s * 0.23 - out * 0.22], 0.025, m, 4)


def fittings(mb, i, rnd):
    """What generations of engineers have bolted on: pipes, junction boxes, valves, hatches, cleats and hanging chains."""
    g = ml.RINGS[i]
    R, w, h = g["R"], g["w"], g["h"]
    o, q, t = w / 2, 0.75 - 0.08 * i, h / 2
    for sg, lines in ((1, (0.62, 0.36, -0.30, -0.68)), (-1, (0.55, -0.50))):
        for zf in lines:
            a, end = rnd.uniform(0, 0.4), 2 * math.pi
            r = rnd.choice((0.055, 0.085, 0.13))
            rr = R + sg * (o - q + 0.10 + r + (0.0 if abs(zf) > 0.4 else 0.06))
            m = rnd.choice((IRON, BRONZE, WORN, IRON))
            while a < end - 0.15:
                b = min(end - 0.02, a + rnd.uniform(0.35, 1.5))
                z = zf * t + rnd.uniform(-0.15, 0.15)
                n = max(4, int((b - a) * R / 1.1))
                dip = lambda k: 0.03 * math.sin(k * 0.9)  # noqa: E731
                pts = [cylp(rr, a + (b - a) * k / n, z + dip(k)) for k in range(n + 1)]
                pipe(mb, pts, r, m, 8 if r > 0.07 else 6)
                for k in range(1, n, 2):                                 # straps holding it to the web
                    p = Vector(pts[k])
                    u = Vector(cylp(1, a + (b - a) * k / n, 0)) * sg
                    bar(fine(mb), p - Vector((0, 0, r + 0.10)) - u * r, p + Vector((0, 0, r + 0.10)) - u * r, 0.09, 2 * r + 0.10, 0.09, 2 * r + 0.10, IRON, u)
                e = Vector(pts[-1])                                      # it ends in a box, often with a valve
                u = Vector(cylp(1, b, 0)) * sg
                s = Vector((-u.y, u.x, 0))
                bw, bh, bd = rnd.uniform(0.5, 1.1), rnd.uniform(0.5, 0.9), rnd.uniform(0.30, 0.5)
                bar(mb, e - u * (0.1 + r), e + u * bd, bw, bh, bw, bh, rnd.choice((BRONZE, IRON)))
                for x in (-1, 1):
                    for y in (-1, 1):
                        rivet(mb, e + u * bd + s * x * bw * 0.38 + Vector((0, 0, y * bh * 0.38)), u, 0.05, 0.035, WORN)
                if rnd.random() < 0.6:
                    wheel(mb, e + u * (bd + 0.38), u, rnd.uniform(0.28, 0.45))
                a = b + rnd.uniform(0.02, 0.25)
    n = (72, 56, 40, 26)[i]                                              # on top: hatches, cleats, tread plates
    for k in range(n):
        a = 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / n
        c = Vector(cylp(R + rnd.uniform(-0.6, 0.6) * o * 0.8, a, t))
        u, up = Vector(cylp(1, a, 0)), Vector((0, 0, 1))
        s = Vector((-u.y, u.x, 0))
        kind = rnd.random()
        if kind < 0.40:
            L, W = rnd.uniform(0.5, 1.0), rnd.uniform(0.45, 0.8)
            bar(mb, c - s * L, c + s * L, W * 2, 0.16, W * 2, 0.16, rnd.choice((BRONZE, IRON, WORN)))
            for x in (-0.85, 0, 0.85):
                for y in (-0.8, 0.8):
                    rivet(mb, c + s * L * x + u * W * y + up * 0.08, up, 0.05, 0.035, WORN)
            pipe(mb, [c + s * -0.14 + up * 0.08, c + s * -0.14 + up * 0.2, c + s * 0.14 + up * 0.2, c + s * 0.14 + up * 0.08], 0.02, WORN, 5)
        elif kind < 0.72:
            for x in (-0.3, 0.3):
                pipe(mb, [c + s * x, c + s * x + up * 0.42], 0.09, IRON, 8)
            pipe(mb, [c - s * 0.62 + up * 0.40, c + s * 0.62 + up * 0.40], 0.075, WORN, 8)
        else:
            for x in range(6):
                p = c + s * (x - 2.5) * 0.28
                bar(fine(mb), p - u * 0.8 + up * 0.02, p + u * 0.8 + up * 0.02, 0.07, 0.05, 0.07, 0.05, WORN)
    if i == 0:                                                           # a cast border of upright flutes along the middle band
        n = 840
        for k in range(n):
            a = 2 * math.pi * k / n
            if k % 7 == 6:
                continue
            bar(fine(mb), cylp(R + o - 0.17, a, -0.36), cylp(R + o - 0.17, a, 0.36), 0.15, 0.10, 0.15, 0.10, BRONZE, cylp(1, a, 0))
    for k in range((14, 9, 6, 0)[i]):                                    # loops of chain under the rim
        a = 2 * math.pi * (k + rnd.uniform(0, 0.6)) / (14, 9, 6, 1)[i]
        b = a + rnd.uniform(5.0, 11.0) / R
        r = R + rnd.choice((-1, 1)) * o * 0.75
        chain(mb, cylp(r, a, -t - 0.05), cylp(r, b, -t - 0.05), rnd.uniform(1.2, 3.4), rnd.choice((0.40, 0.55)), rnd.choice((0.045, 0.06)))
        for e in (a, b):
            bar(mb, cylp(r, e, -t + 0.1), cylp(r, e, -t - 0.28), 0.34, 0.3, 0.2, 0.2, IRON, cylp(1, e, 0))


def ring(i):
    """One ring: a cast bronze channel in bolted lengths, ribbed on both faces, with its glass and its axle."""
    g = ml.RINGS[i]
    R, w, h = g["R"], g["w"], g["h"]
    rnd = random.Random(40 + i)
    mb = Built()
    o, q, t = w / 2, 0.75 - 0.08 * i, h / 2
    side = [(o, -t), (o, -t + 1.0), (o - q, -t + 1.35), (o - q, -0.75), (o - 0.2, -0.5), (o - 0.2, 0.5), (o - q, 0.75), (o - q, t - 1.35), (o, t - 1.0), (o, t)]
    prof = [(R + x, z) for x, z in side] + [(R - x, z) for x, z in reversed(side)]
    mt = [BRONZE] * len(prof)
    for k in (0, 4, 8, 9, 10, 14, 18):
        mt[k] = WORN if k in (9,) or (k in (4, 14) and i % 2 == 0) else BRONZE
    lathe(mb, prof, mt, n=360)
    # bolted collars where the cast lengths meet; none of the gaps are quite even
    n = (24, 20, 16, 12)[i]
    marks = [2 * math.pi * k / n + rnd.uniform(-0.012, 0.012) for k in range(n)]
    for a in marks:
        d = rnd.uniform(0.85, 1.25) / R
        e = 0.24
        lathe(mb, [(R + o + e, -t - e), (R + o + e, t + e), (R - o - e, t + e), (R - o - e, -t - e)], BRONZE, a - d, a + d, 6, True)
        for s in (-1, 1):
            for z in [v * t * 0.86 for v in (-1, -0.6, -0.2, 0.2, 0.6, 1)]:
                b = a + s * d * 0.62
                rivet(mb, cylp(R + o + e, b, z), cylp(1, b, 0), 0.17, 0.13, WORN if rnd.random() < 0.3 else BRONZE)
                rivet(mb, cylp(R - o - e, b, z), cylp(-1, b, 0), 0.17, 0.13)
    # ribs across the hollow faces, with a riveted patch here and there
    m = int(2 * math.pi * R / 2.6)
    for k in range(m):
        a = 2 * math.pi * k / m
        d = 0.11 / R
        for sg in (1, -1):
            for z0, z1 in ((-t + 1.2, -0.6), (0.6, t - 1.2)):
                r0, r1 = R + sg * (o - q - 0.05), R + sg * (o - 0.12)
                lathe(mb, [(max(r0, r1), z0), (max(r0, r1), z1), (min(r0, r1), z1), (min(r0, r1), z0)], BRONZE, a - d, a + d, 1, True)
        if rnd.random() < 0.10:
            z0, z1 = (0.7, t - 1.3) if rnd.random() < 0.5 else (-t + 1.3, -0.7)
            b0, b1 = a + 0.25 / R, a + 2.35 / R
            r0 = R + o - 0.3
            lathe(mb, [(r0 + 0.07, z0), (r0 + 0.07, z1), (r0, z1), (r0, z0)], WORN if rnd.random() < 0.5 else IRON, b0, b1, 3, True)
            for u in range(5):
                for z in (z0 + 0.18, z1 - 0.18):
                    b = b0 + (b1 - b0) * (0.08 + 0.84 * u / 4)
                    rivet(mb, cylp(r0 + 0.07, b, z), cylp(1, b, 0), 0.07, 0.05)
    m = int(2 * math.pi * R / 0.62)
    for k in range(m):
        a = 2 * math.pi * k / m
        for z in (t - 0.5, -t + 0.5):
            rivet(mb, cylp(R + o, a, z), cylp(1, a, 0))
            rivet(mb, cylp(R - o, a, z), cylp(-1, a, 0))
    # the axle it turns on, reaching out to the ring that carries it
    if i:
        p = ml.RINGS[i - 1]
        outer = p["R"] - p["w"] / 2 + 0.4
        for sg in (0, math.pi):
            a = D(g["axis"]) + sg
            u = Vector(cylp(1, a, 0))
            rod(mb, u * (R + o - q), u * outer, 1.15, 1.15, WORN, 28)
            for r0, r1, rr in ((R + o - q, R + o + 0.55, 2.35), (outer - 1.0, outer - 0.1, 2.35), ((R + o + outer) / 2 - 0.3, (R + o + outer) / 2 + 0.3, 1.5)):
                rod(mb, u * r0, u * r1, rr, rr, BRONZE, 28)
            s = Vector((-u.y, u.x, 0))
            for k in range(10):
                b = 2 * math.pi * k / 10
                for rr, dr in ((R + o + 0.55, 1), (outer - 1.0, -1)):
                    rivet(mb, u * rr + 1.9 * (math.cos(b) * s + math.sin(b) * Vector((0, 0, 1))), u * dr, 0.18, 0.16)
    fittings(mb, i, rnd)
    if i < 3:
        panes(mb, i, rnd)
    if i == 0:
        walkway(mb, R + o, t, rnd)
    return mb


def panes(mb, i, rnd):
    """Long curved sheets of old thick glass on the ring's inner side. Some are cracked away, some patched with bronze."""
    g, c = ml.RINGS[i], ml.RINGS[i + 1]
    r1 = g["R"] - g["w"] / 2 + 0.1
    r0 = c["R"] + c["w"] / 2 + 1.7
    n = (26, 20, 14)[i]
    z1, z0 = g["h"] * 0.30, -g["h"] * 0.12
    span = 2 * math.pi / n

    def surf(u, v, off=0.0):
        """v = 0 at the ring, 1 at the free edge; the sheet bows outward and ripples a little."""
        r = r1 + (r0 - r1) * v
        z = z1 + (z0 - z1) * v + 1.15 * math.sin(math.pi * v * 0.9) + 0.06 * math.sin(u * 41 + v * 5) + 0.05 * math.sin(u * 23 - v * 9)
        return cylp(r, u, z + off)

    for k in range(n):
        a = (k + 0.5) * span
        near = min(abs((math.degrees(a) - c["axis"] - s + 180) % 360 - 180) for s in (0, 180))
        for e in (a - span / 2,):                                   # a bronze bar between sheets
            pts = [Vector(surf(e, v / 8, 0.05)) for v in range(9)]
            for x, y in zip(pts, pts[1:]):
                bar(mb, x, y, 0.34, 0.42, 0.34, 0.42, BRONZE)
        if near < math.degrees(span) * 0.75 or rnd.random() < 0.07:
            continue
        bronze = rnd.random() < 0.13
        cut = rnd.uniform(0.35, 0.8) if not bronze and rnd.random() < 0.20 else None
        nu, nv = 14, 8
        a0, a1 = a - span / 2 + 0.22 / r1, a + span / 2 - 0.22 / r1
        th = 0.20
        jag = [rnd.uniform(-0.12, 0.12) for _ in range(nu + 1)]
        m = IRON if bronze and rnd.random() < 0.4 else (BRONZE if bronze else GLASS)
        for x in range(nu):
            vm = [1.0 if cut is None else min(1.0, max(0.12, cut + jag[y] + 0.35 * abs(y / nu - 0.4))) for y in (x, x + 1)]
            ua, ub = a0 + (a1 - a0) * x / nu, a0 + (a1 - a0) * (x + 1) / nu
            for y in range(nv):
                q = [(ua, vm[0] * y / nv), (ub, vm[1] * y / nv), (ub, vm[1] * (y + 1) / nv), (ua, vm[0] * (y + 1) / nv)]
                mb.quad(*[surf(u, v, th / 2) for u, v in q], m)
                mb.quad(*[surf(u, v, -th / 2) for u, v in reversed(q)], m)
            mb.quad(surf(ua, vm[0], -th / 2), surf(ub, vm[1], -th / 2), surf(ub, vm[1], th / 2), surf(ua, vm[0], th / 2), m)
        for u in (a0, a1):
            for v in range(nv):
                mb.quad(surf(u, v / nv, -th / 2), surf(u, (v + 1) / nv, -th / 2), surf(u, (v + 1) / nv, th / 2), surf(u, v / nv, th / 2), m)
        for u in (0.12, 0.5, 0.88):                                  # clamps at the free edge and the ring
            for v in ((0.03, 0.97) if cut is None else (0.03,)):
                p = Vector(surf(a0 + (a1 - a0) * u, v))
                s = Vector(cylp(1, a0 + (a1 - a0) * u, 0))
                bar(mb, p - s * 0.35, p + s * 0.35, 0.5, 0.6, 0.5, 0.6, WORN if rnd.random() < 0.3 else BRONZE)
    e = [surf(a, 1.0, 0.0) for a in (0,)][0]
    r, z = math.hypot(e[0], e[1]) - 0.05, e[2]
    lathe(mb, [(r + 0.22, z - 0.28), (r + 0.22, z + 0.28), (r - 0.22, z + 0.28), (r - 0.22, z - 0.28)], BRONZE, n=240)


def rail(mb, pts, closed=False, h=1.1, posts=True):
    """A plain hand rail at true size along a line of floor points."""
    seq = list(zip(pts, pts[1:] + pts[:1])) if closed else list(zip(pts, pts[1:]))
    up = Vector((0, 0, 1))
    for a, b in seq:
        a, b = Vector(a), Vector(b)
        for z, r in ((h, 0.035), (h * 0.55, 0.022), (0.08, 0.03)):
            rod(mb, a + up * z, b + up * z, r, r, WORN if z == h else IRON, 6, False)
    if posts:
        for p in pts:
            rod(mb, Vector(p), Vector(p) + up * h, 0.032, 0.032, IRON, 6, False)


def walkway(mb, rim, top, rnd):
    """Round the outer ring's rim: a grated floor on brackets, a rail, and the woman's platform with its one narrow stair."""
    r0, r1 = rim + ml.WALK_IN - 0.4, rim + ml.WALK_OUT
    lathe(mb, [(r1, top - 0.16), (r1, top), (r0, top), (r0, top - 0.16)], [BRONZE, WORN, BRONZE, IRON], n=300)
    n = 72
    for k in range(n):
        a = 2 * math.pi * k / n
        bar(mb, cylp(rim - 0.1, a, top - 2.0), cylp(r1 - 0.2, a, top - 0.2), 0.16, 0.26, 0.16, 0.2, IRON)
        bar(mb, cylp(rim - 0.1, a, top - 0.3), cylp(r1 - 0.05, a, top - 0.3), 0.16, 0.24, 0.16, 0.2, IRON)
    n = 168
    rail(mb, [cylp(r1 - 0.08, 2 * math.pi * k / n, top) for k in range(n)], True)
    a = D(ml.PULPIT)
    c = (rim + (ml.WALK_IN + ml.WALK_OUT) / 2 + 0.2)
    z = top + ml.PULPIT_Z
    base = Vector(cylp(c, a, 0))
    rod(mb, base + Vector((0, 0, top - 1.5)), base + Vector((0, 0, z - 0.7)), 0.42, 0.34, BRONZE, 20)
    rod(mb, base + Vector((0, 0, z - 0.9)), base + Vector((0, 0, z - 0.1)), 0.40, 1.45, BRONZE, 24)
    rod(mb, base + Vector((0, 0, z - 0.12)), base + Vector((0, 0, z + 0.12)), 1.6, 1.6, WORN, 32)
    pts = [base + Vector((1.5 * math.cos(b), 1.5 * math.sin(b), z + 0.12)) for b in [D(-90 + 25 + k * 310 / 20 + 90 + 0) for k in range(21)]]
    pts = [p for p in pts if not (p.x - base.x > 1.2 and abs(p.y - base.y) < 0.75)]
    for p, q in zip(pts, pts[1:]):
        if (p - q).length < 0.9:
            rail(mb, [p, q], posts=False)
    for p in pts:
        rod(mb, p, p + Vector((0, 0, 1.1)), 0.032, 0.032, IRON, 6, False)
    # the stair: 18 cm steps climbing along the rim from the east
    steps = int(round(ml.PULPIT_Z / 0.18))
    going = 0.26
    for k in range(steps):
        zz = z + 0.12 - (k + 1) * (ml.PULPIT_Z + 0.12) / (steps + 1)
        x = base.x + 1.55 + going * (k + 0.5)
        y = -math.sqrt(max(0.0, c * c - x * x))
        mb.box(x - going / 2 - 0.02, x + going / 2 + 0.02, y - 0.42, y + 0.42, zz - 0.05, zz, WORN)
    for s in (-0.44, 0.44):
        line = []
        for k in range(0, steps + 1, 4):
            x = base.x + 1.5 + going * k
            line.append((x, -math.sqrt(c * c - x * x) + s, z + 0.08 - k * (ml.PULPIT_Z + 0.12) / (steps + 1)))
        for p, q in zip(line, line[1:]):
            bar(mb, Vector(p) - Vector((0, 0, 0.14)), Vector(q) - Vector((0, 0, 0.14)), 0.06, 0.3, 0.06, 0.3, IRON)
        rail(mb, line, h=1.0)
        for p in line[1:-1:2]:
            rod(mb, p, (p[0], p[1], top), 0.05, 0.05, IRON, 6, False)


def legs():
    """Three straight legs from the outer ring to a clamp high over the middle."""
    mb = Built()
    g = ml.RINGS[0]
    rnd = random.Random(77)
    for a in ml.LEGS:
        foot = Vector(ml.on_rim(a, g["R"], g["h"] / 2))
        top = Vector((2.7 * math.cos(D(a)), 2.7 * math.sin(D(a)), ml.APEX))
        d = (top - foot).normalized()
        side = Vector((-math.sin(D(a)), math.cos(D(a)), 0))
        nrm = side.cross(d)
        L = (top - foot).length
        def w(f):
            return 3.3 - 1.7 * f
        for s in (-1, 1):                                                     # two flanges and a web between them
            bar(mb, foot + nrm * s * w(0) / 2, top + nrm * s * w(1) / 2, 2.5, 0.42, 1.5, 0.34, BRONZE, nrm)
        bar(mb, foot, top, 0.5, w(0), 0.4, w(1), BRONZE, nrm)
        k = 0.0
        while k < L - 2:                                                      # stiffeners, and a bolted joint every so often
            f = k / L
            p = foot + d * k
            joint = int(k / 2.6) % 5 == 0
            bar(mb, p, p + d * (1.1 if joint else 0.2), (2.75 - 1.0 * f) if joint else 2.2 - 0.9 * f, w(f) + (0.35 if joint else -0.1),
                (2.75 - 1.0 * f) if joint else 2.2 - 0.9 * f, w(f) + (0.35 if joint else -0.1), BRONZE, nrm)
            if joint:
                for s in (-1, 1):
                    for u in (-0.32, 0, 0.32):
                        for v in (0.25, 0.85):
                            rivet(mb, p + d * v + nrm * s * (w(f) + 0.35) / 2 + side * u * (2.75 - f), nrm * s, 0.16, 0.13)
            k += 2.6
        mb_foot = foot + Vector((0, 0, 0.0))
        rod(mb, mb_foot - side * 2.3, mb_foot + side * 2.3, 1.7, 1.7, WORN, 32)       # the pin it stands on
        for s in (-1, 1):
            bar(mb, mb_foot + side * s * 1.9 - Vector((0, 0, 1.2)), mb_foot + side * s * 1.9 + Vector((0, 0, 1.9)), 0.5, 4.2, 0.5, 2.6, BRONZE, cylp(1, D(a), 0))
        for x, r in ((-0.55, 0.10), (-0.30, 0.06), (0.52, 0.08)):                   # pipes running up its back
            pts = [foot + d * v + side * (x * (1 - 0.35 * v / L)) - nrm * (w(v / L) / 2 + 0.28) for v in [3 + (L - 7) * k / 30 for k in range(31)]]
            pipe(mb, pts, r, rnd.choice((IRON, BRONZE)), 7)
            for k in range(1, 30, 2):
                bar(fine(mb), pts[k] - side * (r + 0.1), pts[k] + side * (r + 0.1), 0.10, 2 * r + 0.12, 0.10, 2 * r + 0.12, IRON, nrm)
        ladder(mb, foot + d * 3 + nrm * (w(0.04) / 2 + 0.2), foot + d * (L - 5) + nrm * (w(0.93) / 2 + 0.2), side, nrm)
        for k in range(10):                                                     # bolts round the pin it stands on
            for s in (-1, 1):
                b = 2 * math.pi * k / 10
                rivet(mb, foot + side * s * 2.3 + (nrm * math.cos(b) + d * math.sin(b)) * 1.3, side * s, 0.2, 0.18)
    for a in (30, 150, 270):                                                    # stay cables from the clamp to the rim between the legs
        for off in (-13, -5, 5, 13):
            lo = Vector(ml.on_rim(a + off, g["R"] + g["w"] / 2 - 0.4, g["h"] / 2 + 0.3))
            hi = Vector((3.9 * math.cos(D(a + off * 0.8)), 3.9 * math.sin(D(a + off * 0.8)), ml.APEX - 1.2))
            pipe(mb, sag(lo, hi, 0.9, 20), 0.085, IRON, 6)
            v = (hi - lo).normalized()
            pipe(mb, [lo - v * 0.2, lo + v * 2.2], 0.19, WORN, 10)
            pipe(mb, [lo + v * 0.8, lo + v * 1.5], 0.27, IRON, 8)
            bar(mb, lo - Vector((0, 0, 0.6)), lo + v * 0.2, 0.7, 0.5, 0.4, 0.4, BRONZE)
    for r0, r1, z0, z1, m in ((2.0, 4.2, -2.4, 2.2, BRONZE), (2.0, 4.6, -0.5, 0.5, WORN), (2.0, 3.2, 2.2, 4.0, BRONZE), (2.0, 3.0, -4.0, -2.4, BRONZE)):
        lathe(mb, [(r1, ml.APEX + z0), (r1, ml.APEX + z1), (r0, ml.APEX + z1), (r0, ml.APEX + z0)], m, n=48)
    return mb


def needle():
    """The needle, its point at the origin. It slides down through the clamp when it strikes."""
    mb = Built()
    # (height, radius): a long four-stage taper with turned collars
    prof = [(0, 0.03), (3.5, 0.32), (11, 0.72), (11.2, 0.95), (12.4, 0.95), (12.6, 0.80), (30, 1.20), (30.2, 1.55), (31.8, 1.55), (32, 1.28),
            (52, 1.62), (52.2, 1.95), (53.6, 1.95), (53.8, 1.72), (76, 1.9), (76.2, 2.5), (77.5, 2.5), (79, 1.7), (84, 0.25)]
    n = 40
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        m = WORN if z1 <= 12 or (z1 - z0) < 2 else BRONZE
        for i in range(n):
            u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            mb.quad(cylp(r0, u, z0), cylp(r0, v, z0), cylp(r1, v, z1), cylp(r1, u, z1), m)
    for k in range(8):                                                       # long flutes that the cables have worn bright
        a = 2 * math.pi * k / 8
        for z0, z1, r0, r1 in ((13, 29.6, 0.82, 1.2), (32.6, 51.6, 1.3, 1.62), (54.4, 75.6, 1.73, 1.9)):
            bar(mb, cylp(r0, a, z0), cylp(r1, a, z1), 0.16, 0.16, 0.2, 0.2, WORN)
    return mb


def shaft():
    """The pit: ribbed dark walls, six lifting columns under the outer ring, and the disc of old stone in the middle."""
    mb = Built()
    rnd = random.Random(9)
    P = ml.PIT_R
    lathe(mb, [(P - 0.9, -3.4), (P - 0.9, -2.2), (P + 0.05, -2.2), (P + 0.05, -3.4)], WORN, n=200)    # the track the doors run on
    for k in range(60):
        a = 2 * math.pi * k / 60
        bar(mb, cylp(P - 0.35, a, ml.PIT_Z), cylp(P - 0.35, a, -3.3), 0.7, 0.8, 0.7, 0.8, IRON, cylp(1, a, 0))
    for z in (-10, -18, -26):
        lathe(mb, [(P - 1.1, z - 0.5), (P - 1.1, z + 0.5), (P + 0.05, z + 0.5), (P + 0.05, z - 0.5)], BRONZE, n=160)
    lathe(mb, [(P, ml.PIT_Z - 1), (P, ml.PIT_Z), (3.0, ml.PIT_Z), (3.0, ml.PIT_Z - 1)], DARK, n=96)
    g = ml.RINGS[0]
    for k in range(6):                                                    # the fixed cylinders; the rods inside them are lifts()
        a = 30 + 60 * k
        x, y, _ = ml.on_rim(a, g["R"], -g["h"] / 2 + 0.2)
        for z0, z1, r, m in ((ml.PIT_Z, -7.5, 2.3, BRONZE), (-8.6, -7.2, 2.8, WORN), (-20.0, -19.2, 2.7, WORN)):
            rod(mb, (x, y, z0), (x, y, z1), r, r, m, 28)
        for q in range(14):
            b = 2 * math.pi * q / 14
            rivet(mb, (x + 2.55 * math.cos(b), y + 2.55 * math.sin(b), -7.2), (0, 0, 1), 0.16, 0.14, WORN)
        for s in (-1, 1):                                                    # braces back to the wall
            b = D(a + s * 7)
            bar(mb, (x, y, -15), cylp(P - 0.5, b, -22), 0.8, 0.8, 0.8, 0.8, IRON)
        pipe(mb, [(x + 2.6, y, -31), (x + 2.6, y, -9.5), (x + 2.2, y, -8.8)], 0.16, IRON, 8)
    z = -9.0                                                             # a gallery round the wall for the people who keep it
    lathe(mb, [(P - 1.0, z - 0.14), (P - 1.0, z), (P - 3.1, z), (P - 3.1, z - 0.14)], [BRONZE, WORN, BRONZE, IRON], n=200)
    rail(mb, [cylp(P - 3.0, 2 * math.pi * k / 150, z) for k in range(150)], True)
    for k in range(60):
        a = 2 * math.pi * (k + 0.5) / 60
        bar(mb, cylp(P - 1.0, a, z - 1.9), cylp(P - 2.9, a, z - 0.2), 0.16, 0.26, 0.16, 0.2, IRON)
    for zz, r in ((-5.2, 0.16), (-5.8, 0.10), (-6.9, 0.22), (-14.5, 0.28), (-15.4, 0.12), (-21.5, 0.34)):
        a = rnd.uniform(0, 1)
        while a < 6.2:
            b = min(6.28, a + rnd.uniform(0.6, 2.2))
            n = int((b - a) * P / 1.6)
            pipe(mb, [cylp(P - 1.25 - r, a + (b - a) * k / n, zz) for k in range(n + 1)], r, rnd.choice((IRON, BRONZE)), 8)
            pipe(mb, [cylp(P - 1.25 - r, b, zz), cylp(P - 1.25 - r, b, zz - rnd.uniform(3, 9))], r, IRON, 8)
            wheel(mb, cylp(P - 1.9 - 2 * r, b - 0.01, zz), cylp(-1, b, 0), 0.4)
            a = b + rnd.uniform(0.05, 0.3)
    for k in range(5):
        a = 0.5 + 2 * math.pi * k / 5
        ladder(mb, cylp(P - 1.3, a, ml.PIT_Z), cylp(P - 1.3, a, -2.4), (-math.sin(a), math.cos(a), 0), cylp(-1, a, 0))
    for k in range(12):
        a = 2 * math.pi * k / 12 + 0.13
        chain(mb, cylp(P - 1.6, a, -2.6), cylp(P - 1.6, a + 0.16, -2.6), rnd.uniform(1.5, 4.0), 0.5, 0.06)
    # the stone: a broken-edged disc on a thick stump, level with the paving, cracked where the needle goes in
    n = 90
    A = ml.ANVIL_R
    rr = [A + rnd.uniform(-0.5, 0.45) + 0.5 * math.sin(k * 0.7) for k in range(n)]
    hole = [1.25 + rnd.uniform(-0.25, 0.4) for _ in range(n)]
    for k in range(n):
        j = (k + 1) % n
        u, v = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        lift = [0.0, 0.0]
        mb.quad(cylp(hole[k], u, lift[0]), cylp(rr[k], u, 0), cylp(rr[j], v, 0), cylp(hole[j], v, lift[1]), STONE)
        mb.quad(cylp(rr[k], u, -5), cylp(rr[j], v, -5), cylp(rr[j], v, 0), cylp(rr[k], u, 0), STONE)
        mb.quad(cylp(hole[j], v, -5), cylp(hole[k], u, -5), cylp(hole[k], u, 0), cylp(hole[j], v, 0), STONE)
        mb.quad(cylp(rr[j], v, -5), cylp(rr[k], u, -5), cylp(hole[k], u, -5), cylp(hole[j], v, -5), STONE)
    for k in range(4):                                                       # iron arms that hold it from the wall
        a = D(45 + 90 * k)
        bar(mb, cylp(A - 2, a, -5.6), cylp(P - 0.4, a, -13), 1.5, 2.0, 1.5, 2.6, IRON)
    return mb


def slabs():
    """Pieces of the old stone that the blow lifts. They appear only with the strike."""
    mb = Built()
    rnd = random.Random(31)
    for k in range(17):
        a, r, s = rnd.uniform(0, 2 * math.pi), rnd.uniform(1.9, 6.6), rnd.uniform(0.35, 1.5)
        c = Vector(cylp(r, a, 0.10))
        t = Vector(cylp(1, a + rnd.uniform(-0.4, 0.4), rnd.uniform(-0.5, -0.12)))
        bar(mb, c - t * s, c + t * s, s * rnd.uniform(1.0, 1.7), 0.32, s * rnd.uniform(0.7, 1.4), 0.32, STONE)
    return mb


def plug():
    """The middle of the old stone, whole until the needle goes through it."""
    mb = Mesh()
    n = 40
    for k in range(n):
        u, v = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        mb.quad(cylp(0.02, u, 0.02), cylp(1.85, u, 0.02), cylp(1.85, v, 0.02), cylp(0.02, v, 0.02), STONE)
    return mb


def lifts():
    """The six polished rods that push the outer ring up. They travel with it, so the shut plaza is flat."""
    mb = Built()
    g = ml.RINGS[0]
    for k in range(6):
        a = 30 + 60 * k
        x, y, z = ml.on_rim(a, g["R"], -g["h"] / 2 + 0.2)
        for z0, z1, r, m in ((-24.0, -1.0, 1.75, WORN), (-1.6, 0.1, 2.1, BRONZE), (-1.0, z, 1.25, WORN), (z - 1.4, z, 2.2, BRONZE), (z - 2.0, z - 1.4, 1.7, IRON)):
            rod(mb, (x, y, z0), (x, y, z1), r, r, m, 28)
        for q in range(12):
            b = 2 * math.pi * q / 12
            rivet(mb, (x + 1.9 * math.cos(b), y + 1.9 * math.sin(b), 0.1), (0, 0, 1), 0.13, 0.11, WORN)
    return mb


def beam():
    """The light: a hot sleeve round the needle's point, then a straight column down into the planet."""
    mb = Mesh()
    prof = [(ml.PIT_Z - 40, 0.75), (-6, 0.75), (0.6, 0.70), (4.0, 0.86), (6.5, 0.98)]
    n = 28
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        for i in range(n):
            u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            mb.quad(cylp(r0, u, z0), cylp(r0, v, z0), cylp(r1, v, z1), cylp(r1, u, z1), BEAM)
    return mb


def dust():
    """The dust the blow throws out: hundreds of soft puffs in a ring, tall where it billows, with a low toe running
    ahead and thinner dust trailing behind. Ten metres to the middle of the ring here; Unreal grows it."""
    mb = Mesh()
    rnd = random.Random(12)
    U, V, R = 18, 12, 10.0
    wave = [(rnd.uniform(0.10, 0.30), n, rnd.uniform(0, 6.28)) for n in (2, 3, 5, 8, 13)]
    tall = lambda u: 1.0 + sum(w * math.sin(n * u + q) for w, n, q in wave)  # noqa: E731
    puffs = []
    for k in range(300):                                                       # the wall itself
        u = 2 * math.pi * (k + rnd.random()) / 300
        h = max(0.25, tall(u))
        z = h * rnd.random() ** 0.8 * 1.15
        size = rnd.uniform(0.50, 0.95) * (0.75 + 0.35 * h) * (1.0 - 0.25 * z / (h * 1.15))
        puffs.append((R + rnd.gauss(0, 0.40) - 0.35 * z, u, z, size, rnd.uniform(0.75, 1.0)))
    for k in range(130):                                                       # the toe
        puffs.append((R + rnd.uniform(0.5, 1.5), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.02, 0.16), rnd.uniform(0.28, 0.60), rnd.uniform(0.45, 0.8)))
    for k in range(150):                                                       # what hangs behind it
        puffs.append((rnd.uniform(4.6, 9.4), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.55), rnd.uniform(0.7, 1.5), rnd.uniform(0.35, 0.6)))
    for r, u, z, s, flat in puffs:
        c = Vector((r * math.cos(u), r * math.sin(u), z))
        turn = Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rnd.uniform(-0.5, 0.5), 3, "X")
        dims = (s * rnd.uniform(0.85, 1.25), s * rnd.uniform(0.85, 1.25), s * flat)
        g = [[tuple(c + turn @ Vector((dims[0] * math.sin(math.pi * j / V) * math.cos(2 * math.pi * i / U), dims[1] * math.sin(math.pi * j / V) * math.sin(2 * math.pi * i / U),
                                       dims[2] * math.cos(math.pi * j / V)))) for i in range(U)] for j in range(V + 1)]
        for j in range(V):
            for i in range(U):
                mb.quad(g[j][i], g[j + 1][i], g[j + 1][(i + 1) % U], g[j][(i + 1) % U], DUST)
    return mb


PIECES = {**{f"SM_MA_{r['name']}": (lambda k=i: ring(k)) for i, r in enumerate(ml.RINGS)},
          "SM_MA_Legs": legs, "SM_MA_Needle": needle, "SM_MA_Shaft": shaft, "SM_MA_Lifts": lifts, "SM_MA_Beam": beam, "SM_MA_Dust": dust, "SM_MA_Slabs": slabs, "SM_MA_Plug": plug}


def materials():
    out = []
    for n, col, rough, metal in ((0, (0.17, 0.10, 0.052), 0.42, 0.9), (1, (0.42, 0.27, 0.12), 0.30, 1), (2, (0.07, 0.11, 0.095), 0.08, 0),
                                 (3, (0.05, 0.045, 0.042), 0.6, 0.8), (4, (0.9, 0.96, 1.0), 1, 0), (5, (0.36, 0.34, 0.32), 0.85, 0), (6, (0.03, 0.028, 0.026), 0.9, 0), (7, (0.5, 0.46, 0.42), 1, 0)):
        m = bpy.data.materials.new(NAMES[n])
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if n == 4:
            b.inputs["Emission Color"].default_value = (*col, 1)
            b.inputs["Emission Strength"].default_value = 40
        out.append(m)
    return out


def main():
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    mats = materials()
    objs, total = {}, 0
    for n, fn in PIECES.items():
        mb = fn()
        o = mb.build(n, mats, 0)
        if isinstance(mb, Built):
            b = o.modifiers.new("edges", "BEVEL")                 # rounded edges, rubbed bright
            b.width, b.segments, b.limit_method, b.angle_limit, b.material = 0.045, 1, "ANGLE", math.radians(38), WORN
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        if isinstance(mb, Built) and mb.fine.f:
            f = mb.fine.build(n + "_fine", mats, 0)
            f.modifiers.clear()
            fb = bmesh.new()                                      # join each pipe's strips, or they can't agree which side is out
            fb.from_mesh(f.data)
            bmesh.ops.remove_doubles(fb, verts=fb.verts, dist=0.0008)
            fb.to_mesh(f.data)
            fb.free()
            f.select_set(True)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.join()
            o.data.name = n
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES_ONLY")
        bm.to_mesh(o.data)
        if n == "SM_MA_Dust":
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))      # round puffs, not faceted ones
        total += len(bm.faces)
        print(f"{n}: {len(bm.faces)} triangles, size {tuple(round(v, 1) for v in o.dimensions)}")
        bm.free()
        objs[n] = o
    print("machine:", total, "triangles")
    if "--export" in sys.argv:
        for n, o in objs.items():
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, n + ".fbx"), use_selection=True, use_mesh_modifiers=True,
                                     mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
        print("exported to", DIR)
    if "--preview" in sys.argv:
        preview(objs)


def preview(objs):
    sc = bpy.context.scene
    for m, r in zip(ml.poses(), ml.RINGS):
        objs["SM_MA_" + r["name"]].matrix_world = Matrix.Translation((0, 0, ml.Z0)) @ Matrix(m).to_4x4()
    objs["SM_MA_Needle"].location.z = ml.NEEDLE_DOWN
    st = bpy.data.materials.new("paving")
    st.use_nodes = True
    st.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.40, 0.38, 0.36, 1)
    mb = Mesh()
    lathe(mb, [(ml.PIT_R + 0.12, 0), (400, 0)], 0, n=200)
    lathe(mb, [(ml.PIT_R + 0.12, 0), (ml.PIT_R + 0.12, ml.PIT_Z)], 0, n=200)
    mb.build("floor", [st], 0)
    for p in ml.crew():                                                      # stand-ins at 1.7 m
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.7, location=(p["x"], p["y"], p["z"] + 0.85))
    w = bpy.data.worlds.new("dusk")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.27, 0.30, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    l = bpy.data.lights.new("strike", "POINT")
    l.energy, l.color, l.shadow_soft_size = 4.0e5, (0.85, 0.93, 1.0), 0.5
    lo = bpy.data.objects.new("strike", l)
    lo.location = (0, -2.2, 3)
    sc.collection.objects.link(lo)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    close = "--close" in sys.argv
    cam.data.lens = 28 if not close else 40
    cam.location = (0, -150, 50) if not close else (34, -84, 25)
    cam.rotation_euler = (Vector((0, 0, 26) if not close else (2, -50, 22)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_end = 5000
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    sc.render.resolution_x, sc.render.resolution_y = 1120, 630
    sc.render.filepath = os.path.join(DIR, "preview_close.png" if close else "preview.png")
    bpy.ops.render.render(write_still=True)
    print("preview", sc.render.filepath)


if __name__ == "__main__":
    main()

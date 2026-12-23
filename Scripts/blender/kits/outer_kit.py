"""The outer city of old Mahanagar: what its neighbourhoods are built round, and what the hungry years did to them.

Risers (small towers of hollow ribs that once brought up the bird's warm air), the warm walls between them, gallery
houses, tall houses, water towers, workshops, one-room homes, ruins, bare trees, barricades and their smoke, boats left
in the dry river, and the land itself with its avenues, bridges and hills. Where each stands: Scripts/outer_city.py.

    python3 Scripts/blender/kits/outer_kit.py --preview
    python3 Scripts/blender/kits/outer_kit.py --export      # FBX in Renders/blender/outer_kit/
Same rules as the plaza: white stone, flat lintels, ribs that sweep out at the foot. No arches, nothing medieval.
"""
import math
import os
import random
import sys

import bpy  # noqa: I001
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..")):
    sys.path.insert(0, d)
import outer_city as oc  # noqa: E402
from city_kit import awning, cart, cell, doorway, finish_and_export, lump, preview_row, rubble, wall  # noqa: E402
from fh_common import OUT, reset_scene  # noqa: E402
from machine_kit import bar, pipe  # noqa: E402
from mahanagar_old_kit import BRONZE, CLOTH, DARK, EDGE, FLOOR, GOLD, NAMES, PLASTER, SHADE, STONE, WOOD, Mesh, preview_materials  # noqa: E402

DIR = os.path.join(OUT, "outer_kit")
EARTH, SMOKE = 12, 13                        # after M_MO_LimestonePlain (11), which city_kit adds
EXTRA = ["M_MO_LimestonePlain", "M_CI_Earth", "M_CI_Smoke"]


def ringed(mb, rings, m, cap0=None, cap1=None):
    """A skin over rings of points. Each ring runs anticlockwise seen from the end the rings lead to."""
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            mb.quad(a[i], a[j], b[j], b[i], m[i] if isinstance(m, (list, tuple)) else m)
    if cap0 is not None:
        mb.poly(rings[0][::-1], cap0)
    if cap1 is not None:
        mb.poly(rings[-1], cap1)


def disc(r, z, n, turn=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(turn + 2 * math.pi * i / n), cy + r * math.sin(turn + 2 * math.pi * i / n), z) for i in range(n)]


def riser(H=48.0, n=9, foot=33.0, top=5.2, snapped=(), seed=1):
    """A neighbourhood's warm tower, after the ones behind the granaries in A1: broad slabs of stone rib, shoulder to
    shoulder at the top and cut off flat there, that sweep out into a heavy skirt. Dark gaps run up between them. At the
    foot the gaps open into doorways with low side walls, and people sat along those against the warm stone."""
    rnd = random.Random(seed)
    mb = Mesh()
    out = lambda z: top + (foot - top) * max(0.0, 1 - z / (H * 0.97)) ** 2.7  # noqa: E731    the ribs' outer face
    core = lambda z: max(top - 1.7, out(max(z, 6.0)) - 2.3 - 1.6 * max(0.0, 1 - z / 20)) if z > 6 else out(6.0) - 3.9  # noqa: E731
    N = n * 2
    zs = [-2.0, 0.0, 6.0] + [6.0 + (H - 8.5) * (i / 11) ** 1.15 for i in range(1, 12)]
    turn = math.pi / N
    ringed(mb, [disc(core(z), z, N, turn) for z in zs], SHADE, None, DARK)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        ro, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        flat = math.cos(math.pi / N)
        q = core(0) * flat
        at = lambda u, o, z, ro=ro, t=t, q=q: tuple(ro * (q + o) + t * u + Vector((0, 0, z)))  # noqa: E731
        p = [at(-1.05, 0.03, 0.05), at(1.05, 0.03, 0.05), at(1.05, 0.03, 3.3), at(-1.05, 0.03, 3.3)]                     # the way in
        mb.quad(*p, DARK)
        doorway(mb, at, 0.0, 1.05, 3.3)
        for z in (H * 0.80,):                                                                                         # where the warm air came out
            r = core(z) * flat + 0.05
            p = [tuple(ro * (core(zz) * flat + 0.06) + t * w + Vector((0, 0, zz))) for w, zz in ((-0.5, H * 0.66), (0.5, H * 0.66), (0.42, H * 0.86), (-0.42, H * 0.86))]
            mb.quad(*p, DARK)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.03, 0.03)
        ro, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        tip = H + rnd.uniform(-1.6, 1.8)
        long = rnd.uniform(0.94, 1.12)                                                                                # no two skirts reach as far
        if i in snapped:
            tip = H * rnd.uniform(0.34, 0.58)
        rings, z = [], -2.0
        gap = rnd.uniform(0.30, 0.55)
        while True:
            e = max(z, 0.0)
            f = max(0.0, 1 - e / H)
            R = out(e)
            R = top + (R - top) * (1 + (long - 1) * f ** 3)
            w = min(math.pi * R / n - gap * 0.5, 1.45 + 2.1 * f ** 1.5) if e > 3 else 1.45 + 2.1 * f ** 1.5
            d = R - core(e) + 0.5
            c = 0.30
            sec = [(R - c, -w), (R, -w + c), (R, -0.16), (R - 0.10, -0.12), (R - 0.10, 0.12), (R, 0.16), (R, w - c), (R - c, w), (R - d, w * 0.92), (R - d, -w * 0.92)]
            broken = z >= tip - 1e-6 and i in snapped
            rings.append([(q * ro[0] + s * t[0], q * ro[1] + s * t[1], z + (rnd.uniform(-1.8, 0.9) if broken else 0)) for q, s in sec])
            if z >= tip - 1e-6:
                break
            z = min(tip, z + (0.7 + 2.0 * min(1.0, e / 22)))
        ringed(mb, rings, [STONE, STONE, STONE, SHADE, STONE, STONE, STONE, STONE, STONE, STONE], None, EDGE)
        if i in snapped:                                                                                              # what came down lies where it fell
            q = foot * 0.7
            for k in range(3):
                p = Vector((ro[0] * q, ro[1] * q, 0)) + Vector((t[0], t[1], 0)) * rnd.uniform(4.5, 9) * rnd.choice((-1, 1)) + Vector((0, 0, 0.9))
                b = a + rnd.uniform(-0.9, 0.9)
                bar(mb, p, p + Vector((math.cos(b), math.sin(b), rnd.uniform(-0.03, 0.05))) * H * rnd.uniform(0.08, 0.19), 3.0, 2.4, 2.8, 2.2, STONE)
                q += H * 0.16
        for s in (-1, 1):                                                                                             # a seat along each side of its foot
            p0, p1 = out(5) - 1.0, foot * long - 4.0
            v = [(q * ro[0] + s * o * t[0], q * ro[1] + s * o * t[1]) for q, o in ((p0, 3.0), (p1, 3.45), (p1, 4.15), (p0, 3.7))]
            v = v if s > 0 else v[::-1]
            ringed(mb, [[(x, y, h) for x, y in v][::-1] for h in (-0.5, 0.45)], STONE, None, EDGE)
    return mb


def duct():
    """Thirty metres of warm wall: a hollow ridge of stone that carried the bird's warmth from one riser to the next, low
    enough to sit against. Ribs cross it, a seat runs down both sides, and there's a gap to walk through."""
    rnd = random.Random(3)
    mb = Mesh()
    L = oc.DUCT
    sec = [(-2.5, -1.8), (-2.5, 0.0), (-2.5, 0.45), (-1.75, 0.47), (-1.35, 1.0), (-1.0, 1.9), (-0.82, 3.1), (-0.55, 3.45), (0.55, 3.45), (0.82, 3.1), (1.0, 1.9), (1.35, 1.0), (1.75, 0.47), (2.5, 0.45), (2.5, 0.0), (2.5, -1.8)]
    m = [STONE, STONE, FLOOR, STONE, STONE, STONE, STONE, EDGE, STONE, STONE, STONE, STONE, FLOOR, STONE, STONE, STONE]
    for x0, x1 in ((-L / 2, 3.4), (5.6, L / 2)):
        ringed(mb, [[(x, -y, z) for y, z in sec][::-1] for x in (x0, x1)], m, SHADE, SHADE)
    for k in range(9):
        x = -L / 2 + 1.7 + 3.4 * k
        if 3.0 < x < 6.0:
            continue
        g = rnd.uniform(0.0, 0.35)
        c = [(-2.75, -1.8), (-2.35, 0.5), (-1.55, 1.15), (-1.2, 2.0), (-1.02, 3.2), (-0.6, 3.75 + g), (0.6, 3.75 + g), (1.02, 3.2), (1.2, 2.0), (1.55, 1.15), (2.35, 0.5), (2.75, -1.8)]
        ringed(mb, [[(x + d, -y, z) for y, z in c][::-1] for d in (-0.26, 0.26)], STONE, STONE, STONE)
    return mb


def fin(mb, at, u, z1, reach=2.6, w=0.42, z0=-2.0, H=None):
    """One slim rib up the front of a building, swept out at its foot."""
    H = H or z1
    prev, k = None, 14
    for i in range(k + 1):
        z = z0 + (z1 - z0) * i / k
        o = 0.55 + reach * max(0.0, 1 - max(z, 0) / (H * 0.55)) ** 2.6
        cur = [at(u - w, -0.1, z), at(u - w, o, z), at(u + w, o, z), at(u + w, -0.1, z)]
        if prev:
            for a in range(3):
                mb.quad(prev[a], prev[a + 1], cur[a + 1], cur[a], STONE)
        prev = cur
    mb.quad(*[prev[a] for a in (0, 1, 2, 3)], EDGE)


def sides(x0, x1, y0, y1):
    return ((lambda u, o, z: (x0 + u, y0 - o, z), x1 - x0), (lambda u, o, z: (x1 + o, y0 + u, z), y1 - y0),
            (lambda u, o, z: (x1 - u, y1 + o, z), x1 - x0), (lambda u, o, z: (x0 - o, y1 - u, z), y1 - y0))


def gallery_house(stacks, seed=1):
    """A whole street under one roofline: room-stacks grown together, and along their foot one long open gallery on slim
    ribs, where everybody sat out in the warm evenings. stacks: (middle x, half width, floors) from left to right."""
    rnd = random.Random(seed)
    mb = Mesh()
    for i, (x, w, f) in enumerate(stacks):
        cell(mb, x, 1.6 + rnd.uniform(-0.4, 0.4), w, 6.2, f, rnd, "flat" if i % 3 == 1 else "sweep", n=12, lean=0.10, storey=3.5, doors=())
    x0, x1 = stacks[0][0] - stacks[0][1] + 0.6, stacks[-1][0] + stacks[-1][1] - 0.6
    n = int((x1 - x0) / 3.4)
    b = (x1 - x0) / n
    prev = None                                                                      # its roof, hollow-backed like all the others
    for k in range(7):
        t = k / 6
        y, z = -8.7 + 4.6 * t, 3.55 + 2.0 * t ** 2.1
        cur = ((x0 - 0.4, y, z), (x1 + 0.4, y, z), (x0 - 0.4, y, z - 0.3), (x1 + 0.4, y, z - 0.3))
        if prev:
            mb.quad(prev[0], prev[1], cur[1], cur[0], PLASTER)
            mb.quad(prev[3], prev[2], cur[2], cur[3], SHADE)
        else:
            mb.quad(cur[2], cur[3], cur[1], cur[0], EDGE)
            lump(mb, lambda u, o, z: (u, -8.7 - o, z), x0 - 0.4, x1 + 0.4, 0.0, 0.07, 3.33, 3.43, GOLD)
        prev = cur
    mb.quad((x0 - 0.4, -8.2, 0.12), (x1 + 0.4, -8.2, 0.12), (x1 + 0.4, -3.5, 0.12), (x0 - 0.4, -3.5, 0.12), FLOOR)
    for i in range(n + 1):
        x = x0 + i * b
        fin(mb, lambda u, o, z, x=x: (x + u, -8.0 - o, z), 0.0, 3.5 + (rnd.uniform(0.5, 1.1) if rnd.random() < 0.8 else 0), 0.9, 0.17, -1.0, 3.5)
        mb.box(x - 0.17, x + 0.17, -8.0, -7.65, -1.0, 3.45, STONE)
    y = -4.35
    for i in range(n):                                                               # seats and small doors along the back, half of them walled up
        x = x0 + (i + 0.5) * b
        if rnd.random() < 0.55:
            mb.box(x - b * 0.42, x + b * 0.42, y - 0.75, y + 0.3, 0.0, 0.5, STONE)
        elif rnd.random() < 0.6:
            mb.quad((x - 0.55, y - 0.30, 0.13), (x + 0.55, y - 0.30, 0.13), (x + 0.55, y - 0.30, 2.4), (x - 0.55, y - 0.30, 2.4), DARK)
            doorway(mb, lambda u, o, z, x=x: (x + u, y - 0.28 - o, z), 0.0, 0.55, 2.4)
    return mb


def tower(floors=7, w=6.0, seed=1):
    """A tall narrow house: the same leaning walls and ribs as its neighbours, only more of them."""
    rnd = random.Random(seed)
    mb = Mesh()
    cell(mb, 0, 0, w, w * 0.94, floors, rnd, n=12, lean=0.24, rise=3.6, flue=2.4, open_=0.55, storey=3.5, m=STONE if seed % 2 else PLASTER, cracked=0.0)
    if seed % 2:
        cell(mb, w * 1.05, 0.6, 2.8, 3.6, 2, rnd, n=8)
    return mb


def cistern():
    """The water tower in A1: a plain square shaft, a wide flat collar, and an open crown of pillars round the tank."""
    rnd = random.Random(6)
    mb = Mesh()
    h = 4.6
    for at, L in sides(-h, h, -h, h):
        wall(mb, at, L, -2.0, 15.0, [(L / 2 + rnd.uniform(-1.5, 1.5), 0.4, z, z + 1.6) for z in (4.2, 8.4, 12.0) if rnd.random() < 0.75], STONE, rnd)
        lump(mb, at, -0.15, L + 0.15, 0.0, 0.2, -2.0, 1.0, STONE)
        for u in (0.5, L - 0.5):
            fin(mb, at, u, 14.6, 2.0, 0.45)
    prof = [(h, 14.4), (h + 0.5, 15.0), (h + 1.5, 16.2), (h + 1.5, 17.0)]
    ringed(mb, [[(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)] for q, z in prof], STONE, None, FLOOR)
    mb.box(-h - 1.58, h + 1.58, -h - 1.58, h + 1.58, 16.45, 16.65, GOLD)
    for s in range(4):
        for i in range(5):
            p, o = -h - 0.6 + (2 * h + 1.2) * i / 5, h + 0.6
            x, y = ((p, -o), (o, p), (-p, o), (-o, -p))[s]
            mb.box(x - 0.42, x + 0.42, y - 0.42, y + 0.42, 17.0, 24.0, STONE)
            mb.box(x - 0.6, x + 0.6, y - 0.6, y + 0.6, 23.2, 24.0, STONE)
    ringed(mb, [disc(3.5, 17.0, 20), disc(3.5, 22.6, 20)], SHADE, None, DARK)
    mb.box(-h - 1.5, h + 1.5, -h - 1.5, h + 1.5, 24.0, 25.6, STONE)
    mb.box(-h - 1.2, h + 1.2, -h - 1.2, h + 1.2, 25.6, 26.2, EDGE)
    return mb


def hall():
    """A workshop: one long high room under three roofs, with doors wide enough for carts."""
    rnd = random.Random(12)
    mb = Mesh()
    for i, x in enumerate((-13.2, 0, 13.2)):
        cell(mb, x, 0, 7.3, 8.6, 1, rnd, n=14, storey=6.6, rise=3.6 + 0.5 * (i == 1), flue=2.6, open_=0.5, doors=(0,) if i != 1 else ())
        p = [(x - 1.7, -8.75, 0.05), (x + 1.7, -8.75, 0.05), (x + 1.7, -8.55, 3.9), (x - 1.7, -8.55, 3.9)]
        if i == 1:
            mb.quad(*p, DARK)
            doorway(mb, lambda u, o, z, x=x: (x + u, -8.62 - o + 0.02 * z, z), 0.0, 1.7, 3.9)
    return mb


def hovel(seed):
    """Four or five one-room homes built against each other round a yard, roofed with whatever there was."""
    rnd = random.Random(seed)
    mb = Mesh()
    spots = [(-5.6, -4.2, 2.9, 2.7), (0.9, -4.6, 2.8, 2.4), (6.3, -3.2, 2.3, 3.2), (-5.8, 3.5, 2.5, 3.1), (0.9, 4.6, 3.1, 2.4), (6.6, 4.0, 2.2, 2.7)]
    rnd.shuffle(spots)
    for i, (cx, cy, hx, hy) in enumerate(spots[:rnd.choice((4, 5, 5))]):
        kind = "sweep" if rnd.random() < 0.45 else "open"
        s = rnd.uniform(2.3, 2.8)
        H = cell(mb, cx, cy, hx, hy, 1, rnd, "sweep" if kind == "sweep" else "flat", n=8, storey=s, rise=1.2, flue=0.5, open_=0.3, cracked=0.5)
        if kind == "open":                                                                   # boards and cloth, held down with stones
            for k in range(4):
                if rnd.random() < 0.85:
                    y = cy - hy + 2 * hy * (k + 0.5) / 4
                    bar(mb, (cx - hx - 0.2, y, H + 1.0 + rnd.uniform(-0.05, 0.1)), (cx + hx + 0.2, y + rnd.uniform(-0.3, 0.3), H + 1.0 + rnd.uniform(-0.05, 0.1)), hy / 2 * rnd.uniform(0.8, 1.1), 0.05, hy / 2 * 0.9, 0.05, WOOD if rnd.random() < 0.6 else CLOTH)
            for _ in range(4):
                mb.box(*(lambda x, y, q: (x - q, x + q, y - q, y + q))(cx + rnd.uniform(-0.8, 0.8) * hx, cy + rnd.uniform(-0.8, 0.8) * hy, rnd.uniform(0.12, 0.25)), H + 1.02, H + 1.3, EDGE)
        if rnd.random() < 0.5:
            awning(mb, lambda u, o, z, cx=cx, cy=cy, hx=hx, hy=hy: (cx - hx + u, cy - hy - o, z), 0.2, 2 * hx - 0.2, 2.2, 1.7, rnd)
    return mb


def ruin(seed):
    """A house that has fallen in: walls bitten down to nothing at one corner, its floors in a heap inside."""
    rnd = random.Random(seed)
    mb = Mesh()
    x0, x1, y0, y1 = -8.0, 8.0, -6.0, 6.0
    H = rnd.uniform(8.0, 11.5)
    lost = rnd.uniform(0, 2 * math.pi)
    for at, L in sides(x0, x1, y0, y1):
        n = int(L / 0.8)
        hs, w1, w2 = [], rnd.uniform(0, 6), rnd.uniform(0, 6)
        for i in range(n):                                                     # walls break along their courses, in steps
            x, y, _ = at((i + 0.5) * L / n, 0, 0)
            t = math.cos(math.atan2(y / 6, x / 8) - lost) * 0.5 + 0.5
            h = H * (1 - t ** 1.3 * 1.05) + 1.5 * math.sin(i * 0.42 + w1) + 0.7 * math.sin(i * 1.05 + w2)
            hs.append(min(H, max(0.55, 0.55 * round(h / 0.55 + rnd.uniform(-0.45, 0.45)))))
        gaps = [(c, z) for c in range(1, n - 2, 4) for z in (0.9, 4.3, 7.7) if rnd.random() < 0.75]
        for i, h in enumerate(hs):
            u0, u1 = i * L / n, (i + 1) * L / n
            cuts = sorted((z, z + 1.6) for c, z in gaps if c <= i <= c + 1)
            z = -2.0
            for lo, hi in cuts + [(h, h)]:
                if min(lo, h) > z + 0.05:
                    lump(mb, at, u0 - 0.01, u1 + 0.01, -0.5, 0.0, z, min(lo, h), PLASTER)
                z = hi
                if z > h:
                    break
    for k, (r, c) in enumerate((((3.6, 60), (2.5, 1.2)), ((3.0, 50), (-3.4, -1.6)), ((2.4, 34), (7.5 * math.cos(lost), 6 * math.sin(lost))))):
        q = rubble(seed + k, *r)
        i = len(mb.v)
        mb.v += [(x + c[0], y + c[1], z) for x, y, z in q.v]
        mb.f += [tuple(j + i for j in f) for f in q.f]
        mb.m += q.m
    for _ in range(7):                                                                         # roof beams
        a, p = rnd.uniform(0, math.pi), Vector((rnd.uniform(-5, 5), rnd.uniform(-3, 3), rnd.uniform(0.6, 1.6)))
        bar(mb, p, p + Vector((math.cos(a), math.sin(a), rnd.uniform(0.1, 0.8))) * rnd.uniform(3, 5.5), 0.26, 0.26, 0.24, 0.24, WOOD)
    return mb


def tree(seed, H=6.5):
    """A street tree, three summers dead."""
    rnd = random.Random(seed)
    mb = Mesh()

    def grow(p, d, L, r, depth):
        q, pts, rad = Vector(p), [Vector(p)], [r]
        for _ in range(4):
            d = (d + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.75))) * 0.22).normalized()
            q = q + d * L / 4
            pts.append(q.copy())
            rad.append(rad[-1] * 0.86)
        n = 7 if depth == 0 else 5 if depth == 1 else 3
        rings = []
        for i, c in enumerate(pts):
            ax = (pts[min(i + 1, 4)] - pts[max(i - 1, 0)]).normalized()
            s = ax.cross(Vector((0.3, 1, 0.1))).normalized()
            t = ax.cross(s)
            rings.append([tuple(c + rad[i] * (math.cos(2 * math.pi * k / n) * s + math.sin(2 * math.pi * k / n) * t)) for k in range(n)])
        ringed(mb, rings, WOOD)
        if depth < 3:
            for _ in range((4, 4, 3)[depth]):
                k = rnd.choice((2, 3, 4, 4))
                a, up = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.25, 1.0)
                nd = (d * 0.7 + Vector((math.cos(a), math.sin(a), up)) * 0.75).normalized()
                grow(pts[k], nd, L * rnd.uniform(0.58, 0.86), max(0.028, rad[k] * 0.64), depth + 1)

    grow((0, 0, -0.4), Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 1)), H * 0.44, 0.21, 0)
    ringed(mb, [disc(r, z, 12) for r, z in ((0.95, -0.5), (0.95, 0.35), (0.75, 0.35), (0.75, 0.2))], STONE, None, EARTH)
    return mb


def barricade():
    """A street's worth of furniture, doors, carts and paving stones, dragged across an avenue 26 m wide."""
    rnd = random.Random(31)
    mb = Mesh()

    def add(src, M):
        i = len(mb.v)
        mb.v += [tuple(M @ Vector(p)) for p in src.v]
        mb.f += [tuple(j + i for j in f) for f in src.f]
        mb.m += src.m

    for x, y, r, n, s in ((-10, 0, 2.6, 40, 1), (-5.5, 0.6, 3.0, 50, 2), (0.5, -0.4, 3.2, 60, 3), (6.0, 0.5, 2.8, 46, 4), (10.5, 0, 2.2, 34, 5)):
        add(rubble(s + 50, r, n), Matrix.Translation((x, y, 0)))
    for x, y, a, tip in ((-7.6, 0.8, 0.5, 1.25), (3.4, 0.7, 2.7, -1.4), (8.4, -0.6, 1.2, 1.7)):          # carts on their sides
        add(cart(), Matrix.Translation((x, y, 1.15)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(tip, 4, "X"))
    for _ in range(62):                                                                                     # doors, boards, beams
        x = rnd.uniform(-12.2, 12.2)
        h = 2.5 * (1 - abs(x) / 17) * rnd.uniform(0.25, 1)
        a, up, L = rnd.uniform(0, math.pi), rnd.uniform(-0.5, 0.9), rnd.uniform(1.6, 3.4)
        p, d = Vector((x, rnd.gauss(0, 0.8), h + 0.2)), Vector((math.cos(a), math.sin(a) * 0.7, up)).normalized() * L / 2
        w = rnd.choice((0.14, 0.18, 0.3, 0.9))
        bar(mb, p - d, p + d, w, 0.07 if w > 0.2 else 0.14, w, 0.07 if w > 0.2 else 0.14, WOOD, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.6))
    for _ in range(9):
        x, y, s = rnd.uniform(-11, 11), rnd.gauss(0, 0.9), rnd.uniform(0.35, 0.6)
        mb.box(x - s, x + s, y - s * 0.7, y + s * 0.7, 0.0, s * 1.5 + rnd.uniform(0, 0.6), STONE)
    for x in (-3.5, 5.0, 9.2):                                                                              # a pole or two with a rag
        z = rnd.uniform(3.6, 4.6)
        pipe(mb, [(x, 0.2, 0.5), (x + 0.25, 0.1, z)], 0.045, WOOD, 5)
        c = [(x + 0.25, 0.1, z - 0.9), (x + 1.35, 0.35, z - 1.15), (x + 1.45, 0.3, z - 0.35), (x + 0.25, 0.1, z - 0.05)]
        mb.quad(*c, CLOTH)
        mb.quad(*c[::-1], CLOTH)
    return mb


def barge():
    """A flat river boat, sitting on cracked mud."""
    mb = Mesh()
    L, B, H = 8.5, 2.3, 1.5
    st = [(-L, 0.55, 1.0), (-L * 0.8, 1.6, 0.35), (-L * 0.4, B, 0.0), (L * 0.4, B, 0.0), (L * 0.8, 1.7, 0.3), (L, 0.7, 0.95)]
    rings = [[(x, -b * 0.8, z), (x, b * 0.8, z), (x, b, H + (0.35 if abs(x) > 8 else 0)), (x, b - 0.14, H + (0.35 if abs(x) > 8 else 0)), (x, b * 0.8 - 0.14, z + 0.2), (x, -b * 0.8 + 0.14, z + 0.2),
              (x, -b + 0.14, H + (0.35 if abs(x) > 8 else 0)), (x, -b, H + (0.35 if abs(x) > 8 else 0))] for x, b, z in st]
    ringed(mb, rings, WOOD, WOOD, WOOD)
    for x in (-4.5, -1.5, 1.5, 4.5):
        mb.box(x - 0.15, x + 0.15, -B + 0.15, B - 0.15, H - 0.35, H - 0.2, WOOD)
    bar(mb, (1.0, 0, 0.3), (2.6, 0.4, 6.4), 0.18, 0.18, 0.11, 0.11, WOOD)
    pipe(mb, [(2.6, 0.4, 6.3), (-7.8, 0, 1.6)], 0.025, WOOD, 4)
    return mb


def smoke(seed, H=165.0, lean=0.55):
    """Smoke from something that has burned all day: thin and dark at the foot, wide and torn where the wind takes it."""
    rnd = random.Random(seed)
    mb = Mesh()
    U, V = 14, 9
    wob = [(rnd.uniform(0.6, 1.4), rnd.uniform(0, 6.28)) for _ in range(3)]
    for k in range(230):
        t = (k + rnd.random()) / 230
        z = H * t ** 1.05
        bend = lean * H * t ** 1.9
        c = Vector((bend + 4 * t * H / 100 * math.sin(6 * t * wob[0][0] + wob[0][1]), 5 * t * H / 100 * math.sin(5 * t * wob[1][0] + wob[1][1]), z * (1 - 0.18 * t)))
        spread = 1.1 + 17.0 * t ** 1.25
        c += Vector((rnd.gauss(0, 0.42), rnd.gauss(0, 0.42), rnd.gauss(0, 0.30))) * spread
        s = spread * rnd.uniform(0.45, 0.95) * (1.15 if t < 0.25 else 1.0)
        turn = Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rnd.uniform(-0.7, 0.7), 3, "X")
        d = (s * rnd.uniform(0.85, 1.3), s * rnd.uniform(0.85, 1.2), s * rnd.uniform(0.65, 0.95))
        g = [[tuple(c + turn @ Vector((d[0] * math.sin(math.pi * j / V) * math.cos(2 * math.pi * i / U), d[1] * math.sin(math.pi * j / V) * math.sin(2 * math.pi * i / U), d[2] * math.cos(math.pi * j / V))))
              for i in range(U)] for j in range(V + 1)]
        for j in range(V):
            for i in range(U):
                mb.quad(g[j][i], g[j + 1][i], g[j + 1][(i + 1) % U], g[j][(i + 1) % U], SMOKE)
    return mb


def land():
    """The ground beyond the plaza: streets, eight avenues with kerbs, the dry river between its quays with a bridge
    wherever an avenue meets it, and hills all the way to the horizon."""
    mb = Mesh()
    rs, r = [], oc.APRON_R - 0.5
    while r < 9500:
        rs.append(r)
        r += 14 if r < 700 else 20 if r < 1500 else 30 if r < 2200 else 70 if r < 4000 else 170 if r < 7000 else 400
    n = 384
    P = [[(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)] for r in rs]
    Z = [[oc.ground(x, y) - (0.03 if k else 0.0) for x, y in row] for k, row in enumerate(P)]
    D = [[oc.river(x, y)[0] for x, y in row] for row in P]
    for k in range(len(rs) - 1):
        for i in range(n):
            j = (i + 1) % n
            q = ((k, i), (k + 1, i), (k + 1, j), (k, j))
            if min(D[a][b] for a, b in q) < oc.RIVER_HALF + 6 and rs[k] < 5200:
                continue
            mb.quad(*((*P[a][b], Z[a][b]) for a, b in q), EARTH if rs[k] > 1500 else SHADE)
    # the river, as one long strip laid over the edges of the hole
    line = oc.river_line()
    H, Q, B = oc.RIVER_HALF, oc.QUAY, oc.BED
    rnd = random.Random(8)
    prev = None
    for i in range(0, len(line) - 1):
        (x0, y0), (x1, y1) = line[i], line[i + 1]
        if math.hypot(x0, y0) > 5400:
            prev = None
            continue
        L = math.dist(line[i], line[i + 1])
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        z = oc.ground(x0, y0)
        bed = lambda q: z - B + 0.9 * math.sin(q / 9 + i * 0.21) + 0.5 * math.sin(q / 3.7 - i * 0.33) - 1.3 * math.exp(-((q - 14 * math.sin(i * 0.09)) / 6) ** 2)  # noqa: E731, B023
        g = lambda q: oc.ground(x0 + nx * q, y0 + ny * q) + 0.05  # noqa: E731, B023
        far = math.hypot(x0, y0) > 2300
        w = H + Q + 14
        sec = [(-w, g(-w)), (-H - Q, g(-H - Q)), (-H - 0.8, z + 0.1), (-H - 0.8, z + 1.0), (-H, z + 1.0), (-H + 0.6, z - 2.6), (-H + 4.0, z - 2.7), (-H + 4.5, z - 5.6), (-H + 8.0, z - 5.7), (-H + 8.5, bed(-H + 8.5))]
        sec += [(q, bed(q)) for q in (-34, -24, -16, -9, -3, 3, 9, 16, 24, 34)]
        sec += [(H - 8.5, bed(H - 8.5)), (H - 8.0, z - 5.7), (H - 4.5, z - 5.6), (H - 4.0, z - 2.7), (H - 0.6, z - 2.6), (H, z + 1.0), (H + 0.8, z + 1.0), (H + 0.8, z + 0.1), (H + Q, g(H + Q)), (w, g(w))]
        mats = [SHADE, FLOOR, STONE, EDGE, STONE, FLOOR, STONE, FLOOR, STONE] + [EARTH] * 11 + [STONE, FLOOR, STONE, FLOOR, STONE, EDGE, STONE, FLOOR, SHADE]
        cur = [(x0 + nx * q, y0 + ny * q, h) for q, h in sec]
        if prev:
            for k in range(len(sec) - 1):
                m = EARTH if far else mats[k]
                mb.quad(prev[k], cur[k], cur[k + 1], prev[k + 1], m) if False else mb.quad(prev[k + 1], prev[k], cur[k], cur[k + 1], m)
        prev = cur
    # the avenues, and their bridges
    W = oc.AVENUE
    for k in range(8):
        pts, r = [], oc.APRON_R - 0.3
        while r < 2250:
            a = oc.avenue_angle(k, r)
            pts.append((r * math.cos(a), r * math.sin(a)))
            r += 9
        hs = [oc.ground(x, y) + 0.09 for x, y in pts]
        wet = [oc.river(x, y)[0] < H + 9 for x, y in pts]
        i = 0
        while i < len(pts):                                            # a bridge runs straight from bank to bank
            if wet[i]:
                j = i
                while j < len(pts) and wet[j]:
                    j += 1
                h0, h1 = hs[max(0, i - 1)], hs[min(len(pts) - 1, j)]
                for q in range(i, min(j, len(pts))):
                    t = (q - i + 1) / (j - i + 1)
                    hs[q] = h0 + (h1 - h0) * t + 1.5 * math.sin(math.pi * t)
                i = j
            i += 1
        prev = None
        for q in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[q], pts[q + 1]
            L = math.dist(pts[q], pts[q + 1])
            nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            z = hs[q]
            side = 1.05 if wet[q] else 0.0
            sec = [(-W - 0.7, z - (2.2 if wet[q] else 0.8)), (-W - 0.7, z + 0.16 + side), (-W, z + 0.16 + side), (-W, z), (W, z), (W, z + 0.16 + side), (W + 0.7, z + 0.16 + side), (W + 0.7, z - (2.2 if wet[q] else 0.8))]
            cur = [(x0 + nx * s, y0 + ny * s, h) for s, h in sec]
            if prev:
                for c, m in enumerate((STONE, EDGE, STONE, FLOOR, STONE, EDGE, STONE)):
                    mb.quad(prev[c + 1], prev[c], cur[c], cur[c + 1], m)
                if wet[q] or wet[q - 1]:
                    mb.quad(prev[0], prev[7], cur[7], cur[0], SHADE)
            if wet[q] and q % 3 == 1 and oc.river(x0, y0)[0] < H - 4:                 # its piers: ribs with spread feet
                for s in (-W * 0.72, 0, W * 0.72):
                    cx, cy, rings = x0 + nx * s, y0 + ny * s, []
                    ux, uy = (x1 - x0) / L, (y1 - y0) / L
                    for t in range(8):
                        zz = z - 1.0 - 11.0 * t / 7
                        f = (t / 7) ** 2.2
                        a_, b_ = 1.0 + 1.9 * f, 1.3 + 1.0 * f
                        rings.append([(cx + ux * a_ * p + nx * b_ * o, cy + uy * a_ * p + ny * b_ * o, zz) for p, o in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
                    ringed(mb, rings, STONE)
            prev = cur
    return mb


PIECES = {"SM_CI_Riser_A": lambda: riser(50, 9, 33.0, 5.4, (), 1), "SM_CI_Riser_B": lambda: riser(35, 7, 20.0, 4.0, (), 2), "SM_CI_Riser_C": lambda: riser(46, 9, 28.0, 5.0, (1, 2, 5), 3),
          "SM_CI_Duct": duct, "SM_CI_Gallery_A": lambda: gallery_house(((-19.2, 5.2, 3), (-9.6, 5.6, 2), (0.4, 5.4, 4), (10.2, 5.4, 3), (19.6, 5.0, 2)), 4), "SM_CI_Gallery_B": lambda: gallery_house(((-11.0, 5.0, 4), (-0.8, 6.0, 3), (10.2, 5.8, 2)), 9),
          "SM_CI_Tower_A": lambda: tower(7, 6.0, 1), "SM_CI_Tower_B": lambda: tower(5, 5.4, 2), "SM_CI_Cistern": cistern, "SM_CI_Hall": hall,
          "SM_CI_Hovel_A": lambda: hovel(1), "SM_CI_Hovel_B": lambda: hovel(5), "SM_CI_Hovel_C": lambda: hovel(9), "SM_CI_Ruin_A": lambda: ruin(3), "SM_CI_Ruin_B": lambda: ruin(8),
          "SM_CI_Tree_A": lambda: tree(1), "SM_CI_Tree_B": lambda: tree(2, 7.4), "SM_CI_Tree_C": lambda: tree(6, 5.4), "SM_CI_Barricade": barricade, "SM_CI_Barge": barge,
          "SM_CI_Smoke_A": lambda: smoke(1), "SM_CI_Smoke_B": lambda: smoke(2, 220, 0.75), "SM_MO_Land": land}


def materials():
    mats = preview_materials()
    for n, c in zip(EXTRA, ((0.74, 0.69, 0.60), (0.42, 0.37, 0.31), (0.05, 0.04, 0.04))):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
        mats.append(m)
    return mats


if __name__ == "__main__":
    reset_scene()
    objs = finish_and_export(PIECES, materials(), DIR, "--export" in sys.argv)
    if "--preview" in sys.argv:
        at = {"Riser_A": (-62, 62), "Riser_B": (-12, 58), "Riser_C": (40, 62), "Duct": (72, 20), "Gallery_A": (-60, 12), "Gallery_B": (-14, 12), "Tower_A": (14, 14), "Tower_B": (32, 14), "Cistern": (50, 16),
              "Hall": (-62, -16), "Hovel_A": (-28, -14), "Hovel_B": (-8, -14), "Hovel_C": (12, -14), "Ruin_A": (32, -14), "Ruin_B": (50, -14), "Tree_A": (-36, -34), "Tree_B": (-26, -34), "Tree_C": (-17, -34),
              "Barricade": (4, -34), "Barge": (32, -34), "Smoke_A": (900, 0), "Smoke_B": (900, 0)}
        for n, o in objs.items():
            o.location = (*at.get(n[6:], (0, 5000)), 0)
        objs["SM_MO_Land"].hide_render = True
        preview_row(DIR, (0, -108, 62), (0, 8, 5), 30)

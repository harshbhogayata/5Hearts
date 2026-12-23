"""Old Mahanagar kit: the white city of the prologue, a thousand years ago.

Builds the ribbed gates (three sizes and the god-king's), the granaries, the plaza with its doors, and
plain city houses as detailed meshes for Unreal (Nanite), at true scale in metres. The look follows the
approved A1 v2 (Docs/references/round-2/A1-old-mahanagar-v2.png): continuous white stone ribs that stand
almost straight at the top and sweep outward at the foot, open galleries between them with a thin worn
gold edge, one high straight-lintelled opening, and low ribbed granaries. The ribs are hollow: they once
carried the fire bird's warm air to the city, so they have dark vent slots near the top.

    python3 Scripts/blender/kits/mahanagar_old_kit.py --preview     # a test render of the tower
    python3 Scripts/blender/kits/mahanagar_old_kit.py --export      # FBX per piece for Unreal

Every piece stands on z = 0 with its front facing -Y.
"""
import math
import os
import random
import sys

import bpy  # noqa: I001
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from fh_common import OUT, reset_scene  # noqa: E402
from prologue_layout import APRON_R, APRON_Z, DOOR_R, GOLD_RINGS, KING_PLATFORM_Z, PLAZA_R, layout  # noqa: E402

DIR = os.path.join(OUT, "mahanagar_old_kit")
STONE, SHADE, GOLD, DARK, BRONZE, FLOOR = range(6)
NAMES = ["M_MO_Limestone", "M_MO_LimestoneRecess", "M_MO_GoldLeaf", "M_MO_Interior", "M_MO_Bronze", "M_MO_Marble"]


class Mesh:
    """Collects quads with a material each, then makes one object."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def quad(self, a, b, c, d, m):
        i = len(self.v)
        self.v += [a, b, c, d]
        self.f.append((i, i + 1, i + 2, i + 3))
        self.m.append(m)

    def poly(self, pts, m):
        i = len(self.v)
        self.v += list(pts)
        self.f.append(tuple(range(i, i + len(pts))))
        self.m.append(m)

    def box(self, x0, x1, y0, y1, z0, z1, m):
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.quad(*(p[k] for k in q), m)

    def sweep(self, outline, profile):
        """Run a moulding round a right-angled outline. profile: [(outward, z, material of the band above)]."""
        n = len(outline)
        nor = []
        for i in range(n):
            (ax, ay), (bx, by) = outline[i], outline[(i + 1) % n]
            l = math.hypot(bx - ax, by - ay)
            nor.append(((by - ay) / l, -(bx - ax) / l))
        rings = []
        for o, z, _ in profile:
            rings.append([(x + o * (nor[i - 1][0] + nor[i][0]), y + o * (nor[i - 1][1] + nor[i][1]), z)
                          for i, (x, y) in enumerate(outline)])
        for k in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                self.quad(rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i], profile[k][2])
        return rings

    def cap(self, ring, m):
        self.poly(ring, m)

    def build(self, name, mats, bevel=0.05):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for mt in mats:
            me.materials.append(mt)
        me.polygons.foreach_set("material_index", self.m)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        w = o.modifiers.new("weld", "WELD")
        w.merge_threshold = 0.001
        if bevel:
            b = o.modifiers.new("bevel", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit = bevel, 2, "ANGLE", math.radians(40)
        return o


# ---------------------------------------------------------------------------- traced from A7a
# Docs/references/round-2/A7a-gate-front.png, straight from the front. Each rib is a list of
# (image row, centre of its front face), read off the left half; 6.56 pixels are one metre, the
# centreline is x = 768 and the ground is y = 968. Then: how far forward its foot comes, where its
# front face stands at the top, how wide the face is at the top and the foot, and its tip's row.
PX, MID, GROUND = 6.56, 768.0, 968.0
TRACE = {
    "outer": dict(pts=[(968, 32), (950, 52), (900, 136), (850, 190), (800, 245), (750, 289), (700, 320), (650, 352), (600, 381),
                       (550, 410), (500, 434), (450, 456), (400, 472), (350, 483), (300, 491), (250, 496), (122, 498)],
                  fwd=5.0, y=-8.0, w=(3.4, 6.6), tip=122, depth=9.0),
    "second": dict(pts=[(968, 222), (950, 236), (900, 283), (850, 314), (800, 346), (750, 369), (700, 391), (650, 412), (600, 431),
                        (550, 449), (500, 465), (450, 480), (400, 490), (350, 499), (300, 505), (250, 509), (200, 512), (43, 515)],
                   fwd=11.0, y=-13.5, w=(3.6, 6.2), tip=43, depth=9.0),
    "third": dict(pts=[(968, 360), (950, 373), (900, 403), (850, 419), (800, 434), (750, 447), (700, 460), (650, 470), (600, 481),
                       (550, 493), (500, 505), (450, 514), (400, 521), (350, 527), (300, 532), (250, 535), (200, 537), (62, 538)],
                  fwd=15.0, y=-16.5, w=(4.0, 5.6), tip=62, depth=9.0),
    "fourth": dict(pts=[(968, 477), (950, 488), (900, 502), (850, 507), (800, 512), (750, 516), (700, 520), (650, 525), (600, 531),
                        (550, 538), (500, 544), (450, 550), (400, 556), (350, 559), (300, 562), (200, 562), (82, 561)],
                   fwd=14.0, y=-16.8, w=(3.5, 5.4), tip=82, depth=9.0),
    "straight": dict(pts=[(968, 584), (900, 586), (650, 591), (550, 595), (400, 600), (300, 598), (200, 590), (104, 582)],
                     fwd=2.5, y=-15.2, w=(3.2, 4.4), tip=104, depth=8.0),
    "inner": dict(pts=[(968, 584), (950, 593), (900, 604), (850, 606), (800, 609), (750, 612), (700, 615), (650, 620), (600, 627),
                       (550, 637), (500, 647), (450, 657), (400, 666), (350, 674), (300, 680), (250, 684), (200, 685), (150, 685)],
                  fwd=10.0, y=-19.0, w=(4.9, 5.4), tip=150, depth=7.0),
    "inner_back": dict(pts=[(968, 612), (700, 634), (600, 656), (500, 681), (400, 698), (300, 707), (200, 712), (150, 711)],
                       fwd=3.0, y=-16.4, w=(3.6, 4.2), tip=150, depth=6.0),
}


def smooth(rows, vals, z):
    """Follow a trace smoothly: a cubic through the points that never overshoots them."""
    zs = [(GROUND - r) / PX for r in rows]
    n = len(zs)
    d = [(vals[k + 1] - vals[k]) / (zs[k + 1] - zs[k]) for k in range(n - 1)]
    m = [d[0]] + [0.0 if d[k - 1] * d[k] <= 0 else 2 * d[k - 1] * d[k] / (d[k - 1] + d[k]) for k in range(1, n - 1)] + [d[-1]]
    if z <= zs[0]:
        return vals[0]
    if z >= zs[-1]:
        return vals[-1] + m[-1] * (z - zs[-1])
    k = max(q for q in range(n - 1) if zs[q] <= z)
    h = zs[k + 1] - zs[k]
    t = (z - zs[k]) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * vals[k] + (t ** 3 - 2 * t ** 2 + t) * h * m[k]
            + (-2 * t ** 3 + 3 * t ** 2) * vals[k + 1] + (t ** 3 - t ** 2) * h * m[k + 1])


def rib_x(name, z):
    """Distance from the centreline to the middle of a rib's front face at height z, in metres."""
    pts = TRACE[name]["pts"]
    return smooth([r for r, _ in pts], [(MID - c) / PX for _, c in pts], z)


def rib_mesh(mb, name, sx, sy, k, dtip=0.0, y_mul=1.0):
    """One hollow rib. sx, sy: which quarter of the gate; k: the gate's size against the king's."""
    tr = TRACE[name]
    tip = (GROUND - tr["tip"]) / PX + dtip
    w1, w0 = tr["w"]
    zs, z = [], 0.0
    while z < tip - 0.3:
        zs.append(z)
        z += 0.45 + 1.15 * min(1.0, z / 45.0)
    zs.append(tip)
    rings = []
    for z in zs:
        x = rib_x(name, z)
        f = max(0.0, 1 - z / 95.0) ** 2.6
        yf = (abs(tr["y"]) + tr["fwd"] * f) * y_mul
        w = (w1 + (w0 - w1) * max(0.0, 1 - z / 70.0) ** 1.5) / 2
        dp = tr["depth"] * (1.0 - 0.22 * z / tip) + tr["fwd"] * f * 0.8
        c = 0.28                                    # small worn corners
        g = 0.30 * w                                # a shallow channel down the front face
        sec = [(-w, 0 + c), (-w + c, 0), (-g - 0.12, 0), (-g, 0.22), (g, 0.22), (g + 0.12, 0), (w - c, 0), (w, c), (w, dp), (-w, dp)]
        rings.append([(sx * (x + a) * k, sy * (yf - b) * k, z * k) for a, b in sec])
    flip = sx * sy > 0
    for i in range(len(rings) - 1):
        n = len(rings[i])
        for j in range(n):
            q = (j + 1) % n
            a, b, c_, d = rings[i][j], rings[i][q], rings[i + 1][q], rings[i + 1][j]
            mb.quad(*((a, b, c_, d) if not flip else (d, c_, b, a)), SHADE if j in (2, 3, 4) else STONE)
    mb.poly(rings[-1] if not flip else rings[-1][::-1], STONE)
    if name in ("second", "third", "fourth", "straight"):  # the vents the warm air came out of
        zc = tip * (0.855 if name in ("second", "third") else 0.90)
        x = rib_x(name, zc)
        yf = (abs(tr["y"])) * y_mul - 0.20
        q = [(sx * (x - 0.32) * k, sy * yf * k, (zc - 1.7) * k), (sx * (x + 0.32) * k, sy * yf * k, (zc - 1.7) * k),
             (sx * (x + 0.32) * k, sy * yf * k, (zc + 1.7) * k), (sx * (x - 0.32) * k, sy * yf * k, (zc + 1.7) * k)]
        mb.quad(*(q if not flip else q[::-1]), DARK)


def pillars(mb, x0, x1, y, z0, z1, n, s):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        mb.box(x - s, x + s, y - s, y + s, z0, z1, STONE)
        mb.box(x - 1.35 * s, x + 1.35 * s, y - 1.35 * s, y + 1.35 * s, z1 - 0.5, z1 - 0.01, STONE)


def slab(mb, hx, hy, z, t, lip=0.35):
    """A gallery floor with a stone edge, a thin gold line and a low solid parapet."""
    mb.box(-hx, hx, -hy, hy, z, z + t, STONE)
    mb.box(-hx - lip, hx + lip, -hy - lip, hy + lip, z + 0.28 * t, z + 0.55 * t, GOLD)
    mb.box(-hx - 0.12, hx + 0.12, -hy - 0.12, hy + 0.12, z + 0.58 * t, z + t + 0.02, STONE)
    for s in (-1, 1):
        y0, y1 = sorted((s * hy, s * (hy - 0.4)))
        mb.box(-hx, hx, y0, y1, z + t, z + t + 1.05, STONE)
        x0, x1 = sorted((s * hx, s * (hx - 0.4)))
        mb.box(x0, x1, -hy + 0.41, hy - 0.41, z + t, z + t + 1.05, STONE)


def rib_gate(k=1.0, seed=1, floors_skip=0):
    """A gate, traced from A7a. k is its size against the god-king's gate (143 m to the highest tip)."""
    rnd = random.Random(seed)
    mb = Mesh()

    def B(x0, x1, y0, y1, z0, z1, m):
        mb.box(min(x0, x1) * k, max(x0, x1) * k, min(y0, y1) * k, max(y0, y1) * k, z0 * k, z1 * k, m)

    for sy in (-1, 1):
        for sx in (-1, 1):
            for name in TRACE:
                rib_mesh(mb, name, sx, sy, k, dtip=0.0 if "inner" in name else rnd.uniform(-2.2, 2.2) + (1.8 if sx > 0 else 0))
    for sx in (-1, 1):                              # one more on each flank, between the two outer ribs
        for sy, y in ((-1, 0.0),):
            rib_mesh(mb, "outer", sx, sy, k, dtip=-5.0, y_mul=0.42)
    g, top = 13.7, 45.9                             # the opening: half its width, and its height
    D = 15.0                                        # half the core's depth
    # solid stone behind the ribs, following the outer curve, with the opening left clear
    z = 0.0
    while z < 126.0:
        dz = 1.6
        xo = rib_x("outer", z + dz) - 1.2
        inner = g if z < top else (24.0 if z > 52 else 0.0)
        if z + dz > top > z:
            dz = top - z
        dd = 7.0 if z > 15 else 10.0
        for s in (-1, 1):
            B(s * max(inner, 0.01), s * xo, -dd, dd, z - 0.01, z + dz, SHADE)
        z += dz
    # the door frame: three straight steps back into the opening
    for t, (o, d) in enumerate(((0.0, D + 2.4), (2.6, D + 3.4), (5.0, D + 1.2))):
        for s in (-1, 1):
            B(s * (g + o), s * (g + o + 2.62), -d, d, 0, top + o * 0.55 - 0.01 * t, STONE)
    B(-g - 7.4, g + 7.4, -D - 2.4, D + 2.4, top, top + 6.2, STONE)
    B(-g - 7.0, g + 7.0, -D - 3.3, D + 3.3, top + 1.6, top + 5.6, STONE)
    B(-g - 7.3, g + 7.3, -D - 3.7, D + 3.7, top + 5.6, top + 6.1, GOLD)
    # open galleries over the lintel, and lower ones in the wings
    levels = [52.7, 63.7, 74.7, 87.0, 98.8, 110.5]
    if floors_skip:
        levels = levels[:1] + levels[2::2]
    tops = levels[1:] + [124.6]
    for z0, z1 in zip(levels, tops):
        hx = 28.0
        B(-hx, hx, -D, D, z0 - 1.5, z0, STONE)
        B(-hx - 0.3, hx + 0.3, -D - 0.35, D + 0.35, z0 - 0.75, z0 - 0.30, GOLD)
        for s in (-1, 1):
            B(-hx, hx, s * (D - 0.25), s * (D - 0.10), z0 + 1.02, z0 + 1.14, GOLD)      # thin rail
            n = 36
            for q in range(n + 1):
                x = -hx + 2 * hx * q / n
                B(x - 0.06, x + 0.06, s * (D - 0.24), s * (D - 0.12), z0, z0 + 1.02, BRONZE)
            for q in range(10):                    # square pillars, set well back
                x = -hx + 3.0 + (2 * hx - 6.0) * q / 9
                B(x - 0.95, x + 0.95, s * (D - 5.2), s * (D - 3.3), z0, z1 - 1.4, STONE)
                B(x - 1.25, x + 1.25, s * (D - 5.5), s * (D - 3.0), z1 - 2.3, z1 - 1.49, STONE)
        B(-hx + 1, hx - 1, -D + 8.5, D - 8.5, z0, z1 - 1.4, DARK)
    for z0 in (25.6, 38.6):
        for s in (-1, 1):
            B(s * (g + 7.7), s * 36, -D - 0.5, D + 0.5, z0 - 1.5, z0, STONE)
            B(s * (g + 7.6), s * 36.2, -D - 0.9, D + 0.9, z0 - 0.75, z0 - 0.30, GOLD)
            for t in (-1, 1):
                B(s * (g + 7.7), s * 36, t * (D + 0.2), t * (D + 0.35), z0 + 1.02, z0 + 1.14, GOLD)
    # the platform between the tips
    B(-26.5, 26.5, -D - 3.5, D + 3.5, 124.4, 126.0, STONE)
    B(-26.8, 26.8, -D - 3.9, D + 3.9, 125.2, 125.75, GOLD)
    # broad stairs climbing back between the feet of the ribs
    steps = 38
    for q in range(steps):
        z0, z1 = 15.2 * q / steps, 15.2 * (q + 1) / steps
        y = 31.0 - 15.0 * q / steps
        xo = rib_x("outer", z1) - 3.0
        for s in (-1, 1):
            for t in (-1, 1):
                B(s * (g + 7.7), s * xo, t * 9.0, t * y, z0 - 0.01, z1, STONE)
    B(-g, g, -D - 3, D + 3, 0, 0.25, FLOOR)
    return mb


def scallop(half, rise, lobes=7, n=6):
    """The outline of a scalloped entrance head, from the right spring to the left, as (x, z above the spring)."""
    pts = []
    for i in range(lobes):
        a0, a1 = math.pi * i / lobes, math.pi * (i + 1) / lobes
        p0, p1 = (half * math.cos(a0), rise * math.sin(a0)), (half * math.cos(a1), rise * math.sin(a1))
        mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        ux, uz = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
        nx, nz = -uz, ux
        if nx * mx + nz * (mz + 0.4 * rise) < 0:
            nx, nz = -nx, -nz
        for k in range(n):
            t = math.pi * k / n
            pts.append((mx + ux * math.cos(t) + 0.8 * nx * math.sin(t), mz + uz * math.cos(t) + 0.8 * nz * math.sin(t)))
    pts.append((-half, 0.0))
    return pts


def granary(scalloped=False, r=24.0, wall=11.0, rise=5.2):
    """A low round store with a ribbed shell roof, a square porch and open doors on a bare floor."""
    mb = Mesh()
    N = 144
    gate = 5.0                                   # half the porch's opening zone
    half = math.asin((gate + 1.0) / r)
    A = lambda i: -math.pi / 2 + half + (2 * math.pi - 2 * half) * i / N  # noqa: E731
    P = lambda i, o, z: ((r + o) * math.cos(A(i)), (r + o) * math.sin(A(i)), z)  # noqa: E731
    prof = [(1.3, 0, STONE), (1.3, 0.8, STONE), (0.8, 1.1, STONE), (0.8, 1.5, STONE), (0.0, 1.9, STONE), (0.0, 5.6, STONE),
            (0.18, 5.7, STONE), (0.18, 6.0, STONE), (0.0, 6.1, STONE), (0.0, 8.3, STONE), (0.18, 8.4, STONE), (0.18, 8.7, STONE),
            (0.0, 8.8, STONE), (0.0, wall - 0.9, STONE), (0.7, wall - 0.5, STONE), (0.85, wall - 0.5, GOLD),
            (0.85, wall - 0.28, STONE), (0.75, wall - 0.2, STONE), (0.75, wall + 0.15, STONE), (-0.3, wall + 0.35, STONE)]
    for (o0, z0, m), (o1, z1, _) in zip(prof, prof[1:]):
        for i in range(N):
            mb.quad(P(i, o0, z0), P(i + 1, o0, z0), P(i + 1, o1, z1), P(i, o1, z1), m)
    if scalloped:  # one band of pierced stone screen, on the front half only
        for i in range(2, 44):
            mb.quad(P(i, 0.03, 6.15), P(i + 1, 0.03, 6.15), P(i + 1, 0.03, 8.25), P(i, 0.03, 8.25), DARK)
        q = lambda u, v, o: ((r + o) * math.cos(A(u)), (r + o) * math.sin(A(u)), v)  # noqa: E731
        for i in range(2, 44):
            for k in range(3):
                z0 = 6.15 + 0.7 * k
                for u0, u1 in ((i, i + 1), (i + 1, i)):   # a plain diagonal lattice
                    t = 0.09
                    mb.quad(q(u0, z0 - t, 0.14), q(u1, z0 + 0.7 - t, 0.14), q(u1, z0 + 0.7 + t, 0.14), q(u0, z0 + t, 0.14), STONE)
            if i % 7 == 2:
                w = 0.012 * 24 / r
                a = A(i)
                c = lambda b, o, z: ((r + o) * math.cos(b), (r + o) * math.sin(b), z)  # noqa: E731
                mb.quad(c(a - w, 0.22, 6.1), c(a + w, 0.22, 6.1), c(a + w, 0.22, 8.3), c(a - w, 0.22, 8.3), STONE)
    for i in range(N):
        mb.quad(P(i + 1, -1.4, 0.3), P(i, -1.4, 0.3), P(i, -1.4, wall), P(i + 1, -1.4, wall), DARK)
    mb.poly([((r - 0.1) * math.cos(2 * math.pi * i / 96), (r - 0.1) * math.sin(2 * math.pi * i / 96), 0.3) for i in range(96)], FLOOR)
    # the shell roof, with thin raised ribs
    K, M, RN = 192, 24, 32
    R0 = r - 0.3

    def dome(a, b, lift=0.0):
        rr = R0 * math.cos(b)
        return (rr * math.cos(a), rr * math.sin(a), wall + 0.35 + rise * math.sin(b) + lift)

    bs = [math.pi / 2 * 0.95 * j / M for j in range(M + 1)]
    for j in range(M):
        for i in range(K):
            a0, a1 = 2 * math.pi * i / K, 2 * math.pi * (i + 1) / K
            mb.quad(dome(a0, bs[j]), dome(a1, bs[j]), dome(a1, bs[j + 1]), dome(a0, bs[j + 1]), STONE)
    for i in range(RN):
        a = 2 * math.pi * i / RN
        for j in range(M):
            w0, w1 = 0.45 / max(2.0, R0 * math.cos(bs[j])), 0.45 / max(2.0, R0 * math.cos(bs[j + 1]))
            L0, L1 = 0.32, 0.32
            mb.quad(dome(a - w0, bs[j], L0), dome(a + w0, bs[j], L0), dome(a + w1, bs[j + 1], L1), dome(a - w1, bs[j + 1], L1), STONE)
            mb.quad(dome(a - w0, bs[j]), dome(a - w0, bs[j], L0), dome(a - w1, bs[j + 1], L1), dome(a - w1, bs[j + 1]), STONE)
            mb.quad(dome(a + w0, bs[j], L0), dome(a + w0, bs[j]), dome(a + w1, bs[j + 1]), dome(a + w1, bs[j + 1], L1), STONE)
    zt = wall + 0.35 + rise
    ring = [(2.6 * math.cos(2 * math.pi * i / 40), 2.6 * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    for i in range(40):
        j = (i + 1) % 40
        mb.quad((*ring[i], zt - 0.6), (*ring[j], zt - 0.6), (*ring[j], zt + 0.75), (*ring[i], zt + 0.75), STONE)
    mb.poly([(*c, zt + 0.75) for c in ring], STONE)
    # the porch
    yf, yb, top = -r - 3.2, -r + 2.2, wall + 1.6
    hw, pw = 3.6, gate + 2.6
    spring = 5.4 if scalloped else 7.4
    for s in (-1, 1):
        x0, x1 = sorted((s * hw, s * pw))
        mb.box(x0, x1, yf, yb, 0, top - 0.01, STONE)
        x0, x1 = sorted((s * (hw + 0.02), s * (hw + 0.14)))
        mb.box(x0, x1, yf - 3.4, yf - 0.1, 0.35, spring + 1.6, BRONZE)      # the open doors
        for zz in (1.2, 3.0, 4.8, 6.4):
            x0, x1 = sorted((s * (hw - 0.05), s * (hw + 0.2)))
            mb.box(x0, x1, yf - 3.4, yf - 0.1, zz, zz + 0.2, BRONZE)
    if scalloped:
        arc = scallop(hw, 3.6)
        for (xa, za), (xb, zb) in zip(arc, arc[1:]):
            for y, flip in ((yf, False), (yb, True)):
                q = [(xb, y, spring + zb), (xa, y, spring + za), (xa, y, top - 0.02), (xb, y, top - 0.02)]
                mb.quad(*(q if not flip else q[::-1]), STONE)
            mb.quad((xa, yf, spring + za), (xb, yf, spring + zb), (xb, yb, spring + zb), (xa, yb, spring + za), STONE)
    else:
        mb.box(-hw - 0.01, hw + 0.01, yf - 0.02, yb, spring, top - 0.02, STONE)
    mb.box(-pw - 0.35, pw + 0.35, yf - 0.35, yb + 0.2, top, top + 0.24, GOLD)
    mb.box(-pw - 0.3, pw + 0.3, yf - 0.3, yb + 0.15, top + 0.25, top + 0.9, STONE)
    for k in range(3):
        mb.box(-pw - 1, pw + 1, yf - 4.6 + 0.6 * k, yb, 0.1 * k, 0.1 * (k + 1) + 0.002, STONE)
    return mb


def annulus(mb, r0, r1, z, m, n=192, a0=0.0, a1=2 * math.pi):
    for i in range(n):
        u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        mb.quad((r0 * math.cos(u), r0 * math.sin(u), z), (r1 * math.cos(u), r1 * math.sin(u), z),
                (r1 * math.cos(v), r1 * math.sin(v), z), (r0 * math.cos(v), r0 * math.sin(v), z), m)


def drop(mb, r, z0, z1, m, n=192, inward=False):
    for i in range(n):
        u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        if inward:
            u, v = v, u
        mb.quad((r * math.cos(u), r * math.sin(u), z0), (r * math.cos(v), r * math.sin(v), z0),
                (r * math.cos(v), r * math.sin(v), z1), (r * math.cos(u), r * math.sin(u), z1), m)


def plaza():
    """The upper plaza with three flush gold rings, its rounded kerb, and the lower paving round it."""
    mb = Mesh()
    edges = [DOOR_R + 0.12]
    for g in GOLD_RINGS:
        edges += [g - 0.32, g + 0.32]
    edges.append(PLAZA_R - 0.6)
    for k in range(len(edges) - 1):
        gold = k % 2 == 1
        annulus(mb, edges[k], edges[k + 1], 0.012 if gold else 0.0, GOLD if gold else FLOOR)
    annulus(mb, PLAZA_R - 0.6, PLAZA_R, 0.16, STONE)
    drop(mb, PLAZA_R - 0.6, 0.0, 0.16, STONE, inward=True)
    drop(mb, PLAZA_R, -0.6, 0.16, STONE)
    annulus(mb, PLAZA_R, PLAZA_R + 1.6, -0.6, STONE)
    drop(mb, PLAZA_R + 1.6, APRON_Z, -0.6, STONE)
    annulus(mb, PLAZA_R + 1.6, APRON_R, APRON_Z, FLOOR)
    annulus(mb, APRON_R, 2600, APRON_Z - 0.02, SHADE)
    drop(mb, DOOR_R + 0.12, -34, 0, DARK, inward=True)
    return mb


def door(side):
    """One of the two half-circle doors over the machine's pit. A hairline seam shows where they meet."""
    mb = Mesh()
    a0, a1 = (math.pi / 2, 3 * math.pi / 2) if side < 0 else (-math.pi / 2, math.pi / 2)
    s = 0.07 * side
    n = 96
    pts = [(DOOR_R * math.cos(a0 + (a1 - a0) * i / n) + s, DOOR_R * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    mb.poly([(x, y, 0.0) for x, y in pts], FLOOR)
    mb.poly([(x, y, -1.6) for x, y in reversed(pts)], DARK)
    for i in range(n + 1):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % (n + 1)]
        mb.quad((xa, ya, -1.6), (xb, yb, -1.6), (xb, yb, 0), (xa, ya, 0), STONE)
    return mb


def house(seed):
    """A plain flat-roofed city house: stacked boxes, deep small windows, a roof wall and a stair hut."""
    rnd = random.Random(seed)
    mb = Mesh()
    parts = [(0, 0, rnd.uniform(16, 24), rnd.uniform(12, 18), rnd.uniform(9, 20))]
    for _ in range(rnd.choice((1, 2, 2))):
        w, d, h = rnd.uniform(8, 13), rnd.uniform(8, 12), rnd.uniform(6, 26)
        parts.append((rnd.uniform(-7, 7), rnd.uniform(-5, 5), w, d, h))
    for cx, cy, w, d, h in parts:
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        mb.box(x0, x1, y0, y1, -1, h, STONE)
        mb.box(x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, h, h + 0.35, STONE)
        for (a, b, c, e) in ((x0, x1, y0, y0 + 0.4), (x0, x1, y1 - 0.4, y1), (x0, x0 + 0.4, y0 + 0.41, y1 - 0.41), (x1 - 0.4, x1, y0 + 0.41, y1 - 0.41)):
            mb.box(a, b, c, e, h + 0.35, h + 1.35, STONE)
        for fl in range(int(h // 3.4)):
            z = 1.3 + 3.4 * fl
            n = int(w // 2.7)
            for i in range(n):
                if rnd.random() < 0.28:
                    continue
                x = x0 + (i + 0.5) * w / n
                for y, s in ((y0, -1), (y1, 1)):
                    a, b = sorted((y + 0.02 * s, y - 0.3 * s))
                    mb.box(x - 0.42, x + 0.42, a, b, z, z + 1.55, DARK)
                    a, b = sorted((y + 0.16 * s, y - 0.1 * s))
                    mb.box(x - 0.6, x + 0.6, a, b, z + 1.58, z + 1.78, STONE)
    cx, cy, w, d, h = parts[0]
    mb.box(cx - 1.6, cx + 1.4, cy - 1.5, cy + 1.7, h + 0.3, h + 3.0, STONE)
    return mb


# ============================================================================ materials for the preview
def preview_materials():
    out = []
    for n, col, rough, metal in ((0, (0.74, 0.69, 0.60), 0.82, 0), (1, (0.55, 0.50, 0.43), 0.9, 0),
                                 (2, (0.83, 0.58, 0.24), 0.36, 1), (3, (0.05, 0.045, 0.04), 0.9, 0),
                                 (4, (0.32, 0.20, 0.10), 0.45, 1), (5, (0.62, 0.58, 0.52), 0.5, 0)):
        m = bpy.data.materials.new(NAMES[n])
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if n in (0, 1, 2, 5):
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            big = nt.nodes.new("ShaderNodeTexNoise")
            big.inputs["Scale"].default_value = 0.12
            big.inputs["Detail"].default_value = 9
            streak = nt.nodes.new("ShaderNodeTexNoise")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (0.16, 0.16, 0.05)
            streak.inputs["Detail"].default_value = 6
            nt.links.new(geo.outputs["Position"], big.inputs["Vector"])
            nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], streak.inputs["Vector"])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            nt.links.new(big.outputs[0], mul.inputs[0])
            nt.links.new(streak.outputs[0], mul.inputs[1])
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.10, 0.30
            dark = tuple(c * (0.66 if n != 2 else 0.35) for c in col)
            ramp.color_ramp.elements[0].color = (*dark, 1)
            ramp.color_ramp.elements[1].color = (*col, 1)
            nt.links.new(mul.outputs[0], ramp.inputs[0])
            nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
            brick = nt.nodes.new("ShaderNodeTexNoise")
            brick.inputs["Scale"].default_value = 2.5
            brick.inputs["Detail"].default_value = 10
            nt.links.new(geo.outputs["Position"], brick.inputs["Vector"])
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Position"], sep.inputs[0])
            fr_ = nt.nodes.new("ShaderNodeMath")
            fr_.operation = "PINGPONG"
            fr_.inputs[1].default_value = 0.7
            nt.links.new(sep.outputs["Z"], fr_.inputs[0])
            joint = nt.nodes.new("ShaderNodeMath")
            joint.operation = "SMOOTH_MIN"
            joint.inputs[1].default_value, joint.inputs[2].default_value = 0.05, 0.02
            nt.links.new(fr_.outputs[0], joint.inputs[0])
            jm = nt.nodes.new("ShaderNodeMath")
            jm.operation = "MULTIPLY_ADD"
            jm.inputs[1].default_value = 14.0
            nt.links.new(joint.outputs[0], jm.inputs[0])
            nt.links.new(brick.outputs[0], jm.inputs[2])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.35
            bump.inputs["Distance"].default_value = 0.15
            nt.links.new(jm.outputs[0], bump.inputs["Height"])
            nt.links.new(bump.outputs[0], b.inputs["Normal"])
        else:
            b.inputs["Base Color"].default_value = (*col, 1)
        out.append(m)
    return out


PIECES = {
    "SM_MO_KingGate": lambda: rib_gate(1.0, seed=3),
    "SM_MO_Gate_A": lambda: rib_gate(0.64, seed=8),
    "SM_MO_Gate_B": lambda: rib_gate(0.73, seed=21),
    "SM_MO_Gate_C": lambda: rib_gate(0.57, seed=34, floors_skip=1),
    "SM_MO_Granary": granary,
    "SM_MO_Granary_Scalloped": lambda: granary(True),
    "SM_MO_Plaza": plaza,
    "SM_MO_Door_W": lambda: door(-1),
    "SM_MO_Door_E": lambda: door(1),
    **{f"SM_MO_House_{c}": (lambda k=i: house(100 + k)) for i, c in enumerate("ABCDE")},
}


def main():
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    mats = preview_materials()
    objs = {}
    for n, fn in PIECES.items():
        flat = any(k in n for k in ("Plaza", "Door", "House"))
        o = fn().build(n, mats, 0 if flat else 0.07)
        objs[n] = o
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        print(f"{n}: {len(e.data.polygons)} faces, size {tuple(round(v, 1) for v in e.dimensions)}")
    if "--export" in sys.argv:
        for n, o in objs.items():
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, n + ".fbx"), use_selection=True, use_mesh_modifiers=True,
                                     mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
        print("exported to", DIR)
    if "--preview" in sys.argv:
        preview(objs)


def preview(objs):
    """A test render from A1's camera, at dusk."""
    sc = bpy.context.scene
    for o in objs.values():
        o.hide_render = True
    for p in layout():
        o = bpy.data.objects.new(p["mesh"] + "_i", objs[p["mesh"]].data)
        for md in objs[p["mesh"]].modifiers:
            if md.type == "WELD":
                o.modifiers.new("weld", "WELD").merge_threshold = 0.001
        if "House" in p["mesh"]:
            o.modifiers.clear()
        o.location = (p["x"], p["y"], p["z"])
        o.rotation_euler.z = math.radians(p["yaw"])
        o.scale = (p.get("scale", 1),) * 3
        sc.collection.objects.link(o)
    w = bpy.data.worlds.new("dusk")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc, sep, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rp.inputs[0])
    rp.color_ramp.elements[0].color = (0.50, 0.07, 0.05, 1)
    rp.color_ramp.elements[1].color = (0.16, 0.11, 0.14, 1)
    rp.color_ramp.elements[1].position = 0.5
    nt.links.new(rp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.9
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.color, s.angle = 1.5, (1.0, 0.46, 0.30), math.radians(6)
    so = bpy.data.objects.new("sun", s)
    so.rotation_euler = (math.radians(77), 0, math.radians(-72))
    sc.collection.objects.link(so)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 28 if "--front" not in sys.argv else 95
    cam.location = (-52, -196, 74) if "--front" not in sys.argv else (0, -420, 60)
    cam.rotation_euler = (Vector((-22, 120, 34) if "--front" not in sys.argv else (0, 236, 62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_end = 8000
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.filepath = os.path.join(DIR, "preview_front.png" if "--front" in sys.argv else "preview.png")
    bpy.ops.render.render(write_still=True)
    print("preview", sc.render.filepath)


if __name__ == "__main__":
    main()

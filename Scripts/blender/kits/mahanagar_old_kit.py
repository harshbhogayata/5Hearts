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
import bmesh  # noqa: I001  (only exists once bpy is loaded)
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from fh_common import OUT, reset_scene  # noqa: E402
from prologue_layout import APRON_R, APRON_Z, DOOR_R, GOLD_RINGS, KING_PLATFORM_Z, PLAZA_R, layout  # noqa: E402

DIR = os.path.join(OUT, "mahanagar_old_kit")
STONE, SHADE, GOLD, DARK, BRONZE, FLOOR, STAIN, EDGE, PLASTER, CLOTH, WOOD = range(11)
NAMES = ["M_MO_Limestone", "M_MO_LimestoneRecess", "M_MO_GoldLeaf", "M_MO_Interior", "M_MO_Bronze", "M_MO_Marble", "M_MO_Stain", "M_MO_LimestoneEdge", "M_MO_Plaster",
         "M_MO_Cloth", "M_MO_Wood"]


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
            b.material = EDGE                              # corners are chipped and paler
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
                  fwd=11.0, y=-17.2, w=(3.4, 6.6), tip=122, depth=4.4),
    "second": dict(pts=[(968, 222), (950, 236), (900, 283), (850, 314), (800, 346), (750, 369), (700, 391), (650, 412), (600, 431),
                        (550, 449), (500, 465), (450, 480), (400, 490), (350, 499), (300, 505), (250, 509), (200, 512), (43, 515)],
                   fwd=16.0, y=-21.0, w=(3.6, 6.2), tip=43, depth=5.6),
    "third": dict(pts=[(968, 360), (950, 373), (900, 403), (850, 419), (800, 434), (750, 447), (700, 460), (650, 470), (600, 481),
                       (550, 493), (500, 505), (450, 514), (400, 521), (350, 527), (300, 532), (250, 535), (200, 537), (62, 538)],
                  fwd=21.5, y=-23.6, w=(4.0, 5.6), tip=62, depth=6.8),
    "fourth": dict(pts=[(968, 477), (950, 488), (900, 502), (850, 507), (800, 512), (750, 516), (700, 520), (650, 525), (600, 531),
                        (550, 538), (500, 544), (450, 550), (400, 556), (350, 559), (300, 562), (200, 562), (82, 561)],
                   fwd=19.0, y=-24.6, w=(3.5, 5.4), tip=82, depth=8.0),
    "straight": dict(pts=[(968, 584), (900, 586), (650, 591), (550, 595), (400, 600), (300, 598), (200, 590), (104, 582)],
                     fwd=3.0, y=-23.6, w=(3.2, 4.4), tip=104, depth=7.5),
    "inner": dict(pts=[(968, 584), (950, 593), (900, 604), (850, 606), (800, 609), (750, 612), (700, 615), (650, 620), (600, 627),
                       (550, 637), (500, 647), (450, 657), (400, 666), (350, 674), (300, 680), (250, 684), (200, 685), (150, 685)],
                  fwd=13.0, y=-27.0, w=(4.9, 5.4), tip=150, depth=6.2),
    "inner_back": dict(pts=[(968, 612), (700, 634), (600, 656), (500, 681), (400, 698), (300, 707), (200, 712), (150, 711)],
                       fwd=4.0, y=-24.2, w=(3.6, 4.2), tip=150, depth=3.6),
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
        df = tr["fwd"] * 2.6 * max(0.0, 1 - z / 95.0) ** 1.6 / 95.0      # how fast the foot comes forward here
        dp = tr["depth"] * (1.0 - 0.18 * z / tip) * min(1.7, math.sqrt(1 + df * df) + 0.25 * f)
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


def facade(mb, k, at, z0, z1, u0, u1, openings, depth, back=SHADE):
    """A stone wall with rooms in it. at(u, out, z) gives a point: u along the wall, out toward the viewer.
    Each opening is (centre, half width, height, sill) and has the city's own shape, a small gate: a flat
    lintel, and sides that sweep outward at the foot. Every room has a pale back wall and a dark doorway."""
    P = lambda u, o, z: tuple(c * k for c in at(u, o, z))  # noqa: E731

    def q(a, b, c, d, m):
        mb.quad(a, b, c, d, m)

    def half(op, z):
        return op[1]

    cuts = {z0, z1}
    for c, hw, h, sill in openings:
        n = 9
        cuts |= {z0 + sill + h * t / n for t in range(n + 1)}
    cuts = sorted(z for z in cuts if z0 - 1e-6 <= z <= z1 + 1e-6)
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-4:
            continue
        mid = (a + b) / 2
        here = sorted(((op[0] - half(op, a), op[0] + half(op, a), op[0] - half(op, b), op[0] + half(op, b))
                       for op in openings if z0 + op[3] < mid < z0 + op[3] + op[2]))
        ua, ub = u0, u0
        for l0, r0, l1, r1 in here:
            q(P(ua, 0, a), P(l0, 0, a), P(l1, 0, b), P(ub, 0, b), STONE)
            q(P(l0, 0, a), P(l0, -depth, a), P(l1, -depth, b), P(l1, 0, b), STONE)       # the reveals
            q(P(r0, -depth, a), P(r0, 0, a), P(r1, 0, b), P(r1, -depth, b), STONE)
            ua, ub = r0, r1
        q(P(ua, 0, a), P(u1, 0, a), P(u1, 0, b), P(ub, 0, b), STONE)
    for c, hw, h, sill in openings:
        w = hw
        lo, hi = z0 + sill, z0 + sill + h
        q(P(c - w, -depth, lo), P(c + w, -depth, lo), P(c + w, -depth, hi), P(c - w, -depth, hi), back)
        q(P(c - w, 0, lo), P(c + w, 0, lo), P(c + w, -depth, lo), P(c - w, -depth, lo), FLOOR)
        q(P(c - hw, -depth, hi), P(c + hw, -depth, hi), P(c + hw, 0, hi), P(c - hw, 0, hi), STONE)
        H = 1.0 / k                                           # a person is the same size at every gate
        dw, dh = min(0.62 * H, hw * 0.3), min(2.4 * H, h * 0.6)                                     # the inner door
        for s0, s1, m in ((0.0, 0.45, DARK),):
            o = -depth + 0.04
            q(P(c + hw * 0.35 - dw * 1.4, o, lo), P(c + hw * 0.35 + dw * 1.4, o, lo), P(c + hw * 0.35 + dw, o, lo + dh * s1), P(c + hw * 0.35 - dw, o, lo + dh * s1), m)
            q(P(c + hw * 0.35 - dw, o, lo + dh * s1), P(c + hw * 0.35 + dw, o, lo + dh * s1), P(c + hw * 0.35 + dw, o, lo + dh), P(c + hw * 0.35 - dw, o, lo + dh), m)
        # a stone bench along one side, against the warm wall
        for sd in (-1, 1):                                                                  # its two slim ribs
            n, top_ = 10, min(h + 0.9 * H, z1 - z0 - sill - 1.1)
            e = [(c + sd * (hw + 0.22 + 0.75 * max(0.0, 1 - i / n / 0.5) ** 2.2), 0.34 + 0.3 * max(0.0, 1 - i / n / 0.5) ** 2, lo + top_ * i / n) for i in range(n + 1)]
            for (ea, oa, za), (eb, ob, zb) in zip(e, e[1:]):
                f = [P(ea - 0.2, oa, za), P(ea + 0.2, oa, za), P(eb + 0.2, ob, zb), P(eb - 0.2, ob, zb)]
                q(*f, STONE)
                q(P(ea - 0.2, 0, za), f[0], f[3], P(eb - 0.2, 0, zb), STONE)
                q(f[1], P(ea + 0.2, 0, za), P(eb + 0.2, 0, zb), f[2], STONE)
            ea, oa, za = e[-1]
            q(P(ea - 0.2, oa, za), P(ea + 0.2, oa, za), P(ea + 0.2, 0, za), P(ea - 0.2, 0, za), STONE)
        bx = c - hw * 0.95
        for (ua, ub, oa, ob) in ((bx, bx + 0.55 * H, -depth + 0.1, -0.6),):
            q(P(ua, ob, lo + 0.45 * H), P(ub, ob, lo + 0.45 * H), P(ub, oa, lo + 0.45 * H), P(ua, oa, lo + 0.45 * H), STONE)
            q(P(ub, ob, lo), P(ub, oa, lo), P(ub, oa, lo + 0.45 * H), P(ub, ob, lo + 0.45 * H), STONE)
            q(P(ua, ob, lo), P(ub, ob, lo), P(ub, ob, lo + 0.45 * H), P(ua, ob, lo + 0.45 * H), STONE)


def balcony(mb, k, at, uc, half, z, out, n=18):
    """A rounded balcony: a thin floor, a tapering underside, a waist-high wall and one worn gold line."""
    H = 1.0 / k
    P = lambda u, o, zz: tuple(c * k for c in at(u, o, zz))  # noqa: E731
    e = [(uc + half * math.cos(math.pi - math.pi * i / n), out * math.sin(math.pi * i / n) ** 0.7) for i in range(n + 1)]

    def ring(sc, z0, o_in=0.0):
        return [P(uc + (u - uc) * sc, o * sc - o_in, z0) for u, o in e]

    for (s0, za), (s1, zb), m in (((0.42, z - 2.6), (0.80, z - 1.3), STONE), ((0.80, z - 1.3), (0.97, z - 0.5), STONE),
                                  ((0.97, z - 0.5), (1.0, z - 0.42), STONE), ((1.0, z - 0.42), (1.0, z + 0.86 * H), STONE),
                                  ((1.02, z + 0.86 * H), (1.02, z + 0.94 * H), GOLD), ((1.0, z + 0.94 * H), (1.0, z + 1.1 * H), STONE)):
        a, b = ring(s0, za), ring(s1, zb)
        for i in range(n):
            mb.quad(a[i], a[i + 1], b[i + 1], b[i], m)
    top, inn, flo = ring(1.0, z + 1.1 * H), ring(0.94, z + 1.1 * H), ring(0.94, z)
    for i in range(n):
        mb.quad(top[i], top[i + 1], inn[i + 1], inn[i], STONE)
        mb.quad(inn[i], inn[i + 1], flo[i + 1], flo[i], STONE)
        mb.quad(flo[i], flo[i + 1], P(e[i + 1][0], 0, z), P(e[i][0], 0, z), FLOOR)


def walkway(mb, k, at, u0, z0, u1, z1, o0, o1, n=40):
    """A stepped walkway that climbs along the wall in one long easy curve, with a solid waist-high side."""
    H = 1.0 / k
    P = lambda u, o, zz: tuple(c * k for c in at(u, o, zz))  # noqa: E731
    f = lambda t: t * t * (3 - 2 * t) * 0.55 + t * 0.45  # noqa: E731
    pts = [(u0 + (u1 - u0) * i / n, z0 + (z1 - z0) * f(i / n)) for i in range(n + 1)]
    if u1 < u0:
        pts = pts[::-1]
    for (ua, za), (ub, zb) in zip(pts, pts[1:]):
        zs = (za + zb) / 2
        mb.quad(P(ua, o1, zs), P(ub, o1, zs), P(ub, o0, zs), P(ua, o0, zs), FLOOR)
        for lo, hi, o, m in ((-0.7, 0.86 * H, 0.0, STONE), (0.86 * H, 0.94 * H, 0.04, GOLD), (0.94 * H, 1.1 * H, 0.0, STONE)):
            mb.quad(P(ua, o1 + o, za + lo), P(ub, o1 + o, zb + lo), P(ub, o1 + o, zb + hi), P(ua, o1 + o, za + hi), m)
        mb.quad(P(ua, o1, za + 1.1 * H), P(ub, o1, zb + 1.1 * H), P(ub, o1 - 0.35, zb + 1.1 * H), P(ua, o1 - 0.35, za + 1.1 * H), STONE)
        mb.quad(P(ub, o1 - 0.35, zb - 0.1), P(ua, o1 - 0.35, za - 0.1), P(ua, o1 - 0.35, za + 1.1 * H), P(ub, o1 - 0.35, zb + 1.1 * H), STONE)
        mb.quad(P(ua, o0, za - 0.7), P(ub, o0, zb - 0.7), P(ub, o1, zb - 0.7), P(ua, o1, za - 0.7), STONE)
    for (u, zz), f in ((pts[0], 1), (pts[-1], -1)):          # close both ends
        c = [P(u, o0, zz - 0.7), P(u, o1, zz - 0.7), P(u, o1, zz), P(u, o0, zz)]
        mb.quad(*(c if f > 0 else c[::-1]), STONE)
        c = [P(u, o1 - 0.35, zz - 0.1), P(u, o1, zz - 0.1), P(u, o1, zz + 1.1 * H), P(u, o1 - 0.35, zz + 1.1 * H)]
        mb.quad(*(c if f > 0 else c[::-1]), STONE)


def rib_gate(k=1.0, seed=1, floors_skip=0):
    """A gate: the ribs traced from A7a, the depth from A7c, and the lived-in rooms of A7a v2, at real size.
    k is its size against the god-king's gate (143 m to the highest tip)."""
    rnd = random.Random(seed)
    mb = Mesh()

    def B(x0, x1, y0, y1, z0, z1, m):
        mb.box(min(x0, x1) * k, max(x0, x1) * k, min(y0, y1) * k, max(y0, y1) * k, z0 * k, z1 * k, m)

    for sy in (-1, 1):
        for sx in (-1, 1):
            for name in TRACE:
                rib_mesh(mb, name, sx, sy, k, dtip=0.0 if "inner" in name else rnd.uniform(-2.2, 2.2) + (1.8 if sx > 0 else 0))
    g, top = 13.7, 45.9                             # the opening: half its width, and its height
    FY = 16.4                                       # the front wall, set back behind the ribs
    XW, BAY = 37.0, 13.2                            # the flank wall, and half its open bay
    levels = [52.7, 63.7, 74.7, 87.0, 98.8, 110.5, 124.4]
    low = [15.2, 25.6, 38.6, 52.7]
    if floors_skip:
        levels = [52.7, 74.7, 98.8, 124.4]
        low = [15.2, 38.6, 52.7]
    # solid stone at the four corners, behind the ribs, following their outer curve
    z = 0.0
    while z < 124.0:
        dz = 1.6
        xo = rib_x("outer", z + dz) - 1.6
        for sx in (-1, 1):
            for sy in (-1, 1):
                B(sx * 27.5, sx * xo, sy * (BAY + 0.6), sy * min(20.5, 17.5 + 6 * max(0, 1 - z / 40)), z - 0.01, z + dz, SHADE)
        z += dz
    # the core: solid, with the passage left clear
    for s in (-1, 1):
        B(s * (g + 0.25), s * (XW - 4.6), -FY + 4.1, FY - 4.1, 0, 52.7, SHADE)
    B(-XW + 4.6, XW - 4.6, -FY + 4.1, FY - 4.1, 52.71, 124.4, SHADE)
    # the door frame: three straight steps back into the opening
    for t, (o, d) in enumerate(((0.0, FY + 5.0), (2.6, FY + 6.4), (5.0, FY + 3.8))):
        for s in (-1, 1):
            B(s * (g + o), s * (g + o + 2.62), -d, d, 0, top + o * 0.55 - 0.01 * t, STONE)
    B(-g - 7.4, g + 7.4, -FY - 5.0, FY + 5.0, top, top + 6.2, STONE)
    B(-g - 7.0, g + 7.0, -FY - 6.3, FY + 6.3, top + 1.6, top + 5.6, STONE)
    B(-g - 7.3, g + 7.3, -FY - 6.7, FY + 6.7, top + 5.6, top + 5.95, GOLD)

    for sy in (-1, 1):                              # front and back
        at = lambda u, o, z, sy=sy: (-u * sy if sy > 0 else u, sy * (FY + o), z)  # noqa: E731
        side = 1 if sy < 0 else -1
        for n, (z0, z1) in enumerate(zip(levels, levels[1:])):
            h = min(6.4, (z1 - z0) - 4.2)
            j = lambda a: a + rnd.uniform(-0.7, 0.7)  # noqa: E731
            ops = [(j(-17.5), 2.0, h * rnd.uniform(0.66, 0.8), 0.0), (j(-6.4), 3.1 + rnd.uniform(0, 0.8), h * rnd.uniform(0.9, 1.0), 0.0),
                   (j(5.4), 2.3 + rnd.uniform(0, 1.0), h * rnd.uniform(0.75, 1.0), 0.0), (j(16.8), 2.1, h * rnd.uniform(0.66, 0.85), 0.0)]
            facade(mb, k, at, z0, z1, -29.0, 29.0, ops, 3.8)
            B(-26.4, 26.4, sy * (FY - 0.1), sy * (FY + 2.6), z0 - 1.0, z0, STONE)          # the landing on each floor
            B(-26.5, 26.5, sy * (FY + 2.55), sy * (FY + 2.72), z0 - 0.42, z0 - 0.20, GOLD)
            if n < len(levels) - 2:                 # and the walkway to the next one, behind the inner ribs
                up = 1 if (n % 2 == 0) == (side > 0) else -1
                walkway(mb, k, at, -23.5 * up, z0, 23.5 * up, z1, 0.0, 3.2 - 0.3 * (n % 2))
        for sx in (-1, 1):                          # balconies in the wings: the fourth rib passes through them
            for z0 in ([25.6, 38.6, 52.7, 63.7, 74.7] if not floors_skip else [38.6, 63.7]):
                xm = (rib_x("fourth", z0) + rib_x("straight", z0)) / 2
                half = max(3.0, (rib_x("third", z0) - rib_x("straight", z0)) / 2 - 0.6)
                xm = rib_x("straight", z0) + half + 1.2
                aw = lambda u, o, z, sx=sx: ((-1 if sy > 0 else 1) * u if False else u, sy * (FY + 1.0 + o), z)  # noqa: E731
                xc = sx * xm
                flat = lambda u, o, z, sy=sy: ((-u if sy > 0 else u), sy * (FY + 1.0 + o), z)  # noqa: E731
                uc = -xc if sy > 0 else xc
                facade(mb, k, flat, z0, z0 + 8.4, uc - half - 1.0, uc + half + 1.0, [(uc, min(2.4, half * 0.5), 4.6, 0.0)], 3.2)
                balcony(mb, k, flat, uc, half + 0.6, z0, 8.6)
    for sx in (-1, 1):                              # the flanks: one tall lived-in bay between the outer ribs
        af = lambda u, o, z, sx=sx: (sx * (XW + o), u * sx, z)  # noqa: E731
        fl = low[:-1] + levels
        facade(mb, k, af, 0.0, fl[0], -BAY - 1.2, BAY + 1.2, [], 0.5)
        for n, (z0, z1) in enumerate(zip(fl, fl[1:])):
            h = min(7.4 if n == 0 else 6.0, (z1 - z0) - 3.6)
            shift = rnd.uniform(-1.2, 1.2)
            if n == 0:
                ops = [(-6.0, 3.3, h, 0.0), (5.6, 2.6, h * 0.86, 0.0)]
            else:
                ops = [(-7.6 + shift, 2.0, h * rnd.uniform(0.7, 0.9), 0.0), (0.2 + shift, 2.8, h, 0.0), (8.0 + shift * 0.6, 1.9, h * rnd.uniform(0.62, 0.85), 0.0)]
            facade(mb, k, af, z0, z1, -BAY - 1.2, BAY + 1.2, ops, 4.0)
            B(sx * (XW - 0.1), sx * (XW + 2.4), -BAY, BAY, z0 - 1.0, z0, STONE)
            B(sx * (XW + 2.35), sx * (XW + 2.52), -BAY, BAY, z0 - 0.42, z0 - 0.20, GOLD)
            if n % 3 == 1:
                balcony(mb, k, af, (-7.6 if n % 2 else 7.4), 4.4, z0, 6.2)
            if 0 < n < len(fl) - 2:
                up = 1 if n % 2 else -1
                walkway(mb, k, af, -12.4 * up, z0, 12.4 * up, z1, 0.0, 3.4 - 0.3 * (n % 2))
        # the sheltered court between the feet of the ribs, and its steps
        B(sx * (XW - 0.2), sx * 56.0, -BAY - 3, BAY + 3, -0.01, 15.2, SHADE)
        for q in range(38):
            z0 = 15.2 - 0.4 * q
            B(sx * 55.9, sx * (56.0 + 0.62 * (q + 1)), -BAY - 4 - 0.12 * q, BAY + 4 + 0.12 * q, z0 - 0.4 - 0.01 * (q % 2), z0 - 0.4 + 0.0, STONE) if z0 > 0.4 else None
            B(sx * 55.9, sx * (56.0 + 0.62 * (q + 1)), -BAY - 4, BAY + 4, max(0.0, z0 - 0.8), max(0.01, z0 - 0.4), STONE)
    # the roof: a flat rim, with the vanes lying shut round the old warm-air vent
    zt = 126.0
    B(-30.5, 30.5, -FY - 6.5, FY + 6.5, 124.4, zt, STONE)
    B(-30.8, 30.8, -FY - 6.9, FY + 6.9, 125.2, 125.6, GOLD)
    V = 56
    for i in range(V):
        a0, a1 = 2 * math.pi * i / V, 2 * math.pi * (i + 1.55) / V
        E = lambda a, t: (  # noqa: E731
            (4.2 + (25.5 - 4.2) * t) * math.cos(a), (3.0 + (FY + 3.0 - 3.0) * t) * math.sin(a))
        prev = None
        for q in range(9):
            t = q / 8
            tw = 0.35 * t                              # the blades curve as they run in, like a folded wing
            (x0, y0), (x1, y1) = E(a0 + tw, t), E(a1 + tw - 0.4 * (2 * math.pi / V) * (1 - t), t)
            z0, z1 = zt + 0.30 + 1.5 * math.sin(math.pi * t) * 0.6, zt + 0.95 + 1.5 * math.sin(math.pi * t) * 0.6
            cur = ((x0 * k, y0 * k, z0 * k), (x1 * k, y1 * k, z1 * k), (x1 * k, y1 * k, (z1 - 0.3) * k))
            if prev:
                mb.quad(prev[0], cur[0], cur[1], prev[1], STONE)
                mb.quad(prev[1], cur[1], cur[2], prev[2], GOLD if q == 8 else STONE)
            prev = cur
    B(-4.0, 4.0, -2.8, 2.8, zt, zt + 0.5, BRONZE)
    # broad stairs climbing back between the feet of the ribs
    steps = 38
    for q in range(steps):
        z0, z1 = 15.2 * q / steps, 15.2 * (q + 1) / steps
        y = 43.0 - 24.0 * q / steps
        xo = rib_x("outer", z1) - 3.2
        for s in (-1, 1):
            for t in (-1, 1):
                B(s * (g + 7.7), s * xo, t * 15.0, t * y, z0 - 0.01, z1, STONE)
    B(-g, g, -FY - 6, FY + 6, 0, 0.25, FLOOR)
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
    """A granary: 48 m across, after A8 v2 and its scale view. 24 ribs run from the hatch over the roof, down the wall and out at the
    foot, holding the grain in. Everything a person touches is at human size, which is what makes it look big:
    a 1.1 m counter, 40 cm air flaps, 55 cm stone rows. Front faces -Y; a = 0 is the middle of the door."""
    mb = Mesh()
    rad = math.radians
    P = lambda a, q, z: (q * math.sin(a), -q * math.cos(a), z)  # noqa: E731
    lean = lambda z: r - 0.45 * (z / wall)  # noqa: E731                            the wall leans in a little
    HATCH, CAP, DW, DH = 1.5, 2.7, 3.6, (5.0 if scalloped else 8.0)
    roof = lambda q: wall + rise * (1 - (min(q, r) / r) ** 2.1)  # noqa: E731
    a_door = math.asin((DW + 0.6) / r)
    bay = rad(30)                                                                   # the counter's bay
    a_c = 1.55 / r

    def arc(q0, z0, q1, z1, a0, a1, m, n=None, flip=False):
        n = n or max(1, int(abs(a1 - a0) / rad(1.25)))
        for i in range(n):
            u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            c = (P(u, q0, z0), P(v, q0, z0), P(v, q1, z1), P(u, q1, z1))
            mb.quad(*(c if not flip else c[::-1]), m)

    # the wall, with the door left out and one opening for the counter
    zs = [0, 1.1, 2.7, 5.4, 7.6, wall - 0.75]
    for z0, z1 in zip(zs, zs[1:]):
        for a0, a1 in ((a_door, bay - a_c), (bay - a_c, bay + a_c), (bay + a_c, 2 * math.pi - a_door)):
            if (z0, z1) == (1.1, 2.7) and a0 == bay - a_c:
                continue
            arc(lean(z0), z0, lean(z1), z1, a0, a1, STONE)
    arc(r + 0.28, 0, r + 0.28, 0.32, a_door, 2 * math.pi - a_door, STONE)           # a low footing
    arc(r + 0.28, 0.32, r, 0.4, a_door, 2 * math.pi - a_door, STONE)
    q = lean(wall - 0.75)
    for (q0, z0), (q1, z1), m in (((q, wall - 0.75), (r + 0.18, wall - 0.62), STONE), ((r + 0.18, wall - 0.62), (r + 0.18, wall - 0.55), GOLD),
                                  ((r + 0.18, wall - 0.55), (r + 0.3, wall - 0.45), STONE), ((r + 0.3, wall - 0.45), (r + 0.3, wall - 0.05), STONE),
                                  ((r + 0.3, wall - 0.05), (r - 0.6, roof(r - 0.6)), STONE)):
        arc(q0, z0, q1, z1, 0, 2 * math.pi, m, n=288)
    # the roof, outside and inside, with one open hatch at the top
    M = 20
    qs = [r - 0.6 - (r - 0.6 - CAP) * j / M for j in range(M + 1)]
    for q0, q1 in zip(qs, qs[1:]):
        arc(q0, roof(q0), q1, roof(q1), 0, 2 * math.pi, STONE, n=192)
        arc(q0 - 0.4, roof(q0) - 0.55, q1 - 0.4, roof(q1) - 0.55, 0, 2 * math.pi, STONE, n=96, flip=True)
    zt = roof(CAP)
    for (q0, z0), (q1, z1), m in (((CAP, zt), (CAP, zt + 0.55), STONE), ((CAP, zt + 0.55), (HATCH, zt + 0.7), STONE),
                                  ((HATCH, zt + 0.7), (HATCH, zt - 0.6), BRONZE), ((HATCH, zt - 0.6), (CAP - 0.4, zt - 0.55), STONE)):
        arc(q0, z0, q1, z1, 0, 2 * math.pi, m, n=64)
    # the inside: a pale wall, a swept floor, and the old grain marks, one under another
    ri = r - 1.1
    a_in = math.asin(DW / ri)
    arc(ri, 0, ri, roof(ri + 0.4) - 0.55, a_in, 2 * math.pi - a_in, STONE, flip=True)
    mb.poly([P(-2 * math.pi * i / 96, r - 0.5, 0.03) for i in range(96)], FLOOR)
    for k, zz in enumerate((9.3, 8.1, 6.6, 4.9, 3.1, 1.6, 0.42)):
        n = 240
        w = lambda a, k=k: 0.09 * math.sin(5 * a + k) + 0.06 * math.sin(13 * a + 2.2 * k) + 0.03 * math.sin(37 * a + k)  # noqa: E731
        t = lambda a, k=k: 0.05 + 0.045 * (1 + math.sin(9 * a + 1.7 * k))  # noqa: E731
        for i in range(n):
            u, v = a_in + (2 * math.pi - 2 * a_in) * i / n, a_in + (2 * math.pi - 2 * a_in) * (i + 1) / n
            mb.quad(P(v, ri - 0.012, zz + w(v) - t(v)), P(u, ri - 0.012, zz + w(u) - t(u)), P(u, ri - 0.012, zz + w(u) + t(u)), P(v, ri - 0.012, zz + w(v) + t(v)), STAIN)

    # the ribs
    foot = lambda z: 0.5 + 1.75 * max(0.0, 1 - z / 4.4) ** 2.3  # noqa: E731
    for i in range(24):
        a = rad(7.5 + 15 * i)
        front = min(a, 2 * math.pi - a) < rad(20)                                    # over the door they stop at the eave
        path = [] if front else [(lean(z) + foot(z), lean(z) - 0.1, z, z) for z in [0.0] + [0.35 * 1.17 ** j for j in range(20) if 0.35 * 1.17 ** j < wall - 1.3]]
        if not front:
            for j in range(7):                                                      # turn over the edge
                t = math.pi / 2 * j / 6
                path.append((r - 0.72 + 0.85 * math.cos(t) + 0.32, r - 0.8, wall - 0.75 + 1.2 * math.sin(t), wall - 0.75 + 0.7 * math.sin(t)))
        for j in range(1, 16):
            q0 = r - 0.7 - (r - 0.7 - CAP + 0.3) * j / 15
            path.append((q0, q0, roof(q0) + 0.42, roof(q0) - 0.05))
        qa, _, za, _ = path[0]                                                       # close the lower end
        w = 0.5 * min(1, qa / 7 + 0.25) + (0.14 if za < 0.1 else 0)
        E = lambda q, z, w, a=a: (q * math.sin(a) + w * math.cos(a), -q * math.cos(a) + w * math.sin(a), z)  # noqa: E731
        if front:
            mb.quad(E(qa + 0.02, za - 0.75, -w), E(qa + 0.02, za - 0.75, w), E(qa, za, w), E(qa, za, -w), STONE)
        for (qa, ba, za, zb0), (qb, bb, zc, zd0) in zip(path, path[1:]):
            wa, wb = (0.5 + 0.14 * max(0, 1 - za / 5)) * min(1, qa / 7 + 0.25), (0.5 + 0.14 * max(0, 1 - zc / 5)) * min(1, qb / 7 + 0.25)
            A = lambda q, z, w, a=a: (q * math.sin(a) + w * math.cos(a), -q * math.cos(a) + w * math.sin(a), z)  # noqa: E731
            mb.quad(A(qa, za, -wa), A(qa, za, wa), A(qb, zc, wb), A(qb, zc, -wb), STONE)
            mb.quad(A(ba, zb0, -wa), A(qa, za, -wa), A(qb, zc, -wb), A(bb, zd0, -wb), STONE)
            mb.quad(A(qa, za, wa), A(ba, zb0, wa), A(bb, zd0, wb), A(qb, zc, wb), STONE)
    # small bronze air flaps at ankle height, hanging shut
    for i in range(24):
        a = rad(15 * i)
        if min(a, 2 * math.pi - a) < rad(25) or abs(a - bay) < 0.05:
            continue
        n = (math.sin(a), -math.cos(a))
        t = (math.cos(a), math.sin(a))
        at = lambda u, o, z, n=n, t=t: ((r + o) * n[0] + u * t[0], (r + o) * n[1] + u * t[1], z)  # noqa: E731
        for u0, u1, z0, z1, o in ((-0.25, 0.25, 0.46, 0.84, 0.05), (-0.29, 0.29, 0.84, 0.90, 0.08)):
            f = [at(u0, o, z0), at(u1, o, z0), at(u1, o, z1), at(u0, o, z1)]
            b = [at(u0, -0.05, z0), at(u1, -0.05, z0), at(u1, -0.05, z1), at(u0, -0.05, z1)]
            mb.quad(*f, BRONZE)
            for j in range(4):
                h = (j + 1) % 4
                mb.quad(f[j], b[j], b[h], f[h], BRONZE)
    # the counter: waist high, its edge worn into a dip, the shutter three quarters down
    n, t = (math.sin(bay), -math.cos(bay)), (math.cos(bay), math.sin(bay))
    at = lambda u, o, z: ((r + o) * n[0] + u * t[0], (r + o) * n[1] + u * t[1], z)  # noqa: E731
    mb.quad(at(-1.7, -0.9, 1.0), at(1.7, -0.9, 1.0), at(1.7, -0.9, 2.8), at(-1.7, -0.9, 2.8), DARK)
    for s in (-1, 1):
        c = [at(s * 1.55, 0.02, 1.1), at(s * 1.55, -0.95, 1.1), at(s * 1.55, -0.95, 2.75), at(s * 1.55, -0.05, 2.75)]
        mb.quad(*(c if s < 0 else c[::-1]), STONE)
    mb.quad(at(-1.6, -0.95, 2.7), at(1.6, -0.95, 2.7), at(1.6, 0.0, 2.7), at(-1.6, 0.0, 2.7), STONE)
    N = 24
    dip = lambda u: 0.055 * max(0.0, 1 - (u / 1.1) ** 2) ** 1.5  # noqa: E731
    for i in range(N):
        u, v = -1.75 + 3.5 * i / N, -1.75 + 3.5 * (i + 1) / N
        mb.quad(at(u, 0.5, 1.1 - dip(u)), at(v, 0.5, 1.1 - dip(v)), at(v, -0.9, 1.1), at(u, -0.9, 1.1), STONE)
        mb.quad(at(u, 0.46, 0.94), at(v, 0.46, 0.94), at(v, 0.5, 1.1 - dip(v)), at(u, 0.5, 1.1 - dip(u)), STONE)
        mb.quad(at(u, -0.1, 0.9), at(v, -0.1, 0.9), at(v, 0.46, 0.94), at(u, 0.46, 0.94), STONE)
    for z0, z1, o in ((1.42, 1.52, 0.02), (1.52, 1.9, -0.06), (1.9, 1.94, -0.02), (1.94, 2.32, -0.06), (2.32, 2.36, -0.02), (2.36, 2.72, -0.06)):
        mb.quad(at(-1.54, o, z0), at(1.54, o, z0), at(1.54, o, z1), at(-1.54, o, z1), BRONZE)
        mb.quad(at(-1.54, -0.2, z0), at(1.54, -0.2, z0), at(1.54, o, z0), at(-1.54, o, z0), BRONZE)
    # the doorway: a small version of the great gate
    yf, yb, top = -r - 1.5, -ri + 0.6, wall - 0.9
    for s in (-1, 1):
        for o, w, dy in ((0.0, 0.42, 0.0), (0.42, 0.42, 0.28), (0.84, 0.9, 0.56)):
            x0, x1 = sorted((s * (DW + o), s * (DW + o + w)))
            mb.box(x0, x1, yf - dy, yb, 0, 8.0 + o - 0.002 * dy, STONE)
        for j in range(3):                                                         # three close ribs on each side
            H_, n_ = wall - 0.35, 26
            x_top, reach, yy = DW + 1.95 + 0.98 * j, 1.2 + 0.85 * j, yf - 1.15 + 0.42 * j
            cur = [(x_top + reach * max(0.0, 1 - z / 6.2) ** 2.4, yy - 0.55 * max(0.0, 1 - z / 5.0) ** 2, z) for z in (H_ * i / n_ for i in range(n_ + 1))]
            for (xa, ya, za), (xb, yb_, zb) in zip(cur, cur[1:]):
                w, back = 0.38, -r + 1.2
                L = lambda x, y, z, s=s: (s * x, y, z)  # noqa: E731
                f = [L(xa - w, ya, za), L(xa + w, ya, za), L(xb + w, yb_, zb), L(xb - w, yb_, zb)]
                i_ = [L(xa - w, back, za), L(xa - w, ya, za), L(xb - w, yb_, zb), L(xb - w, back, zb)]
                o_ = [L(xa + w, ya, za), L(xa + w, back, za), L(xb + w, back, zb), L(xb + w, yb_, zb)]
                for c in (f, i_, o_):
                    mb.quad(*(c if s > 0 else c[::-1]), STONE)
            xe, ye, ze = cur[-1]
            c = [(s * (xe - 0.38), ye, ze), (s * (xe + 0.38), ye, ze), (s * (xe + 0.38), -r + 1.2, ze), (s * (xe - 0.38), -r + 1.2, ze)]
            mb.quad(*(c if s > 0 else c[::-1]), STONE)
        x0, x1 = sorted((s * (DW - 0.18), s * (DW - 0.02)))                          # the doors, folded back inside
        mb.box(x0, x1, yb - 3.0, yb + 0.5, 0.06, DH - 0.25, BRONZE)
        for zz in [0.5 + 1.2 * j for j in range(int((DH - 0.7) / 1.2) + 1)]:
            x0, x1 = sorted((s * (DW - 0.24), s * (DW - 0.17)))
            mb.box(x0, x1, yb - 3.0, yb + 0.5, zz, zz + 0.1, BRONZE)
    w = DW + 1.74
    if scalloped:
        pts = scallop(DW, 3.0)
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            for y, flip in ((yf + 0.02, False), (yb, True)):
                c = [(xb, y, DH + zb), (xa, y, DH + za), (xa, y, 8.02), (xb, y, 8.02)]
                mb.quad(*(c if not flip else c[::-1]), STONE)
            mb.quad((xa, yf + 0.02, DH + za), (xb, yf + 0.02, DH + zb), (xb, yb, DH + zb), (xa, yb, DH + za), STONE)
        for i in (1, 2, 3, 20, 21, 22):                            # pierced stone screens, near the door only
            a0, a1 = rad(7.5 + 15 * i) + 0.028, rad(22.5 + 15 * i) - 0.028
            arc(lean(6.5) + 0.02, 5.5, lean(6.5) + 0.02, 7.5, a0, a1, DARK, n=8)
            for c0 in range(-4, 8):
                for sg in (1, -1):
                    for j in range(8):
                        z0, z1 = 5.5 + 0.25 * j, 5.75 + 0.25 * j
                        f0 = (c0 + j / 4) / 8 if sg > 0 else 1 - (c0 + j / 4) / 8
                        f1 = (c0 + (j + 1) / 4) / 8 if sg > 0 else 1 - (c0 + (j + 1) / 4) / 8
                        if not (0 <= min(f0, f1) and max(f0, f1) <= 1):
                            continue
                        u, v, q0 = a0 + (a1 - a0) * f0, a0 + (a1 - a0) * f1, lean(6.5) + 0.09
                        d = 0.05 / r
                        c = (P(u - d, q0, z0), P(u + d, q0, z0), P(v + d, q0, z1), P(v - d, q0, z1))
                        mb.quad(*c, STONE)
    mb.box(-w, w, yf - 0.01, yb, 8.0, 8.45, STONE)
    mb.box(-w, w, yf - 0.29, yb, 8.45, 8.9, STONE)
    mb.box(-w, w, yf - 0.57, yb, 8.9, top + 0.55, STONE)
    mb.box(-w - 0.02, w + 0.02, yf - 0.61, yf, top + 0.33, top + 0.4, GOLD)
    mb.box(-DW - 1.8, DW + 1.8, yf - 1.6, yb, -0.05, 0.06, STONE)                     # the worn threshold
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
                                 (4, (0.32, 0.20, 0.10), 0.45, 1), (5, (0.62, 0.58, 0.52), 0.5, 0), (6, (0.42, 0.29, 0.15), 0.8, 0), (7, (0.80, 0.76, 0.69), 0.85, 0),
                                 (8, (0.60, 0.56, 0.50), 0.9, 0), (9, (0.52, 0.45, 0.36), 0.95, 0), (10, (0.20, 0.13, 0.08), 0.8, 0)):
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
            fr_.inputs[1].default_value = 0.275          # stone rows 55 cm tall, so big things look big
            nt.links.new(sep.outputs["Z"], fr_.inputs[0])
            joint = nt.nodes.new("ShaderNodeMath")
            joint.operation = "SMOOTH_MIN"
            joint.inputs[1].default_value, joint.inputs[2].default_value = 0.025, 0.01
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
            for md in list(o.modifiers):                                           # one clean mesh of plain triangles:
                bpy.ops.object.modifier_apply(modifier=md.name)                    # Unreal rejected a gate with slivers in it
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            bad = [f for f in bm.faces if f.calc_area() < 1e-7]
            bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY")
            bm.to_mesh(o.data)
            print(f"{n}: {len(bm.faces)} triangles, {len(bad)} slivers removed")
            bm.free()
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

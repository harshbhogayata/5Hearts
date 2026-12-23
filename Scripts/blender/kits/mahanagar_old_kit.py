"""Old Mahanagar kit: the white city of the prologue, a thousand years ago.

Builds the gateway tower (three variants and the god-king's), the granary, the plaza and plain city
blocks as detailed meshes for Unreal (Nanite), at true scale in metres. The look follows
Docs/image-prompts-round-2.md (A1, A7, A8): white limestone, straight lintels, receding storeys with deep
mouldings and blank niches, one thin worn band of gold on every lip. No figures, no arches, no domes
except the granaries' low ones.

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
from fh_common import OUT, reset_scene  # noqa: E402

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


def outline(w, d, cw, cp, sw, sp):
    """A tower's footprint: a rectangle with a projecting centre bay (cw wide, cp deep) on the front and
    back, and a shallower one (sw, sp) on the sides. Anticlockwise from above."""
    x, y, c, s = w / 2, d / 2, cw / 2, sw / 2
    return [(-x, -y), (-c, -y), (-c, -y - cp), (c, -y - cp), (c, -y), (x, -y),
            (x, -s), (x + sp, -s), (x + sp, s), (x, s), (x, y),
            (c, y), (c, y + cp), (-c, y + cp), (-c, y), (-x, y),
            (-x, s), (-x - sp, s), (-x - sp, -s), (-x, -s)]


def cornice(z, u):
    """The lip on top of a storey, with its one thin gold band. u is the storey's unit of detail.
    Kept shallow on purpose: wide lips turn the tower into a pagoda."""
    return [(0.00 * u, z, STONE), (0.08 * u, z + 0.06 * u, STONE), (0.08 * u, z + 0.24 * u, STONE),
            (0.16 * u, z + 0.32 * u, STONE), (0.16 * u, z + 0.40 * u, STONE), (0.30 * u, z + 0.56 * u, STONE),
            (0.34 * u, z + 0.58 * u, GOLD), (0.34 * u, z + 0.70 * u, STONE), (0.28 * u, z + 0.74 * u, STONE),
            (0.28 * u, z + 0.86 * u, STONE), (0.02 * u, z + 0.92 * u, STONE)]


def plinth(z, u):
    return [(0.26 * u, z, STONE), (0.26 * u, z + 0.26 * u, STONE), (0.18 * u, z + 0.32 * u, STONE),
            (0.18 * u, z + 0.42 * u, STONE), (0.06 * u, z + 0.56 * u, STONE), (0.06 * u, z + 0.60 * u, STONE),
            (0.00, z + 0.66 * u, STONE)]


def bays(mb, a, b, z0, z1, rec, kind):
    """Fill one straight run of recessed wall.
    kind "pier": heavy plain masonry with one narrow slot. kind "centre": three tall niches between piers,
    the middle one widest. Short runs are filled solid, which closes the corners."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = ty, -tx
    h = z1 - z0

    def bar(s0, s1, d0, d1, lo, hi, m):
        """A box on the wall: along s0..s1, standing out from d0 to d1, from lo to hi."""
        P = lambda s, o, z: (ax + tx * s + nx * o, ay + ty * s + ny * o, z)  # noqa: E731
        A, B, C, D = P(s0, d1, lo), P(s1, d1, lo), P(s1, d1, hi), P(s0, d1, hi)
        E, F, G, H = P(s0, d0, lo), P(s1, d0, lo), P(s1, d0, hi), P(s0, d0, hi)
        mb.quad(A, B, C, D, m)
        if s0 > 1e-4:  # at a corner the neighbouring run already has this face
            mb.quad(E, A, D, H, m)
        if s1 < L - 1e-4:
            mb.quad(B, F, G, C, m)
        mb.quad(D, C, G, H, m)
        mb.quad(E, F, B, A, m)

    def niche(s0, s1, lo, hi):
        """A blank recess with a stepped frame and a straight lintel."""
        f = 0.14 * (s1 - s0)
        bar(s0, s0 + f, -rec, -0.40 * rec, lo, hi, STONE)
        bar(s1 - f, s1, -rec, -0.40 * rec, lo, hi, STONE)
        bar(s0, s1, -rec, -0.20 * rec, hi, hi + 0.6 * f + 0.02 * h, STONE)
        bar(s0, s1, -rec, -0.15 * rec, lo - 0.03 * h, lo, STONE)

    if L < 3.2 or (kind == "pier" and L < 4.5):
        bar(0, L, -rec, 0.0, z0, z1, STONE)
        return
    if kind == "pier":
        g = min(0.16 * L, 1.7)
        c = L / 2
        bar(0, c - g / 2, -rec, 0.0, z0, z1, STONE)
        bar(c + g / 2, L, -rec, 0.0, z0, z1, STONE)
        bar(c - g / 2, c + g / 2, -rec, 0.0, z0, z0 + 0.12 * h, STONE)
        bar(c - g / 2, c + g / 2, -rec, 0.0, z1 - 0.12 * h, z1, STONE)
        return
    # centre: pier | niche | pier | wide niche | pier | niche | pier
    pr, nn, nw = 0.075 * L, 0.18 * L, 0.34 * L
    at = 0.0
    for k, wd in enumerate((pr, nn, pr, nw, pr, nn, pr)):
        if k % 2 == 0:
            bar(at, at + wd, -rec, 0.0, z0, z1, STONE)
            bar(at - 0.0, at + wd, 0.0, 0.10 * wd, z1 - 0.07 * h, z1, STONE)
        else:
            lo, hi = z0 + 0.09 * h, z0 + (0.84 if wd > nn else 0.76) * h
            bar(at, at + wd, -rec, 0.0, hi + 0.05 * h, z1, STONE)
            bar(at, at + wd, -rec, 0.0, z0, lo - 0.03 * h, STONE)
            niche(at, at + wd, lo, hi)
        at += wd


def kind_of(i, n):
    """Which runs of the 20-sided footprint are centre bays: front, back and the two sides."""
    return "centre" if n == 20 and i in (2, 7, 12, 17) else "pier"


def storey(mb, ol, z, h, u, rec):
    """One storey: plinth, a wall of piers and niches, and the gold-lipped cornice."""
    zp, zc = z + 0.66 * u, z + h - 0.92 * u
    mb.sweep(ol, plinth(z, u) + [(-rec, zp, SHADE), (-rec, zc, STONE)] + cornice(zc, u))
    for i in range(len(ol)):
        bays(mb, ol[i], ol[(i + 1) % len(ol)], zp, zc, rec, kind_of(i, len(ol)))
    return z + h


def gate_tower(w, d, h, tiers, crest=True):
    """A gateway tower with a real passage through its base."""
    mb = Mesh()
    # broad steps
    for k in range(5):
        g = 4.2 - 0.8 * k
        mb.box(-w / 2 - g, w / 2 + g, -d / 2 - g - 2.2, d / 2 + g + 2.2, 0.36 * k, 0.36 * (k + 1), STONE)
    z0 = 1.8
    base_h = 0.29 * h
    door_w, door_h = 0.20 * w, 0.72 * base_h
    cp = 0.09 * d
    u = 0.10 * base_h
    # the base, in two halves with the passage between them
    x, y, c = w / 2, d / 2, 0.23 * w
    g = door_w / 2
    ztop = z0 + door_h
    for sgn in (-1, 1):
        half = [(g, -y - cp), (c, -y - cp), (c, -y), (x, -y), (x, y), (c, y), (c, y + cp), (g, y + cp)]
        if sgn < 0:
            half = [(-px, py) for px, py in reversed(half)]
        rec = 0.9
        mb.sweep(half, plinth(z0, u) + [(-rec, z0 + 0.66 * u, SHADE), (-rec, ztop, STONE), (0, ztop, STONE)])
        for i in range(len(half)):
            a, b = half[i], half[(i + 1) % len(half)]
            if abs(a[0]) == g and abs(b[0]) == g:
                continue  # leave the passage walls plain
            bays(mb, a, b, z0 + 0.66 * u, ztop, rec, "pier")
    mb.box(-g - 0.4, g + 0.4, -y - cp, y + cp, z0 - 0.02, z0 + 0.02, DARK)
    # stepped door frame, front and back: three nested steps, each a little further out
    for sd in (-1, 1):
        for k, (inner, outer, t) in enumerate(((0.9, 1.6, 0.55), (0.35, 1.0, 1.0), (0.0, 0.45, 1.45))):
            yy = sd * (y + cp - 0.2 - 0.013 * k)
            y0, y1 = sorted((yy, sd * (y + cp + t)))
            zi = ztop + inner
            mb.box(-g - outer, -g - inner, y0, y1, z0 - 0.01, zi - 0.011, STONE)
            mb.box(g + inner, g + outer, y0, y1, z0 - 0.01, zi - 0.011, STONE)
            mb.box(-g - outer - 0.013, g + outer + 0.013, y0 - 0.007, y1 + 0.007, zi, ztop + outer, STONE)
        y0, y1 = sorted((sd * (y + cp - 0.1), sd * (y + cp + 1.7)))
        mb.box(-g - 2.1, g + 2.1, y0, y1, ztop + 1.62, ztop + 1.82, GOLD)
    # over the door: the full footprint carries the frieze and the first gold lip
    ol = outline(w, d, 2 * c, cp, 0.4 * d, 0.05 * d)
    fr = z0 + base_h - 0.92 * u
    mb.cap([(px, py, ztop) for px, py in reversed(ol)], SHADE)
    mb.sweep(ol, [(0, ztop, STONE), (0, ztop + 0.35 * (fr - ztop), STONE), (-0.3, ztop + 0.40 * (fr - ztop), SHADE),
                  (-0.3, fr - 0.1 * (fr - ztop), STONE), (0, fr - 0.05 * (fr - ztop), STONE)] + cornice(fr, u))
    z = z0 + base_h
    # storeys, each smaller and shorter than the last
    top = h - 0.055 * h * (1 if crest else 0.3)
    ratio = 0.87
    first = (top - z) * (1 - ratio) / (1 - ratio ** tiers)
    for i in range(tiers):
        th = first * ratio ** i
        k = 0.93 - 0.50 * (i / max(1, tiers - 1)) ** 0.95
        tw, td = w * k, d * (0.22 + 0.76 * k)
        ol = outline(tw, td, 0.40 * tw, 0.085 * td, 0.40 * td, 0.05 * td)
        uu = 0.17 * th
        prev = w if i == 0 else pw_
        mb.box(-prev / 2, prev / 2, -pd_ / 2 if i else -d / 2, pd_ / 2 if i else d / 2, z - 0.10 * u, z + 0.02, SHADE)
        z = storey(mb, ol, z, th, uu, 0.5 + 0.035 * th)
        pw_, pd_ = tw, td
    if crest:  # a smooth, low, rounded gold crest along the ridge
        rx, ry, rz = tw * 0.44, td * 0.34, h - z
        mb.box(-tw * 0.47, tw * 0.47, -td * 0.40, td * 0.40, z - 0.1, z + 0.12 * rz, STONE)
        N, M = 40, 14
        P = [[(rx * (abs(math.cos(a)) ** 0.55) * math.copysign(1, math.cos(a)) * math.cos(b),
               ry * (abs(math.sin(a)) ** 0.8) * math.copysign(1, math.sin(a)) * math.cos(b),
               z + 0.12 * rz + 0.88 * rz * math.sin(b)) for a in (2 * math.pi * i / N for i in range(N))]
             for b in (math.pi / 2 * j / M for j in range(M + 1))]
        for j in range(M):
            for i in range(N):
                mb.quad(P[j][i], P[j][(i + 1) % N], P[j + 1][(i + 1) % N], P[j + 1][i], GOLD)
    else:  # the god-king's platform
        mb.box(-tw / 2 - 1, tw / 2 + 1, -td / 2 - 1, td / 2 + 1, z - 0.1, z + 0.7, STONE)
        mb.box(-tw / 2 - 0.6, tw / 2 + 0.6, -td / 2 - 0.6, td / 2 + 0.6, z + 0.7, z + 0.85, GOLD)
    return mb


def granary(r=17.0, wall=10.0, rise=7.0):
    """A round store with a low dome and tall bronze doors standing open on a bare floor."""
    mb = Mesh()
    N = 96
    half = math.asin(3.0 / r)
    ang = lambda i: -math.pi / 2 + half + (2 * math.pi - 2 * half) * i / N  # noqa: E731  (gap at the front)
    prof = [(1.0, 0, STONE), (1.0, 0.7, STONE), (0.6, 1.0, STONE), (0.6, 1.3, STONE), (0.15, 1.7, STONE),
            (0.0, 1.9, STONE), (0.0, wall - 1.5, STONE), (0.25, wall - 1.3, STONE), (0.25, wall - 0.9, STONE),
            (0.75, wall - 0.5, STONE), (0.85, wall - 0.5, GOLD), (0.85, wall - 0.2, STONE), (0.7, wall - 0.1, STONE),
            (0.7, wall + 0.2, STONE), (-0.6, wall + 0.35, STONE)]
    P = lambda i, o, z: ((r + o) * math.cos(ang(i)), (r + o) * math.sin(ang(i)), z)  # noqa: E731
    for (o0, z0, m), (o1, z1, _) in zip(prof, prof[1:]):
        for i in range(N):
            mb.quad(P(i, o0, z0), P(i + 1, o0, z0), P(i + 1, o1, z1), P(i, o1, z1), m)
    for i in range(0, N + 1, 4):  # shallow ribs up the drum
        a = ang(i)
        da = 0.35 / r
        q = lambda b, o, z: ((r + o) * math.cos(b), (r + o) * math.sin(b), z)  # noqa: E731
        mb.quad(q(a - da, 0.3, 1.8), q(a + da, 0.3, 1.8), q(a + da, 0.3, wall - 1.4), q(a - da, 0.3, wall - 1.4), STONE)
        mb.quad(q(a - da, 0, 1.8), q(a - da, 0.3, 1.8), q(a - da, 0.3, wall - 1.4), q(a - da, 0, wall - 1.4), STONE)
        mb.quad(q(a + da, 0.3, 1.8), q(a + da, 0, 1.8), q(a + da, 0, wall - 1.4), q(a + da, 0.3, wall - 1.4), STONE)
    for i in range(N):  # the inside wall and the bare floor
        mb.quad(P(i + 1, -1.2, 0.3), P(i, -1.2, 0.3), P(i, -1.2, wall), P(i + 1, -1.2, wall), DARK)
    full = [((r - 0.1) * math.cos(2 * math.pi * i / 96), (r - 0.1) * math.sin(2 * math.pi * i / 96), 0.3) for i in range(96)]
    mb.poly(full, FLOOR)
    M = 20
    D = [[((r - 0.6) * math.cos(b) * math.cos(a), (r - 0.6) * math.cos(b) * math.sin(a), wall + 0.35 + rise * math.sin(b))
          for a in (2 * math.pi * i / 96 for i in range(96))] for b in (math.pi / 2 * 0.94 * j / M for j in range(M + 1))]
    for j in range(M):
        for i in range(96):
            mb.quad(D[j][i], D[j][(i + 1) % 96], D[j + 1][(i + 1) % 96], D[j + 1][i], STONE)
    zt = D[-1][0][2]
    cap = [(2.1 * math.cos(2 * math.pi * i / 32), 2.1 * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    for i in range(32):
        j = (i + 1) % 32
        mb.quad((*cap[i], zt - 0.4), (*cap[j], zt - 0.4), (*cap[j], zt + 0.7), (*cap[i], zt + 0.7), STONE)
    mb.poly([(*c, zt + 0.7) for c in cap], GOLD)
    # square-headed porch, and the doors swung open
    yf = -r - 1.6
    for s in (-1, 1):
        x0, x1 = sorted((s * 3.0, s * 4.6))
        mb.box(x0, x1, yf, -r + 1.8, 0, 6.89, STONE)
        x0, x1 = sorted((s * 3.0, s * 3.12))
        mb.box(x0, x1, yf - 3.0, yf - 0.05, 0.35, 6.7, BRONZE)
        for zz in (1.0, 2.6, 4.2, 5.8):
            x0, x1 = sorted((s * 2.94, s * 3.18))
            mb.box(x0, x1, yf - 3.0, yf - 0.05, zz, zz + 0.22, BRONZE)
    mb.box(-4.65, 4.65, yf - 0.05, -r + 1.83, 6.9, 7.88, STONE)
    mb.box(-3.6, 3.6, -r - 0.45, -r + 1.6, 7.87, wall + 0.3, STONE)  # the wall over the door
    mb.box(-4.95, 4.95, yf - 0.33, -r + 1.93, 7.89, 8.13, GOLD)
    mb.box(-4.9, 4.9, yf - 0.3, -r + 1.9, 8.14, 8.6, STONE)
    for k in range(3):
        mb.box(-5.4 - k * 0.0, 5.4, yf - 3.4 + k * 0.6, -r + 1.0, 0.1 * k, 0.1 * (k + 1), STONE)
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
            mp.inputs["Scale"].default_value = (0.35, 0.35, 0.06)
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
            dark = tuple(c * (0.45 if n != 2 else 0.35) for c in col)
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
    "SM_MO_GateTower_A": lambda: gate_tower(34, 22, 90, 6),
    "SM_MO_GateTower_B": lambda: gate_tower(36, 23, 104, 7),
    "SM_MO_GateTower_C": lambda: gate_tower(32, 21, 80, 5),
    "SM_MO_KingTower": lambda: gate_tower(52, 36, 143, 9, crest=False),
    "SM_MO_Granary": granary,
}


def main():
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    mats = preview_materials()
    objs = {}
    for n, fn in PIECES.items():
        o = fn().build(n, mats, 0.06)
        objs[n] = o
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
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
        objs["SM_MO_GateTower_B"].location = (62, 26, 0)
        objs["SM_MO_GateTower_C"].location = (-60, 38, 0)
        objs["SM_MO_KingTower"].location = (4, 130, 0)
        objs["SM_MO_Granary"].location = (36, -14, 0)
        fl = Mesh()
        fl.box(-600, 600, -400, 600, -1, 0, FLOOR)
        fl.build("floor", mats, 0)
        sc = bpy.context.scene
        w = bpy.data.worlds.new("dusk")
        sc.world = w
        w.use_nodes = True
        nt = w.node_tree
        bg = nt.nodes["Background"]
        tc, sep, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], rp.inputs[0])
        rp.color_ramp.elements[0].color = (0.75, 0.16, 0.07, 1)
        rp.color_ramp.elements[1].color = (0.10, 0.06, 0.10, 1)
        rp.color_ramp.elements[1].position = 0.55
        nt.links.new(rp.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.8
        s = bpy.data.lights.new("sun", "SUN")
        s.energy, s.color, s.angle = 3.4, (1.0, 0.50, 0.30), math.radians(2)
        so = bpy.data.objects.new("sun", s)
        so.rotation_euler = (math.radians(78), 0, math.radians(-58))
        sc.collection.objects.link(so)
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.data.lens = 32
        cam.location = (-30, -128, 12)
        cam.rotation_euler = (Vector((12, 20, 46)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam.data.clip_end = 5000
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 40
        sc.cycles.use_denoising = True
        sc.view_settings.view_transform = "AgX"
        sc.render.resolution_x, sc.render.resolution_y = 1120, 630
        sc.render.filepath = os.path.join(DIR, "preview.png")
        bpy.ops.render.render(write_still=True)
        print("preview", sc.render.filepath)


if __name__ == "__main__":
    main()

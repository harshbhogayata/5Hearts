"""Geometry helpers for the underwater architecture kit.

Every kit piece is built as one mesh from many small parts, through a MeshBuilder (MB) that
collects polygons with a surface type, then turns them into a single Blender object with one
material slot per surface. Building with bmesh instead of bpy.ops keeps thousands of parts fast.

Conventions (as in fh_common.py): metres, +Y north, +X east, Z up. Every piece is built with its
pivot at the centre of its base, so z = 0 is the bottom of the piece.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from fh_common import mat

# ---------------------------------------------------------------------------- surface materials
# One placeholder material per surface type. Unreal replaces them with real materials by slot name.
SURFACES = {
    "Concrete":     ((0.50, 0.50, 0.47), 0.9, 1.0, 0.0),
    "Asphalt":      ((0.17, 0.17, 0.18), 0.9, 1.0, 0.0),
    "Glass":        ((0.22, 0.42, 0.46), 0.05, 0.38, 0.0),
    "Steel":        ((0.33, 0.27, 0.23), 0.6, 1.0, 0.6),
    "Paint":        ((0.52, 0.45, 0.31), 0.6, 1.0, 0.0),
    "PalaceStone":  ((0.72, 0.66, 0.55), 0.8, 1.0, 0.0),
    "MosaicBlue":   ((0.12, 0.36, 0.52), 0.4, 1.0, 0.0),
    "MosaicGold":   ((0.80, 0.62, 0.26), 0.4, 1.0, 0.3),
    "AncientStone": ((0.40, 0.42, 0.38), 0.9, 1.0, 0.0),
    "Bronze":       ((0.30, 0.50, 0.40), 0.5, 1.0, 0.8),
    "Copper":       ((0.74, 0.40, 0.20), 0.4, 1.0, 0.9),
}


def surface(name):
    col, rough, alpha, metal = SURFACES[name]
    return mat("M_UW_" + name, col, rough, alpha=alpha, metal=metal)


UV_TILE = 2.0  # box-projected UVs: one texture tile every 2 m, so tiling materials keep a real scale


# ---------------------------------------------------------------------------- the mesh builder
class MB:
    """Collects vertices and faces (each face carries a surface name and a smooth flag)."""

    def __init__(self):
        self.verts = []
        self.faces = []

    def v(self, p):
        self.verts.append(Vector(p))
        return len(self.verts) - 1

    def face(self, ids, m, smooth=False):
        if len(set(ids)) >= 3:
            self.faces.append((tuple(ids), m, smooth))

    def mark(self):
        return len(self.verts)

    def transform(self, M, start=0):
        """Apply a 4x4 matrix to every vertex added since mark() returned start."""
        for i in range(start, len(self.verts)):
            self.verts[i] = M @ self.verts[i]

    def finish(self, name, coll):
        """Make one object. Faces of more than four sides are triangulated (ear clipping), normals
        point outward, and every face gets box-projected UVs at real-world scale."""
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bv = [bm.verts.new(p) for p in self.verts]
        names = []
        for ids, m, sm in self.faces:
            if m not in names:
                names.append(m)
            try:
                f = bm.faces.new([bv[i] for i in ids])
            except ValueError:
                continue
            f.material_index = names.index(m)
            f.smooth = sm
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        ngons = [f for f in bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="EAR_CLIP")
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for lp in f.loops:
                c = lp.vert.co
                u, w = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
                lp[uv].uv = (u / UV_TILE, w / UV_TILE)
        bm.to_mesh(me)
        bm.free()
        for n in names:
            me.materials.append(surface(n))
        o = bpy.data.objects.new(name, me)
        coll.objects.link(o)
        return o


def tris(obj):
    me = obj.data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


# ---------------------------------------------------------------------------- primitives
_BOX_FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def box(mb, c, s, m, R=None):
    """An axis box at centre c with size s; R is an optional 3x3 rotation about the centre."""
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    c = Vector(c)
    ids = []
    for p in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
              (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)):
        p = Vector(p)
        if R is not None:
            p = R @ p
        ids.append(mb.v(c + p))
    for f in _BOX_FACES:
        mb.face([ids[i] for i in f], m)


def box_mm(mb, mn, mx, m):
    box(mb, [(a + b) / 2 for a, b in zip(mn, mx)], [b - a for a, b in zip(mn, mx)], m)


def box_between(mb, a, b, w, h, m, up=(0, 0, 1)):
    """A beam of cross-section w x h running from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    if L < 1e-6:
        return
    t = d / L
    up = Vector(up)
    if abs(t.dot(up)) > 0.99:
        up = Vector((1, 0, 0))
    side = t.cross(up).normalized()
    upv = side.cross(t).normalized()
    R = Matrix((t, side, upv)).transposed()
    box(mb, (a + b) / 2, (L, w, h), m, R)


def loft(mb, rings, m, cap0=True, cap1=True, closed=True, smooth=False):
    """Join rings of equal length with quads. Caps are n-gons (triangulated at finish)."""
    ids = [[mb.v(p) for p in r] for r in rings]
    n = len(ids[0])
    for a, b in zip(ids, ids[1:]):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            mb.face((a[j], a[k], b[k], b[j]), m, smooth)
    if cap0:
        mb.face(list(reversed(ids[0])), m)
    if cap1:
        mb.face(ids[-1], m)
    return ids


def prism(mb, poly, z0, z1, m):
    """Extrude a 2D polygon (list of (x, y)) from z0 to z1."""
    loft(mb, [[(x, y, z0) for x, y in poly], [(x, y, z1) for x, y in poly]], m)


def _basis(d):
    d = Vector(d).normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u).normalized()
    return u, v


def cyl(mb, p0, p1, r0, r1=None, n=12, m="Concrete", caps=True, smooth=True, a0=0.0):
    """A round (or n-sided) segment from p0 to p1, radius r0 tapering to r1."""
    p0, p1 = Vector(p0), Vector(p1)
    r1 = r0 if r1 is None else r1
    u, v = _basis(p1 - p0)
    rings = []
    for p, r in ((p0, r0), (p1, r1)):
        rings.append([p + r * (math.cos(a0 + i * math.tau / n) * u + math.sin(a0 + i * math.tau / n) * v)
                      for i in range(n)])
    ids = [[mb.v(q) for q in r] for r in rings]
    for j in range(n):
        k = (j + 1) % n
        mb.face((ids[0][j], ids[0][k], ids[1][k], ids[1][j]), m, smooth)
    if caps:
        mb.face(list(reversed(ids[0])), m)
        mb.face(ids[1], m)


def tube(mb, path, r, n=6, m="Steel", caps=True, smooth=True):
    """A bent bar along a polyline (rebar, cables, railings)."""
    path = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(path):
        if i == 0:
            d = path[1] - path[0]
        elif i == len(path) - 1:
            d = path[-1] - path[-2]
        else:
            d = (path[i + 1] - path[i]).normalized() + (path[i] - path[i - 1]).normalized()
        u, v = _basis(d)
        rr = r(i) if callable(r) else r
        rings.append([p + rr * (math.cos(j * math.tau / n) * u + math.sin(j * math.tau / n) * v) for j in range(n)])
    loft(mb, rings, m, caps, caps, smooth=smooth)


def lathe(mb, prof, n=24, m="Concrete", smooth=True, closed_profile=False, a0=0.0, a1=math.tau, center=(0, 0, 0)):
    """Turn a profile of (r, z) points around the Z axis. r = 0 points become a single pole vertex."""
    cx, cy, cz = center
    full = abs(a1 - a0 - math.tau) < 1e-6
    segs = n
    cols = segs if full else segs + 1
    grid = []
    for r, z in prof:
        if r <= 1e-6:
            pid = mb.v((cx, cy, cz + z))
            grid.append([pid] * cols)
        else:
            grid.append([mb.v((cx + r * math.cos(a0 + (a1 - a0) * j / segs),
                                cy + r * math.sin(a0 + (a1 - a0) * j / segs), cz + z)) for j in range(cols)])
    rows = len(grid) if closed_profile else len(grid) - 1
    for i in range(rows):
        A, B = grid[i], grid[(i + 1) % len(grid)]
        for j in range(segs):
            k = (j + 1) % cols
            q = [A[j], A[k], B[k], B[j]]
            uniq = []
            for x in q:
                if x not in uniq:
                    uniq.append(x)
            mb.face(uniq, m, smooth)
    return grid


def sweep(mb, path, frames, profile, m, cap=True, smooth=False, closed_path=False):
    """Sweep a closed 2D profile [(a, b)] along a polyline; frames[i] = (A, B) axis vectors at path[i]."""
    rings = []
    for p, (A, B) in zip(path, frames):
        p, A, B = Vector(p), Vector(A), Vector(B)
        rings.append([p + a * A + b * B for a, b in profile])
    if closed_path:
        rings.append(rings[0])
        loft(mb, rings, m, False, False, smooth=smooth)
    else:
        loft(mb, rings, m, cap, cap, smooth=smooth)


def moulding(mb, a, b, profile, m, out=(0, -1, 0), up=(0, 0, 1)):
    """A straight moulding from a to b. Profile points are (out, up) offsets from the line."""
    sweep(mb, [a, b], [(out, up), (out, up)], profile, m)


def ibeam(mb, a, b, h=0.4, w=0.2, tf=0.025, tw=0.015, m="Steel", up=(0, 0, 1)):
    """A steel I-beam from a to b."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    upv = Vector(up)
    if abs(t.dot(upv)) > 0.99:
        upv = Vector((1, 0, 0))
    side = t.cross(upv).normalized()
    upv = side.cross(t).normalized()
    hw, hh = w / 2, h / 2
    prof = [(-hw, -hh), (hw, -hh), (hw, -hh + tf), (tw / 2, -hh + tf), (tw / 2, hh - tf), (hw, hh - tf),
            (hw, hh), (-hw, hh), (-hw, hh - tf), (-tw / 2, hh - tf), (-tw / 2, -hh + tf), (-hw, -hh + tf)]
    sweep(mb, [a, b], [(side, upv), (side, upv)], prof, m)


# ---------------------------------------------------------------------------- broken things
def jag(p0, p1, normal, seg, amp, rng, taper=True):
    """Points from p0 to p1 pushed sideways along normal by random amounts (a broken edge)."""
    p0, p1, normal = Vector(p0), Vector(p1), Vector(normal)
    L = (p1 - p0).length
    n = max(2, int(L / seg) + 1)
    pts = []
    for i in range(n + 1):
        t = i / n
        k = 1.0
        if taper:
            k = min(1.0, 3 * min(t, 1 - t) + 0.25)
        pts.append(p0.lerp(p1, t) + normal * rng.uniform(0, amp) * k)
    return pts


def rebar(mb, p, d, length, rng, r=0.02, droop=0.35):
    """A rusted bar sticking out of broken concrete at p in direction d, sagging as it goes."""
    p, d = Vector(p), Vector(d).normalized()
    a = p + d * length * rng.uniform(0.35, 0.6)
    b = a + (d * rng.uniform(0.4, 0.65) + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3),
                                                    -droop * rng.uniform(0.3, 1.5)))).normalized() * length * 0.5
    tube(mb, [p - d * 0.05, a, b], r, 4, "Steel", caps=False, smooth=False)


def broken_lip(mb, a, b, inward, z_top, thick, rng, depth=0.6, seg=0.7, m="Concrete", bars=True):
    """A broken concrete edge along a-b (at height z_top, thickness thick) reaching into the gap
    on the inward side: the top and underside break at different depths, with rebar sticking out."""
    a = Vector((a[0], a[1], 0))
    b = Vector((b[0], b[1], 0))
    inward = Vector((inward[0], inward[1], 0)).normalized()
    far = jag(a, b, inward, seg, depth, rng)
    n = len(far)
    base = [a.lerp(b, i / (n - 1)) for i in range(n)]
    zt, zb = z_top, z_top - thick
    top_far = [Vector((p.x, p.y, zt - rng.uniform(0, thick * 0.25))) for p in far]
    bot_far = []
    for p, q in zip(far, base):
        k = rng.uniform(0.25, 1.0)
        bot_far.append(Vector((q.x + (p.x - q.x) * k, q.y + (p.y - q.y) * k, zb)))
    I_bt = [mb.v((p.x, p.y, zt)) for p in base]
    I_bb = [mb.v((p.x, p.y, zb)) for p in base]
    I_ft = [mb.v(p) for p in top_far]
    I_fb = [mb.v(p) for p in bot_far]
    for i in range(n - 1):
        mb.face((I_bt[i], I_bt[i + 1], I_ft[i + 1], I_ft[i]), m)
        mb.face((I_bb[i + 1], I_bb[i], I_fb[i], I_fb[i + 1]), m)
        mb.face((I_ft[i], I_ft[i + 1], I_fb[i + 1], I_fb[i]), m)
    mb.face((I_bt[0], I_ft[0], I_fb[0], I_bb[0]), m)
    mb.face((I_bt[-1], I_bb[-1], I_fb[-1], I_ft[-1]), m)
    if bars:
        L = (b - a).length
        for i in range(max(1, int(L / 0.9))):
            t = (i + rng.uniform(0.2, 0.8)) / max(1, int(L / 0.9))
            if rng.random() < 0.7:
                p = a.lerp(b, t) + inward * rng.uniform(0.05, depth * 0.5)
                rebar(mb, (p.x, p.y, zt - thick * rng.uniform(0.25, 0.75)), inward, rng.uniform(0.4, 1.4), rng)


def broken_slab(mb, w, d, t, broken, rng, z0=0.0, m="Concrete", depth=0.9, bars=True, center=(0, 0)):
    """A rectangular slab w x d x t whose listed sides ('N', 'S', 'E', 'W') are broken. The broken
    sides become jagged, ragged on top and underneath, with rebar sticking out."""
    cx, cy = center
    hw, hd = w / 2, d / 2
    corners = {"SW": (-hw, -hd), "SE": (hw, -hd), "NE": (hw, hd), "NW": (-hw, hd)}
    sides = (("S", "SW", "SE", (0, 1)), ("E", "SE", "NE", (-1, 0)), ("N", "NE", "NW", (0, -1)), ("W", "NW", "SW", (1, 0)))
    top, bot = [], []
    for name, c0, c1, inward in sides:
        p0, p1 = Vector(corners[c0] + (0,)), Vector(corners[c1] + (0,))
        if name in broken:
            pts = jag(p0, p1, inward + (0,), 0.6, depth, rng, taper=False)[:-1]
            for p in pts:
                top.append((p.x, p.y))
                k = rng.uniform(0.2, 0.9)
                bot.append((p.x + inward[0] * depth * 0.3 * k, p.y + inward[1] * depth * 0.3 * k))
            if bars:
                L = (p1 - p0).length
                for i in range(int(L / 0.6)):
                    if rng.random() < 0.55:
                        q = p0.lerp(p1, (i + 0.5) / int(L / 0.6)) + Vector(inward + (0,)) * depth * rng.uniform(0.4, 0.9)
                        rebar(mb, (cx + q.x, cy + q.y, z0 + t * rng.uniform(0.3, 0.7)),
                              (-inward[0], -inward[1], 0), rng.uniform(0.3, 1.2), rng)
        else:
            top.append(corners[c0])
            bot.append(corners[c0])
    ring_b = [(cx + x, cy + y, z0) for x, y in bot]
    ring_t = [(cx + x, cy + y, z0 + t - (rng.uniform(0, t * 0.2) if (x, y) not in corners.values() else 0)) for x, y in top]
    loft(mb, [ring_b, ring_t], m)


def face_dedupe(mb, ids, m, smooth=False):
    out = []
    for i in ids:
        if not out or out[-1] != i:
            out.append(i)
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    mb.face(out, m, smooth)


def chamfer_block(mb, c, s, m, rng=None, ch=0.12, jitter=0.0, R=None):
    """A stone block with all twelve edges chamfered, optionally worn by random jitter."""
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    ch = min(ch, hx * 0.45, hy * 0.45, hz * 0.45)
    c = Vector(c)

    def P(x, y, z):
        q = Vector((x, y, z))
        if rng and jitter:
            q += Vector((rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter) * 0.5))
        if R is not None:
            q = R @ q
        return mb.v(c + q)

    octo = ((-hx + ch, -hy), (hx - ch, -hy), (hx, -hy + ch), (hx, hy - ch),
            (hx - ch, hy), (-hx + ch, hy), (-hx, hy - ch), (-hx, -hy + ch))
    caps = ((-hx + ch, -hy + ch), (hx - ch, -hy + ch), (hx - ch, hy - ch), (-hx + ch, hy - ch))
    cmap = (0, 1, 1, 2, 2, 3, 3, 0)
    ob = [P(x, y, -hz + ch) for x, y in octo]
    ot = [P(x, y, hz - ch) for x, y in octo]
    cb = [P(x, y, -hz) for x, y in caps]
    ct = [P(x, y, hz) for x, y in caps]
    for j in range(8):
        k = (j + 1) % 8
        mb.face((ob[j], ob[k], ot[k], ot[j]), m)
        face_dedupe(mb, (cb[cmap[k]], cb[cmap[j]], ob[j], ob[k]), m)
        face_dedupe(mb, (ct[cmap[j]], ct[cmap[k]], ot[k], ot[j]), m)
    mb.face(list(reversed(cb)), m)
    mb.face(ct, m)


def rot(rx=0, ry=0, rz=0):
    """3x3 rotation from degrees about X, then Y, then Z."""
    return (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
            @ Matrix.Rotation(math.radians(rx), 3, "X"))


def M4(loc=(0, 0, 0), rx=0, ry=0, rz=0, s=1.0):
    return Matrix.Translation(loc) @ rot(rx, ry, rz).to_4x4() @ Matrix.Scale(s, 4)


def rng_for(seed):
    return random.Random(seed)


# ---------------------------------------------------------------------------- curves and shells
def arch_curve(w, rise=None, parabolic=0.0, n=40):
    """The underside (intrados) of a smooth arch of span w, as (x, z) points from the left springing
    to the right. It rises straight up from the springing and rounds over the top with no point and
    no cusps. rise is the height of the crown (default w / 2, a half circle; other values give a half
    ellipse). parabolic (0 to about 0.5) narrows the shoulders towards a parabola, like water arching
    over, while the crown stays round."""
    rise = w / 2 if rise is None else rise
    pts = []
    for i in range(n + 1):
        th = math.pi * i / n
        s = math.sin(th)
        pts.append((-w / 2 * math.cos(th), rise * ((1 - parabolic) * s + parabolic * s * s)))
    return pts


def reed(a, ribs, sharp=0.6):
    """Rib shape round a circle: 1 on a rounded ridge, 0 in a narrow groove, with `ribs` ridges in a
    full turn of angle a (radians). Used for scallop-shell domes and ribbed columns."""
    return abs(math.cos(ribs * a / 2)) ** sharp


def wave_line(L, amp, period, lean=0.5, sharp=0.5, per=10, phase=0.0, fade=0.0):
    """A line of rolling waves along a run of length L, as (s, h) points with h swinging amp either
    way. The waves are sea waves (a trochoid): sharp (0 to 0.9) sharpens the crests and flattens the
    troughs, lean (radians) tilts the crests forward along +s. The period is adjusted so a whole
    number of waves fits. fade eases the swing to nothing over that length at both ends."""
    nw = max(1, round(L / period))
    k = math.tau * nw / L
    N = nw * per
    s_shift = math.sin(phase + lean)
    pts = []
    for i in range(N + 1):
        th = math.tau * nw * i / N + phase
        s = L * i / N - sharp / k * (math.sin(th + lean) - s_shift)
        h = amp * math.cos(th)
        if fade > 0:
            h *= min(1.0, max(0.0, s) / fade, max(0.0, L - s) / fade)
        pts.append((s, h))
    return pts


def wave_band(mb, a, b, z, amp, period, thick, depth, m, out=None, off=0.0, lean=0.5, sharp=0.5, per=10, phase=0.0,
              fade=0.0):
    """A ribbon of rolling waves carved along a straight run from a to b ((x, y) points) at height z.
    thick is the ribbon's height, depth how far it stands out from the face. out is the face's
    outward direction (default: to the right of a->b, so a run from west to east faces south). off
    moves the ribbon along out: negative values sink it into the face, -depth / 2 centres it."""
    a = Vector((a[0], a[1], 0.0))
    b = Vector((b[0], b[1], 0.0))
    d = b - a
    L = d.length
    t = d / L
    o = Vector(out).normalized() if out is not None else Vector((t.y, -t.x, 0.0))
    path = [a + t * s + Vector((0, 0, z + h)) + o * off for s, h in wave_line(L, amp, period, lean, sharp, per, phase, fade)]
    fr = frames_planar(path, o)
    sweep(mb, path, [(A, o) for A, _ in fr], [(-thick / 2, 0), (thick / 2, 0), (thick / 2, depth), (-thick / 2, depth)], m)


# One breaking wave, rolling towards +u: a long back, a crest that curls over into a lip, and a
# hollow under the lip. (u, v) from the trough (0, 0.3) to just before the next trough (1, 0.3).
_CREST = ((0.00, 0.28), (0.16, 0.33), (0.32, 0.45), (0.46, 0.62), (0.57, 0.80), (0.66, 0.93), (0.75, 1.00),
          (0.84, 0.99), (0.91, 0.92), (0.94, 0.82), (0.92, 0.73), (0.86, 0.68), (0.80, 0.70), (0.77, 0.74),
          (0.74, 0.70), (0.72, 0.60), (0.74, 0.49), (0.80, 0.40), (0.88, 0.33), (0.95, 0.29))


def crest_outline(L, height, period):
    """The top edge of a run of breaking waves along length L, rolling towards +s, as (s, h) points:
    crests `height` tall, troughs at 0.3 of that. A whole number of waves fits the run."""
    nw = max(1, round(L / period))
    p = L / nw
    pts = []
    for k in range(nw):
        pts += [(k * p + u * p, v * height) for u, v in _CREST]
    pts.append((L, _CREST[0][1] * height))
    return pts


def wave_crest(mb, a, b, z0, height, period, depth, m, out=None, off=0.0):
    """A parapet of breaking waves standing at z0 along a straight run from a to b ((x, y) points),
    rolling towards b: a solid band, depth thick, centred on the line (off moves it along out, the
    face's outward direction, by default to the right of a->b)."""
    a = Vector((a[0], a[1], 0.0))
    b = Vector((b[0], b[1], 0.0))
    d = b - a
    L = d.length
    t = d / L
    o = Vector(out).normalized() if out is not None else Vector((t.y, -t.x, 0.0))
    poly = [(0.0, 0.0)] + crest_outline(L, height, period) + [(L, 0.0)]
    rings = [[a + t * s + o * (off + side * depth / 2) + Vector((0, 0, z0 + h)) for s, h in poly] for side in (-1, 1)]
    loft(mb, rings, m)


def shell_lathe(mb, outer, inner, n, keep, m, smooth=True, rng=None, rough=0.0, bump=None):
    """A thick shell of revolution (dome or drum): outer and inner (r, z) profiles of equal length.
    keep(i, j) says whether the cell between profile points i..i+1 and segment j..j+1 survives;
    missing cells leave broken rims. rough jitters the vertices along broken rims. bump(i, a)
    returns a (dr, dz) offset for the outer surface at profile point i and angle a (carved ribs)."""
    K = len(outer)
    O = [[None] * n for _ in range(K)]
    I = [[None] * n for _ in range(K)]
    kept = [[keep(i, j) for j in range(n)] for i in range(K - 1)]

    def on_rim(i, j):
        cells = []
        for ii in (i - 1, i):
            for jj in (j - 1, j):
                if 0 <= ii < K - 1:
                    cells.append(kept[ii][jj % n])
        return any(cells) and not all(cells)

    for i in range(K):
        for j in range(n):
            a = j * math.tau / n
            dz = da = 0.0
            if rough and rng and on_rim(i, j) and 0 < i < K - 1:
                da = rng.uniform(-0.5, 0.5) * math.tau / n
                dz = rng.uniform(-0.5, 0.5) * (outer[min(i + 1, K - 1)][1] - outer[i - 1][1]) * 0.5
            ro, zo = outer[i]
            ri, zi = inner[i]
            if bump is not None:
                br, bz = bump(i, a)
                ro, zo = ro + br, zo + bz
            O[i][j] = mb.v((ro * math.cos(a + da), ro * math.sin(a + da), zo + dz))
            I[i][j] = mb.v((ri * math.cos(a + da), ri * math.sin(a + da), zi + dz))
    for i in range(K - 1):
        for j in range(n):
            if not kept[i][j]:
                continue
            k = (j + 1) % n
            mb.face((O[i][j], O[i][k], O[i + 1][k], O[i + 1][j]), m, smooth)
            mb.face((I[i][j], I[i + 1][j], I[i + 1][k], I[i][k]), m, smooth)
            # rims where the neighbour is missing
            if i == 0 or not kept[i - 1][j]:
                mb.face((O[i][j], I[i][j], I[i][k], O[i][k]), m)
            if i == K - 2 or not kept[i + 1][j]:
                mb.face((O[i + 1][k], I[i + 1][k], I[i + 1][j], O[i + 1][j]), m)
            if not kept[i][(j - 1) % n]:
                mb.face((O[i + 1][j], I[i + 1][j], I[i][j], O[i][j]), m)
            if not kept[i][k]:
                mb.face((O[i][k], I[i][k], I[i + 1][k], O[i + 1][k]), m)


def frames_planar(path, normal):
    """Frames for sweep() along a polyline lying in a plane: A = in-plane outward normal, B = plane normal."""
    normal = Vector(normal)
    path = [Vector(p) for p in path]
    fr = []
    for i, p in enumerate(path):
        if i == 0:
            t = path[1] - path[0]
        elif i == len(path) - 1:
            t = path[-1] - path[-2]
        else:
            t = path[i + 1] - path[i - 1]
        t.normalize()
        A = t.cross(normal).normalized()
        fr.append((A, normal))
    return fr


def wall_between(mb, a, b, thick, bottoms, tops, m):
    """A straight wall from a to b whose underside and top follow the given heights (jagged openings)."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    d = b - a
    nrm = Vector((-d.y, d.x, 0)).normalized() * thick / 2
    n = len(tops) - 1
    fb, ft, kb, kt = [], [], [], []
    for i in range(n + 1):
        p = a + d * (i / n)
        zb, zt = bottoms[i], max(tops[i], bottoms[i] + 0.05)
        fb.append(mb.v((p.x + nrm.x, p.y + nrm.y, zb)))
        ft.append(mb.v((p.x + nrm.x, p.y + nrm.y, zt)))
        kb.append(mb.v((p.x - nrm.x, p.y - nrm.y, zb)))
        kt.append(mb.v((p.x - nrm.x, p.y - nrm.y, zt)))
    for i in range(n):
        mb.face((fb[i], fb[i + 1], ft[i + 1], ft[i]), m)
        mb.face((kb[i + 1], kb[i], kt[i], kt[i + 1]), m)
        mb.face((ft[i], ft[i + 1], kt[i + 1], kt[i]), m)
        mb.face((fb[i + 1], fb[i], kb[i], kb[i + 1]), m)
    mb.face((kb[0], fb[0], ft[0], kt[0]), m)
    mb.face((fb[n], kb[n], kt[n], ft[n]), m)


def grid_slab(mb, x0, y0, cs, nx, ny, z_top, thick, present, rng, m="Concrete", depth=0.6, broken_fn=None):
    """A slab made of square cells; missing cells leave holes with broken lips (broken_fn(i, j)
    says whether the edge facing missing cell (i, j) is broken; default: inside cells are broken)."""
    for i in range(nx):
        for j in range(ny):
            if not present(i, j):
                continue
            ax, ay = x0 + i * cs, y0 + j * cs
            bx, by = ax + cs, ay + cs
            mb.face([mb.v((ax, ay, z_top)), mb.v((bx, ay, z_top)), mb.v((bx, by, z_top)), mb.v((ax, by, z_top))], m)
            mb.face([mb.v((ax, ay, z_top - thick)), mb.v((ax, by, z_top - thick)), mb.v((bx, by, z_top - thick)),
                     mb.v((bx, ay, z_top - thick))], m)
            for di, dj, a, b in ((0, -1, (ax, ay), (bx, ay)), (1, 0, (bx, ay), (bx, by)),
                                 (0, 1, (bx, by), (ax, by)), (-1, 0, (ax, by), (ax, ay))):
                ni, nj = i + di, j + dj
                if 0 <= ni < nx and 0 <= nj < ny and present(ni, nj):
                    continue
                inside = 0 <= ni < nx and 0 <= nj < ny
                brk = broken_fn(ni, nj) if broken_fn else inside
                if brk:
                    broken_lip(mb, a, b, (di, dj), z_top, thick, rng, depth=depth, seg=max(0.5, cs / 4), m=m,
                               bars=(m == "Concrete"))
                else:
                    mb.face([mb.v((a[0], a[1], z_top - thick)), mb.v((b[0], b[1], z_top - thick)),
                             mb.v((b[0], b[1], z_top)), mb.v((a[0], a[1], z_top))], m)


def rect_path(x0, y0, x1, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def ring_moulding(mb, x0, y0, x1, y1, z, profile, m):
    """A moulding running round a rectangle (cornices, plinths). Profile is (out, up)."""
    pts = rect_path(x0, y0, x1, y1, z)
    rings = []
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for p in pts:
        ox, oy = (1 if p[0] > cx else -1), (1 if p[1] > cy else -1)
        ring = []
        for a, b in profile:
            ring.append((p[0] + ox * a, p[1] + oy * a, p[2] + b))
        rings.append(ring)
    rings.append(rings[0])
    # loft the corner rings round the rectangle; each ring is a profile, so join ring k to k+1
    for ra, rb in zip(rings, rings[1:]):
        ia = [mb.v(q) for q in ra]
        ib = [mb.v(q) for q in rb]
        n = len(ia)
        for j in range(n):
            k = (j + 1) % n
            mb.face((ia[j], ia[k], ib[k], ib[j]), m)

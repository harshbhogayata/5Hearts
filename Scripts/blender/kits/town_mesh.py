"""Mesh-building helpers for the Five Hearts kits.

Pieces are built from plain vertex and face lists instead of bpy.ops, so a whole kit builds in
seconds and every part (each plank, sheet or rope) can carry its own colour. One MeshBuilder (MB)
becomes one mesh object, which is one kit piece and one Unreal static mesh.

Surfaces: every face belongs to one surface type (wood, rope, sailcloth, metal, panel, stone,
paper). Each surface becomes one material slot, M_TOWN_<Surface>, so Unreal gets a handful of
materials to replace with real ones. Each part's own colour (paint, weathering, a patched plank)
goes in a colour attribute called "Col", which Unreal imports as vertex colour. Every mesh also
gets box-mapped UVs at real scale (1 UV unit = 1 m) so tiling textures land at true size.

Units are metres, Z up. Colours here are written in sRGB, as you would pick them by eye.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

# ----------------------------------------------------------------------------- colour

def lin(c):
    """sRGB (0..1) to linear, for Blender colour attributes and materials."""
    def f(u):
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4
    return tuple(f(u) for u in c[:3])


def vary(c, rng, v=0.10, s=0.02):
    """A small random change in brightness and hue, so no two planks match."""
    k = 1 + rng.uniform(-v, v)
    return tuple(min(1.0, max(0.0, u * k + rng.uniform(-s, s))) for u in c[:3])


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# The palette, sRGB. Sun-bleached, salt-worn, repaired.
WOOD = (0.58, 0.47, 0.35)
WOOD_OLD = (0.55, 0.53, 0.48)     # silvered by salt and sun
WOOD_NEW = (0.74, 0.58, 0.40)     # a recent repair
WOOD_DARK = (0.38, 0.29, 0.21)    # wet, tarred or underwater
ROPE = (0.70, 0.60, 0.43)
ROPE_OLD = (0.52, 0.48, 0.40)
ROPE_SYN = (0.34, 0.50, 0.58)     # salvaged drowned-age line, faded blue
CLOTH = (0.86, 0.80, 0.68)
CLOTH_COLS = [(0.74, 0.32, 0.22), (0.82, 0.62, 0.30), (0.26, 0.52, 0.54), (0.30, 0.34, 0.52),
              (0.44, 0.56, 0.38), (0.88, 0.86, 0.80), (0.70, 0.44, 0.50)]
GALV = (0.62, 0.64, 0.63)
RUST = (0.52, 0.31, 0.20)
RUST_DARK = (0.36, 0.22, 0.16)
METAL_DARK = (0.26, 0.27, 0.28)
PANEL = (0.80, 0.84, 0.82)        # drowned-age composite: smooth, pale, water-shaped
PANEL_COLS = [(0.80, 0.84, 0.82), (0.44, 0.64, 0.64), (0.82, 0.76, 0.64), (0.58, 0.70, 0.76),
              (0.90, 0.90, 0.86)]
SEALANT = (0.20, 0.24, 0.26)
STONE = (0.63, 0.59, 0.51)
STONE_WET = (0.34, 0.40, 0.36)
ALGAE = (0.24, 0.36, 0.27)
CONCRETE = (0.56, 0.56, 0.53)
CLAY = (0.70, 0.42, 0.28)
PAPER = (0.98, 0.58, 0.20)
PAPER_COLS = [(0.98, 0.58, 0.20), (0.94, 0.36, 0.20), (0.99, 0.80, 0.36), (0.97, 0.93, 0.85),
              (0.95, 0.48, 0.42)]
NET_COLS = [(0.38, 0.50, 0.42), (0.32, 0.44, 0.56), (0.80, 0.50, 0.26)]
PAINT = {"blue_door": (0.13, 0.33, 0.70), "teal": (0.22, 0.50, 0.50), "red": (0.58, 0.26, 0.20),
         "ochre": (0.76, 0.58, 0.28), "white": (0.84, 0.82, 0.76), "green": (0.36, 0.55, 0.44),
         "sky": (0.46, 0.62, 0.74)}

# ----------------------------------------------------------------------------- surfaces

SURFACES = {  # surface: (material name, base sRGB colour, roughness, metallic)
    "wood": ("M_TOWN_Wood", WOOD, 0.85, 0.0),
    "rope": ("M_TOWN_Rope", ROPE, 0.95, 0.0),
    "sailcloth": ("M_TOWN_Sailcloth", CLOTH, 0.9, 0.0),
    "metal": ("M_TOWN_SalvageMetal", GALV, 0.55, 0.6),
    "panel": ("M_TOWN_SalvagePanel", PANEL, 0.35, 0.1),
    "stone": ("M_TOWN_Stone", STONE, 0.9, 0.0),
    "paper": ("M_TOWN_Paper", PAPER, 0.8, 0.0),
}
SURF_ORDER = list(SURFACES)

_kmats = {}


def surface_material(s):
    """One material per surface type. Its base colour comes from the 'Col' attribute, so the
    Cycles preview shows each part's own colour; Workbench uses the attribute directly."""
    if s in _kmats and _kmats[s].name in bpy.data.materials:
        return _kmats[s]
    name, col, rough, metal = SURFACES[s]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*lin(col), 1)
    _kmats[s] = m
    return m


def plain_material(name, col, rough=0.5, metal=0.0, alpha=1.0):
    """A material for context objects (water, stone of the kings) that also uses 'Col'."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*lin(col), alpha)
    return m


# ----------------------------------------------------------------------------- transforms

def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(rx=0.0, ry=0.0, rz=0.0):
    """Rotation in degrees, XYZ order."""
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix().to_4x4()


def S(sx=1.0, sy=1.0, sz=1.0):
    return Matrix.Diagonal((sx, sy, sz, 1.0))


I4 = Matrix.Identity(4)


def axis_matrix(a, b):
    """Maps local +Z onto the segment a -> b, origin at a. Returns (matrix, length)."""
    a = Vector(a)
    d = Vector(b) - a
    L = d.length
    z = d / L
    x = z.orthogonal().normalized()
    y = z.cross(x)
    M = Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))
    return M, L


def seg_matrix(a, b, up=(0, 0, 1)):
    """Maps local +Y onto a -> b, centred between them, with local +Z as close to 'up' as it can.
    Local X is the width across the segment. Returns (matrix, length)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    y = d / L
    u = Vector(up).normalized()
    if abs(y.dot(u)) > 0.999:
        u = Vector((1, 0, 0)) if abs(y.x) < 0.9 else Vector((0, 1, 0))
    x = y.cross(u).normalized()
    z = x.cross(y).normalized()
    c = (a + b) / 2
    M = Matrix(((x.x, y.x, z.x, c.x), (x.y, y.y, z.y, c.y), (x.z, y.z, z.z, c.z), (0, 0, 0, 1)))
    return M, L


def newell(pts):
    n = Vector((0.0, 0.0, 0.0))
    k = len(pts)
    for i in range(k):
        a, b = pts[i], pts[(i + 1) % k]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


def hnoise(p, seed=0):
    """Deterministic noise in -1..1 from a position, so duplicated vertices move together."""
    x, y, z = (int(round(p[0] * 997)), int(round(p[1] * 997)), int(round(p[2] * 997)))
    h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return ((h & 0xFFFFFF) / float(0xFFFFFF)) * 2 - 1


def catenary(p0, p1, sag, n):
    """Points on a hanging line from p0 to p1 that dips 'sag' metres at the middle (a parabola,
    close enough to a true catenary for rope this tight)."""
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t)
        p.z -= 4 * sag * t * (1 - t)
        pts.append(p)
    return pts


# ----------------------------------------------------------------------------- builder

class MB:
    """Collects faces with a surface type, a colour and a smooth flag each."""

    def __init__(self):
        self.v, self.f, self.fs, self.fc, self.sm = [], [], [], [], []

    def add(self, verts, faces, surf, col, M=None, smooth=False, orient=None):
        """verts and faces in local space; M places them. orient fixes winding before the
        transform: None trusts the given order, 'convex' points faces away from the centroid,
        a point points them away from it, a callable(centre) gives the wanted direction.
        col is an sRGB tuple or a callable(face_index, local_centre) -> sRGB."""
        vl = [Vector(p) for p in verts]
        fn = None
        if orient == "convex":
            cen = sum(vl, Vector()) / len(vl)
            fn = lambda c: c - cen  # noqa: E731
        elif orient is not None and not callable(orient):
            o = Vector(orient)
            fn = lambda c: c - o  # noqa: E731
        elif callable(orient):
            fn = orient
        base = len(self.v)
        self.v.extend([(M @ p) if M is not None else p for p in vl])
        for k, face in enumerate(faces):
            idx = list(face)
            pts = [vl[i] for i in idx]
            c = sum(pts, Vector()) / len(pts)
            if fn is not None and newell(pts).dot(fn(c)) < 0:
                idx.reverse()
            self.f.append([base + i for i in idx])
            self.fs.append(surf)
            self.fc.append(col(k, c) if callable(col) else col)
            self.sm.append(smooth[k] if isinstance(smooth, (list, tuple)) else smooth)
        return base

    def merge(self, other, M=None):
        base = len(self.v)
        self.v.extend([(M @ p) if M is not None else Vector(p) for p in other.v])
        for f in other.f:
            self.f.append([base + i for i in f])
        self.fs += other.fs
        self.fc += other.fc
        self.sm += other.sm

    def jitter(self, start, amp, seed=0, keep_floor=None):
        """Roughen vertices added since 'start' (for stone and heaped nets)."""
        for i in range(start, len(self.v)):
            p = self.v[i]
            d = Vector((hnoise(p, seed), hnoise(p, seed + 1), hnoise(p, seed + 2))) * amp
            q = p + d
            if keep_floor is not None and q.z < keep_floor:
                q.z = keep_floor
            self.v[i] = q

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def bounds(self):
        xs = [p.x for p in self.v]
        ys = [p.y for p in self.v]
        zs = [p.z for p in self.v]
        return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))

    def build(self, name, coll=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        nf = len(me.polygons)
        if nf != len(self.f):
            raise RuntimeError(f"{name}: {len(self.f)} faces became {nf}")
        surfs = [s for s in SURF_ORDER if s in set(self.fs)] + sorted(set(self.fs) - set(SURF_ORDER))
        for s in surfs:
            me.materials.append(surface_material(s) if s in SURFACES else bpy.data.materials[s])
        mi = {s: i for i, s in enumerate(surfs)}
        me.polygons.foreach_set("material_index", [mi[s] for s in self.fs])
        me.polygons.foreach_set("use_smooth", self.sm)
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        cols = []
        for poly, c in zip(me.polygons, self.fc):
            cols.extend((*lin(c), 1.0) * poly.loop_total)
        ca.data.foreach_set("color", cols)
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        # box-mapped UVs at real scale (1 UV unit = 1 m), projected along each face's main axis,
        # so tiling surface textures (Megascans wood, rope, metal, stone) land at true size
        uv = me.uv_layers.new(name="UVMap")
        co = [v.co for v in me.vertices]
        uvs = []
        for poly in me.polygons:
            n = poly.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for li in range(poly.loop_start, poly.loop_start + poly.loop_total):
                p = co[me.loops[li].vertex_index]
                if ax == 0:
                    uvs += (p.y * (1 if n.x > 0 else -1), p.z)
                elif ax == 1:
                    uvs += (p.x * (-1 if n.y > 0 else 1), p.z)
                else:
                    uvs += (p.x, p.y * (1 if n.z > 0 else -1))
        uv.data.foreach_set("uv", uvs)
        me.update()
        ob = bpy.data.objects.new(name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        return ob


# ----------------------------------------------------------------------------- primitives

def box(mb, surf, col, size, M=None, ch=0.0):
    """A box centred on the origin, size (dx, dy, dz). ch > 0 gives a one-segment chamfer on
    every edge, the cheapest bevel that still catches light (44 triangles)."""
    a, b, c = size[0] / 2, size[1] / 2, size[2] / 2
    ch = min(ch, a * 0.45, b * 0.45, c * 0.45)
    if ch <= 1e-5:
        verts = [(sx * a, sy * b, sz * c) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
        return mb.add(verts, faces, surf, col, M, orient="convex")
    verts, idx = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                idx[(sx, sy, sz, 0)] = len(verts)
                verts.append((sx * a, sy * (b - ch), sz * (c - ch)))
                idx[(sx, sy, sz, 1)] = len(verts)
                verts.append((sx * (a - ch), sy * b, sz * (c - ch)))
                idx[(sx, sy, sz, 2)] = len(verts)
                verts.append((sx * (a - ch), sy * (b - ch), sz * c))
    q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    faces = []
    for s in (-1, 1):
        faces.append([idx[(s, u, w, 0)] for u, w in q])
        faces.append([idx[(u, s, w, 1)] for u, w in q])
        faces.append([idx[(u, w, s, 2)] for u, w in q])
    for u in (-1, 1):
        for w in (-1, 1):
            faces.append([idx[(-1, u, w, 1)], idx[(1, u, w, 1)], idx[(1, u, w, 2)], idx[(-1, u, w, 2)]])
            faces.append([idx[(u, -1, w, 0)], idx[(u, 1, w, 0)], idx[(u, 1, w, 2)], idx[(u, -1, w, 2)]])
            faces.append([idx[(u, w, -1, 0)], idx[(u, w, 1, 0)], idx[(u, w, 1, 1)], idx[(u, w, -1, 1)]])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                faces.append([idx[(sx, sy, sz, 0)], idx[(sx, sy, sz, 1)], idx[(sx, sy, sz, 2)]])
    return mb.add(verts, faces, surf, col, M, orient="convex")


def box_at(mb, surf, col, center, size, rot=(0, 0, 0), ch=0.0, M=None):
    m = T(*center) @ R(*rot)
    return box(mb, surf, col, size, (M @ m) if M is not None else m, ch)


def beam(mb, surf, col, a, b, w, h, ch=0.0, up=(0, 0, 1), ext=0.0, M=None):
    """A box from a to b: w across (sideways), h in the 'up' direction."""
    m, L = seg_matrix(a, b, up)
    return box(mb, surf, col, (w, L + 2 * ext, h), (M @ m) if M is not None else m, ch)


def lathe(mb, surf, col, prof, n=8, M=None, caps=True, smooth=True, split=True, phase=0.0):
    """Revolve a profile [(r, z), ...] around local Z. Give the profile from the bottom, round
    the outside, to the top, so the solid is on its left: then normals face out. A point with
    r = 0 closes the shape there. split=True gives each band its own vertices (hard rings)."""
    verts, faces, sm = [], [], []
    angs = [phase + 2 * math.pi * i / n for i in range(n)]

    def ring(r, z):
        if r < 1e-7:
            verts.append((0.0, 0.0, z))
            return [len(verts) - 1]
        s = len(verts)
        verts.extend([(r * math.cos(a), r * math.sin(a), z) for a in angs])
        return list(range(s, s + n))

    prev = None
    for k in range(len(prof) - 1):
        i0 = ring(*prof[k]) if (split or prev is None) else prev
        i1 = ring(*prof[k + 1])
        prev = i1
        if len(i0) == 1 and len(i1) == 1:
            continue
        for j in range(n):
            jn = (j + 1) % n
            if len(i0) == 1:
                faces.append([i0[0], i1[jn], i1[j]])
            elif len(i1) == 1:
                faces.append([i0[j], i0[jn], i1[0]])
            else:
                faces.append([i0[j], i0[jn], i1[jn], i1[j]])
            sm.append(smooth)
    if caps and prof[0][0] > 1e-7:
        faces.append(list(reversed(ring(*prof[0]))))
        sm.append(False)
    if caps and prof[-1][0] > 1e-7:
        faces.append(ring(*prof[-1]))
        sm.append(False)
    # lathe faces are wound correctly by construction, so a reversed band would be a bug
    return mb.add(verts, faces, surf, col, M, smooth=sm)


def cylinder(mb, surf, col, r, h, M=None, n=8, ch=0.0, r2=None, caps=True, smooth=True, phase=0.0):
    """A cylinder along local Z from 0 to h (r at the bottom, r2 at the top)."""
    r2 = r if r2 is None else r2
    if ch > 0:
        prof = [(r - ch, 0.0), (r, ch), (r2, h - ch), (r2 - ch, h)]
    else:
        prof = [(r, 0.0), (r2, h)]
    return lathe(mb, surf, col, prof, n, M, caps=caps, smooth=smooth, split=True, phase=phase)


def rod(mb, surf, col, a, b, r, n=8, ch=0.0, r2=None, caps=True, smooth=True, M=None):
    m, L = axis_matrix(a, b)
    return cylinder(mb, surf, col, r, L, (M @ m) if M is not None else m, n, ch, r2, caps, smooth)


def tube(mb, surf, col, pts, r, n=5, closed=False, smooth=True, M=None):
    """Rope: a tube along a polyline, with parallel-transport frames so it never twists."""
    pts = [Vector(p) for p in pts]
    if closed and (pts[0] - pts[-1]).length < 1e-6:
        pts = pts[:-1]
    k = len(pts)
    angs = [2 * math.pi * i / n for i in range(n)]
    t0 = (pts[1] - pts[0]).normalized()
    nrm = t0.orthogonal().normalized()
    verts = []
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % k] - pts[i - 1]).normalized()
        elif i == 0:
            t = t0
        elif i == k - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        nrm = (nrm - t * nrm.dot(t))
        if nrm.length < 1e-8:
            nrm = t.orthogonal()
        nrm.normalize()
        b = t.cross(nrm)
        verts.extend([p + (nrm * math.cos(a) + b * math.sin(a)) * r for a in angs])
    faces = []
    segs = k if closed else k - 1
    for i in range(segs):
        i2 = (i + 1) % k
        for j in range(n):
            jn = (j + 1) % n
            faces.append([i * n + j, i * n + jn, i2 * n + jn, i2 * n + j])
    return mb.add(verts, faces, surf, col, M, smooth=smooth)


def ring_pts(center, radius, n=12, axis="z", start=0.0):
    c = Vector(center)
    out = []
    for i in range(n):
        a = start + 2 * math.pi * i / n
        u, v = radius * math.cos(a), radius * math.sin(a)
        out.append(c + (Vector((u, v, 0)) if axis == "z" else Vector((u, 0, v)) if axis == "y" else Vector((0, u, v))))
    return out


def torus(mb, surf, col, center, R_, r, axis="z", n1=12, n2=5, M=None):
    return tube(mb, surf, col, ring_pts(center, R_, n1, axis), r, n2, closed=True, M=M)


def sheet(mb, surf, col, grid, thick=0.004, up=(0, 0, 1), smooth=True, M=None, both=True):
    """A thin double-sided surface from a grid of points (rows along u, columns along v).
    Corrugated tin, sailcloth, nets and washing are all sheets. The top faces 'up'; the
    underside is offset by 'thick' along each vertex normal."""
    nu, nv = len(grid) - 1, len(grid[0]) - 1
    G = [[Vector(p) for p in row] for row in grid]
    verts = [p for row in G for p in row]

    def idx(i, j):
        return i * (nv + 1) + j

    faces = [[idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)] for i in range(nu) for j in range(nv)]
    upv = Vector(up)
    mid = faces[(nu // 2) * nv + nv // 2]
    flip = newell([verts[k] for k in mid]).dot(upv) < 0
    if flip:
        faces = [list(reversed(f)) for f in faces]
    base = mb.add(verts, faces, surf, col, M, smooth=smooth)
    if not both:
        return base
    off = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            du = G[min(i + 1, nu)][j] - G[max(i - 1, 0)][j]
            dv = G[i][min(j + 1, nv)] - G[i][max(j - 1, 0)]
            nn = du.cross(dv)
            if nn.length < 1e-9:
                nn = upv.copy()
            nn.normalize()
            if flip:
                nn = -nn
            off.append(G[i][j] - nn * thick)
    mb.add(off, [list(reversed(f)) for f in faces], surf, col, M, smooth=smooth)
    return base


def ellipsoid(mb, surf, col, center, radii, seg=10, rings=6, M=None, smooth=True):
    prof = [(math.sin(math.pi * i / rings), -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    m = T(*center) @ S(*radii)
    return lathe(mb, surf, col, prof, seg, (M @ m) if M is not None else m, caps=False, smooth=smooth, split=False)


def superellipse(a, b, n=5.0, k=24):
    out = []
    for i in range(k):
        t = 2 * math.pi * i / k
        c, s = math.cos(t), math.sin(t)
        out.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return out


def panel_slab(mb, surf, col, w, h, t, M=None, n=5.0, k=24):
    """A rounded, smooth salvaged panel (the drowned age's water-shaped composite): a slab in
    the local XZ plane centred on the origin, thickness t along Y."""
    out = superellipse(w / 2, h / 2, n, k)
    verts = [(0, -t / 2, 0), (0, t / 2, 0)]
    verts += [(x, -t / 2, z) for x, z in out] + [(x, t / 2, z) for x, z in out]
    faces = []
    for i in range(k):
        j = (i + 1) % k
        faces.append([0, 2 + i, 2 + j])
        faces.append([1, 2 + k + j, 2 + k + i])
        faces.append([2 + i, 2 + j, 2 + k + j, 2 + k + i])
    return mb.add(verts, faces, surf, col, M, orient="convex")


def holed_panel(mb, surf, col, w, h, t, hole_r, hole_z=0.0, M=None, n=5.0, k=24):
    """A rounded panel with a round hole (a salvaged porthole wall)."""
    out = superellipse(w / 2, h / 2, n, k)
    inn = [(hole_r * math.cos(2 * math.pi * i / k), hole_z + hole_r * math.sin(2 * math.pi * i / k)) for i in range(k)]
    v = [(x, -t / 2, z) for x, z in out] + [(x, t / 2, z) for x, z in out]
    v += [(x, -t / 2, z) for x, z in inn] + [(x, t / 2, z) for x, z in inn]
    OF, OB, IF, IB = 0, k, 2 * k, 3 * k
    front, back, oside, iside = [], [], [], []
    for i in range(k):
        j = (i + 1) % k
        front.append([OF + i, OF + j, IF + j, IF + i])
        back.append([OB + i, OB + j, IB + j, IB + i])
        oside.append([OF + i, OF + j, OB + j, OB + i])
        iside.append([IF + i, IF + j, IB + j, IB + i])
    hc = Vector((0, 0, hole_z))
    mb.add(v, front, surf, col, M, orient=lambda c: Vector((0, -1, 0)))
    mb.add(v, back, surf, col, M, orient=lambda c: Vector((0, 1, 0)))
    mb.add(v, oside, surf, col, M, orient=lambda c: Vector((c.x, 0, c.z)))
    mb.add(v, iside, surf, col, M, orient=lambda c: hc - Vector((c.x, 0, c.z)))


def rough_box(mb, surf, col, size, M=None, div=(3, 3, 3), amp=0.02, seed=0, floor=True):
    """A subdivided box with every vertex nudged by position noise: cut stone, rubble, footings.
    Duplicated edge vertices get the same nudge, so the surface stays closed."""
    a, b, c = size[0] / 2, size[1] / 2, size[2] / 2
    nx, ny, nz = div
    verts, faces = [], []

    def grid(origin, du, dv, nu, nv):
        s = len(verts)
        for i in range(nu + 1):
            for j in range(nv + 1):
                verts.append(origin + du * (i / nu) + dv * (j / nv))
        for i in range(nu):
            for j in range(nv):
                faces.append([s + i * (nv + 1) + j, s + (i + 1) * (nv + 1) + j,
                              s + (i + 1) * (nv + 1) + j + 1, s + i * (nv + 1) + j + 1])

    X, Y, Z = Vector((2 * a, 0, 0)), Vector((0, 2 * b, 0)), Vector((0, 0, 2 * c))
    o = Vector((-a, -b, -c))
    grid(o, X, Y, nx, ny)
    grid(o + Z, X, Y, nx, ny)
    grid(o, X, Z, nx, nz)
    grid(o + Y, X, Z, nx, nz)
    grid(o, Y, Z, ny, nz)
    grid(o + X, Y, Z, ny, nz)
    out = []
    for p in verts:
        d = Vector((hnoise(p, seed), hnoise(p, seed + 1), hnoise(p, seed + 2))) * amp
        if floor and abs(p.z + c) < 1e-6:
            d.z = 0
        out.append(p + d)
    return mb.add(out, faces, surf, col, M, orient=lambda cc: cc)

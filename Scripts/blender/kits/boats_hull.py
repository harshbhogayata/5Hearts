"""Hull-from-profiles generator and mesh helpers for the Five Hearts boats kit.

A hull is lofted from cross-sections. Each section is a curve from the keel to the sheer
(the top edge of the side), shaped by a few numbers that change smoothly along the boat:
half-beam, sheer height, keel depth, deadrise (how V-shaped the bottom is), flare (how far
the topsides lean out) and fullness (how round the turn of the bilge is). Change a number,
rerun, and the hull changes the way a boatbuilder would expect.

Conventions for every boat in the kit:
- metres; the bow points +X (Unreal's forward), port is +Y, z = 0 is the waterline;
- each boat's root sits at (0, 0, 0): midships on the waterline;
- every moving part is its own object with its origin on its pivot, and carries custom
  properties fh_kind / fh_axis / fh_min / fh_max / fh_open saying how it moves.
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import fh_common as fc  # noqa: E402

# ---------------------------------------------------------------------------- materials
# Placeholder materials grouped by surface type. Final materials are made in Unreal; these
# names are the slots Unreal will fill. (colour, roughness, metallic, alpha, emission)
PALETTE = {
    # paint
    "paint_yellow":     ((0.95, 0.66, 0.04), 0.45, 0.0, 1, 0),
    "paint_black":      ((0.025, 0.025, 0.03), 0.25, 0.0, 1, 0),
    "paint_white":      ((0.92, 0.92, 0.90), 0.3, 0.0, 1, 0),
    "paint_teal_worn":  ((0.16, 0.42, 0.42), 0.8, 0.0, 1, 0),
    "paint_blue_worn":  ((0.18, 0.30, 0.50), 0.8, 0.0, 1, 0),
    "paint_red_worn":   ((0.62, 0.14, 0.10), 0.8, 0.0, 1, 0),
    "paint_cream_worn": ((0.80, 0.74, 0.60), 0.8, 0.0, 1, 0),
    "paint_green_worn": ((0.25, 0.40, 0.22), 0.8, 0.0, 1, 0),
    "paint_ochre_worn": ((0.70, 0.48, 0.18), 0.8, 0.0, 1, 0),
    "hazard_black":     ((0.03, 0.03, 0.03), 0.5, 0.0, 1, 0),
    "safety_red":       ((0.85, 0.07, 0.04), 0.4, 0.0, 1, 0),
    # Mahanagar: seamless white and gold
    "mn_white":         ((0.95, 0.95, 0.93), 0.2, 0.0, 1, 0),
    "mn_gold":          ((0.85, 0.65, 0.25), 0.25, 1.0, 1, 0),
    "mn_glass":         ((0.10, 0.13, 0.16), 0.05, 0.0, 1, 0),
    "mn_screen":        ((0.04, 0.05, 0.07), 0.1, 0.0, 1, 0),
    "mn_glow":          ((0.95, 0.85, 0.60), 0.3, 0.0, 1, 2.0),
    # metal
    "steel_dark":       ((0.16, 0.16, 0.17), 0.45, 1.0, 1, 0),
    "steel_new":        ((0.38, 0.39, 0.40), 0.35, 1.0, 1, 0),
    "steel_galv":       ((0.58, 0.59, 0.60), 0.4, 1.0, 1, 0),
    "steel_rust":       ((0.40, 0.20, 0.10), 0.9, 0.3, 1, 0),
    "salvage_patch":    ((0.33, 0.36, 0.36), 0.6, 0.8, 1, 0),
    "salvage_patch_b":  ((0.45, 0.33, 0.22), 0.7, 0.6, 1, 0),
    "bronze":           ((0.55, 0.38, 0.16), 0.35, 1.0, 1, 0),
    "brass":            ((0.75, 0.58, 0.25), 0.3, 1.0, 1, 0),
    # wood
    "wood_old":         ((0.42, 0.30, 0.19), 0.85, 0.0, 1, 0),
    "wood_deck":        ((0.55, 0.42, 0.28), 0.8, 0.0, 1, 0),
    "wood_dark":        ((0.22, 0.14, 0.09), 0.6, 0.0, 1, 0),
    # soft goods
    "rubber_black":     ((0.03, 0.03, 0.03), 0.8, 0.0, 1, 0),
    "padding":          ((0.10, 0.15, 0.22), 0.9, 0.0, 1, 0),
    "canvas":           ((0.72, 0.66, 0.52), 0.9, 0.0, 1, 0),
    "canvas_red":       ((0.66, 0.20, 0.12), 0.9, 0.0, 1, 0),
    "canvas_brown":     ((0.38, 0.28, 0.18), 0.9, 0.0, 1, 0),
    "rope":             ((0.60, 0.50, 0.33), 0.95, 0.0, 1, 0),
    "net":              ((0.22, 0.27, 0.20), 0.95, 0.0, 1, 0),
    "float_orange":     ((0.90, 0.40, 0.08), 0.6, 0.0, 1, 0),
    # glass and lights
    "glass_clear":      ((0.75, 0.88, 0.95), 0.05, 0.0, 0.28, 0),
    "light_amber":      ((1.00, 0.70, 0.05), 0.3, 0.0, 1, 3.0),
    "light_green":      ((0.10, 0.90, 0.25), 0.3, 0.0, 1, 2.0),
    "light_amber_s":    ((1.00, 0.55, 0.05), 0.3, 0.0, 1, 1.0),
    "light_red":        ((0.95, 0.10, 0.05), 0.3, 0.0, 1, 1.0),
    "window_lit":       ((1.00, 0.78, 0.45), 0.3, 0.0, 1, 2.5),
    # painted eyes (BOAT-19 decals stand-ins)
    "eye_white":        ((0.93, 0.91, 0.85), 0.6, 0.0, 1, 0),
    "eye_black":        ((0.02, 0.02, 0.02), 0.6, 0.0, 1, 0),
    "eye_iris":         ((0.10, 0.30, 0.45), 0.6, 0.0, 1, 0),
    "eye_red":          ((0.70, 0.08, 0.06), 0.6, 0.0, 1, 0),
    # flags
    "flag_a":           ((0.85, 0.20, 0.12), 0.8, 0.0, 1, 0),
    "flag_b":           ((0.95, 0.75, 0.15), 0.8, 0.0, 1, 0),
    "flag_c":           ((0.15, 0.45, 0.70), 0.8, 0.0, 1, 0),
    # scale figures (not part of the kit)
    "ref_adult":        ((0.55, 0.57, 0.62), 0.7, 0.0, 1, 0),
    "ref_child":        ((0.95, 0.42, 0.15), 0.7, 0.0, 1, 0),
}


def M(name):
    """The placeholder material for a surface type, made once and named M_<type>."""
    col, rough, metal, alpha, emit = PALETTE[name]
    m = fc.mat("M_" + name, col, rough, alpha=alpha, emit=emit, metal=metal)
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


# ---------------------------------------------------------------------------- small maths
def smoothstep(a, b, x):
    if a == b:
        return 1.0 if x >= b else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def pchip(keys):
    """Monotone cubic through (t, value) keys: smooth, and never overshoots between keys."""
    keys = sorted(keys)
    xs = [k[0] for k in keys]
    ys = [k[1] for k in keys]
    n = len(xs)
    if n == 1:
        return lambda t: ys[0]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(t):
        if t <= xs[0]:
            return ys[0]
        if t >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= t)
        s = (t - xs[i]) / h[i]
        h00 = (1 + 2 * s) * (1 - s) ** 2
        h10 = s * (1 - s) ** 2
        h01 = s * s * (3 - 2 * s)
        h11 = s * s * (s - 1)
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f


def axis_matrix(axis):
    """Rotation taking +Z onto axis ('X', 'Y', 'Z', or a vector)."""
    if isinstance(axis, str):
        axis = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis]
    a = Vector(axis).normalized()
    return Vector((0, 0, 1)).rotation_difference(a).to_matrix().to_4x4()


def euler_matrix(rot_deg):
    from mathutils import Euler
    return Euler(tuple(math.radians(r) for r in rot_deg)).to_matrix().to_4x4()


# ---------------------------------------------------------------------------- mesh builder
class MB:
    """Collects many simple shapes into one mesh (fast, and keeps material slots per face)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def v(self, p):
        return self.bm.verts.new(Vector(p))

    def face(self, vs, mat):
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        return f

    def poly(self, pts, mat):
        return self.face([self.v(p) for p in pts], mat)

    def box(self, c, s, mat, rot=(0, 0, 0), M_=None):
        """Box centred at c with size s; rot in degrees, or a full matrix M_."""
        T = Matrix.Translation(Vector(c)) @ (M_ if M_ is not None else euler_matrix(rot))
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        p = [T @ Vector((x * hx, y * hy, z * hz)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        vs = [self.v(q) for q in p]
        for idx in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self.face([vs[i] for i in idx], mat)

    def beam(self, a, b, w, h, mat, up=(0, 0, 1)):
        """A rectangular bar from point a to point b, w wide and h tall."""
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        if L < 1e-6:
            return
        x = d.normalized()
        upv = Vector(up)
        if abs(x.dot(upv)) > 0.99:
            upv = Vector((1, 0, 0)) if abs(x.x) < 0.9 else Vector((0, 1, 0))
        y = upv.cross(x).normalized()
        z = x.cross(y)
        R = Matrix((x, y, z)).transposed().to_4x4()
        self.box((a + b) / 2, (L, w, h), mat, M_=R)

    def frustum(self, a, b, ra, rb, mat, n=16, caps=True):
        a, b = Vector(a), Vector(b)
        d = b - a
        if d.length < 1e-6:
            return
        R = axis_matrix(d)
        ring_a, ring_b = [], []
        for i in range(n):
            ang = 2 * math.pi * i / n
            q = Vector((math.cos(ang), math.sin(ang), 0))
            ring_a.append(self.v(a + (R @ (q * ra))))
            ring_b.append(self.v(b + (R @ (q * rb))))
        for i in range(n):
            j = (i + 1) % n
            self.face([ring_a[i], ring_a[j], ring_b[j], ring_b[i]], mat)
        if caps:
            self.face(list(reversed(ring_a)), mat)
            self.face(ring_b, mat)

    def cyl(self, c, r, depth, mat, axis="Z", n=16, caps=True):
        ax = axis_matrix(axis) @ Vector((0, 0, depth / 2))
        c = Vector(c)
        self.frustum(c - ax, c + ax, r, r, mat, n, caps)

    def lathe(self, prof, mat, n=16, T=None, close=True):
        """Revolve a profile [(r, z), ...] round local Z; T places it. r = 0 makes a pole."""
        T = T or Matrix()
        rings = []
        for r, z in prof:
            if r < 1e-6:
                rings.append([self.v(T @ Vector((0, 0, z)))])
            else:
                rings.append([self.v(T @ Vector((r * math.cos(2 * math.pi * i / n),
                                                  r * math.sin(2 * math.pi * i / n), z))) for i in range(n)])
        for k in range(len(rings) - 1):
            A, B = rings[k], rings[k + 1]
            if len(A) == 1 and len(B) == 1:
                continue
            for i in range(n):
                j = (i + 1) % n
                if len(A) == 1:
                    self.face([A[0], B[i], B[j]], mat)
                elif len(B) == 1:
                    self.face([A[i], A[j], B[0]], mat)
                else:
                    self.face([A[i], A[j], B[j], B[i]], mat)
        if close:
            if len(rings[0]) > 1:
                self.face(list(reversed(rings[0])), mat)
            if len(rings[-1]) > 1:
                self.face(rings[-1], mat)

    def ellipsoid(self, c, size, mat, seg=16, rings=8, T=None):
        prof = []
        for k in range(rings + 1):
            a = math.pi * k / rings
            prof.append((0.5 * math.sin(a), -0.5 * math.cos(a)))
        S = Matrix.Diagonal((size[0], size[1], size[2], 1))
        T = Matrix.Translation(Vector(c)) @ (T or Matrix()) @ S
        self.lathe(prof, mat, seg, T, close=False)

    def torus(self, c, R, r, mat, axis="Z", n=24, m=8, arc=1.0):
        """A ring of radius R and tube radius r; arc < 1 makes an open arc (with caps)."""
        T = Matrix.Translation(Vector(c)) @ axis_matrix(axis)
        full = arc >= 0.999
        segs = n if full else n + 1
        rings = []
        for i in range(segs):
            a = 2 * math.pi * arc * i / n
            cen = Vector((R * math.cos(a), R * math.sin(a), 0))
            out = Vector((math.cos(a), math.sin(a), 0))
            rings.append([self.v(T @ (cen + out * (r * math.cos(2 * math.pi * k / m)) +
                                       Vector((0, 0, r * math.sin(2 * math.pi * k / m))))) for k in range(m)])
        for i in range(segs if full else segs - 1):
            A, B = rings[i], rings[(i + 1) % segs]
            for k in range(m):
                q = (k + 1) % m
                self.face([A[k], B[k], B[q], A[q]], mat)
        if not full:
            self.face(list(reversed(rings[0])), mat)
            self.face(rings[-1], mat)

    def sweep(self, pts, prof, mat, closed=False, caps=True, up=(0, 0, 1)):
        """Sweep a 2D profile [(side, up), ...] along a path of points."""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        if n < 2:
            return
        T = []
        for i in range(n):
            if closed:
                a, b = pts[(i - 1) % n], pts[(i + 1) % n]
            else:
                a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
            t = b - a
            T.append(t.normalized() if t.length > 1e-9 else Vector((1, 0, 0)))
        upv = Vector(up)
        side = upv.cross(T[0])
        if side.length < 1e-6:
            side = Vector((0, 1, 0)).cross(T[0])
        side.normalize()
        sides = [side]
        for i in range(1, n):
            q = T[i - 1].rotation_difference(T[i])
            sides.append((q @ sides[-1]).normalized())
        rings = []
        for i in range(n):
            s = sides[i]
            u = T[i].cross(s)
            rings.append([self.v(pts[i] + s * a + u * b) for a, b in prof])
        m = len(prof)
        for i in range(n if closed else n - 1):
            A, B = rings[i], rings[(i + 1) % n]
            for k in range(m):
                q = (k + 1) % m
                self.face([A[k], A[q], B[q], B[k]], mat)
        if caps and not closed:
            self.face(list(reversed(rings[0])), mat)
            self.face(rings[-1], mat)

    def tube(self, pts, r, mat, n=8, closed=False, caps=True):
        prof = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        self.sweep(pts, prof, mat, closed=closed, caps=caps)

    def stripes(self, origin, u, v, length, height, n, mat, slant=0.6, fill=0.5, lift=0.004):
        """Hazard stripes: n slanted bands on a flat face. origin is the face's lower-left
        corner, u runs along the face, v up it; the bands sit lift metres proud of it."""
        u, v = Vector(u).normalized(), Vector(v).normalized()
        nrm = u.cross(v)
        o = Vector(origin) + nrm * lift
        pitch = length / n
        w = pitch * fill
        sh = height * slant
        for i in range(-1, n + 1):
            x0 = i * pitch
            quad = [(x0, 0), (x0 + w, 0), (x0 + w + sh, height), (x0 + sh, height)]
            pts = [(max(0.0, min(length, x)), z) for x, z in quad]
            if max(p[0] for p in pts) - min(p[0] for p in pts) < 1e-4:
                continue
            f = self.poly([o + u * x + v * z for x, z in pts], mat)
            if f is not None:
                f.normal_update()
                if f.normal.dot(nrm) < 0:
                    f.normal_flip()

    def grid(self, rows, mat, flip=False):
        """Quads between rows of points (a surface patch)."""
        vr = [[self.v(p) for p in row] for row in rows]
        for i in range(len(vr) - 1):
            for j in range(len(vr[i]) - 1):
                q = [vr[i][j], vr[i][j + 1], vr[i + 1][j + 1], vr[i + 1][j]]
                self.face(list(reversed(q)) if flip else q, mat)
        return vr

    def build(self, name, coll, origin=None, smooth=35, bevel=None, solidify=None, recalc=True,
              harden=True):
        """Make the object. origin is its pivot in world space; smooth is the sharp-edge angle."""
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        if recalc and bm.faces:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        coll.objects.link(o)
        for mname in self.mats:
            me.materials.append(M(mname))
        box_uv(me)
        if origin is not None:
            org = Vector(origin)
            me.transform(Matrix.Translation(-org))
            o.location = org
        if smooth:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(smooth))
        if solidify:
            s = o.modifiers.new("solidify", "SOLIDIFY")
            s.thickness = solidify
            s.offset = 0
            s.use_even_offset = True
        if bevel:
            fc.bevel(o, bevel[0], bevel[1])
            o.modifiers["bevel"].angle_limit = math.radians(smooth or 35)
            if harden:
                o.modifiers["bevel"].harden_normals = True
        return o


def box_uv(me):
    """Box-project UVs: each face takes the two axes its normal doesn't point along, so 1 UV
    unit is 1 metre everywhere. Good enough for tiling placeholder materials in Unreal."""
    import numpy as np
    n_p, n_l = len(me.polygons), len(me.loops)
    if not n_p:
        return
    nrm = np.empty(n_p * 3)
    me.polygons.foreach_get("normal", nrm)
    ls = np.empty(n_p, dtype=np.int64)
    lt = np.empty(n_p, dtype=np.int64)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    order = np.argsort(ls)
    poly_of_loop = np.repeat(order, lt[order])
    vi = np.empty(n_l, dtype=np.int64)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    p = co.reshape(-1, 3)[vi]
    ax = np.abs(nrm.reshape(-1, 3)).argmax(1)[poly_of_loop]
    u = np.where(ax == 0, p[:, 1], p[:, 0])
    v = np.where(ax == 2, p[:, 1], p[:, 2])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.stack([u, v], 1).ravel())


# ---------------------------------------------------------------------------- object helpers
def parent_keep(child, parent):
    """Parent without moving: the child's local transform becomes relative to the parent."""
    bpy.context.view_layer.update()
    w = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse.identity()
    child.matrix_basis = parent.matrix_world.inverted() @ w


def moving(o, kind, axis, lo, hi, open_value, note=""):
    """Tag a moving part. kind: 'hinge' (degrees), 'slide' (metres) or 'spin' (free turning).
    The rest pose (0) is the exported pose; open_value is the pose used for 'open' renders."""
    o["fh_kind"] = kind
    o["fh_axis"] = axis
    o["fh_min"] = float(lo)
    o["fh_max"] = float(hi)
    o["fh_open"] = float(open_value)
    o["fh_note"] = note
    o["fh_base_rot"] = tuple(o.rotation_euler)
    o["fh_base_loc"] = tuple(o.location)
    return o


def set_part(o, value):
    """Pose one moving part: value in degrees for hinges and spins, metres for slides."""
    ax = "XYZ".index(o["fh_axis"])
    base_r = list(o["fh_base_rot"])
    base_l = Vector(o["fh_base_loc"])
    if o["fh_kind"] in ("hinge", "spin"):
        base_r[ax] += math.radians(value)
        o.rotation_euler = base_r
        o.location = base_l
    else:
        o.rotation_euler = base_r
        from mathutils import Euler
        d = Vector((0, 0, 0))
        d[ax] = value
        o.location = base_l + Euler(base_r).to_matrix() @ d


def pose_collection(coll, f):
    """Blend every moving part in a collection from rest (f = 0) to its open pose (f = 1)."""
    for o in coll.all_objects:
        if "fh_kind" in o:
            set_part(o, f * o["fh_open"])


def socket(name, loc, parent, coll, rot=(0, 0, 0)):
    """An Unreal socket: an empty named SOCKET_<name>, parented to a mesh."""
    e = bpy.data.objects.new("SOCKET_" + name, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 0.15
    e.location = loc
    e.rotation_euler = tuple(math.radians(r) for r in rot)
    coll.objects.link(e)
    parent_keep(e, parent)
    return e


def kit_collection(boat_id, name):
    return fc.collection(f"KIT_BOAT_{boat_id.replace('BOAT-', '')}_{name}")


# ---------------------------------------------------------------------------- the hull
class Hull:
    """A hull lofted from cross-sections.

    L: length overall of the hull body (stern at -L/2, stem foot at +L/2).
    Keys (each a number, or a list of (t, value) with t = 0 at the stern, 1 at the bow):
      beam      half-beam at the sheer (m)
      sheer     sheer height (z of the gunwale or deck edge)
      keel      keel height (z of the bottom on the centreline; negative is below water)
      deadrise  bottom angle from horizontal (deg)
      flare     topside lean outward from vertical (deg)
      full      0 = straight V sections ... 1 = full, firm bilge
      bottom    half-width of a flat bottom (with flat=True)
    Options: chine (hard corner, for plank skiffs), transom (square stern) or double-ended,
    rake_bow / rake_stern (overhang of the stem and transom at the sheer), and for decked
    hulls bulwark (height above the deck), bulwark_t (thickness) and camber (deck crown).
    """

    def __init__(self, L, n=8, stations=32, chine=False, flat=False, transom=True,
                 rake_bow=0.0, rake_stern=0.0, decked=False, bulwark=0.0, bulwark_t=0.06,
                 camber=0.0, deck_pts=6, **keys):
        self.L, self.n, self.S = L, n, stations
        self.chine, self.flat, self.transom = chine, flat, transom
        self.rake_bow, self.rake_stern = rake_bow, rake_stern
        self.decked, self.bulwark, self.bulwark_t = decked, bulwark, bulwark_t
        self.camber, self.deck_pts = camber, deck_pts
        defaults = {"deadrise": 10.0, "flare": 8.0, "full": 0.7, "bottom": 0.0}
        defaults.update(keys)
        self.f = {}
        for k, v in defaults.items():
            self.f[k] = pchip(v) if isinstance(v, (list, tuple)) else (lambda t, v=v: v)
        self.bvh = None

    def p(self, t):
        return {k: f(t) for k, f in self.f.items()}

    def x_at(self, t, h):
        x = -self.L / 2 + t * self.L
        if self.rake_bow:
            x += self.rake_bow * smoothstep(0.55, 1.0, t) ** 2 * max(h, 0) ** 1.4
        if self.rake_stern:
            x -= self.rake_stern * smoothstep(0.22, 0.0, t) * max(h, 0)
        return x

    def section(self, t):
        """Half-section from the centreline keel (y = 0) up to the sheer: list of (y, z)."""
        P = self.p(t)
        b = max(P["beam"], 0.006)
        zs, zk = P["sheer"], P["keel"]
        w0 = min(P["bottom"], b * 0.9) if self.flat else 0.0
        dr, fl, k = math.radians(P["deadrise"]), math.radians(P["flare"]), P["full"]
        P0, P3 = Vector((w0, zk)), Vector((b, zs))
        d0 = Vector((math.cos(dr), math.sin(dr)))
        d3 = Vector((-math.sin(fl), -math.cos(fl)))
        rhs = P3 - P0
        det = d0.x * (-d3.y) - (-d3.x) * d0.y
        C = None
        if abs(det) > 1e-9:
            s = (rhs.x * (-d3.y) - (-d3.x) * rhs.y) / det
            r = (d0.x * rhs.y - d0.y * rhs.x) / det
            if s > 0 and r > 0:
                C = P0 + d0 * s
        if C is None or not (zk - 1e-6 <= C.y <= zs + 1e-6) or C.x > b * 1.3:
            C = P0.lerp(P3, 0.5)
        n = self.n
        pts = []
        if self.chine:
            nb = max(1, n // 3)
            ns = n - nb
            for i in range(nb):
                pts.append(P0.lerp(C, i / nb))
            for i in range(ns + 1):
                pts.append(C.lerp(P3, i / ns))
        else:
            H1 = P0 + (C - P0) * k
            H2 = P3 + (C - P3) * k
            for i in range(n + 1):
                s = i / n
                pts.append(P0 * (1 - s) ** 3 + H1 * 3 * s * (1 - s) ** 2 + H2 * 3 * s * s * (1 - s) + P3 * s ** 3)
        if self.flat:
            pts.insert(0, Vector((0.0, zk)))
        return pts, P

    def _h(self, z, P):
        return (z - P["keel"]) / max(P["sheer"] - P["keel"], 1e-6)

    def ring(self, t):
        """One closed (decked) or open (open boat) loop of 3D points at station t."""
        half, P = self.section(t)
        zs = P["sheer"]
        fl = math.radians(P["flare"])
        P3 = half[-1]
        out = []

        def X(y, z):
            return Vector((self.x_at(t, self._h(z, P)), y, z))

        side_port = [X(p.x, p.y) for p in reversed(half)]            # sheer -> keel
        side_stbd = [X(-p.x, p.y) for p in half[1:]]                  # keel -> sheer (keel shared)
        if not self.decked:
            return side_port + side_stbd
        hb, tb = self.bulwark, self.bulwark_t
        if hb > 0:
            top = P3 + Vector((min(math.sin(fl) * hb, P3.x * 0.3), math.cos(fl) * hb))
            yi_top = max(top.x - tb, top.x * 0.3)
            yi_deck = max(P3.x - tb, P3.x * 0.3)
            port_bulwark = [X(yi_deck, zs), X(yi_top, top.y), X(top.x, top.y)]
            stbd_bulwark = [X(-top.x, top.y), X(-yi_top, top.y), X(-yi_deck, zs)]
        else:
            yi_deck = P3.x
            port_bulwark, stbd_bulwark = [], []
        deck = []
        K = self.deck_pts
        for i in range(1, K + 1):
            y = -yi_deck + 2 * yi_deck * i / (K + 1)
            z = zs + self.camber * (1 - (y / max(yi_deck, 1e-6)) ** 2) * min(1.0, yi_deck / 0.5)
            deck.append(X(y, z))
        out = port_bulwark + side_port + side_stbd + stbd_bulwark + deck
        return out

    def stations(self):
        return [0.5 - 0.5 * math.cos(math.pi * i / (self.S - 1)) for i in range(self.S)]

    def build(self, name, coll, mat="paint_black", deck_mat=None, solidify=None, bevel=None,
              smooth=40):
        mb = MB()
        rings = [[mb.v(p) for p in self.ring(t)] for t in self.stations()]
        N = len(rings[0])
        closed = self.decked
        for i in range(len(rings) - 1):
            A, B = rings[i], rings[i + 1]
            for j in range(N if closed else N - 1):
                q = (j + 1) % N
                m = mat
                if closed and deck_mat and j >= N - self.deck_pts - 1:
                    m = deck_mat
                mb.face([A[j], A[q], B[q], B[j]], m)
        if closed:
            mb.face(list(reversed(rings[0])), mat)
            mb.face(rings[-1], mat)
        else:
            K = (N - 1) // 2
            ends = [rings[-1]] if self.transom else [rings[-1], rings[0]]
            if self.transom:
                mb.face(list(reversed(rings[0])), mat)
            for R in ends:      # close the thin slot at a stem (or a pointed stern)
                for j in range(K - 1):
                    mb.face([R[j], R[j + 1], R[N - 2 - j], R[N - 1 - j]], mat)
                mb.face([R[K - 1], R[K], R[K + 1]], mat)
        # keep a copy of the outer surface for snapping decals and patches
        bmesh.ops.remove_doubles(mb.bm, verts=mb.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(mb.bm, faces=mb.bm.faces)
        mb.bm.normal_update()
        self.bvh = BVHTree.FromBMesh(mb.bm)
        self.solid_offset = (solidify or 0) / 2
        o = mb.build(name, coll, smooth=smooth, bevel=bevel, solidify=solidify)
        return o

    # -- placing things on the hull -------------------------------------------------------
    def t_at(self, x):
        return max(0.0, min(1.0, (x + self.L / 2) / self.L))

    def sheer_at(self, x):
        half, P = self.section(self.t_at(x))
        return half[-1].y

    def band(self, mb, side, z0, z1, mat, t0=0.02, t1=0.98, n=48, ref="sheer", offset=0.008):
        """A painted stripe along the hull side. ref='sheer': z0 and z1 are measured from the
        sheer (negative is below it); ref='abs': absolute heights, e.g. a boot stripe."""
        cols = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            half, P = self.section(t)
            zs = half[-1].y
            col = []
            for zz in (z0, z1):
                z = zs + zz if ref == "sheer" else zz
                p, _ = self.project(self.x_at(t, self._h(z, P)), z, side, offset)
                col.append(p)
            if None not in col:
                cols.append(col)
        if len(cols) < 2:
            return
        vr = mb.grid([[c[0] for c in cols], [c[1] for c in cols]], mat)
        for j in range(len(cols) - 1):
            f = mb.bm.faces.get([vr[0][j], vr[0][j + 1], vr[1][j + 1], vr[1][j]])
            if f is not None:
                f.normal_update()
                if f.normal.y * side < 0:
                    f.normal_flip()

    def deck_slab(self, mb, t0, t1, mat, dz=0.0, inset=0.04, n=16, camber=0.03, th=0.04, z=None):
        """A planked deck (foredeck, stern deck) that follows the sheer between t0 and t1."""
        port = self.sheer_line(1, n, t0, t1, dz, inset)
        stbd = self.sheer_line(-1, n, t0, t1, dz, inset)
        if z is not None:
            for p in port + stbd:
                p.z = z
        mid = [(a + b) / 2 + Vector((0, 0, camber)) for a, b in zip(port, stbd)]
        top = [port, mid, stbd]
        bot = [[p - Vector((0, 0, th)) for p in row] for row in top]
        vt = mb.grid(top, mat)
        vb = mb.grid(bot, mat, flip=True)
        m = len(port)
        for r in (0, 2):
            for j in range(m - 1):
                mb.face([vt[r][j], vt[r][j + 1], vb[r][j + 1], vb[r][j]], mat)
        for j in (0, m - 1):
            for r in range(2):
                mb.face([vt[r][j], vt[r + 1][j], vb[r + 1][j], vb[r][j]], mat)

    def inner_half_width(self, x, z, skin=0.03):
        w = self.half_beam_at(x, z)
        return None if w is None else w - skin

    def sheer_line(self, side=1, n=40, t0=0.0, t1=1.0, dz=0.0, inset=0.0):
        """Points along the sheer (gunwale top or deck edge) on one side."""
        pts = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * (0.5 - 0.5 * math.cos(math.pi * i / n))
            half, P = self.section(t)
            y = max(half[-1].x - inset, 0.0)
            pts.append(Vector((self.x_at(t, 1.0), side * y, half[-1].y + dz)))
        return pts

    def rail_line(self, side=1, n=40, t0=0.0, t1=1.0, dz=0.0, inset=0.0):
        """Points along the top of the bulwark (decked hulls)."""
        pts = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * (0.5 - 0.5 * math.cos(math.pi * i / n))
            half, P = self.section(t)
            fl = math.radians(P["flare"])
            hb = self.bulwark
            top = half[-1] + Vector((min(math.sin(fl) * hb, half[-1].x * 0.3), math.cos(fl) * hb))
            h = self._h(top.y, P)
            pts.append(Vector((self.x_at(t, h), side * max(top.x - inset, 0.0), top.y + dz)))
        return pts

    def keel_line(self, n=40, t0=0.0, t1=1.0, dz=0.0):
        pts = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            P = self.p(t)
            pts.append(Vector((self.x_at(t, 0.0), 0.0, P["keel"] + dz)))
        return pts

    def stem_line(self, n=10):
        t = 1.0
        half, P = self.section(t)
        return [Vector((self.x_at(t, self._h(p.y, P)), 0.0, p.y)) for p in half]

    def half_beam_at(self, x, z):
        """The hull's half-width at a point (x, z), found by casting a ray at the side."""
        hit = self.bvh.ray_cast(Vector((x, 50.0, z)), Vector((0, -1, 0)))
        return hit[0].y if hit[0] is not None else None

    def deck_z(self, x, y=0.0):
        hit = self.bvh.ray_cast(Vector((x, y, 60.0)), Vector((0, 0, -1)))
        return hit[0].z if hit[0] is not None else None

    def project(self, x, z, side, offset=0.006):
        """Project a point (x, z) from the side onto the hull; returns (point, normal)."""
        hit = self.bvh.ray_cast(Vector((x, side * 60.0, z)), Vector((0, -side, 0)))
        if hit[0] is None:
            return None, None
        nrm = hit[1].normalized()
        if nrm.y * side < 0:
            nrm = -nrm
        return hit[0] + nrm * (offset + self.solid_offset), nrm

    def decal(self, mb, outline, side, mat, offset=0.006):
        """A flat shape painted on the hull side: outline is [(x, z), ...] (convex),
        projected sideways onto the hull."""
        pts = []
        for x, z in outline:
            p, nrm = self.project(x, z, side, offset)
            if p is not None:
                pts.append(p)
        if len(pts) < 3:
            return
        cx = sum(o[0] for o in outline) / len(outline)
        cz = sum(o[1] for o in outline) / len(outline)
        c, _ = self.project(cx, cz, side, offset)
        if c is None:
            return
        cv = mb.v(c)
        vs = [mb.v(p) for p in pts]
        for i in range(len(vs)):
            f = mb.face([cv, vs[i], vs[(i + 1) % len(vs)]], mat)
            if f is not None:
                f.normal_update()
                if f.normal.y * side < 0:
                    f.normal_flip()

    def patch(self, mb, x0, x1, z0, z1, side, mat, offset=0.012, nx=6, nz=4, thick=0.0):
        """A conforming plate on the hull side, for salvage patches and painted bands."""
        rows = []
        for i in range(nz + 1):
            z = z0 + (z1 - z0) * i / nz
            row = []
            for j in range(nx + 1):
                x = x0 + (x1 - x0) * j / nx
                p, nrm = self.project(x, z, side, offset)
                row.append(p)
            rows.append(row)
        if any(p is None for r in rows for p in r):
            return
        vr = mb.grid(rows, mat)
        for row in range(nz):
            for col in range(nx):
                f = mb.bm.faces.get([vr[row][col], vr[row][col + 1], vr[row + 1][col + 1], vr[row + 1][col]])
                if f is not None:
                    f.normal_update()
                    if f.normal.y * side < 0:
                        f.normal_flip()
        return vr


def eye_outline(cx, cz, w, h, n=20, tail=0.3):
    """An almond eye outline (x along the hull, z up) with a short tail toward the stern."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x = math.cos(a)
        s = math.sin(a)
        z = s * abs(s) ** 0.5 * (1.0 if s > 0 else 0.8)
        X = x * (1 + (tail * abs(x) ** 3 if x < 0 else 0))
        out.append((cx + X * w / 2, cz + z * h / 2))
    return out


def circle_outline(cx, cz, r, n=16, rz=None):
    rz = rz or r
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def paint_eye(hull, mb, x, z, w, side, style="classic", rim="eye_black", iris="eye_iris"):
    """Mohan's painted eye on one side of the bow (a stand-in for the BOAT-19 decals).
    style: 'classic' (open), 'smug' (lids half shut), 'surprised' (round and wide)."""
    h = w * (0.48 if style != "surprised" else 0.8)
    if style == "surprised":
        hull.decal(mb, circle_outline(x, z, w * 0.55, 20, h * 0.62), side, rim, 0.006)
        hull.decal(mb, circle_outline(x, z, w * 0.5, 20, h * 0.55), side, "eye_white", 0.009)
        hull.decal(mb, circle_outline(x + w * 0.05, z, w * 0.16, 14), side, "eye_black", 0.012)
        return
    hull.decal(mb, eye_outline(x, z, w * 1.1, h * 1.25), side, rim, 0.006)
    hull.decal(mb, eye_outline(x, z, w, h), side, "eye_white", 0.009)
    ir = h * 0.42
    hull.decal(mb, circle_outline(x + w * 0.06, z, ir, 16), side, iris, 0.012)
    hull.decal(mb, circle_outline(x + w * 0.06, z, ir * 0.5, 12), side, "eye_black", 0.015)
    if style == "smug":
        # a heavy upper lid across the top half: the smug look Gopal never asked for
        lid = []
        n = 14
        for i in range(n + 1):
            a = math.pi * i / n
            lid.append((x + math.cos(a) * w * 0.56, z + h * 0.05 + math.sin(a) * h * 0.68))
        hull.decal(mb, lid, side, rim, 0.018)
    else:
        hull.decal(mb, circle_outline(x + w * 0.1, z + ir * 0.35, ir * 0.18, 8), side, "eye_white", 0.018)


def rng(seed):
    return random.Random(seed)

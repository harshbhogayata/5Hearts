"""People in real clothes: true bodies (data/folk_base.npz), a loose work suit that is simulated as cloth on them so it hangs, bunches at the
cuffs and takes the wind, and each world's own gear over it.

Rules from Docs/bible/character-look.md: covered neck to wrist and ankle, faces bare at home, technology with the life lived in it, never
Indian or medieval in cut (no robes, drapes, wraps, turbans). Marudhara wears smooth lapped shells: matched and polished for the court,
scoured, chipped and re-glazed in odd whites for everybody else. Jaladhi wears mismatched sealed salvage.

    make("walker", world="marudhara", rich=0.5, pose="walk", seed=3)  ->  one object, feet at z = 0, facing -y
"""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import jaladhi_folk as F
import jaladhi_look as L
import king_kit as K
from homes_make import UP, Maker, bez, move, rot, unit

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
POSES = {
    "walk": {("upperleg01", "L"): (X, -27), ("lowerleg01", "L"): (X, 9), ("foot", "L"): (X, -9), ("upperleg01", "R"): (X, 17), ("lowerleg01", "R"): (X, 30), ("foot", "R"): (X, 14),
             ("upperarm01", "L"): ((0.42, 1, 0.1), 50), ("upperarm01", "R"): ((-0.40, -1, 0.1), 50), ("lowerarm01", "L"): (X, -18), ("lowerarm01", "R"): (X, -34), "trunk": ((1, 0, -0.9), 7), "head": ((0.4, 0, 1), 6)},
    "stride": {("upperleg01", "R"): (X, -30), ("lowerleg01", "R"): (X, 13), ("foot", "R"): (X, -8), ("upperleg01", "L"): (X, 20), ("lowerleg01", "L"): (X, 34), ("foot", "L"): (X, 16),
               ("upperarm01", "R"): ((0.42, -1, 0.1), 50), ("upperarm01", "L"): ((-0.42, 1, 0.1), 50), ("lowerarm01", "R"): (X, -22), ("lowerarm01", "L"): (X, -40), "trunk": ((1, 0, 0.9), 9), "head": ((1, 0, -0.8), 8)},
    "stand": {("upperleg01", "L"): ((-1, 0.5, 0.6), 11), ("lowerleg01", "L"): (X, 15), ("foot", "L"): (X, -4), ("upperleg01", "R"): (Y, 4), ("upperarm01", "L"): ((0.05, 1, 0), 51), ("upperarm01", "R"): ((-0.12, -1, 0), 50),
              ("lowerarm01", "L"): (X, -14), ("lowerarm01", "R"): (X, -24), "hips": (Y, -2), "trunk": ((0.2, 0.6, 0.8), 6), "head": ((0.3, 0, 1), 18)},
    "talk": {("upperleg01", "R"): ((-1, -0.4, -0.5), 10), ("lowerleg01", "R"): (X, 13), ("upperleg01", "L"): (Y, -4), ("upperarm01", "L"): ((0.05, 1, 0), 51), ("upperarm01", "R"): ((-0.9, -1, 0), 44), ("lowerarm01", "R"): ((-1, 0.2, 0.5), 78),
             ("lowerarm01", "L"): (X, -20), "trunk": ((0.3, -0.5, -0.8), 7), "head": ((0.1, 0.2, -1), 14)},
    "haul": {("upperleg01", "L"): (X, -20), ("lowerleg01", "L"): (X, 16), ("foot", "L"): (X, -5), ("upperleg01", "R"): (X, 19), ("lowerleg01", "R"): (X, 20), ("foot", "R"): (X, 10),
             ("upperarm01", "L"): ((0.10, 1, 0), 52), ("upperarm01", "R"): ((-0.1, -1, 0), 44), ("lowerarm01", "L"): (X, -5), ("lowerarm01", "R"): (X, -30), "trunk": ((0.7, -0.75, 0), 11), "head": ((0.2, 0.9, 0.3), 9), "grip": 62},
    "crouch": {("upperleg01", "L"): ((-1, 0.18, 0), 104), ("lowerleg01", "L"): (X, 122), ("foot", "L"): (X, -20), ("upperleg01", "R"): ((-1, -0.30, 0), 62), ("lowerleg01", "R"): (X, 128), ("foot", "R"): (X, 22),
               ("upperarm01", "L"): ((-1, 0.75, 0), 58), ("upperarm01", "R"): ((-1, -0.7, 0), 66), ("lowerarm01", "L"): ((-1, 0, -0.4), 46), ("lowerarm01", "R"): ((-1, 0, 0.4), 40), "trunk": (X, 24), "head": (X, 14), "grip": 40},
    "sit": {("upperleg01", "L"): ((-1, 0.10, 0), 82), ("upperleg01", "R"): ((-1, -0.12, 0), 78), ("lowerleg01", "L"): (X, 76), ("lowerleg01", "R"): (X, 60), ("foot", "R"): (X, 12), ("upperarm01", "L"): ((-0.5, 1, 0), 44), ("upperarm01", "R"): ((-0.6, -1, 0), 44),
            ("lowerarm01", "L"): (X, -52), ("lowerarm01", "R"): (X, -46), "trunk": ((1, 0, 0.3), 14), "head": ((0.4, 0, 1), 16)},
    "shade": {("upperleg01", "L"): ((-1, 0.5, 0.4), 9), ("lowerleg01", "L"): (X, 12), ("upperarm01", "L"): ((0, 1, 0), 51), ("upperarm01", "R"): ((-1, 0.35, 0.2), 100), ("lowerarm01", "R"): ((-0.35, 0.2, 1), 96), ("lowerarm01", "L"): (X, -20), "trunk": (X, -4), "head": (X, -8)},
}
# where the arms go: (upper arm, forearm) as directions, x to their left, -y ahead
ARMS = {
    "walk": dict(L=((0.13, 0.30, -0.95), (0.05, -0.08, -1.0)), R=((-0.13, -0.26, -0.96), (0.02, -0.62, -0.80))),
    "stride": dict(L=((0.13, -0.30, -0.95), (-0.02, -0.66, -0.76)), R=((-0.13, 0.32, -0.95), (-0.05, -0.05, -1.0))),
    "stand": dict(L=((0.15, 0.04, -1.0), (0.02, -0.22, -1.0)), R=((-0.30, 0.24, -0.92), (0.62, -0.50, -0.50))),
    "talk": dict(L=((0.15, 0.05, -1.0), (0.0, -0.28, -0.95)), R=((-0.20, -0.12, -0.95), (0.22, -0.86, 0.32))),
    "haul": dict(L=((0.16, 0.0, -1.0), (0.05, -0.06, -1.0)), R=((-0.22, 0.02, -1.0), (-0.07, -0.05, -1.0))),
    "crouch": dict(L=((0.20, -0.72, -0.62), (-0.22, -0.72, -0.62)), R=((-0.20, -0.66, -0.68), (0.30, -0.76, -0.50))),
    "sit": dict(L=((0.20, -0.22, -0.94), (-0.10, -0.90, -0.28)), R=((-0.20, -0.28, -0.92), (0.18, -0.90, -0.22))),
    "shade": dict(L=((0.15, 0.05, -1.0), (0.02, -0.16, -1.0)), R=((-0.55, -0.66, 0.05), (0.52, -0.22, 0.66))),
}
DYE = dict(marudhara=[(0.20, 0.150, 0.105), (0.115, 0.090, 0.075), (0.165, 0.060, 0.038), (0.080, 0.085, 0.105), (0.235, 0.165, 0.085), (0.090, 0.105, 0.090)],
           jaladhi=[(0.045, 0.070, 0.095), (0.060, 0.085, 0.080), (0.095, 0.085, 0.065), (0.040, 0.045, 0.060), (0.105, 0.060, 0.045), (0.075, 0.090, 0.100)])


def canvas():
    """Heavy work cloth: weave, faded where it rubs, dark in the folds, dust or salt climbing from the hem."""
    m = bpy.data.materials.get("FH_Canvas")
    if m:
        return m
    m = bpy.data.materials.new("FH_Canvas")
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    col = n("ShaderNodeAttribute", attribute_name="Col").outputs["Color"]
    rest = n("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]
    pt = n("ShaderNodeNewGeometry").outputs["Pointiness"]
    z = n("ShaderNodeSeparateXYZ", {0: rest}).outputs["Z"]
    big, fine = n.noise(rest, 5.0, 7, 0.66), n.noise(rest, 60.0, 5, 0.6)
    dark = n("ShaderNodeVectorMath", {0: col, 3: 0.45}, operation="SCALE").outputs[0]
    c = n.mix(n.ramp(big, (0.36, 0.55), (0.62, 0.0)), col, dark)
    c = n.mix(n.ramp(pt, (0.44, 0.75), (0.50, 0.0)), c, dark)
    c = n.mix(n.ramp(pt, (0.51, 0.0), (0.58, 0.40)), c, n("ShaderNodeVectorMath", {0: col, 1: (0.10, 0.085, 0.065)}, operation="ADD").outputs[0])
    dust = n.math("MULTIPLY", n.ramp(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", big, 0.5), 0.6)), (0.05, 0.85), (0.75, 0.10)), n.math("MULTIPLY_ADD", fine, 0.6, 0.55))
    c = n.mix(dust, c, n("ShaderNodeAttribute", attribute_name="dust").outputs["Color"])
    t.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Sheen Weight"].default_value = 0.18
    wv = n.math("ADD", n("ShaderNodeTexWave", {"Vector": rest, "Scale": 430.0}, bands_direction="Z").outputs["Fac"], n("ShaderNodeTexWave", {"Vector": rest, "Scale": 430.0}, bands_direction="X").outputs["Fac"])
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", n.math("MULTIPLY", wv, 0.05), n.math("ADD", n.math("MULTIPLY", fine, 0.35), n.math("ADD", n.math("MULTIPLY", big, 0.8), n.math("MULTIPLY", n.noise(rest, 19.0, 6, 0.62, 1.5), 1.3)))), "Strength": 0.85, "Distance": 0.006}).outputs[0], b.inputs["Normal"])
    return m


def extra():
    """Hair and eyes."""
    out = {}
    for k, rough, spec in (("hair", 0.48, 0.45), ("eye", 0.07, 0.6)):
        m = bpy.data.materials.get("FH_" + k)
        if not m:
            m = bpy.data.materials.new("FH_" + k)
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            m.node_tree.links.new(L.N(m.node_tree)("ShaderNodeAttribute", attribute_name="Col").outputs["Color"], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, spec
        out[k] = m
    return out


def skin_of(m):
    """Skin that has been outdoors: uneven, freckled by sun, dusty, dry at the high points."""
    if m.get("weathered"):
        return
    m["weathered"] = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    rest = n("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(rest, 26.0, 6, 0.65), (0.42, 0.0), (0.62, 1.0)), 0.35), src, n("ShaderNodeVectorMath", {0: src, 1: (0.62, 0.50, 0.46)}, operation="MULTIPLY").outputs[0])
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(rest, 150.0, 4, 0.7), (0.52, 0.0), (0.66, 1.0)), 0.30), c, n("ShaderNodeVectorMath", {0: src, 1: (0.60, 0.46, 0.40)}, operation="MULTIPLY").outputs[0])
    pt = n("ShaderNodeNewGeometry").outputs["Pointiness"]
    c = n.mix(n.ramp(pt, (0.42, 0.7), (0.50, 0.0)), c, n("ShaderNodeVectorMath", {0: src, 1: (0.42, 0.26, 0.22)}, operation="MULTIPLY").outputs[0])
    dusty = n.math("MULTIPLY", n.ramp(n.noise(rest, 11.0, 8, 0.72), (0.46, 0.0), (0.62, 1.0)), 0.38)
    c = n.mix(dusty, c, (0.30, 0.205, 0.140))
    t.links.new(c, b.inputs["Base Color"])
    pore, line = n.noise(rest, 420.0, 3, 0.7), n.noise(rest, 60.0, 6, 0.65, 0.8)
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", n.math("MULTIPLY", pore, 0.35), line), "Strength": 0.40, "Distance": 0.0022}).outputs[0], b.inputs["Normal"])
    t.links.new(n.math("MULTIPLY_ADD", line, 0.45, 0.30), b.inputs["Roughness"])
    b.inputs["Subsurface Scale"].default_value = 0.35


def aim(a, b):
    a, b = unit(a), unit(b)
    ax = np.cross(a, b)
    return (tuple(ax) if np.linalg.norm(ax) > 1e-6 else (1.0, 0, 0)), math.degrees(math.atan2(np.linalg.norm(ax), np.dot(a, b)))


def posed(body, h, pose, seed, arms=None):
    v = F.D[body + "_v"].astype(float) * h
    if arms:
        pose = {k: q for k, q in pose.items() if not (isinstance(k, tuple) and k[0] in ("upperarm01", "lowerarm01"))}
        M, _, hd, _ = F.solve(body, h, pose)
        r = np.random.default_rng(seed + 900)
        for s, (U, W) in arms.items():
            i, j, k = (F.BI[f"{b}.{s}"] for b in ("upperarm01", "lowerarm01", "wrist"))
            u, w = M[i] @ (hd[j] - hd[i]), M[j] @ (hd[k] - hd[j])
            pose[("upperarm01", s)] = aim(u, np.array(U) + r.normal(0, 0.05, 3))
            pose[("lowerarm01", s)] = aim(K.rot(*pose[("upperarm01", s)]) @ w, np.array(W) + r.normal(0, 0.05, 3))
    M, T, hd, tl = F.solve(body, h, pose)
    pv = np.einsum("nk,nkij,nj->ni", F.WV, M[F.WI], v) + np.einsum("nk,nki->ni", F.WV, T[F.WI])
    J = {b: M[F.BI[b]] @ hd[F.BI[b]] + T[F.BI[b]] for b in F.BONES}
    J["_head"] = (M[F.BI["head"]], T[F.BI["head"]])
    return v, pv, J, pose


def normals(p, f):
    n = np.zeros_like(p)
    c = np.cross(p[f[:, 2]] - p[f[:, 0]], p[f[:, 3]] - p[f[:, 1]])
    for k in range(4):
        np.add.at(n, f[:, k], c)
    return unit(n)


def drape(p, f, pin, solid, sf, grow=0.10, frames=34, wind=(0, 0, 0), stiff=1.0, more=1):
    """Let a garment fall on a body. pin: 1 where it's gathered. Returns the settled points and faces."""
    sc = bpy.context.scene
    body = K.mesh_object("tmp_solid", solid, sf)
    body.modifiers.new("c", "COLLISION")
    body.collision.thickness_outer, body.collision.thickness_inner, body.collision.cloth_friction = 0.004, 0.02, 12
    g = K.mesh_object("tmp_cloth", p, f)
    vg = g.vertex_groups.new(name="pin")
    for w in np.unique(np.round(pin, 2)):
        if w > 0:
            vg.add(np.nonzero(np.abs(pin - w) < 0.006)[0].tolist(), float(w), "REPLACE")
    if more:
        g.modifiers.new("s", "SUBSURF").levels = more
    m = g.modifiers.new("c", "CLOTH")
    s = m.settings
    s.quality, s.mass, s.air_damping = 5, 0.25, 1.2
    s.tension_stiffness = s.compression_stiffness = 14 * stiff
    s.shear_stiffness, s.bending_stiffness = 6 * stiff, 0.18 * stiff
    s.vertex_group_mass, s.pin_stiffness, s.shrink_min = "pin", 1.0, -grow
    m.collision_settings.distance_min, m.collision_settings.collision_quality = 0.004, 2
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    w = None
    if np.linalg.norm(wind) > 0:
        bpy.ops.object.effector_add(type="WIND", location=(0, 0, 1))
        w = bpy.context.object
        w.rotation_euler = Vector(wind).to_track_quat("Z", "Y").to_euler()
        w.field.strength, w.field.noise, w.field.flow = float(np.linalg.norm(wind)), 2.0, 0.6
    for i in range(1, frames + 1):
        sc.frame_set(i)
    e = g.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    q = np.empty(len(e.vertices) * 3, np.float32)
    e.vertices.foreach_get("co", q)
    fo = np.empty(len(e.loops), np.int32)
    e.loops.foreach_get("vertex_index", fo)
    for o in (body, g, w):
        if o:
            bpy.data.objects.remove(o)
    sc.frame_set(1)
    return q.reshape(-1, 3).astype(float), fo.reshape(-1, 4)


class Fit:
    """Plates laid on a dressed body: each is measured off the cloth under it, so it sits on the person and not in them."""

    def __init__(self, mk, p, f):
        self.p, self.f, self.wind, self.dye = p, f, (0, 0, 0), np.array((0.1, 0.1, 0.1))
        self.mk, self.t = mk, BVHTree.FromPolygons(p.tolist(), f.tolist())

    def radius(self, c, d, far=0.45, most=0.30):
        o = c + d * far
        hit = self.t.ray_cast(Vector(o), Vector(-d), far)
        return min(far - hit[3], most) if hit[0] is not None else np.nan

    def shells(self, a, b, out, n, half, col, off=0.012, flare=0.018, lap=0.35, thick=0.006, kind="shell", chip=0.0, point=0.0, most=0.30, s0=0.0, s1=1.0, taper=0.0, tints=None, m=23):
        """n lapped plates down the line a to b, centred on the direction out, each covering half degrees to either side."""
        mk, r = self.mk, self.mk.r
        a, b = np.asarray(a, float), np.asarray(b, float)
        ax = unit(b - a)
        o = unit(np.asarray(out, float) - ax * np.dot(out, ax))
        sd = np.cross(ax, o)
        e = np.linspace(s0, s1, n + 1)
        for i in range(n - 1, -1, -1):
            w = e[i + 1] - e[i]
            t = np.linspace(0, 1, 12)
            hf = half * (1 - taper * i / max(n - 1, 1)) * r.uniform(0.95, 1.04)
            an = np.radians(np.linspace(-hf, hf, m))
            s = np.clip(e[i] - w * lap * 0.6 + t * w * (1 + lap), -0.4, 1.6)
            R = np.array([[self.radius(a + (b - a) * q, o * math.cos(x) + sd * math.sin(x), most=most) for x in an] for q in s])
            R = np.where(np.isnan(R), np.nanmedian(R) if np.isfinite(np.nanmedian(R)) else 0.08, R)
            for _ in range(3):              # hard shell doesn't follow every crease
                P_ = np.pad(R, 1, mode="edge")
                R = np.maximum(R * 0.97, (P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:] + 2 * R) / 6)
                R = np.minimum(R, np.percentile(R, 92))
            S, A = np.meshgrid(t, an, indexing="ij")
            q = np.abs(A) / math.radians(hf)
            ss = s[:, None] + 0 * A
            ss = ss + point * w * S * (1 - q ** 1.5) - 0.10 * w * S * q ** 6             # a pointed lower lip, rounded corners
            if chip:
                nb = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, 14), np.clip(r.normal(-0.3, 1, 14), 0, None))
                ss = ss - S ** 6 * nb[None] * chip * w
            RR = R + off + (0.004 * i) + flare * S ** 2.2 + 0.004 * np.exp(-((q - 0.97) / 0.05) ** 2)
            P = a + (b - a) * ss[..., None] + (o * np.cos(A)[..., None] + sd * np.sin(A)[..., None]) * RR[..., None]
            c = np.array(col[i % len(col)] if isinstance(col[0], (tuple, list, np.ndarray)) else col, float)
            c = mk.vary(c, 0.05)
            C = np.tile(c, (*S.shape, 1))
            if tints is not None:
                g = np.clip(0.9 - 1.5 * S, 0, 0.7)[..., None]
                C = C * (1 - g) + np.array(tints) * g
            mk.grid(kind, P, C.reshape(-1, 3), thick)
            mk.tube(kind if kind != "shell" else "shell", P[-1] - (o * np.cos(an)[:, None] + sd * np.sin(an)[:, None]) * thick * 0.5, thick * 0.62, c * 0.9, 5)
        return self

    def band(self, a, b, out, s, w, col, kind="rough", off=0.004, half=180, thick=0.004, m=41):
        """A strap or a cuff right round."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        ax = unit(b - a)
        o = unit(np.asarray(out, float) - ax * np.dot(out, ax))
        sd = np.cross(ax, o)
        an = np.radians(np.linspace(-half, half, m))
        ln = np.linalg.norm(b - a)
        rows = []
        for q in (s - w / 2 / ln, s, s + w / 2 / ln):
            R = np.array([self.radius(a + (b - a) * q, o * math.cos(x) + sd * math.sin(x)) for x in an])
            R = np.where(np.isnan(R), np.nanmedian(R), R)
            R = np.minimum(R, np.median(R) * 1.30)            # never out to the other leg or a hanging arm
            R = np.convolve(np.pad(R, 2, mode="wrap" if half == 180 else "edge"), np.ones(5) / 5, "valid")
            rows.append(a + (b - a) * q + (o * np.cos(an)[:, None] + sd * np.sin(an)[:, None]) * (R + off)[:, None])
        self.mk.grid(kind, np.array(rows), col, thick)
        return np.array(rows)


def blob(mk, kind, c, r3, col, n=10, m=17, power=1.0, frame=None):
    u, v = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, 2 * math.pi, m), indexing="ij")
    q = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1)
    q = np.sign(q) * np.abs(q) ** power * np.asarray(r3)
    mk.grid(kind, np.asarray(c) + (q if frame is None else q @ np.asarray(frame).T), col)


def make(name, world="marudhara", rich=0.5, body="man", h=1.74, pose="walk", seed=0, wind=(0.0, 0.0, 0.0), skin=0, gear=None, mats=None, hat=None):
    r = np.random.default_rng(seed)
    hat = hat or ("shell" if world == "marudhara" and r.random() < 0.75 else "none")
    ps = dict(grip=34) | (POSES[pose] if isinstance(pose, str) else pose)
    v, pv, J, ps = posed(body, h, ps, seed, ARMS.get(pose) if isinstance(pose, str) else None)
    P, z = F.PART, v[:, 2] / h
    dust = (0.42, 0.29, 0.18) if world == "marudhara" else (0.21, 0.205, 0.185)
    dye = np.array(DYE[world][r.integers(6)]) * r.uniform(0.85, 1.2)
    # --- the suit: every face from collar to cuffs, set a little off the body, then left to hang
    inn = (P["head"] < 0.05) & (P["neck"] < 0.55) & (P["hands"] < 0.35) & (P["feet"] < 0.42) & ~F.EYES
    f = F.QUADS[inn[F.QUADS].all(1)]
    cv, cf = K.compact(np.arange(len(v)), f)
    nb = normals(pv, F.QUADS)
    loose = 0.016 + 0.018 * K.smoothstep(0.0, 0.5, P["thigh"][cv] + P["shin"][cv]) + 0.010 * (P["arm"][cv] > 0.5)
    g0 = pv[cv] + nb[cv] * loose[:, None] * (h / 1.7)
    rim = np.zeros(len(cv))
    rim[(P["hands"][cv] > 0.06) | (P["feet"][cv] > 0.10) | (P["neck"][cv] > 0.30)] = 1.0
    belt = (np.abs(z[cv] - 0.585) < 0.012) & (P["arm"][cv] < 0.2)
    rim[belt] = 1.0
    skinny = np.maximum.reduce([rim, 0 * rim])
    g0 = np.where(skinny[:, None] > 0, pv[cv] + nb[cv] * 0.007, g0)
    q, qf = drape(g0, cf, skinny, pv[:13380], F.QUADS[(F.QUADS < 13380).all(1)], grow=0.15, wind=wind)
    suit = K.mesh_object(name + "_suit", q, qf[:, ::-1] if False else qf, canvas())
    # rest place for the weave and the dust: nearest body point's height
    from mathutils.kdtree import KDTree
    kd = KDTree(len(cv))
    for i, p in enumerate(g0):
        kd.insert(p, i)
    kd.balance()
    near = np.array([kd.find(p)[1] for p in q])
    rest = v[cv][near] + (q - g0[near])
    two = np.array(DYE[world][r.integers(6)])
    zz = z[cv][near]
    col = np.where((zz < 0.585)[:, None], dye * 0.8 if r.random() < 0.5 else two, dye)
    patch = np.zeros(len(q), bool)
    for _ in range(3 if rich < 0.8 else 0):         # patched knees and elbows
        c = rest[r.integers(len(rest))]
        patch |= (np.abs(rest - c) < [0.07, 0.07, 0.09]).all(1)
    col = np.where(patch[:, None], np.array(DYE[world][r.integers(6)]), col)
    me = suit.data
    me.attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([col, np.ones(len(q))]).astype(np.float32).ravel())
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rest.astype(np.float32).ravel())
    me.attributes.new("dust", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.tile([*dust, 1.0], (len(q), 1)).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    # --- the person inside it: head, neck and hands only
    curly = 40 if hat != "shell" and body == "woman" else 0
    who = F.person(name + "_skin", body, h, ps, suit=None, wear=1, skin=skin, curls=curly, curl_len=0.05 if body == "man" else 0.11, seed=seed, flow=(0.2, 0.3, -1))
    n0 = len(v)
    keep = np.ones(len(who.data.vertices), bool)
    keep[:n0] = (P["head"] > 0.02) | (P["neck"] > 0.42) | (P["hands"] > 0.30) | F.EYES
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(who.data)
    bm.verts.ensure_lookup_table()
    cl = bm.verts.layers.float_color["Col"]
    bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in np.nonzero(~keep)[0]], context="VERTS")
    for vv in bm.verts:
        if vv[cl][3] < 0.2 and vv[cl][0] < 0.03:
            vv[cl] = (0.36, 0.31, 0.27, 0.0)
        if 0.4 < vv[cl][3] < 0.6 or vv[cl][3] > 0.9:
            vv[cl] = (*(np.array(F.SKIN[skin]) * 0.8), 0.0)
    bm.to_mesh(who.data)
    bm.free()
    who.data.polygons.foreach_set("use_smooth", np.ones(len(who.data.polygons), bool))
    hr = bpy.data.materials["JAL_Hair"].node_tree.nodes["Principled BSDF"]
    hr.inputs["Roughness"].default_value, hr.inputs["Specular IOR Level"].default_value = 0.62, 0.25
    skin_of(bpy.data.materials["JAL_People"])
    # --- gear
    mk = Maker(seed * 7 + 1)
    mk.fine = 5.0
    solid = np.concatenate([q, pv])
    fit = Fit(mk, solid, np.concatenate([qf, F.QUADS[(F.QUADS < 13380).all(1)] + len(q)]))
    fit.wind, fit.dye = tuple(2.2 * np.asarray(wind)), dye
    (desert if world == "marudhara" else sea)(mk, fit, J, h, rich, r, body, hat, gear)
    ax0, ax1 = J["neck01"], J["neck03"]
    fw = J["_head"][0] @ np.array([0, -1.0, 0])
    for i in range(3):                       # the suit's own collar, up to the jaw
        fit.band(ax0, ax1, fw, -0.22 + 0.38 * i, 0.034 * h / 1.74, mk.vary(dye * 0.9, 0.05), kind="canvas", off=0.007 - 0.001 * i, thick=0.004)
    boots(mk, fit, J, pv, h, r, world)
    face(mk, body, h, J, pv, r, 0 if hat == "shell" else 1)
    kit = mk.build(name + "_gear", dict(mats, canvas=canvas(), **extra()))
    c_ = np.empty(len(kit.data.vertices) * 3, np.float32)
    kit.data.vertices.foreach_get("co", c_)
    kit.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", c_)
    kit.data.attributes.new("dust", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.tile([*dust, 1.0], (len(c_) // 3, 1)).astype(np.float32).ravel())
    obs = [suit, who, kit]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        if not o.users_collection:
            bpy.context.scene.collection.objects.link(o)
        o.select_set(True)
    bpy.context.view_layer.objects.active = suit
    bpy.ops.object.join()
    suit.name = name
    p = np.empty(len(suit.data.vertices) * 3, np.float32)
    suit.data.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    low = np.percentile(p[:, 2], 0.05)
    p[:, 2] -= low
    suit.data.vertices.foreach_set("co", p.ravel())
    return suit


POORS = [(0.47, 0.42, 0.35), (0.40, 0.345, 0.27), (0.52, 0.49, 0.44), (0.34, 0.33, 0.30), (0.43, 0.33, 0.25)]
TRADES = [(0.52, 0.47, 0.40), (0.48, 0.43, 0.36), (0.55, 0.50, 0.43)]
COURTS = [(0.82, 0.79, 0.73), (0.80, 0.72, 0.65)]


def shell_set(r, rich):
    """Money shows: a matched set, or whatever they could get, fix or inherit."""
    if rich > 0.8:
        c = COURTS[r.integers(2)]
        return lambda: [c], 0.0
    if rich > 0.3:
        c = np.array(TRADES[r.integers(3)])
        return lambda: [tuple(c * k) for k in (1.0, 0.93, 1.05)], 0.04
    return lambda: [POORS[r.integers(5)], POORS[r.integers(5)]], 0.13


def face(mk, body, h, J, pv, r, bare):
    """Irises, lashes, brows and, where nothing covers it, hair laid strand by strand."""
    M, T = J["_head"]
    v = F.D[body + "_v"].astype(float) * h
    up, fr = M @ np.array([0, 0, 1.0]), M @ np.array([0, -1.0, 0])
    sd = np.cross(up, fr)
    k, f0 = h / 1.74, mk.fine
    skull = (F.PART["head"] > 0.35) & ~F.EYES
    t = BVHTree.FromPolygons(pv.tolist(), F.QUADS[skull[F.QUADS].all(1)].tolist())
    ez = v[F.EYES, 2].mean()
    for s in (-1, 1):
        e = pv[F.EYES & (np.sign(v[:, 0]) == s)]
        c = (e.max(0) + e.min(0)) / 2
        R = np.linalg.norm(e - c, axis=1).mean()
        a = np.linspace(0, 2 * np.pi, 17)
        for rad, o, col in ((0.0063, 0.0003, (0.060, 0.030, 0.014)), (0.0068, 0.00015, (0.012, 0.008, 0.006)), (0.0024, 0.0006, (0.002, 0.002, 0.002))):
            q = np.linspace(0, rad * k, 4)[:, None]
            dep = np.sqrt(np.maximum(R ** 2 - q ** 2, 0)) + o * k
            mk.grid("glass" if col[0] < 0.005 else "eye", c + (sd * np.cos(a)[None, :, None] + up * np.sin(a)[None, :, None]) * q[..., None] + fr * (dep + 0 * a)[..., None], col)
        for i in range(130):                  # a brow
            x = r.uniform(0, 1)
            p = c + up * (0.0125 + 0.0050 * math.sin(math.pi * (0.25 + 0.6 * x)) + r.normal(0, 0.0014) * (1.25 - x)) * k + sd * s * (-0.010 + 0.040 * x) * k * (1 if np.dot(c - T, sd) * s > 0 else -1)
            hit = t.ray_cast(Vector(p + fr * 0.06), Vector(-fr), 0.12)
            if hit[0] is None:
                continue
            b, nn = np.array(hit[0]), np.array(hit[1])
            d = unit(sd * s * (1 if np.dot(c - T, sd) * s > 0 else -1) * 0.9 + up * (0.55 - 0.9 * x) + nn * 0.25)
            mk.tube("hair", np.array([b, b + d * 0.0030 * k, b + d * 0.0055 * k - nn * 0.0004]), np.array([0.00042, 0.00036, 0.0001]) * k, (0.016, 0.011, 0.009), 4, caps=False)
    if bare:
        z, yy = v[:, 2], v[:, 1]
        top = z[skull].max()
        rel = (z - ez) / (top - ez)
        dp = (yy - v[F.EYES, 1].min()) / (yy[skull].max() - yy[skull].min())
        sc = skull & (dp > np.where(rel > 0, 0.56 - 1.12 * rel, 0.60)) & (rel > -0.80)
        fs = F.QUADS[sc[F.QUADS].all(1)]
        n = 3400 if bare == 1 else 1500
        ar = np.linalg.norm(np.cross(pv[fs[:, 2]] - pv[fs[:, 0]], pv[fs[:, 3]] - pv[fs[:, 1]]), axis=1)
        cen = pv[skull].mean(0)
        crown = pv[np.nonzero(skull)[0][np.argmax(z[skull] - 0.4 * np.abs(v[skull, 0]))]] - fr * 0.05 * k
        for i in r.choice(len(fs), n, p=ar / ar.sum()):
            w = r.dirichlet(np.ones(4))
            p = w @ pv[fs[i]]
            nn = unit(p - cen)
            back = unit(-fr * 0.8 - up * 0.75 * np.clip(1.1 - np.dot(nn, up), 0, 1.4) + sd * np.sign(np.dot(nn, sd)) * 0.25 + r.normal(0, 0.16, 3))
            d = unit(back - nn * np.dot(back, nn))
            ln = r.uniform(0.022, 0.046) * k
            m_ = 6
            u = np.linspace(0, 1, m_)[:, None]
            wv = np.cross(nn, d) * np.sin(u * 7 + r.uniform(0, 6)) * 0.0022 * k
            P = p + d * ln * u + nn * (0.0105 + 0.0085 * np.sin(np.pi * np.minimum(u * 0.8, 1))) * k + wv
            c0 = np.array((0.013, 0.0095, 0.008)) * r.uniform(0.6, 1.8)
            mk.tube("hair", P, np.linspace(0.0013, 0.0003, m_) * k, c0, 4, caps=False)


def desert(mk, fit, J, h, rich, r, body, hat, gear):
    """Lapped shells for a world that sands everything down: shoulders, forearms, shins, a jointed back that ends in short tails, a high collar,
    and a hood of plates with the face shield slid up out of the way."""
    k = h / 1.74
    col, chip = shell_set(r, rich)
    tint = [(0.33, 0.17, 0.11), (0.20, 0.25, 0.24), (0.15, 0.16, 0.22), (0.36, 0.24, 0.12)][r.integers(4)] if rich < 0.8 else (0.62, 0.44, 0.24)
    kw = dict(chip=chip, tints=tint, thick=0.0045 * k)
    hip, neck = (J["upperleg01.L"] + J["upperleg01.R"]) / 2, J["neck01"]
    fwd = unit(np.cross(J["shoulder01.R"] - J["shoulder01.L"], UP))
    fwd = fwd * np.sign(-fwd[1] or 1)
    spine = unit(neck - hip)
    for s in "LR":
        sh, el, wr, kn, an, th = J[f"upperarm01.{s}"], J[f"lowerarm01.{s}"], J[f"wrist.{s}"], J[f"lowerleg01.{s}"], J[f"foot.{s}"], J[f"upperleg01.{s}"]
        side = unit(J[f"shoulder01.{s}"] - J["spine01"])
        side = unit(side - spine * np.dot(side, spine))
        if rich > 0.3 or r.random() < 0.8:
            fit.shells(sh - unit(el - sh) * 0.03 * k, el, side + UP * 0.35, 4 if rich > 0.8 else 3, 100 if rich > 0.8 else 82, col(), 0.007 * k, 0.012 * k, s0=-0.03, s1=0.60 if rich > 0.8 else 0.42, point=0.5, most=0.095 * k, taper=0.15, **kw)
        back = unit(np.cross(wr - el, fwd)) if abs(np.dot(unit(wr - el), fwd)) < 0.9 else side
        back = back * np.sign(np.dot(back, side) or 1)
        if rich > 0.8 or (s == "R") or r.random() < 0.5:
            fit.shells(el, wr, back + side * 0.6, 2 if rich < 0.8 else 3, 92, col(), 0.005 * k, 0.006 * k, s0=0.10, s1=0.88, most=0.060 * k, **kw)
        fit.band(el, wr, side, 0.94, 0.035 * k, (0.050, 0.038, 0.030), off=0.003)
        if rich > 0.8 or r.random() < 0.45:
            front = unit(fwd - unit(an - kn) * np.dot(fwd, unit(an - kn)))
            fit.shells(kn, an, front, 3, 80, col(), 0.006 * k, 0.007 * k, s0=0.06, s1=0.84, point=0.35, most=0.080 * k, **kw)
        if rich > 0.8:
            fit.shells(th, kn, side + fwd * 0.5, 2, 62, col(), 0.010 * k, 0.012 * k, s0=0.20, s1=0.78, point=0.4, most=0.13 * k, **kw)
    # the jointed back: from between the shoulders down, each plate over the next, the last ones hanging free as tails
    n = 5 if rich > 0.3 else 4
    fit.shells(neck + spine * -0.02, hip, -fwd, n, 92 if rich > 0.8 else 58, col(), 0.008 * k, 0.010 * k, s0=0.04, s1=0.86, point=0.35, most=0.20 * k, taper=-0.10, m=31, **kw)
    if rich > 0.8:
        fit.shells(neck, hip, fwd, 3, 62, col(), 0.008 * k, 0.010 * k, s0=0.10, s1=0.56, point=0.4, most=0.18 * k, m=27, **kw)
    d = -fwd
    for i, (a0, a1) in enumerate(((-98, -34), (-32, 32), (34, 98))):          # tails: three stiff cloth panels under a short row of plates
        n1, n2 = 13, 13
        A, t = np.meshgrid(np.radians(np.linspace(a0, a1, n1)), np.linspace(0, 1, n2), indexing="ij")
        sd = np.cross(spine, d)
        w0 = np.array([[fit.radius(hip + spine * 0.10 * k, d * math.cos(x) + sd * math.sin(x), most=0.22 * k)] for x in A[:, 0]])
        w0 = np.where(np.isnan(w0), 0.14 * k, w0)
        R = w0 + 0.016 * k + 0.13 * k * t ** 1.2
        ln = (0.46 if rich > 0.3 else 0.38) * h * 0.62 * (1 - 0.10 * abs(i - 1)) * (1 + 0.03 * np.sin(A * 23 + i) * (rich < 0.3))
        Q = hip + spine * 0.10 * k - UP * (ln * t)[..., None] + (d * np.cos(A)[..., None] + sd * np.sin(A)[..., None]) * R[..., None]
        ii = np.arange(n1 * n2).reshape(n1, n2)
        fq = np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1).reshape(-1, 4)
        pin = np.zeros((n1, n2))
        pin[:, :2] = 1
        q, _ = drape(Q.reshape(-1, 3), fq, pin.ravel(), fit.p, fit.f, grow=0.03, frames=36, wind=fit.wind, stiff=1.4, more=0)
        Q = q.reshape(n1, n2, 3)
        c = fit.dye * (0.85 if i != 1 else 0.7)
        mk.grid("canvas", Q, c, 0.004)
    fit.band(hip, neck, fwd, 0.27, 0.055 * k, (0.055, 0.040, 0.030), off=0.010)
    for a in (-52, 48):                       # pouches on the belt
        sd = np.cross(spine, fwd)
        dr = fwd * math.cos(math.radians(a)) + sd * math.sin(math.radians(a))
        c = hip + spine * 0.10 * k
        blob(mk, "rough", c + dr * (np.nan_to_num(fit.radius(c, dr), nan=0.15) + 0.030), np.array([0.045, 0.030, 0.055]) * k, mk.vary((0.10, 0.065, 0.042), 0.1), power=0.55)
    # collar and hood
    M, T = J["_head"]
    hc = (J["head"] + UP * 0.0)
    up = unit(M @ np.array([0, 0, 1.0]))
    fr = unit(M @ np.array([0, -1.0, 0]))
    sd = np.cross(up, fr)
    c0 = neck * 0.5 + J["neck02"] * 0.5
    A, t = np.meshgrid(np.radians(np.linspace(40, 320, 41)), np.linspace(0, 1, 9), indexing="ij")
    for i in range(2):
        R = (0.098 - 0.012 * i) * k + (0.012 - 0.003 * i) * k * (t - 0.35) ** 2 * 4
        lift = (-0.035 + 0.050 * i) * k + t * 0.075 * k * (0.55 + 0.45 * np.cos(A - math.pi))
        Q = c0 + (fr * np.cos(A)[..., None] * 1.05 + sd * np.sin(A)[..., None] * 1.05) * R[..., None] + up * lift[..., None] + spine * 0.0
        mk.grid("shell", Q, mk.vary(np.array(col()[0]), 0.04), 0.004)
    if hat == "shell":
        top, brow = F.D[body + "_v"][F.PART["head"] > 0.5][:, 2].max() * h, None
        cen = M @ np.array([0, 0.0, top - 0.105 * k]) + T
        HV = F.D[body + "_v"][(F.PART["head"] > 0.5) & ~F.EYES] * h
        cen = M @ np.array([0, (HV[:, 1].min() + HV[:, 1].max()) / 2 + 0.008 * k, top - 0.108 * k]) + T
        rx, ry, rz = 0.092 * k, 0.112 * k, 0.122 * k
        cs = col()
        for i in range(4):                     # plates from brow to nape, each tucked under the one in front
            a0, a1 = 38 + 46 * i, 38 + 46 * i + 60
            E, B = np.meshgrid(np.radians(np.linspace(a0, a1, 10)), np.radians(np.linspace(-98, 98, 31)), indexing="ij")
            g = 1.05 + 0.030 * (3 - i) / 3 + 0.035 * np.linspace(0, 1, 10)[:, None] ** 3
            loc = np.stack([rx * np.sin(B) * 1.02, 0 * B, 0 * B], -1)
            cb = np.cos(B)
            Q = cen + g[..., None] * (sd * loc[..., :1] + fr * (ry * np.cos(E) * cb)[..., None] + up * (rz * np.sin(E) * cb)[..., None])
            # where the arc runs low at the sides it follows the ears down
            Q = Q - up * (0.050 * k * np.abs(np.sin(B)) ** 5)[..., None]
            c = mk.vary(np.array(cs[i % len(cs)]), 0.05)
            mk.grid("shell", Q, c, 0.004)
        for (a0, a1, g, kind, c) in ((52, 100, 1.17, "glass", (0.10, 0.07, 0.03)),):      # the shield, pushed up over the brow
            E, B = np.meshgrid(np.radians(np.linspace(a0, a1, 12)), np.radians(np.linspace(-72, 72, 27)), indexing="ij")
            cb = np.cos(B)
            Q = cen + g * (sd * (rx * np.sin(B) * 1.05)[..., None] + fr * (ry * np.cos(E) * cb)[..., None] + up * (rz * np.sin(E) * cb)[..., None])
            mk.grid(kind, Q, c, 0.003)
            mk.tube("steel", Q[0], 0.0035, (0.22, 0.17, 0.12), 6)
            mk.tube("steel", Q[-1], 0.0035, (0.22, 0.17, 0.12), 6)
        for s in (-1, 1):
            q = cen + sd * s * rx * 1.13 + up * 0.012 * k
            blob(mk, "steel", q, np.array([0.016, 0.020, 0.020]) * k, (0.24, 0.19, 0.14), 8, 13, frame=np.stack([sd, fr, up], 1))
    if gear == "tank":          # the day's water, on the back
        c = neck - spine * 0.22 * k - fwd * (np.nan_to_num(fit.radius(neck - spine * 0.22 * k, -fwd), nan=0.14) + 0.10 * k)
        a = np.linspace(0, 2 * np.pi, 29)
        sd2 = np.cross(spine, fwd)
        rows, C = [], []
        st, pale = np.array([(0.30, 0.07, 0.04), (0.06, 0.10, 0.17), (0.40, 0.24, 0.06)][r.integers(3)]), np.array((0.40, 0.36, 0.29))
        for z_, q in ((-0.19, 0.01), (-0.19, 0.085), (-0.175, 0.098), (-0.09, 0.1), (-0.085, 0.1), (-0.05, 0.1), (-0.045, 0.1), (0.0, 0.1), (0.005, 0.1), (0.04, 0.1), (0.045, 0.1), (0.15, 0.098), (0.175, 0.08), (0.185, 0.035), (0.21, 0.03), (0.21, 0.001)):
            rows.append(c + spine * z_ * k + (sd2 * np.cos(a)[:, None] * 1.12 + fwd * np.sin(a)[:, None] * 0.85) * q * k)
            C.append(np.tile(st if -0.088 < z_ < -0.047 or 0.002 < z_ < 0.042 else pale, (29, 1)))
        mk.grid("plate", np.array(rows), np.array(C).reshape(-1, 3))
        for s in (-1, 1):
            q = c + sd2 * s * 0.07 * k
            pts = [q + spine * 0.12 * k, q + spine * 0.17 * k + fwd * 0.03 * k]
            for u in np.linspace(0, 1, 13):
                dr = unit(fwd * math.cos(math.radians(24 + 62 * u ** 1.6)) + sd2 * s * math.sin(math.radians(24 + 62 * u ** 1.6)))
                c_ = neck - spine * (0.055 + 0.27 * u) * k
                pts.append(c_ + dr * (np.nan_to_num(fit.radius(c_, dr, most=0.19 * k), nan=0.12 * k) + 0.008))
            mk.tube("rough", bez(pts, 40), 0.013 * k, (0.075, 0.052, 0.036), 7, flat=0.35)
    if gear == "cans":
        for s in "LR":
            q = (J[f"finger3-1.{s}"] + J[f"finger3-2.{s}"]) / 2
            jug(mk, r, q, k)


def jug(mk, r, top, k=1.0):
    """A dented water can with a family's stripes, hanging from the hand."""
    c = np.asarray(top, float)
    a = np.linspace(0, 2 * np.pi, 25)
    base, st = mk.vary((0.36, 0.31, 0.24)), [(0.30, 0.07, 0.04), (0.06, 0.12, 0.16), (0.40, 0.24, 0.06)][r.integers(3)]
    rows, C = [], []
    for z, q in ((-0.42, 0.001), (-0.42, 0.10), (-0.405, 0.112), (-0.33, 0.114), (-0.325, 0.114), (-0.285, 0.114), (-0.28, 0.114), (-0.19, 0.11), (-0.145, 0.075), (-0.13, 0.05), (-0.105, 0.05), (-0.105, 0.001)):
        dn = 1 - 0.12 * np.exp(-((np.cos(a - 1.0) - 1) / 0.15) ** 2) * (abs(z + 0.27) < 0.09)
        rows.append(c + np.stack([q * dn * np.cos(a) * 0.72, q * dn * np.sin(a) * 1.15, 0 * a + z], -1) * k)
        C.append(np.tile(st if -0.328 < z < -0.282 else base, (25, 1)))
    mk.grid("plate", np.array(rows), np.array(C).reshape(-1, 3))
    mk.tube("steel", c + bez([(0, -0.09, -0.15), (0, -0.075, -0.03), (0, 0, 0.0), (0, 0.075, -0.03), (0, 0.09, -0.15)], 17) * k, 0.008 * k, (0.16, 0.12, 0.09), 7)


def sea(mk, fit, J, h, rich, r, body, hat, gear):
    """Jaladhi's town gear: a sealed vest of salvage panels no two of one age, one good forearm piece, a tool roll, rope."""
    k = h / 1.74
    hip, neck = (J["upperleg01.L"] + J["upperleg01.R"]) / 2, J["neck01"]
    fwd = unit(np.cross(J["shoulder01.R"] - J["shoulder01.L"], UP))
    fwd = fwd * np.sign(-fwd[1] or 1)
    spine = unit(neck - hip)
    sal = [(0.16, 0.20, 0.21), (0.24, 0.22, 0.18), (0.10, 0.14, 0.18), (0.26, 0.13, 0.08), (0.12, 0.19, 0.17)]
    one = lambda: [sal[r.integers(5)], sal[r.integers(5)]]  # noqa: E731
    kw = dict(kind="paint", thick=0.006 * k, lap=0.12, flare=0.003)
    if r.random() < 0.7:
        fit.shells(neck, hip, -fwd, 2, 84, one(), 0.009 * k, s0=0.08, s1=0.78, most=0.20 * k, m=29, **kw)
        for a in (-1, 1):
            sd = np.cross(spine, fwd)
            fit.shells(neck, hip, fwd + sd * a * 0.62, 2, 27, one(), 0.009 * k, s0=0.16, s1=0.78, most=0.20 * k, **kw)
    s = "LR"[r.integers(2)]
    side = unit(J[f"shoulder01.{s}"] - J["spine01"])
    if r.random() < 0.7:
        fit.shells(J[f"lowerarm01.{s}"], J[f"wrist.{s}"], side, 2, 110, one(), 0.007 * k, s0=0.15, s1=0.9, most=0.08 * k, **kw)
    if r.random() < 0.6:
        for q in "LR":
            fit.shells(J[f"lowerleg01.{q}"] + UP * 0.05 * k, J[f"foot.{q}"], fwd, 1, 80, one(), 0.008 * k, s0=0.0, s1=0.34, most=0.10 * k, **kw)
    fit.band(hip, neck, fwd, 0.24, 0.045 * k, (0.050, 0.042, 0.034), off=0.009)
    for a in (-60, 40, 130):
        sd = np.cross(spine, fwd)
        dr = fwd * math.cos(math.radians(a)) + sd * math.sin(math.radians(a))
        c = hip + spine * 0.085 * k
        blob(mk, "rough", c + dr * (np.nan_to_num(fit.radius(c, dr), nan=0.15) + 0.028), np.array([0.040, 0.028, 0.060]) * k, mk.vary((0.075, 0.060, 0.046), 0.12), power=0.6)
    if gear == "coil":
        sh, c = J["shoulder01.R"], hip * 0.45 + neck * 0.55
        a = np.linspace(0, 2 * np.pi * 5, 160)
        ax1, ax2 = unit(sh + UP * 0.08 - (c - spine * 0.16)), fwd
        for j in (0,):
            mk.tube("rope", c + ax1 * 0.02 + (ax1 * np.cos(a)[:, None] * 0.27 + ax2 * np.sin(a)[:, None] * 0.175) * k + np.cross(ax1, ax2) * (0.010 * a / 6.28 - 0.02)[:, None], 0.010 * k, (0.27, 0.20, 0.12), 6)


def boots(mk, fit, J, pv, h, r, world):
    k = h / 1.74
    col = mk.vary((0.085, 0.062, 0.045) if world == "marudhara" else (0.040, 0.045, 0.048), 0.12)
    P = F.PART
    for s, sg in (("L", 1), ("R", -1)):
        ids = np.nonzero((P["feet"] > 0.35) & ((F.D["man_v"][:, 0] * sg) > 0))[0]
        q = pv[ids]
        an, toe = J[f"foot.{s}"], None
        d = unit((q[np.argmax(np.linalg.norm(q - an, axis=1))] - an) * [1, 1, 1])
        up = unit(UP * 0 + unit(J[f"lowerleg01.{s}"] - an) - d * np.dot(unit(J[f"lowerleg01.{s}"] - an), d))
        sd = np.cross(d, up)
        x, y, z = (q - an) @ d, (q - an) @ sd, (q - an) @ up
        x0, x1, zb = x.min() - 0.014 * k, x.max() + 0.012 * k, z.min() - 0.004
        t = np.linspace(0, 1, 15)
        rows, sole = [], []
        a = np.linspace(0, 2 * np.pi, 25)
        for u in t:
            c = x0 + (x1 - x0) * u
            near = np.abs(x - c) < 0.022 * k
            ym, yM = (np.percentile(y[near], 4), np.percentile(y[near], 96)) if near.sum() > 5 else (-0.02, 0.02)
            zt = min(np.percentile(z[near], 97) if near.sum() > 5 else zb + 0.03, 0.035 * k) + 0.010 * k
            e = 0.35 + 0.65 * math.sin(math.pi * min(max(u * 0.92 + 0.06, 0), 1)) ** 0.35
            m_, w = (ym + yM) / 2, ((yM - ym) / 2 + 0.008 * k) * e
            hh = (zt - zb) / 2 * (0.55 + 0.45 * e)
            C = an + d * c + sd * m_ + up * (zb + hh)
            rows.append(C + sd * (np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.75 * w)[:, None] + up * (np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.75 * hh)[:, None])
            S_ = an + d * c + sd * m_ + up * (zb - 0.008 * k)
            sole.append(S_ + sd * (np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.5 * (w + 0.006 * k))[:, None] + up * (np.sin(a) * 0.012 * k)[:, None])
        for R_, c_ in ((rows, col), (sole, col * 0.45)):
            R_ = [R_[0].mean(0) + (R_[0] - R_[0].mean(0)) * 0.001, *R_, R_[-1].mean(0) + (R_[-1] - R_[-1].mean(0)) * 0.001]
            mk.grid("rough", np.array(R_), c_)
        kn = J[f"lowerleg01.{s}"]                       # the shaft, laced tight over the suit
        for i, q_ in enumerate((0.985, 0.93, 0.875, 0.82)):
            fit.band(an, kn, d, 1 - q_, 0.030 * k, mk.vary(col, 0.1), off=0.006 + 0.003 * (i % 2), half=180)


# ---------------------------------------------------------------------------- a crowd, made once
CAST = dict(
    marudhara=[("walk", "man", 0.5, "shell", "tank"), ("walk", "woman", 0.5, "none", ""), ("stride", "man", 0.5, "shell", ""), ("stride", "woman", 0.0, "shell", "tank"), ("stand", "man", 0.0, "none", ""), ("stand", "woman", 0.5, "shell", ""),
               ("talk", "woman", 0.5, "none", ""), ("talk", "man", 0.0, "shell", ""), ("haul", "man", 0.0, "shell", "cans"), ("haul", "woman", 0.5, "none", "cans"), ("crouch", "man", 0.0, "none", ""), ("sit", "man", 0.5, "shell", ""),
               ("shade", "woman", 0.5, "none", ""), ("stride", "varun", 0.5, "shell", ""), ("stand", "man", 1.0, "shell", "")],
    jaladhi=[("walk", "man", 0.5, "none", ""), ("walk", "woman", 0.5, "none", ""), ("stand", "man", 0.0, "none", "coil"), ("stand", "woman", 0.5, "none", ""), ("talk", "woman", 0.0, "none", ""), ("talk", "man", 0.5, "none", ""), ("haul", "woman", 0.5, "none", "cans"),
             ("crouch", "man", 0.0, "none", ""), ("sit", "man", 0.5, "none", ""), ("sit", "woman", 0.0, "none", ""), ("shade", "man", 0.5, "none", ""), ("stride", "varun", 0.0, "none", "")])
HEIGHT = dict(man=(1.68, 1.84), woman=(1.56, 1.70), varun=(1.18, 1.32))


def crowd(world, path, mats=None):
    """Everybody in CAST as a library file: a few seconds each, so they're made once. Returns {name: mesh}."""
    import os
    names = [f"{world}_{i}_{c[0]}" for i, c in enumerate(CAST[world])]
    if not os.path.exists(path):
        r = np.random.default_rng(12)
        for i, (nm, (pose, body, rich, hat, gear)) in enumerate(zip(names, CAST[world])):
            a = math.radians(r.uniform(0, 360))
            o = make(nm, world, rich, body, r.uniform(*HEIGHT[body]), pose, 40 + i, (4 * math.cos(a), 4 * math.sin(a), 0), int(r.integers(3)), gear, mats, hat)
            o.data.name = nm
            print("person", nm, len(o.data.vertices), flush=True)
        bpy.data.libraries.write(path, {bpy.data.meshes[n] for n in names}, fake_user=True)
        for n in names:
            bpy.data.objects.remove(bpy.data.objects[n])
        return {n: bpy.data.meshes[n] for n in names}
    with bpy.data.libraries.load(path) as (src, dst):
        dst.meshes = [n for n in src.meshes if n in names]
    return {m.name: m for m in dst.meshes}


def put(cast, pose, at, yaw, r, coll=None, only=None):
    """One of the cast in this pose, feet at `at`, facing yaw degrees (0 is -y)."""
    of = lambda k: CAST[k.split("_")[0]][int(k.split("_")[1])]  # noqa: E731
    ks = [k for k in cast if of(k)[0] == pose and (only is None or of(k)[1] == only)] or [k for k in cast if of(k)[0] == pose]
    o = bpy.data.objects.new("someone", cast[ks[int(r.integers(len(ks)))]])
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location, o.rotation_euler = np.asarray(at, float).tolist(), (0, 0, math.radians(yaw))
    return o

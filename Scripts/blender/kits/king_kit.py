"""Jaladhi's three stone kings, carved: real anatomy posed to the approved layout, in scale armour, with crowns and hair.

The bodies come from kits/data/king_base.npz (see king_base.py). Each king is posed to KING_ARMS in jaladhi_constants.py, then
carved: overlapping scale armour from collar to wrist, layered shoulder plates, a high collar, a crown with a wave frieze that the
crown town stands on, long stone hair, and bare hands. The middle king's hands are the Palm and the market bowl.

    python3 Scripts/blender/kits/king_kit.py            # clay previews of each king, about a minute

Units are metres in Jaladhi's world space, so a king is built where he stands.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import jaladhi_constants as J  # noqa: E402

H = J.KING_H
DATA = np.load(os.path.join(HERE, "data", "king_base.npz"))
BONES = [str(b) for b in DATA["bones"]]
BI = {b: i for i, b in enumerate(BONES)}
QUADS = DATA["quads"]
HEADS = {  # degrees: nod (down is positive), turn (toward his left is positive), tilt
    "king1_east": (17, 16, 5), "king2_middle": (7, 0, 0), "king3_west": (-3, -7, -2)}


HAIR = (-13.0, 193.0)           # degrees round the head the hair hangs from; 90 is the back
MOUSTACHE = ("king1_east",)
EARRINGS = ()


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rot(axis, deg):
    a, x = math.radians(deg), unit(axis)
    K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def frame(a, h):
    a = unit(a)
    h = unit(np.asarray(h) - a * np.dot(a, h))
    return np.stack([a, h, np.cross(a, h)], 1)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------- noise, for wear on real geometry
def vnoise(p, seed=0):
    """Smooth value noise in 3D, about -1 to 1. p is (n, 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                n = (i[:, 0] + dx) * 374761393 + (i[:, 1] + dy) * 668265263 + (i[:, 2] + dz) * 2147483647 + seed * 1274126177
                n = (n ^ (n >> 13)) * 1274126177
                n = ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1
                out = out + n * (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
    return out


def fbm(p, octaves=4, seed=0):
    a, s, o = 1.0, 0.0, 0.0
    for k in range(octaves):
        o = o + a * vnoise(p * 2 ** k + 17.3 * k, seed + k)
        s += a
        a *= 0.5
    return o / s


# ---------------------------------------------------------------------------- mesh helpers
def mesh_object(name, v, f, mat=None, coll=None, smooth=True):
    me = bpy.data.meshes.new(name)
    v, f = np.asarray(v, np.float32), np.asarray(f, np.int32)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    if f.shape[1] == 4:  # quads whose last two corners match are triangles
        tri = f[:, 2] == f[:, 3]
        n = np.where(tri, 3, 4)
        loops = f[np.arange(4)[None] < n[:, None]]
    else:
        n = np.full(len(f), 3)
        loops = f.ravel()
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(n)[:-1]]))
    me.polygons.foreach_set("use_smooth", np.full(len(f), smooth))
    me.update(calc_edges=True)
    me.validate()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def arrays(ob, evaluated=False):
    if evaluated:
        ob = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ob.data
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    n = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("normal", n)
    return v.reshape(-1, 3), n.reshape(-1, 3)


def bake(ob, *mods):
    """Apply modifiers given as (type, settings)."""
    for t, kw in mods:
        m = ob.modifiers.new(t, t)
        for k, val in kw.items():
            setattr(m, k, val)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def wear(ob, amp=0.35, scale=7.0, seed=0, chips=0.0, spare=None):
    """Push the surface about, so silhouettes read as old stone; chips takes bites out. spare(v) from 0 to 1 protects a face."""
    v, n = arrays(ob)
    d = fbm(v / scale, 4, seed) * amp
    if chips:
        c = fbm(v / 4.5 + 91, 3, seed + 9)
        d -= chips * smoothstep(0.30, 0.38, c)
    if spare is not None:
        d *= 1 - 0.85 * spare(v)
    ob.data.vertices.foreach_set("co", (v + n * d[:, None]).astype(np.float32).ravel())
    ob.data.update()
    return ob


class Bag:
    """Collects plates and tubes into one mesh."""

    def __init__(self):
        self.v, self.f, self.n = [], [], 0

    def add(self, v, f):
        self.v.append(np.asarray(v, np.float32))
        self.f.append(np.asarray(f, np.int32) + self.n)
        self.n += len(v)

    def grid(self, g, closed_u=False):
        """g is (rows, cols, 3)."""
        r, c = g.shape[:2]
        i = np.arange(r * c).reshape(r, c)
        if closed_u:
            i = np.concatenate([i, i[:, :1]], 1)
        f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        self.add(g.reshape(-1, 3), f)

    def build(self, name, mat=None, coll=None):
        return mesh_object(name, np.concatenate(self.v), np.concatenate(self.f), mat, coll)


def tube(bag, pts, radii, up=(0, 0, 1), flat=0.6, n=14, groove=0.0, grooves=4):
    """A lock of hair, a moustache: a tapering strand along pts, wider than it is thick, with carved grooves."""
    pts = np.asarray(pts, float)
    t = np.gradient(pts, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    up = np.broadcast_to(np.asarray(up, float), pts.shape)
    s = np.cross(t, up)
    s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6)
    u = np.cross(s, t)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 - groove * (0.5 + 0.5 * np.cos(a * grooves * 2)) if groove else np.ones(n)
    r = np.asarray(radii)[:, None]
    g = pts[:, None] + (s[:, None] * (np.cos(a) * k)[None, :, None] + u[:, None] * (np.sin(a) * k * flat)[None, :, None]) * r[..., None]
    bag.grid(g, closed_u=True)


def scroll(u, v):
    """The kings' carved mark: a running wave, each crest curling over into a spiral. u runs along the band (1 per wave),
    v goes from 0 to 1 up it. Returns the height of the relief, 0 to 1."""
    x = (u % 1.0) - 0.52
    y = (v - 0.52) * 0.95
    r = np.hypot(x, y) + 1e-6
    a = np.arctan2(y, x)
    k = 0.105  # the spiral's spacing
    arm = np.abs(((r / k - a / (2 * np.pi)) + 0.5) % 1.0 - 0.5) * k
    curl = smoothstep(0.034, 0.016, arm) * smoothstep(0.36, 0.33, r)
    foot = 0.13 + 0.30 * smoothstep(0.12, 0.62, u % 1.0) * smoothstep(1.0, 0.72, u % 1.0)
    wave = smoothstep(0.045, 0.015, np.abs(v - foot))
    rim = np.maximum(smoothstep(0.07, 0.03, v), smoothstep(0.93, 0.97, v))
    return np.maximum(np.maximum(curl, wave * (r > 0.3)), rim)


# ---------------------------------------------------------------------------- the pose
def finger_chain(side, k):
    return [BI[f"finger{k}-{i}.{side}"] for i in (1, 2, 3)]


def pose(king):
    """The body in world space: verts, and the frames the armour needs."""
    v = DATA[king + "_v"].astype(float) * H
    hd, tl = DATA[king + "_head"].astype(float) * H, DATA[king + "_tail"].astype(float) * H
    cx, cy = J.KINGS[king]
    org = np.array([cx, cy, J.FEET_Z])
    v, hd, tl = v + org, hd + org, tl + org
    A = [(np.eye(3), np.zeros(3)) for _ in BONES]

    def about(M, p0, p1):
        return M, np.asarray(p1) - M @ np.asarray(p0)

    # the head and neck
    nod, turn, tilt = HEADS[king]
    piv = hd[BI["neck02"]]
    full = rot((0, 0, 1), turn) @ rot((1, 0, 0), nod) @ rot((0, 1, 0), tilt)
    third = rot((0, 0, 1), turn * 0.4) @ rot((1, 0, 0), nod * 0.4) @ rot((0, 1, 0), tilt * 0.4)
    A[BI["neck02"]] = about(third, piv, piv)
    n3 = hd[BI["neck03"]]
    n3p = third @ (n3 - piv) + piv
    A[BI["neck03"]] = about(rot((0, 0, 1), turn * 0.7) @ rot((1, 0, 0), nod * 0.7) @ rot((0, 1, 0), tilt * 0.7), n3, n3p)
    hj = hd[BI["head"]]
    hjp = A[BI["neck03"]][0] @ hj + A[BI["neck03"]][1]
    headA = about(full, hj, hjp)
    faces = ("head", "eye", "jaw", "levator", "oculi", "orbicularis", "oris", "risorius", "special", "temporalis", "tongue")
    for b in BONES:
        if b.startswith(faces):
            A[BI[b]] = headA

    arms = {}
    HAND = {("king2_middle", "R"): dict(k=2.1, aim=(0, -1, 0.0), palm=(0, 0, 1), curl=(2, 4, 4), spread=0.6),
            ("king2_middle", "L"): dict(k=2.0, aim=(0.12, -1, 0.05), palm=(0, 0, 1), curl=(5, 5, 5), spread=1.0),
            ("king3_west", "R"): dict(k=1.12, aim=(0.02, -0.12, 1), palm=(0.1, -1, 0.0), curl=(4, 8, 8), spread=2.3),
            ("king1_east", "L"): dict(k=1.0, aim=(-0.35, -0.45, -0.85), palm=(-0.75, 0.6, 0), curl=(14, 24, 16), spread=0.5)}
    for side, sname in (("L", "left"), ("R", "right")):
        S0, E0, W0 = (hd[BI[f"{b}.{side}"]] for b in ("upperarm01", "lowerarm01", "wrist"))
        tS, E, W = (np.array(p, float) for p in J.KING_ARMS[king][sname])
        S = S0 + 0.35 * (tS - S0)
        hin0 = np.cross(E0 - S0, W0 - E0)
        hin1 = np.cross(E - S, W - E)
        hand = HAND.get((king, side), dict(k=1.0, aim=W - E, palm=(1 if side == "R" else -1, 0, 0), curl=(10, 14, 10), spread=0.5))
        k = hand["k"]
        th = 1.16 + 0.30 * (k - 1)

        def seg(p0, q0, p1, q1, t):
            F0, F1 = frame(q0 - p0, hin0), frame(q1 - p1, hin1)
            s = np.linalg.norm(q1 - p1) / np.linalg.norm(q0 - p0)
            return F1 @ np.diag([s, t, t]) @ F0.T, F1 @ F0.T

        Mu, Ru = seg(S0, E0, S, E, 1.22)
        Mf, Rf = seg(E0, W0, E, W, th)
        # shoulders ease toward the arm
        cl0 = hd[BI[f"clavicle.{side}"]]
        A[BI[f"shoulder01.{side}"]] = about(np.eye(3), S0, S)
        for b in ("upperarm01", "upperarm02"):
            A[BI[f"{b}.{side}"]] = about(Mu, S0, S)
        A[BI[f"lowerarm01.{side}"]] = about(Mf, E0, E)
        # the hand: fingers along aim, palm facing palm
        p2, p5, p3 = (hd[BI[f"finger{i}-1.{side}"]] for i in (2, 5, 3))
        f0 = p3 - W0
        n0 = np.cross(p2 - W0, p5 - W0) * (1 if side == "L" else -1)  # out of the palm
        curl_dir = (tl[BI[f"finger3-3.{side}"]] - p3)
        if np.dot(n0, curl_dir) < 0:
            n0 = -n0
        F0, F1 = frame(f0, n0), frame(hand["aim"], hand["palm"])
        Rh = F1 @ F0.T
        # half of the forearm's twist sits near the wrist
        ax = unit(W - E)
        ref = Rf @ unit(n0)
        want = Rh @ unit(n0)
        ref, want = (q - ax * np.dot(q, ax) for q in (ref, want))
        ang = math.degrees(math.atan2(np.dot(np.cross(ref, want), ax), np.dot(ref, want)))
        thick = np.eye(3) + (1.0 * (1 + 0.25 * (k - 1)) - 1) * (np.eye(3) - np.outer(ax, ax))
        A[BI[f"lowerarm02.{side}"]] = about(rot(ax, ang * 0.55) @ thick @ Mf, E0, E)
        Hm = Rh * k
        HA = about(Hm, W0, W)
        for b in ("wrist", "metacarpal1", "metacarpal2", "metacarpal3", "metacarpal4"):
            A[BI[f"{b}.{side}"]] = HA
        nrm, wide = unit(Rh @ unit(n0)), None
        for fi in range(1, 6):
            chain = finger_chain(side, fi)
            M, T = HA
            for j, bi in enumerate(chain):
                p0 = hd[bi]
                p1 = M @ p0 + T
                d = unit(M @ (tl[bi] - hd[bi]))
                hinge = np.cross(d, nrm)
                c = hand["curl"][j] * (0.5 if fi == 1 else 1)
                R = rot(hinge, c - (6 if j and fi > 1 else 0))
                if j == 0:
                    sp = {1: 0, 2: 5, 3: 1, 4: -4, 5: -9}[fi] * (hand["spread"] - 1)
                    sgn = np.sign(np.dot(np.cross(nrm, unit(hand["aim"])), Rh @ (p2 - p5))) or 1
                    R = rot(nrm, sp * sgn) @ R
                M = R @ M
                A[bi] = (M, p1 - M @ p0)
                M, T = A[bi]
        arms[side] = dict(S=S, E=E, W=W, palm=nrm, aim=unit(hand["aim"]), k=k, HA=HA)
    M = np.stack([a[0] for a in A])
    T = np.stack([a[1] for a in A])
    wi, wv = DATA["w_idx"], DATA["w_val"]
    pv = np.einsum("nk,nkij,nj->ni", wv, M[wi], v) + np.einsum("nk,nki->ni", wv, T[wi])
    mask = {}
    for nm, pre in (("armL", ("upperarm01.L", "upperarm02.L", "lowerarm01.L", "lowerarm02.L")),
                    ("armR", ("upperarm01.R", "upperarm02.R", "lowerarm01.R", "lowerarm02.R")),
                    ("handL", ("wrist.L", "metacarpal", "finger")), ("handR", ("wrist.R", "metacarpal", "finger")),
                    ("head", faces)):
        ids = [i for i, b in enumerate(BONES) if b.startswith(pre) and (not nm.startswith("hand") or b.endswith(nm[-1]))]
        mask[nm] = np.where(np.isin(wi, ids), wv, 0).sum(1)
    mask["neck"] = np.where(np.isin(wi, [BI["neck01"], BI["neck02"], BI["neck03"]]), wv, 0).sum(1)
    return dict(name=king, v=pv, c=np.array([cx, cy, 0.0]), arms=arms, mask=mask, headA=headA, hj=hjp, headR=full, joints=(hd, tl))


def sub_faces(sel, min_in=4):
    return QUADS[sel[QUADS].sum(1) >= min_in]


def bvh(v, f):
    return BVHTree.FromPolygons([Vector(p) for p in v], [tuple(dict.fromkeys(q)) for q in f.tolist()])


# ---------------------------------------------------------------------------- the carving
def scale_plate(w, L, h, nu=11, nv=11):
    """One armour scale in its own space: x across, y down the body, z out. A rounded plate with a raised keel, thick at its foot."""
    v = np.linspace(0, 1, nv)
    half = np.where(v < 0.45, 1.0, np.sqrt(np.clip(1 - ((v - 0.45) / 0.55) ** 2, 0.0, 1)) ** 0.85) * w / 2
    half[-1] = w * 0.07
    u = np.linspace(-1, 1, nu)
    X = half[:, None] * u[None]
    Y = np.repeat(v[:, None] * L, nu, 1)
    lift = h * (0.15 + 0.85 * v)[:, None]
    Z = lift * (1 - 0.28 * np.abs(u)[None] ** 3) + h * 0.45 * np.clip(1 - np.abs(u)[None] * 2.4, 0, 1) * smoothstep(0, 0.3, v)[:, None]
    top = np.stack([X, Y, Z], -1)
    ring = np.concatenate([top[:, 0], top[-1, 1:-1], top[::-1, -1]])
    skirt = np.stack([ring + [0, 0, 0], np.column_stack([ring[:, 0] * 0.97, ring[:, 1] - 0.02 * L, np.full(len(ring), -h * 0.9)])])
    i = np.arange(nu * nv).reshape(nv, nu)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    n0 = nu * nv
    m = len(ring)
    j = np.arange(m - 1)
    sf = np.stack([n0 + j, n0 + m + j, n0 + m + j + 1, n0 + j + 1], -1)
    return np.concatenate([top.reshape(-1, 3), skirt.reshape(-1, 3)]), np.concatenate([f, sf])


def lay_scales(bag, tree, rows, rng, w, L, h, gone=0.015):
    """rows: a list of rows; each row is a list of (origin, direction, down) rays from outside the body toward it."""
    for ri, row in enumerate(rows):
        for o, d, down in row:
            hit, n, _, _ = tree.ray_cast(Vector(o), Vector(d), 200)
            if hit is None:
                continue
            n = np.array(n)
            if np.dot(n, d) > 0:
                n = -n
            if np.dot(n, d) > -0.12 or rng.random() < gone:
                continue
            n = unit(n - 0.8 * np.asarray(d))
            t = np.asarray(down, float)
            t = unit(t - n * np.dot(t, n))
            s = np.cross(t, n)
            k = rng.uniform(0.94, 1.06)
            pv, pf = scale_plate(w * k, L * rng.uniform(0.95, 1.05), h * rng.uniform(0.85, 1.2))
            if rng.random() < 0.07:  # a foot broken off
                pv[:, 1] = np.minimum(pv[:, 1], L * rng.uniform(0.55, 0.8) + 0.12 * pv[:, 0])
            tw = rng.normal(0, 0.018)
            s, t = s + tw * t, t - tw * s
            bag.add(np.array(hit) + pv[:, :1] * s + (pv[:, 1:2] - L * 0.25) * t + pv[:, 2:] * n, pf)


def band(bag, path, up, out, height, waves, relief, nv=30, thick=1.6, per=22, prof=None, frieze=(0.0, 1.0)):
    """A carved band along a path (n, 3): up and out are (n, 3) directions; the wave frieze is real relief. prof(v) moves it outward."""
    n = max(len(path), int(waves * per))
    x = np.linspace(0, 1, len(path))
    xi = np.linspace(0, 1, n)
    I = lambda a: np.stack([np.interp(xi, x, np.asarray(a)[:, c]) for c in range(3)], -1)  # noqa: E731
    P, U, O = I(path), I(up), I(out)
    hgt = np.interp(xi, x, np.broadcast_to(height, len(path)))
    v = np.linspace(0, 1, nv)
    a, b = frieze
    vv = np.clip((v - a) / (b - a), 0, 1)
    rel = np.stack([scroll(xi * waves, np.full(n, q)) * (1 if a <= y <= b else 0) for q, y in zip(vv, v)])
    pr = prof(v) if prof else np.zeros(nv)
    g = P[None] + U[None] * (v[:, None] * hgt[None])[..., None] + O[None] * (pr[:, None] + relief * rel)[..., None]
    back = P[None] + U[None] * (np.array([1.0, 0.0])[:, None] * hgt[None])[..., None] + O[None] * (pr[[-1, 0]][:, None, None] - thick)
    bag.grid(np.concatenate([g, back, g[:1]]))


def carve(king, P, seed=1):
    """Everything carved on one king. Returns numpy pieces by name: (verts, faces)."""
    rng = np.random.default_rng(seed)
    v, mask, c = P["v"], P["mask"], P["c"]
    armw = np.maximum(mask["armL"], mask["armR"])
    handw = np.maximum(mask["handL"], mask["handR"])
    body_t = bvh(*subdiv(*compact(v, sub_faces((armw + handw < 0.6) & (mask["head"] < 0.5))), 2))
    scales, trim, hair = Bag(), Bag(), Bag()

    # scales on the chest and back, collar to well under the water
    rows, z, r = [], 33.0, 0
    while z > -62:
        n = 44
        row = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / n
            d = np.array([math.cos(a), math.sin(a), 0.0])
            o = c + d * np.array([75, 60, 0]) + [0, 0, z]
            row.append((o, unit(c + d * np.array([14, 0, 0]) + [0, 0, z] - o), (0, 0, -1)))
        rows.append(row)
        z -= 3.5
        r += 1
    lay_scales(scales, body_t, rows, rng, 6.6, 6.2, 1.35)

    # the arms: rings of scales from under the shoulder plates to the wrist, and a banded cuff
    for side in ("L", "R"):
        A = P["arms"][side]
        tree = bvh(*subdiv(*compact(v, sub_faces((mask["arm" + side] > 0.4))), 2))
        S, E, W = A["S"], A["E"], A["W"]
        L1, L2 = np.linalg.norm(E - S), np.linalg.norm(W - E)
        rows, s, r = [], 6.0, 0
        while s < L1 + L2 - 4:
            on_up = s < L1
            q = S + (E - S) * s / L1 if on_up else E + (W - E) * (s - L1) / L2
            blend = smoothstep(L1 - 9, L1 + 9, s)
            ax = unit(unit(E - S) * (1 - blend) + unit(W - E) * blend)
            e1 = unit(np.cross(ax, (0.3, 1, 0.2)))
            e2 = np.cross(ax, e1)
            n = 16
            rows.append([(q + 45 * (math.cos(a) * e1 + math.sin(a) * e2), -(math.cos(a) * e1 + math.sin(a) * e2), ax)
                         for a in (2 * math.pi * (i + 0.5 * (r % 2)) / n for i in range(n))])
            s += 3.4
            r += 1
        lay_scales(scales, tree, rows, rng, 6.2, 6.0, 1.2)
        # cuff
        ax = unit(W - E)
        e1 = unit(np.cross(ax, (0.3, 1, 0.2)))
        e2 = np.cross(ax, e1)
        for off, hgt in ((L2 - 8.5, 6.0),):
            q = E + ax * off
            path, out = [], []
            for a in np.linspace(0, 2 * math.pi, 65):
                d = math.cos(a) * e1 + math.sin(a) * e2
                hit = tree.ray_cast(Vector(q + d * 45), Vector(-d), 60)[0]
                path.append(np.array(hit) if hit is not None else q + d * 9)
                out.append(d)
            rr = np.linalg.norm(np.array(path) - q, axis=1)
            rr = np.full(len(rr), np.median(rr) * 0.5) + 0.5 * rr + 1.2
            band(trim, q + np.array(out) * rr[:, None], np.repeat([ax], 65, 0), np.array(out), hgt, 9, 0.7, prof=lambda t: 0.5 * np.cos((t - 0.5) * np.pi))

    # layered shoulder plates
    for side, sx in (("L", 1), ("R", -1)):
        A = P["arms"][side]
        ad = unit(A["E"] - A["S"])
        raised = ad[2] > 0.2
        pole = unit(np.array([sx * 0.62, -0.05, 0.95]) - 0.45 * ad)
        o = A["S"] + np.array([sx * 0.5, 0, -4.0])
        e1 = unit(np.cross(pole, (0, 1, 0)))
        e2 = np.cross(pole, e1)
        lames = ((0, 36, 3.6), (30, 60, 2.4), (54, 84, 1.2), (78, 106, 0.0))
        for li, (p0, p1, extra) in enumerate(lames[:3] if raised else lames):
            R0 = 18.2 + extra
            nu, nv = 420, 34
            az = np.linspace(0, 2 * np.pi, nu, endpoint=False)
            vv = np.linspace(0, 1, nv)
            pol = np.radians(p0 + (p1 - p0) * vv)
            waves = max(8, round(2 * math.pi * R0 * math.sin(math.radians(p1)) / 7.0))
            fr = np.clip((vv - 0.42) / 0.5, 0, 1)
            rel = np.stack([scroll(az / (2 * np.pi) * waves, np.full(nu, 1 - q)) * (0.42 <= y <= 0.94) for q, y in zip(fr, vv)])
            lip = 0.9 * smoothstep(0.86, 0.95, vv) - 0.5 * smoothstep(0.97, 1.0, vv)
            rad = R0 + lip[:, None] + 0.55 * rel + 0.6 * np.sin(vv * np.pi)[:, None]
            D = (np.cos(pol)[:, None, None] * pole + np.sin(pol)[:, None, None] * (np.cos(az)[None, :, None] * e1 + np.sin(az)[None, :, None] * e2))
            D = D * np.array([1.05, 1.12, 0.9])
            g = o + D * rad[..., None]
            inner = o + D[-1:] * (rad[-1:] - 2.4)[..., None]
            inner2 = o + D[:1] * (rad[-1:] - 3.2)[..., None]
            trim.grid(np.concatenate([g, inner, inner2]), closed_u=True)

    # the yoke: a broad carved collar plate lying on the chest and shoulders, then the high standing collar
    full_t = bvh(v, sub_faces((handw < 0.5) & (mask["head"] < 0.3)))
    az = np.linspace(0, 2 * np.pi, 97)
    nc = c + np.array([0, 0.0, 0])
    for r0, r1, waves, lift in ((15, 27, 30, 1.5), (13, 18.5, 24, 2.6)):
        g = []
        for t in np.linspace(0, 1, 14):
            ring = []
            for a in az[:-1]:
                d = np.array([math.cos(a), math.sin(a) * 0.86, 0])
                front = max(0.0, -math.sin(a))
                q = nc + d * (r0 + (r1 - r0) * t) + np.array([0, 0, 44 - 10 * t - 16 * front * t ** 1.3 - 4 * front])
                co, nn, _, _ = full_t.find_nearest(Vector(q))
                nn = np.array(nn)
                if np.dot(nn, d + np.array([0, 0, 0.7])) < 0:
                    nn = -nn
                ring.append(np.concatenate([np.array(co), nn]))
            g.append(ring)
        g = np.array(g)
        for _ in range(3):  # soften so the plate spans the hollows
            g[1:-1] = (g[:-2] + g[2:] + 2 * g[1:-1]) / 4
            g = (np.roll(g, 1, 1) + np.roll(g, -1, 1) + 2 * g) / 4
        nu = waves * 22
        xi = np.linspace(0, 96, nu, endpoint=False)
        i0 = xi.astype(int) % 96
        fr = (xi - xi.astype(int))[None, :, None]
        gg = g[:, i0] * (1 - fr) + g[:, (i0 + 1) % 96] * fr
        ti = np.linspace(0, 13, 40)
        t0 = np.minimum(ti.astype(int), 12)
        ft = (ti - t0)[:, None, None]
        gg = gg[t0] * (1 - ft) + gg[t0 + 1] * ft
        vv = np.linspace(0, 1, 40)
        rel = np.stack([scroll(xi / 96 * waves, np.full(nu, 1 - (y - 0.55) / 0.43)) * (0.55 <= y <= 0.98) for y in vv])
        nn = gg[..., 3:] / np.linalg.norm(gg[..., 3:], axis=-1, keepdims=True)
        top = gg[..., :3] + nn * (lift + 0.6 * rel)[..., None]
        edge = gg[-1:, :, :3] - nn[-1:] * 1.0
        trim.grid(np.concatenate([top, edge]), closed_u=True)
    for r0, z0, hb, hf, wv in ((14.6, 36.0, 13.0, 2.4, 17), (17.4, 34.0, 8.0, 1.6, 20)):
        a = az - np.pi / 2
        d = np.stack([np.cos(a), np.sin(a) * 0.92, np.zeros_like(a)], -1)
        back = smoothstep(-0.55, 0.6, np.sin(a))
        path = nc + d * r0 + np.stack([np.zeros_like(a), np.zeros_like(a) + 1.5, z0 - 6 * (1 - back) - 2], -1)
        up = np.stack([d[:, 0] * 0.22, d[:, 1] * 0.22, np.ones_like(a)], -1)
        band(trim, path, up, d, hf + 2 + (hb - hf) * back, wv, 0.55, thick=2.0, frieze=(0.35, 0.95), prof=lambda t: 0.8 * smoothstep(0.9, 1, t))

    # ---- the head: crown and hair, made in the head's own space, then turned with it
    M, T = P["headA"]
    org = np.array([c[0], c[1], J.FEET_Z])
    rest = DATA[king + "_v"].astype(float) * H + org
    hv = rest[mask["head"] > 0.6]
    topz = hv[:, 2].max()

    def slice_(z):
        s = hv[np.abs(hv[:, 2] - z) < 1.6]
        x0, x1, y0, y1 = s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()
        return np.array([(x0 + x1) / 2, (y0 + y1) / 2, z]), (x1 - x0) / 2, (y1 - y0) / 2
    toW = lambda p: p @ M.T + T  # noqa: E731
    cb, ax_, ay_ = slice_(topz - 12.0)
    a = np.linspace(0, 2 * np.pi, 129) - np.pi / 2
    d = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    ell = lambda k: cb + d * np.array([ax_ + k, ay_ + k, 0])  # noqa: E731
    out = d / np.stack([np.full(129, ax_), np.full(129, ay_), np.ones(129)], -1)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    crown = Bag()
    dip = 1.6 * np.cos(2 * (a + np.pi / 2))  # a little lower at the brow and the nape
    base = ell(1.3) + np.stack([0 * a, 0 * a, -1.0 - dip], -1)
    up = np.stack([out[:, 0] * 0.10, out[:, 1] * 0.10, 0 * a + 1], -1)
    band(crown, base, up, out, 9.5 + dip, 18, 0.85, nv=40, per=30, thick=3.0, frieze=(0.16, 0.86),
         prof=lambda t: 0.9 * smoothstep(0.1, 0.03, t) + 1.1 * smoothstep(0.88, 0.95, t))
    # a ring of round studs like pearls on the lower rim
    # the upper tier: rounded wave crests leaning out, one behind each curl
    base2 = ell(2.0) + np.stack([0 * a, 0 * a, 0 * a + 8.6], -1)
    lobes = 26
    n = lobes * 20
    x = np.linspace(0, 2 * np.pi, n, endpoint=False)
    o2 = np.stack([np.cos(x), np.sin(x), 0 * x], -1)
    oo = o2 / np.array([ax_, ay_, 1])
    oo /= np.linalg.norm(oo, axis=1, keepdims=True)
    ph = (x / (2 * np.pi) * lobes) % 1
    round_ = np.sqrt(np.clip(1 - ((ph - 0.5) / 0.5) ** 2, 0, 1))  # each flute is a rounded rib, like a scallop shell
    crest = 6.4 + 1.5 * round_ + 1.8 * np.maximum(0, -np.sin(x)) ** 3  # highest over the brow
    vv = np.linspace(0, 1, 26)
    P2 = cb + o2 * np.array([ax_ + 0.4, ay_ + 0.4, 0]) + [0, 0, 8.4]
    flare = 0.6 * vv + 2.6 * vv ** 3 + 0.7 * smoothstep(0.86, 0.93, vv)
    g = P2[None] + np.array([0, 0, 1.0]) * (vv[:, None] * crest[None])[..., None] + oo[None] * (flare[:, None] + 1.1 * round_[None] * (0.35 + 0.65 * vv[:, None]))[..., None]
    inner = g[[-1, 0]] - oo[None] * 2.2
    crown.grid(np.concatenate([g, inner]), closed_u=True)
    # the platform inside the crest, where the crown town stands
    rr = np.linspace(0.02, 1, 8)
    deck = cb + o2[None, ::6] * np.array([ax_ + 1.6, ay_ + 1.6, 0]) * rr[:, None, None] + np.array([0, 0, 11.5])
    crown.grid(deck, closed_u=True)
    crown.v = [toW(q.astype(float)).astype(np.float32) for q in crown.v]

    # hair: long carved locks from under the crown, over the collar, onto the shoulders
    full_t = bvh(v, QUADS)
    fwd = {"king1_east": 0.0, "king2_middle": 0.0, "king3_west": 0.0}[king]
    def fall(phi, t, r0, L, wave):
        """One line of hair: from under the crown, close to the skull, out over the collar and onto the shoulders."""
        dr = np.array([math.cos(phi), math.sin(phi), 0])
        side = abs(math.cos(phi))
        spread_ = 1 + (0.20 + 0.30 * side) * smoothstep(0.35, 0.95, t)
        amp = 1.7 * smoothstep(0.02, 0.3, t)
        tang = np.array([-dr[1], dr[0], 0])
        pts = cb * [1, 1, 0] + dr * (np.array([ax_, ay_, 0]) + r0) * spread_[:, None] + np.stack([0 * t, 0 * t, topz - 8.5 - L * t], -1)
        pts += tang * (amp * np.sin(t * 17 + wave))[:, None] + dr * (0.55 * amp * np.cos(t * 17 + wave))[:, None]
        w = 1 - 0.75 * smoothstep(0.1, 0.95, t)  # the top turns with the head, the ends lie on the shoulders
        q = toW(pts) * w[:, None] + pts * (1 - w)[:, None]
        for j in range(len(q)):
            co, nn, _, dist = full_t.find_nearest(Vector(q[j]))
            nn = np.array(nn)
            if np.dot(q[j] - np.array(co), nn) < 1.0 + r0 * 0.6 and dist < 16:
                q[j] = np.array(co) + nn * (1.0 + r0 * 0.6)
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        up_ = q - (toW(cb[None])[0] * w[:, None] + c * (1 - w)[:, None])
        up_[:, 2] *= 0.2
        return q, up_

    t = np.linspace(0, 1, 40)
    sheet_ = []  # the mass of hair under the locks, so no daylight shows through
    for f in np.linspace(0, 1, 60):
        sheet_.append(fall(math.radians(HAIR[0] + (HAIR[1] - HAIR[0]) * f), t, 0.2, 45, 3.0 * f)[0])
    sheet_ = np.array(sheet_)
    hair.grid(sheet_)
    for layer, (nl, rad, r0) in enumerate(((30, 3.0, 1.0), (24, 2.7, 2.7), (17, 2.3, 4.2))):
        for i in range(nl):
            f = (i + 0.5) / nl
            phi = math.radians(HAIR[0] + 1 + (HAIR[1] - HAIR[0] - 2) * f + rng.normal(0, 1.5))
            L = 47 * rng.uniform(0.86, 1.04) - 5 * layer
            q, up_ = fall(phi, t, r0, L, 3.0 * f + 0.9 * layer + rng.normal(0, 0.25))
            r = rad * (0.75 + 0.25 * smoothstep(0, 0.2, t)) * (1.0 - 0.8 * smoothstep(0.55, 1.0, t) ** 1.5) * rng.uniform(0.85, 1.2)
            tube(hair, q, r, up=up_, flat=0.66, n=22, groove=0.2, grooves=5)

    if king in EARRINGS:  # a carved wheel hangs from each ear: hub, petals, rim
        for sx in (-1, 1):
            ear = hv[(hv[:, 2] < topz - 14) & (hv[:, 2] > topz - 24) & (np.abs(hv[:, 1] - cb[1]) < 6)]
            e = ear[np.argmax(sx * ear[:, 0])]
            low = ear[np.abs(ear[:, 0] - e[0]) < 1.2][:, 2].min()
            q, th = np.linspace(0, 1, 40), np.linspace(0, 2 * np.pi, 145)
            Q, TH = np.meshgrid(q, th, indexing="ij")
            rel = 0.55 * np.exp(-((Q - 0.93) / 0.07) ** 2) + 0.7 * np.exp(-(Q / 0.2) ** 2) + 0.45 * np.abs(np.cos(TH * 6)) ** 0.6 * smoothstep(0.24, 0.40, Q) * smoothstep(0.84, 0.70, Q)
            rel *= np.sqrt(np.clip(1 - Q ** 14, 0, 1))
            R_ = 3.6 * Q
            o = np.array([e[0] + sx * 0.2, e[1] - 0.6, low - 2.6])
            nrm, u_ = unit([sx * 0.80, -0.60, 0]), unit([sx * 0.60, 0.80, 0])
            for s_ in (1, -1):
                g = o + (R_ * np.cos(TH))[..., None] * u_ + (R_ * np.sin(TH))[..., None] * np.array([0, 0, 1.0]) + (s_ * (0.35 + rel))[..., None] * nrm
                trim.grid(toW(g))
    if king in MOUSTACHE:
        lipn = [i for i in range(len(rest)) if mask["head"][i] > 0.6 and abs(rest[i, 0] - c[0]) < 1.2]
        front = rest[lipn]
        nose = front[np.argmin(front[:, 1])]
        lip = front[(front[:, 2] < nose[2] - 2.2) & (front[:, 2] > nose[2] - 5.5)]
        lp = lip[np.argmin(lip[:, 1])] if len(lip) else nose + [0, 2, -4]
        head_t = bvh(rest, QUADS)
        for lay in range(3):
            for sx in (-1, 1):
                t = np.linspace(0, 1, 26)
                x = sx * (10.8 - 1.6 * lay) * t
                zc = lp[2] + 1.5 - 0.75 * lay - 2.3 * smoothstep(0, 0.7, t) + (1.9 - 0.5 * lay) * smoothstep(0.7, 1, t)
                pts = []
                for xi, zi in zip(x, zc):
                    hit = head_t.ray_cast(Vector((c[0] + xi, nose[1] - 25, zi)), Vector((0, 1, 0)), 80)[0]
                    pts.append([c[0] + xi, (hit.y if hit else nose[1] + 5) - 0.15, zi])
                pts = np.array(pts)
                pts[2:-2] = (pts[:-4] + pts[1:-3] + pts[2:-2] + pts[3:-1] + pts[4:]) / 5
                tube(hair, toW(pts), 0.95 * np.sin(np.pi * np.clip(0.25 + 0.72 * t, 0, 1)) ** 0.7 + 0.1, up=M @ np.array([0, -1.0, 0]), flat=0.8, n=16, groove=0.18, grooves=4)

    out_ = {"scales": scales, "trim": trim, "crown": crown, "hair": hair}
    return out_, dict(crown_c=toW((cb + [0, 0, 11.5])[None])[0], crown_r=(ax_, ay_), crown_up=M @ np.array([0, 0, 1.0]))


# ---------------------------------------------------------------------------- the middle king's two hands
def hand_rest(king="king2_middle", side="L"):
    """A left hand in its own space: the wrist at 0, fingers along +x', palm up +z', thumb toward +y', in metres on a 300 m man."""
    v = DATA[king + "_v"].astype(float) * H
    hd, tl = DATA[king + "_head"].astype(float) * H, DATA[king + "_tail"].astype(float) * H
    W0 = hd[BI[f"wrist.{side}"]]
    p2, p3, p5 = (hd[BI[f"finger{i}-1.{side}"]] for i in (2, 3, 5))
    n0 = np.cross(p2 - W0, p5 - W0)
    if np.dot(n0, tl[BI[f"finger3-3.{side}"]] - p3) < 0:
        n0 = -n0
    F = frame(p3 - W0, n0)  # columns: fingers, palm normal, and across
    B = np.stack([F[:, 0], -F[:, 2], F[:, 1]], 1)
    return (v - W0) @ B, (hd - W0) @ B, (tl - W0) @ B


def pose_hand(k, curls, spreads, sag=0.0):
    """Pose the left hand: curls per finger (3 joints, degrees), spreads per finger. Returns verts in hand space times k, and the face list."""
    v, hd, tl = hand_rest()
    A = [(np.eye(3), np.zeros(3)) for _ in BONES]
    for fi in range(1, 6):
        M, T = np.eye(3), np.zeros(3)
        for j, bi in enumerate(finger_chain("L", fi)):
            p0 = hd[bi]
            p1 = M @ p0 + T
            d = unit(M @ (tl[bi] - hd[bi]))
            n = np.array([0, 0, 1.0])
            hinge = unit(np.cross(d, n)) if fi > 1 else unit(np.cross(d, (0.25, -0.75, 0.6)))
            R = rot(hinge, curls[fi][j])
            if j == 0:
                R = rot(n, spreads[fi]) @ R
            M = R @ M
            A[bi] = (M, p1 - M @ p0)
            T = A[bi][1]
    Ms, Ts = np.stack([a[0] for a in A]), np.stack([a[1] for a in A])
    wi, wv = DATA["w_idx"], DATA["w_val"]
    pv = np.einsum("nk,nkij,nj->ni", wv, Ms[wi], v) + np.einsum("nk,nki->ni", wv, Ts[wi])
    ids = [i for i, b in enumerate(BONES) if b.endswith(".L") and b.startswith(("wrist", "metacarpal", "finger", "lowerarm02"))]
    sel = np.where(np.isin(wi, ids), wv, 0).sum(1) > 0.5
    f = sub_faces(sel)
    return pv * k, f, hd * k


def to_world(p, W, aim, up=(0, 0, 1)):
    """Hand space to world: fingers along aim, palm toward up. For a left hand palm up, the thumb falls to the east of a south aim."""
    a = unit(aim)
    u = unit(np.asarray(up) - a * np.dot(a, up))
    B0 = frame((1, 0, 0), (0, 0, 1))
    B1 = frame(a, u)
    return p @ (B1 @ B0.T).T + W


def solid(name, parts, voxel, smooth=0, mat=None, coll=None):
    """Weld overlapping closed pieces into one skin."""
    b = Bag()
    for v, f in parts:
        b.add(v, f)
    ob = b.build(name, mat, coll)
    # close the wrist holes so the remesh sees solids
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    mods = [("REMESH", dict(mode="VOXEL", voxel_size=voxel, use_smooth_shade=True))]
    if smooth:
        mods.append(("SMOOTH", dict(factor=0.5, iterations=smooth)))
    return bake(ob, *mods)


def subdiv(v, f, levels, name="tmp"):
    ob = bake(mesh_object(name, v, f), ("SUBSURF", dict(levels=levels)))
    v2, _ = arrays(ob)
    me = ob.data
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", li)
    f2 = li.reshape(-1, 4)
    bpy.data.objects.remove(ob)
    return v2.astype(float), f2


def compact(v, f):
    u = np.unique(f)
    m = -np.ones(len(v), int)
    m[u] = np.arange(len(u))
    return v[u], m[f]


def palm_hand(mat=None, coll=None):
    """The Palm: the hand laid flat at sea level, 70 m long, its top a working quay. As in the approved layout, the thumb is on the east side."""
    k = 2.12
    c = {1: (0, 6, 4), 2: (-3, 2, 3), 3: (-3, 2, 3), 4: (-3, 3, 3), 5: (-2, 4, 4)}
    v, f, hd = pose_hand(k, c, {1: 0, 2: -6, 3: -2, 4: 4, 5: 11})
    v, f = subdiv(*compact(v, f), 3)
    W = np.array(J.KING_ARMS["king2_middle"]["right"][2], float) + [0, 1, -2.2]
    v = to_world(v, W, (0, -1, 0))
    # level it so people can work on it: every slice across the hand is lifted to quay height, then its swells are pressed down
    mainp = v[:, 0] < -36.5
    ys = np.arange(v[:, 1].min(), v[:, 1].max() + 2, 2.0)
    tops = np.array([np.percentile(v[mainp & (np.abs(v[:, 1] - y) < 3), 2], 93) if (mainp & (np.abs(v[:, 1] - y) < 3)).sum() > 20 else np.nan for y in ys])
    ok = ~np.isnan(tops)
    tops = np.interp(ys, ys[ok], tops[ok])
    for _ in range(4):
        tops[1:-1] = (tops[:-2] + 2 * tops[1:-1] + tops[2:]) / 4
    z = v[:, 2] - np.interp(v[:, 1], ys, tops) + J.PALM_TOP_Z
    th = smoothstep(-37, -33, v[:, 0]) * smoothstep(-114, -108, v[:, 1])  # the thumb, laid at the same height
    if (th > 0.9).any():
        z -= th * (np.percentile(z[th > 0.9], 92) - J.PALM_TOP_Z)
    v[:, 2] = z
    ob = mesh_object("king2_palm", v, f, mat, coll)
    _, nrm = arrays(ob)
    top = smoothstep(0.05, 0.5, nrm[:, 2]) * smoothstep(-16, -12, z - J.PALM_TOP_Z)
    v[:, 2] = z * (1 - top) + top * (J.PALM_TOP_Z + 0.16 * np.clip(z - J.PALM_TOP_Z, -5, 5))
    v[:, 2] = np.minimum(v[:, 2], J.PALM_TOP_Z + 0.9)
    # the creases of the hand, cut deep: two across each finger, one at its root, and the long lines of the palm
    hw = to_world(hd, W, (0, -1, 0))
    for fi in range(2, 6):
        for j in range(1, 4):
            q = hw[BI[f"finger{fi}-{j}.L"]]
            dx, dy = v[:, 0] - q[0], v[:, 1] - q[1] + 0.03 * (v[:, 0] - q[0]) ** 2
            for o_ in (0.0, 1.3):
                v[:, 2] -= 0.55 * np.exp(-((dy - o_) / 0.38) ** 2) * (np.abs(dx) < 4.6) * top
    px, py = J.PALM_CENTER
    for (x0, y0), (x1, y1), (x2, y2) in (((-15, 0), (0, 9), (14, 3)), ((-13, 6), (3, 13), (13, 8)), ((12, 7), (0, 14), (-3, 34))):
        t = np.linspace(0, 1, 60)[:, None]
        ln = np.array([px, py]) + (1 - t) ** 2 * [x0, y0] + 2 * t * (1 - t) * np.array([x1, y1]) + t ** 2 * [x2, y2]
        dd = np.min(np.hypot(v[:, None, 0] - ln[None, :, 0], v[:, None, 1] - ln[None, :, 1]), 1)
        v[:, 2] -= 0.45 * np.exp(-(dd / 0.5) ** 2) * top
    ob.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    ob.data.update()
    return wear(ob, 0.2, 6, 3, chips=0.2)



def market_hand(mat=None, coll=None):
    """The market: a cupped hand, a stone bowl 60 m across with terraces stepping down to its floor and the fingers curling up round it."""
    mx, my = J.MARKET_CENTER
    R, F = J.MARKET_RADIUS, J.MARKET_FLOOR_Z
    parts = []
    # the bowl, lathed: heel below the water, rim, terraces, floor; the rim dips at the gate, the ferry steps and the slipway
    prof = [(0.3, -17), (12, -16.5), (20, -13.5), (26, -8.5), (30, -2), (31.6, 3), (31.4, 6.2), (30.2, 7.4), (28.6, 7.4), (28.4, 5.9),
            (26.4, 5.9), (26.2, 4.4), (24.2, 4.4), (24.0, F), (0.3, F)]
    n = 180
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    dip = np.zeros(n)
    for ang, wid in ((J.MARKET_GATE_ANGLE, 9), (J.MARKET_WRIST_ANGLE, 9), (J.FERRY_STEPS_ANGLE, 7)):
        dd = np.abs((np.degrees(a) - ang + 180) % 360 - 180)
        dip = np.maximum(dip, smoothstep(wid + 3, wid, dd))
    g = []
    for r, z in prof:
        zz = np.where(z > F, F + (z - F) * (1 - dip), z)
        wob = 1 + (0.03 * np.sin(3 * a + 1) + 0.02 * np.sin(5 * a)) * (z < 6)
        g.append(np.stack([mx + r * wob * np.cos(a), my + r * wob * np.sin(a), zz], -1))
    b = Bag()
    b.grid(np.array(g), closed_u=True)
    bv, bf = np.concatenate(b.v), np.concatenate(b.f)
    parts.append((bv, bf))
    # the fingers: the king's own, each rooted in the bowl's flank, arching out and up and curling in over the rim
    v, hd, tl = hand_rest()
    ids = {"thumb": 1, "index": 2, "middle": 3, "ring": 4, "little": 5}
    for nm, ang in J.MARKET_FINGERS.items():
        fi = ids[nm]
        k = {1: 2.25, 2: 2.3, 3: 2.25, 4: 2.25, 5: 2.45}[fi]
        ch = finger_chain("L", fi)
        d0 = tl[ch[0]] - hd[ch[0]]
        n0 = np.array([0, 0, 1.0]) if fi > 1 else np.array([0.25, -0.75, 0.6])
        F0 = frame(d0, n0)
        rad = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0])
        F1 = frame(rad * 0.62 + [0, 0, 0.78], -rad * 0.78 + [0, 0, 0.62])
        root = np.array([mx, my, 0]) + rad * (R - 5.0) + [0, 0, -6.0]
        A = [None] * len(BONES)
        M = F1 @ F0.T * k
        T = root - M @ hd[ch[0]]
        base = (M, T)
        for j, bi in enumerate(ch):
            p1 = M @ hd[bi] + T
            d = unit(M @ (tl[bi] - hd[bi]))
            hinge = unit(np.cross(d, -rad * 0.78 + [0, 0, 0.62]))
            M = rot(hinge, (0, 26 if fi > 1 else 14, 26 if fi > 1 else 14)[j]) @ M
            T = p1 - M @ hd[bi]
            A[bi] = (M, T)
        A = [q if q is not None else base for q in A]
        Ms, Ts = np.stack([q[0] for q in A]), np.stack([q[1] for q in A])
        wi, wv = DATA["w_idx"], DATA["w_val"]
        pv = np.einsum("nk,nkij,nj->ni", wv, Ms[wi], v) + np.einsum("nk,nki->ni", wv, Ts[wi])
        sel = np.where(np.isin(wi, ch), wv, 0).sum(1) > 0.35
        parts.append(subdiv(*compact(pv, sub_faces(sel)), 2))
        if fi > 1:  # the knuckle that ties the finger into the bowl
            s, sf = subdiv(np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * 1.0,
                           np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]), 3)
            parts.append((s * [8.5, 8.5, 10] + root + [0, 0, -4.0], sf))
    # the heel of the hand, running back into the wrist
    W = np.array(J.MARKET_WRIST, float)
    E = np.array(J.KING_ARMS["king2_middle"]["left"][1], float)
    s, sf = subdiv(np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float),
                   np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]), 4)
    ax = unit(W - E)
    B = frame(ax, (0, 0, 1))
    parts.append(((s * [24, 13, 17]) @ B.T + W + ax * 2 + [0, 0, -10.0], sf))
    ob = solid("king2_market", parts, 0.42, smooth=4, mat=mat, coll=coll)
    v, nrm = arrays(ob)
    v = v.copy()
    r = np.hypot(v[:, 0] - mx, v[:, 1] - my)
    w = wear(ob, 0.3, 6, 5, chips=0.3)
    vv, _ = arrays(w)
    flat = (r < 24.2) & (np.abs(v[:, 2] - F) < 0.8)  # the floor stays level
    vv = vv.copy()
    vv[flat, 2] = F + 0.05 * fbm(vv[flat] / 2.0, 2, 4)
    w.data.vertices.foreach_set("co", vv.astype(np.float32).ravel())
    w.data.update()
    return w


def build(coll=None, mat=None, levels=3):
    """All three kings, carved, in place. Returns their objects and where the crown towns stand."""
    info = {}
    obs = []
    for s, k in enumerate(J.KINGS):
        P = pose(k)
        f = QUADS
        if k == "king2_middle":  # his hands are built apart
            hw = np.maximum(P["mask"]["handL"], P["mask"]["handR"])
            f = QUADS[hw[QUADS].max(1) < 0.45]
        o = mesh_object(k + "_body", P["v"], f, mat, coll)
        if k == "king2_middle":  # close the wrists
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
            bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4])
            bm.to_mesh(o.data)
            bm.free()
        obs.append(wear(bake(o, ("SUBSURF", dict(levels=levels))), 0.34, 7, s, chips=0.35,
                        spare=lambda q, h=P["hj"]: smoothstep(34, 24, np.linalg.norm(q - h - [0, -4, 8], axis=1))))
        parts, inf = carve(k, P, seed=s + 1)
        for nm, b in parts.items():
            obs.append(wear(b.build(f"{k}_{nm}", mat, coll), {"scales": 0.05, "hair": 0.12}.get(nm, 0.16), 4.5, 10 * s, chips={"scales": 0.0, "hair": 0.0}.get(nm, 0.25)))
        info[k] = dict(inf, arms=P["arms"], c=P["c"])
    obs += [palm_hand(mat, coll), market_hand(mat, coll)]
    return obs, info

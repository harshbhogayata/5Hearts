"""Marudhara's platform cities, from the rulebook: a flat deck on rows of tracked machines, a low stepped skyline of overlapping pale
ceramic shells turned away from the sun, every home level in its own gimbal cradle, tall fins that sweat dew at night with gutters and
striped tanks under them, thin masts leaning back. Rich shells are polished, poor ones scoured and patched with other cities' plates.

Everything is built in the platform's own space: +X is the way it travels, Z up from the sand, metres.
"""
import math

import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import dressed as DR
import homes_make as M
import jaladhi_look as L
import marudhara_homes as MH
import king_kit as K

# ------------------------------------------------------------------ surfaces
def ceramic(name, col, polish, dirt=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    rnd = n("ShaderNodeObjectInfo").outputs["Random"]
    c = n.mix(n.ramp(rnd, (0.0, 0.0), (1.0, 1.0)), col, tuple(x * k for x, k in zip(col, (0.80, 0.76, 0.70))))
    s = n.noise(pos, 0.35, 7, 0.65)
    c = n.mix(n.math("MULTIPLY", n.ramp(s, (0.42, 0.0), (0.66, 1.0)), dirt), c, (0.36, 0.27, 0.18))
    run = n.noise(n("ShaderNodeMapping", {"Vector": pos, "Scale": (0.9, 0.9, 0.05)}).outputs[0], 1.0, 6, 0.6)       # what rust and night water leave, always downward
    c = n.mix(n.math("MULTIPLY", n.ramp(run, (0.50, 0.0), (0.74, 1.0)), 0.25 + 0.55 * dirt), c, (0.17, 0.095, 0.050))
    chip = n.noise(pos, 1.6, 8, 0.7)
    c = n.mix(n.math("MULTIPLY", n.ramp(chip, (0.56, 0.0), (0.62, 1.0)), 0.55 * dirt), c, (0.30, 0.20, 0.125))      # scoured to the clay under the glaze
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": 5.0}, samples=3).outputs["AO"]
    c = n.mix(n.ramp(ao, (0.2, 0.75), (0.8, 0.0)), c, (0.075, 0.060, 0.050))
    t.links.new(c, b.inputs["Base Color"])
    t.links.new(n.math("ADD", 1 - polish, n.math("MULTIPLY", s, 0.25)), b.inputs["Roughness"])
    return m


def metal(name, col, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    c = n.mix(n.ramp(n.noise(pos, 0.25, 7, 0.65), (0.40, 0.0), (0.62, 1.0)), col, (0.20, 0.115, 0.065))
    c = n.mix(n.ramp(n.noise(pos, 1.3, 6), (0.55, 0.0), (0.70, 0.7)), c, (0.42, 0.35, 0.27))
    t.links.new(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 0.55, rough
    return m


def flat(name, col, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.7
    if emit:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), emit
    return m


# ------------------------------------------------------------------ shapes, each returned in parts by surface
class Parts:
    def __init__(self):
        self.b = {}

    def __getitem__(self, k):
        return self.b.setdefault(k, K.Bag())

    def box(self, k, c, s, rot=0.0, taper=1.0, lean=(0, 0)):
        x, y, z = (q / 2 for q in s)
        lo = np.array([[-x, -y], [x, -y], [x, y], [-x, y], [-x, -y]])
        R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
        r = lambda t, dz: np.column_stack([(lo * t) @ R.T + np.array(lean) * (dz / (2 * z) + 0.5), np.full(5, dz)]) + c  # noqa: E731
        a, d = r(1.0, -z), r(taper, z)
        self[k].grid(np.array([np.repeat(a.mean(0)[None], 5, 0) * 0 + a[:4].mean(0), a, a, d, d, np.repeat(d[:4].mean(0)[None], 5, 0)]))

    def shell(self, k, c, s, rot=0.0, open_=0.35, thick=0.05, n=15, m=9):
        """One ceramic shell: a hood, high at the back, sliding down to the front, its lip curling over the shade it makes."""
        L_, W, H = s
        u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(-1, 1, n), indexing="ij")
        w = W / 2 * (0.62 + 0.38 * np.sin(np.pi * np.clip(u * 0.9 + 0.12, 0, 1)))
        x = L_ * (u - 0.5) + 0.10 * L_ * (1 - v * v)
        z = H * (np.sin(np.pi * np.clip(0.16 + 0.60 * u, 0, 1)) ** 0.8) * np.sqrt(np.clip(1 - np.abs(v) ** 2.6, 0, 1)) ** 0.9
        y = w * v
        R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
        for off in (0.0, -thick * H):
            P = np.stack([x, y * (1 + off / W), np.maximum(z + off, -0.02 * H)], -1)
            P[..., :2] = P[..., :2] @ R.T
            self[k].grid(P + c)
        del open_

    def rod(self, k, a, b, r, n=6, r2=None):
        K.tube(self[k], np.array([a, b], float), np.array([r, r if r2 is None else r2]), up=(0.3, 0.2, 1), n=n)

    def ring(self, k, c, R, r, axis="x", a0=0, a1=2 * math.pi, n=28):
        a = np.linspace(a0, a1, n)
        o = 0 * a
        P = {"x": (o, R * np.cos(a), R * np.sin(a)), "y": (R * np.cos(a), o, R * np.sin(a))}[axis]
        K.tube(self[k], np.stack(P, -1) + c, np.full(n, r), up=(0.1, 0.2, 1), n=5)

    def disc(self, k, c, R, axis_y=1.0, n=20):
        a = np.linspace(0, 2 * math.pi, n)
        rim = np.stack([R * np.cos(a), 0 * a, R * np.sin(a)], -1)
        self[k].grid(np.array([rim, rim * 0.80 + [0, 0.10 * R * axis_y, 0], rim * 0.72 + [0, -0.05 * R * axis_y, 0], rim * 0.25 + [0, 0.02 * R * axis_y, 0], rim * 0.2 + [0, 0.18 * R * axis_y, 0], rim * 0]) + c)

    def person(self, at, yaw, r, step=0.0):
        """Someone in layered desert shells: walking legs, three lapped capes flaring to the hem, a deep hood bent into the wind."""
        h = r.uniform(1.55, 1.82)
        at = np.array(at, float)
        f, s = np.array([math.cos(yaw), math.sin(yaw), 0]), np.array([-math.sin(yaw), math.cos(yaw), 0])
        up = np.array([0, 0, 1.0])
        lean = f * 0.13 * h
        for o in (-1, 1):
            foot = at + f * o * step + s * o * 0.10
            knee = at + f * (o * step * 0.35 + 0.05) + s * o * 0.10 + up * 0.27 * h
            K.tube(self["dark"], np.array([foot, knee, at + up * 0.52 * h]), np.array([0.055, 0.075, 0.10]), up=s, flat=1.0, n=7)
            K.tube(self["dark"], np.array([foot - f * 0.08, foot + f * 0.16]), np.array([0.055, 0.045]), up=up, flat=0.7, n=6)
        a = np.linspace(0, 2 * math.pi, 19)
        col = r.choice(["patch", "wall", "shell", "robe"])
        for z0, z1, r0, r1, k in ((0.34, 0.62, 0.27, 0.19, col), (0.52, 0.76, 0.25, 0.17, "shell" if col != "shell" else "patch"), (0.68, 0.86, 0.225, 0.10, col)):
            rows = []
            for t in np.linspace(0, 1, 6):
                q, w = z0 + (z1 - z0) * t, r0 + (r1 - r0) * t ** 0.8
                fold = 1 + 0.10 * (1 - t) * np.sin(a * 5 + z0 * 40)
                rows.append(at + lean * q + up * q * h - f * 0.10 * (1 - t) * (1 - z0) + (np.cos(a) * w * 0.80 * fold)[:, None] * f + (np.sin(a) * w * fold)[:, None] * s)
            self[k].grid(np.array(rows))
        c = at + lean + up * 0.915 * h + f * 0.03
        u, v = np.meshgrid(np.linspace(0, math.pi, 8), np.linspace(0, 2 * math.pi, 13), indexing="ij")
        ball = lambda x, y, z: c + (np.cos(v) * np.sin(u) * x)[..., None] * f + (np.sin(v) * np.sin(u) * y)[..., None] * s + (np.cos(u) * z)[..., None] * up  # noqa: E731
        self[col].grid(ball(0.135, 0.115, 0.145))
        self["dark"].grid(ball(0.09, 0.085, 0.10) + f * 0.062 - up * 0.01)

    def obs(self, name, mats):
        return [(b.build(f"{name}_{k}", mats[k], None)) for k, b in self.b.items() if b.v]


def crawler():
    """One tracked machine: two belts of plates round sprung wheels, a back of lapped old shell, and the leg that holds the deck up."""
    p, r = Parts(), np.random.default_rng(3)
    L_, W, H = 58.0, 15.0, 17.0
    a = np.linspace(0, 2 * math.pi, 401)
    x, z = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.55 * L_ / 2, H / 2 + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.75 * H / 2 * np.where(np.sin(a) > 0, 0.92, 1.0)
    ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])

    def slab(k, c, u, v, w):
        q = [np.array(c) + su * np.asarray(u, float) + sw * np.asarray(w, float) for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        v = np.asarray(v, float)
        mid = np.repeat(np.array(c, float)[None], 5, 0)
        p[k].grid(np.array([mid - v, [e - v for e in q], [e - v for e in q], [e + v for e in q], [e + v for e in q], mid + v]))
    for o in (-1, 1):
        y0 = o * W * 0.62
        n = 64
        for t in np.arange(n) * ln[-1] / n:                                    # the belt: a heavy shoe with a cleat, sixty-four times
            e = 0.5 * ln[-1] / n
            q0, q1 = (np.array([np.interp((t + d) % ln[-1], ln, x), 0, np.interp((t + d) % ln[-1], ln, z)]) for d in (-e, e))
            u, c = (q1 - q0) / 2 * 0.90, (q0 + q1) / 2 + [0, y0, 0]
            w = np.array([u[2], 0, -u[0]]) / max(np.hypot(u[0], u[2]), 1e-6)
            w = w if np.dot(w, c - [0, y0, H / 2]) > 0 else -w
            slab("tread", c, u, (0, W * 0.27 * r.uniform(0.97, 1.02), 0), w * 0.35)
            slab("metal" if r.random() < 0.3 else "tread", c + w * 0.55, u * 0.30, (0, W * 0.25, 0), w * 0.45)
        for i in range(7):
            q = np.array([-L_ * 0.39 + i * L_ * 0.13, y0, 4.9])
            for s in (-1, 1):
                p.disc("metal", q + [0, s * W * 0.255, 0], 3.75, s)
                p.ring("tread", q + [0, s * W * 0.27, 0], 3.3, 0.22, "y")
                for h in range(6):
                    b_ = h * math.pi / 3 + i
                    p.rod("dark", q + [1.5 * math.cos(b_), s * W * 0.262, 1.5 * math.sin(b_)], q + [1.5 * math.cos(b_), s * W * 0.30, 1.5 * math.sin(b_)], 0.24, 6)
            p.rod("metal", q - [0, W * 0.25, 0], q + [0, W * 0.25, 0], 3.7, 18)
            p.rod("metal", q + [0, -o * W * 0.30, 0], q + [4.5, -o * W * 0.30, 6.0], 0.75, 7)                 # the arm it swings on
            p.rod("patch", q + [2.6, -o * W * 0.33, 3.4], q + [1.2, -o * W * 0.33, 9.0], 0.55, 7)
        for i in range(4):
            q = np.array([-L_ * 0.27 + i * L_ * 0.18, y0, H * 0.86])
            p.rod("metal", q - [0, W * 0.24, 0], q + [0, W * 0.24, 0], 1.3, 12)
        for i in range(7):                                                       # guards over the belt, no two from the same city
            p.shell(r.choice(["patch", "wall", "metal", "clay", "shell"]), (-L_ * 0.40 + i * L_ * 0.133, y0, H * 1.00 + r.uniform(-0.2, 0.4)), (11.5, W * 0.72, r.uniform(3.2, 4.4)), 0, n=9, m=6)
    K.tube(p["dark"], np.array([[-L_ * 0.42, 0, H * 0.62], [0, 0, H * 0.66], [L_ * 0.42, 0, H * 0.62]]), np.array([4.0, 5.6, 4.0]), up=(0, 0, 1), n=12)
    for i in range(6):                                                           # its back, armoured like a beetle's
        q = abs(i - 2.5) / 2.5
        p.shell(["shell", "patch", "wall"][i % 3], (L_ * 0.34 - i * L_ * 0.135, 0, H * 0.80), (15, W * 1.05, 9.5 - 3.0 * q), math.pi, n=13, m=8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.rod("metal", (sx * L_ * 0.30, sy * 3.5, H), (sx * L_ * 0.07, sy * 2.0, H * 2.3), 1.15, 9)
        p.rod("patch", (sx * L_ * 0.20, 0, H * 1.1), (sx * L_ * 0.10, 0, H * 1.75), 1.7, 10)
    K.tube(p["metal"], np.array([[0, 0, z_] for z_ in np.linspace(H * 0.9, H * 2.3, 40)]), 3.3 + 0.55 * (np.arange(40) % 8 < 2), n=16)
    for t in np.linspace(0, 1, 14):                                              # rungs up to the deck
        p.rod("metal", (L_ * 0.12, -3.6, H + t * H), (L_ * 0.12, -5.0, H + t * H), 0.10, 4)
    return p


# ------------------------------------------------------------------ a whole city
class City:
    def __init__(self, seed, rich):
        self.r, self.rich = np.random.default_rng(seed), rich
        c = (0.70, 0.655, 0.585) if rich else (0.52, 0.465, 0.385)
        tag = "Rich" if rich else "Poor"
        self.m = dict(shell=ceramic(f"MAR_Shell{tag}", c, 0.62 if rich else 0.18, 0.35 if rich else 0.75), patch=ceramic(f"MAR_Patch{tag}", (0.40, 0.385, 0.36), 0.2, 0.7),
                      wall=ceramic(f"MAR_Wall{tag}", tuple(0.82 * q for q in c), 0.1, 0.6), metal=metal(f"MAR_Metal{tag}", (0.17, 0.155, 0.14)), fin=metal(f"MAR_Fin{tag}", (0.36, 0.37, 0.38), 0.35),
                      dark=flat(f"MAR_Dark{tag}", (0.020, 0.018, 0.017)), tread=metal(f"MAR_Tread{tag}", (0.085, 0.075, 0.066), 0.7), floor=ceramic(f"MAR_Floor{tag}", (0.33, 0.285, 0.23), 0.1, 0.7),
                      deep=flat(f"MAR_Deep{tag}", (0.075, 0.050, 0.034)), clay=ceramic(f"MAR_Clay{tag}", (0.50, 0.325, 0.205), 0.1, 0.5), blade=ceramic(f"MAR_Blade{tag}", (0.60, 0.60, 0.58), 0.45, 0.25),
                      cloth=flat(f"MAR_Cloth{tag}", (0.30, 0.075, 0.045)), robe=flat(f"MAR_Robe{tag}", (0.33, 0.13, 0.075)), stripe=flat(f"MAR_Stripe{tag}", (0.05, 0.16, 0.28)), mirror=ceramic(f"MAR_Mirror{tag}", (0.86, 0.80, 0.70), 0.80, 0.10))
        self.lib, self.kids, self.root = {}, {}, bpy.data.objects.new(f"city_{tag}", None)
        bpy.context.scene.collection.objects.link(self.root)

    def keep(self, name, p, kids=()):
        obs = p.obs(f"{name}_{self.rich}", self.m)
        for o in obs:
            bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None
        self.lib[name] = [o.data for o in obs]
        self.kids[name] = [(k, Matrix.LocRotScale(Vector(at), Euler((tx, ty, yaw)), Vector((q,) * 3))) for k, at, yaw, tx, ty, q in kids]

    def put(self, name, at, yaw=0.0, s=1.0, tilt=0.0):
        for me in self.lib[name]:
            o = bpy.data.objects.new(name, me)
            o.location, o.rotation_euler, o.scale = at, (tilt, 0, yaw), (s,) * 3
            o.parent = self.root
            bpy.context.scene.collection.objects.link(o)
        if self.kids[name]:
            A = Matrix.LocRotScale(Vector(at), Euler((tilt, 0, yaw)), Vector((s,) * 3))
            for k, B in self.kids[name]:
                self.stand(k, A @ B)

    def stand(self, kind, mat):
        """One home, or one person, on its own: the same full-size mesh the street pictures use."""
        o = bpy.data.objects.new(kind, SHELLS[kind][int(self.r.integers(len(SHELLS[kind])))])
        l_, q, k = mat.decompose()
        o.location, o.rotation_euler, o.scale = l_, q.to_euler(), k
        o.parent = self.root
        bpy.context.scene.collection.objects.link(o)


# ------------------------------------------------------------------ what people live in: the shell homes of marudhara_homes.py
SHELLS = {}                                        # kind -> meshes
PLAIN = ["lapped", "beetle", "limpets", "wound", "bud", "fan", "lapped", "beetle"]
WIDE = ["lapped", "limpets", "beetle", "fan"]


def shells(seeds=3):
    """Every home the two cities are built from, made once, and the people who live there."""
    if SHELLS:
        return
    mats = M.surfaces("MAR")
    for rank in ("", "poor_", "court_"):
        for k in ("lapped", "bud", "beetle", "wound", "tower", "limpets", "fan"):
            SHELLS[rank + k] = [_mesh(MH.KINDS[rank + k](40 + 7 * i + len(rank)), mats) for i in range(seeds)]
    SHELLS["mended"] = [_mesh(MH.KINDS["mended"](60 + i), mats) for i in range(4)]
    here = os.path.dirname(os.path.abspath(__file__))
    cast = DR.crowd("marudhara", os.path.join(here, "..", "..", "..", "Renders", "blender", "world", "marudhara", "folk.blend"), mats)
    for n, me in cast.items():
        i = int(n.split("_")[1])
        SHELLS.setdefault("folk_still" if DR.CAST["marudhara"][i][0] in ("stand", "talk", "shade", "crouch") else "folk_walk", []).append(me)


def _mesh(made, mats):
    ob = (made[0] if isinstance(made, tuple) else made).build("shell_home", mats)
    me = ob.data
    me.use_fake_user = True
    bpy.data.objects.remove(ob)
    return me


def home_kind(r, rank, wide=False):
    """trade: working homes of every sort. court: polished. poor: scoured, and a good part of them mended with scrap."""
    if rank == "poor":
        return "mended" if r.random() < 0.34 else "poor_" + r.choice(WIDE if wide else PLAIN)
    k = r.choice(WIDE if wide else PLAIN)
    q = r.random()
    return ("court_" if q < (0.75 if rank == "court" else 0.07) else "poor_" if q > (1.0 if rank == "court" else 0.86) else "") + k


def tray(p, k, at, rx, ry, r, h=0.35):
    """The landing a home stands on: a shallow dish of shell or old plate, not quite level."""
    a = np.linspace(0, 2 * math.pi, 15)
    wob = 1 + 0.07 * np.sin(3 * a + r.uniform(0, 6))
    tilt = r.normal(0, 0.03, 2)
    ring = lambda q, z: np.column_stack([at[0] + rx * q * wob * np.cos(a), at[1] + ry * q * wob * np.sin(a), at[2] + z + tilt[0] * rx * q * np.cos(a) + tilt[1] * ry * q * np.sin(a)])  # noqa: E731
    p[k].grid(np.array([ring(0.02, 0), ring(0.94, 0), ring(1.0, 0.10), ring(1.0, -0.04), ring(0.72, -h), ring(0.02, -h - 0.25)]))


def awning(p, k, a, b, out, drop, sag):
    """Cloth stretched from a wall to two poles, with its own weight in it."""
    u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 5), indexing="ij")
    P = np.asarray(a, float) + (np.asarray(b, float) - a) * u[..., None] + np.asarray(out, float) * v[..., None]
    P[..., 2] -= drop * v + sag * np.sin(np.pi * u) * (0.4 + 0.6 * np.sin(np.pi * v)) + 0.10 * np.sin(9 * u) * v
    p[k].grid(P)


BW, FH, DP = 6.3, 4.7, 16.0                       # one home's share of a street: width, storey, and how deep a row is


def reef(r, bays, floors, ragged=1.0, rank="trade"):
    """A street's worth of homes grown over each other like shells on a rock: a dark core of old frame and storerooms, a landing for
    every home, and the homes themselves turned, tipped and set at heights of their own. Nothing in it lines up."""
    p, kids = Parts(), []
    poor, n = rank == "poor", 0
    W, D = bays * BW, DP
    hill = 0.72 + 0.45 * np.sin(np.pi * (np.arange(bays) + r.uniform(0.2, 1.2)) / (bays + 0.4))
    tops = np.clip(np.round(floors * hill + np.cumsum(r.choice([-1, 0, 0, 1], bays)) * ragged), 1, floors + 4).astype(int)
    a = np.linspace(0, 2 * math.pi, 13)
    lip = ["patch", "metal", "clay"] if poor else ["wall", "clay", "metal", "patch"]
    for i in range(bays):
        x, f = (i - (bays - 1) / 2) * BW, tops[i]
        FC, rise = r.uniform(3.9, 5.7), r.uniform(0, 3.0)                         # each column has its own storey and its own start
        f = max(1, int(round(f * FH / FC)))
        H = f * FC + rise
        tops[i] = int(H / FH)
        ox, oy = r.normal(0, 0.5), r.normal(0, 0.6)
        ring = lambda q, z: np.column_stack([x + ox + BW * 0.62 * q * np.cos(a), oy + (D / 2 - 4.1) * q * np.sin(a), 0 * a + z])  # noqa: E731
        skin = r.choice(["deep", "deep", "clay", "wall", "patch"])
        rows, lv = [], np.arange(0, H, r.uniform(1.3, 1.9))                       # old plate laid course over course, bulging, never a flat wall
        for z, z1 in zip(lv, [*lv[1:], H]):
            k = (1.0 - 0.20 * (z / max(H, 1)) ** 2) * (1 + 0.07 * math.sin(z * 1.7 + i) + r.normal(0, 0.03))
            rows += [ring(k * 1.05, z - 0.12), ring(k * 1.05 + 0.02, z), ring(k * 0.95, z1)]
        p[skin].grid(np.array(rows + [ring(0.5, H), ring(0.02, H)]))
        for s_ in (-1, 1):
            full = -1
            for k in range(f + 1):
                if k == full:                                                      # a big family's shell reaches up into this storey
                    continue
                z = k * FC + (rise if k else 0) + (r.normal(0, 0.35) if k else 0)
                big = k + 1 < f and r.random() < 0.17
                full = k + 1 if big else full
                if k == f and (s_ == 1 or r.random() < 0.25):                     # the roof takes one home, not two
                    continue
                q = r.random()
                y = s_ * (D / 2 - 2.8 - 0.50 * k * min(1, 6 / max(f, 1)) + r.normal(0, 0.6)) if k < f else r.normal(0, 1.2)
                hx = x + r.normal(0, 0.65)
                if k:
                    tray(p, r.choice(lip), (hx + r.normal(0, 0.4), y + s_ * (1.0 if k < f else 0), z), r.uniform(2.3, 3.5) * (1.3 if big else 1), r.uniform(2.2, 3.1) * (1.25 if big else 1), r, 0.16)
                    if k < f:
                        for o in (-1, 1):
                            p.rod("metal", (hx + o * r.uniform(1.6, 2.8), y + s_ * 2.4, z - 0.2), (hx + o * r.uniform(0.4, 2.0), s_ * (D / 2 - 4.8), z - r.uniform(2.2, 3.6)), 0.13, 5)
                        if r.random() < 0.5:                                       # a post that was put in crooked and stayed
                            p.rod("metal", (hx + r.uniform(-3.2, 3.2), y + s_ * r.uniform(2.6, 3.4), z), (hx + r.uniform(-3.2, 3.2), y + s_ * r.uniform(2.6, 3.8), z - FC), 0.11, 5)
                if q < (0.10 if poor else 0.05):                                  # a gap, with washing or a shelter in it
                    if r.random() < 0.7:
                        awning(p, r.choice(["cloth", "robe", "stripe"]), (hx - 2.4, y - s_ * 1.0, z + 2.9), (hx + 2.4, y - s_ * 1.0, z + r.uniform(2.5, 3.2)), (0, s_ * 3.0, 0), 0.7, 0.35)
                    continue
                face = (0.0 if s_ < 0 else math.pi) + r.normal(0, 0.28) if k < f else r.uniform(0, 2 * math.pi)
                kind = "tower" if k == f and r.random() < 0.22 else None
                kind = ({"poor": "poor_", "court": "court_"}.get(rank, "") + "tower") if kind else home_kind(r, rank, wide=r.random() < 0.5)
                kids.append((kind, (hx, y, z), face, r.normal(0, 0.055 if poor else 0.02), r.normal(0, 0.06 if poor else 0.02), r.uniform(1.4, 1.7) if big else r.uniform(0.84, 1.2)))
                n += 1
                if r.random() < 0.30:
                    kids.append(("folk_still", (hx + r.uniform(-2.4, 2.4), y + s_ * r.uniform(2.9, 3.6), z + 0.02), r.uniform(0, 6.28), 0, 0, 1.0))
                if r.random() < (0.30 if poor else 0.16):
                    c = r.choice(["cloth", "robe", "patch"] if poor else ["cloth", "stripe", "robe"])
                    e = hx + r.choice([-1, 1]) * r.uniform(1.0, 2.6)
                    awning(p, c, (e - 1.6, y + s_ * 1.9, z + r.uniform(2.7, 3.3)), (e + 1.6, y + s_ * 1.9, z + r.uniform(2.7, 3.3)), (0, s_ * 2.3, 0), 0.8, 0.3)
            for e in ((-1,) if i == 0 else (1,) if i == bays - 1 else ()):          # the ends of the row are lived on too
                for k in range(1 if s_ > 0 else 0, f, 1):
                    if (k + (s_ > 0)) % 2 and bays > 2 and r.random() < 0.5 or r.random() < 0.12:
                        continue
                    z, big = k * FC + (rise if k else 0) + r.normal(0, 0.4) + (FC * 0.45 if s_ > 0 else 0), r.random() < 0.10
                    q = (x + e * (BW * 0.62 + r.uniform(-0.4, 0.5)), oy + s_ * r.uniform(0.6, 2.6), z)
                    if k:
                        tray(p, r.choice(lip), (q[0] + e * 0.9, q[1], z), r.uniform(2.3, 3.0), r.uniform(2.6, 3.6), r, 0.16)
                        p.rod("metal", (q[0] + e * 2.0, q[1] + r.normal(0, 0.8), z - 0.2), (x + e * 1.8, q[1], z - r.uniform(2.2, 3.6)), 0.13, 5)
                    kids.append((home_kind(r, rank, r.random() < 0.5), q, e * math.pi / 2 + r.normal(0, 0.3), r.normal(0, 0.03), r.normal(0, 0.03), r.uniform(1.3, 1.5) if big else r.uniform(0.84, 1.15)))
                    n += 1
            if i and r.random() < 0.6:                                             # lines strung between neighbours
                z = r.uniform(0.4, max(0.5, min(tops[i], tops[i - 1]) - 0.3)) * FH + 2.6
                q0, q1 = np.array([x - BW * 1.1, s_ * (D / 2 + 0.7), z]), np.array([x + BW * 0.3, s_ * (D / 2 + 0.7), z + r.normal(0, 0.8)])
                for t in np.linspace(0.12, 0.88, int(r.integers(3, 8))):
                    c = q0 + (q1 - q0) * t - [0, 0, 0.5 * math.sin(math.pi * t)]
                    awning(p, r.choice(["cloth", "robe", "stripe", "wall"]), c + [-0.4, 0, 0], c + [0.4, 0, 0], (0, 0.12, 0), r.uniform(0.7, 1.4), 0.03)
        if not poor and r.random() < 0.10:                                        # night-water fins
            for q in (-1.4, 0, 1.4):
                p.box("blade", (x + q, r.uniform(-1, 1), H + 3.4), (0.14, 4.6, r.uniform(5, 7.5)), taper=0.6)
        if r.random() < 0.10:
            p.rod("metal", (x, 2, H), (x - 1.5, 2, H + r.uniform(6, 14)), 0.12, 4)
    return p, kids, n


def jag(r, x0, x1, half, amp=9.0, bow=0.0, stern=0.0):
    """The outline of a deck that was added to for centuries: straight runs, sudden steps, cut corners."""
    X, W = [x0, x0 + 26], [half * 0.72, half * 0.96]
    x = x0 + 26
    while x < x1 - 70:
        w = half + r.uniform(-amp, amp)
        ln = r.uniform(34, 90)
        X += [x + 1.0, min(x + ln, x1 - 30)]
        W += [w, w]
        x += ln
    X, W = np.array(X + [x1 - 26, x1]), np.array(W + [half * 0.96, half * 0.72])
    t = (X - x0) / (x1 - x0)
    return X, W * (1 - bow * t ** 2.2) * (1 - stern * (1 - t) ** 2.2)


def hull(p, X, W, z0, z1, k0, k1, wall="metal", top="floor"):
    """One storey of deck: a leaning wall, a floor, a rim with the night-water gutter under it."""
    ring = lambda k, z: np.concatenate([np.column_stack([X, W * k, 0 * X + z]), np.column_stack([X[::-1], -W[::-1] * k, 0 * X + z]), [[X[0], W[0] * k, z]]])  # noqa: E731
    hi = ring(k1, z1)
    p[wall].grid(np.array([ring(k0, z0), hi]))
    p[top].grid(np.array([hi, hi * [1, 0, 1]]))
    if k0 < 1:
        p["dark"].grid(np.array([ring(k0, z0), ring(k0, z0) * [1, 0, 1]]))
    p["metal"].grid(np.array([ring(k1, z) + np.sign(ring(1, z)) * [0, o_, 0] for z, o_ in ((z1 - 2.2, 0), (z1 - 2.2, 1.1), (z1 - 1.0, 1.1), (z1 - 1.0, 0))]))
    r = np.random.default_rng(int(abs(X[0]) + 7 * z1))                       # the rail: a lip of shell at a time, some bent, some gone
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(hi, axis=0), axis=1))])
    t = 0.0
    while t < L_[-1] - 2:
        ln = r.uniform(4.5, 9.0)
        q = np.array([[np.interp(np.clip(t + e * ln, 0, L_[-1]), L_, hi[:, i]) for i in range(3)] for e in np.linspace(-0.03, 1.03, 6)])
        n_ = np.cross(q[-1] - q[0], (0, 0, 1.0))
        n_ = n_ / max(np.linalg.norm(n_), 1e-6)
        n_ = n_ if n_ @ (q[2] * [0.02, 1, 0]) > 0 else -n_
        if r.random() > 0.07:
            top_, out_ = r.uniform(0.9, 1.7), r.uniform(0.6, 1.5)
            arc = np.sin(np.pi * np.linspace(0.06, 0.94, 6))[:, None]
            P = [q + n_ * o_ + np.array([0, 0, 1.0]) * (z_ if j < 3 else z_ * (0.62 + 0.38 * arc)) for j, (o_, z_) in enumerate(((0, -1.1), (out_, -0.7), (out_ * 1.25, 0.1), (out_ * 1.1, top_), (out_ * 0.8, top_ * 0.96), (out_ * 0.7, 0.0)))]
            p[r.choice(["shell", "wall", "shell", "patch", "clay"], p=[0.4, 0.25, 0.15, 0.15, 0.05])].grid(np.array(P))
        t += ln


def along(X, W, step):
    """Places along the straight runs of an outline: (x, half width)."""
    for x in np.arange(X[0] + step, X[-1] - step * 0.5, step):
        a, b = np.interp([x - step * 0.45, x + step * 0.45], X, W)
        if abs(a - b) < 7:
            yield x, min(a, b)


def galleries(p, r, X, W, z, h, storeys, step, lean=0.0, c=None, rank="trade"):
    """Street walls: deep shaded bays between piers, storey on storey, hoods and cloth over some of them."""
    for s in (-1, 1):
        for f in range(storeys):
            z0 = z + f * h
            P, Q = np.column_stack([X, s * (W - 3.2 + lean * f), 0 * X + z0]), np.column_stack([X, s * (W + lean * f), 0 * X + z0])
            p["deep"].grid(np.array([P, P + [0, 0, h]]))
            Q = Q - [0, s * 1.3, 0]
            p["deep"].grid(np.array([P + [0, 0, h - 0.5], Q + [0, 0, h - 0.5], Q + [0, 0, h], P + [0, 0, h]]))
        for i, (x, w) in enumerate(along(X, W, step)):
            for f in range(storeys):
                z0, y = z + f * h + (r.uniform(-1.4, 1.4) if f else r.uniform(0, 0.5)), s * (w + lean * f)
                j0, j1, out = r.normal(0, 0.7), r.normal(0, 0.7), r.uniform(-0.2, 1.3)                    # ribs, not posts: bowed out over the street, each its own
                if r.random() < 0.88:
                    K.tube(p[r.choice(["wall", "metal", "patch"], p=[0.6, 0.25, 0.15])], np.array([(x + j0, y - s * 1.6, z0), (x + j0 * 0.7, y + s * (out - 0.6), z0 + h * 0.28), (x + j1 * 0.5, y + s * out, z0 + h * 0.6), (x + j1, y - s * 1.2, z0 + h)]), np.array([0.7, 0.5, 0.42, 0.6]) * (1.6 if i % 6 == 0 else 1.0) * r.uniform(0.7, 1.2), n=6)
                tray(p, r.choice(["wall", "clay", "patch", "metal"]), (x + step / 2, y - s * 0.6, z0 + r.uniform(-0.25, 0.05)), step * r.uniform(0.40, 0.56), r.uniform(1.8, 3.6), r, 0.3)
                if r.random() < 0.05:                                               # a family's long cloth, let down over the storeys below
                    awning(p, r.choice(["cloth", "robe", "stripe"]), (x + 1.2, y + s * 1.4, z0 + h * 0.9), (x + 1.2 + r.uniform(2, 4.4), y + s * 1.4, z0 + h * 0.9), (0, s * 0.8, 0), r.uniform(6, 15), 0.3)
                if r.random() < 0.10:
                    p.shell(r.choice(["shell", "patch"]), (x + step / 2, y + s * 0.2, z0 + h * 0.62), (r.uniform(4, 6.5), step * r.uniform(1.0, 1.5), h * 0.45), s * math.pi / 2 + math.pi, n=9, m=6)
                for g in range(2 if h > 7 else 1):                                  # tall bays were floored in and let twice
                    if r.random() < (0.12 if g == 0 else 0.40):
                        if r.random() < 0.6:
                            awning(p, r.choice(["cloth", "robe", "stripe"]), (x + step * 0.15, y - s * 0.3, z0 + h * 0.8), (x + step * 0.85, y - s * 0.3, z0 + h * 0.8), (0, s * 2.4, 0), 1.2, 0.4)
                        continue
                    q = (x + step / 2 + r.normal(0, 0.3), y - s * (0.9 + r.uniform(-0.5, 0.5)), z0 + 0.1 + g * 4.5)
                    if g:
                        tray(p, r.choice(["wall", "clay", "metal"]), (q[0], q[1] + s * 0.4, q[2]), step * 0.45, 3.4, r)
                    A = Matrix.LocRotScale(Vector(q), Euler((r.normal(0, 0.02), 0, (0.0 if s < 0 else math.pi) + r.normal(0, 0.15))), Vector((min(1.0, step / 8.0) * r.uniform(0.9, 1.05),) * 3))
                    c.stand(home_kind(r, rank, True), A)
                    c.homes += 1

    for e, d in ((0, -1), (-1, 1)):                                             # the bow and stern faces, the same streets turned the corner
        xe, w0 = X[e], W[e]
        x1, w1 = X[1 if e == 0 else -2], W[1 if e == 0 else -2]
        m = max(4, int(2 * w1 / step))
        ys = np.linspace(-w1, w1, m + 1)
        xs = lambda y: xe + (x1 - xe) * np.clip((np.abs(y) - w0) / max(w1 - w0, 0.1), 0, 1)  # noqa: E731
        for f in range(storeys):
            z0 = z + f * h
            q = np.column_stack([xs(ys) - d * 3.2, ys, 0 * ys + z0])
            o = np.column_stack([xs(ys), ys, 0 * ys + z0 + h - 0.9])
            p["deep"].grid(np.array([q, q + [0, 0, h]]))
            p["wall"].grid(np.array([q + [0, 0, h - 0.9], o, o + [0, 0, 0.9], q + [0, 0, h]]))
            for i, y in enumerate(ys[:-1]):
                yc = (y + ys[i + 1]) / 2
                xe_, j = float(xs(y)), r.normal(0, 0.6)
                K.tube(p["wall"], np.array([(xe_ - d * 1.6, y + j, z0), (xe_ + d * 0.6, y, z0 + h * 0.5), (xe_ - d * 1.2, y - j, z0 + h)]), np.array([0.7, 0.45, 0.6]) * (1.5 if i % 5 == 0 else 1), n=6)
                for g in range(2 if h > 7 else 1):
                    if r.random() < (0.9 if g == 0 else 0.7):
                        q = (float(xs(yc)) - d * 0.9, yc + r.normal(0, 0.3), z0 + 0.1 + g * 4.5 + r.uniform(-0.3, 0.3))
                        tray(p, r.choice(["wall", "clay", "metal"]), (q[0] + d * 0.6, q[1], q[2]), 3.0, step * r.uniform(0.42, 0.56), r)
                        c.stand(home_kind(r, rank, True), Matrix.LocRotScale(Vector(q), Euler((0, 0, d * math.pi / 2 + r.normal(0, 0.2))), Vector((min(1.1, step / 7.4) * r.uniform(0.92, 1.12),) * 3)))
                        c.homes += 1


def blades(p, r, x, y, z, n, h, w):
    """Night-water sails: a flight of tall fins swept aft, skinned in polished scales that go cold after dark and run with dew into the
    trough below. Old cloth hangs on their shaded side."""
    for i in range(n):
        hh = h * (1 - 0.07 * abs(i - n * 0.35)) * r.uniform(0.94, 1.04)
        x0, y0, C = x + (i - (n - 1) / 2) * w * 0.62, y + (i % 2 - 0.5) * w * 0.35 + r.normal(0, 0.4), w * r.uniform(1.25, 1.5)

        def at(t, v, out=0.0, C=C, hh=hh, x0=x0, y0=y0):
            """t up the fin, v from its leading edge back."""
            c = C * (1 - np.clip(t, 0, 1)) ** 0.62 + 0.25
            return np.stack([x0 + C * 0.45 - 0.34 * hh * t ** 1.7 - c * v, y0 + 0.16 * C * np.sin(np.pi * np.clip(v, 0, 1)) * (1 - t) + 0.05 * hh * t ** 2 + out, z + 3 + hh * t], -1)
        t, v = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 1, 7), indexing="ij")
        p["cloth" if i % 3 else "robe"].grid(at(t, v, -0.25))
        rows = max(7, int(hh / 5.5))
        u, q = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 5), indexing="ij")
        for a in range(rows):
            cols = max(1, int(round(C * (1 - a / rows) ** 0.62 / 3.2)))
            for b_ in range(-(a % 2), cols):
                if r.random() < 0.03:
                    continue
                hw = np.sqrt(np.clip(1 - np.clip((q - 0.4) / 0.6, 0, 1) ** 2.3 * 0.95, 0, 1)) * 0.56 / cols
                vv = np.clip((b_ + 0.5 + 0.5 * (a % 2)) / cols + hw * u, 0, 1)
                p["mirror" if r.random() < 0.55 else "blade" if r.random() < 0.7 else "shell"].grid(at(np.clip((a + 1.1 - 1.5 * q) / rows, 0, 1), vv, 0.15 + 0.45 * q + 0.12 * (1 - u * u)))
        t = np.linspace(0, 1, 16)
        K.tube(p["metal"], at(t, 0 * t), 0.55 * (1 - 0.75 * t) + 0.1, up=(0, 1, 0), n=7)
        for a in np.linspace(0.08, 0.86, 7):
            v = np.linspace(0, 1, 6)
            K.tube(p["metal"], at(a + 0 * v, v, -0.45), 0.20 + 0 * v, up=(0, 0, 1), n=5)
        for a in (0.45, 0.8):
            p.rod("metal", at(np.array(a), np.array(0.5), -0.4), (x0 + C * 0.3, y0 - w * 0.9, z + 1), 0.09, 4)
    p.shell("metal", (x, y, z), (n * w * 0.70 + w, w * 1.9, 4.5), 0, n=13, m=9)


def palace(p, r, x, z, c, R=86.0, H=205.0):
    """Rani Kesar's court: one vast spiral shell standing on its broad end and leaning back from the sun, built up plate over plate for
    three hundred years. Six turns; under the lip of every turn runs an open gallery, and her household lives along it."""
    turns, b, lean = 6.2, 0.245, np.array([-0.16, 0.05])
    rad = lambda t: R * np.exp(-b * t / (2 * math.pi) * 1.55)                       # noqa: E731
    up = lambda t: H * (1 - np.exp(-0.30 * t / (2 * math.pi))) / (1 - math.exp(-0.30 * turns))  # noqa: E731

    def at(t, v, out=0.0):
        """t: how far round, v: 0 at a turn's top seam to 1 at the lip that hangs over the gallery below."""
        q = rad(t)
        top, low = up(t), np.where(t > 2 * math.pi, up(np.maximum(t - 2 * math.pi, 0)), up(t) - 26.0)
        low = low + (top - low) * 0.30                                              # the open part under the lip
        zz = top + (low - top) * v
        w = q * (0.80 + 0.30 * np.sin(np.pi * np.clip(0.08 + 0.62 * v, 0, 1)) ** 0.8) + out
        return np.stack([x + w * np.cos(t) + lean[0] * zz, 0.86 * w * np.sin(t) + lean[1] * zz, z + 27 + zz], -1)

    T1 = 2 * math.pi * turns
    p["deep"].grid(at(np.linspace(0, T1, 420)[:, None] * np.ones(12), np.linspace(0, 1.42, 12)[None] * np.ones((420, 1)), -5.5))
    t = 0.0
    while t < T1 - 0.05:
        q = float(rad(t))
        dt = 13.0 / q
        for row, (v0, v1) in enumerate(((-0.02, 0.36), (0.30, 0.70), (0.64, 1.0))):    # three plates down each turn, every one lapping the next
            u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 8), indexing="ij")
            g = r.uniform(0.3, 1.0)
            P = at(np.minimum(t + dt * (u * 1.10 + 0.5 * (row % 2) - 0.05), T1), v0 + (v1 - v0) * v * (1 + 0.04 * np.sin(np.pi * u)), 0.6 + (1.7 + 0.9 * g) * v ** 1.6 + 0.8 * u - 0.5 * row)
            k = "mirror" if r.random() < 0.80 else "shell"
            p[k].grid(P)
            p[k].grid(np.array([P[:, -1], at(np.minimum(t + dt * (u[:, 0] * 1.10 + 0.5 * (row % 2) - 0.05), T1), v1, 0.2)]))
        if q > 24:
            a, e = at(np.array(t), 1.0, 0.8), at(np.array(t), 1.36, -1.0)                # ribs hold the lip up, a floor runs behind them
            p.rod("shell", a, e, 0.7, 6, 1.0)
            f0, f1 = (at(np.linspace(t, t + dt, 4), 1.40, o) for o in (-6.0, 2.6))
            p["wall"].grid(np.array([f0, f1, f1 - [0, 0, 1.0]]))
            m = at(np.array(t + dt * 0.5), 1.40, -1.2)
            if r.random() < 0.85:
                c.stand(home_kind(r, "court", True), Matrix.LocRotScale(Vector(m + [0, 0, 0.1]), Euler((0, 0, t + dt * 0.5 + math.pi / 2 + r.normal(0, 0.1))), Vector((1, 1, 1))))
                c.homes += 1
        t += dt
    q = at(np.array(T1), 0.2, 0)
    p.rod("mirror", q - [0, 0, 6], q + [-9, 2, 34], 5.0, 14, 0.5)
    a = np.linspace(0, 2 * math.pi, 73)                                                # the foot it stands on: a hill of broad steps, worn round
    for k, (o, h) in enumerate(((78, -52), (66, -40), (55, -28), (45, -16), (35, -4), (26, 8), (17, 18), (8, 28))):
        g = lambda w, zz: np.column_stack([x + lean[0] * zz + (R * 1.08 + w) * np.cos(a), 0.86 * (R * 1.08 + w) * np.sin(a), 0 * a + z + zz])  # noqa: E731
        p["wall"].grid(np.array([g(o + 2, h - (30 if k == 0 else 13)), g(o + 1.2, h - 1.2), g(o, h), g(-R * 1.079, h)]))
        for w, deep in (((o - 4.5, 0.9),) if k < 7 else ((o - 4.5, 0.9), (o - 16, 0.75), (o - 29, 0.6), (o - 43, 0.5))):       # the households that serve the court, packed on every step
            for b in np.arange(0, 2 * math.pi, 6.6 / (R * 1.08 + w)):
                if r.random() < deep:
                    big = r.uniform(1.5, 2.3) if r.random() < 0.16 else r.uniform(0.9, 1.3)
                    e = b + r.normal(0, 0.012)
                    q_ = (x + lean[0] * h + (R * 1.08 + w + r.normal(0, 0.8)) * math.cos(e), 0.86 * (R * 1.08 + w + r.normal(0, 0.8)) * math.sin(e), z + h)
                    c.stand("court_tower" if r.random() < 0.12 else home_kind(r, "court"), Matrix.LocRotScale(Vector(q_), Euler((0, 0, e + math.pi / 2 + r.normal(0, 0.25))), Vector((big,) * 3)))
                    c.homes += 1


def crane(p, r, x, y, z, s, h):
    a = np.array([x, y, z])
    for o in (-1.4, 1.4):
        p.rod("metal", a + [o, 0, 0], a + [o, 0, h], 0.35, 4)
    for q in np.arange(0, h - 4, 4):
        p.rod("metal", a + [-1.4, 0, q], a + [1.4, 0, q + 4], 0.18, 3)
    p.rod("metal", a + [0, -s * h * 0.3, h], a + [0, s * h * 0.75, h * 1.06], 0.5, 4)
    p.rod("metal", a + [0, s * h * 0.62, h * 1.05], a + [0, s * h * 0.62, h * 0.35], 0.1, 3)
    p.box("patch", a + [0, s * h * 0.62, h * 0.33], (4, 3, 2.6))


def crowd(r, n=26):
    """People and their carts at a rail, small enough to be only specks from outside."""
    p, kids = Parts(), []
    for _ in range(n):
        kids.append(("folk_walk" if r.random() < 0.5 else "folk_still", (r.uniform(-24, 24), r.uniform(-3.5, 3.5), 0), r.choice([math.pi / 2, -math.pi / 2]) + r.normal(0, 0.6), 0, 0, r.uniform(0.96, 1.03)))
    for _ in range(3):
        x, y = r.uniform(-22, 22), r.uniform(-2, 2)
        p.shell("patch", (x, y, 0.35), (2.6, 1.5, 0.9), r.uniform(0, 6))
        for o in (-1.3, 1.3):
            p.rod("metal", (x + o, y + 0.9, 0), (x + o, y + 0.9, 2.3), 0.05, 5)
        awning(p, r.choice(["cloth", "robe", "stripe"]), (x - 1.5, y - 1.2, 2.5), (x + 1.5, y - 1.2, 2.4), (0, 2.2, 0), 0.25, 0.2)
    return p, kids


class Fleet(City):
    """A platform city put together from linked decks."""

    def stock(self, kinds, ranks):
        self.kinds, self.ranks, self.rank = [], ranks, ranks[0]
        for i, (b, f, g) in enumerate(kinds):
            for rank in self.ranks:
                q, kids, n = reef(self.r, b, f, g, rank)
                self.keep(f"reef{i}{rank}", q, kids)
            self.kinds.append((b * BW, f, n))
        for i in range(4):
            self.keep(f"crowd{i}", *crowd(self.r))
        self.homes = 0

    def rackat(self, x, y, z, ln, want, yaw=0.0, tilt=0.0):
        r = self.r
        k = min(range(len(self.kinds)), key=lambda j: abs(self.kinds[j][1] - want) + 0.12 * abs(self.kinds[j][0] - ln) + r.uniform(0, 1.4))
        self.put(f"reef{k}{self.rank}", (x, y + r.normal(0, 0.8), z), yaw + r.normal(0, 0.05) + (math.pi if r.random() < 0.5 else 0), 1.0, tilt)
        self.homes += self.kinds[k][2]
        return self.kinds[k][0]

    def terrace(self, p, Xo, Wo, z, inner, want, squares=0.05, tilt=0.0, edge=14.0, avenue=0.0):
        """Rows of homes with streets between, from the rail inward to the next street wall; then every space left over is lived in too,
        first by short rows set at any angle, then by single homes, until only lanes are left. An avenue down the middle can be kept open."""
        r, c = self.r, 1.5
        gx, gy = np.arange(Xo[0], Xo[-1], c), np.arange(-Wo.max(), Wo.max(), c)
        wo_, wi_ = np.interp(gx, Xo, Wo), np.array([inner(q) for q in gx])
        A = np.abs(gy)[None]
        full = (A > wo_[:, None] - 6) | (A < np.where(wi_ > 0, wi_ + 4.0, avenue)[:, None]) | (gx < Xo[0] + 6)[:, None] | (gx > Xo[-1] - 6)[:, None]

        def spots(x, y, hl, hd, yaw):
            u, v = np.meshgrid(np.arange(-hl, hl + c * 0.9, c * 0.9), np.arange(-hd, hd + c * 0.9, c * 0.9))
            i = np.round((x + u * math.cos(yaw) - v * math.sin(yaw) - gx[0]) / c).astype(int)
            j = np.round((y + u * math.sin(yaw) + v * math.cos(yaw) - gy[0]) / c).astype(int)
            return i.ravel(), j.ravel()

        def take(x, y, hl, hd, yaw):
            i, j = spots(x, y, hl, hd, yaw)
            ok = (i >= 0) & (i < len(gx)) & (j >= 0) & (j < len(gy))
            full[i[ok], j[ok]] = True

        def free(x, y, hl, hd, yaw):
            i, j = spots(x, y, hl, hd, yaw)
            return i.min() >= 0 and i.max() < len(gx) and j.min() >= 0 and j.max() < len(gy) and not full[i, j].any()
        for s in (-1, 1):
            y0 = edge
            for row in range(20):
                x = Xo[0] + 16
                while x < Xo[-1] - 30:
                    ln = r.choice([28, 45, 62])
                    xm = x + ln / 2
                    wo = min(np.interp([x, xm, x + ln], Xo, Wo))
                    y = wo - y0
                    if y - DP / 2 > max(inner(x), inner(xm), inner(x + ln)) + 2 and y > DP / 2 + max(avenue, 0.8):
                        q = r.random()
                        if q < squares:
                            self.put(f"crowd{r.integers(4)}", (xm, s * y, z), r.uniform(-0.2, 0.2))
                            take(xm, s * y, 24, 5, 0)
                        elif q < squares + 0.022 and row:
                            blades(p, r, xm, s * y, z, int(r.integers(4, 7)), r.uniform(45, 80), 9)
                            take(xm, s * y, 20, 9, 0)
                        else:
                            ln = self.rackat(xm, s * y, z, ln, want(xm, row), 0.0, tilt * r.uniform(0, 1.5) if tilt and r.random() < 0.3 else 0.0)
                            take(xm, s * y, ln / 2 + 2.5, DP / 2 + 2.6, 0)
                    x += ln + (2.5 if r.random() > 0.14 else 11)
                y0 += DP + r.uniform(6.5, 9.5)
        area = float((~full).sum()) * c * c
        for bays, tries in ((4, 0.030), (3, 0.040), (2, 0.050)):
            ks = [j for j, k in enumerate(self.kinds) if abs(k[0] - bays * BW) < 1]
            for _ in range(int(area * tries)):
                x, y = r.uniform(gx[0], gx[-1]), r.uniform(gy[0], gy[-1])
                yaw = r.choice([0, math.pi / 2, math.pi / 2]) + r.normal(0, 0.22)
                if free(x, y, bays * BW / 2, DP / 2 - 0.5, yaw):
                    k = ks[int(r.integers(len(ks)))]
                    self.put(f"reef{k}{self.rank}", (x, y, z), yaw + (math.pi if r.random() < 0.5 else 0))
                    self.homes += self.kinds[k][2]
                    take(x, y, bays * BW / 2 + 2.2, DP / 2 + 2.2, yaw)
        for _ in range(int(area * 0.10)):
            x, y, q = r.uniform(gx[0], gx[-1]), r.uniform(gy[0], gy[-1]), r.uniform(0.9, 1.35)
            if free(x, y, 3.3 * q, 2.8 * q, 0):
                self.stand(home_kind(r, self.rank), Matrix.LocRotScale(Vector((x, y, z)), Euler((r.normal(0, 0.02), r.normal(0, 0.02), r.uniform(0, 6.28))), Vector((q,) * 3)))
                self.homes += 1
                take(x, y, 4.3 * q, 3.8 * q, 0)
        i, j = np.nonzero(~full)
        for k in r.choice(len(i), min(len(i), int(len(i) * 0.035)), replace=False) if len(i) else ():      # and people in the lanes
            self.stand("folk_walk" if r.random() < 0.6 else "folk_still", Matrix.LocRotScale(Vector((gx[i[k]], gy[j[k]], z + 0.02)), Euler((0, 0, r.uniform(0, 6.28))), Vector((1, 1, 1))))
        for s in (-1, 1):
            for x, w in along(Xo, Wo, 52):                              # people along the rail
                if r.random() < 0.6:
                    self.put(f"crowd{r.integers(4)}", (x, s * (w - 3.0), z), 0, 1.0)
                if r.random() < 0.16:
                    crane(p, r, x, s * (w - 2), z, s, r.uniform(18, 34))


def armour(p, r, X, W, z0, z1, k0, step=13.0, gone=0.05):
    """The skirt of the hull: rows of great lapped scales, hung like tiles from the top down, replaced over centuries, a few missing."""
    rows = max(2, int(round((z1 - z0) / (step * 0.62))))
    rh = (z1 - z0) / rows
    Y = lambda w, z: w * (k0 + (1 - k0) * (z - z0) / (z1 - z0))                # noqa: E731
    u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 8), indexing="ij")
    for s in (-1, 1):
        for f in range(rows):
            top = z0 + (f + 1) * rh + 0.12 * rh
            for x in np.arange(X[0] + step * (0.5 if f % 2 else 1.0), X[-1] - step * 0.4, step * 0.94):
                if r.random() < gone:
                    continue
                big = 1.45 if r.random() < 0.07 else 1.0                          # a plate from some larger city
                l_, tall = step * big * r.uniform(0.48, 0.62), rh * big * r.uniform(1.30, 1.70)
                hw = l_ * np.sqrt(np.clip(1 - np.clip((v - 0.40) / 0.60, 0, 1) ** 2.3 * 0.94, 0, 1))
                px, pz = x + r.normal(0, 0.05 * step) + hw * u + r.normal(0, 0.03) * tall * v, top - tall * v
                w = np.interp(px, X, W)
                py = Y(w, pz) + 0.25 + 0.045 * step * r.uniform(0.7, 2.0) * v ** 1.4 + 0.075 * step * (1 - u * u) * (0.3 + 0.7 * v)
                k = r.choice(["shell", "wall", "patch", "clay", "metal"], p=[0.44, 0.26, 0.19, 0.05, 0.06])
                P = np.stack([px, s * py, pz], -1)
                p[k].grid(P)
                rim = np.stack([px[:, -1], s * (py[:, -1] - 0.05 * step), pz[:, -1] + 0.02 * step], -1)
                p["dark"].grid(np.array([P[:, -1], rim]))


def big_city(L_=2600.0):
    """The queen's city: five linked decks on seventy-six tracked machines, two streets of galleries in the hull itself, then terrace on
    terrace of shell homes climbing to Rani Kesar's court. Nothing in it is bigger than it has to be; there is only a lot of it."""
    c = Fleet(4, True)
    r, p = c.r, Parts()
    c.stock([(int(b), int(f), g) for b, f, g in ((5, 2, 1), (8, 2, 1), (11, 3, 1), (5, 4, 1), (8, 4, 1), (11, 4, 1), (5, 6, 1), (8, 6, 1), (11, 6, 1), (5, 8, 1), (8, 8, 1), (11, 7, 1), (4, 13, 1), (5, 17, 1), (6, 11, 1), (4, 22, 1), (8, 5, 1), (11, 5, 1), (8, 3, 1), (2, 2, 1), (2, 4, 1), (3, 1, 1), (3, 3, 1), (3, 5, 1), (4, 2, 1), (4, 4, 1), (4, 6, 1))], ("trade", "court"))
    c.keep("crawler", crawler())
    H = L_ / 2
    decks = [(-H, -H + 470, 215, 2, 0.0, 0.25), (-H + 496, -H + 1010, 268, 4, 0.0, 0.0), (-H + 1036, -H + 1550, 258, 3, 0.0, 0.0), (-H + 1576, -H + 2080, 238, 2, 0.0, 0.0), (-H + 2106, H, 212, 1, 0.45, 0.0)]
    for i, (x0, x1, half, tiers, bow, stern) in enumerate(decks):
        X, W = jag(r, x0, x1, half, 7, bow, stern)
        hull(p, X, W * 0.86, 58, 78, 0.9, 1.0, "dark", "dark")
        hull(p, X, W, 78, 112, 0.90, 1.0, "metal", "floor")
        armour(p, r, X, W, 78, 112, 0.90)
        galleries(p, r, X, W - 2.5, 112, 9.5, 4, 8.4, 0.0, c)
        z = 150.0
        hull(p, X, W, 149, 150, 1.0, 1.0, "wall", "floor")
        for x, w in along(X, W, 31):                                   # what hangs under the rim: braces, pipes, hoists
            for s in (-1, 1):
                p.rod("metal", (x, s * w * 0.99, 112), (x, s * w * 0.74, 60), 1.6, 5)
                if r.random() < 0.5:
                    p.rod(r.choice(["metal", "tread", "dark", "clay"]), (x + 5, s * w * 0.87, r.uniform(66, 74)), (x + r.uniform(13, 25), s * w * 0.87, r.uniform(66, 74)), r.uniform(2.5, 5.5), 14)
        for s in (-1, 1):
            for q in (0.80, 0.84):
                K.tube(p["metal"], np.column_stack([X[1:-1], s * W[1:-1] * q, 0 * X[1:-1] + 60 - 40 * (q - 0.8)]), np.full(len(X) - 2, 1.5), up=(0, 0.1, 1), n=5)
        Xo, Wo = X, W
        for t in range(tiers):
            c.rank = "court" if i == 1 and t >= tiers - 2 else "trade"        # polish gathers round the queen
            a, b = Xo[0] + r.uniform(26, 60), Xo[-1] - r.uniform(26, 70)
            Xi, Wi = jag(r, a, b, half - 52 * (t + 1) - 4 * t, 7, bow * 0.8, stern)
            inner = lambda x, Xi=Xi, Wi=Wi: float(np.interp(x, Xi, Wi, left=0, right=0))  # noqa: E731
            c.terrace(p, Xo, Wo, z, inner, lambda x, row, t=t: 3.0 + 0.7 * t + 0.6 * row + r.normal(0, 1.0))
            st = int(r.integers(4, 6))
            galleries(p, r, Xi, Wi, z, 8.0, st, 7.4, 0.0, c, c.rank)
            z += st * 8.0
            hull(p, Xi, Wi, z - 1, z, 1.0, 1.0, "wall", "floor")
            Xo, Wo = Xi, Wi
        if i == 1:
            xc = (Xo[0] + Xo[-1]) / 2 - 10
            c.terrace(p, Xo, Wo, z, lambda x, xc=xc: 100.0 if abs(x - xc) < 140 else 0.0, lambda x, row: 3 + r.normal(0, 1))
            palace(p, r, xc, z, c)
        else:                                                                # the top of each deck: towers, the oldest and most crowded part
            c.terrace(p, Xo, Wo, z, lambda x: 0.0, lambda x, row, a=Xo[0], b=Xo[-1]: 4 + 14 * r.random() ** 2.2 * K.smoothstep(0, 0.3, (x - a) / (b - a)) * K.smoothstep(1, 0.7, (x - a) / (b - a)) + r.normal(0, 1), avenue=4.6)
            for _ in range(3 if i < 4 else 1):
                x = r.uniform(Xo[0] + 60, Xo[-1] - 60)
                blades(p, r, x, r.choice([-1, 1]) * r.uniform(0.25, 0.6) * np.interp(x, Xo, Wo), z, int(r.integers(5, 9)), r.uniform(70, 118), 13)
        if i + 1 < len(decks):                                               # the joint: bridges at every level, cables slung between
            for y in (-150, -60, 40, 130):
                p.box("metal", (x1 + 13, y, 146), (34, 14, 5))
                p.box("wall", (x1 + 13, y, 118), (34, 9, 4))
        for x, w in along(X, W, 17):
            for s in (-1, 1):
                k = r.random()
                if k < 0.5:
                    q = np.array([x, s * w * r.uniform(0.55, 0.80), r.uniform(42, 56)])
                    p.rod(r.choice(["metal", "tread", "dark"]), q - [r.uniform(4, 11), 0, r.normal(0, 1)], q + [r.uniform(4, 11), 0, r.normal(0, 1)], r.uniform(3, 8), 16)
                    p.rod("metal", q, q + [r.uniform(-6, 6), 0, 14], 1.2, 7)
                elif k < 0.75:
                    p.rod("metal", (x, s * w * 0.76, 58), (x + r.uniform(-14, 14), s * w * 0.72, 24), r.uniform(1.0, 2.6), 7)
        for x in np.arange(x0 + 62, x1 - 40, 128):
            w = float(np.interp(x, X, W))
            for y in (-0.80 * w, -0.28 * w, 0.28 * w, 0.80 * w):
                c.put("crawler", (x + r.uniform(-6, 6), y, -2.0), r.uniform(-0.03, 0.03), 1.9)
    for o in p.obs("bigcity", c.m):
        o.parent = c.root
    return c, c.homes


def small_city(L_=300.0):
    """A poor one, dying: homes piled past what the deck was made for, plates gone, cradles failing, the whole thing listing."""
    c = Fleet(9, False)
    r, p = c.r, Parts()
    c.stock([(int(b), int(f), 1.6) for b, f in ((3, 3), (4, 4), (6, 3), (6, 5), (4, 6), (3, 8), (7, 4), (5, 2), (5, 7), (3, 11), (8, 5), (2, 2), (2, 3), (3, 2), (4, 3))], ("poor",))
    c.keep("crawler", crawler())
    H = L_ / 2
    X, W = jag(r, -H, H, 64, 4, 0.12, 0.05)
    hull(p, X, W * 0.9, 19, 25, 0.9, 1.0, "dark", "dark")
    hull(p, X, W, 25, 40, 0.92, 1.0, "metal", "floor")
    armour(p, r, X, W, 25, 40, 0.92, 7.0, 0.30)
    galleries(p, r, X, W - 1.5, 40, 5.0, 2, 6.6, 0.0, c, "poor")
    hull(p, X, W, 49, 50, 1.0, 1.0, "wall", "floor")
    Xi, Wi = jag(r, -H * 0.80, H * 0.66, 30, 2)
    c.terrace(p, X, W, 50, lambda x: float(np.interp(x, Xi, Wi, left=0, right=0)), lambda x, row: 3.4 + r.normal(0, 1.4), 0.05, 0.05, 9.5)
    galleries(p, r, Xi, Wi, 50, 5.5, 3, 6.6, 0.0, c, "poor")
    hull(p, Xi, Wi, 65.5, 66.5, 1.0, 1.0, "wall", "floor")
    c.terrace(p, Xi, Wi, 66.5, lambda x: 0.0, lambda x, row: 5.0 + r.normal(0, 2.6), 0.05, 0.06, 9.5)
    blades(p, r, H * 0.74, 4, 50, 5, 44, 7)
    blades(p, r, -H * 0.10, -4, 66, 4, 52, 7)
    for x, w in along(X, W, 8):                                               # shacks, ropes and washing over the side
        for s in (-1, 1):
            for _ in range(2):
                if r.random() < 0.55:
                    q = (x + r.uniform(-2, 2), s * (w + 1.8), r.uniform(28, 50))
                    tray(p, r.choice(["patch", "metal"]), q, r.uniform(2.8, 4), 3.4, r)
                    p.rod("metal", (q[0], q[1] + s * 2, q[2]), (q[0] + r.uniform(-2, 2), s * (w - 1), q[2] + r.uniform(5, 9)), 0.10, 4)
                    c.stand(home_kind(r, "poor", True), Matrix.LocRotScale(Vector(q), Euler((r.normal(0, 0.08), r.normal(0, 0.08), (0 if s < 0 else math.pi) + r.normal(0, 0.3))), Vector((r.uniform(0.8, 1.0),) * 3)))
                    c.homes += 1
            if r.random() < 0.3:
                z = r.uniform(34, 50)
                awning(p, r.choice(["cloth", "robe", "stripe"]), (x - r.uniform(1, 2.4), s * (w + 4.0), z), (x + r.uniform(1, 2.4), s * (w + 4.0), z), (0, s * 0.9, 0), r.uniform(3, 7), 0.25)
            p.rod("metal", (x + 2, s * (w + 0.5), 48), (x + 2 + r.uniform(-3, 3), s * (w + 3), r.uniform(8, 26)), 0.12, 3)
    for x in np.linspace(-H + 34, H - 40, 5):
        for y in (-38, 0, 38):
            c.put("crawler", (x, y, -0.6), r.uniform(-0.05, 0.05), 0.80)
    for o in p.obs("smallcity", c.m):
        o.parent = c.root
    return c, c.homes


def walkers(places, yaw):
    """A few people on foot, in layered desert shells, bent into the wind."""
    r = np.random.default_rng(5)
    c, p = City(16, False), Parts()
    for q in places:
        p.person((q[0], q[1], q[2] - 0.03), yaw + r.uniform(-0.15, 0.15), r, r.uniform(0.16, 0.26))
    for o in p.obs("walkers", c.m):
        o.parent = c.root


def bend(c, way, z):
    """Lay a long city along its road, so its linked decks turn with it."""
    for o in list(c.root.children):
        me = o.data
        if o.name.startswith("bigcity"):
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            v[:, 0], v[:, 1], _ = way(v[:, 0], v[:, 1])
            v[:, 2] += z
            me.vertices.foreach_set("co", v.ravel())
            me.update()
        else:
            x, y, a = way(o.location[0], o.location[1])
            o.location = (float(x), float(y), o.location[2] + z)
            o.rotation_euler[2] += float(a)


def place(big, poor, scouts, ground, way, log):
    shells()
    log("shell homes", len(SHELLS))
    a, n = big_city(big["length"])
    bend(a, way, ground(*big["at"]) - 1.5)
    log("the queen's city", n, "homes")
    b, n = small_city(poor["length"])
    b.root.location, b.root.rotation_euler = (*poor["at"], ground(*poor["at"]) - 1.0), (math.radians(4.5), math.radians(-2.2), poor["yaw"])
    log("the failing one", n, "homes")
    small_things(scouts, ground)


def small_things(scouts, ground):
    """What gives the size away: scout crawlers racing ahead of their dust."""
    c = City(15, False)
    p = Parts()
    for x in (-9, 9):
        for s in (-1, 1):
            p.box("tread", (x, s * 4.2, 1.5), (13, 2.2, 3.0), taper=0.9)
            for i in range(4):
                p.disc("metal", np.array([x - 4.5 + 3 * i, s * 5.35, 1.4]), 1.15, s)
    p.box("metal", (0, 0, 3.4), (28, 6.5, 1.6))
    for i in range(5):
        p.shell("patch" if i == 2 else "shell", (8 - 4.6 * i, 0, 4.1 + 0.1 * i), (8.5, 7.6, 3.6), math.pi, n=11, m=7)
    p.box("dark", (12.2, 0, 5.2), (0.8, 4.2, 1.1))
    p.rod("metal", (-10, 0, 6), (-13, 0, 14), 0.09, 5)
    c.keep("scout", p)
    for q in scouts:
        c.put("scout", (*q["at"], ground(*q["at"]) - 0.25), q["yaw"], q.get("size", 1.0))

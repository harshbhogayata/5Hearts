"""Marudhara's platform cities, from the rulebook: a flat deck on rows of tracked machines, a low stepped skyline of overlapping pale
ceramic shells turned away from the sun, every home level in its own gimbal cradle, tall fins that sweat dew at night with gutters and
striped tanks under them, thin masts leaning back. Rich shells are polished, poor ones scoured and patched with other cities' plates.

Everything is built in the platform's own space: +X is the way it travels, Z up from the sand, metres.
"""
import math

import bpy
import numpy as np

import jaladhi_look as L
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


def home(r, rich):
    """A family's home, level in its cradle: two curved rails, pivots, a counterweight under the floor, shells overlapping on top."""
    p = Parts()
    w, d, h = r.uniform(5.5, 8.5), r.uniform(4.6, 6.5), r.uniform(3.2, 4.6)
    z0 = 2.6
    p.box("wall", (0, 0, z0 + h * 0.42), (w, d, h * 0.84), taper=0.90)
    p.box("dark", (0, 0, z0 - 0.15), (w * 0.9, d * 0.9, 0.5))
    p.box("metal", (0, 0, z0 - 1.5), (1.5, 1.2, 1.1))                       # the counterweight
    p.rod("metal", (0, 0, z0 - 1.0), (0, 0, z0 + 0.1), 0.16)
    for s in (-1, 1):
        p.ring("metal", (s * w * 0.40, 0, z0 + 1.0), d * 0.62, 0.17, "x", math.pi * 0.92, math.pi * 2.08)
        for t in (-1, 1):
            p.rod("metal", (s * w * 0.40, t * d * 0.62, z0 + 0.8), (s * w * 0.52, t * d * 0.55, 0), 0.16)
    k = r.integers(2, 5)
    for i in range(k):  # shells lapped like scales
        p.shell("shell" if rich or r.random() < 0.6 else "patch", (w * (0.42 - 0.86 * i / k), r.uniform(-0.3, 0.3), z0 + h * 0.42 + 0.30 * i), (w * 0.74, d * 1.42, h * 0.78 + 0.25 * i), math.pi + r.uniform(-0.07, 0.07), n=9, m=6)
    for i in range(r.integers(1, 4)):  # small deep windows, and the sill
        y, x = r.choice([-1, 1]) * d * 0.485, r.uniform(-0.36, 0.36) * w
        zz = z0 + h * r.uniform(0.35, 0.6)
        p.box("dark", (x, y, zz), (0.9, 0.35, 0.8))
        p.box("shell", (x, y * 1.05, zz - 0.5), (1.3, 0.45, 0.12))
    if r.random() < 0.5:
        x = r.uniform(-0.3, 0.3) * w
        p.box("cloth", (x, d * 0.62, z0 + h * 0.45), (r.uniform(1.6, 3), 0.06, 1.3), r.uniform(-0.1, 0.1))
    if r.random() < 0.35:
        p.rod("metal", (-w * 0.3, 0, z0 + h), (-w * 0.3 - 1.4, 0, z0 + h + 5), 0.06)
    return p


def hall(r, rich):
    """Kitchens, workshops, a school, a market: long, lapped with big shells, shaded arcades along the side."""
    p = Parts()
    w, d, h = r.uniform(24, 46), r.uniform(12, 18), r.uniform(6, 11)
    p.box("wall", (0, 0, h / 2), (w, d, h), taper=0.95)
    n = int(w / 5.5)
    for i in range(n + 1):
        x = -w / 2 + w * i / n
        p.shell("shell" if rich or r.random() < 0.7 else "patch", (-x, 0, h * 0.55 + 0.05 * (i % 2)), (w / n * 2.4, d * 1.36, h * 0.66 + 2), math.pi, n=13, m=7)
    for s in (-1, 1):
        for i in range(n * 2):
            x = -w / 2 + w * (i + 0.5) / (n * 2)
            p.box("dark", (x, s * d * 0.497, h * 0.30), (w / n * 0.30, 0.6, h * 0.42))
            p.box("wall", (x + w / n * 0.25, s * d * 0.56, h * 0.30), (0.5, 1.4, h * 0.62))
        p.box("shell", (0, s * d * 0.60, h * 0.63), (w * 1.02, d * 0.22, 0.35), lean=(0, 0))
    return p


def fins(r, n=9, h=26.0):
    """The night's water: tall cold plates in a row, a gutter under them, and the families' striped tanks."""
    p = Parts()
    for i in range(n):
        x = (i - (n - 1) / 2) * 3.4
        p.box("fin", (x, 0, h * 0.55), (0.35, 15 + r.uniform(-1, 1), h * r.uniform(0.92, 1.04)), 0.0, 0.92, (-1.5, 0))
    p.box("metal", (0, 8.6, 1.6), (n * 3.6, 1.2, 0.8))
    p.box("metal", (0, -8.6, 1.6), (n * 3.6, 1.2, 0.8))
    for i in range(6):
        x = (i - 2.5) * n * 0.60
        p.rod("shell", (x, 11, 0), (x, 11, 4.4), 1.25, 12)
        p.rod("stripe", (x, 11, 2.2), (x, 11, 3.0), 1.31, 12)
    return p


def mast(r, h):
    p = Parts()
    a, b = np.zeros(3), np.array([-0.24 * h, 0, h])
    p.rod("metal", a, b, 0.012 * h, 8, 0.003 * h)
    for t in (0.45, 0.7, 0.9):
        q = a + (b - a) * t
        p.rod("metal", q - [0, 0.07 * h * (1.2 - t), 0], q + [0, 0.07 * h * (1.2 - t), 0], 0.0028 * h)
    for s in (-1, 1):
        p.rod("metal", b * 0.9, (0.20 * h, s * 0.10 * h, 0), 0.0016 * h, 4)
        p.rod("metal", b * 0.7, (-0.36 * h, s * 0.12 * h, 0), 0.0016 * h, 4)
    x = np.linspace(0, 1, 14)
    P = np.array([[b * 0.985 + np.array([-0.24 * h * t, 0.018 * h * math.sin(9 * t) * t, -0.02 * h * t - s * 0.030 * h * (1 - 0.8 * t)]) for t in x] for s in (0, 1)])
    p["cloth"].grid(P)
    return p


def crawler():
    """One tracked machine: a belt of plates round wheels, a leg up to the deck. The city stands on rows of them."""
    p = Parts()
    L_, W, H = 58.0, 15.0, 17.0
    a = np.linspace(0, 2 * math.pi, 97)
    c, s = np.cos(a), np.sin(a)
    x = np.sign(c) * np.abs(c) ** 0.55 * L_ / 2
    z = H / 2 + np.sign(s) * np.abs(s) ** 0.75 * H / 2 * np.where(s > 0, 0.92, 1.0)
    for o in (-1, 1):
        y0 = o * W * 0.62
        bump = np.where(np.arange(97) % 2, 1.0, 1.035)
        p["tread"].grid(np.array([np.column_stack([x * bump * k, np.full(97, y0 + e), H / 2 + (z - H / 2) * bump * k]) for e, k in ((-W * 0.24, 0.9), (-W * 0.26, 1), (W * 0.26, 1), (W * 0.24, 0.9))]))
        for i in range(6):
            q = np.array([-L_ * 0.38 + i * L_ * 0.152, y0, 5.2])
            p.rod("metal", q - [0, W * 0.27, 0], q + [0, W * 0.27, 0], 4.3, 16)
            for s in (-1, 1):
                p.disc("metal", q + [0, s * W * 0.275, 0], 4.35, s)
        p.box("dark", (0, y0, H * 0.5), (L_ * 0.80, W * 0.40, H * 0.62))
    p.box("metal", (0, 0, H * 0.95), (L_ * 0.72, W * 0.8, 6.5), taper=0.8)
    p.box("dark", (0, 0, H * 1.35), (L_ * 0.34, W * 0.6, 12))
    for sx in (-1, 1):
        p.rod("metal", (sx * L_ * 0.30, 0, H), (sx * L_ * 0.12, 0, H * 2.2), 1.6, 8)
    return p


def deck(p, x0, x1, half, z0, z1, r, rich, bow=0.0, plates=True):
    """One storey of the hull: a floor, and sides of lapped shell plates leaning out over the machines."""
    n = max(4, int((x1 - x0) / (40 if rich else 11)))
    X = np.linspace(x0, x1, n * 4 + 1)
    t = (X - x0) / (x1 - x0)
    W = half * (1 - bow * K.smoothstep(0.72, 1.0, t) ** 2 - 0.25 * bow * K.smoothstep(0.14, 0.0, t))
    ring = lambda k, z: np.concatenate([np.column_stack([X, W * k, 0 * X + z]), np.column_stack([X[::-1], -W[::-1] * k, 0 * X + z]), [[X[0], W[0] * k, z]]])  # noqa: E731
    c = np.array([[(x0 + x1) / 2, 0, z1]])
    lo, hi = ring(0.90, z0), ring(1.0, z1)
    p["dark"].grid(np.array([lo * [1, 0, 1], lo, hi * [1, 0.985, 1] - [0, 0, 1.0]]))
    p["floor"].grid(np.array([hi, hi * [1, 0, 1] + c * 0]))
    if plates:
        for s in (-1, 1):
            for i in range(n):
                xa, wa = np.interp((i + 0.5) / n, t, X), np.interp((i + 0.5) / n, t, W)
                if r.random() < (0.02 if rich else 0.22):
                    continue
                ln, hh = (x1 - x0) / n * r.uniform(1.12, 1.3), (z1 - z0) * r.uniform(0.82, 1.12)
                u, v = np.meshgrid(np.linspace(-0.5, 0.5, 7), np.linspace(0, 1, 7), indexing="ij")
                bulge = 0.10 * hh * np.sin(np.pi * v) + 1.4 * (u + 0.5)
                P = np.stack([xa + u * ln, s * (wa + 0.6 + bulge - 0.12 * hh * (1 - v)), z1 + 1.8 - hh * (1 - v) * 1.0], -1)
                p["shell" if rich or r.random() < 0.5 else "patch"].grid(P)
                p["shell"].grid(P - [0, s * 0.7, 0])
    g = 1.25   # rails, the gutter that carries the night's water, ladders and ropes over the side
    for s in (-1, 1):
        m_ = np.linspace(x0 + 1, x1 - 1, max(2, int((x1 - x0) / 5)))
        e = np.column_stack([m_, s * (np.interp(m_, X, W) - 0.4), 0 * m_ + z1])
        for h_, k_, r_ in ((g, "metal", 0.05), (0.7, "metal", 0.035), (0.16, "metal", 0.22)):
            K.tube(p[k_], e + [0, 0, h_], np.full(len(e), r_), up=(0, 0.1, 1), n=5)
        for q in e:
            p.rod("metal", q, q + [0, 0, g], 0.045, 4)
        if not rich:
            for q in e[:: 3]:
                if r.random() < 0.5:
                    p.rod("metal", q + [0, s * 1.9, 0.6], q + [r.uniform(-0.5, 0.5), s * 2.3, -r.uniform(5, 14)], 0.05, 4)
            for q in e:
                for _ in range(r.integers(0, 3)):
                    p.person(q + [r.uniform(-2, 2), -s * r.uniform(0.5, 1.6), 0.02], r.uniform(0, 6), r)
            for q in e[2:: 5]:
                p.rod("shell", q - [0, s * 2.6, 0], q + [0, -s * 2.6, 3.4], 1.0, 12)
                p.rod("stripe", q + [0, -s * 2.6, 1.6], q + [0, -s * 2.6, 2.2], 1.05, 12)
    return W, X


# ------------------------------------------------------------------ a whole city
class City:
    def __init__(self, seed, rich):
        self.r, self.rich = np.random.default_rng(seed), rich
        c = (0.70, 0.655, 0.585) if rich else (0.52, 0.465, 0.385)
        tag = "Rich" if rich else "Poor"
        self.m = dict(shell=ceramic(f"MAR_Shell{tag}", c, 0.62 if rich else 0.18, 0.35 if rich else 0.75), patch=ceramic(f"MAR_Patch{tag}", (0.40, 0.385, 0.36), 0.2, 0.7),
                      wall=ceramic(f"MAR_Wall{tag}", tuple(0.82 * q for q in c), 0.1, 0.6), metal=metal(f"MAR_Metal{tag}", (0.17, 0.155, 0.14)), fin=metal(f"MAR_Fin{tag}", (0.36, 0.37, 0.38), 0.35),
                      dark=flat(f"MAR_Dark{tag}", (0.020, 0.018, 0.017)), tread=metal(f"MAR_Tread{tag}", (0.085, 0.075, 0.066), 0.7), floor=ceramic(f"MAR_Floor{tag}", (0.33, 0.285, 0.23), 0.1, 0.7),
                      cloth=flat(f"MAR_Cloth{tag}", (0.30, 0.075, 0.045)), robe=flat(f"MAR_Robe{tag}", (0.33, 0.13, 0.075)), stripe=flat(f"MAR_Stripe{tag}", (0.05, 0.16, 0.28)), mirror=ceramic(f"MAR_Mirror{tag}", (0.92, 0.90, 0.86), 0.97, 0.05))
        self.m["mirror"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
        self.lib, self.root = {}, bpy.data.objects.new(f"city_{tag}", None)
        bpy.context.scene.collection.objects.link(self.root)

    def keep(self, name, p):
        obs = p.obs(f"{name}_{self.rich}", self.m)
        for o in obs:
            bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None
        self.lib[name] = [o.data for o in obs]

    def put(self, name, at, yaw=0.0, s=1.0, tilt=0.0):
        for me in self.lib[name]:
            o = bpy.data.objects.new(name, me)
            o.location, o.rotation_euler, o.scale = at, (tilt, 0, yaw), (s,) * 3
            o.parent = self.root
            bpy.context.scene.collection.objects.link(o)

    def library(self):
        r = self.r
        for i in range(12):
            self.keep(f"home{i}", home(r, self.rich))
        for i in range(5):
            self.keep(f"hall{i}", hall(r, self.rich))
        for i in range(3):
            self.keep(f"fins{i}", fins(r, int(r.integers(7, 12)), r.uniform(20, 30)))
        for i in range(3):
            self.keep(f"mast{i}", mast(r, 100))
        self.keep("crawler", crawler())

    def fill(self, X, W, inner, z, density, tilt=0.0):
        """Homes along a terrace, in uneven rows with lanes between; halls and fins now and then."""
        r = self.r
        n = 0
        x = X[0] + 8
        while x < X[-1] - 8:
            w = np.interp(x, X, W)
            step = r.uniform(8.6, 10.5) if r.random() > 0.05 else 22.0   # a cross street
            for s in (-1, 1):
                y = w - 5.5
                lim = inner(x)
                while y > lim + 3:
                    k = r.random()
                    if k < 0.030 and y - lim > 20:
                        self.put(f"hall{r.integers(5)}", (x, s * (y - 7), z), r.uniform(-0.05, 0.05), r.uniform(0.85, 1.1))
                        y -= 22
                    elif k < 0.050 and y - lim > 16:
                        self.put(f"fins{r.integers(3)}", (x, s * (y - 6), z), r.uniform(-0.04, 0.04), r.uniform(0.8, 1.15))
                        y -= 19
                    elif k < density:
                        up = 0.0
                        for f in range(1 + (r.random() < 0.55) + (r.random() < 0.22)):   # cradles stacked on frames
                            self.put(f"home{r.integers(12)}", (x + r.uniform(-1.2, 1.2), s * y, z + up), r.choice([0, 0, math.pi / 2, math.pi]) + r.uniform(-0.12, 0.12), r.uniform(0.9, 1.12),
                                     tilt * r.uniform(0.2, 1.6) if tilt and r.random() < 0.4 else 0.0)
                            up += 7.4
                            n += 1
                        y -= r.uniform(7.5, 9.5)
                    else:
                        y -= r.uniform(4, 9)
            x += step
        return n


def big_city(L_=1700.0):
    c = City(4, True)
    c.library()
    r, p = c.r, Parts()
    H = L_ / 2
    n = 0
    tiers = [(-H, H, 190, 42, 92, 0.80), (-H * 0.84, H * 0.66, 140, 92, 118, 0.6), (-H * 0.58, H * 0.34, 92, 118, 144, 0.5), (-H * 0.32, H * 0.08, 56, 144, 170, 0.4)]
    for i, (x0, x1, half, z0, z1, bow) in enumerate(tiers):
        W, X = deck(p, x0, x1, half, z0, z1, r, True, bow)
        if i + 1 < len(tiers):
            a0, a1, h2 = tiers[i + 1][:3]
            inner = lambda x, a0=a0, a1=a1, h2=h2: h2 + 3 if a0 - 6 < x < a1 + 6 else 0.0  # noqa: E731
        else:
            inner = lambda x: 26.0 if abs(x + H * 0.12) < 78 else 0.0  # noqa: E731
        n += c.fill(X, W, inner, z1, 0.86)
    # the queen's court: the only shells allowed a mirror polish
    for i in range(7):
        p.shell("mirror", (-H * 0.12 + 62 - i * 21, 0, 170 + 1.2 * i), (62, 66 - 3 * abs(i - 3), 38 - 2.5 * abs(i - 3)), math.pi, n=25, m=15)
    for x, y, z, h in ((-H * 0.20, 0, 190, 150), (-H * 0.36, 22, 142, 110), (H * 0.10, -18, 142, 100), (H * 0.42, 30, 116, 90), (-H * 0.66, -40, 116, 96), (H * 0.76, -30, 90, 70), (-H * 0.90, 60, 90, 64)):
        c.put(f"mast{r.integers(3)}", (x, y, z), 0, h / 100)
    for x in np.arange(-H + 45, H - 60, 74):
        w = np.interp(x, np.linspace(-H, H, 5), [150, 175, 175, 170, 70])
        for y in (-w, -w / 3, w / 3, w):
            c.put("crawler", (x + r.uniform(-5, 5), y, -0.8), r.uniform(-0.03, 0.03))
    for o in p.obs("bigcity", c.m):
        o.parent = c.root
    return c, n


def small_city(L_=250.0):
    """A poor one, dying: plates gone, cradles failing, listing to one side."""
    c = City(9, False)
    c.library()
    r, p = c.r, Parts()
    H = L_ / 2
    n = 0
    for i, (x0, x1, half, z0, z1, bow) in enumerate([(-H, H, 34, 15, 24, 0.5), (-H * 0.72, H * 0.42, 18, 24, 33, 0.3)]):
        W, X = deck(p, x0, x1, half, z0, z1, r, False, bow)
        inner = (lambda x: 20.0 if -H * 0.74 < x < H * 0.44 else 0.0) if i == 0 else (lambda x: 0.0)
        n += c.fill(X, W, inner, z1, 0.90, tilt=0.22)
    for x, y, z, h in ((-H * 0.3, 3, 40, 44), (H * 0.55, -8, 25, 30)):
        c.put(f"mast{r.integers(3)}", (x, y, z), 0, h / 100)
    for x in np.linspace(-H + 20, H - 26, 4):
        for y in (-24, 24):
            c.put("crawler", (x, y, -0.4), r.uniform(-0.05, 0.05), 0.55)
    for o in p.obs("smallcity", c.m):
        o.parent = c.root
    return c, n


def place(big, poor, ground, log):
    a, n = big_city(big["length"])
    a.root.location, a.root.rotation_euler = (*big["at"], ground(*big["at"]) - 1.5), (0.0, -0.004, big["yaw"])
    log("the queen's city", n, "homes")
    b, n = small_city(poor["length"])
    b.root.location, b.root.rotation_euler = (*poor["at"], ground(*poor["at"]) - 1.0), (math.radians(4.5), math.radians(-2.2), poor["yaw"])
    log("the failing one", n, "homes")


def small_things(scouts, walkers, ground):
    """What gives the size away: scout crawlers racing ahead of their dust, and a family on foot pulling a sled of house shells."""
    r = np.random.default_rng(21)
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
        c.put("scout", (*q["at"], ground(*q["at"]) - 0.25), q["yaw"])
    p = Parts()
    x0, y0 = walkers
    d = np.array([math.cos(0.62), math.sin(0.62)])
    side = np.array([-d[1], d[0]])
    who = [(0, 0.45), (0.2, -0.45), (3.4, 0.3), (-6.4, 0.2), (-10.5, -0.5), (-11.3, 0.4)]
    for a, b in who:
        x, y = np.array([x0, y0]) + d * a + side * b
        p.person((x, y, ground(x, y) - 0.03), 0.62 + r.uniform(-0.15, 0.15), r, r.uniform(0.18, 0.30))
    s = np.array([x0, y0]) - d * 4.3
    z = ground(*s)
    for o in (-0.5, 0.5):
        a, b = s - d * 1.3 + side * o, s + d * 1.4 + side * o
        p.rod("metal", (*a, z + 0.07), (*b, z + 0.10), 0.05, 5)
    for i in range(4):
        p.shell("shell", (*(s + d * (0.8 - 0.5 * i)), z + 0.20 + 0.10 * i), (1.5, 1.3, 0.55), 0.62 + math.pi, n=9, m=6)
    for o in (0.35, -0.3):
        p.rod("cloth", (*(s + d * 1.4), z + 0.2), (*(np.array([x0, y0]) + side * o), z + 1.0), 0.02, 4)
    for o in p.obs("walkers", c.m):
        o.parent = c.root

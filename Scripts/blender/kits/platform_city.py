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
                      deep=flat(f"MAR_Deep{tag}", (0.075, 0.050, 0.034)), clay=ceramic(f"MAR_Clay{tag}", (0.50, 0.325, 0.205), 0.1, 0.5), blade=ceramic(f"MAR_Blade{tag}", (0.60, 0.60, 0.58), 0.45, 0.25),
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


def block(r, bays, floors, deep=2):
    """A housing rack: floors and piers, and in every bay a home hung level in its cradle, its shell hood shading the front."""
    p = Parts()
    bw, fh, dp = 9.0, 8.0, 11.0
    W, D = bays * bw, deep * dp
    n, skin = 0, r.choice(["wall", "clay", "wall", "shell"])
    tops = np.clip(floors + np.round(np.cumsum(r.choice([-1, 0, 0, 1], bays)) * 0.8), max(1, floors - 2), floors + 1).astype(int)
    for i in range(bays):
        x = (i - (bays - 1) / 2) * bw
        f = tops[i]
        p.box("deep", (x, 0, f * fh / 2), (bw * 0.98, D - 7.0, f * fh - 0.4))
        for a, g in ((-1, tops[i - 1] if i else 0), (1, tops[i + 1] if i + 1 < bays else 0)):      # end walls, small deep windows in them
            if g < f:
                p.box(skin, (x + a * bw * 0.5, 0, (g + f) * fh / 2), (0.9, D - 1.0, (f - g) * fh))
                for k in range(g, f):
                    for q in (-0.28, 0.0, 0.28):
                        if r.random() < 0.7:
                            p.box("deep", (x + a * (bw * 0.5 + 0.3), q * D, k * fh + 4.6), (0.6, 1.5, 2.4))
        for k in range(f):
            z = k * fh
            p.box(skin, (x, 0, z + fh - 0.45), (bw * 1.04, D + 1.2, 0.9))
            for s_ in (-1, 1):
                if r.random() < 0.05:
                    continue
                y = s_ * (D / 2 - 2.6)
                w, h = r.uniform(5.6, 7.2), r.uniform(4.2, 5.4)
                p.box(r.choice(["shell", "wall", "clay"]), (x, y, z + 0.9 + h / 2), (w, 5.0, h), taper=0.94)
                p.shell("shell", (x, y + s_ * 1.7, z + 0.9 + h * 0.60), (6.4, w * 1.12, h * 0.52), s_ * math.pi / 2 + math.pi, n=7, m=5)
                p.box("dark", (x + r.uniform(-1.4, 1.4), y + s_ * 2.45, z + 2.6), (1.5, 0.4, 2.3))
                n += 1
        for s_ in (-1, 1):
            p.box(skin, (x - bw / 2, s_ * (D / 2 + 0.1), f * fh / 2), (1.3, 1.8, f * fh))
            p.box(skin, (x + bw / 2, s_ * (D / 2 + 0.1), f * fh / 2), (1.3, 1.8, f * fh))
        k = r.random()                                                    # the roofs: a shell, a tank with its family stripe, an awning
        if k < 0.55:
            p.shell("shell", (x, 0, f * fh), (bw * 1.25, D * 0.86, r.uniform(4, 7)), r.choice([0, math.pi]), n=11, m=7)
        elif k < 0.75:
            p.rod("shell", (x, 3, f * fh), (x, 3, f * fh + 6), 2.4, 12)
            p.rod("stripe", (x, 3, f * fh + 3), (x, 3, f * fh + 4.2), 2.5, 12)
        else:
            p.box("cloth", (x, 0, f * fh + 3.6), (bw * 0.9, D * 0.6, 0.25), lean=(0, 0))
            for a in (-1, 1):
                p.rod("metal", (x + a * bw * 0.4, 0, f * fh), (x + a * bw * 0.4, 0, f * fh + 3.6), 0.2, 4)
    return p, n


def plan(half, x0, x1, bow=2.6, stern=3.2, n=420):
    """The outline of a deck: a long lens, sharp at the bow, blunter at the stern."""
    X = np.linspace(x0, x1, n)
    t = (X - x0) / (x1 - x0)
    return X, half * np.minimum(1 - np.maximum(t * 1.7 - 0.7, 0) ** bow, 1 - np.maximum(1 - t * 3.6, 0) ** stern * 0.72)


def hull(p, X, W, z0, z1, k0, k1, wall="metal", top="floor", pitch=38.0, rib=7.0, r=None):
    """One storey: a leaning wall with deep ribs, a floor, a proud rim with a gutter under it."""
    ring = lambda k, z, dx=0.0: np.concatenate([np.column_stack([X + dx, W * k, 0 * X + z]), np.column_stack([X[::-1] + dx, -W[::-1] * k, 0 * X + z]), [[X[0] + dx, W[0] * k, z]]])  # noqa: E731
    hi = ring(k1, z1)
    mid = np.array([[X.mean(), 0, z1]])
    p[wall].grid(np.array([ring(k0, z0), ring(k1, z1)]))
    p[top].grid(np.array([hi, hi * [1, 0, 1] + 0 * mid]))
    for a, b, k, o in ((z1 - 1.0, z1 + 3.2, "shell", 3.0), (z1 - 3.4, z1 - 1.6, "metal", 2.0)):
        e = [ring(k1, z) + np.sign(ring(1, z)) * [0, o_, 0] for z, o_ in ((a, 0), (a, o), (b, o), (b, 0))]
        p[k].grid(np.array(e))
    for x in np.arange(X[0] + pitch / 2, X[-1] - 4, pitch):
        w = np.interp(x, X, W)
        if w < 14:
            continue
        for s in (-1, 1):
            a, b = np.array([x, s * w * k0, z0]), np.array([x, s * w * k1, z1 - 3])
            o = np.array([0, s * rib, 0])
            t = np.array([2.3, 0, 0])
            q = [a - t, a - t + o * 0.35, a + t + o * 0.35, a + t], [b - t, b - t + o, b + t + o, b + t]
            p["wall"].grid(np.array(q))


def arcade(p, X, W, z, h, storeys, pitch=8.6):
    """The street walls: storey on storey of deep shaded bays between piers, hoods over each, cloth let down against the sun."""
    r = np.random.default_rng(int(z))
    L_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(W)))])
    for s in (-1, 1):
        for f in range(storeys):
            z0, hh, back = z + f * h, h, 1.6 * f
            P = np.column_stack([X, s * (W - back - 4), 0 * X])
            p["deep"].grid(np.array([P + [0, 0, z0], P + [0, 0, z0 + hh]]))
            Q = np.column_stack([X, s * (W - back), 0 * X])
            for a, b in ((0.0, 1.0), (hh - 1.7, hh)):
                p["wall"].grid(np.array([P + [0, 0, z0 + a], Q + [0, s * 0.8, z0 + a], Q + [0, s * 0.8, z0 + b], P + [0, 0, z0 + b]]))
        for q in np.arange(pitch, L_[-1] - pitch, pitch):
            x, w = np.interp(q, L_, X), np.interp(q, L_, W)
            yaw = s * math.atan2(np.interp(q + 4, L_, W) - np.interp(q - 4, L_, W), max(np.interp(q + 4, L_, X) - np.interp(q - 4, L_, X), 0.1))
            big = int(round(q / pitch)) % 6 == 0
            for f in range(storeys):
                z0, back = z + f * h, 1.6 * f
                p.box("wall", (x, s * (w - back - 1.6), z0 + h / 2), (3.0 if big else 1.7, 4.2 if big else 3.0, h), yaw)
                k = r.random()
                if k < 0.55:
                    p.shell("shell", (x + pitch / 2, s * (w - back + 0.6), z0 + h * 0.56), (5.0, pitch * 0.95, h * 0.34), s * math.pi / 2 + math.pi, n=7, m=5)
                elif k < 0.70:
                    p.box("cloth" if r.random() < 0.7 else "stripe", (x + pitch / 2, s * (w - back + 0.2), z0 + h * 0.52), (pitch * 0.66, 0.4, h * 0.72), yaw)
            if big:
                p.box("shell", (x, s * (w - 2.0), z + storeys * h + 2.4), (4.4, 5.4, 5.0), yaw, 0.6)


def hood(p, k, at, L_, W, H):
    """One great shell: a tall pointed mouth facing the bow, its back sweeping down to the deck behind."""
    u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(-1, 1, 25), indexing="ij")
    g = np.sqrt(np.clip(1 - u ** 2.2, 0, 1))
    arch = np.clip(1 - np.abs(v) ** 1.75, 0, 1) ** 0.72
    P = np.stack([-L_ * u + 0.20 * L_ * arch * (1 - u) ** 2, W / 2 * v * (0.35 + 0.65 * g), H * arch * g], -1) + at
    p[k].grid(P)
    p["deep"].grid((P - at) * [0.985, 0.95, 0.95] + at - [2.5, 0, 0])
    lip = P[0]
    K.tube(p["shell"], lip, np.full(len(lip), 0.022 * H), up=(1, 0, 0), n=6)


def sail_fin(p, x, y, z, h, w, lean=0.30):
    """A great dew fin: a thin tall blade raked aft, ribbed, with the gutter at its foot."""
    u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-0.5, 0.5, 9), indexing="ij")
    chord = w * (1 - 0.62 * u ** 1.6)
    px = x - lean * h * u + v * chord
    pz = z + h * u + 0.12 * h * (0.5 - v) * u
    for s in (-1, 1):
        p["blade"].grid(np.stack([px, y + s * 0.028 * w * np.cos(np.pi * v), pz], -1))
    for t in np.linspace(0.08, 0.92, 8):
        c = w * (1 - 0.62 * t ** 1.6)
        a = np.array([x - lean * h * t, y, z + h * t])
        p.rod("shell", a + [-c / 2, 0, 0.12 * h * t], a + [c / 2, 0, 0], 0.012 * h, 5)
    p.box("metal", (x, y, z + 1.5), (w * 1.25, w * 0.35, 3))


def pennant(p, at, L_, h, k="cloth"):
    x = np.linspace(0, 1, 40)
    a = np.array([[np.array(at) + [-L_ * t, 0.035 * L_ * math.sin(11 * t + o) * t ** 0.7, -0.05 * L_ * t * t - v * h * (1 - 0.75 * t)] for t in x] for v, o in ((0, 0), (0.5, 0.15), (1, 0.3))])
    p[k].grid(a)


def big_city(L_=1700.0):
    """The queen's city: a long lens of a hull on eighty tracked machines, three street walls one above another, racks of homes on every
    terrace, all of it climbing aft to the queen's court under its polished shells, great dew fins raked back behind it."""
    c = City(4, True)
    c.library()
    r, p = c.r, Parts()
    H = L_ / 2
    kinds = []
    for i in range(14):
        b, f = int(r.integers(3, 7)), 1 + i % 4
        q, n = block(r, b, f)
        c.keep(f"block{i}", q)
        kinds.append((b * 9.0, f, n))
    n = 0
    # the hull: dark works under, a ribbed skirt leaning out, then the great rim deck
    X, W = plan(205, -H, H)
    hull(p, X * 0.985, W, 30, 48, 0.74, 0.80, "dark", "dark", 60, 4)
    hull(p, X, W, 48, 92, 0.82, 1.0, "metal", "floor", 38, 9)
    # lapped armour along the skirt, the oldest plates replaced
    for i, x in enumerate(np.arange(-H + 30, H - 60, 19.0)):
        w = np.interp(x, X, W)
        for s in (-1, 1):
            u, v = np.meshgrid(np.linspace(-0.5, 0.5, 5), np.linspace(0, 1, 6), indexing="ij")
            hh = r.uniform(20, 27) if i % 2 else r.uniform(27, 33)
            P = np.stack([x + u * 24, s * (np.interp(x + u * 24, X, W) * (1.0 - 0.18 * hh / 44 * (1 - v)) + 3.2 + 1.8 * np.sin(np.pi * v) + 1.5 * (i % 2)), 93 - hh * (1 - v)], -1)
            p["patch" if r.random() < 0.16 else "shell"].grid(P)
    #         x0,        x1,        half, floor, street storeys
    tiers = [(-H * 0.93, H * 0.80, 176, 92, 2), (-H * 0.80, H * 0.50, 132, 118, 2), (-H * 0.68, H * 0.20, 92, 144, 2), (-H * 0.57, -H * 0.06, 56, 170, 3)]
    tops = []
    for x0, x1, half, z, st in tiers:
        Xt, Wt = plan(half, x0, x1)
        arcade(p, Xt, Wt, z, 13.0, st)
        z1 = z + 13.0 * st
        hull(p, Xt, Wt, z1 - 2.0, z1, 1.0, 1.0, "wall", "floor", 1e9)
        tops.append((Xt, Wt, z1))
    # what stands on each terrace: racks of homes in streets that run with the hull, halls, small fins, open squares
    decks = [(X, W, 92.0)] + tops
    for lv in range(len(decks) - 1):
        Xo, Wo, z = decks[lv]
        Xi, Wi, _ = decks[lv + 1]
        for s in (-1, 1):
            for row in range(12):
                x = Xo[0] + 20
                while x < Xo[-1] - 20:
                    k = int(r.integers(14))
                    ln = kinds[k][0]
                    xm = x + ln / 2
                    wo = min(np.interp(x, Xo, Wo), np.interp(x + ln, Xo, Wo))
                    wi = max(np.interp([x, xm, x + ln], Xi, Wi, left=0, right=0))
                    y = wo - 17 - 26.5 * row
                    if y > wi + (15 if wi > 0 else (0 if row else -1)) and (wi > 0 or y > 13):
                        q = r.random()
                        # lower toward the edge and the bow, so the city climbs
                        f = kinds[k][1]
                        want = 1.0 + 1.5 * K.smoothstep(H, -H * 0.3, xm) + 0.45 * min(row, 2)
                        if q < 0.06:
                            c.put(f"hall{r.integers(5)}", (xm, s * y, z), r.choice([0, math.pi]), 1.15)
                        elif q < 0.12:
                            c.put(f"fins{r.integers(3)}", (xm, s * y, z), 0, 1.0)
                        elif q < 0.17:
                            pass                                                      # a square
                        else:
                            best = min(range(14), key=lambda j: abs(kinds[j][1] - want + r.normal(0, 0.9)) + 0.05 * abs(kinds[j][0] - ln))
                            ln, f, m = kinds[best]
                            c.put(f"block{best}", (x + ln / 2, s * y, z), r.choice([0, math.pi]))
                            n += m
                    x += ln + (3.5 if r.random() > 0.16 else 16)
    # the queen's court on the last tier: polished shells lapped like a tail, the only mirror in the city
    Xt, Wt, z = tops[-1]
    xc = -H * 0.30
    for i in range(6):
        k = 1 - 0.13 * abs(i - 2.6) ** 1.4
        hood(p, "mirror", (xc + 92 - i * 36, 0, z), 104 * k, 82 * k, (58 + 10 * i) * k)
        for s in (-1, 1):
            hood(p, "shell", (xc + 84 - i * 34, s * 38, z), 52 * k, 26, 26 * k)
    # the skyline: great fins raked aft, and the masts with their long red pennants
    for x, y, zz, h, w in ((xc - 105, 0, z, 175, 64), (xc - 160, 30, z - 4, 120, 46), (xc - 160, -30, z - 4, 120, 46), (xc - 235, 0, 144, 104, 40), (H * 0.10, 64, 170, 92, 34), (H * 0.10, -64, 170, 92, 34), (H * 0.40, 0, 144, 84, 32), (-H * 0.74, 56, 144, 80, 32), (-H * 0.74, -56, 144, 80, 32)):
        sail_fin(p, x, y, zz, h, w)
    for x, y, zz, h, L2 in ((xc + 20, 0, z + 40, 215, 210), (H * 0.24, 0, 170, 130, 130), (H * 0.62, 0, 118, 100, 100), (-H * 0.86, 0, 118, 96, 90)):
        top = np.array([x - 0.2 * h, y, zz + h])
        p.rod("metal", (x, y, zz - 30), top, 0.013 * h, 8, 0.004 * h)
        for s in (-1, 1):
            p.rod("metal", top * [1, 1, 1] - [-0.03 * h, 0, 0.12 * h], (x + 0.3 * h, s * 0.18 * h, zz - 20), 0.0022 * h, 4)
        pennant(p, top - [0, 0, 1], L2, 0.10 * h)
    for x in np.arange(-H * 0.86, H * 0.72, 38.0 * 3):                       # banners down the hull between the ribs
        w = np.interp(x + 19, X, W)
        for s in (-1, 1):
            q = np.array([[[x + 19 + a, s * (w * (0.82 + 0.18 * t) + 8.5), 48 + 44 * t] for a in (-5.5, 5.5)] for t in np.linspace(0.12, 0.98, 6)])
            p["cloth" if r.random() < 0.75 else "stripe"].grid(q)
    for x in np.arange(-H + 60, H - 90, 72):
        w = np.interp(x, X, W) * 0.74
        for y in (-175, -58, 58, 175):
            if abs(y) < w + 50:
                c.put("crawler", (x + r.uniform(-5, 5), math.copysign(min(abs(y), w + 12), y), -1.2), r.uniform(-0.03, 0.03))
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


def place(big, poor, scouts, ground, log):
    a, n = big_city(big["length"])
    a.root.location, a.root.rotation_euler = (*big["at"], ground(*big["at"]) - 1.5), (0.0, -0.004, big["yaw"])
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
        c.put("scout", (*q["at"], ground(*q["at"]) - 0.25), q["yaw"])

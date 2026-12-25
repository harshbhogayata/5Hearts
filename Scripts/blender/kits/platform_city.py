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


BW, FH, DP = 5.6, 4.7, 16.0                       # one bay of a housing rack: width, storey, and how deep a rack is


def rack(r, bays, floors, ragged=1.0, skin=None):
    """A housing rack: floors and piers, and in every bay a home hung in its cradle with a shell hood over its mouth. Roofs hold
    more homes, tanks with a family stripe, awnings and night-water plates, so no two run level."""
    p = Parts()
    n, skin = 0, skin or r.choice(["wall", "clay", "wall", "shell", "patch"])
    W, D = bays * BW, DP
    tops = np.clip(floors + np.round(np.cumsum(r.choice([-1, 0, 0, 1], bays)) * ragged), max(1, floors - 3), floors + 3).astype(int)
    for i in range(bays):
        x, f = (i - (bays - 1) / 2) * BW, tops[i]
        H = f * FH
        p.box("deep", (x, 0, H / 2), (BW * 0.99, D - 5.0, H - 0.3))
        for a, g in ((-1, tops[i - 1] if i else 0), (1, tops[i + 1] if i + 1 < bays else 0)):
            if g < f:
                p.box(skin, (x + a * BW * 0.5, 0, (g + f) * FH / 2), (0.7, D - 1.5, (f - g) * FH))
                for k in range(g, f):
                    for q in (-0.36, -0.18, 0.0, 0.18, 0.36):
                        u = r.random()
                        if u < 0.62:
                            p.box("deep", (x + a * (BW * 0.5 + 0.25), q * D, k * FH + 2.6), (0.4, r.choice([1.0, 1.0, 1.9]), 2.1))
                        elif u < 0.74:                                    # someone built out over the drop
                            p.box(r.choice(["shell", "clay", "patch", "robe"]), (x + a * (BW * 0.5 + 0.9), q * D, k * FH + 2.2), (1.8, 2.6, r.uniform(2, 3.6)))
        for s_ in (-1, 1):
            p.box(skin, (x - BW / 2, s_ * (D / 2), H / 2), (0.8, 1.2, H))
            for k in range(f):
                z = k * FH
                p.box(skin, (x, s_ * (D / 2 - 1.2), z + FH - 0.3), (BW * 1.02, 3.6 + r.uniform(0, 1.2), 0.6))
                q = r.random()
                if q < 0.06:
                    continue                                                      # an empty bay, or washing hung across it
                y, w, h = s_ * (D / 2 - 2.0), r.uniform(3.4, 4.6), r.uniform(2.5, 3.3)
                p.box(r.choice(["shell", "wall", "clay", "patch"]), (x + r.uniform(-0.3, 0.3), y, z + 0.6 + h / 2), (w, 3.4, h), taper=0.94)
                p.box("deep", (x + r.uniform(-0.9, 0.9), y + s_ * 1.65, z + 1.6), (1.0, 0.3, 1.6))
                if q < 0.62:
                    p.shell("shell" if q < 0.45 else "patch", (x, y + s_ * 1.3, z + 0.6 + h * 0.62), (4.0, w * 1.15, h * 0.5), s_ * math.pi / 2 + math.pi, n=5, m=4)
                elif q < 0.74:
                    p.box(r.choice(["cloth", "robe", "stripe"]), (x, y + s_ * 2.4, z + 2.2), (r.uniform(1.5, 3.6), 0.1, 2.0))
                n += 1
        k = r.random()
        if k < 0.40:
            p.box(r.choice(["shell", "wall", "clay"]), (x, r.uniform(-3, 3), H + 1.5), (BW * 0.8, r.uniform(5, 9), 3.0), taper=0.92)
            p.shell("shell", (x, 0, H + 2.6), (BW * 1.1, r.uniform(7, 12), 2.2), r.choice([0, math.pi]), n=7, m=5)
            n += 1
        elif k < 0.58:
            y = r.uniform(-4, 4)
            p.rod("shell", (x, y, H), (x, y, H + 3.6), 1.5, 9)
            p.rod("stripe", (x, y, H + 1.8), (x, y, H + 2.6), 1.56, 9)
        elif k < 0.74:
            p.box("cloth" if r.random() < 0.6 else "robe", (x, 0, H + 2.4), (BW * 0.95, r.uniform(5, 11), 0.15))
        elif k < 0.86:
            for q in (-1.6, 0, 1.6):
                p.box("blade", (x + q, 0, H + 3.0), (0.2, 7.0, 6.0))
        elif k < 0.92:
            p.rod("metal", (x, 2, H), (x - 1.5, 2, H + r.uniform(6, 14)), 0.12, 4)
    return p, n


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
    for a, b, k, o in ((z1 - 0.6, z1 + 1.5, "shell", 1.4), (z1 - 2.2, z1 - 1.0, "metal", 1.1)):
        p[k].grid(np.array([ring(k1, z) + np.sign(ring(1, z)) * [0, o_, 0] for z, o_ in ((a, 0), (a, o), (b, o), (b, 0))]))


def along(X, W, step):
    """Places along the straight runs of an outline: (x, half width)."""
    for x in np.arange(X[0] + step, X[-1] - step * 0.5, step):
        a, b = np.interp([x - step * 0.45, x + step * 0.45], X, W)
        if abs(a - b) < 7:
            yield x, min(a, b)


def galleries(p, r, X, W, z, h, storeys, step, lean=0.0):
    """Street walls: deep shaded bays between piers, storey on storey, hoods and cloth over some of them."""
    for s in (-1, 1):
        for f in range(storeys):
            z0 = z + f * h
            P, Q = np.column_stack([X, s * (W - 3.2 + lean * f), 0 * X + z0]), np.column_stack([X, s * (W + lean * f), 0 * X + z0])
            p["deep"].grid(np.array([P, P + [0, 0, h]]))
            p["wall"].grid(np.array([P + [0, 0, h - 0.9], Q + [0, 0, h - 0.9], Q + [0, 0, h], P + [0, 0, h]]))
        for i, (x, w) in enumerate(along(X, W, step)):
            for f in range(storeys):
                z0, y = z + f * h, s * (w + lean * f)
                p.box("wall", (x, y - s * 1.3, z0 + h / 2), (1.6 if i % 5 == 0 else 0.8, 2.6 if i % 5 == 0 else 1.8, h))
                k = r.random()
                if k < 0.34:
                    p.shell("shell" if k < 0.2 else "patch", (x + step / 2, y + s * 0.3, z0 + h * 0.50), (3.4, step * 0.92, h * 0.36), s * math.pi / 2 + math.pi, n=5, m=4)
                elif k < 0.46:
                    p.box(r.choice(["cloth", "robe", "stripe"]), (x + step / 2, y, z0 + h * 0.5), (step * 0.6, 0.15, h * 0.7))
                elif k < 0.60:
                    p.box(r.choice(["wall", "clay", "shell"]), (x + step / 2, y - s * 0.6, z0 + h * 0.36), (step * 0.8, 2.6, h * 0.7))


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
                p.box("wall", (xs(y) - d * 1.2, y, z0 + h / 2), (2.4, 1.6 if i % 5 == 0 else 0.8, h))
                k = r.random()
                if k < 0.30:
                    p.box(r.choice(["wall", "clay", "shell"]), (xs(yc) - d * 1.2, yc, z0 + h * 0.36), (2.6, step * 0.8, h * 0.7))
                elif k < 0.55:
                    p.shell("shell" if k < 0.45 else "patch", (xs(yc) + d * 0.3, yc, z0 + h * 0.50), (3.4, step * 0.92, h * 0.36), (0 if d < 0 else math.pi) + math.pi, n=5, m=4)


def blades(p, r, x, y, z, n, h, w):
    """Night-water plates: a stand of tall thin ribbed blades, raked aft, over a trough."""
    for i in range(n):
        a, hh = np.array([x + (i - (n - 1) / 2) * w * 0.62, y, z]), h * (1 - 0.055 * abs(i - n * 0.35)) * r.uniform(0.96, 1.03)
        t, v = np.meshgrid(np.linspace(0, 1, 6), np.linspace(-0.5, 0.5, 5), indexing="ij")
        c = w * 0.9 * (1 - 0.55 * t ** 2)
        for s in (-1, 1):
            p["blade"].grid(np.stack([a[0] - 0.13 * hh * t + s * 0.5, y + v * c * 1.5, z + hh * t], -1))
        for q in np.linspace(0.12, 0.96, 9):
            c = w * 0.9 * (1 - 0.55 * q ** 2) * 0.76
            p.rod("metal", (a[0] - 0.13 * hh * q, y - c, z + hh * q), (a[0] - 0.13 * hh * q, y + c, z + hh * q), 0.42, 4)
    p.box("metal", (x, y, z + 2), (n * w * 0.66, w * 1.7, 4))


def hood(p, k, at, yaw, L_, W, H, ribs=7):
    """One great shell: a tall pointed mouth, its back sweeping down behind, ribs along it like the veins of a leaf."""
    u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(-1, 1, 21), indexing="ij")
    g = np.sqrt(np.clip(1 - u ** 2.0, 0, 1))
    arch = np.clip(1 - np.abs(v) ** 1.6, 0, 1) ** 0.70
    P = np.stack([-L_ * u + 0.26 * L_ * arch * (1 - u) ** 2, W / 2 * v * (0.30 + 0.70 * g), H * arch * g], -1)
    c, s = math.cos(yaw), math.sin(yaw)
    T = lambda q: np.stack([q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c, q[..., 2]], -1) + at  # noqa: E731
    p[k].grid(T(P))
    p["deep"].grid(T(P * [0.97, 0.90, 0.92] - [0.05 * L_, 0, 0]))
    K.tube(p["shell"], T(P[0]), np.full(P.shape[1], 0.020 * H), up=(0.1, 0.2, 1), n=5)
    for j in np.linspace(2, 18, ribs).astype(int):
        K.tube(p["wall"], T(P[:, j] * [1, 1, 1.004]), np.full(P.shape[0], 0.011 * H), up=(0.1, 0.2, 1), n=4)


def palace(p, r, x, z, R=118.0):
    """Rani Kesar's court: ring on ring of polished hoods climbing to one tall pair, windows of shade under every one."""
    for i, (k, n, h, rr) in enumerate(((0, 17, 30, 1.0), (22, 13, 36, 0.76), (48, 10, 42, 0.53), (80, 7, 48, 0.31))):
        a = np.linspace(0, 2 * math.pi, 41)
        q = lambda rad, zz: np.column_stack([x + rad * np.cos(a), 0.72 * rad * np.sin(a), 0 * a + zz])  # noqa: E731
        rad = R * rr
        p["wall"].grid(np.array([q(rad + 5, z + k), q(rad + 3, z + k + 22 + 6 * (i == 3)), q(0.1, z + k + 22 + 6 * (i == 3))]))
        for t in range(n):
            b = 2 * math.pi * (t + 0.5 * (i % 2)) / n
            hood(p, "mirror", (x + (rad + 6) * math.cos(b), 0.72 * (rad + 6) * math.sin(b), z + k), math.atan2(0.72 * math.sin(b), math.cos(b)), 40 - 3 * i, 2 * math.pi * rad / n * 0.92, h * r.uniform(0.94, 1.08), 5)
            for m in (-0.3, 0.3):
                p.box("deep", (x + (rad + 5.2) * math.cos(b + m * 2 / n * 3), 0.72 * (rad + 5.2) * math.sin(b + m * 6 / n), z + k + 8), (3, 3, 9))
    for i, (n, h, o) in enumerate(((5, 58, 24), (3, 92, 9))):
        for t in range(n):
            b = 2 * math.pi * (t + 0.5 * i) / n
            hood(p, "mirror", (x + o * math.cos(b), o * math.sin(b), z + 104), b, 34 - 6 * i, 36 - 4 * i, h, 7)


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
    p = Parts()
    for _ in range(n):
        x, y, h = r.uniform(-24, 24), r.uniform(-3.5, 3.5), r.uniform(1.5, 1.85)
        p.rod(r.choice(["robe", "cloth", "stripe", "dark", "shell"]), (x, y, 0), (x + 0.05, y, h * 0.86), 0.30, 6, 0.16)
        p.rod("dark", (x + 0.05, y, h * 0.84), (x + 0.07, y, h), 0.13, 6)
    for _ in range(3):
        x, y = r.uniform(-22, 22), r.uniform(-2, 2)
        p.box("patch", (x, y, 0.9), (2.4, 1.3, 0.9))
        p.box(r.choice(["cloth", "robe"]), (x, y, 2.2), (2.8, 1.7, 0.1))
    return p


class Fleet(City):
    """A platform city put together from linked decks."""

    def stock(self, kinds):
        self.kinds = []
        for i, (b, f, g) in enumerate(kinds):
            q, n = rack(self.r, b, f, g)
            self.keep(f"rack{i}", q)
            self.kinds.append((b * BW, f, n))
        for i in range(4):
            self.keep(f"crowd{i}", crowd(self.r))
        self.homes = 0

    def rackat(self, x, y, z, ln, want, yaw=0.0, tilt=0.0):
        r = self.r
        k = min(range(len(self.kinds)), key=lambda j: abs(self.kinds[j][1] - want) + 0.12 * abs(self.kinds[j][0] - ln) + r.uniform(0, 1.4))
        self.put(f"rack{k}", (x, y, z), yaw + (math.pi if r.random() < 0.5 else 0), 1.0, tilt)
        self.homes += self.kinds[k][2]
        return self.kinds[k][0]

    def terrace(self, p, Xo, Wo, z, inner, want, squares=0.07, tilt=0.0, edge=14.0):
        """Rows of racks with streets between, from the rail inward to the next street wall."""
        r = self.r
        for s in (-1, 1):
            y0 = edge
            for row in range(20):
                x = Xo[0] + 16
                while x < Xo[-1] - 30:
                    ln = r.choice([28, 45, 62])
                    xm = x + ln / 2
                    wo = min(np.interp([x, xm, x + ln], Xo, Wo))
                    y = wo - y0
                    if y - DP / 2 > max(inner(x), inner(xm), inner(x + ln)) + 2 and y > (0 if row else -1) + DP * 0.55 * (row > 0):
                        q = r.random()
                        if q < squares:
                            self.put(f"crowd{r.integers(4)}", (xm, s * y, z), r.uniform(-0.2, 0.2))
                        elif q < squares + 0.022 and row:
                            blades(p, r, xm, s * y, z, int(r.integers(4, 7)), r.uniform(45, 80), 9)
                        else:
                            ln = self.rackat(xm, s * y, z, ln, want(xm, row), 0.0, tilt * r.uniform(0, 1.5) if tilt and r.random() < 0.3 else 0.0)
                    x += ln + (2.5 if r.random() > 0.14 else 11)
                y0 += DP + r.uniform(6.5, 9.5)
            for x, w in along(Xo, Wo, 52):                              # people along the rail
                if r.random() < 0.6:
                    self.put(f"crowd{r.integers(4)}", (x, s * (w - 3.0), z), 0, 1.0)
                if r.random() < 0.16:
                    crane(p, r, x, s * (w - 2), z, s, r.uniform(18, 34))


def armour(p, r, X, W, z0, z1, k0, step=13.0, gone=0.05):
    """The skirt of the hull: rows of lapped ceramic plates, replaced over centuries, a few missing."""
    rows = int((z1 - z0) / 11)
    for s in (-1, 1):
        for f in range(rows):
            for x, w in along(X, W, step * r.uniform(0.94, 1.06)):
                if r.random() < gone:
                    continue
                za, zb = z0 + f * 11 - 2, z0 + (f + 1) * 11 + r.uniform(-1, 1.5)
                ya, yb = (w * (k0 + (1 - k0) * (q - z0) / (z1 - z0)) for q in (za, zb))
                l_ = step * r.uniform(0.46, 0.54)
                p[r.choice(["shell", "wall", "patch", "wall", "clay"])].grid(np.array([[[x - l_, s * (ya + 1.6), za], [x + l_, s * (ya + 2.2), za]], [[x - l_, s * (yb + 0.4), zb], [x + l_, s * (yb + 0.9), zb]]]))


def big_city(L_=2600.0):
    """The queen's city: five linked decks on seventy-six tracked machines, two streets of galleries in the hull itself, then terrace on
    terrace of housing racks climbing to Rani Kesar's court. Nothing in it is bigger than it has to be; there is only a lot of it."""
    c = Fleet(4, True)
    r, p = c.r, Parts()
    c.stock([(int(b), int(f), g) for b, f, g in ((5, 2, 1), (8, 2, 1), (11, 3, 1), (5, 4, 1), (8, 4, 1), (11, 4, 1), (5, 6, 1), (8, 6, 1), (11, 6, 1), (5, 8, 1), (8, 8, 1), (11, 7, 1), (4, 13, 1), (5, 17, 1), (6, 11, 1), (4, 22, 1), (8, 5, 1), (11, 5, 1), (8, 3, 1))])
    c.keep("crawler", crawler())
    H = L_ / 2
    decks = [(-H, -H + 470, 215, 2, 0.0, 0.25), (-H + 496, -H + 1010, 268, 4, 0.0, 0.0), (-H + 1036, -H + 1550, 258, 3, 0.0, 0.0), (-H + 1576, -H + 2080, 238, 2, 0.0, 0.0), (-H + 2106, H, 212, 1, 0.45, 0.0)]
    for i, (x0, x1, half, tiers, bow, stern) in enumerate(decks):
        X, W = jag(r, x0, x1, half, 7, bow, stern)
        hull(p, X, W * 0.86, 58, 78, 0.9, 1.0, "dark", "dark")
        hull(p, X, W, 78, 112, 0.90, 1.0, "metal", "floor")
        armour(p, r, X, W, 78, 112, 0.90)
        galleries(p, r, X, W - 2.5, 112, 9.5, 4, 8.4)
        z = 150.0
        hull(p, X, W, 149, 150, 1.0, 1.0, "wall", "floor")
        for x, w in along(X, W, 31):                                   # what hangs under the rim: braces, pipes, hoists
            for s in (-1, 1):
                p.rod("metal", (x, s * w * 0.99, 112), (x, s * w * 0.74, 60), 1.6, 5)
                if r.random() < 0.5:
                    p.box(r.choice(["metal", "patch", "dark"]), (x + 12, s * w * 0.87, 72), (r.uniform(8, 20), 9, r.uniform(8, 18)))
        for s in (-1, 1):
            for q in (0.80, 0.84):
                K.tube(p["metal"], np.column_stack([X[1:-1], s * W[1:-1] * q, 0 * X[1:-1] + 60 - 40 * (q - 0.8)]), np.full(len(X) - 2, 1.5), up=(0, 0.1, 1), n=5)
        Xo, Wo = X, W
        for t in range(tiers):
            a, b = Xo[0] + r.uniform(26, 60), Xo[-1] - r.uniform(26, 70)
            Xi, Wi = jag(r, a, b, half - 52 * (t + 1) - 4 * t, 7, bow * 0.8, stern)
            inner = lambda x, Xi=Xi, Wi=Wi: float(np.interp(x, Xi, Wi, left=0, right=0))  # noqa: E731
            c.terrace(p, Xo, Wo, z, inner, lambda x, row, t=t: 3.0 + 0.7 * t + 0.6 * row + r.normal(0, 1.0))
            st = int(r.integers(4, 6))
            galleries(p, r, Xi, Wi, z, 8.0, st, 7.4)
            z += st * 8.0
            hull(p, Xi, Wi, z - 1, z, 1.0, 1.0, "wall", "floor")
            Xo, Wo = Xi, Wi
        if i == 1:
            xc = (Xo[0] + Xo[-1]) / 2 - 10
            c.terrace(p, Xo, Wo, z, lambda x, xc=xc: 100.0 if abs(x - xc) < 140 else 0.0, lambda x, row: 3 + r.normal(0, 1))
            palace(p, r, xc, z)
            for o in (-1, 1):
                blades(p, r, xc + o * 172, 0, z, 7, 128 if o < 0 else 92, 15)
        else:                                                                # the top of each deck: towers, the oldest and most crowded part
            c.terrace(p, Xo, Wo, z, lambda x: 0.0, lambda x, row, a=Xo[0], b=Xo[-1]: 4 + 14 * r.random() ** 2.2 * K.smoothstep(0, 0.3, (x - a) / (b - a)) * K.smoothstep(1, 0.7, (x - a) / (b - a)) + r.normal(0, 1))
            for _ in range(3 if i < 4 else 1):
                x = r.uniform(Xo[0] + 60, Xo[-1] - 60)
                blades(p, r, x, r.uniform(-0.3, 0.3) * np.interp(x, Xo, Wo), z, int(r.integers(5, 9)), r.uniform(70, 118), 13)
        if i + 1 < len(decks):                                               # the joint: bridges at every level, cables slung between
            for y in (-150, -60, 40, 130):
                p.box("metal", (x1 + 13, y, 146), (34, 14, 5))
                p.box("wall", (x1 + 13, y, 118), (34, 9, 4))
        for x, w in along(X, W, 17):
            for s in (-1, 1):
                k = r.random()
                if k < 0.5:
                    p.box(r.choice(["metal", "patch", "tread"]), (x, s * w * r.uniform(0.55, 0.80), r.uniform(40, 56)), (r.uniform(8, 22), r.uniform(10, 24), r.uniform(8, 20)), 0, r.uniform(0.7, 1))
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
    """A poor one, dying: racks piled past what the deck was made for, plates gone, cradles failing, the whole thing listing."""
    c = Fleet(9, False)
    r, p = c.r, Parts()
    c.stock([(int(b), int(f), 1.6) for b, f in ((3, 3), (4, 4), (6, 3), (6, 5), (4, 6), (3, 8), (7, 4), (5, 2), (5, 7), (3, 11), (8, 5))])
    c.keep("crawler", crawler())
    H = L_ / 2
    X, W = jag(r, -H, H, 64, 4, 0.12, 0.05)
    hull(p, X, W * 0.9, 19, 25, 0.9, 1.0, "dark", "dark")
    hull(p, X, W, 25, 40, 0.92, 1.0, "metal", "floor")
    armour(p, r, X, W, 25, 40, 0.92, 7.0, 0.30)
    galleries(p, r, X, W - 1.5, 40, 5.0, 2, 6.0)
    hull(p, X, W, 49, 50, 1.0, 1.0, "wall", "floor")
    Xi, Wi = jag(r, -H * 0.80, H * 0.66, 30, 2)
    c.terrace(p, X, W, 50, lambda x: float(np.interp(x, Xi, Wi, left=0, right=0)), lambda x, row: 3.4 + r.normal(0, 1.4), 0.05, 0.05, 9.5)
    galleries(p, r, Xi, Wi, 50, 5.5, 3, 6.0)
    hull(p, Xi, Wi, 65.5, 66.5, 1.0, 1.0, "wall", "floor")
    c.terrace(p, Xi, Wi, 66.5, lambda x: 0.0, lambda x, row: 5.0 + r.normal(0, 2.6), 0.05, 0.06, 9.5)
    blades(p, r, H * 0.74, 4, 50, 5, 44, 7)
    blades(p, r, -H * 0.10, -4, 66, 4, 52, 7)
    for x, w in along(X, W, 8):                                               # shacks, ropes and washing over the side
        for s in (-1, 1):
            for _ in range(2):
                if r.random() < 0.55:
                    p.box(r.choice(["patch", "clay", "wall", "metal"]), (x + r.uniform(-2, 2), s * (w + 1.8), r.uniform(28, 52)), (r.uniform(3, 7), r.uniform(3, 6), r.uniform(2.5, 5)), r.uniform(-0.12, 0.12))
            if r.random() < 0.3:
                p.box(r.choice(["cloth", "robe", "stripe"]), (x, s * (w + 4.4), r.uniform(32, 48)), (r.uniform(2, 5), 0.2, r.uniform(3, 7)))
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

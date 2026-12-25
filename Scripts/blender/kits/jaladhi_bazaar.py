"""The market in the cupped stone hand: one plank street of stalls from the wrist to the fingers, under paper fish and patched shade.

What they sell comes from the scripts and Docs/build/jaladhi-life.md: the morning's catch, rope and net, salvage from the drowned streets,
jars, cloth, bowls of something hot, and paper fish for the Tide Festival. The street runs along +y with its boards at z = 0.
"""
import math

import bpy
import numpy as np

import jaladhi_homes as JH
from homes_make import UP, Maker, move, rot

SILVER = [(0.42, 0.45, 0.46), (0.33, 0.38, 0.41), (0.50, 0.34, 0.28), (0.24, 0.31, 0.33)]


def catch(mk, r, p, yaw, k=0.36):
    """One fish on a board."""
    with mk.at(move(*p), rot(UP, yaw), rot((1, 0, 0), 90 + r.normal(0, 8))):
        a, x = np.linspace(0, 2 * np.pi, 13), np.linspace(0, 1, 11)
        w = np.sin(np.pi * np.clip(x * 0.95 + 0.03, 0, 1)) ** 0.75 * 0.17
        bow = 0.05 * np.sin(np.pi * x) * r.normal(0, 1)
        c = np.array(JH.pick(r, SILVER))
        P = np.array([np.stack([0 * a + k * (q - 0.5) * 1.6, k * (s_ * np.sin(a) + b), k * s_ * 0.45 * np.cos(a)], -1) for q, s_, b in zip(x, w, bow)])
        mk.grid("shell", P, (np.tile(c, (11, 13, 1)) * (0.75 + 0.55 * (np.sin(a) < 0))[None, :, None]).reshape(-1, 3))      # dark back, pale belly
        mk.grid("shell", np.array([[(0.74, 0.01, 0), (1.02, 0.16, 0.01)], [(0.76, 0, 0), (0.90, 0, 0)], [(0.74, -0.01, 0), (1.02, -0.16, -0.01)]]) * k, c * 0.7)
        mk.grid("shell", np.array([[(-0.1, 0.15, 0), (0.25, 0.13, 0)], [(0.02, 0.26, 0.01), (0.2, 0.17, 0.01)]]) * k, c * 0.6)


def table(mk, r, w, d=0.95, h=0.82, slope=0.12):
    col = JH.pick(r, JH.WOODS)
    for y in np.linspace(-d / 2, d / 2, 5):
        mk.plank("wood" if r.random() < 0.75 else "paint", (-w / 2 - r.uniform(0, 0.12), y, h + slope * y), (w / 2 + r.uniform(0, 0.12), y, h + slope * y), d / 5 * 1.03, 0.04, mk.vary(col if r.random() < 0.8 else JH.pick(r, JH.PAINTS)))
    for x in (-w / 2 + 0.15, w / 2 - 0.15):
        for y in (-d / 2 + 0.1, d / 2 - 0.1):
            mk.pole((x + r.normal(0, 0.04), y, 0), (x, y, h - 0.03), 0.045, col, 0.01, lash=False, n=6)
        mk.pole((x, -d / 2 + 0.1, 0.25), (x, d / 2 - 0.1, 0.55), 0.03, col, 0.01, lash=False, n=5)
    return lambda x, y: np.array([x, y, h + slope * y + 0.03])


def lamp(mk, r, p, k=1.0):
    """A diver's lamp in a wire cage."""
    with mk.at(move(*p), size(k)):
        mk.lathe("glow", [(0.001, -0.10), (0.06, -0.06), (0.075, 0.02), (0.045, 0.09), (0.001, 0.10)], JH.LAMP, 12)
        for z, q in ((-0.10, 0.05), (0.0, 0.095), (0.10, 0.06)):
            a = np.linspace(0, 2 * np.pi, 13)
            mk.tube("steel", np.stack([q * np.cos(a), q * np.sin(a), 0 * a + z], -1), 0.006, (0.3, 0.27, 0.22), 4, caps=False)
        mk.lathe("plate", [(0.07, 0.10), (0.09, 0.115), (0.03, 0.17), (0.02, 0.19)], JH.pick(r, JH.TINS), 12)


def size(k):
    m = np.eye(4) * k
    m[3, 3] = 1
    return m


def stall(mk, r, kind, w):
    """One stall, w metres of street, its keeper behind (+y), its customers in front (-y)."""
    hi, lo = r.uniform(2.9, 3.4), r.uniform(2.35, 2.65)
    f, b = -1.35 + r.normal(0, 0.12), 1.15
    P = [np.array(q, float) for q in ((-w / 2, f, lo + r.normal(0, 0.12)), (w / 2, f, lo + r.normal(0, 0.12)), (w / 2, b, hi + r.normal(0, 0.12)), (-w / 2, b, hi + r.normal(0, 0.12)))]
    for q in P:
        mk.pole((q[0] + r.normal(0, 0.06), q[1] + r.normal(0, 0.06), 0), q + [0, 0, 0.14], 0.055, JH.pick(r, JH.WOODS), 0.02, n=8)
    if r.random() < 0.30:
        JH.tin(mk, r, lambda u, v, P=P: (P[0] * ((1 - u) * (1 - v))[..., None] + P[1] * (u * (1 - v))[..., None] + P[2] * (u * v)[..., None] + P[3] * ((1 - u) * v)[..., None]) + UP * 0.05, 5, 3)
    else:
        c = JH.pick(r, JH.CLOTHS)
        E = [q + UP * 0.06 + (q - np.mean(P, 0)) * [0.12, 0.22, 0] for q in P]
        mk.cloth(E, c, 0.16, 20, 0.0, ((0.60, 0.53, 0.41), r.integers(5, 10)) if r.random() < 0.6 else None, 0.05)
        for i in range(int(w / 0.42)):                                                       # a scalloped edge that has been let down
            x0 = -w / 2 + i * 0.42
            mk.hang((x0, E[0][1], lo + 0.02), (x0 + 0.42, E[0][1], lo + 0.02), r.uniform(0.18, 0.32), mk.vary(c), n=5, folds=1, wind=0.03)
    lamp(mk, r, (r.uniform(-w * 0.3, w * 0.3), f + 0.25, lo - 0.35), 1.1)
    mk.rope((-w / 2, f, lo), (w / 2, f, lo), 0.08, 0.012)
    top = table(mk, r, w * 0.86)
    X = lambda: r.uniform(-w * 0.40, w * 0.40)  # noqa: E731
    if kind == "catch":
        for i in range(int(w * 9)):
            catch(mk, r, top(-w * 0.40 + w * 0.80 * ((i * 0.618) % 1), r.uniform(-0.36, 0.30)) + [0, 0, 0.05], 90 + r.normal(0, 14), r.uniform(0.28, 0.48))
        for x in np.linspace(-w * 0.38, w * 0.38, int(w * 2.2)):                         # drying, by the tail
            mk.rope((x, f + 0.12, lo - 0.02), (x, f + 0.12, lo - 0.22), 0, 0.006, n=3)
            with mk.at(move(x, f + 0.12, lo - 0.50), rot((0, 1, 0), 90)):
                catch(mk, r, (0, 0, 0), 0, r.uniform(0.3, 0.42))
        for _ in range(3):
            JH.basket(mk, r, (X(), -0.95 + r.normal(0, 0.1), 0.02), r.uniform(0.24, 0.34))
    elif kind == "jars":
        for i in range(int(w * 5)):
            JH.jar(mk, r, top(X(), r.uniform(-0.3, 0.3)), r.uniform(0.18, 0.42), JH.pick(r, [(0.42, 0.19, 0.10), (0.10, 0.24, 0.27), (0.45, 0.36, 0.24), (0.33, 0.10, 0.07)]))
        for i in range(int(w * 2)):
            JH.jar(mk, r, (X(), -0.95 + r.normal(0, 0.12), 0.02), r.uniform(0.45, 0.85))
    elif kind == "salvage":
        for i in range(int(w * 4)):                                                          # what divers bring up: portholes, wheels, pipe, plate
            p, k = top(X(), r.uniform(-0.3, 0.3)), r.uniform(0.12, 0.24)
            a = np.linspace(0, 2 * np.pi, 25)
            with mk.at(move(*(p + [0, 0, k if i % 2 else 0.03])), rot(r.normal(0, 1, 3), 20), rot((1, 0, 0), 78 if i % 2 else 0)):
                mk.tube("plate", np.stack([k * np.cos(a), k * np.sin(a), 0 * a], -1), k * 0.16, JH.pick(r, [(0.45, 0.33, 0.13), (0.30, 0.17, 0.10), (0.16, 0.30, 0.27)]), 8, caps=False)
                for j in range(int(r.integers(0, 5))):
                    b = j * np.pi / 4
                    mk.tube("plate", [(k * math.cos(b), k * math.sin(b), 0), (-k * math.cos(b), -k * math.sin(b), 0)], k * 0.07, (0.33, 0.24, 0.12), 6)
        for i in range(int(w * 2)):
            x = X()
            mk.tube("plate", [(x, -0.75, 0.02), (x + r.normal(0, 0.2), -0.42, r.uniform(0.9, 1.5))], r.uniform(0.03, 0.07), JH.pick(r, JH.TINS), 9)
        for x in np.linspace(-w * 0.36, w * 0.36, 5):
            mk.rope((x, f + 0.1, lo), (x, f + 0.1, lo - 0.45), 0, 0.006, n=3)
            with mk.at(move(x, f + 0.1, lo - 0.62)):
                mk.tube("steel", [(0, 0, 0.18), (0.01, 0, -0.16)], 0.018, (0.35, 0.33, 0.30), 6)
                mk.tube("steel", [(-0.09, 0, -0.16), (0.09, 0, -0.18)], 0.03, (0.32, 0.27, 0.22), 6)
    elif kind == "rope":
        for i in range(int(w * 3)):
            p, k = (top(X(), r.uniform(-0.25, 0.25)) if i % 2 else np.array([X(), -0.95, 0.04])), r.uniform(0.16, 0.30)
            a = np.linspace(0, 2 * np.pi * 7, 150)
            mk.tube("rope", np.stack([(k - 0.012 * np.sin(a / 7)) * np.cos(a), (k + 0.01) * np.sin(a), a / (2 * np.pi) * 0.032], -1) + p, 0.019, mk.vary(JH.pick(r, [(0.42, 0.29, 0.15), (0.30, 0.24, 0.17), (0.12, 0.22, 0.25)])), 6, caps=False)
        JH.net(mk, r, (-w * 0.45, f + 0.05, lo), (-w * 0.05, f + 0.05, lo), 1.3)
        JH.floats(mk, r, (w * 0.3, f + 0.1, lo - 0.5), 9, 0.10)
    elif kind == "cloth":
        for i in range(int(w * 4)):
            p = top(X(), r.uniform(-0.2, 0.2))
            c = mk.vary(JH.pick(r, JH.CLOTHS))
            mk.tube("cloth", [p + [-0.28, 0, 0.07 + 0.13 * (i % 3)], p + [0.28, 0.02, 0.07 + 0.13 * (i % 3)]], 0.07, c, 10)
        for x in np.linspace(-w * 0.42, w * 0.30, int(w * 1.3)):
            mk.hang((x, f + 0.05, lo - 0.03), (x + r.uniform(0.4, 0.7), f + 0.05, lo - 0.03), r.uniform(0.7, 1.5), mk.vary(JH.pick(r, JH.CLOTHS)), folds=3, wind=0.06)
    elif kind == "cook":
        for x, k in ((-w * 0.22, 0.34), (w * 0.16, 0.42)):
            with mk.at(move(*top(x, 0.0))):
                mk.lathe("plate", [(k * 0.5, 0), (k * 0.95, k * 0.25), (k, k * 0.8), (k * 1.08, k * 0.85), (k * 0.92, k * 0.82), (k * 0.9, k * 0.7), (0.001, k * 0.7)], JH.pick(r, JH.TINS), 26)
                mk.lathe("glow", [(k * 0.80, k * 0.715), (0.001, k * 0.72)], (0.75, 0.26, 0.07), 20)
        for i in range(int(w * 5)):
            with mk.at(move(*top(X(), -0.36 + r.normal(0, 0.03)))):
                mk.lathe("rough", [(0.035, 0), (0.085, 0.06), (0.078, 0.06), (0.001, 0.02)], mk.vary(JH.pick(r, JH.PAINTS)), 14)
        mk.tube("plate", [(w * 0.38, 0.3, 0.8), (w * 0.38, 0.3, 2.4), (w * 0.38, 0.75, 2.9), (w * 0.38, 0.8, 3.9)], 0.10, JH.pick(r, JH.TINS), 12)
        for x in np.linspace(-w * 0.36, w * 0.36, 4):                                         # stools
            with mk.at(move(x, -1.15 + r.normal(0, 0.08), 0)):
                mk.lathe("wood", [(0.15, 0.40), (0.17, 0.43), (0.16, 0.46), (0.001, 0.465)], JH.pick(r, JH.WOODS), 14)
                for b in (0.3, 2.4, 4.5):
                    mk.pole((0.17 * math.cos(b), 0.17 * math.sin(b), 0), (0.10 * math.cos(b), 0.10 * math.sin(b), 0.42), 0.02, JH.pick(r, JH.WOODS), 0.0, lash=False, n=5)
    elif kind == "greens":
        for i in range(int(w * 2.2)):
            p = top(-w * 0.38 + 0.44 * i, r.uniform(-0.12, 0.12))
            JH.basket(mk, r, p, 0.21)
            c = JH.pick(r, [(0.52, 0.20, 0.05), (0.16, 0.26, 0.07), (0.45, 0.33, 0.08), (0.40, 0.07, 0.06), (0.24, 0.10, 0.22)])
            for _ in range(26):
                a, q = r.uniform(0, 6.28), 0.17 * math.sqrt(r.random())
                k = r.uniform(0.035, 0.055)
                with mk.at(move(*(p + [q * math.cos(a), q * math.sin(a), 0.21 + 0.09 * (1 - q / 0.17) + r.uniform(0, 0.03)]))):
                    mk.lathe("rough", [(0.001, -k), (k * 0.8, -k * 0.6), (k, 0), (k * 0.8, k * 0.6), (0.001, k)], mk.vary(c, 0.2), 9)
    else:                                                                                     # paper fish, finished and half made
        for i in range(int(w * 6)):
            JH.fish(mk, r, (X(), r.uniform(f + 0.1, 0.7), r.uniform(1.75, lo - 0.25)), r.uniform(0.16, 0.36), yaw=r.uniform(0, 360))
        for i in range(int(w * 3)):
            JH.fish(mk, r, top(X(), r.uniform(-0.3, 0.3)) + [0, 0, 0.10], r.uniform(0.14, 0.2), yaw=r.uniform(0, 360))
    for _ in range(int(r.integers(1, 4))):                                                    # what never found a shelf
        q = (X(), 0.85 + r.normal(0, 0.1), 0.02)
        JH.jar(mk, r, q, r.uniform(0.4, 0.8)) if r.random() < 0.5 else JH.basket(mk, r, q, r.uniform(0.25, 0.4))


DYES = [(0.30, 0.105, 0.055), (0.34, 0.215, 0.075), (0.065, 0.20, 0.185), (0.42, 0.36, 0.27), (0.075, 0.115, 0.23), (0.27, 0.060, 0.070), (0.17, 0.17, 0.085), (0.13, 0.12, 0.11)]


def many(cast, r):
    """The same townspeople in other people's clothes: each comes back in four sets, jacket and trousers dyed apart and faded alike."""
    out = {}
    for k, me in cast.items():
        cloth = [i for i, m in enumerate(me.materials) if m and "Canvas" in m.name]
        n = len(me.polygons)
        mi, lt, vi = np.empty(n, np.int32), np.empty(n, np.int32), np.empty(len(me.loops), np.int32)
        me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("loop_total", lt), me.loops.foreach_get("vertex_index", vi)
        v = np.unique(vi[np.repeat(np.isin(mi, cloth), lt)])
        c, co = np.empty(len(me.vertices) * 4, np.float32), np.empty(len(me.vertices) * 3, np.float32)
        me.attributes["Col"].data.foreach_get("color", c), me.vertices.foreach_get("co", co)
        c, z = c.reshape(-1, 4), co.reshape(-1, 3)[v, 2]
        waist = z.min() + (0.50 if "crouch" in k or "sit" in k else 0.56) * np.ptp(z)
        for j in range(4):
            m2, d = me.copy(), c.copy()
            for on in (z > waist, z <= waist):
                q = d[v[on], :3]
                f = q.mean(1, keepdims=True) / max(float(q.mean()), 1e-4)
                d[v[on], :3] = np.clip(np.array(DYES[int(r.integers(len(DYES)))]) * r.uniform(0.75, 1.1) * np.clip(f, 0.45, 1.8), 0, 0.7)
            m2.attributes["Col"].data.foreach_set("color", d.ravel())
            out[f"{k.split('.')[0]}_{j}"] = m2
    return out


ORDER = ["catch", "salvage", "cloth", "fish", "jars", "greens", "cook", "rope"]


def street(mats, cast, at, yaw, length=50.0, seed=7, put=None):
    """The whole street, `length` metres from the wrist to the foot of the fingers. put(kind, seed, local place, yaw) sets a home behind it."""
    r = np.random.default_rng(seed)
    cast = many(cast, r)
    root = bpy.data.objects.new("bazaar", None)
    bpy.context.scene.collection.objects.link(root)
    bend = lambda y: 1.5 * math.sin(y / 15.0) + 0.5 * math.sin(y / 6.0 + 1)  # noqa: E731
    rise = lambda y: 0.30 * math.floor(max(0, y - 9) / 11.0)  # noqa: E731
    made = []

    def finish(mk, name):
        o = mk.build(name, mats)
        o.parent = root
        made.append(o)
        return o
    mk = Maker(seed)
    y = -5.0
    while y < length:                                                                          # the boards, in lengths, stepping up toward the fingers
        n = 5.5
        yc = y + n / 2
        with mk.at(move(bend(yc), yc, rise(yc)), rot(UP, 90 + math.degrees(math.atan(0.1 * math.cos(yc / 15.0))))):
            JH.deck(mk, mk.r, -n / 2 - 0.1, n / 2 + 0.1, -4.6, 4.6, 0.0, 0.0, 2.6, coral=False)
        y += n
    finish(mk, "bazaar_boards")
    k = 0
    for side in (-1, 1):
        y = 1.2 if side < 0 else 2.6
        while y < length - 3:
            w = r.uniform(3.0, 4.6)
            mk = Maker(seed * 100 + k)
            mk.fine = 2.0
            yc = y + w / 2
            stall(mk, mk.r, ORDER[(k * 3 + (side > 0) * 5) % 8], w)
            o = finish(mk, f"bazaar_stall{k}")
            o.location, o.rotation_euler = (bend(yc) + side * (3.35 + r.uniform(0, 0.35)), yc, rise(yc)), (0, 0, -side * math.pi / 2 + r.normal(0, 0.05))
            if r.random() < 0.8:
                ps = ["talk", "stand", "shade", "crouch"]
                _one(cast, root, ps[int(r.integers(3))], (bend(yc) + side * 4.25, yc + r.uniform(-0.8, 0.8), rise(yc)), -side * math.pi / 2 + r.normal(0, 0.4), r)      # the keeper
            for _ in range(int(r.integers(0, 3)) if yc > 5.5 else 0):                             # and customers
                _one(cast, root, str(r.choice(["talk", "stand", "crouch", "talk"])), (bend(yc) + side * 2.0 + r.normal(0, 0.15), yc + r.uniform(-w / 2, w / 2), rise(yc)), side * math.pi / 2 + r.normal(0, 0.5), r)
            k += 1
            y += w + (r.uniform(0.15, 0.6) if r.random() < 0.8 else 1.8)
    for _ in range(int(length * 1.1)):                                                         # the crowd in between
        yc = 9.5 + (length - 11.5) * r.random() ** 1.15
        _one(cast, root, str(r.choice(["walk", "stride", "walk", "haul", "talk", "stand"])), (bend(yc) + r.normal(0, 0.85), yc, rise(yc)), (0 if r.random() < 0.5 else math.pi) + r.normal(0, 0.3), r)
    # overhead: ropes from side to side, paper fish, patched shade, washing
    mk = Maker(seed + 1)
    mk.fine = 2.0
    for y in np.arange(3.0, length, 2.6):
        z0, z1 = rise(y) + r.uniform(3.7, 5.4), rise(y) + r.uniform(3.7, 5.6)
        a, b = np.array([bend(y) - 5.2, y + r.normal(0, 0.8), z0]), np.array([bend(y) + 5.2, y + r.normal(0, 0.8), z1])
        sag = r.uniform(0.5, 1.0)
        mk.rope(a, b, sag, 0.014, n=26)
        q = r.random()
        if q < 0.66 or (q < 0.86 and y <= 13):
            for t in np.linspace(0.1, 0.9, int(r.integers(5, 9))):
                JH.fish(mk, r, a + (b - a) * t - UP * (4 * sag * t * (1 - t) + 0.34), r.uniform(0.18, 0.42), yaw=r.uniform(-60, 60))
        elif q < 0.86 and y > 13:                                              # washing only where it doesn't hide the fingers
            JH.washing(mk, r, a + (b - a) * 0.15 - UP * sag * 0.5, b - (b - a) * 0.15 - UP * sag * 0.5, sag=0.2)
        else:
            c = JH.pick(r, JH.CLOTHS)
            mk.cloth([a, a + (b - a) * 0.62 - UP * 0.4, a + (b - a) * 0.62 + [0, 2.6, -0.3], a + [0, 2.6, 0.1]], c, 0.35, 22, 0, ((0.58, 0.52, 0.42), 7))
    finish(mk, "bazaar_overhead")
    for y in np.arange(4.0, length, 5.0):                                                       # the light of all those lamps
        ld = bpy.data.lights.new("bazaar_lamp", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 420, (1.0, 0.52, 0.20), 0.35
        o = bpy.data.objects.new("bazaar_lamp", ld)
        o.location, o.parent = (bend(y) + (2.4 if int(y) % 2 else -2.4), y, rise(y) + 2.9), root
        bpy.context.scene.collection.objects.link(o)
    if put:                                                                                     # homes shoulder to shoulder behind the stalls, two high
        j = 0
        for side in (-1, 1):
            y = 1.0
            while y < length - 2:
                put(root, (bend(y) + side * (8.6 + r.uniform(0, 0.9)), y, rise(y) + r.uniform(-0.2, 0.5)), -side * math.pi / 2 + r.normal(0, 0.18), r, 0)
                if r.random() < 0.75:
                    put(root, (bend(y) + side * (10.4 + r.uniform(0, 1.5)), y + r.uniform(-1, 1), rise(y) + r.uniform(3.9, 5.2)), -side * math.pi / 2 + r.normal(0, 0.3), r, 1)
                y += r.uniform(5.2, 7.0)
                j += 1
    root.location, root.rotation_euler = at, (0, 0, yaw)
    return root


def _one(cast, root, pose, at, yaw, r):
    ks = [k for k in cast if k.split("_")[2].split(".")[0] == pose]
    o = bpy.data.objects.new("bazaar_folk", cast[ks[int(r.integers(len(ks)))]])
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = [float(q) for q in at], (0, 0, float(yaw)), root

"""The town at its real size: thousands of homes climbing the kings (jaladhi_big.py), district over district.

What people live in and do comes from the chapter scripts, listed in Docs/build/jaladhi-life.md: tin roofs, smoke from breakfast fires,
washing on the bridges, ladders bolted into stone, a crown "like a hat made of homes", paper fish for the Tide Festival.
Homes stay the size people need. Bigger buildings follow the rulebook's own Jaladhi forms: low scallop-ribbed domes with an open eye,
round arches, ribbed columns, wave parapets.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import fh_common as fh
import jaladhi_big as B
import jaladhi_look as L
import jaladhi_street as S
import jaladhi_town as T
import king_kit as K
import town_parts as P
from town_mesh import MB, sheet, rod, vary

PLASTER = [(0.62, 0.57, 0.47), (0.55, 0.46, 0.33), (0.47, 0.52, 0.50), (0.60, 0.42, 0.30), (0.42, 0.50, 0.55), (0.66, 0.62, 0.55), (0.52, 0.34, 0.25)]


# ---------------------------------------------------------------------------- bigger buildings
def scallop(k, c, r, h, n=14, col=S.WHITE, seed=0):
    """A low dome ribbed like a shell, with an open eye at the top."""
    a = np.linspace(0, 2 * math.pi, n * 6 + 1)
    rib = 1 + 0.05 * np.abs(np.cos(a * n / 2)) ** 0.7
    q = np.linspace(0, 1.32, 12)
    k.sheet(np.array([np.stack([c[0] + r * math.cos(x) * rib * np.cos(a), c[1] + r * math.cos(x) * rib * np.sin(a), c[2] + h * math.sin(x) + 0 * a], -1) for x in q]), col, 0.0, vary=0.1)
    k.lathe((c[0], c[1], c[2] + h * math.sin(1.32)), [(r * 0.25, -0.05), (r * 0.31, 0.05), (r * 0.30, 0.25), (r * 0.22, 0.25), (r * 0.20, -0.3)], S.GOLD, 0.6, 24)


def hall(seed, w, d, storeys, dome=True):
    """A plastered house of the older sort: round-arched openings, a balcony with a wave parapet, a shell dome, and salvage patched over all of it."""
    rng = np.random.default_rng(seed)
    k, lit = S.Kit(), S.Kit()
    col = PLASTER[seed % len(PLASTER)]
    z = -9.0
    H = 3.3
    k.block((0, 0, z / 2), (w * 0.98, d * 0.98, -z), tuple(0.72 * c for c in col), 0, bev=0.2)
    for s in range(storeys):
        f = 1 - 0.10 * s * rng.uniform(0.4, 1.4)
        ww, dd = w * f, d * f
        z0 = s * H
        k.block((0, 0, z0 + H / 2), (ww, dd, H), tuple(np.array(col) * rng.uniform(0.85, 1.1)), 0, bev=0.12)
        k.block((0, 0, z0 + H), (ww + 0.9, dd + 0.9, 0.22), tuple(0.8 * c for c in col), 0, bev=0.05)
        for ax, n_, half, dep in ((0, max(2, int(ww / 2.1)), ww / 2, dd / 2), (1, max(2, int(dd / 2.1)), dd / 2, ww / 2)):
            for sgn in (-1, 1):
                for i in range(n_):
                    if rng.random() < 0.12:
                        continue
                    u = -half + (i + 0.5) * 2 * half / n_
                    a = np.linspace(0, math.pi, 8)
                    tall = 1.35 if rng.random() < 0.25 else 0.75
                    pr = np.concatenate([[[0.42, -tall]], np.stack([0.42 * np.cos(a), 0.42 * np.sin(a)], -1), [[-0.42, -tall]]])
                    zc = z0 + 1.95
                    pt = lambda o, pr=pr, u=u, zc=zc: np.stack([u + pr[:, 0], np.full(len(pr), sgn * (dep + o)), zc + pr[:, 1]], -1) if ax == 0 else np.stack([np.full(len(pr), sgn * (dep + o)), u + pr[:, 0], zc + pr[:, 1]], -1)  # noqa: E731
                    p = pt(0.03)
                    (lit if rng.random() < 0.34 else k).sheet(np.array([p, p.mean(0) + 0 * p]), (0.03, 0.035, 0.04))
                    k.pipe(pt(0.05), 0.09, tuple(1.15 * c for c in col), 0, 5)
        # a wave parapet, and tubs, tanks and awnings on it
        a = np.linspace(0, 2 * math.pi, 90)
        ex = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.2 * (ww / 2 + 0.42), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.2 * (dd / 2 + 0.42)
        wave = 0.62 + 0.16 * np.sin(a * 14)
        k.sheet(np.array([np.stack([ex[0], ex[1], z0 + H + 0.1 + 0 * a], -1), np.stack([ex[0], ex[1], z0 + H + 0.1 + wave], -1)]), tuple(1.05 * c for c in col), thick=0.12)
        if rng.random() < 0.6:
            c = T.CLOTH[rng.integers(len(T.CLOTH))]
            x0, wd = rng.uniform(-ww / 2, 0), rng.uniform(2, ww / 2 + 1)
            k.sheet(np.array([[(x0 + wd * i / 6, -dd / 2 - 0.3 - 1.9 * j / 4, z0 + H - 0.25 - 0.8 * j / 4 - 0.18 * math.sin(math.pi * i / 6)) for i in range(7)] for j in range(5)]), c, thick=0.03)
    z1 = storeys * H + 0.1
    ww, dd = w * (1 - 0.1 * storeys), d * (1 - 0.1 * storeys)
    if dome:
        r = min(ww, dd) * 0.46
        k.lathe((0, 0, z1), [(r * 1.02, 0), (r * 1.02, 0.9), (r * 1.1, 0.95), (r * 1.1, 1.2), (r, 1.25)], tuple(1.05 * c for c in col), 0, 36)
        scallop(k, (0, 0, z1 + 1.2), r, r * 0.62, seed=seed, col=(0.24, 0.40, 0.40) if seed % 2 else (0.58, 0.55, 0.47))
    else:
        for _ in range(3):
            k.lathe((rng.uniform(-ww / 3, ww / 3), rng.uniform(-dd / 3, dd / 3), z1), [(0.02, 0), (0.7, 0), (0.7, 1.5), (0.4, 1.75), (0.02, 1.8)], (0.20, 0.17, 0.14) if rng.random() < 0.5 else (0.10, 0.22, 0.30), 0.3, 14)
        k.pipe([(ww / 3, dd / 3, z1), (ww / 3, dd / 3, z1 + 4.6)], 0.06, (0.35, 0.26, 0.17), 0, 5)
    return k, lit


def tower(seed, levels):
    """Rooms piled on rooms, each a little out of true, with a water tank and a mast on top: how a crown grows upward."""
    rng = random.Random(seed)
    mb = MB()
    z, x, y = 0.0, 0.0, 0.0
    T.stilts(mb, rng, 2.2, 2.2, 14.0)
    for s in range(levels):
        nx, ny = rng.choice([(2, 2), (2, 1), (1, 2), (2, 2)]) if s else (2, 2)
        M = T_(x, y, z)
        sub = MB()
        P.deck(sub, rng, 2 * nx + 1.6, 2 * ny + 1.6, bearers=False)
        T.room(sub, rng, nx, ny, 0.0, door=s % 2 == 0)
        if s == levels - 1:
            T.roof(sub, rng, nx, ny, P.WALL_H, rng.choice(["gable", "vault", "shed"]))
        merge(mb, sub, M)
        z += P.WALL_H + 0.3
        x, y = x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(mb, "wood", vary((0.38, 0.28, 0.18), rng), (sx * 2.6, sy * 2.6, -8), (sx * 2.6 + x, sy * 2.6 + y, z + rng.uniform(0, 3)), 0.09, n=5)
    c = rng.choice(T.CLOTH)
    sheet(mb, "sailcloth", c, [[(x + 2.7 + 0.1 * math.sin(j), y - 0.6 + 1.2 * i / 4, z - 1 - 5.0 * j / 8) for i in range(5)] for j in range(9)], thick=0.01, up=(1, 0, 0))
    return mb


def T_(x, y, z):
    from town_mesh import T as tr
    return tr(x, y, z)


def merge(mb, sub, M):
    """Put one mesh builder inside another, moved by M."""
    ob = sub.build("tmp")
    ob.matrix_world = M
    PARTS.setdefault(id(mb), []).append(ob)


PARTS = {}


def finish(mb, name):
    """Build a mesh builder with everything merged into it."""
    obs = [mb.build(name)] + PARTS.pop(id(mb), [])
    if len(obs) > 1:
        bpy.context.view_layer.update()
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
    return obs[0]


def lamps_in(name, ob, n, seed, r=3.2, z=(0.6, 2.2)):
    """Small lit windows on a home: people are in."""
    rng = np.random.default_rng(seed)
    b = K.Bag()
    vs = np.array([v.co for v in ob.data.vertices])
    for _ in range(n):
        ax = rng.integers(0, 4)
        lo, hi = vs[vs[:, 2] > 0.4].min(0), vs[vs[:, 2] > 0.4].max(0)
        w, h, zc = rng.uniform(0.35, 0.6), rng.uniform(0.4, 0.8), rng.uniform(*z)
        u = rng.uniform(-1.2, 1.2)
        d = 2.06 if ax < 2 else 2.06
        q = np.array([[u - w / 2, 0, zc - h / 2], [u + w / 2, 0, zc - h / 2], [u + w / 2, 0, zc + h / 2], [u - w / 2, 0, zc + h / 2]])
        q[:, 1] = -d
        q = q @ K.rot((0, 0, 1), 90 * ax).T
        b.add(q, [[0, 1, 2, 3]])
        del lo, hi
    T.keep(name, b.build(name, bpy.data.materials.get("JAL_HomeLight") or S.glow("JAL_HomeLight", (1.0, 0.50, 0.16), 16.0)))


def library(log):
    """Every kind of building and dressing, made once and used thousands of times."""
    T.library()
    for i in range(10):  # windows for the timber houses
        lamps_in(f"lit{i}", type("o", (), {"data": T.LIB[f"house{i}s"]}), 2 + i % 3, 50 + i)
    m = S.drowned("JAL_Plaster")
    aged = bpy.data.materials.new("JAL_CityPlaster")
    aged.use_nodes = True
    n = L.N(aged.node_tree)
    b = aged.node_tree.nodes["Principled BSDF"]
    aged.node_tree.links.new(n("ShaderNodeVertexColor", layer_name="Col").outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    L.weather(aged, 0.75, rust=True, scale=0.8, bump=0.4)
    bpy.data.materials.remove(m)
    for i, (w, d, st, dm) in enumerate(((9, 8, 2, True), (12, 9, 3, False), (7, 7, 3, True), (14, 11, 2, True), (8, 10, 4, False), (10, 10, 3, True), (6, 6, 5, False), (16, 9, 2, False))):
        k, lit = hall(600 + i, w, d, st, dm)
        T.keep(f"hall{i}", k.ob("h", aged))
        if lit.v:
            T.keep(f"hall{i}_b", lit.ob("h", bpy.data.materials["JAL_HomeLight"]))
    for i in range(5):
        mb = tower(700 + i, 3 + i)
        T.keep(f"tower{i}", finish(mb, "t"))
    b = K.Bag()
    at = []
    for i in range(4):  # smoke
        rng = np.random.default_rng(i)
        t = np.linspace(0, 1, 26)
        cx, cy = 14 * t ** 1.4 + 1.2 * np.sin(6 * t + i) * t, 1.5 * np.cos(5 * t + i) * t
        wd = 0.5 + 7.5 * t ** 0.8
        b, at = K.Bag(), []
        for ang in (0, 0.9):
            b.grid(np.array([[[cx[j] + wd[j] * (u / 8 - 0.5) * math.cos(ang), cy[j] + wd[j] * (u / 8 - 0.5) * math.sin(ang), 30 * t[j]] for u in range(9)] for j in range(26)]))
            at += [[u / 8, t[j], 1] for j in range(26) for u in range(9)]
        o = b.build("smoke", bpy.data.materials.get("JAL_Smoke") or L.smoke())
        o.data.attributes.new("shaft", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(at, np.float32).ravel())
        T.keep(f"smoke{i}", o)
        del rng
    folk()
    log("city library", len(T.LIB))


def folk():
    """Townspeople on ordinary bodies, in deck coats, dive suits and working clothes, no two alike."""
    import jaladhi_folk as F
    rng = random.Random(4)
    poses = dict(T.POSES)
    for p, ps in poses.items():
        for i in range(5):
            nm = f"folk_{p}_{i}"
            body = "woman" if i % 2 else "man"
            suit = rng.choice([None, None, "neela", "navy", "teal"]) if p != "swim" else "navy"
            F.person(nm, body, 1.6 + 0.12 * rng.random(), {k: v for k, v in ps.items() if k != "drop"}, suit=suit, wear=rng.randrange(6), skin=rng.randrange(3), curls=60, curl_len=0.05 + 0.09 * (i % 2), seed=i)
            o = bpy.data.objects[nm]
            if ps.get("drop"):
                v, _ = K.arrays(o)
                o.data.vertices.foreach_set("co", (v - np.array([0, 0, ps["drop"]], np.float32)).ravel())
            T.keep(nm, o)
            if nm not in T.FOLK:
                T.FOLK.append(nm)


# ---------------------------------------------------------------------------- climbing the kings
class Stone:
    """The carved kings as one thing to cast rays at."""

    def __init__(self, obs):
        v, f, n = [], [], 0
        for o in obs:
            me = o.data
            p, _ = K.arrays(o)
            li = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", li)
            st = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_start", st)
            q = np.column_stack([li[st], li[st + 1], li[st + 2]])
            tot = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_total", tot)
            four = tot == 4
            q2 = np.column_stack([li[st[four]], li[st[four] + 2], li[st[four] + 3]])
            v.append(p)
            f += [q + n, q2 + n]
            n += len(p)
        self.v = np.concatenate(v)
        self.t = BVHTree.FromPolygons(self.v.tolist(), np.concatenate(f).tolist())

    def ray(self, o, d, far=400.0):
        p, n, _, dist = self.t.ray_cast(Vector(o), Vector(d).normalized(), far)
        if p is None:
            return None
        return np.array(p), np.array(n) * (1 if n.dot(Vector(d)) < 0 else -1), dist


class Town:
    def __init__(self, stone, seed=21):
        self.s, self.rng, self.cells, self.homes, self.n = stone, random.Random(seed), {}, [], 0

    def free(self, p, r):
        c = tuple(int(math.floor(q / 9)) for q in p)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    for q in self.cells.get((c[0] + i, c[1] + j, c[2] + k), ()):
                        if (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (1.25 * (p[2] - q[2])) ** 2 < (r + q[3]) ** 2:
                            return False
        self.cells.setdefault(c, []).append((*p, r))
        return True

    def home(self, p, yaw, kind=None, s=1.0):
        """One building at p: kind 'house', 'hall', 'tower' or 'stage'."""
        r = self.rng
        kind = kind or "house"
        if kind == "house":
            i = r.randrange(10)
            T.put(f"house{i}s", p, yaw, s * r.uniform(0.92, 1.08), "homes")
            if r.random() < 0.55:
                T.put(f"lit{i}", p, yaw, s, "homes")
        elif kind == "hall":
            i = r.randrange(8)
            T.put(f"hall{i}", p, yaw, s, "homes")
            if f"hall{i}_b" in T.LIB:
                T.put(f"hall{i}_b", p, yaw, s, "homes")
        elif kind == "tower":
            T.put(f"tower{r.randrange(5)}", p, yaw, s, "homes")
        else:
            T.put(f"scaffold{r.randrange(5)}", p, yaw, s, "homes")
        self.homes.append((np.array(p, float), yaw, kind))
        self.n += 1


def climb(town, king, inf, count=(900, 900), crown=True, face=(0, -1)):
    """Fill one king: a hill of homes on his crown, districts down his hair, collar, shoulders and arms. Bare stone is left between
    districts, and his face is left alone."""
    r, st = town.rng, town.s
    cc, (ax, ay) = inf["crown_c"], inf["crown_r"]
    cx, cy = inf["c"][:2]
    hill = 74.0
    f = math.radians(K.HEADS[king][1])   # which way he looks
    fx, fy = math.sin(f), -math.cos(f)

    def bare(p, wide=-0.45):
        """His face, ears and throat stay stone."""
        dx, dy = p[0] - cc[0], p[1] - cc[1]
        c_ = (dx * fx + dy * fy) / max(1e-6, math.hypot(dx, dy))
        return p[2] > 54 and math.hypot(dx, dy) < 74 and c_ > wide
    if crown:  # the crown town, stacked like a hill: halls and towers near the top, houses on every edge
        for ring in range(12):
            q = 1 - ring / 12
            h = hill * (1 - q ** 1.25) + 3
            n = max(4, int(2 * math.pi * 44 * q / 6.0))
            for i in range(n):
                a = 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / n
                p = cc + np.array([math.cos(a) * ax * 0.98 * q, math.sin(a) * ay * 0.95 * q, h * r.uniform(0.86, 1.10) + r.uniform(-1.5, 1.5)])
                k = r.random()
                kind = "tower" if k < 0.20 else "hall" if k < 0.42 else "stage" if k < 0.50 else "house"
                if town.free(p, 2.7):
                    town.home(p, a + math.pi / 2 + r.uniform(-0.3, 0.3), kind, 1.0)
        for i in range(260):  # and hanging off the crown's rim, outside
            a = r.uniform(0, 2 * math.pi)
            d = np.array([-math.cos(a), -math.sin(a), 0])
            z = cc[2] + r.uniform(-16, 6)
            h = st.ray([cc[0] - d[0] * 110, cc[1] - d[1] * 110, z], d, 120)
            if h is None or (z < cc[2] - 4 and bare(h[0], 0.2)):
                continue
            p = h[0] - d * 2.4
            if town.free(p, 3.0):
                town.home(p, a + math.pi / 2, r.choice(["house", "house", "stage"]))
    # ledges: anything that faces up enough, clustered into districts by a slow noise
    dist = lambda p: K.fbm(np.array([[p[0] / 38, p[1] / 38, p[2] / 26]]), 3, 5)[0]  # noqa: E731
    made = 0
    for _ in range(count[0] * 14):
        x, y = cx + r.uniform(-215, 215), cy + r.uniform(-100, 95)
        h = st.ray([x, y, 420], (0, 0, -1), 420)
        if h is None or h[0][2] < 4 or h[1][2] < 0.30:
            continue
        p = h[0]
        if p[2] > cc[2] - 14 or bare(p):
            continue
        if dist(p) < -0.06 + 0.25 * (r.random() - 0.5):
            continue
        k = r.random()
        kind = "hall" if k < 0.24 else "tower" if k < 0.34 else "house"
        q = p + [0, 0, 1.6 if kind != "hall" else 1.0]
        if town.free(q, 3.3 if kind == "house" else 4.6):
            a = math.atan2(h[1][1], h[1][0]) + math.pi / 2
            town.home(q, a + r.uniform(-0.3, 0.3), kind)
            made += 1
            for up in range(1, 3):  # rooms on rooms
                if kind == "house" and r.random() < 0.5 and town.free(q + [0, 0, 5.4 * up], 3.0):
                    town.home(q + np.array([r.uniform(-1, 1), r.uniform(-1, 1), 5.4 * up]), a + r.uniform(-0.3, 0.3), "house", 0.92)
                else:
                    break
        if made >= count[0]:
            break
    # flanks: staging and houses held to the steep stone, over water and under his hair
    side = 0
    for _ in range(count[1] * 12):
        a = r.uniform(0, 2 * math.pi)
        z = r.uniform(3, 150) ** 1.0
        d = np.array([-math.cos(a), -math.sin(a), 0])
        h = st.ray([cx - d[0] * 260, cy - d[1] * 260, z], d, 280)
        if h is None:
            continue
        p = h[0]
        if bare(p) or dist(p) < 0.0:
            continue
        q = p + h[1] * 2.0
        if town.free(q, 3.2):
            yaw = math.atan2(h[1][1], h[1][0]) + math.pi / 2
            town.home(q, yaw + r.uniform(-0.15, 0.15), "stage" if r.random() < 0.38 else "house")
            side += 1
        if side >= count[1]:
            break
    return made, side


def shore(town, spots, n, z=(2.6, 4.6)):
    """Stilt streets on the water at the kings' feet: spots are (x, y, reach)."""
    r = town.rng
    for _ in range(n):
        x0, y0, rad = r.choice(spots)
        a = r.uniform(0, 2 * math.pi)
        q = rad * math.sqrt(r.random())
        p = (x0 + q * math.cos(a), y0 + q * math.sin(a), r.uniform(*z))
        h = town.s.ray([p[0], p[1], 60], (0, 0, -1), 60.5)
        if h is not None or not town.free(p, 3.4):
            continue
        yaw = round(r.uniform(0, 4)) * math.pi / 2 + r.uniform(-0.15, 0.15)
        if r.random() < 0.16:
            i = r.randrange(8)
            T.put(f"hall{i}", (p[0], p[1], 2.4), yaw, 0.9, "homes")
            if f"hall{i}_b" in T.LIB:
                T.put(f"hall{i}_b", (p[0], p[1], 2.4), yaw, 0.9, "homes")
        else:
            i = r.randrange(10)
            T.put(f"house{i}w", p, yaw, 1.0, "homes")
            if r.random() < 0.6:
                T.put(f"lit{i}", p, yaw, 1.0, "homes")
        town.homes.append((np.array(p), yaw, "house"))
        town.n += 1


def life(town, people=1500, strings=700, fires=60):
    """People on the decks; washing, paper fish and lanterns from home to home; breakfast smoke."""
    r = town.rng
    hs = [h for h in town.homes if h[2] == "house"]
    for p, yaw, _ in r.sample(hs, min(len(hs), people)):
        f = Vector((r.uniform(-1.8, 1.8), -2.75, 0.02))
        f.rotate(__import__("mathutils").Matrix.Rotation(yaw, 3, "Z"))
        T.folk(r, Vector(p) + f)
    grid = {}
    for p, _, _ in town.homes:
        grid.setdefault((int(p[0] // 24), int(p[1] // 24), int(p[2] // 24)), []).append(p)
    for p, _, _ in r.sample(town.homes, min(len(town.homes), strings)):
        c = [int(q // 24) for q in p]
        near = [q for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) for q in grid.get((c[0] + i, c[1] + j, c[2] + k), ()) if 8 < np.linalg.norm(q - p) < 30 and abs(q[2] - p[2]) < 9]
        if near:
            line(p + [0, 0, 4.0], r.choice(near) + np.array([0, 0, 4.0]), r)
    for p, _, _ in r.sample(town.homes, min(len(town.homes), fires)):
        T.put(f"smoke{r.randrange(4)}", p + [0, 0, 3.5], r.uniform(-0.5, 0.5), r.uniform(0.6, 1.5), "smoke")


def line(a, b, r, kind=None):
    d = np.asarray(b, float) - a
    ln = np.linalg.norm(d)
    nm, base = kind or r.choice([("bunting", 14.0), ("bunting", 14.0), ("washing", 9.0), ("washing", 9.0), ("lanterns", 10.0)])
    o = T.put(nm, a, 0, (ln / base, 1.3, 1.3), "lines")
    o.rotation_euler = (0, -math.asin(d[2] / ln), math.atan2(d[1], d[0]))


def bridge(a, b, sag, w=1.6, seed=1):
    """A rope bridge from stone to stone."""
    a, b = Vector(a), Vector(b)
    d = b - a
    mb = MB()
    P.rope_bridge(mb, random.Random(seed), math.hypot(d.x, d.y), sag, w=w, dz=d.z, washing=False, chamfer=0.0)
    o = mb.build("rope_bridge", T.coll("lines"))
    o.location, o.rotation_euler = a, (0, 0, math.atan2(d.y, d.x))
    r = random.Random(seed + 5)
    for _ in range(int(d.length / 6)):
        t = r.uniform(0.04, 0.96)
        p = a.lerp(b, t) - Vector((0, 0, 4 * sag * t * (1 - t)))
        T.folk(r, p, math.atan2(d.y, d.x) + r.choice([1, -1]) * math.pi / 2, ("walk", "carry", "walk", "talk"))
    for t0 in np.arange(0.06, 0.9, 0.17):  # washing hung along it
        p, q = (a.lerp(b, t) - Vector((0, 0, 4 * sag * t * (1 - t) - 0.2)) for t in (t0, t0 + 0.12))
        line(np.array(p), np.array(q), r, ("washing", 9.0) if r.random() < 0.7 else ("bunting", 14.0))


def bigtent(seed, r=9.0, h=5.5, n=10):
    """A great sailcloth canopy on a mast, pieced from old sails, its edge scalloped and roped down."""
    rng = random.Random(seed)
    mb = MB()
    cs = rng.sample([(0.78, 0.50, 0.20), (0.62, 0.20, 0.10), (0.80, 0.70, 0.50), (0.15, 0.24, 0.42), (0.72, 0.36, 0.14)], 3)
    m = n * 6
    g = []
    for j in range(9):
        q = j / 8
        row = []
        for i in range(m + 1):
            a = 2 * math.pi * i / m
            sag = abs(math.sin(a * n / 2)) ** 0.8
            rr = r * q * (1 - 0.10 * q * (1 - sag) * 1.2)
            row.append((rr * math.cos(a), rr * math.sin(a), h * (1 - q ** 0.62) + 2.6 - 0.7 * q * q * (1 - sag)))
        g.append(row)
    sheet(mb, "sailcloth", lambda k, c: cs[0] if (k // 6) % 3 else cs[1 + (k // 6) % 2], g, thick=0.02)
    rod(mb, "wood", (0.40, 0.30, 0.20), (0, 0, 0), (0, 0, h + 4.2), 0.16, n=7)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        p = (r * math.cos(a), r * math.sin(a))
        rod(mb, "wood", vary((0.42, 0.32, 0.20), rng), (*p, 0), (*p, 2.75), 0.08, n=5)
        rod(mb, "rope", (0.55, 0.45, 0.30), (*p, 2.7), (p[0] * 1.22, p[1] * 1.22, 0), 0.025, n=4)
    return mb


def market(stone, r):
    """The market in the cupped hand: terraces of stalls, great patched canopies, decks built out between the fingers, the band's platform
    up the first finger, paper fish from fingertip to fingertip."""
    mx, my = B.MARKET_CENTER
    F = B.MARKET_FLOOR_Z
    for i in range(4):
        T.keep(f"bigtent{i}", bigtent(800 + i, 7.5 + 1.6 * i, 4.6 + 0.8 * i).build("t"))
    mb = MB()
    P.deck(mb, random.Random(3), 12.0, 8.0)
    T.stilts(mb, random.Random(4), 5.4, 3.6, 13.0)
    P.railing(mb, random.Random(5), 11.0, "rope", M=T_(0, -3.9, 0))
    T.keep("bigdeck", mb.build("d"))
    down = lambda x, y, z=70: stone.ray([x, y, z], (0, 0, -1), z + 2)  # noqa: E731
    top = {}
    for x, y, i, s, up in ((-4, 6, 3, 1.35, 8), (13, -6, 1, 1.1, 5), (-15, -8, 2, 1.0, 5), (3, 20, 0, 1.1, 10), (20, 10, 0, 1.2, 9), (-21, 12, 0, 1.2, 9), (-2, -14, 0, 1.1, 4)):
        h = down(mx + x, my + y)
        z = max(F, h[0][2] if h is not None and h[0][2] < F + 12 else F)
        T.put(f"bigtent{i}", (mx + x, my + y, z + up), r.uniform(0, 1), s, "market")
        T.put("bigdeck", (mx + x, my + y, z + up), r.uniform(0, 3), 1.15, "market")
    for k in range(34):  # decks on stilts round the outside of the hand and between the fingers, two and three high
        a = 2 * math.pi * k / 34 + r.uniform(-0.05, 0.05)
        south = max(0.0, -math.sin(a + 0.35))
        q = r.uniform(24, 36) * (1 - 0.35 * south)  # the open side stays open
        x, y = mx + q * 1.05 * math.cos(a), my + 6 + q * 1.1 * math.sin(a)
        for lvl in range(r.choice([1, 2, 2, 3])):
            z = F + 2.5 + 4.6 * lvl + r.uniform(-0.5, 0.5)
            h = stone.ray([x, y, z + 1.0], (0, 0, 1), 60)
            g = down(x, y, 60)
            if h is not None or (g is not None and g[0][2] > z + 0.6):
                break
            T.put("bigdeck", (x, y, z), a + math.pi / 2, 1.0, "market")
            top[(k, lvl)] = (x, y, z)
            for _ in range(r.randint(1, 2)):
                nm = r.choice(["stall0.0", "stall1.0", "stall2.1", "stall3.0", "stall0.1", f"awning{r.randrange(6)}"])
                u = r.uniform(-3.4, 3.4)
                T.put(nm, (x - u * math.sin(a), y + u * math.cos(a), z), a + math.pi / 2 + r.choice([0, math.pi]), 1.15, "market")
            if r.random() < 0.45:
                T.put(f"house{r.randrange(10)}s", (x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), z), a + math.pi / 2, 0.8, "market")
            for _ in range(r.randint(3, 8)):
                u, v = r.uniform(-5.4, 5.4), r.uniform(-3.4, 3.4)
                T.folk(r, (x - u * math.sin(a) + v * math.cos(a), y + u * math.cos(a) + v * math.sin(a), z + 0.02))
    for _ in range(150):  # stalls and people on the stone terraces
        q, a = 26 * math.sqrt(r.random()), r.uniform(0, 2 * math.pi)
        x, y = mx + q * math.cos(a), my + q * math.sin(a)
        h = down(x, y, F + 14)
        if h is None or h[0][2] > F + 9:
            continue
        if r.random() < 0.3:
            T.put(r.choice(["stall0.0", "stall1.1", "stall2.0", "stall3.1", f"awning{r.randrange(6)}"]), h[0], a + math.pi / 2, 1.1, "market")
        else:
            T.folk(r, h[0])
    for i in range(9):  # lamps under the canopies and at the stalls
        a, q = 2 * math.pi * i / 9, r.uniform(6, 24)
        ld = bpy.data.lights.new("market_lamp", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 9000, (1.0, 0.50, 0.18), 0.5
        o = bpy.data.objects.new("market_lamp", ld)
        o.location = (mx + q * math.cos(a), my + q * math.sin(a), F + 8 + r.uniform(0, 6))
        T.coll("market").objects.link(o)
    for k, (x, y, z) in top.items():  # paper fish along every deck's edge
        a = math.atan2(y - my - 6, x - mx)
        u = np.array([-math.sin(a), math.cos(a), 0]) * 6
        p = np.array([x, y, z + 3.0]) + np.array([math.cos(a), math.sin(a), 0]) * 3.6
        line(p - u, p + u, r, ("lanterns", 10.0))
    tips = []  # each fingertip, found by rays, strung to the next with paper fish and lanterns
    for ang in (-135, -103, -75, -47, -19, 47, 80):
        best = None
        for q in np.arange(16, 52, 2.0):
            h = down(mx + q * math.cos(math.radians(ang)), my + q * math.sin(math.radians(ang)), 90)
            if h is not None and (best is None or h[0][2] > best[2]):
                best = h[0]
        if best is not None and best[2] > 18:
            tips.append(best)
    for i in range(len(tips)):
        for j in range(i + 1, len(tips)):
            for dz in (1.0, 7.0):
                a, b = tips[i] - [0, 0, dz], tips[j] - [0, 0, dz + r.uniform(0, 5)]
                n = max(1, int(np.linalg.norm(b - a) / 13))
                for m in range(n):
                    f = lambda t: a + (b - a) * t - [0, 0, 5.0 * 4 * t * (1 - t)]  # noqa: E731
                    line(f(m / n), f((m + 1) / n), r, ("lanterns", 10.0) if (i + j + m) % 2 else ("bunting", 14.0))
    return tips


def age():
    for m in bpy.data.materials:
        if m.name == "M_TOWN_Paper":  # paper fish with a flame inside
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value = (1.0, 0.44, 0.13, 1)
            b.inputs["Emission Strength"].default_value = 2.2
        if m.name.startswith("M_TOWN_"):
            L.weather(m, 0.38 if "Paper" not in m.name else 0.1, rust="Metal" in m.name, bump=0.4)
        elif m.name.startswith("M_") and not any(k in m.name for k in ("light", "glow", "window", "eye", "mn_")):
            L.weather(m, 0.5, rust="steel" in m.name, bump=0.35)


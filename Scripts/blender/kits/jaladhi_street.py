"""The drowned street and the avenue under it: the lost age's own architecture, after reference 37.

White and navy enamel shell-buildings held by riveted gold ribs, horn-shaped lamps, a tube tram on its side, arcades and ribbed domes,
paving with gold inlay, and two hundred years of reef on all of it. The street deck stands at CITY_Z; the avenue lies 10 m below,
seen through the two holes where the deck has fallen and the strip still spanning between them.
"""
import math

import bpy
import numpy as np

import jaladhi_constants as J
import jaladhi_look as L
import king_kit as K

WHITE, NAVY, GOLD, DARK, PALE = (0.56, 0.55, 0.49), (0.022, 0.050, 0.145), (0.50, 0.31, 0.085), (0.030, 0.036, 0.040), (0.20, 0.36, 0.44)
RUBBLE = (0.21, 0.19, 0.155)


class Kit(K.Bag):
    """A bag that also keeps a colour, and whether it is metal, for every point."""

    def __init__(self):
        super().__init__()
        self.c = []

    def paint(self, col, metal=0.0, vary=0.0, seed=0):
        n = self.n - sum(len(q) for q in self.c)
        c = np.tile(np.array([*col, metal], float), (n, 1))
        if vary:
            c[:, :3] *= 1 + vary * np.random.default_rng(self.n + seed).uniform(-1, 1)
        self.c.append(c)
        return self

    def sheet(self, g, col, metal=0.0, closed=False, thick=0.0, vary=0.0):
        g = np.asarray(g, float)
        self.grid(g, closed_u=closed)
        if thick:
            du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1)
            nn = np.cross(du, dv)
            nn /= np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-9)
            lo = g - nn * thick
            self.grid(lo[::-1], closed_u=closed)
            for a, b in ((g[0], lo[0]), (lo[-1], g[-1])) + (() if closed else ((lo[:, 0], g[:, 0]), (g[:, -1], lo[:, -1]))):
                self.grid(np.stack([a, b]))
        return self.paint(col, metal, vary)

    def pipe(self, pts, r, col, metal=0.0, n=8, up=(0.13, 0.21, 1), flat=1.0):
        pts = np.asarray(pts, float)
        K.tube(self, pts, np.broadcast_to(r, len(pts)), up=up, flat=flat, n=n)
        return self.paint(col, metal)

    def rivets(self, pts, r, col=GOLD):
        """Small domed heads."""
        s = np.array([[math.cos(a) * math.sin(q), math.sin(a) * math.sin(q), math.cos(q)] for q in (0, 0.8, 1.57, 2.4, math.pi) for a in np.linspace(0, 2 * math.pi, 7)]).reshape(5, 7, 3)
        for p in pts:
            self.grid(np.asarray(p) + s * r)
        return self.paint(col, 1.0)

    def block(self, c, s, col, metal=0.0, yaw=0.0, bev=0.04, tilt=0.0):
        """A box with soft edges."""
        s = np.asarray(s, float) / 2
        q = np.array([[math.cos(a), math.sin(a)] for a in np.linspace(0, 2 * math.pi, 17)])
        pw = lambda x: np.sign(x) * np.abs(x) ** 0.18  # noqa: E731
        ring = np.stack([pw(q[:, 0]) * s[0], pw(q[:, 1]) * s[1], 0 * q[:, 0]], -1)
        k = lambda d: ring * [1 - d / s[0], 1 - d / s[1], 1]  # noqa: E731
        g = np.stack([k(s.min() * 0.999) + [0, 0, -s[2]], k(bev) + [0, 0, -s[2]], ring + [0, 0, -s[2] + bev], ring + [0, 0, s[2] - bev], k(bev) + [0, 0, s[2]], k(s.min() * 0.999) + [0, 0, s[2]]])
        R = K.rot((0, 0, 1), math.degrees(yaw)) @ K.rot((1, 0, 0), math.degrees(tilt))
        self.grid(g @ R.T + np.asarray(c, float))
        return self.paint(col, metal, 0.12)

    def lathe(self, c, prof, col, metal=0.0, n=20, wave=0):
        a = np.linspace(0, 2 * math.pi, n + 1)
        g = np.array([[[r * (1 + 0.05 * math.cos(wave * q) * (wave > 0)) * math.cos(q), r * (1 + 0.05 * math.cos(wave * q) * (wave > 0)) * math.sin(q), z] for q in a] for r, z in prof])
        self.grid(g + np.asarray(c, float))
        return self.paint(col, metal)

    def ob(self, name, mat, coll=None):
        o = self.build(name, mat, coll)
        o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate(self.c).astype(np.float32).ravel())
        return o


# ---------------------------------------------------------------------------- materials
def drowned(name="JAL_Drowned", paving=False):
    """Two hundred years under the sea: chipped enamel, bright-worn gold, slime and moss on what faces up, crust in patches, dancing sun."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    geo = n("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    nz = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Normal"]}).outputs["Z"]
    metal, h0 = 0.0, None
    if paving:  # big pale and navy flags in curving courses, edged with gold
        sp = n("ShaderNodeSeparateXYZ", {0: pos})
        x, y = sp.outputs["X"], sp.outputs["Y"]
        dx, dy = n.math("SUBTRACT", x, -6.0), n.math("SUBTRACT", y, -146.0)
        rad = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        ang = n.math("ARCTAN2", dx, dy)
        band = n.math("FRACT", n.math("DIVIDE", rad, 6.2))
        gold = n.math("MAXIMUM", n.math("MULTIPLY", n.math("GREATER_THAN", band, 0.0), n.math("LESS_THAN", band, 0.045)), n.math("MULTIPLY", n.math("GREATER_THAN", band, 0.60), n.math("LESS_THAN", band, 0.622)))
        ring = n.math("GREATER_THAN", band, 0.61)
        jr = n.math("PINGPONG", n.math("DIVIDE", rad, 0.62), 0.5)
        ja = n.math("PINGPONG", n.math("ADD", n.math("MULTIPLY", ang, 34.0), n.math("MULTIPLY", n.math("FLOOR", n.math("DIVIDE", rad, 0.62)), 0.37)), 0.5)
        joint = n.math("LESS_THAN", n.math("MINIMUM", jr, n.math("MULTIPLY", ja, 1.6)), 0.018)
        fl = n("ShaderNodeCombineXYZ", {0: n.math("FLOOR", n.math("DIVIDE", rad, 0.62)), 1: n.math("FLOOR", n.math("ADD", n.math("MULTIPLY", ang, 34.0), n.math("MULTIPLY", n.math("FLOOR", n.math("DIVIDE", rad, 0.62)), 0.37)))}).outputs[0]
        rv = n("ShaderNodeTexWhiteNoise", {"Vector": fl}).outputs["Value"]
        col = n.mix(ring, n.mix(rv, (0.34, 0.34, 0.28), (0.50, 0.48, 0.39)), n.mix(rv, (0.035, 0.075, 0.115), (0.075, 0.13, 0.17)))
        col = n.mix(joint, col, (0.05, 0.055, 0.04))
        col = n.mix(gold, col, GOLD)
        metal = gold
        rgh = n.math("MULTIPLY_ADD", rv, 0.2, 0.30)
        h0 = n.math("SUBTRACT", n.math("MULTIPLY", rv, 0.25), joint)
    else:
        vc = n("ShaderNodeVertexColor", layer_name="Col")
        col, metal = vc.outputs["Color"], vc.outputs["Alpha"]
        rgh = 0.34
        chip = n.math("MULTIPLY", n.ramp(n.noise(pos, 1.9, 9, 0.70), (0.565, 0.0), (0.585, 1.0)), n.math("SUBTRACT", 1.0, metal))
        col = n.mix(chip, col, n.mix(n.noise(pos, 6, 4), (0.17, 0.085, 0.040), (0.10, 0.10, 0.095)))
        st = n("ShaderNodeVectorMath", {0: pos, 1: (3.4, 3.4, 0.22)}, operation="MULTIPLY").outputs[0]
        col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(st, 1.0, 5, 0.6), (0.50, 0.0), (0.68, 0.65)), n.ramp(n.math("ABSOLUTE", nz), (0.3, 1.0), (0.8, 0.0))), col, (0.055, 0.075, 0.040))
        col = n.mix(n.math("MULTIPLY", metal, n.ramp(n.noise(pos, 2.6, 7, 0.68), (0.46, 0.0), (0.60, 0.85))), col, (0.075, 0.13, 0.105))  # verdigris
        h0 = n.math("MULTIPLY", chip, -0.5)
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": 0.7}, samples=3).outputs["AO"]
    col = n.mix(n.ramp(ao, (0.2, 0.75), (0.8, 0.0)), col, (0.018, 0.030, 0.024))
    slime = n.math("MULTIPLY", n.ramp(nz, (0.15, 0.0), (0.75, 1.0)), n.ramp(n.noise(pos, 0.42, 8, 0.68), (0.46 if paving else 0.40, 0.0), (0.60, 0.92)))
    col = n.mix(slime, col, n.mix(n.noise(pos, 3.0, 5), (0.045, 0.085, 0.020), (0.13, 0.16, 0.045)))
    crust = n.math("MULTIPLY", n.ramp(n.noise(pos, 1.15, 8, 0.72), (0.60, 0.0), (0.64, 0.9)), n.ramp(n.noise(pos, 0.16, 3), (0.42, 0.0), (0.56, 1.0)))
    col = n.mix(crust, col, n.mix(n.ramp(n.noise(pos, 0.5, 2), (0.45, 0.0), (0.55, 1.0)), (0.33, 0.11, 0.14), (0.34, 0.27, 0.20)))
    grown = n.math("MAXIMUM", slime, crust)
    t.links.new(col, b.inputs["Base Color"])
    t.links.new(n.math("MULTIPLY", metal, n.math("SUBTRACT", 1.0, grown)), b.inputs["Metallic"])
    t.links.new(n.math("MULTIPLY_ADD", grown, 0.5, rgh), b.inputs["Roughness"])
    z = n("ShaderNodeSeparateXYZ", {0: pos}).outputs["Z"]
    b.inputs["Emission Color"].default_value = (0.42, 0.90, 0.62, 1)
    lit = n.math("MULTIPLY", fine_caustics(n, pos), n.math("MAXIMUM", nz, 0.10))
    t.links.new(n.math("MULTIPLY", lit, n.ramp(n.math("DIVIDE", z, -30.0), (0.3, 0.34), (0.9, 0.16))), b.inputs["Emission Strength"])
    h = n.math("ADD", n.math("MULTIPLY", n.noise(pos, 5.0, 7, 0.66), n.math("MULTIPLY_ADD", grown, 1.2, 0.25)), n.math("MULTIPLY", h0, 0.6))
    t.links.new(n("ShaderNodeBump", {"Height": h, "Strength": 0.6, "Distance": 0.05}).outputs[0], b.inputs["Normal"])
    return m


def fine_caustics(n, pos):
    """The net of sunlight, close up: thinner lines and smaller cells than the harbour's."""
    w = n("ShaderNodeTexNoise", {"Vector": pos, "Scale": 0.55, "Detail": 2.0})
    p = n("ShaderNodeVectorMath", {0: pos, 1: n("ShaderNodeVectorMath", {0: w.outputs["Color"], 3: 1.5}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0]
    flat = n("ShaderNodeVectorMath", {0: p, 1: (1, 1, 0.3)}, operation="MULTIPLY").outputs[0]
    a = n("ShaderNodeTexVoronoi", {"Vector": flat, "Scale": 0.95}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    c = n("ShaderNodeTexVoronoi", {"Vector": flat, "Scale": 1.9}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    e = n.math("ADD", n.ramp(a, (0.0, 1.0), (0.05, 0.25), (0.2, 0.0)), n.math("MULTIPLY", n.ramp(c, (0.0, 1.0), (0.06, 0.15), (0.2, 0.0)), 0.4))
    return n.math("MULTIPLY", e, n.ramp(n.noise(pos, 0.12, 2), (0.36, 0.15), (0.62, 1.0)))


def glass():
    m = bpy.data.materials.new("JAL_StreetGlass")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = L.N(t)
    fr = n("ShaderNodeLayerWeight", {"Blend": 0.35}).outputs["Fresnel"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    film = n.math("MULTIPLY_ADD", n.ramp(n.noise(pos, 2.2, 6, 0.65), (0.42, 0.0), (0.66, 1.0)), 0.42, n.math("MULTIPLY_ADD", fr, 0.7, 0.08))
    a = n("ShaderNodeBsdfTransparent", {"Color": (0.72, 0.94, 0.86, 1)})
    d = n("ShaderNodeMixShader", {0: 0.55, 1: n("ShaderNodeBsdfDiffuse", {"Color": (0.24, 0.40, 0.33, 1)}).outputs[0], 2: n("ShaderNodeBsdfGlossy", {"Color": (0.8, 1.0, 0.92, 1), "Roughness": 0.08}).outputs[0]})
    x = n("ShaderNodeMixShader", {0: film, 1: a.outputs[0], 2: d.outputs[0]})
    t.links.new(x.outputs[0], n("ShaderNodeOutputMaterial").inputs[0])
    return m


def glow(name, col, k):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[min(1, c) for c in col], 1)
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = k
    return m


# ---------------------------------------------------------------------------- pieces
def sq(a, p):
    """A squared-off circle: p = 2 is round, larger is boxier."""
    c, s = np.cos(a), np.sin(a)
    r = (np.abs(c) ** p + np.abs(s) ** p) ** (-1.0 / p)
    return r * c, r * s


def shatter(rng, w, h, hole=0.45, at=None):
    """A smashed pane as shards in (x, z), 0..w by 0..h, with the middle gone."""
    cx, cz = at or (w * rng.uniform(0.35, 0.65), h * rng.uniform(0.45, 0.7))
    n = 26
    a = np.sort(np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(-0.09, 0.09, n))
    edge = np.array([min([t for t in ((w - cx) / math.cos(q) if math.cos(q) > 1e-6 else 1e9, -cx / math.cos(q) if math.cos(q) < -1e-6 else 1e9,
                                      (h - cz) / math.sin(q) if math.sin(q) > 1e-6 else 1e9, -cz / math.sin(q) if math.sin(q) < -1e-6 else 1e9)]) for q in a])
    inner = np.minimum(edge * 0.97, hole * min(w, h) * rng.uniform(0.35, 1.25, n))
    P = lambda i, r: np.array([cx + r * math.cos(a[i % n]), cz + r * math.sin(a[i % n])])  # noqa: E731
    out = []
    for i in range(n):
        cuts = [0] + sorted(rng.uniform(0.2, 0.9, rng.integers(0, 3))) + [1]
        i1 = (i + 1) % n
        for u, v in zip(cuts[:-1], cuts[1:]):
            j = rng.uniform(-0.05, 0.05)
            q = [P(i, inner[i] + (edge[i] - inner[i]) * u), P(i, inner[i] + (edge[i] - inner[i]) * v), P(i1, inner[i1] + (edge[i1] - inner[i1]) * min(1, v + j * (v < 1))), P(i1, inner[i1] + (edge[i1] - inner[i1]) * max(0, u + j * (u > 0)))]
            if u == 0 and rng.random() < 0.6:
                q[0] = (q[0] + q[3]) / 2  # a sharp tooth toward the hole
                q[3] = q[0]
            out.append(np.array(q))
    return out


def pane(kit, g_, rng, w, h, place, **kw):
    """Shards through place(x, z) -> 3D, and the bright crack lines between them."""
    for q in shatter(rng, w, h, **kw):
        c = q.mean(0)
        q = c + (q - c) * 0.985
        p = np.array([place(*r) for r in q])
        g_.add(p, [[0, 1, 2, 3]])
        g_.paint(PALE)
        kit.pipe(np.concatenate([p, p[:1]]), 0.007, (0.62, 0.86, 0.78), 0.0, n=3)


def eye(kit, place, w, h):
    """The painted eye that watches over every Jaladhi hull, here on a shop front. Slightly raised paint."""
    x = np.linspace(-1, 1, 33)
    top, bot = (1 - x ** 2) ** 0.85 * (1 + 0.25 * x), -(1 - x ** 2) ** 0.9 * (0.86 - 0.25 * x)
    for k, col, off in ((1.16, (0.012, 0.018, 0.035), 0.010), (1.0, (0.66, 0.62, 0.50), 0.018)):
        kit.sheet(np.array([[place(xx * w * (k ** 0.5), (b + (t_ - b) * v) * h * k, off) for xx, t_, b in zip(x, top, bot)] for v in (0, 0.33, 0.66, 1)]), col)
    a = np.linspace(0, 2 * math.pi, 29)
    for r, col, off in ((0.86, (0.012, 0.018, 0.035), 0.024), (0.76, GOLD, 0.030), (0.40, (0.010, 0.012, 0.018), 0.036), (0.13, (0.75, 0.75, 0.66), 0.042)):
        o = 0.18 if r == 0.13 else 0.0
        kit.sheet(np.array([[place(o * h + k * r * h * math.cos(q), o * h + k * r * h * math.sin(q), off) for q in a] for k in (0.01, 1.0)]), col)


def urn(kit, c, s, rng, col=(0.55, 0.53, 0.46)):
    p = [(0.02, 0), (0.09, 0), (0.07, 0.04), (0.13, 0.13), (0.17, 0.24), (0.14, 0.34), (0.06, 0.42), (0.055, 0.50), (0.09, 0.55), (0.07, 0.55), (0.03, 0.45)]
    kit.lathe(c, [(r * s, z * s) for r, z in p], col, 0.0, 14)
    for sx in (-1, 1):
        kit.pipe([np.array(c) + s * np.array([sx * r, 0, z]) for r, z in ((0.07, 0.48), (0.17, 0.46), (0.20, 0.36), (0.14, 0.28))], 0.014 * s, GOLD, 1.0, 5)


def shop(seed, w=7.0, h=5.4, depth=7.5, body=NAVY, eyes=True):
    """A shell-backed shop: enamel panels between riveted gold ribs, a deep rounded front with a smashed window, shelves and a door. Front faces -Y at y=0."""
    rng = np.random.default_rng(seed)
    k, g_ = Kit(), Kit()
    A0, A1 = -0.10, math.pi + 0.10
    shrink = lambda s: (1 - np.clip(s, 0, 1) ** 2.3) ** (1 / 2.3) * 0.96 + 0.04  # noqa: E731

    def P(a, s, off=0.0):
        x, z = sq(np.asarray(a), 2.7)
        q = shrink(s)
        return np.stack([(w / 2 * q + off) * x, 0 * x + depth * s, np.maximum(-0.3, (h * (0.25 + 0.75 * q) + off) * z)], -1)
    na = 60
    aa = np.linspace(A0, A1, na)
    rib_a = np.linspace(A0 + 0.05, A1 - 0.05, 8)
    rows = np.linspace(0, 1, 9)
    for i in range(7):  # panels, alternating navy, white and patched
        for j in range(8):
            c = body if (i + j * 3 + seed) % 5 < 3 else (WHITE if (i + j) % 2 else (0.075, 0.13, 0.20))
            a = np.linspace(rib_a[i], rib_a[i + 1], 9)
            o = rng.uniform(0, 0.03)
            if rng.random() < 0.05 and j > 1:
                continue
            k.sheet(np.array([P(a, s, o + 0.05 * math.sin(math.pi * q)) for s, q in zip(np.linspace(rows[j], rows[j + 1], 5), np.linspace(0, 1, 5))]), c, 0.0, thick=0.10, vary=0.22)
    for a in rib_a:
        s = np.linspace(0, 0.985, 26)
        k.pipe([P(a, q, 0.07)for q in s], 0.10 * (1 - 0.6 * s), GOLD, 1.0, 8)
        k.rivets([P(a, q, 0.17) for q in np.linspace(0.02, 0.9, 16)], 0.032)
    for s in rows[1:-1]:
        k.pipe(P(np.linspace(A0, A1, 40), s, 0.04), 0.045, GOLD, 1.0, 6)
    # the front: a deep rounded frame, white then gold
    for r0, y, c, mt in ((0.24, -0.10, WHITE, 0), (0.13, -0.36, GOLD, 1), (0.10, 0.12, GOLD, 1)):
        k.pipe(P(aa, 0, 0.02) + [0, y, 0], r0, c, mt, 10, up=(0, 1, 0))
    k.rivets(P(np.linspace(0.05, math.pi - 0.05, 30), 0, 0.05) + [0, -0.48, 0], 0.045)
    # canopy: a scalloped navy shell leaning out over the front
    v = np.linspace(0, 1, 7)
    ca = np.linspace(0.42, math.pi - 0.42, 97)
    g = np.array([P(ca, 0, 0.18 + 0.16 * q) + np.stack([0 * ca, -0.3 - 1.25 * q + 0 * ca, -0.62 * q ** 1.6 - 0.10 * np.abs(np.sin(ca * 8.2)) * q], -1) for q in v])
    k.sheet(g, body, 0.0, thick=0.05)
    k.pipe(g[-1], 0.045, GOLD, 1.0, 6)
    for i in range(0, 97, 12):
        k.pipe(g[:, i] + [0, 0, 0.03], 0.035, GOLD, 1.0, 6)
    # the wall behind the frame: a sill, two windows, a door, and the eye above
    y0 = 0.30
    zt = h * 0.60
    half = lambda z: float(np.interp(z, *(lambda q: (q[np.argsort(q[:, 2]), 2], q[np.argsort(q[:, 2]), 0]))(P(np.linspace(-0.05, math.pi / 2, 60), 0))))  # noqa: E731
    zz = np.linspace(zt, h * 0.99, 14)
    g = np.array([[(x * max(0.05, half(z) - 0.02), y0, z) for x in np.linspace(-1, 1, 25)] for z in zz])
    k.sheet(g, PALE, 0.0, thick=0.10)
    if eyes:
        eye(k, lambda x, z, o: (x * 1.0, y0 - 0.02 - o, h * 0.775 + z), 1.45, 0.50)
    xl, xr, xd = -half(1.5) + 0.12, half(1.5) - 0.12, half(1.5) - 0.12 - 1.75
    zs = 0.95
    k.block(((xl + xd) / 2, y0 + 0.1, zs / 2), (xd - xl, 0.34, zs), body, 0)
    k.block(((xl + xd) / 2, y0 - 0.12, zs), (xd - xl + 0.1, 0.62, 0.10), GOLD, 1)
    for x in np.linspace(xl, xd, 5)[1:-1]:
        k.block((x, y0 - 0.09, zs / 2), (0.09, 0.05, zs * 0.8), GOLD, 1)
    xm = xl + (xd - xl) * 0.40
    for x in (xl, xm, xd, xr):
        k.pipe([(x, y0, 0), (x, y0, zt)], 0.075, GOLD, 1.0, 8)
        k.rivets([(x, y0 - 0.08, z) for z in np.arange(0.2, zt, 0.42)], 0.024)
    k.pipe([(xl, y0, zt), (xr, y0, zt)], 0.09, GOLD, 1.0, 8, up=(0, 1, 0))
    for x0, x1, hole in ((xl, xm, 0.18), (xm, xd, 0.44)):
        pane(k, g_, rng, x1 - x0 - 0.12, zt - zs - 0.12, lambda x, z, x0=x0: (x0 + 0.06 + x, y0 + 0.02 * math.sin(x * 5 + z * 3), zs + 0.06 + z), hole=hole)
    # the door, hanging open
    dg = np.array([[(xr - 0.08 - 1.55 * q * math.cos(1.0), y0 + 0.1 + 1.55 * q * math.sin(1.0), z) for q in np.linspace(0, 1, 8)] for z in (0.05, zt * 0.5, zt - 0.1)])
    k.sheet(dg, body, 0.0, thick=0.07)
    k.pipe([dg[0, 6], dg[2, 6]], 0.03, GOLD, 1.0, 6)
    # inside: floor, dark back wall, shelves with urns
    k.block((0, 2.2, 0.0), (w * 0.94, 4.2, 0.10), DARK, 0)
    k.sheet(np.array([[(x * half(z) * 0.93, 3.6, z) for x in np.linspace(-1, 1, 12)] for z in np.linspace(0, h * 0.9, 8)]), (0.050, 0.070, 0.075))
    for z in (1.0, 1.75, 2.5):
        k.block((-0.3, 3.2, z), (w * 0.74, 0.55, 0.06), (0.16, 0.10, 0.055), 0)
        for x in np.arange(-w * 0.34, w * 0.30, 0.48):
            if rng.random() < 0.8:
                urn(k, (x + rng.uniform(-0.1, 0.1), 3.15, z + 0.03), rng.uniform(0.6, 1.0), rng, (0.50, 0.47, 0.40) if rng.random() < 0.6 else (0.09, 0.20, 0.27))
    for x in (xl + 0.55, xm + 0.5, xd - 0.5):
        urn(k, (x, y0 + 0.35, zs + 0.05), rng.uniform(0.9, 1.5), rng)
    k.block(((xl + xd) / 2, y0 + 1.5, 0.5), (2.6, 0.7, 1.0), (0.14, 0.085, 0.045))
    # a torn blind hanging from the canopy
    x = np.linspace(-w * 0.36, -w * 0.10, 12)
    ln = 1.0 + 0.5 * np.sin(x * 9) * 0.4 + rng.uniform(-0.25, 0.25, 12)
    k.sheet(np.array([[(xx + 0.05 * math.sin(q * 5), -1.3 + 0.15 * math.sin(xx * 6 + q * 4), h * 0.80 - q * l_) for xx, l_ in zip(x, ln)] for q in np.linspace(0, 1, 8)]), (0.42, 0.35, 0.23), thick=0.012)
    return k, g_


def tram(seed=5, length=17.0, r=2.05):
    """A tube tram lying where it stopped: white enamel, gold bands, round-cornered windows smashed in, seats still inside. Lies along X, floor at z=0."""
    rng = np.random.default_rng(seed)
    k, g_ = Kit(), Kit()
    nose = lambda x: np.clip(np.minimum((x + length / 2) / 2.6, (length / 2 - x) / 0.9 + 0.62), 0.0, 1.0)  # noqa: E731
    rad = lambda x: r * (1 - (1 - nose(x)) ** 2.4 * 0.62)  # noqa: E731

    def P(x, a, off=0.0):
        s, c = sq(np.asarray(a), 2.35)  # a = 0 at the top, going round to +y
        q = rad(np.asarray(x)) + off
        return np.stack(np.broadcast_arrays(np.asarray(x, float), q * np.sin(a) * np.hypot(s, c), 1.75 + 0.92 * q * np.cos(a) * np.hypot(s, c)), -1)
    bays = np.arange(-length / 2 + 2.7, length / 2 - 0.9, 2.75)
    win = [(b + 1.375, side * 1.22, 1.12, 0.44) for b in bays[:-1] for side in (-1, 1)]  # centre x, angle, half widths
    door = {2, 7}
    xs = np.arange(-length / 2, length / 2 + 0.01, 0.075)
    as_ = np.linspace(-math.pi, math.pi, 169)
    X, A = np.meshgrid(xs, as_, indexing="ij")
    keep = np.ones(X.shape, bool)
    for i, (cx, ca, hx, ha) in enumerate(win):
        ha2 = 0.86 if i in door else ha
        ca2 = ca + math.copysign(0.42, ca) if i in door else ca
        keep &= ((np.abs(X - cx) / (hx * 1.02)) ** 4 + (np.abs(A - ca2) / (ha2 * 1.03)) ** 4) > 1
    keep &= ~(K.vnoise(np.stack([X.ravel() * 1.1, A.ravel() * 1.6, 0 * A.ravel()], -1), 4).reshape(X.shape) > 0.86)
    for off, c, flip in ((0.0, WHITE, False), (-0.09, (0.23, 0.25, 0.22), True)):
        G = P(X, A, off)
        ids = np.arange(X.size).reshape(X.shape)
        f = np.stack([ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:]], -1)
        ok = keep[:-1, :-1] & keep[1:, :-1] & keep[1:, 1:] & keep[:-1, 1:]
        f = f[ok]
        k.add(G.reshape(-1, 3), f[:, ::-1] if flip else f)
        k.paint(c)
        if not flip:  # a navy skirt, and a line of it at the shoulder
            c_ = k.c[-1]
            sk = np.abs(A.ravel()) > 2.1
            c_[sk, :3] = NAVY
            c_[np.abs(np.abs(A.ravel()) - 0.66) < 0.05, :3] = NAVY
    q = np.linspace(0, 2 * math.pi, 45)
    for i, (cx, ca, hx, ha) in enumerate(win):
        if i in door:
            ha, ca = 0.86, ca + math.copysign(0.42, ca)
        ux, ua = sq(q, 4)
        k.pipe(P(cx + hx * ux, ca + ha * ua, 0.03), 0.075, GOLD, 1.0, 8, up=(1, 0.1, 0))
        if i in door:
            continue
        sgn = math.copysign(1, ca)
        pane(k, g_, rng, 2 * hx - 0.1, 2 * ha - 0.02, lambda x, z, cx=cx, hx=hx, ca=ca, ha=ha, sgn=sgn: P(cx - hx + 0.05 + x, ca - sgn * (z - ha + 0.01), -0.03), hole=rng.choice([0.25, 0.45, 0.62, 0.8]))
        k.pipe([P(cx, ca + ha * t, 0.0) for t in np.linspace(-0.97, 0.97, 9)], 0.035, GOLD, 1.0, 6, up=(1, 0, 0))
    for b in bays:  # riveted bands
        a = np.linspace(-math.pi, math.pi, 61)
        for dx in (-0.12, 0.12):
            k.pipe(P(b + dx, a, 0.03), 0.035, GOLD, 1.0, 6, up=(1, 0, 0))
        k.sheet(np.array([P(b + dx, a, 0.035) for dx in (-0.12, 0, 0.12)]), GOLD, 1.0)
        k.rivets(P(b, np.linspace(-2.2, 2.2, 23), 0.06), 0.038)
    e = length / 2
    a = np.linspace(-math.pi, math.pi, 61)
    for off, rr, c, m in ((0.05, 0.16, GOLD, 1), (-0.28, 0.12, WHITE, 0)):
        k.pipe(P(e - 0.02, a, off), rr, c, m, 10, up=(1, 0, 0))
    k.rivets(P(e + 0.10, np.linspace(-3, 3, 28), 0.05), 0.05)
    for s in (0.35, 0.62, 0.85):
        k.pipe(P(-e + 2.6 * s, a, 0.03), 0.04, GOLD, 1.0, 6, up=(1, 0, 0))
    k.block((0, 0, 0.35), (length - 1.0, 2.9, 0.10), (0.11, 0.12, 0.10))
    for x in np.arange(-e + 2.2, e - 1.0, 1.02):  # rounded seats, two and two
        for y in (-1.12, -0.52, 0.52, 1.12):
            if rng.random() < 0.10:
                continue
            u = np.linspace(-1, 1, 7)
            g = np.array([[(x + px, y + 0.24 * t * (1 - 0.15 * (i > 5)), pz + 0.05 * t * t) for t in u] for i, (px, pz) in enumerate(((0.42, 0.72), (0.36, 0.78), (0.10, 0.76), (-0.02, 0.78), (-0.08, 0.95), (-0.12, 1.25), (-0.14, 1.55), (-0.16, 1.62)))])
            k.sheet(g, (0.17, 0.24, 0.20) if rng.random() < 0.8 else (0.33, 0.11, 0.09), thick=0.06, vary=0.2)
            k.pipe([(x + 0.15, y, 0.4), (x + 0.12, y, 0.74)], 0.035, GOLD, 1, 6)
    for y in (-0.28, 0.28):
        k.pipe([(-e + 1.6, y, 2.95), (e - 0.4, y, 2.95)], 0.025, GOLD, 1, 6, up=(0, 1, 0))
    return k, g_


def horn(seed=3, h=8.6):
    """A street lamp like a great curved horn, wound with gold, its open bell still faintly alight."""
    rng = np.random.default_rng(seed)
    k, g_ = Kit(), Kit()
    t = np.linspace(0, 1, 40)
    path = np.stack([0.35 * h * t ** 2.1 - 0.06 * h * np.sin(t * math.pi), 0 * t, h * (t - 0.12 * t ** 4)], -1)
    r = 0.62 * (1 - t) ** 0.8 + 0.20
    k.pipe(path, r, WHITE, 0.0, 18, up=(0, 1, 0))
    for q in (0.03, 0.12, 0.30, 0.50, 0.70, 0.88, 0.97):
        i = int(q * 39)
        d = K.unit(path[min(39, i + 1)] - path[max(0, i - 1)])
        s = np.linspace(-1, 1, 6)
        k.pipe([path[i] + d * 0.13 * x for x in s], r[i] + 0.05, GOLD, 1.0, 18, up=(0, 1, 0))
    a = np.linspace(0, 1, 90)
    j = np.interp(a, t, np.arange(40.0))
    ii = j.astype(int).clip(0, 38)
    fr = (j - ii)[:, None]
    p = path[ii] * (1 - fr) + path[ii + 1] * fr
    rr = np.interp(a, t, r) + 0.02
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    nx = np.cross((0, 1.0, 0), d)
    k.pipe(p + (np.cos(a * 15)[:, None] * nx + np.sin(a * 15)[:, None] * np.array([0, 1.0, 0])) * rr[:, None], 0.045, GOLD, 1.0, 6)
    # the head: a long leaf-shaped bell opening downward
    e, dr = path[-1], K.unit([1.0, 0, 0.10])
    L_ = 3.1
    u = np.linspace(0, 1, 24)
    w = 0.80 * np.sin(np.pi * np.clip(u * 0.86 + 0.10, 0, 1)) ** 0.75
    top = np.array([[e + dr * (L_ * q - 0.55) + np.array([0, ww * math.sin(b), 0.30 * math.cos(b) * (ww / 0.8) + 0.18 * math.sin(q * 3.1)]) for b in np.linspace(-1.75, 1.75, 15)] for q, ww in zip(u, w)])
    k.sheet(top, WHITE, 0.0, thick=0.05)
    rim = np.concatenate([top[:, 0], top[::-1, -1], top[:1, 0]])
    k.pipe(rim, 0.055, GOLD, 1.0, 8)
    for i in (5, 12, 18):
        k.pipe(top[i], 0.03, GOLD, 1.0, 6, up=(1, 0, 0))
    g_.sheet(np.array([[top[i, 0] * (1 - q) + top[i, -1] * q + [0, 0, 0.05] for q in np.linspace(0.08, 0.92, 7)] for i in range(2, 22)]), PALE)
    k.lathe((0, 0, -0.1), [(0.05, 0), (1.25, 0), (1.25, 0.22), (1.05, 0.30), (0.95, 0.55), (0.70, 0.75)], WHITE, 0.0, 28)
    k.lathe((0, 0, 0.2), [(1.10, 0.0), (1.16, 0.05), (1.10, 0.10)], GOLD, 1.0, 28)
    del rng
    return k, g_


def arcade(seed=8, bays=3, w=8.0, h=10.0, depth=3.0, top=True, windows=True, back=True):
    """A stretch of colonnade: tall round arches between fluted piers, a balcony, small lit windows above, and a balustrade. Faces -Y."""
    rng = np.random.default_rng(seed)
    k, g_ = Kit(), Kit()
    W = bays * w
    zs, ra = h * 0.36, w / 2 - 0.85
    for i in range(bays):
        cx = -W / 2 + (i + 0.5) * w
        a = np.linspace(0, math.pi, 25)
        arch = np.stack([cx + ra * np.cos(a), 0 * a, zs + ra * np.sin(a) * 1.0], -1)
        opening = np.concatenate([[[cx + ra, 0, -0.2]], arch, [[cx - ra, 0, -0.2]]])
        ht = h * 0.74
        outer = np.stack([np.interp(np.linspace(0, 1, 27), [0, 0.2, 0.36, 0.64, 0.8, 1], [cx + w / 2, cx + w / 2, cx + w / 2, cx - w / 2, cx - w / 2, cx - w / 2]), np.zeros(27),
                          np.interp(np.linspace(0, 1, 27), [0, 0.2, 0.36, 0.64, 0.8, 1], [-0.2, zs, ht, ht, zs, -0.2])], -1)
        k.sheet(np.array([opening * (1 - q) + outer * q for q in (0, 0.5, 1)]), WHITE, 0.0, vary=0.15)
        k.sheet(np.array([opening, opening + [0, depth, 0]]), (0.33, 0.33, 0.29))
        for rr, y in ((0.12, -0.05), (0.07, -0.30)):
            k.pipe(opening + [0, y, 0], rr, GOLD, 1.0, 8, up=(0, 1, 0))
        k.lathe((cx, -0.1, zs + ra + 0.35), [(0.02, -0.5), (0.35, -0.3), (0.42, 0), (0.2, 0.35), (0.02, 0.5)], GOLD, 1.0, 12)
        k.sheet(np.array([[(x, depth, z) for x in (cx - w / 2, cx + w / 2)] for z in ((-0.2, h) if back else (ht, h))]), (0.045, 0.060, 0.060))
        # shelves of window behind the arch, some lit
        for x in np.linspace(cx - ra + 0.9, cx + ra - 0.9, 4) if back else ():
            for z in (1.2, 3.4):
                k.pipe([(x - 0.6, depth - 0.1, z - 0.9), (x - 0.6, depth - 0.1, z + 0.7), (x, depth - 0.1, z + 1.0), (x + 0.6, depth - 0.1, z + 0.7), (x + 0.6, depth - 0.1, z - 0.9)], 0.06, GOLD, 1, 6, up=(0, 1, 0))
        if windows:
            for x in np.linspace(cx - w / 2 + 1.3, cx + w / 2 - 1.3, 4):
                z0, z1 = h * 0.79, h * 0.90
                b = np.linspace(0, math.pi, 9)
                fr = np.concatenate([[[x + 0.45, -0.08, z0]], np.stack([x + 0.45 * np.cos(b), 0 * b - 0.08, z1 + 0.45 * np.sin(b)], -1), [[x - 0.45, -0.08, z0]]])
                k.pipe(fr, 0.07, GOLD, 1, 6, up=(0, 1, 0))
                (g_ if rng.random() < 0.22 else k).sheet(np.array([fr + [0, 0.06, 0], np.array([x, -0.02, z0 + 0.4]) + 0 * fr]), (0.02, 0.035, 0.035))
        k.sheet(np.array([[(cx - w / 2, 0.02, z), (cx + w / 2, 0.02, z)] for z in (ht, h)]), NAVY if (i + seed) % 2 else (0.10, 0.17, 0.22), vary=0.2)
    for i in range(bays + 1):  # fluted piers with gold collars
        x = -W / 2 + i * w
        a = np.linspace(0, 2 * math.pi, 41)
        k.sheet(np.array([[(x + (0.62 * q + 0.04 * math.cos(b * 10)) * math.cos(b), -0.35 + (0.62 * q + 0.04 * math.cos(b * 10)) * math.sin(b), z) for b in a] for z, q in ((-0.3, 1.45), (0.5, 1.4), (0.7, 1.05), (h * 0.4, 0.95), (h * 0.72, 1.0), (h * 0.75, 1.35), (h * 0.78, 1.35))]), WHITE, vary=0.1)
        for z in (0.62, h * 0.40, h * 0.735):
            k.lathe((x, -0.35, z), [(0.70, 0), (0.80, 0.06), (0.80, 0.14), (0.70, 0.2)], GOLD, 1.0, 24)
    for z, d, c, m in ((h * 0.75, 1.1, WHITE, 0), (h * 0.735, 1.25, GOLD, 1), (h, 0.9, WHITE, 0), (h - 0.18, 1.0, GOLD, 1)):
        k.block((0, -d / 2 + 0.3, z), (W + 0.8, d, 0.24 if not m else 0.10), c, m)
    if top:
        for z0, y in ((h * 0.75, -0.72), (h, -0.5)):
            for x in np.arange(-W / 2, W / 2 + 0.01, 0.5):
                if rng.random() < 0.9:
                    k.lathe((x, y, z0 + 0.1), [(0.10, 0), (0.06, 0.12), (0.12, 0.34), (0.05, 0.62), (0.09, 0.75)], WHITE, 0, 8)
            k.pipe([(-W / 2, y, z0 + 0.90), (0, y, z0 + 0.9), (W / 2, y, z0 + 0.90)], 0.09, GOLD, 1, 8, up=(0, 1, 0))
    return k, g_


def dome(seed=2, r=4.6, drum=4.0):
    """A round house: a drum with arched windows under a ribbed dome that has lost some of its panels."""
    rng = np.random.default_rng(seed)
    k, g_ = Kit(), Kit()
    a = np.linspace(0, 2 * math.pi, 65)
    k.sheet(np.array([[(r * q * math.cos(b), r * q * math.sin(b), z) for b in a] for z, q in ((-0.4, 1.06), (0.5, 1.05), (0.7, 1.0), (drum - 0.3, 1.0), (drum, 1.08), (drum + 0.25, 1.08))]), WHITE)
    for i in range(12):
        b = 2 * math.pi * i / 12
        d, t = np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0])
        c = np.linspace(0, math.pi, 11)
        fr = np.concatenate([[d * (r + 0.03) + t * 0.62 + [0, 0, 0.9]], [d * (r + 0.03) + t * 0.62 * math.cos(q) + [0, 0, drum * 0.62 + 0.62 * math.sin(q)] for q in c], [d * (r + 0.03) - t * 0.62 + [0, 0, 0.9]]])
        k.pipe(np.concatenate([fr, fr[:1]]), 0.08, GOLD, 1, 6)
        (g_ if rng.random() < 0.3 else k).sheet(np.array([fr, fr.mean(0) + 0 * fr]) + d * 0.0, (0.018, 0.032, 0.034))
        k.pipe([d * (r + 0.05) + t * (r * 0.26) + [0, 0, z] for z in (0.6, drum - 0.3)], 0.10, GOLD, 1, 6)
    prof = lambda q: (r * 1.02 * math.cos(q) ** 0.85, drum + 0.25 + r * 0.98 * math.sin(q))  # noqa: E731
    for i in range(16):
        b0, b1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        for j in range(6):
            if rng.random() < 0.17:
                continue
            q = np.linspace(j / 6 * 1.45, (j + 1) / 6 * 1.45, 4)
            k.sheet(np.array([[(prof(x)[0] * math.cos(b), prof(x)[0] * math.sin(b), prof(x)[1]) for b in np.linspace(b0, b1, 5)] for x in q]), NAVY if (i * 3 + j + seed) % 4 else WHITE, thick=0.06, vary=0.25)
        k.pipe([(prof(x)[0] * math.cos(b0) * 1.012, prof(x)[0] * math.sin(b0) * 1.012, prof(x)[1]) for x in np.linspace(0, 1.45, 16)], 0.09, GOLD, 1, 6)
    k.lathe((0, 0, drum + r * 1.2), [(0.7, -0.2), (0.75, 0.0), (0.3, 0.25), (0.5, 0.7), (0.16, 1.2), (0.05, 2.0), (0.01, 2.4)], GOLD, 1, 14)
    return k, g_


# ---------------------------------------------------------------------------- the deck, with its holes
HOLES = [(-34.5, -105.5, 9.6, 9.0), (-9.0, -106.0, 8.0, 8.6)]  # centre x, y, half sizes: the strip between them is the arch in reference 37


def hole(X, Y, seed=0, grow=0.0):
    """How far inside a hole each point is: above 0 is open water."""
    d = np.full(X.shape, -9.0)
    w = K.fbm(np.stack([X.ravel() / 2.6, Y.ravel() / 2.6, 0 * X.ravel() + seed], -1), 4, 31 + seed).reshape(X.shape)
    for cx, cy, hx, hy in HOLES:
        q = ((np.abs(X - cx) / hx) ** 2.6 + (np.abs(Y - cy) / hy) ** 2.6) ** (1 / 2.6)
        d = np.maximum(d, (1 - q) * min(hx, hy))
    return d + 1.5 * w + grow


def deck(mats, coll):
    """The street itself: a paved crust over broken structure, sagging toward the holes, arched underneath."""
    x1, x0 = J.RACE_STREET_X
    xs, ys = np.arange(x0 - 42, x1 + 32, 0.28), np.arange(-124.0, -85.9, 0.28)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    noise = lambda s, sc: K.fbm(np.stack([X.ravel() / sc, Y.ravel() / sc, 0 * X.ravel() + s], -1), 4, s).reshape(X.shape)  # noqa: E731
    k = Kit()
    zt = J.CITY_Z + 0.10 * noise(3, 9.0)
    out = []
    for layer, (seed, grow, t0, col) in enumerate(((0, 0.0, 0.0, None), (1, -0.55, 0.32, RUBBLE), (2, 0.15, 0.62, (0.10, 0.11, 0.105)))):
        d = hole(X, Y, seed, grow)
        keep = d < 0
        near = K.smoothstep(-4.0, 0.0, d)
        top = zt - 0.45 * near ** 2 - t0
        if layer == 0:
            th = 0.30 + 0 * X
        else:
            span = np.abs(Y - J.RACE_STREET[1]) / 13.0
            arch = 0.65 + 3.4 * np.clip(span, 0, 1.2) ** 2.2
            th = (0.55 if layer == 1 else arch) + 0.35 * np.abs(noise(9 + layer, 1.1))
        bot = top - th
        ids = -np.ones(X.shape, int)
        ids[keep] = np.arange(keep.sum())
        nv = int(keep.sum())
        tv = np.stack([X[keep], Y[keep], top[keep]], -1)
        bv = np.stack([X[keep], Y[keep], bot[keep]], -1)
        a, b, c, e = ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:]
        ok = (a >= 0) & (b >= 0) & (c >= 0) & (e >= 0)
        f = np.stack([a[ok], b[ok], c[ok], e[ok]], -1)
        # the broken edge: every boundary edge gets a rough wall
        ed = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]])
        key = {}
        for i, j in ed:
            key[(i, j)] = 1
        bd = np.array([(i, j) for i, j in key if (j, i) not in key])
        rng = np.random.default_rng(layer)
        mid = tv * 0.5 + bv * 0.5
        mid[:, :2] += rng.normal(0, 0.13, (nv, 2)) * (0.6 if layer == 0 else 1.6)
        tv2 = tv.copy()
        if layer:
            tv2[np.unique(bd)] += rng.normal(0, 0.09, (len(np.unique(bd)), 3))
        V = np.concatenate([tv2, mid, bv])
        F = [f, f[:, ::-1] + 2 * nv, np.stack([bd[:, 1], bd[:, 0], bd[:, 0] + nv, bd[:, 1] + nv], -1), np.stack([bd[:, 1] + nv, bd[:, 0] + nv, bd[:, 0] + 2 * nv, bd[:, 1] + 2 * nv], -1)]
        o = K.mesh_object(f"street_deck{layer}", V, np.concatenate(F), mats["paving"] if layer == 0 else mats["drowned"], coll, smooth=False)
        cc = np.tile(np.array([*(col or RUBBLE), 0.0], np.float32), (len(V), 1))
        o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", cc.ravel())
        out.append(o)
    # gold bands clamped over the crust near the breaks, and torn bars hanging out of it
    rng = np.random.default_rng(77)
    for i in range(520):
        x, y = rng.uniform(x0 - 12, x1 + 4), rng.uniform(-119, -92)
        d = hole(np.array([[x]]), np.array([[y]]), 1, -0.55)[0, 0]
        if -0.5 < d < 0.25:
            c = min(HOLES, key=lambda h: math.hypot(h[0] - x, h[1] - y))
            v = K.unit([c[0] - x + rng.normal(0, 3), c[1] - y + rng.normal(0, 3), -1.0])
            p = np.array([x, y, J.CITY_Z - rng.uniform(0.7, 1.6)])
            ln = rng.uniform(0.5, 1.9)
            k.pipe([p - v * 0.5, p, p + v * ln * 0.5 + [0, 0, -0.05], p + v * ln * 0.8 + [0, 0, -ln * 0.35], p + v * ln * 0.9 + [0, 0, -ln * 0.7]], 0.028, (0.17, 0.085, 0.045), 0.5, 5)
    for x in (-22.5, -20.0, -1.5, 1.2, 9.0):  # ribs carrying the arch
        for s in (0,):
            y = np.linspace(-119.5, -90.5, 60)
            sp = np.abs(y - J.RACE_STREET[1]) / 13.0
            z = J.CITY_Z - 1.45 - 3.4 * np.clip(sp, 0, 1.2) ** 2.2 - 0.3
            k.pipe(np.stack([x + 0 * y, y, z], -1), 0.20, GOLD, 1.0, 8, up=(1, 0, 0), flat=0.8)
            k.rivets([(x - 0.22, yy, np.interp(yy, y, z)) for yy in np.arange(-118, -92, 0.8)], 0.05)
    out.append(k.ob("street_ribs", mats["drowned"], coll))
    return out


# ---------------------------------------------------------------------------- what grows on it
def reef_mat(name, base, tip, gloss=0.5):
    """Living things: dark at the foot, bright at the tips, light coming through. The 'tip' attribute says how far along."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    tp = n("ShaderNodeAttribute", attribute_name="tip").outputs["Fac"]
    r = n("ShaderNodeObjectInfo").outputs["Random"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    c = n.mix(n.math("ADD", n.math("MULTIPLY", tp, 0.85), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(pos, 9.0, 4), 0.5), 0.8), clamp=True), base, tip)
    c = n("ShaderNodeHueSaturation", {"Hue": n.math("MULTIPLY_ADD", r, 0.07, 0.465), "Saturation": 1.0, "Value": n.math("MULTIPLY_ADD", r, 0.6, 0.65), "Color": c}).outputs[0]
    t.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = gloss
    lit = n.math("MULTIPLY", fine_caustics(n, pos), 0.12)
    b.inputs["Emission Color"].default_value = (0.5, 0.95, 0.6, 1)
    t.links.new(lit, b.inputs["Emission Strength"])
    tr = n("ShaderNodeBsdfTranslucent", {"Color": c})
    mx = n("ShaderNodeMixShader", {0: 0.32, 1: b.outputs[0], 2: tr.outputs[0]})
    out = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL")
    t.links.new(mx.outputs[0], out.inputs[0])
    t.links.new(n("ShaderNodeBump", {"Height": n("ShaderNodeTexVoronoi", {"Vector": pos, "Scale": 34.0}).outputs["Distance"], "Strength": 0.35, "Distance": 0.02}).outputs[0], b.inputs["Normal"])
    return m


class Grow(K.Bag):
    def __init__(self):
        super().__init__()
        self.t = []

    def tip(self, vals):
        self.t.append(np.asarray(vals, np.float32).ravel())

    def tube(self, pts, r, t0, t1, n=7, flat=1.0, up=(0.2, 0.35, 0.4)):
        K.tube(self, np.asarray(pts, float), r, up=up, flat=flat, n=n)
        self.tip(np.repeat(np.linspace(t0, t1, len(pts)), n))

    def ob(self, name, mat):
        o = self.build(name, mat)
        o.data.attributes.new("tip", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(self.t))
        return o


def grow(kind, seed):
    rng = np.random.default_rng(seed)
    b = Grow()
    if kind == "staghorn":  # antler branches with blunt, pale tips
        def limb(p, d, r, ln, dep):
            m_ = 6
            pts = [p]
            for i in range(m_):
                d = K.unit(d + rng.normal(0, 0.13, 3) + [0, 0, 0.09])
                pts.append(pts[-1] + d * ln / m_)
            t0 = 1 - (dep + 1) / 5
            b.tube(pts + [pts[-1] + d * r * 0.5, pts[-1] + d * r * 0.8], np.r_[np.linspace(r, r * 0.74, m_ + 1), r * 0.55, r * 0.05], t0, t0 + 0.24, 7)
            if dep:
                for _ in range(rng.integers(2, 5)):
                    i = rng.integers(2, m_ + 1)
                    e = K.unit(np.cross(d, rng.normal(0, 1, 3)))
                    limb(pts[i], K.unit(d * 0.75 + e * 0.75), r * 0.74, ln * rng.uniform(0.6, 0.85), dep - 1)
        for _ in range(7):
            a = rng.uniform(0, 6.28)
            limb(np.array([0.12 * math.cos(a), 0.12 * math.sin(a), -0.05]), K.unit([math.cos(a) * 0.7, math.sin(a) * 0.7, 1]), 0.032, 0.24, 3)
    elif kind == "tubes":  # a crowd of open-mouthed tube sponges, no two alike
        for _ in range(26):
            a, q = rng.uniform(0, 6.28), abs(rng.normal(0, 0.26))
            h, r = rng.uniform(0.16, 0.62) * (1.2 - q), rng.uniform(0.028, 0.065)
            z = np.array([0, 0.25, 0.55, 0.8, 0.95, 1.0, 1.0, 0.9, 0.55])
            k = np.array([0.72, 0.82, 0.90, 1.05, 1.22, 1.20, 0.98, 0.78, 0.60])
            ln = np.stack([q * math.cos(a) + 0.35 * z * h * math.cos(a), q * math.sin(a) + 0.35 * z * h * math.sin(a), h * z - 0.03], -1)
            ph, w = rng.uniform(0, 6.28), np.linspace(0, 2 * math.pi, 17)
            g = np.array([[c + [r * kk * (1 + 0.10 * math.sin(3 * x + ph + 4 * zz)) * math.cos(x), r * kk * (1 + 0.10 * math.sin(3 * x + ph + 4 * zz)) * math.sin(x), 0.012 * math.sin(4 * x + ph) * (zz > 0.9)] for x in w] for c, kk, zz in zip(ln, k, z)])
            b.grid(g)
            b.tip(np.repeat([0, 0.15, 0.4, 0.7, 1, 1, 0.6, 0.1, 0], 17))
    elif kind == "cauliflower":  # soft knobbly heads
        for _ in range(9):
            c = np.array([*rng.normal(0, 0.22, 2), 0])
            for _ in range(26):
                d = K.unit(np.append(rng.normal(0, 1, 2), abs(rng.normal(0, 1))))
                r = rng.uniform(0.045, 0.085)
                p = c + d * rng.uniform(0.10, 0.17)
                u, v = np.meshgrid(np.linspace(0, 2 * math.pi, 9), np.linspace(0, math.pi, 6))
                s = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1)
                b.grid(p + s * r * (1 + 0.16 * np.sin(5 * u + 9 * v))[..., None])
                b.tip(np.clip((s @ d) * 0.5 + 0.5, 0, 1))
    elif kind == "lettuce":  # ruffled plates in a rosette
        for i in range(13):
            a, q = i * 2.4, 0.05 + 0.02 * i
            d = np.array([math.cos(a), math.sin(a), 0])
            t_ = np.array([-d[1], d[0], 0])
            R, sp = rng.uniform(0.28, 0.5), rng.uniform(0.9, 1.3)
            u, v = np.linspace(-1, 1, 34), np.linspace(0, 1, 9)
            ph = rng.uniform(0, 6)
            g = np.array([[d * q + d * R * vv * math.cos(uu * sp) * 0.75 + t_ * R * vv * math.sin(uu * sp) + np.array([0, 0, R * (0.85 * vv ** 0.7) + 0.075 * vv ** 2 * math.sin(uu * 15 + ph)]) for uu in u] for vv in v])
            b.grid(g)
            b.tip(np.repeat(v ** 2, 34))
    elif kind == "fan":  # a sea fan: a fine net of branches in one plane
        def limb(p, a, r, ln, dep):
            m_ = 5
            pts, q = [p], a
            for _ in range(m_):
                q += rng.normal(0, 0.10)
                pts.append(pts[-1] + np.array([math.sin(q), rng.normal(0, 0.05), math.cos(q)]) * ln / m_)
            b.tube(pts, np.linspace(r, r * 0.7, m_ + 1), 1 - (dep + 1) / 6, 1 - dep / 6, 5)
            if dep:
                for s in (-1, 1) if dep > 1 else (rng.choice([-1, 1]),):
                    limb(pts[-1], a + s * rng.uniform(0.18, 0.5), r * 0.7, ln * rng.uniform(0.7, 0.95), dep - 1)
                if rng.random() < 0.8:
                    limb(pts[rng.integers(2, 5)], a + rng.choice([-1, 1]) * rng.uniform(0.5, 0.9), r * 0.6, ln * 0.75, dep - 1)
        limb(np.array([0, 0, -0.05]), 0.0, 0.028, 0.24, 5)
    elif kind == "grass":  # eelgrass bending one way in the current
        n_ = 130
        for _ in range(n_):
            x, y = rng.normal(0, 0.42, 2)
            h, w = rng.uniform(0.7, 1.9), rng.uniform(0.014, 0.030)
            t = np.linspace(0, 1, 13)
            lean, ph = rng.uniform(0.7, 1.35), rng.uniform(0, 6.28)
            ang = lean * t ** 0.8 * 1.35
            dx = np.cumsum(np.sin(ang)) * h / 13
            dz = np.cumsum(np.cos(ang)) * h / 13
            sw = 0.05 * np.sin(6 * t + ph) * t
            hd = rng.normal(0, 0.28)
            c = np.stack([x + dx * math.cos(hd) - sw * math.sin(hd), y + dx * math.sin(hd) + sw * math.cos(hd), dz - 0.04], -1)
            s = np.array([-math.sin(hd + 0.5), math.cos(hd + 0.5), 0.25])
            ww = w * np.minimum(1, (1.02 - t) * 4)
            b.grid(np.stack([c - s * ww[:, None], c + [0, 0, 0.004], c + s * ww[:, None]], 1))
            b.tip(np.repeat(t ** 0.8, 3))
    elif kind == "kelp":  # a hanging strand with leaves down both sides
        for _ in range(5):
            x, y = rng.normal(0, 0.10, 2)
            ln = rng.uniform(1.1, 3.0)
            m_ = 22
            t = np.linspace(0, 1, m_)
            ph = rng.uniform(0, 6.28)
            c = np.stack([x + 0.10 * np.sin(4 * t + ph) + 0.18 * t, y + 0.08 * np.cos(3 * t + ph), -ln * t], -1)
            b.tube(c, 0.011 * (1.1 - t * 0.6), 0.1, 0.5, 5)
            for i in range(1, m_):
                for s in (-1, 1):
                    a = ph + i * 0.5 + (s > 0) * math.pi
                    d = K.unit([math.cos(a), math.sin(a), -0.9])
                    sd = K.unit(np.cross(d, (0.1, 0.2, 1)))
                    q = np.linspace(0, 1, 6)
                    l_, w = rng.uniform(0.14, 0.26), rng.uniform(0.018, 0.032)
                    mid = c[i] + d * (l_ * q)[:, None] + np.array([0, 0, -1]) * (0.10 * q ** 2)[:, None] + sd * (0.018 * np.sin(q * 8))[:, None]
                    ww = w * np.sin(math.pi * np.clip(q * 0.9 + 0.08, 0, 1))
                    b.grid(np.stack([mid - sd * ww[:, None], mid + sd * ww[:, None]], 1))
                    b.tip(np.repeat(0.35 + 0.65 * q, 2))
    elif kind == "turf":  # low algae and sponge crust that softens every hard line
        for _ in range(80):
            x, y = rng.normal(0, 0.40, 2)
            h, a = rng.uniform(0.08, 0.30), rng.uniform(0, 6.28)
            t = np.linspace(0, 1, 5)
            c = np.stack([x + 0.10 * t ** 2 * math.cos(a) + 0.07 * t, y + 0.10 * t ** 2 * math.sin(a), h * t - 0.02], -1)
            s = np.array([-math.sin(a), math.cos(a), 0]) * 1.0
            ww = rng.uniform(0.008, 0.02) * np.minimum(1, (1.05 - t) * 3)
            b.grid(np.stack([c - s * ww[:, None], c + s * ww[:, None]], 1))
            b.tip(np.repeat(t, 2))
    return b


REEF = {"staghorn": 3, "tubes": 3, "cauliflower": 2, "lettuce": 2, "fan": 2, "grass": 3, "kelp": 3, "turf": 2}


def make_reef(keep):
    c = {"rose": ((0.26, 0.035, 0.060), (0.86, 0.30, 0.34)), "coral": ((0.42, 0.060, 0.035), (0.95, 0.42, 0.26)), "violet": ((0.13, 0.055, 0.24), (0.56, 0.38, 0.74)),
         "gold": ((0.28, 0.16, 0.030), (0.80, 0.62, 0.24)), "cream": ((0.28, 0.20, 0.12), (0.80, 0.70, 0.52)), "teal": ((0.03, 0.12, 0.13), (0.25, 0.55, 0.52))}
    mats = {k: reef_mat("JAL_Reef_" + k, *v) for k, v in c.items()}
    mats["leaf"] = reef_mat("JAL_Reef_leaf", (0.028, 0.070, 0.008), (0.34, 0.42, 0.055), 0.42)
    pal = {"staghorn": ("rose", "coral", "violet"), "tubes": ("rose", "violet", "coral"), "cauliflower": ("violet", "rose"), "lettuce": ("gold", "teal"), "fan": ("violet", "coral"),
           "grass": ("leaf",) * 3, "kelp": ("leaf",) * 3, "turf": ("leaf", "gold")}
    names = {}
    for kind, n_ in REEF.items():
        names[kind] = []
        for i in range(n_):
            nm = f"reef_{kind}{i}"
            keep(nm, grow(kind, 900 + 17 * i + len(kind)).ob(nm, mats[pal[kind][i]]))
            names[kind].append(nm)
    return names


def fish():
    """A slim silver fish, 14 cm: a real body, a forked tail and fins."""
    k = Kit()
    x = np.linspace(0, 1, 12)
    h = 0.021 * np.sin(np.pi * np.clip(x * 0.88 + 0.06, 0, 1)) ** 0.8 * (1 - 0.35 * x)
    a = np.linspace(0, 2 * math.pi, 9)
    k.grid(np.array([[(0.07 - 0.14 * q, 0.42 * hh * math.cos(b), hh * math.sin(b)) for b in a] for q, hh in zip(x, h)]))
    k.paint((0.62, 0.70, 0.68), 0.9)
    v = np.concatenate(k.v)
    k.c[0][v[:, 2] > 0.006, :3] = (0.05, 0.11, 0.13)
    k.add([[-0.068, 0, 0], [-0.105, 0, 0.026], [-0.090, 0, 0], [-0.105, 0, -0.026]], [[0, 1, 2, 2], [0, 2, 3, 3]])
    k.add([[0.01, 0, 0.018], [-0.02, 0, 0.034], [-0.035, 0, 0.012]], [[0, 1, 2, 2]])
    k.paint((0.35, 0.42, 0.42), 0.5)
    return k


# ---------------------------------------------------------------------------- putting it together
def build(keep, put, log, seed=17):
    """The street deck, the avenue below, the tram, lamps, arcades and domes, the reef on them, fish, light and three racers."""
    import jaladhi_folk as F
    rng = np.random.default_rng(seed)
    coll = _coll("street")
    ry, z, az = J.RACE_STREET[1], J.CITY_Z, J.AVENUE_Z
    mats = {"drowned": drowned(), "paving": drowned("JAL_Paving", True), "glass": glass(), "warm": glow("JAL_OldLight", (0.62, 0.95, 0.60), 1.6), "lamp": glow("JAL_LampGlow", (0.72, 1.0, 0.70), 2.6)}

    def piece(nm, pair, second="glass"):
        k, g_ = pair
        keep(nm, k.ob(nm, mats["drowned"]))
        if g_.v:
            keep(nm + "_b", g_.ob(nm + "_b", mats[second]))

    def place(nm, loc, yaw=0.0, scale=1.0, tilt=(0, 0)):
        import jaladhi_town as T
        for q in (nm, nm + "_b"):
            if q in T.LIB:
                put(q, loc, yaw, scale, "street", tilt)
    for i in range(3):
        piece(f"st_shop{i}", shop(40 + i, body=(NAVY, (0.055, 0.115, 0.150), (0.17, 0.045, 0.050))[i], eyes=i != 2))
    piece("st_tram", tram())
    piece("st_horn", horn(), "lamp")
    piece("st_arcade", arcade(), "warm")
    piece("st_viaduct", arcade(11, bays=4, w=8.0, h=8.6, windows=False, back=False), "warm")
    piece("st_dome0", dome(2), "warm")
    piece("st_dome1", dome(3, 3.6, 5.2), "warm")
    reef = make_reef(keep)
    deck(mats, coll)
    # the avenue's floor
    X, Y = np.meshgrid(np.arange(-84, 46, 0.5), np.arange(-124, -86, 0.5), indexing="ij")
    Z = az + 0.08 * K.fbm(np.stack([X.ravel() / 5, Y.ravel() / 5, 0 * X.ravel()], -1), 3, 6).reshape(X.shape)
    b = K.Bag()
    b.grid(np.stack([X, Y, Z], -1).transpose(1, 0, 2))
    b.build("avenue_floor", mats["paving"], coll)
    # arcades down both sides, hidden behind them the old foundations
    for x in np.arange(-70, 44, 24.0):
        place("st_arcade", (x, ry + 14.2, az), 0.0)
        place("st_arcade", (x + 9, ry - 14.2, az), math.pi)
    place("st_viaduct", (4.0, ry, az), -math.pi / 2)
    place("st_viaduct", (21.0, ry, az), -math.pi / 2)
    place("st_viaduct", (-66.0, ry, az), math.pi / 2)
    # on the street
    place("st_shop0", (-22.8, ry + 9.4, z - 0.1), math.radians(-56), 1.0, (0.02, -0.03))
    place("st_shop1", (-19.6, ry - 13.4, z - 0.1), math.radians(-128), 1.0, (-0.02, 0.05))
    for x, side, i, yaw, s in ((-52, 1, 1, 0.05, 1.0), (-50, -1, 0, 3.1, 1.0), (-61, 1, 2, -0.05, 1.05), (-60, -1, 1, 3.2, 1.0), (3.0, 1, 2, -0.9, 1.1), (5.0, -1, 0, -2.2, 1.1), (14.0, 1, 0, 0.0, 1.0), (15.0, -1, 2, 3.14, 1.0)):
        place(f"st_shop{i}", (x, ry + side * 9.0, z - 0.1), yaw, s, (rng.normal(0, 0.03), rng.normal(0, 0.03)))
    for i, (x, y, s) in enumerate(((-3.0, ry + 23, 1.15), (12.0, ry + 26, 1.3), (-2.0, ry - 25, 1.2), (14.0, ry - 26, 1.3), (-40.0, ry - 25, 1.1), (24.0, ry + 15, 1.2), (26.0, ry - 14, 1.1), (-56, ry + 26, 1.2))):
        place(f"st_dome{i % 2}", (x, y, z - 0.6), rng.uniform(0, 3), s, (rng.normal(0, 0.05), rng.normal(0, 0.05)))
    # the avenue: the tram on its side, horn lamps leaning over the way
    place("st_tram", (-7.5, ry - 6.4, az + 0.35), math.radians(186), 1.0, (math.radians(16), math.radians(1.5)))
    for x, y, yaw, s, t in ((-16.5, ry + 7.6, -100, 1.0, 0.03), (-2.0, ry + 6.6, -96, 0.95, -0.05), (-5.5, ry - 10.8, 74, 0.95, 0.02), (11.0, ry + 7.0, -92, 0.9, 0.0), (-46, ry + 7.5, -84, 1.0, 0.05)):
        place("st_horn", (x, y, az), math.radians(yaw), s, (t, t))
    k = Kit()  # rubble under the holes: slabs of the fallen street
    for cx, cy, hx, hy in HOLES:
        for _ in range(46):
            x, y, s = cx + rng.normal(0, hx * 0.7), cy + rng.normal(0, hy * 0.6), rng.uniform(0.25, 1.0) ** 2 * 2.6
            if abs(y - ry + 6.4) < 3.0 and -17 < x < 2:
                continue
            k.block((x, y, az + 0.18 * s), (s * rng.uniform(0.7, 1.6), s, rng.uniform(0.25, 0.45)), RUBBLE if rng.random() < 0.6 else (0.40, 0.39, 0.33), 0.0, rng.uniform(0, 3), 0.05, rng.normal(0, 16))
    k.ob("street_rubble", mats["drowned"], coll)
    log("street pieces")

    # growth: rays find real surfaces, so everything is rooted in something
    import bpy as _b
    from mathutils import Vector
    _b.context.view_layer.update()
    dg, sc = _b.context.evaluated_depsgraph_get(), _b.context.scene

    def root(o, d, far):
        ok, p, nn, _, ob, _ = sc.ray_cast(dg, Vector(o), Vector(d), distance=far)
        return (p, nn if nn.dot(Vector(d)) < 0 else -nn, ob.name) if ok else None

    def plant(kind, p, nn, s, lean=0.6, yaw=None):
        q = (nn * (1 - lean) + Vector((0, 0, lean))).normalized() if kind != "kelp" else Vector((0, 0, 1))
        o = put(rng.choice(reef[kind]), p - nn * 0.03, 0, s, "street")
        e = q.to_track_quat("Z", "Y").to_matrix() @ __import__("mathutils").Matrix.Rotation(rng.uniform(0, 6.28) if yaw is None else yaw, 3, "Z")
        o.rotation_euler = e.to_euler()
    # a hard, uneven border of reef round both holes and along the shopfronts; meadows in between
    clumps = [(rng.uniform(-60, 16), rng.uniform(-120, -90)) for _ in range(60)]
    CORAL = ("staghorn", "tubes", "cauliflower", "lettuce", "fan")
    n = 0
    for _ in range(9000):
        x, y = rng.uniform(-60, 20), rng.uniform(-122, -88)
        d = hole(np.array([[x]]), np.array([[y]]))[0, 0]
        near = min(math.hypot(x - a, y - c) for a, c in clumps)
        edge = math.exp(-(d / 1.1) ** 2)
        side = K.smoothstep(6.0, 9.0, abs(y - ry)) if d < -0.2 else 0
        pr = max(0.85 * edge * (near < 5.5), 0.55 * side * (near < 3.2), 0.05)
        if rng.random() > pr or d > 0.1:
            continue
        h = root((x, y, z + 0.9), (0, 0, -1), 2.2)
        if not h:
            continue
        kind = rng.choice(CORAL, p=(0.34, 0.24, 0.20, 0.14, 0.08)) if near < 5.5 else rng.choice(("turf", "grass"))
        plant(kind, h[0], h[1], rng.uniform(0.55, 1.5) * (1.25 if edge > 0.5 else 1.0))
        n += 1
    for cx, cy, hx, hy in HOLES:  # on the broken faces and arches: rays from inside each hole outward
        for _ in range(900):
            a = rng.uniform(0, 2 * math.pi)
            dv = (math.cos(a), math.sin(a), rng.uniform(-0.05, 0.25))
            h = root((cx, cy, z - rng.uniform(0.05, 3.4)), dv, 16)
            if h and h[2].startswith("street"):
                plant(rng.choice(("turf", "kelp", "cauliflower", "tubes", "staghorn", "kelp"), p=(0.34, 0.26, 0.12, 0.10, 0.12, 0.06)), h[0], h[1], rng.uniform(0.5, 1.25), 0.35)
                n += 1
    for _ in range(3400):  # rain down on roofs, canopies, the tram, the avenue
        x, y = rng.uniform(-48, 18), rng.uniform(-121, -89)
        lo = rng.random() < 0.6
        h = root((x, y, (z - 5.0) if lo else -3.0), (0, 0, -1), 20)
        if not h or h[1].z < 0.12:
            continue
        nm = h[2]
        if nm.startswith(("st_tram", "st_shop", "st_horn")):
            plant(rng.choice(("turf", "kelp", "grass", "staghorn", "cauliflower"), p=(0.40, 0.22, 0.20, 0.10, 0.08)), h[0], h[1], rng.uniform(0.5, 1.0))
        elif nm.startswith(("avenue", "street_rubble")):
            m = K.vnoise(np.array([[x / 4.2, y / 3.2, 0.3]]), 8)[0]
            path = abs(y - ry - 2.2 - 1.5 * math.sin(x / 7)) < 2.1  # the clear way down the middle
            if path or m < -0.15:
                continue
            plant(rng.choice(("grass", "turf", "staghorn", "tubes", "cauliflower"), p=(0.66, 0.10, 0.10, 0.08, 0.06)), h[0], h[1], rng.uniform(0.7, 1.35), yaw=rng.normal(-0.5, 0.3))
        elif nm.startswith("street_deck"):
            continue
        else:
            plant("turf", h[0], h[1], rng.uniform(0.5, 1.0))
        n += 1
    for _ in range(1500):  # curtains of kelp from canopies, cornices and arches: rays going up find undersides, rays sideways find walls
        x, y = rng.uniform(-46, 16), ry + rng.choice([-1, 1]) * rng.uniform(7, 14.0)
        h = root((x, y, az + rng.uniform(1.0, 6.0)), (rng.normal(0, 0.5), rng.normal(0, 0.5), 1), 12)
        if h and not h[2].startswith("king"):
            plant("kelp", h[0], h[1], rng.uniform(0.6, 1.4))
            n += 1
    log("street reef", n)

    # a river of silver fish through the arch
    keep("st_fish", fish().ob("st_fish", _fish_mat()))
    from mathutils import Euler
    ctrl = np.array([[8, -99, -21.0], [-3, -101.5, -20.4], [-12, -105.0, -18.9], [-21, -109.5, -17.6], [-30, -115.5, -16.4]])
    tt = np.linspace(0, 1, len(ctrl))
    at = lambda t: np.array([np.interp(t, tt, ctrl[:, i]) for i in range(3)]) + [0, 0, 0.5 * math.sin(t * 9)]  # noqa: E731
    for _ in range(2400):
        t = rng.beta(1.6, 1.5)
        w = 0.35 + 1.0 * math.sin(math.pi * t)
        p, d = at(t) + rng.normal(0, 1, 3) * [0.5 * w, 0.8 * w, 0.42 * w], K.unit(at(min(1, t + 0.02)) - at(max(0, t - 0.02)))
        o = put("st_fish", p, 0, rng.uniform(0.9, 1.7), "street")
        o.rotation_euler = Euler((rng.normal(0, 0.15), -math.asin(d[2]) + rng.normal(0, 0.08), math.atan2(d[1], d[0]) + rng.normal(0, 0.10)))

    # three racers, and the breath they leave behind
    who = (("navy", "neela", 1.62, 0, (0, 0, 0)), ("plum", "man", 1.66, 1, (0, 0, 0)), ("teal", "woman", 1.56, 2, (0, 0, 0)))
    spots = ((-30.6, -107.6, -10.15, -20, 1.0), (-27.0, -103.6, -9.9, -12, 1.0), (-24.4, -100.4, -10.9, -16, 1.0))
    bub = []
    for (suit, body, h, i, _), (x, y, zz, yaw, s) in zip(who, spots):
        nm = f"racer{i}"
        keep(nm, F.person(nm, body, h, F.SWIM[i], suit=suit, skin=i, curls=420, curl_len=0.15 if body != "man" else 0.07, flow=(0, 0.75, -0.65), fins=True, detail=2, seed=i))
        o = put(nm, (x, y, zz), 0, s, "street")
        o.rotation_euler = Euler((math.radians(88 + 4 * i), math.radians(-14), math.radians(yaw)), "XYZ")
        hd = Euler((math.radians(90), 0, math.radians(yaw))).to_matrix() @ Vector((0, 0, h * 0.95))
        for _ in range(150):
            q = rng.uniform(0, 1) ** 0.7
            bub.append((np.array([x, y, zz]) + np.array(hd) * (1 - 2.1 * q) + [rng.normal(0, 0.10 + 0.25 * q), rng.normal(0, 0.10 + 0.2 * q), 0.12 + 0.9 * q + rng.normal(0, 0.12 + 0.12 * q)], rng.uniform(0.006, 0.030) * (1 + q)))
    b = K.Bag()
    u, v = np.meshgrid(np.linspace(0, 2 * math.pi, 9), np.linspace(0, math.pi, 6))
    s_ = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v) * 0.75], -1)
    for p, r in bub:
        b.grid(p + s_ * r)
    b.build("street_bubbles", _bubble_mat(), coll)

    shafts(rng, coll)
    log("street done")


def shafts(rng, coll, sun=(58, 104)):
    """Many fine blades of light falling through the holes and between the roofs, all leaning with the sun, each thinner than a hand to a metre wide."""
    e, a = math.radians(sun[0]), math.radians(sun[1])
    s = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
    d = np.append(-s[:2] / 1.33, 0)
    d[2] = -math.sqrt(1 - d[0] ** 2 - d[1] ** 2)
    b, at = K.Bag(), []
    for _ in range(420):
        if rng.random() < 0.72:
            cx, cy, hx, hy = HOLES[int(rng.random() < 0.72)]
            q = np.array([cx + rng.uniform(-0.8, 0.8) * hx, cy + rng.uniform(-0.8, 0.8) * hy, J.CITY_Z])
            z1 = J.AVENUE_Z
        else:
            q = np.array([rng.uniform(-30, 26), rng.uniform(-126, -84), J.CITY_Z])
            z1 = J.CITY_Z
        p0, p1 = q + d * ((-0.3 - q[2]) / d[2]), q + d * ((z1 - q[2]) / d[2])
        side = K.unit(np.cross(d, (1, 0, 0.0)))
        w = rng.choice([rng.uniform(0.06, 0.25), rng.uniform(0.25, 0.9)])
        kk = rng.uniform(0.2, 1.0) * (1.0 if w < 0.25 else 0.55)
        g = np.array([[p1 + (p0 - p1) * j / 7 + side * w * (i / 6 - 0.5) * (1.5 - 0.5 * j / 7) for i in range(7)] for j in range(8)])
        b.grid(g)
        at += [[i / 6, j / 7, kk] for j in range(8) for i in range(7)]
    o = b.build("sun_shafts", L.rays(), coll)
    o.data.attributes.new("shaft", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(at, np.float32).ravel())
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def _coll(n):
    import jaladhi_town as T
    return T.coll(n)


def _fish_mat():
    m = bpy.data.materials.new("JAL_SilverFish")
    m.use_nodes = True
    n = L.N(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    c = n("ShaderNodeVertexColor", layer_name="Col")
    m.node_tree.links.new(c.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.75
    b.inputs["Roughness"].default_value = 0.22
    m.node_tree.links.new(c.outputs["Color"], b.inputs["Emission Color"])
    m.node_tree.links.new(n.math("MULTIPLY", n("ShaderNodeObjectInfo").outputs["Random"], 0.5), b.inputs["Emission Strength"])
    return m


def _bubble_mat():
    m = bpy.data.materials.new("JAL_Bubble")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = L.N(t)
    f = n("ShaderNodeLayerWeight", {"Blend": 0.55}).outputs["Facing"]
    e = n("ShaderNodeEmission", {"Color": (0.55, 0.95, 0.85, 1), "Strength": 0.75})
    x = n("ShaderNodeMixShader", {0: n.math("MULTIPLY_ADD", n.math("POWER", f, 2.0), 0.8, 0.10), 1: n("ShaderNodeBsdfTransparent").outputs[0], 2: e.outputs[0]})
    t.links.new(x.outputs[0], n("ShaderNodeOutputMaterial").inputs[0])
    return m

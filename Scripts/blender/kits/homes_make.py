"""What both worlds' homes are made with: pieces of bent plate, plank, tin, shell, cloth and rope, each with its own colour, its own run of
grain and a little wrong with it. Nothing here is a box unless somebody would have found a box.

A Maker collects pieces by surface and builds one object. Every point carries "Col" (its colour) and "G" (metres along the piece, metres across
it, and a number of its own), so planks grain the right way, seams stay put and no two pieces wear alike.
"""
import math

import bpy
import numpy as np

import jaladhi_look as L

UP = np.array([0, 0, 1.0])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rot(ax, deg):
    a, (x, y, z) = math.radians(deg), unit(ax)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k
    return m


def move(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = x, y, z
    return m


def size(x, y=None, z=None):
    return np.diag([x, x if y is None else y, x if z is None else z, 1.0])


def bez(pts, n=24):
    """A smooth line through points."""
    p = np.asarray(pts, float)
    if len(p) == 2:
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    t = np.linspace(0, len(p) - 1 - 1e-9, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


class Maker:
    def __init__(self, seed=0):
        self.r = np.random.default_rng(seed)
        self.p, self.M, self.stack, self.k, self.fine = {}, np.eye(4), [], seed * 97 % 1000, 1.0      # fine: how much smaller than a house the thing is, for its grain

    # ---- where we are
    def push(self, *ms):
        self.stack.append(self.M)
        for m in ms:
            self.M = self.M @ m
        return self

    def pop(self):
        self.M = self.stack.pop()

    def at(self, *ms):
        mk = self

        class _:
            def __enter__(self):
                mk.push(*ms)

            def __exit__(self, *a):
                mk.pop()
        return _()

    def world(self, p):
        return np.asarray(p, float) @ self.M[:3, :3].T + self.M[:3, 3]

    def vary(self, col, v=0.12):
        c = np.asarray(col, float)
        return np.clip(c * (1 + self.r.normal(0, v)) + self.r.normal(0, 0.02 * v / 0.12, 3) * c.mean() * 2, 0.004, 0.95)

    # ---- pieces
    def grid(self, kind, P, col, thick=0.0, smooth=True, wrap=False, g=None):
        """A bent sheet, P[rows, columns, 3]. With a thickness it gets a back and an edge."""
        P = np.asarray(P, float)
        if wrap:
            P = np.concatenate([P, P[:, :1]], 1)
        n, m = P.shape[:2]
        self.k += 1
        if g is None:
            a = np.concatenate([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)])
            b = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
            g = np.stack([a, b, np.full((n, m), float(self.k))], -1)
        sheets = [P]
        if thick:
            nn = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
            sheets.append(P - unit(nn) * thick)
        i = np.arange(n * m).reshape(n, m)
        f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        self._add(kind, P.reshape(-1, 3), f, col, g.reshape(-1, 3), smooth)
        if thick:
            Q = sheets[1]
            self._add(kind, Q.reshape(-1, 3), f[:, ::-1], col, g.reshape(-1, 3), smooth)
            e = lambda A: np.concatenate([A[0], A[1:, -1], A[-1, -2::-1], A[-2::-1, 0]])  # noqa: E731
            a, b, ge = e(P), e(Q), e(g)
            k = len(a)
            j = np.arange(k - 1)
            self._add(kind, np.concatenate([a, b]), np.stack([j, j + k, j + k + 1, j + 1], -1), np.asarray(col, float).reshape(-1, 3).mean(0) * 0.8, np.concatenate([ge, ge]), False)

    def _add(self, kind, v, f, col, g, smooth):
        c = np.asarray(col, float)
        c = np.broadcast_to(c, (len(v), 3)) if c.ndim == 1 or len(c) != len(v) else c
        self.p.setdefault(kind, []).append((self.world(v), f, c, g if self.fine == 1 else g * [self.fine, self.fine, 1], smooth))

    def tube(self, kind, pts, r, col, n=8, smooth=True, caps=True, flat=1.0):
        pts = np.asarray(pts, float)
        r = np.broadcast_to(np.asarray(r, float), (len(pts),))
        t = unit(np.gradient(pts, axis=0))
        ref = np.array([0.0, 0.0, 1.0]) if abs(t[:, 2]).mean() < 0.75 else np.array([0.0, 1.0, 0.0])
        s = unit(np.cross(t, ref))
        u = np.cross(s, t)
        a = np.linspace(0, 2 * np.pi, n + 1)
        if caps:
            pts, r, s, u = (np.concatenate([q[:1], q, q[-1:]]) for q in (pts, r, s, u))
            r = r.copy()
            r[0] = r[-1] = 1e-4
        P = pts[:, None] + (s[:, None] * np.cos(a)[None, :, None] + flat * u[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]
        self.grid(kind, P, col, smooth=smooth)

    def lathe(self, kind, prof, col, n=24, wob=0.0, smooth=True, a0=0.0, a1=2 * math.pi):
        """Turned on the Z axis: prof is (radius, height)."""
        a = np.linspace(a0, a1, n + 1)
        w = 1 + wob * np.sin(a * 2 + self.r.uniform(0, 6)) + wob * 0.6 * np.sin(a * 3 + self.r.uniform(0, 6))
        self.grid(kind, np.array([np.stack([q * w * np.cos(a), q * w * np.sin(a), 0 * a + z], -1) for q, z in prof]), col, smooth=smooth)

    def plank(self, kind, a, b, w, t, col, up=UP, twist=0.0, bow=0.0, n=5):
        """A board from a to b: a little bowed, a little twisted, ends never quite square."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        s = np.cross(d, np.asarray(up, float))
        if np.linalg.norm(s) < 0.05:
            s = np.cross(d, [1.0, 0.2, 0])
        s = unit(s)
        u = np.cross(s, d)
        x = np.linspace(0, 1, n)
        ln = np.linalg.norm(b - a)
        mid = a + (b - a) * x[:, None] + u * (bow * 4 * x * (1 - x))[:, None]
        an = twist * (x - 0.5)
        S, U = s * np.cos(an)[:, None] + u * np.sin(an)[:, None], u * np.cos(an)[:, None] - s * np.sin(an)[:, None]
        sk = self.r.normal(0, 0.04, 2) * w
        c = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
        e = [mid + S * p + U * q + d * (np.linspace(sk[0], sk[1], n) * np.sign(p))[:, None] for p, q in c]
        self.k += 1
        for i in range(4):
            P = np.stack([e[i], e[(i + 1) % 4]], 1)
            ww = np.linalg.norm(P[0, 1] - P[0, 0])
            g = np.stack([np.stack([x * ln, 0 * x + i * 0.31, 0 * x + self.k], -1), np.stack([x * ln, 0 * x + i * 0.31 + ww, 0 * x + self.k], -1)], 1)
            self.grid(kind, P, col, smooth=False, g=g)
        for k_ in (0, -1):
            q = np.array([e[0][k_], e[1][k_], e[2][k_], e[3][k_]])
            self.grid(kind, np.array([[q[0], q[1]], [q[3], q[2]]]), np.asarray(col) * 0.75, smooth=False)

    def pole(self, a, b, r, col, bend=0.05, kind="wood", n=9, lash=True, rope=(0.42, 0.29, 0.15)):
        """A crooked post, a tree trunk or a spar, with a rope lashing."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        ln = np.linalg.norm(b - a)
        j = self.r.normal(0, bend * ln, (2, 3)) * [1, 1, 0.1]
        P = bez([a, a + (b - a) * 0.35 + j[0], a + (b - a) * 0.7 + j[1], b], 14)
        rr = r * (1 + 0.10 * np.sin(np.linspace(0, 9, 14) + self.r.uniform(0, 6))) * np.linspace(1.08, 0.88, 14)
        self.tube(kind, P, rr, self.vary(col), n)
        if lash and ln > 1.2:
            self.lash(P, rr, self.r.uniform(0.6, 0.95), rope)
        return P

    def lash(self, P, rr, t, col=(0.42, 0.29, 0.15), turns=6):
        i = min(int(t * (len(P) - 1)), len(P) - 2)
        d = unit(P[i + 1] - P[i])
        s = unit(np.cross(d, [0.3, 1, 0.2]))
        u = np.cross(s, d)
        a = np.linspace(0, turns * 2 * np.pi, turns * 9)
        q = P[i] + (s * np.cos(a)[:, None] + u * np.sin(a)[:, None]) * (rr[i] * 1.12) + d * (a / (2 * np.pi) * 0.045)[:, None]
        self.tube("rope", q, 0.022, self.vary(col), 5, caps=False)

    def rope(self, a, b, sag=0.2, r=0.018, col=(0.42, 0.29, 0.15), n=20):
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = np.linspace(0, 1, n)
        P = a + (b - a) * t[:, None]
        P[:, 2] -= 4 * sag * t * (1 - t)
        self.tube("rope", P, r, self.vary(col), 5)
        return P

    def ladder(self, a, b, w=0.48, col=(0.33, 0.27, 0.20), r=0.035, step=0.30):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        s = unit(np.cross(d, UP) if abs(d[2]) < 0.98 else np.array([1.0, 0, 0]))
        for o in (-1, 1):
            self.pole(a + s * o * w / 2, b + s * o * w * 0.44, r, col, 0.012, lash=False, n=7)
        m = int(np.linalg.norm(b - a) / step)
        for i in range(1, m):
            q = a + (b - a) * (i / m)
            k = self.r.normal(0, 0.02, 2)
            self.tube("wood", [q - s * (w / 2 + 0.07) + UP * k[0], q + s * (w / 2 + 0.06) + UP * k[1]], r * 0.75, self.vary(col), 6)

    def cloth(self, corners, col, sag=0.25, n=14, thick=0.0, stripes=None, wave=0.04, kind="cloth", frayed=True):
        """A cloth tied by its corners (four of them, in order), hanging in between."""
        c = np.asarray(corners, float)
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij")
        P = (c[0] * ((1 - u) * (1 - v))[..., None] + c[1] * (u * (1 - v))[..., None] + c[2] * (u * v)[..., None] + c[3] * ((1 - u) * v)[..., None])
        f = self.r.uniform(0, 6, 3)
        P = P + UP * (-sag * (16 * u * (1 - u) * v * (1 - v)) ** 0.7 - sag * 0.35 * (np.sin(np.pi * u) * ((v < 0.01) | (v > 0.99)) + np.sin(np.pi * v) * ((u < 0.01) | (u > 0.99))))[..., None]
        P = P + UP * (wave * np.sin(9 * u + f[0] + 3 * v) * np.sin(7 * v + f[1]))[..., None]
        C = np.broadcast_to(self.vary(col), P.shape).copy()
        if stripes is not None:
            k = (np.floor(v * stripes[1]) % 2) > 0
            C[k] = stripes[0]
        self.grid(kind, P, C.reshape(-1, 3), thick)

    def hang(self, a, b, h, col, kind="cloth", n=16, folds=5, wind=0.15, taper=1.0):
        """Something hung from a line: washing, a curtain, a net."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        s = unit(b - a)
        out = unit(np.cross(s, UP))
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, 9))
        ph = self.r.uniform(0, 6)
        w = np.sin(u * folds * 2 * np.pi + ph) * 0.05 * (0.3 + v) + wind * v ** 1.5 * (0.6 + 0.4 * np.sin(u * 5 + ph))
        P = a + (b - a) * (0.5 + (u - 0.5) * (1 + (taper - 1) * v))[..., None] - UP * (h * v * (1 + 0.04 * np.sin(u * 7 + ph)))[..., None] + out * w[..., None]
        self.grid(kind, P, col)

    # ---- a skin over any curved body
    def patches(self, kind, surf, box, cols, piece=1.1, lift=0.02, thick=0.02, seam=None, res=0.16, aspect=1.0, gone=0.0, jitter=0.12):
        """Cover surf(u, v) over box (u0, u1, v0, v1) with odd-sized plates that lap over their neighbours. seam: 'stitch', 'rivet' or None."""
        r = self.r
        todo, done = [box], []
        ext = lambda q: (np.linalg.norm(np.diff(surf(np.linspace(q[0], q[1], 7), np.full(7, (q[2] + q[3]) / 2)), axis=0), axis=1).sum(),  # noqa: E731
                         np.linalg.norm(np.diff(surf(np.full(7, (q[0] + q[1]) / 2), np.linspace(q[2], q[3], 7)), axis=0), axis=1).sum())
        while todo:
            q = todo.pop()
            a, b = ext(q)
            lim = piece * r.uniform(0.6, 1.7)
            if a <= lim * aspect and b <= lim:
                done.append((q, a, b))
                continue
            t = r.uniform(0.34, 0.66)
            if a / aspect >= b:
                m = q[0] + (q[1] - q[0]) * t
                todo += [(q[0], m, q[2], q[3]), (m, q[1], q[2], q[3])]
            else:
                m = q[2] + (q[3] - q[2]) * t
                todo += [(q[0], q[1], q[2], m), (q[0], q[1], m, q[3])]
        for q, a, b in done:
            if r.random() < gone:
                continue
            n, m = max(4, int(a / res) + 2), max(4, int(b / res) + 2)
            lap = 0.05
            s, t = np.meshgrid(np.linspace(-lap / max(a, 0.2), 1 + lap / max(a, 0.2), n), np.linspace(-lap / max(b, 0.2), 1 + lap / max(b, 0.2), m), indexing="ij")
            k = r.normal(0, jitter, 4) * [1, 1, 1, 1]                          # corners off true
            u = q[0] + (q[1] - q[0]) * (s + (k[0] * (1 - t) + k[1] * t) * 0.35 * (1 - np.abs(2 * s - 1)))
            v = q[2] + (q[3] - q[2]) * (t + (k[2] * (1 - s) + k[3] * s) * 0.35 * (1 - np.abs(2 * t - 1)))
            P = surf(u, v)
            N_ = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
            up = lift * r.uniform(0.3, 1.6) + 0.018 * np.maximum(np.abs(2 * s - 1), np.abs(2 * t - 1)) ** 6 * r.uniform(-0.4, 1.4)
            P = P + N_ * up[..., None]
            c = self.vary(cols[0 if r.random() < 0.55 else r.integers(len(cols))], 0.14)      # one thing mostly, mended with others
            self.grid(kind, P, c, thick)
            if seam and min(n, m) > 3:
                self._seam(seam, P, N_, r)

    def _seam(self, how, P, N_, r):
        for side in range(4):
            if r.random() < (0.45 if how == "stitch" else 0.2):
                continue
            e, inn = (P[0], P[1]) if side == 0 else (P[-1], P[-2]) if side == 1 else (P[:, 0], P[:, 1]) if side == 2 else (P[:, -1], P[:, -2])
            nn = N_[0] if side == 0 else N_[-1] if side == 1 else N_[:, 0] if side == 2 else N_[:, -1]
            ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))])
            for t in np.arange(0.07, ln[-1] - 0.05, 0.085 if how == "stitch" else 0.15):
                q, w, m = (np.array([np.interp(t, ln, A[:, i]) for i in range(3)]) for A in (e, unit(inn - e), nn))
                if how == "stitch":
                    self.tube("rope", [q + w * 0.055 + m * 0.012, q + w * 0.01 + m * 0.03, q - w * 0.045 + m * 0.008], 0.0075, (0.36, 0.25, 0.14), 4, caps=False)
                else:
                    o = q + w * 0.04
                    s_, u_ = unit(np.cross(m, w)), w
                    a = np.linspace(0, 2 * np.pi, 7)
                    ring = lambda k_, h: o + (s_ * np.cos(a)[:, None] + u_ * np.sin(a)[:, None]) * k_ + m * h  # noqa: E731
                    self.grid("steel", np.array([ring(0.016, 0.0), ring(0.013, 0.010), ring(0.001, 0.014)]), (0.16, 0.13, 0.11))

    # ---- done
    def build(self, name, mats, coll=None):
        kinds = [k for k in self.p if k in mats]
        v, f, c, g, s, mi, n = [], [], [], [], [], [], 0
        for i, k in enumerate(kinds):
            for pv, pf, pc, pg, ps in self.p[k]:
                v.append(pv), f.append(pf + n), c.append(pc), g.append(pg), s.append(np.full(len(pf), ps)), mi.append(np.full(len(pf), i))
                n += len(pv)
        v, f, c, g, s, mi = (np.concatenate(q) for q in (v, f, c, g, s, mi))
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.loops.add(len(f) * 4)
        me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(len(f)) * 4)
        me.polygons.foreach_set("use_smooth", s.astype(bool))
        me.polygons.foreach_set("material_index", mi.astype(np.int32))
        me.update()
        me.attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
        me.attributes.new("G", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", g.astype(np.float32).ravel())
        for k in kinds:
            me.materials.append(mats[k])
        me.validate()
        ob = bpy.data.objects.new(name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        return ob


# ---------------------------------------------------------------------------- surfaces
def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    col = n("ShaderNodeAttribute", attribute_name="Col").outputs["Color"]
    g = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeAttribute", attribute_name="G").outputs["Vector"]})
    x, y, k = g.outputs["X"], g.outputs["Y"], g.outputs["Z"]
    off = n.math("MULTIPLY", k, 3.71)
    P = lambda sx, sy: n("ShaderNodeCombineXYZ", {0: n.math("MULTIPLY", x, sx), 1: n.math("MULTIPLY", y, sy), 2: off}).outputs[0]  # noqa: E731
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    return m, t, n, b, col, P, pos


def _worn(n, col, pos, dirt=(0.06, 0.045, 0.032), amount=0.8, reach=0.5, sea=False):
    """Grime where things meet; by the sea also long drips, salt, and the dark green wet that climbs out of the water."""
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": reach}, samples=4).outputs["AO"]
    if sea:
        drip = n.noise(n("ShaderNodeVectorMath", {0: pos, 1: (4.0, 4.0, 0.22)}, operation="MULTIPLY").outputs[0], 1.0, 6, 0.65)
        blot = n.noise(pos, 0.9, 7, 0.68)
        col = n.mix(n.math("MULTIPLY", n.ramp(drip, (0.44, 0.0), (0.66, 1.0)), 0.62), col, (0.050, 0.040, 0.030))
        col = n.mix(n.math("MULTIPLY", n.ramp(blot, (0.46, 0.0), (0.64, 1.0)), 0.60), col, (0.085, 0.074, 0.060))
        grit = n.noise(pos, 11.0, 9, 0.74)
        col = n.mix(n.math("MULTIPLY", n.ramp(grit, (0.46, 0.0), (0.60, 1.0)), 0.60), col, (0.052, 0.043, 0.035))
        col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(pos, 3.1, 9, 0.72, 1.2), (0.56, 0.0), (0.64, 1.0)), 0.45), col, (0.42, 0.40, 0.36))      # salt
        z = n("ShaderNodeSeparateXYZ", {0: pos}).outputs["Z"]
        wet = n.ramp(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", blot, 0.5), 2.2)), (0.35, 0.92), (1.9, 0.0))
        col = n.mix(wet, col, (0.022, 0.028, 0.014))
    c = n.mix(n.math("MULTIPLY", n.ramp(ao, (0.25, 1.0), (0.85, 0.0)), amount), col, dirt)
    return c


def surfaces(tag, sea=True):
    """The set of materials a world's homes use."""
    out = {}
    # salvaged plate: old paint, rust breaking through, a sheen of mother of pearl where the drowned age's metal shows
    m, t, n, b, col, P, pos = _mat(f"{tag}_Plate")
    big, fine = n.noise(P(0.9, 0.9), 1.0, 8, 0.68), n.noise(P(7, 7), 1.0, 6, 0.65)
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, (0.45, 0.0), (0.7, 1.0)), 0.35), col, (0.50, 0.47, 0.42))
    rust = n.ramp(n.math("ADD", n.math("MULTIPLY", big, 0.7), n.math("MULTIPLY", fine, 0.3)), (0.50, 0.0), (0.60, 1.0))
    c = n.mix(n.math("MULTIPLY", rust, 0.85), c, n.mix(fine, (0.11, 0.040, 0.016), (0.30, 0.125, 0.045)))
    if sea:
        fr = n("ShaderNodeLayerWeight", {"Blend": 0.35}).outputs["Facing"]
        ph = n.math("FRACT", n.math("ADD", n.math("MULTIPLY", fr, 1.6), n.noise(P(0.7, 0.7), 1.0, 3)))
        pearl = n.ramp(ph, (0.0, (0.10, 0.32, 0.36)), (0.35, (0.27, 0.18, 0.38)), (0.7, (0.42, 0.30, 0.24)), (1.0, (0.10, 0.32, 0.36)))
        c = n.mix(n.ramp(n.noise(P(0.5, 0.5), 1.0, 6, 0.6), (0.30, 0.6), (0.44, 0.0)), c, pearl)
    run = n.noise(n("ShaderNodeVectorMath", {0: pos, 1: (5.0, 5.0, 0.35)}, operation="MULTIPLY").outputs[0], 1.0, 5, 0.6)
    c = n.mix(n.math("MULTIPLY", n.ramp(run, (0.5, 0.0), (0.68, 1.0)), 0.5), c, (0.075, 0.045, 0.028))
    grit = n.noise(P(42, 42), 1.0, 7, 0.72)                                           # what you see when you stand on it: grit, scratches, trodden dust
    scr = n.noise(P(3.0, 160), 1.0, 4, 0.6, 1.2)
    c = n.mix(n.math("MULTIPLY", n.ramp(grit, (0.44, 0.0), (0.62, 1.0)), 0.55), c, n("ShaderNodeVectorMath", {0: c, 3: 0.42}, operation="SCALE").outputs[0])
    c = n.mix(n.math("MULTIPLY", n.ramp(scr, (0.60, 0.0), (0.66, 1.0)), 0.30), c, (0.36, 0.33, 0.29))
    if not sea:
        c = n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", n.math("MULTIPLY", big, 0.6), n.math("MULTIPLY", grit, 0.4)), (0.46, 0.0), (0.56, 1.0)), 0.72), c, n.mix(grit, (0.34, 0.215, 0.125), (0.56, 0.385, 0.240)))
    t.links.new(_worn(n, c, pos, sea=sea), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.35 if sea else 0.10
    t.links.new(n.math("ADD", n.math("MULTIPLY", rust, 0.35), n.math("MULTIPLY_ADD", fine, 0.35, 0.22)), b.inputs["Roughness"])
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", n.math("MULTIPLY", grit, 0.10), n.math("ADD", n.math("MULTIPLY", big, 1.4), n.math("ADD", n.math("MULTIPLY", fine, 0.35), n.math("MULTIPLY", rust, -0.25)))), "Strength": 0.7, "Distance": 0.03}).outputs[0], b.inputs["Normal"])
    out["plate"] = m
    # tin roofing: thin, painted once or twice, streaked by rain and salt
    m, t, n, b, col, P, pos = _mat(f"{tag}_Tin")
    big, fine, st = n.noise(P(1.1, 1.1), 1.0, 7, 0.66), n.noise(P(9, 9), 1.0, 5, 0.6), n.noise(P(0.5, 14), 1.0, 5, 0.6)
    c = n.mix(n.ramp(big, (0.44, 0.0), (0.60, 0.9)), col, n.mix(fine, (0.13, 0.050, 0.022), (0.33, 0.15, 0.06)))
    c = n.mix(n.math("MULTIPLY", n.ramp(st, (0.48, 0.0), (0.66, 1.0)), 0.5), c, (0.45, 0.42, 0.37))
    t.links.new(_worn(n, c, pos), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.45
    t.links.new(n.math("MULTIPLY_ADD", big, 0.6, 0.16), b.inputs["Roughness"])
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", big, n.math("MULTIPLY", fine, 0.3)), "Strength": 0.5, "Distance": 0.03}).outputs[0], b.inputs["Normal"])
    out["tin"] = m
    # wood: grain along the board, silvered, paint left in the hollows
    m, t, n, b, col, P, pos = _mat(f"{tag}_Wood")
    gr, big = n.noise(P(0.7, 26), 1.0, 6, 0.6, 0.6), n.noise(P(0.8, 2.0), 1.0, 5, 0.6)
    c = n.mix(n.ramp(gr, (0.35, 0.75), (0.62, 0.0)), col, n("ShaderNodeVectorMath", {0: col, 3: 0.34}, operation="SCALE").outputs[0])
    c = n.mix(n.math("MULTIPLY", n.ramp(big, (0.45, 0.0), (0.65, 1.0)), 0.55), c, (0.30, 0.265, 0.215))
    hair = n.noise(P(2.2, 130), 1.0, 5, 0.65, 0.3)                                   # the fine checks that open in old boards, and nail stains
    c = n.mix(n.math("MULTIPLY", n.ramp(hair, (0.40, 1.0), (0.52, 0.0)), 0.55), c, n("ShaderNodeVectorMath", {0: c, 3: 0.35}, operation="SCALE").outputs[0])
    gr = n.math("ADD", gr, n.math("MULTIPLY", hair, 0.8))
    t.links.new(_worn(n, c, pos, amount=0.85, sea=sea), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.78
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", gr, n.math("MULTIPLY", big, 0.4)), "Strength": 0.8, "Distance": 0.012}).outputs[0], b.inputs["Normal"])
    out["wood"] = m
    # painted boards and doors: thick old paint, flaked to the wood along the grain
    m, t, n, b, col, P, pos = _mat(f"{tag}_Paint")
    gr, big = n.noise(P(0.9, 22), 1.0, 6, 0.6, 0.5), n.noise(P(1.6, 3.0), 1.0, 7, 0.68)
    flake = n.ramp(n.math("ADD", n.math("MULTIPLY", big, 0.68), n.math("MULTIPLY", gr, 0.32)), (0.525, 0.0), (0.56, 1.0))
    c = n.mix(flake, n.mix(n.math("MULTIPLY", big, 0.45), col, (0.55, 0.52, 0.46)), n.mix(gr, (0.10, 0.065, 0.040), (0.36, 0.27, 0.18)))
    t.links.new(_worn(n, c, pos, amount=0.7, sea=sea), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    t.links.new(n("ShaderNodeBump", {"Height": n.math("SUBTRACT", n.math("MULTIPLY", gr, 0.5), flake), "Strength": 0.7, "Distance": 0.010}).outputs[0], b.inputs["Normal"])
    out["paint"] = m
    # cloth, net and sail
    m, t, n, b, col, P, pos = _mat(f"{tag}_Cloth")
    big = n.noise(P(1.2, 1.2), 1.0, 7, 0.65)
    c = n.mix(n.math("MULTIPLY", n.ramp(big, (0.40, 1.0), (0.62, 0.0)), 0.4), col, n("ShaderNodeVectorMath", {0: col, 3: 0.45}, operation="SCALE").outputs[0])
    weave = n.math("ADD", n("ShaderNodeTexWave", {"Vector": P(1, 0), "Scale": 34.0}).outputs["Fac"], n("ShaderNodeTexWave", {"Vector": P(0, 1), "Scale": 34.0}, bands_direction="Y").outputs["Fac"])
    d = n("ShaderNodeBsdfDiffuse", {"Color": c, "Roughness": 0.8, "Normal": n("ShaderNodeBump", {"Height": n.math("ADD", n.math("MULTIPLY", weave, 0.10), big), "Strength": 0.5, "Distance": 0.02}).outputs[0]})
    tr = n("ShaderNodeBsdfTranslucent", {"Color": c})
    t.links.new(n("ShaderNodeMixShader", {0: n.ramp(n.noise(P(3.0, 3.0), 1.0, 9, 0.75, 0.4), (0.695, 0.0), (0.705, 1.0)), 1: n("ShaderNodeMixShader", {0: 0.52, 1: d.outputs[0], 2: tr.outputs[0]}).outputs[0], 2: n("ShaderNodeBsdfTransparent").outputs[0]}).outputs[0], t.nodes["Material Output"].inputs[0])
    out["cloth"] = m
    m, t, n, b, col, P, pos = _mat(f"{tag}_Rope")
    tw = n("ShaderNodeTexWave", {"Vector": P(9, 14), "Scale": 1.0, "Distortion": 0.6}, bands_direction="DIAGONAL").outputs["Fac"]
    t.links.new(n.mix(tw, n("ShaderNodeVectorMath", {0: col, 3: 0.4}, operation="SCALE").outputs[0], col), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    t.links.new(n("ShaderNodeBump", {"Height": tw, "Strength": 0.8, "Distance": 0.006}).outputs[0], b.inputs["Normal"])
    out["rope"] = m
    # bare steel and cast frames
    m, t, n, b, col, P, pos = _mat(f"{tag}_Steel")
    big, fine = n.noise(P(1.6, 1.6), 1.0, 7, 0.66), n.noise(P(12, 12), 1.0, 5)
    c = n.mix(n.ramp(big, (0.48, 0.0), (0.62, 0.9)), col, (0.15, 0.068, 0.030))
    t.links.new(_worn(n, c, pos, amount=0.75, reach=0.35), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.6
    t.links.new(n.math("MULTIPLY_ADD", big, 0.5, 0.18), b.inputs["Roughness"])
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", big, n.math("MULTIPLY", fine, 0.4)), "Strength": 0.5, "Distance": 0.015}).outputs[0], b.inputs["Normal"])
    out["steel"] = m
    # Marudhara's ceramic: glaze over a darker clay body, crazed, sand-blasted off in hard-edged patches, pitted, stained under every lap.
    # Colour above 0.72 means kept polished: only the court does that
    m, t, n, b, col, P, pos = _mat(f"{tag}_Shell")
    big, fine, pit = n.noise(P(0.8, 0.8), 1.0, 9, 0.68), n.noise(P(9, 9), 1.0, 8, 0.70), n.noise(P(55, 55), 1.0, 4, 0.7)
    lum = n("ShaderNodeRGBToBW", {0: col}).outputs[0]
    rich = n.ramp(lum, (0.62, 0.0), (0.70, 1.0))
    poor = n.math("SUBTRACT", 1.0, rich)
    much = n.ramp(lum, (0.34, 1.0), (0.66, 0.45))                                     # the poorer the shell, the more is gone
    scale = lambda q, k: n("ShaderNodeVectorMath", {0: q, 1: k}, operation="MULTIPLY").outputs[0]  # noqa: E731
    vor = n("ShaderNodeTexVoronoi", {"Vector": P(5, 5), "Scale": 1.0}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    craze = n.ramp(vor, (0.0, 1.0), (0.016, 0.0))
    vb = n("ShaderNodeTexVoronoi", {"Vector": n("ShaderNodeVectorMath", {0: P(0.9, 0.9), 1: n("ShaderNodeVectorMath", {0: n("ShaderNodeTexNoise", {"Vector": P(2, 2), "Scale": 1.0, "Detail": 5.0}).outputs["Color"], 3: 0.5}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0], "Scale": 1.0}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    crack = n.math("MULTIPLY", n.ramp(vb, (0.0, 1.0), (0.009, 0.0)), n.math("MULTIPLY", poor, n.ramp(n.noise(P(0.35, 0.35), 1.0, 3), (0.48, 0.0), (0.54, 1.0))))
    # tone: no two hands' breadths alike
    c = n.mix(n.ramp(big, (0.34, 0.55), (0.62, 0.0)), col, scale(col, (0.66, 0.58, 0.50)))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, (0.42, 0.45), (0.60, 0.0)), poor), c, scale(col, (0.60, 0.52, 0.45)))
    # sand-blasted: the glaze ends in a hard, eaten edge and the clay shows
    eat = n.math("ADD", n.math("MULTIPLY", n.noise(P(1.3, 0.8), 1.0, 10, 0.72, 0.6), 0.72), n.math("MULTIPLY", fine, 0.28))
    lost = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(n.math("ADD", eat, n.math("MULTIPLY", n.math("SUBTRACT", much, 0.7), 0.10)), (0.535, 0.0), (0.555, 1.0)), poor), 0.92)
    clay = n.mix(fine, (0.19, 0.120, 0.075), (0.44, 0.300, 0.190))
    c = n.mix(lost, c, clay)
    c = n.mix(n.math("MULTIPLY", n.ramp(pit, (0.56, 0.0), (0.66, 1.0)), n.math("MULTIPLY", poor, 0.55)), c, (0.17, 0.115, 0.075))
    c = n.mix(n.math("MULTIPLY", craze, n.math("MULTIPLY_ADD", poor, 0.32, 0.08)), c, (0.12, 0.080, 0.052))
    c = n.mix(crack, c, (0.030, 0.021, 0.015))
    # dew and dust run down it in long stains
    run = n.noise(scale(pos, (5.0, 5.0, 0.28)), 1.0, 8, 0.68)
    c = n.mix(n.math("MULTIPLY", n.ramp(run, (0.50, 0.0), (0.64, 1.0)), n.math("MULTIPLY_ADD", poor, 0.42, 0.18)), c, (0.135, 0.085, 0.052))
    nz = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeNewGeometry").outputs["Normal"]}).outputs["Z"]
    lie = n.math("MULTIPLY", n.ramp(nz, (0.30, 0.0), (0.85, 1.0)), n.ramp(n.noise(pos, 1.9, 9, 0.72), (0.40, 0.0), (0.54, 1.0)))
    lie = n.math("MULTIPLY", lie, n.math("MULTIPLY_ADD", poor, 0.52, 0.20))
    c = n.mix(lie, c, n.mix(fine, (0.40, 0.255, 0.150), (0.60, 0.415, 0.260)))         # sand lies on every ledge
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": 0.9}, samples=4).outputs["AO"]
    c = n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", ao, n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.5)), (0.25, 1.0), (0.80, 0.0)), n.math("MULTIPLY_ADD", poor, 0.45, 0.42)), c, (0.105, 0.066, 0.040))
    t.links.new(c, b.inputs["Base Color"])
    rough = n.math("ADD", n.math("MULTIPLY_ADD", poor, 0.36, 0.13), n.math("MULTIPLY", n.math("SUBTRACT", big, 0.5), 0.5))
    rough = n.math("MAXIMUM", rough, n.math("MULTIPLY", n.math("MAXIMUM", lost, lie), 0.93))
    t.links.new(rough, b.inputs["Roughness"])
    ht = n.math("ADD", n.math("MULTIPLY", big, 0.45), n.math("ADD", n.math("MULTIPLY", fine, 0.16), n.math("MULTIPLY", n.math("MULTIPLY", pit, poor), 0.10)))
    ht = n.math("SUBTRACT", ht, n.math("ADD", n.math("MULTIPLY", lost, 0.16), n.math("ADD", n.math("MULTIPLY", crack, 0.5), n.math("MULTIPLY", craze, 0.06))))
    t.links.new(n("ShaderNodeBump", {"Height": ht, "Strength": 0.75, "Distance": 0.035}).outputs[0], b.inputs["Normal"])
    out["shell"] = m
    # clay jars, coral, sand
    m, t, n, b, col, P, pos = _mat(f"{tag}_Rough")
    big, fine = n.noise(pos, 2.2, 7, 0.66), n.noise(pos, 22.0, 5, 0.65)
    t.links.new(_worn(n, n.mix(n.math("MULTIPLY", n.ramp(big, (0.4, 0.0), (0.65, 1.0)), 0.5), col, n("ShaderNodeVectorMath", {0: col, 3: 0.5}, operation="SCALE").outputs[0]), pos), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    t.links.new(n("ShaderNodeBump", {"Height": n.math("ADD", big, n.math("MULTIPLY", fine, 0.4)), "Strength": 0.7, "Distance": 0.02}).outputs[0], b.inputs["Normal"])
    out["rough"] = m
    m, t, n, b, col, P, pos = _mat(f"{tag}_Dark")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.012, 0.010, 0.009, 1), 0.9
    out["dark"] = m
    m, t, n, b, col, P, pos = _mat(f"{tag}_Glow")       # lamplight in a room behind old glass or paper
    v = n.noise(P(2.2, 2.2), 1.0, 4)
    t.links.new(col, b.inputs["Base Color"])
    t.links.new(col, b.inputs["Emission Color"])
    t.links.new(n.math("MULTIPLY_ADD", n.ramp(v, (0.3, 0.2), (0.7, 1.0)), 4.0, 0.6), b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.15
    out["glow"] = m
    m, t, n, b, col, P, pos = _mat(f"{tag}_Glass")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.03, 0.055, 0.06, 1), 0.06
    out["glass"] = m
    return out

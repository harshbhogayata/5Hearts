"""Heads, hair, hands and boots for the crowd. A head is sculpted from soft shapes (skull, brow, cheekbones, jaw, nose,
lips, ears) whose sizes come from who the person is, so no two need share one. Used by people_kit.py.

Head space: metres, the origin between the ears, the face toward -Y, the crown about z = +0.12, the chin about -0.115.
"""
import math

import bmesh
import numpy as np
from mathutils import Matrix, Vector

SUIT, SKIN, HAIR, TRIM, BRASS, BOOT, PATCH, PERFECT, EYE, GREY, EMBER = range(11)


def _sphere(sub):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    bm.verts.ensure_lookup_table()
    v = np.array([p.co[:] for p in bm.verts])
    f = np.array([[p.index for p in q.verts] for q in bm.faces])
    bm.free()
    return v / np.linalg.norm(v, axis=1, keepdims=True), f


SPHERE = {}


def sphere(sub):
    if sub not in SPHERE:
        SPHERE[sub] = _sphere(sub)
    return SPHERE[sub]


def ell(p, c, r):
    """Distance to an ellipsoid, near enough."""
    q = (p - c) / r
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / r, axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def cap(p, a, b, ra, rb=None):
    a, b = np.array(a), np.array(b)
    d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + ((ra if rb is None else rb) - ra) * t)


def add(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def cut(a, b, k):
    return -add(-a, b, k)


class Head:
    def __init__(self, who):
        w = dict(sex="m", age=35, thin=0.6, wide=1.0, jaw=1.0, nose=1.0, long=1.0, child=False, seed=1)
        w.update({k: v for k, v in who.items() if k in w})
        self.w = w
        self.f = w["sex"] == "f"

    def sdf(self, p, ears=True):
        w, f, kid = self.w, self.f, self.w["child"]
        p = p / np.array([w["wide"], 1.0, np.where(True, w["long"], 1.0)])
        x = np.abs(p[..., 0])
        s = np.stack([x, p[..., 1], p[..., 2]], -1)
        man = 0.0 if f or kid else 1.0
        old = np.clip((w["age"] - 45) / 30, 0, 1)
        d = ell(s, (0, 0.0145, 0.033), (0.0725 + 0.002 * kid, 0.0895, 0.0795))
        d = add(d, ell(s, (0, -0.030, -0.022), (0.0585, 0.0590, 0.084 - 0.010 * kid)), 0.022)
        jz = -0.074 if not kid else -0.064
        d = add(d, ell(s, (0, -0.038, jz), ((0.0485 + 0.0075 * man) * w["jaw"], 0.047, 0.035)), 0.020)
        d = add(d, ell(s, (0, -0.0790, jz - 0.024), ((0.017 + 0.004 * man) * w["jaw"], 0.014, 0.0135)), 0.016)
        d = add(d, cap(s, (0.0, -0.0865, 0.017), (0.036, -0.0765, 0.019), 0.0075 + 0.0022 * man), 0.012)                     # brow
        d = add(d, ell(s, (0.0485, -0.060, -0.021), (0.0165, 0.020, 0.0135)), 0.015)                                          # cheekbone
        # what hunger takes away: the cheeks and the temples
        thin = w["thin"] * (0.6 if kid else 1.0)
        d = cut(d, ell(s, (0.0665, -0.071, -0.056), (0.020, 0.026, 0.024)) - 0.0035 * (thin - 1), 0.020 + 0.012 * thin) if thin > 0.05 else d
        d = cut(d, ell(s, (0.0885, -0.050, 0.028), (0.017, 0.026, 0.028)), 0.014)
        ez = 0.0005
        d = cut(d, ell(s, (0.0315, -0.1015, ez), (0.0185, 0.0175, 0.0125 + 0.002 * old)), 0.011)                               # eye socket
        n = w["nose"] * (0.80 if kid else 0.92 if f else 1.0)
        d = add(d, cap(s, (0, -0.086, 0.007), (0, -0.0870 - 0.0195 * n, -0.0300), 0.0064, 0.0090 * n), 0.0085)                 # nose
        d = add(d, ell(s, (0.0125 * n, -0.0930 - 0.004 * n, -0.0345), (0.0080 * n, 0.0095, 0.0070)), 0.0045)
        full = 1.12 if f or kid else 0.95
        d = add(d, cap(s, (0, -0.0862, -0.0592), (0.0235, -0.0752, -0.0630), 0.0046 * full, 0.0026), 0.0060)                   # lips
        d = add(d, cap(s, (0, -0.0850, -0.0702), (0.0200, -0.0752, -0.0668), 0.0054 * full, 0.0028), 0.0060)
        d = cut(d, cap(s, (0, -0.0922, -0.0647), (0.0250, -0.0785, -0.0650), 0.0020, 0.0014), 0.0025)                          # and the line between
        lid = ell(s, (0.0315, -0.0808, ez), (0.0150, 0.0142, 0.0136))
        d = add(d, np.maximum(lid, -(s[..., 2] - (ez + 0.0017 - 0.0012 * old))), 0.0022)                                        # upper lid
        d = add(d, np.maximum(lid + 0.0006, s[..., 2] - (ez - 0.0048)), 0.0022)
        if old > 0.1:                                                                                                       # lines beside the mouth
            d = cut(d, cap(s, (0.0195, -0.0935, -0.040), (0.0315, -0.0770, -0.068), 0.0022, 0.0018), 0.005 * old + 0.001)
        if not ears:
            return d
        e = np.stack([s[..., 0] - 0.0755, (s[..., 1] - 0.010) * 0.96 + (s[..., 2] + 0.004) * 0.26, (s[..., 2] + 0.004) * 0.96 - (s[..., 1] - 0.010) * 0.26], -1)
        ear = ell(e, (0.0045, 0, 0), (0.0078, 0.0185, 0.0315 + 0.003 * old))
        ear = cut(ear, ell(e, (0.0125, -0.002, 0.004), (0.0058, 0.0105, 0.0185)), 0.004)
        return add(d, ear, 0.006)

    def radius(self, dirs, iters=26, ears=True):
        """How far the skin is from the middle of the head, in each direction."""
        lo, hi = np.full(len(dirs), 0.03), np.full(len(dirs), 0.24)
        for _ in range(iters):
            mid = (lo + hi) / 2
            inside = self.sdf(dirs * mid[:, None], ears) < 0
            lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
        return lo

    # ---------------------------------------------------------------------------------------- hair
    def hairline(self, a, style):
        """How low the hair comes, by the angle round the head from the front (0) to the back (180)."""
        k = {"crop": (.070, .072, .030, -.004, -.050, -.074), "short": (.066, .068, .024, -.012, -.056, -.082), "shaggy": (.050, .046, .006, -.030, -.075, -.100),
             "receding": (.082, .108, .046, -.002, -.050, -.076), "bald": (.140, .140, .062, .000, -.046, -.072), "tied": (.071, .070, .030, -.002, -.040, -.066),
             "bob": (.066, .066, .000, -.078, -.096, -.104), "curls": (.060, .058, .012, -.020, -.072, -.094)}[style]
        return np.interp(a, (0, 32, 62, 88, 118, 150), k)

    def hair(self, style, rnd, sub=5):
        d, f = sphere(sub)
        r = self.radius(d, ears=False)
        p = d * r[:, None]
        a = np.degrees(np.abs(np.arctan2(p[:, 0], -p[:, 1])))
        n = lambda s, q=0.0: 0.5 + 0.25 * (np.sin(p[:, 0] * s + q + 1.7 * np.sin(p[:, 2] * s * 0.7 + q)) + np.sin(p[:, 1] * s * 1.1 + 2 * q + 1.3 * np.sin(p[:, 0] * s * 0.8)))  # noqa: E731
        edge = self.hairline(a, style) + 0.0025 * np.sin(a * 0.11 + rnd.uniform(0, 6)) + 0.005 * (n(420, rnd.uniform(0, 6)) - 0.5) + (0.020 * np.exp(-((a - 97) / 13) ** 2) if style not in ('bob', 'shaggy') else 0)
        inside = np.clip((p[:, 2] - edge) / 0.013, -1, 1)
        if style == "bald":                                             # a fringe round the back and sides only
            inside = np.minimum(inside, np.clip((0.074 - p[:, 2] + 0.02 * (a > 140)) / 0.012, -1, 1))
        thick = {"crop": .0035, "short": .0070, "shaggy": .0155, "receding": .0050, "bald": .0050, "tied": .0065, "bob": .0140, "curls": .0190}[style]
        ph = np.arctan2(p[:, 0], p[:, 1] - 0.02)
        lock = np.sin(ph * 34 + 3 * np.sin(p[:, 2] * 60)) * 0.5 + np.sin(ph * 61 + 5 * n(60)) * 0.3
        t = thick * (0.80 + 0.42 * n(70, 1.0)) + lock * (0.0011 + thick * 0.10) + 0.0030 * (n(120, rnd.uniform(0, 6)) - 0.5)
        if style == "shaggy":
            t += 0.007 * np.sin(ph * 13 + p[:, 2] * 75) + 0.005 * n(150)
        if style == "curls":
            t += 0.0095 * (n(210, rnd.uniform(0, 6)) - 0.35) + 0.004 * (n(420) - 0.5)
        if style in ("tied", "bob"):                                    # parted down the middle
            t -= 0.0045 * np.exp(-(p[:, 0] / 0.0035) ** 2) * (p[:, 1] < 0.03) * (p[:, 2] > 0.05)
        if style == "bob":
            t += 0.010 * np.clip((0.02 - p[:, 2]) / 0.09, 0, 1) * (a > 60)
        t = np.where(inside > 0, t * np.sqrt(np.clip(inside, 0, 1)), 0.012 * inside) - 0.0006
        keep = (t[f] > -0.005).all(1) & (t[f] > 0).any(1)
        return p + d * t[:, None], f[keep]

    def beard(self, long, rnd, sub=5):
        d, f = sphere(sub)
        r = self.radius(d)
        p = d * r[:, None]
        x = np.abs(p[:, 0])
        a = np.degrees(np.abs(np.arctan2(p[:, 0], -p[:, 1])))
        top = np.interp(a, (0, 18, 34, 60, 84), (-.0505, -.0510, -.058, -.052, -.004))
        ins = np.minimum((top - p[:, 2]) / 0.009, (90 - a) / 6)
        mouth = np.minimum((0.0235 - x) / 0.004, np.minimum((p[:, 2] + 0.0785) / 0.004, (-0.0545 - p[:, 2]) / 0.004))          # the lips stay clear
        ins = np.clip(np.minimum(ins, -mouth), -1, 1)
        t = long * (0.5 + 0.8 * np.clip((-0.05 - p[:, 2]) / 0.06, 0, 1)) * (0.85 + 0.3 * np.sin(p[:, 0] * 420 + 4 * np.sin(p[:, 2] * 130)))
        t = np.where(ins > 0, t * np.sqrt(np.clip(ins, 0, 1)), 0.010 * ins) - 0.0004
        keep = (t[f] > -0.004).all(1) & (t[f] > 0).any(1)
        q = p + d * t[:, None]
        q[:, 2] -= np.where(ins > 0, 1.3 * long * np.clip((-0.085 - p[:, 2]) / 0.03, 0, 1) * np.exp(-(x / 0.035) ** 2), 0)
        return q, f[keep]


def _mesh(b, v, f, M, m, smooth=True):
    vs = [b.verts.new(M @ Vector(p)) for p in v]
    out = []
    for q in f:
        try:
            g = b.faces.new([vs[i] for i in q])
        except ValueError:
            continue
        g.material_index, g.smooth = m, smooth
        out.append(g)
    lone = [x for x in vs if not x.link_faces]
    bmesh.ops.delete(b, geom=lone, context="VERTS")
    return out


def loft(b, rings, m, close0=True, close1=True):
    """A smooth skin over rings of points, all of one length."""
    vs = [[b.verts.new(Vector(p)) for p in r] for r in rings]
    n = len(rings[0])
    for A, B in zip(vs, vs[1:]):
        for i in range(n):
            g = b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
            g.material_index, g.smooth = m, True
    for on, r in ((close0, vs[0][::-1]), (close1, vs[-1])):
        if on:
            g = b.faces.new(r)
            g.material_index, g.smooth = m, True


def rope(b, pts, rad, m, n=8, flat=1.0, side=(1, 0, 0)):
    """A round limb along a line of points, its thickness given at each."""
    pts, rings = [Vector(p) for p in pts], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = (Vector(side) - d * d.dot(Vector(side))).normalized()
        t = d.cross(s)
        rings.append([p + rad[i] * (math.cos(2 * math.pi * k / n) * s + math.sin(2 * math.pi * k / n) * t * flat) for k in range(n)])
    loft(b, rings, m)


def put_head(b, who, M, rnd, sub=6):
    """Eyes, brows, hair and beard, into b. M turns head space into the figure's. Returns the skin, the
    hair and the beard as (points, faces, material, triangles wanted), still in head space and very fine: people_kit thins
    them, which keeps the detail where the shape turns."""
    h = Head(who)
    d, f = sphere(sub)
    v = d * h.radius(d)[:, None]
    grey = GREY if who.get("grey") else HAIR
    parts = [(v, f, SKIN, 3600)]
    for sx in (-1, 1):
        e = Matrix.Translation((sx * 0.0315 * h.w["wide"], -0.0808, 0.0005 * h.w["long"]))
        n0 = len(b.faces)
        bmesh.ops.create_uvsphere(b, u_segments=14, v_segments=10, radius=0.0128, matrix=M @ e @ Matrix.Rotation(math.pi / 2, 4, "X"))
        b.faces.ensure_lookup_table()
        for g in b.faces[n0:]:
            c = (M @ e).inverted() @ g.calc_center_median()
            g.material_index, g.smooth = ((EMBER if who.get("ember") else HAIR) if math.hypot(c.x, c.z + 0.0012) < 0.0058 and c.y < 0 else EYE), True
        # the brow follows the bone
        k = 9
        q = np.array([[sx * (0.0115 + 0.036 * i / (k - 1)), -0.09, 0.0185 + 0.0036 * math.sin(math.pi * (i / (k - 1)) ** 0.8) - 0.0040 * (i / (k - 1)) ** 2 + (-0.0015 if h.f else 0)] for i in range(k)])
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        r = h.radius(q)
        wide = (0.0020 if h.f or h.w["child"] else 0.0030) * who.get("brow", 1.0)
        rope(b, [M @ Vector(p * (s + 0.0002)) for p, s in zip(q, r)], [wide * (0.55 + 0.6 * math.sin(math.pi * min(1, 0.18 + 0.82 * (1 - i / (k - 1))))) for i in range(k)], grey, 5, 1.0, M.to_3x3() @ Vector((0, 0, 1)))
    style = who.get("hair")
    if style:
        parts.append((*h.hair(style, rnd), grey, 3800))
    if who.get("beard"):
        parts.append((*h.beard(who["beard"], rnd), grey, 800))
    if who.get("bun"):
        c = Vector(who["bun"])
        n0 = len(b.verts)
        bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.0, matrix=M @ Matrix.Translation(c) @ Matrix.Diagonal((0.036, 0.029, 0.033, 1)))
        b.verts.ensure_lookup_table()
        for x in b.verts[n0:]:
            for g in x.link_faces:
                g.material_index, g.smooth = grey, True
            q = M.inverted() @ x.co - c
            x.co = M @ (c + q * (1 + 0.07 * math.sin(9 * math.atan2(q.z, q.x) + 40 * q.length)))
    return parts


def braid(b, pts, r, m):
    """A plait: three strands' worth of bumps down a line of points."""
    P, R, n = [], [], 26
    pts = [Vector(p) for p in pts]
    L = [0.0]
    for a, c in zip(pts, pts[1:]):
        L.append(L[-1] + (c - a).length)
    for i in range(n + 1):
        s = L[-1] * i / n
        k = next(j for j in range(1, len(L)) if s <= L[j] + 1e-9)
        t = (s - L[k - 1]) / (L[k] - L[k - 1])
        P.append(pts[k - 1].lerp(pts[k], t) + Vector((0.0035 * (-1) ** i, 0, 0)))
        R.append(r * (1.0 - 0.45 * i / n) * (1.12 if i % 2 else 0.84))
    R[-1] *= 0.3
    rope(b, P, R, m, 8, 0.8)


def hand(b, wrist, f, palm, left, sc, curl=1.0, m=SKIN, child=False):
    """A hand at rest. f: the way the forearm points; palm: the way the palm faces."""
    f = Vector(f).normalized()
    pn = (Vector(palm) - f * f.dot(Vector(palm))).normalized()
    s = f.cross(pn) * (-1 if left else 1)                                # toward the thumb
    w = Vector(wrist)
    at = lambda u, v, q: w + (f * u + s * v + pn * q) * sc  # noqa: E731
    k = 0.92 if child else 1.0
    flip = (f.cross(s)).dot(pn) < 0

    def ring(u, a, c, q=0.0, n=10):
        p = [at(u, a * math.cos(2 * math.pi * i / n), q + c * math.sin(2 * math.pi * i / n)) for i in range(n)]
        return p[::-1] if flip else p

    loft(b, [ring(-0.085, 0.0255, 0.0215), ring(-0.03, 0.0245, 0.0190), ring(0.0, 0.0245, 0.0165), ring(0.022, 0.0335 * k, 0.0155), ring(0.052, 0.0400 * k, 0.0140, 0.001), ring(0.082, 0.0385 * k, 0.0115, 0.003), ring(0.090, 0.0330 * k, 0.0070, 0.004)], m)
    for v, L, base in ((0.0270, 0.071, 0.080), (0.0092, 0.079, 0.085), (-0.0088, 0.074, 0.083), (-0.0262, 0.059, 0.076)):
        p, a, pts, rad = Vector((base, v * k, 0.003)), 0.0, [], []
        pts.append(p.copy())
        for j, (part, c) in enumerate(((0.44, 16), (0.31, 24), (0.25, 18))):
            a += math.radians(c) * curl
            p = p + Vector((math.cos(a), v * 0.9, math.sin(a))) * L * part
            pts.append(p.copy())
        rad = [0.0090 * k, 0.0084 * k, 0.0076 * k, 0.0050 * k]
        rope(b, [at(*q) for q in pts], [r * sc for r in rad], m, 6, 1.0, s)
    a = 0.55
    pts = [Vector((0.016, 0.022, 0.004)), Vector((0.040, 0.041, 0.013)), Vector((0.062, 0.050, 0.021)), Vector((0.080, 0.052, 0.027 + 0.004 * a))]
    rope(b, [at(*q) for q in pts], [r * sc for r in (0.0125, 0.0110, 0.0098, 0.0060)], m, 6, 1.0, pn)


def foot(b, an, to, sc, kind="boot", roll=0.0):
    """A soft work boot with a worn sole, a foot wrapped in rag, or a bare one."""
    an, to = Vector(an), Vector(to)
    d = Vector((to.x - an.x, to.y - an.y, 0))
    y = d.normalized() if d.length > 1e-4 else Vector((0, -1, 0))
    tilt = math.atan2((to.z - an.z) + 0.05 * sc, max(d.length, 0.02 * sc))
    y = (y * math.cos(tilt) + Vector((0, 0, 1)) * math.sin(tilt)).normalized()
    x = y.cross(Vector((0, 0, 1))).normalized()
    z = x.cross(y)
    if roll:
        R = Matrix.Rotation(roll, 3, y)
        x, z = R @ x, R @ z
    bare = kind == "bare"
    g = 0.86 if bare else 1.0
    #        along, half width, height, how round the top is
    sec = [(-0.066, 0.018, 0.045), (-0.058, 0.029, 0.066), (-0.035, 0.036, 0.098), (0.0, 0.0375, 0.112), (0.034, 0.0370, 0.094), (0.070, 0.0400, 0.068), (0.108, 0.0455, 0.052), (0.142, 0.0430, 0.042), (0.166, 0.030, 0.031), (0.176, 0.012, 0.018)]
    n = 12
    rings = []
    rnd = np.random.default_rng(int(abs(an.x * 1e4)) % 9999)
    for u, w, h in sec:
        r = []
        for i in range(n):
            a = 2 * math.pi * i / n
            q = (math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)) * w * g, max(0.0, (math.sin(a) * 0.62 + 0.38) * h * g) if math.sin(a) > -0.6 else 0.0)
            if kind == "wrapped":
                q = (q[0] * 1.10 + rnd.uniform(-0.002, 0.002), q[1] * (1.08 + rnd.uniform(-0.05, 0.05)))
            r.append(an + (y * u + x * q[0] + z * (q[1] - 0.085)) * sc)
        rings.append(r[::-1])
    loft(b, rings, {"boot": BOOT, "wrapped": PATCH, "bare": SKIN}[kind])
    if kind == "boot":                                                     # the sole
        rings = []
        for u, w in ((-0.070, 0.020), (-0.060, 0.032), (-0.035, 0.039), (0.0, 0.039), (0.05, 0.040), (0.10, 0.048), (0.142, 0.046), (0.170, 0.032), (0.182, 0.012)):
            rings.append([an + (y * u + x * c * w + z * (h - 0.085)) * sc for c, h in ((-1, 0.0), (-1, 0.015), (1, 0.015), (1, 0.0))])
        loft(b, rings, HAIR)
    # the ankle, up inside the trouser leg
    rope(b, [an + Vector((0, 0, -0.01)) * sc, an + (Vector((0, 0, 1)) * 0.11 + Vector((0, 0.008, 0))) * sc], [0.034 * sc * g, 0.038 * sc * g], {"boot": BOOT, "wrapped": PATCH, "bare": SKIN}[kind], 10)

"""The dune shot: a dune as tall as a mountain, sand pouring off its crest, coming down on the queen's moving city.

Brief: Docs/image-prompts-round-2.md, C1 and C2. Size targets: Docs/references/earlier-studies/Worlds-Marudhara.jpg and
Cinematic-Worlds-02-Marudhara.jpg.

The owner chose the look on 2026-12-25: between the concept's warm evening and the first rulebook's white noon. Amber sand under a high hard
sun and a bleached sky, from partway up the dune: above the city, still looking up at a crest that runs out of the frame.

Sand rests at one angle, 33.5 degrees. The slip face is built from that: every point on it is as high as the highest crest point that
could have fed it, so bends in the crest run down the face as soft flutes, the way they do on a real dune. Each dune is a strip laid along its
own crest, so the edge stays sharp at any distance. Blowing sand, dust and haze are put in afterwards from each pixel's real position.

    python3 Scripts/blender/marudhara_dune_shot.py build  [--res 1] [--bare]
    python3 Scripts/blender/marudhara_dune_shot.py render [--size 1939x811] [--samples 64] [--gpu]
    python3 Scripts/blender/marudhara_dune_shot.py finish [--steps 130]

Output: Renders/blender/world/marudhara/dune_shot*.png (not in Git).
"""
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import king_kit as K  # noqa: E402  (its noise, Bag and mesh helpers)
import ocean as O  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "Renders", "blender", "world", "marudhara")
TARGET = os.path.join(HERE, "..", "..", "Docs", "references", "earlier-studies", "Worlds-Marudhara.jpg")
arg = lambda f, d=None: sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d  # noqa: E731
T0 = time.time()

LOOK = dict(sun_az=(-1.0, 0.22), sun_el=34.4, sun=(1.0, 0.885, 0.72), power=8.0, sand=((0.590, 0.370, 0.222), (0.685, 0.462, 0.300)), dark=(0.42, 0.250, 0.150),
            low=(1.20, 1.06, 0.89), top=(0.42, 0.55, 0.70), glow=(1.0, 0.86, 0.64), sky=0.092, air=(0.90, 0.765, 0.62), haze=21000.0, gain=1.75, sat=1.10)
YAW, HFOV, HORIZON = math.radians(-16.5), 66.0, 0.60          # HORIZON: share of the frame under it
CAM = np.zeros(3)                                                  # set once the dune stands: just off its lower crest, on the city's side
ALONG = np.array([0.30, 0.954, 0.0]) / math.hypot(0.30, 0.954)     # the dunes lie across the wind
WIND = np.array([ALONG[1], -ALONG[0], 0.0])                        # from behind the dune toward the plain
_a = np.array(LOOK["sun_az"]) / math.hypot(*LOOK["sun_az"])
SUN = np.array([*(_a * math.cos(math.radians(LOOK["sun_el"]))), math.sin(math.radians(LOOK["sun_el"]))])
REST = math.tan(math.radians(33.5))
# the great dune's crest: where it runs on the ground, and how high it stands
CREST = np.array([(300, -1200, 60), (180, -500, 170), (0, -20, 262), (10, 160, 292), (-40, 450, 385), (-250, 850, 600), (-620, 1350, 765), (-860, 1950, 770), (-720, 2800, 690), (-100, 3800, 650),
                  (900, 5000, 610), (2300, 6500, 540), (4200, 8500, 500), (8000, 12500, 420), (15000, 18000, 300)], float)
CITY = dict(at=(1720.0, 2980.0), yaw=math.radians(35), length=2600.0, bend=9300.0)       # it's turning, in a wide arc
POOR = dict(at=(980.0, 1330.0), yaw=math.radians(33), length=300.0)      # falling behind
SCOUTS = [dict(at=q, yaw=math.radians(a), length=26.0) for q, a in (((1450.0, 1820.0), 34), ((1260.0, 1480.0), 30), ((1820.0, 1960.0), 33), ((1010.0, 1560.0), 35))]


def way(s, off):
    """The city's road, a wide arc: the place `s` metres ahead of its middle and `off` to its left, and which way the road runs there."""
    R, a = CITY["bend"], CITY["yaw"] - np.asarray(s, float) / CITY["bend"]
    cx, cy = CITY["at"][0] + R * math.sin(CITY["yaw"]), CITY["at"][1] - R * math.cos(CITY["yaw"])
    return cx - (R + off) * np.sin(a), cy + (R + off) * np.cos(a), a


def unway(x, y):
    R = CITY["bend"]
    cx, cy = CITY["at"][0] + R * math.sin(CITY["yaw"]), CITY["at"][1] - R * math.cos(CITY["yaw"])
    return (CITY["yaw"] - np.arctan2(cx - x, y - cy)) * R, np.hypot(x - cx, y - cy) - R


def log(*a):
    print(f"[{time.time() - T0:5.1f}s]", *a, flush=True)


def smooth_curve(t, k, v):
    """A soft curve through points (monotone cubic), so nothing overshoots."""
    h, d = np.diff(k), np.diff(v) / np.diff(k)
    m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), [d[-1]]])
    i = np.clip(np.searchsorted(k, t) - 1, 0, len(k) - 2)
    s = np.clip((t - k[i]) / h[i], 0, 1)
    return v[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * h[i] * s * (1 - s) ** 2 + v[i + 1] * s * s * (3 - 2 * s) + m[i + 1] * h[i] * s * s * (s - 1)


CE, CU = CREST[:, :2] @ ALONG[:2], CREST[:, :2] @ WIND[:2]


def n1(e, size, seed, o=3):
    e = np.asarray(e, float)
    return K.fbm(np.stack([e / size, 0 * e, 0 * e + 0.37], -1).reshape(-1, 3), o, seed).reshape(e.shape)


class Dune:
    """One long dune: its crest line (how far downwind and how high, at each distance along) and the ground on both sides of it."""

    def __init__(self, i):
        self.i = i
        self.t = np.concatenate([np.arange(-1500, -200, 3.0), np.arange(-200, 700, 0.5), np.arange(700, 4500, 3.0), np.geomspace(4500, 21000, 2200)]) if i == 0 else np.linspace(-9000, 32000, 7000)
        t = self.t
        if i == 0:
            calm_ = K.smoothstep(150, 900, np.abs(t))
            self.h = smooth_curve(t, CE, CREST[:, 2]) * (1 + 0.05 * calm_ * n1(t, 520, 3))
            calm = 0.22 + 0.78 * K.smoothstep(150, 900, np.abs(t))                # few big bends near the camera
            self.u = smooth_curve(t, CE, CU) + calm * (150 * n1(t, 620, 5, 2) + 62 * n1(t, 310, 6, 2) + 24 * n1(t, 170, 7, 2)) + 4.0 * n1(t, 55, 9, 2) + 0.8 * n1(t, 9, 11, 2)
        else:
            r = np.random.default_rng(i)
            gap = np.clip(0.80 + 0.75 * n1(t, 2600, 20 + i), 0.16, 1.25)          # it sinks to a saddle and rises again
            self.h = (300 + 190 * r.random()) * gap
            self.u = smooth_curve(t, CE, CU) * 0.55 - 500 - 1750 * i * (1 + 0.04 * i) + 900 * n1(t, 4200, 40 + i, 2) + 260 * n1(t, 1100, 60 + i, 2) + 40 * n1(t, 300, 80 + i, 2)
        q = np.arange(t[0], t[-1], 12.0)                                    # the same line with its small bends smoothed out
        w = 100 if i == 0 else 40
        self.us = np.interp(t, q, np.convolve(np.pad(np.interp(q, t, self.u), w, "edge"), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), "valid"))
        self.slope = np.gradient(self.us, t)
        if i == 0:
            self.table()

    def crest(self, e):
        return np.interp(e, self.t, self.u), np.interp(e, self.t, self.h)

    def table(self):
        """The slip face of the great dune: at each place, the highest any crest point allows at the angle of rest."""
        self.te = np.concatenate([np.arange(-900, 4600, 6.0), np.geomspace(4600, 20500, 520)])
        self.td = np.linspace(0, 1, 170) ** 1.35 * 1900
        t = np.concatenate([np.arange(-1500, 6200, 7.0), np.geomspace(6200, 21000, 500)])
        cu, ch = self.crest(t)
        uc, _ = self.crest(self.te)
        Z = np.empty((len(self.te), len(self.td)), np.float32)
        for k in range(0, len(self.te), 40):
            s = slice(k, k + 40)
            on = np.nonzero((t > self.te[s][0] - 1300) & (t < self.te[s][-1] + 1300))[0]
            de = self.te[s][:, None, None] - t[on]
            du = (uc[s][:, None] + self.td)[..., None] - cu[on]
            q = ch[on] - REST * np.sqrt(de * de + du * du + 4.0)
            Z[s] = q.max(-1)
        self.tz = Z

    def face(self, e, d, H):
        if self.i:
            return H - REST * d / np.sqrt(1 + np.interp(e, self.t, self.slope) ** 2) * 1.0
        fe = np.interp(e, self.te, np.arange(len(self.te)))
        fd = (np.clip(d, 0, 1899.9) / 1900) ** (1 / 1.35) * 169
        a, b = np.minimum(fe.astype(int), len(self.te) - 2), np.minimum(fd.astype(int), 168)
        x, y = fe - a, fd - b
        Z = self.tz
        z = (Z[a, b] * (1 - x) + Z[a + 1, b] * x) * (1 - y) + (Z[a, b + 1] * (1 - x) + Z[a + 1, b + 1] * x) * y
        near = K.smoothstep(26, 6, d)                                     # right under the lip, straight down from it
        return z * (1 - near) + np.minimum(H - REST * d * 0.98, H) * near - np.maximum(d - 1899.9, 0) * REST

    def z(self, e, d):
        uc, H = self.crest(e)
        lee = self.face(e, np.maximum(d, 0), H)
        # the foot: where the slope runs out it eases off in a long apron, streaked where slides came to rest
        a = H * (0.17 + 0.05 * n1(e, 130, 91 + self.i, 4))
        lee = np.where(lee < a, a * np.exp(np.maximum(lee - a, -9 * a) / a), lee)
        # the windward back: a long convex climb, forgetting the small bends of the crest as it goes
        wd = np.maximum(-d, 0)
        k = K.smoothstep(0, 700, wd)
        y = np.maximum(wd - k * (np.interp(e, self.t, self.us) - uc), 0) / H
        back = H * (0.14 + 0.86 * np.exp(-(y / 2.3) ** 1.25))
        # carved by the wind behind the lip: low shelves and hollows running with it
        q = np.stack([e / 75.0, wd / 210.0, 0 * e + 3.0 + self.i], -1).reshape(-1, 3)
        v = K.fbm(q, 4, 140).reshape(np.shape(e))
        back = back + H * 0.030 * (np.abs(v) * 2 - 0.35) * K.smoothstep(4, 60, wd) * np.exp(-wd / 900)
        return np.where(d > 0, lee, back)


DUNES = []


def dunes():
    if not DUNES:
        DUNES.extend(Dune(i) for i in range(9))
    return DUNES


def eu(x, y):
    return x * ALONG[0] + y * ALONG[1], x * WIND[0] + y * WIND[1]


def plain(x, y):
    """Hard ground scoured by wind: low tongues of sand running downwind."""
    e, u = eu(x, y)
    p = np.stack([e / 210.0, u / 900.0, 0 * e], -1).reshape(-1, 3)
    q = np.stack([e / 34.0, u / 260.0, 0 * e + 5], -1).reshape(-1, 3)
    return (7.0 * K.fbm(p, 4, 31) + 1.6 * K.fbm(q, 3, 33)).reshape(np.shape(x))


def ground(x, y):
    """Height of the land anywhere."""
    e, u = eu(np.asarray(x, float), np.asarray(y, float))
    z = plain(x, y)
    for D in dunes():
        d = u - np.interp(e, D.t, D.u)
        h = D.z(e, d)
        if D.i == 0:
            z = np.where(d > 0, np.maximum(h - 3.0 * K.smoothstep(60, 0, h) * K.smoothstep(700, 1500, d), 0) + z * K.smoothstep(150, 20, h), h)
        else:
            z = np.maximum(z, h)
    return z


_u, _h = dunes()[0].crest(-6.0)
CAM[:] = ALONG * -6.0 + WIND * (_u + 26.0) + [0, 0, _h + 21.0]


def ripples(x, y, foot):
    """Wind ripples: long-crested, forking, steeper on the lee side; each size gone before the lens would blur it."""
    out = np.zeros(np.shape(x))
    p = np.stack([x, y, 0 * x], -1).reshape(-1, 3)
    for lam, amp, seed in ((0.19, 0.024, 1), (1.05, 0.085, 2), (3.4, 0.20, 5), (9.0, 0.40, 3), (34.0, 1.1, 4)):
        if (foot / lam).min() > 0.8:
            continue
        w = K.fbm(p / (lam * 7.0), 3, 40 + seed).reshape(np.shape(x)) * 1.25 + K.fbm(p / (lam * 40.0), 2, 50 + seed).reshape(np.shape(x)) * 3.0
        a = 0.45 + 0.8 * np.clip(K.fbm(p / (lam * 16.0), 3, 60 + seed).reshape(np.shape(x)) + 0.35, 0, 1)
        f = (x * WIND[0] + y * WIND[1]) / lam + w
        f = f - np.floor(f)
        prof = np.where(f < 0.70, 0.5 - 0.5 * np.cos(np.pi * f / 0.70), 0.5 + 0.5 * np.cos(np.pi * (f - 0.70) / 0.30))
        out += amp * a * (prof - 0.5) * np.exp(-(foot / (0.42 * lam)) ** 2) * (1 if lam < 5 else K.smoothstep(9 * lam, 20 * lam, np.hypot(x - CAM[0], y - CAM[1]) + CAM[2]))
    return out


def sheet(name, P, mat, ed=None):
    import bpy
    n, m = P.shape[:2]
    i = np.arange(n * m).reshape(n, m)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * m)
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    me.loops.add(len(f) * 4)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(len(f)) * 4)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update()
    if ed is not None:      # where each point is along the dune and down its face, for marks that follow the slope
        me.attributes.new("ed", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", ed.astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sand(face):
    """Dune sand: rough, a little uneven in colour; ripples on the backs and the plain, slide marks down the slip faces."""
    import bpy
    import jaladhi_look as L
    m = bpy.data.materials.new("MAR_SandFace" if face else "MAR_Sand")
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    cd = n("ShaderNodeCameraData").outputs["View Distance"]
    wind = n("ShaderNodeMapping", {"Vector": pos, "Rotation": (0, 0, math.atan2(-WIND[1], WIND[0]))}).outputs[0]      # x runs downwind
    st = lambda v, s: n("ShaderNodeMapping", {"Vector": v, "Scale": s}).outputs[0]  # noqa: E731
    lo, hi = LOOK["sand"]
    c = n.mix(n.ramp(n.noise(pos, 0.0022, 5, 0.6), (0.35, 0.0), (0.65, 1.0)), lo, hi)
    if face:
        ed = n("ShaderNodeAttribute", attribute_name="ed").outputs["Vector"]
        broad, fine, grit = (n.noise(st(ed, q), 1.0, 5, 0.58) for q in ((0.055, 0.0050, 1), (0.42, 0.022, 1), (2.6, 0.16, 1)))
        c = n.mix(n.math("MULTIPLY", n.ramp(broad, (0.42, 0.0), (0.72, 1.0)), 0.11), c, LOOK["dark"])
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, (0.45, 0.0), (0.70, 1.0)), 0.10), c, LOOK["dark"])
        near = n.ramp(n.math("DIVIDE", cd, 400.0), (0.2, 1.0), (1.0, 0.0))
        hs = n.math("ADD", n.math("MULTIPLY", broad, 1.3), n.math("ADD", n.math("MULTIPLY", fine, 0.8), n.math("MULTIPLY", n.math("MULTIPLY", grit, 0.14), near)))
    else:
        streak = n.noise(st(wind, (0.0045, 0.030, 1)), 1.0, 6, 0.62)
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, (0.45, 0.0), (0.68, 1.0)), 0.34), c, LOOK["dark"])
        hs = n.math("MULTIPLY", streak, 2.2)
        for lam, amp, far in ((1.0, 0.06, 420.0), (6.0, 0.42, 2200.0), (24.0, 0.9, 9000.0)):
            w = n("ShaderNodeTexWave", {"Vector": wind, "Scale": 0.314 / lam, "Distortion": 3.5, "Detail": 3.0, "Detail Scale": 0.5, "Detail Roughness": 0.65}, wave_profile="SAW", bands_direction="X").outputs["Fac"]
            fade = n.math("MULTIPLY", n.ramp(n.math("DIVIDE", cd, far), (0.35, 1.0), (1.0, 0.0)), n.ramp(n.math("DIVIDE", cd, 45.0 * lam), (0.3, 0.0), (1.0, 1.0)))
            hs = n.math("ADD", hs, n.math("MULTIPLY", n.math("MULTIPLY", w, amp), fade))
    t.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Diffuse Roughness"].default_value = 0.8
    b.inputs["Specular IOR Level"].default_value = 0.2
    t.links.new(n("ShaderNodeBump", {"Height": hs, "Strength": 1.0, "Distance": 1.0}).outputs[0], b.inputs["Normal"])
    return m


def carve(e, s, foot, lee):
    """What the wind and gravity cut into the great dune, close up. Behind the lip: low shelves with sharp broken edges. On the slip face: the
    torn line where slabs let go, and the tongues they ran down in."""
    f = lambda a, b, sd, o=3: K.fbm(np.stack([a, b, 0 * a + 0.7], -1).reshape(-1, 3), o, sd).reshape(np.shape(e))  # noqa: E731
    k = lambda size: np.exp(-(foot / (0.35 * size)) ** 2)  # noqa: E731
    if lee:
        s0 = 2.5 + 26 * np.abs(f(e / 21, 0 * e, 201)) + 5 * f(e / 4.0, 0 * e, 202)
        cut = K.smoothstep(-0.25, 0.9, s - s0) * np.exp(-np.maximum(s - s0, 0) / 60)
        lane = f(e / 6.5, s / 95, 203) + 0.45 * f(e / 2.1, s / 40, 204)
        q = s / 58 + 1.5 * f(e / 8.0, s / 300, 205)
        toe = (q - np.floor(q)) ** 5                                       # each run ends in a small rounded toe
        return (-0.75 * cut + 0.42 * lane * K.smoothstep(0, 14, s) * np.exp(-s / 700) + 0.10 * toe * K.smoothstep(10, 40, s) * np.exp(-s / 500)) * k(6.0)
    q = 4.6 * f(e / 30, s / 46, 206) + 0.9 * f(e / 5.0, s / 8.0, 207) + s / 17.0
    q = q - np.floor(q)
    shelf = np.where(q < 0.80, (q / 0.80) ** 1.5, (1 - q) / 0.20)
    return 0.75 * shelf * np.clip(0.25 + 1.6 * f(e / 60, s / 90, 208), 0, 1.2) * K.smoothstep(0.6, 9, s) * np.exp(-s / 190) * k(4.0)


def rays(w, h):
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h)
    t = math.tan(math.radians(HFOV / 2))
    d = np.stack([X * t, np.ones_like(X), (Y - HORIZON) * 2 * h / w * t], -1)
    c, s = math.cos(YAW), math.sin(YAW)
    d = np.stack([d[..., 0] * c - d[..., 1] * s, d[..., 0] * s + d[..., 1] * c, d[..., 2]], -1)
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def road(where, length, lanes, k, half, ahead):
    """The grooves a city leaves: a band of belt marks, half drifted over, from under the dune to its stern."""
    S, A = np.meshgrid(np.linspace(-length, ahead, int(length * 0.36 / k ** 0.5)), np.linspace(-half - 6, half + 6, int(half * 2.1 / k ** 0.5)), indexing="ij")
    x, y = where(S, A)
    lane, berm = np.zeros_like(A), np.zeros_like(A)
    for q in lanes:
        for o in (-17.7 * k, 17.7 * k):
            lane = np.maximum(lane, K.smoothstep(9.0 * k, 6.4 * k, np.abs(A - q - o)))
            berm += np.exp(-((np.abs(A - q - o) - 11.5 * k) / (3.6 * k)) ** 2)
    bars = ((S / (13.0 * k)) % 1 < 0.45) * 1.2
    fill = np.clip(0.80 + 0.9 * K.fbm(np.stack([x / 60, y / 60, 0 * x], -1).reshape(-1, 3), 3, 71).reshape(x.shape), 0.1, 1)
    edge = K.smoothstep(half, half - 18 * k, np.abs(A)) * K.smoothstep(-length, -length * 0.9, S)
    return x, y, ground(x, y) + k ** 0.7 * (edge * fill * (lane * (-4.2 + bars) + 2.0 * berm) + 1.9 * edge) - 1.2


def flat_sand(res, mat):
    """The open ground, finest where the lens stands."""
    t = math.tan(math.radians(HFOV / 2)) * 1.15
    down = (HORIZON * 2 * 811 / 1939) * t / 1.15
    a = np.linspace(-t, t, int(1500 * res))
    r0 = max(CAM[2] / max(down, 0.05) * 0.8, 2.2)
    r = np.concatenate([1 / np.linspace(1 / r0, 1 / 9000.0, int(1300 * res)), np.geomspace(9200, 45000, int(160 * res))])
    R, A = np.meshgrid(r, a, indexing="ij")
    c, s = math.cos(YAW), math.sin(YAW)
    x, y = CAM[0] + R * (A * c - s), CAM[1] + R * (A * s + c)
    foot = np.maximum(R * 2 * t / len(a), np.gradient(r)[:, None] * 0.35)
    # only the open ground here: under a dune's own strips this sheet sinks out of the way
    e, u = eu(x, y)
    D = dunes()[0]
    d = u - np.interp(e, D.t, D.u)
    z = plain(x, y) + ripples(x, y, foot) - 60 * K.smoothstep(1500, 1350, d)
    sheet("plain", np.stack([x, y, z], -1), mat)


def land(res=1.0):
    back, face = sand(False), sand(True)
    flat_sand(res, back)
    for D in dunes():
        if D.i == 0:
            def steps(a, b, first, grow):                                     # finest at our feet, growing with distance
                q = [a]
                while q[-1] < b:
                    q.append(q[-1] + max(first, grow * q[-1]) / res)
                return np.array(q)
            e = np.concatenate([-steps(0, 500, 0.16, 0.012)[:0:-1], steps(0, 20000, 0.11, 0.0036)])
            s1, s2 = steps(0, 1700, 0.11, 0.0062), steps(0, 3000, 0.11, 0.0085)
        else:
            e = np.linspace(-6000, 31000, int(1700 * res))
            s1, s2 = np.linspace(0, 1, int(60 * res)) ** 1.2 * 1500, np.linspace(0, 1, int(70 * res)) ** 1.5 * 2400
        uc, _ = D.crest(e)
        for nm, s, sg in (("lee", s1, 1), ("windward", s2, -1)):
            E, S = np.meshgrid(e, s, indexing="ij")
            U = uc[:, None] + sg * S
            x, y = E * ALONG[0] + U * WIND[0], E * ALONG[1] + U * WIND[1]
            z = D.z(E, sg * S)
            if D.i == 0:
                ft = np.maximum(np.gradient(e)[:, None], np.gradient(s)[None])
                z = z + carve(E, S, ft, sg > 0)
            low = K.smoothstep(60, 0, z)
            if sg > 0:
                z = np.maximum(z - 3.0 * low * K.smoothstep(700, 1500, S), 0) + plain(x, y) * K.smoothstep(150, 20, z)
                if D.i == 0:
                    z = z - 2.5 * K.smoothstep(1500, 1700, S)
            else:
                ft = np.maximum(np.gradient(e)[:, None], np.gradient(s)[None])
                z = z + ripples(x, y, ft) * K.smoothstep(0.3, 6, S) - (40 * K.smoothstep(2200, 3000, S) if D.i == 0 else 0)
            P, ed = np.stack([x, y, z], -1), np.stack([E, S, 0 * E + 13.7 * D.i], -1)
            sheet(f"{nm}{D.i}", P if sg < 0 else P[:, ::-1], back if sg < 0 else face, None if sg < 0 else ed[:, ::-1])
    sheet("road", np.stack(road(lambda s_, o: way(s_, o)[:2], 5200, (-200, -70, 70, 200), 1.0, 256, 900), -1), back)
    c, k = math.cos(POOR["yaw"]), math.sin(POOR["yaw"])
    sheet("road2", np.stack(road(lambda s_, o: (POOR["at"][0] + s_ * c - o * k, POOR["at"][1] + s_ * k + o * c), 1500, (-38, 0, 38), 0.42, 58, 60), -1), back)
    log("land")


def camera(w, h):
    import bpy
    import fh_common as fh
    c = fh.camera("dune", CAM, CAM + [-math.sin(YAW) * 100, math.cos(YAW) * 100, 0], 28)
    c.data.sensor_fit = "HORIZONTAL"
    c.data.angle = math.radians(HFOV)
    c.data.shift_y = (0.5 - HORIZON) * h / w
    c.data.clip_start, c.data.clip_end = 0.1, 90000
    bpy.context.scene.camera = c


def sky_colour(d):
    up = np.clip(d[..., 2], 0, 1)[..., None]
    t = np.clip(d @ SUN, 0, 1)[..., None]
    lo, hi, gl = (np.array(LOOK[k]) for k in ("low", "top", "glow"))
    return lo + (hi - lo) * (1 - np.exp(-up * 2.4)) + gl * (0.55 * t ** 5 + 1.6 * t ** 40)


def light():
    import bpy
    from mathutils import Vector
    w, h = 512, 256
    lon, lat = np.meshgrid((np.arange(w) + 0.5) / w * 2 * math.pi - math.pi, math.pi / 2 - (np.arange(h) + 0.5) / h * math.pi)
    d = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    a = sky_colour(d)
    a[lat < 0] = np.array(LOOK["sand"][0]) * 1.1
    a = a[:, ::-1]
    im = bpy.data.images.new("sky", w, h, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1))], -1).astype(np.float32).ravel())
    im.pack()
    wo = bpy.data.worlds.new("sky")
    bpy.context.scene.world = wo
    wo.use_nodes = True
    t = wo.node_tree
    e = t.nodes.new("ShaderNodeTexEnvironment")
    e.image = im
    t.links.new(e.outputs[0], t.nodes["Background"].inputs["Color"])
    t.nodes["Background"].inputs["Strength"].default_value = LOOK["sky"]
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.color = LOOK["power"], math.radians(0.55), LOOK["sun"]
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = Vector(SUN).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def build():
    import bpy
    import fh_common as fh
    fh.reset_scene()
    land(float(arg("--res", 1.0)))
    if "--bare" not in sys.argv:
        import platform_city as PC
        z = lambda x, y: float(ground(np.array([x]), np.array([y]))[0])  # noqa: E731
        PC.place(CITY, POOR, SCOUTS, z, way, log)
        D = dunes()[0]                                                         # four people on the crest, for size
        q = [(ALONG * e + WIND * (D.crest(e)[0] + o), D.crest(e)[1]) for e, o in ((128.0, -0.9), (131.5, -1.3), (140.0, -0.8), (142.0, -1.6))]
        PC.walkers([(v[0], v[1], z(v[0], v[1])) for v, _ in q], math.atan2(ALONG[1], ALONG[0]))
    light()
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "dune_shot.blend"), compress=False)
    log("saved", len(bpy.data.objects))


def render():
    import jaladhi_water_shot as W
    W.OUT, W.camera = OUT, lambda half, w, h: camera(w, h)
    import bpy  # noqa: F401
    src, dst = os.path.join(OUT, "dune_shot.blend"), os.path.join(OUT, "water_shot_dune.blend")
    if os.path.lexists(dst):
        os.remove(dst)
    os.symlink(src, dst)
    W.render("dune")
    log("rendered")


# ---------------------------------------------------------------------------- the air: blowing sand, dust, haze
def noise_box():
    p = os.path.join(OUT, "sand_noise.npy")
    if not os.path.exists(p):
        import clouds
        a = np.stack([0.6 * clouds.noise3(64, 4, s, 5) + 0.4 * clouds.worley(64, 6, s + 9) for s in (3, 23)])
        a = (a - a.mean((1, 2, 3), keepdims=True)) / a.std((1, 2, 3), keepdims=True)
        np.save(p, a.astype(np.float32))
    return np.load(p)



def veil(p, N):
    """Sand leaving the crest: it skims up the back in low threads, shoots off the lip as a sheet, and hangs down the face in falling curtains."""
    import clouds
    D = dunes()[0]
    e, u = p[..., 0] * ALONG[0] + p[..., 1] * ALONG[1], p[..., 0] * WIND[0] + p[..., 1] * WIND[1]
    z = p[..., 2]
    uc, H = D.crest(e)
    d = u - uc
    out = np.zeros(e.shape)
    on = np.nonzero((d > -260) & (e > 10) & (d < 620) & (z > H - 420) & (z < H + 140) & (e > -900) & (e < 19000))[0]
    if len(on):
        e, d, z, H = e[on], d[on], z[on], H[on]
        T = lambda k, a, b, c: clouds.tri(N[k], np.stack([a, b, c], -1))  # noqa: E731
        far = np.clip(e / 5000, 0, 1)
        gust = np.clip(0.62 + 1.05 * T(0, e / 1300, 0 * e + 0.3, 0 * e) + 0.55 * K.smoothstep(700, 250, e), 0.10, 2.4) * K.smoothstep(15, 130, e)
        dn = np.maximum(d, 0)
        run = e - 0.22 * dn + 9 * T(0, d / 300, e / 200, z / 300) * np.minimum(dn / 80, 1)      # threads slant as they fall
        thread = 0.9 * T(1, run / 150, dn / 4000, 0 * z + 0.2) + 0.9 * T(1, run / 61, dn / 2600 + 0.4, 0 * z + 0.6) + 0.6 * T(1, run / 27, dn / 1500, 0 * z) + 0.8 * T(1, run / 7.0, dn / 400, 0 * z + 0.8) * K.smoothstep(1000, 200, e)
        puff = T(0, d / 200 + 0.2, e / 130, (z - H) / 90 + dn / 300)
        tex = np.clip(0.26 + 0.50 * thread + 0.10 * puff, 0, 1.5) ** 1.6
        mid = H + 5 + 26 * far * np.minimum(dn / 90, 1) + 0.10 * dn - 0.0016 * dn ** 2 - 0.12 * dn                 # where the sheet rides, and how it spreads as it falls
        th = 3.0 + 0.085 * dn + 16 * far
        r = (z - mid) / np.where(z > mid, th, th * 1.9)
        sheet_ = np.exp(-r * r) * np.exp(-dn / (34 + 30 * K.smoothstep(400, 2000, e))) / (1 + dn / 60)
        s = z - D.face(e, dn, H)                                              # and what slides on down, hugging the slope
        cling = np.exp(-np.maximum(s, 0) / (4 + 0.045 * dn)) * np.exp(-dn / 120) * 0.30
        skim = np.exp(-np.maximum(z - H + 0.05 * np.maximum(-d, 0), 0) / 6.0) * np.exp(np.minimum(d, 0) / 110) * 0.8
        out[on] = float(arg("--veil", 0.026)) * (1 + 2.2 * K.smoothstep(900, 2600, e) + 0.7 * K.smoothstep(700, 250, e)) * gust * tex * np.where(d > 0, sheet_ + cling * (0.35 + 0.65 * K.smoothstep(300, 1200, e)), skim * (0.12 + 0.88 * K.smoothstep(700, 2200, e)))
    return out


def curtains(img, pos, empty, dist, w, beam, amb):
    """The sand coming over the lip in threads: thousands of fine falls side by side, each its own length, lit where they leave the crest and
    going dark as they drop into the shade. Laid on by where each pixel of the slip face is, so they stay sharp."""
    D = dunes()[0]
    e, u = pos[..., 0] * ALONG[0] + pos[..., 1] * ALONG[1], pos[..., 0] * WIND[0] + pos[..., 1] * WIND[1]
    d = u - np.interp(e, D.t, D.u)
    on = np.nonzero(~empty & (d > 0) & (d < 620) & (e > -500) & (e < 16000))
    e, d, px = e[on], d[on], dist[on] * 2 * math.tan(math.radians(HFOV / 2)) / w
    ok = np.abs(pos[on][:, 2] - D.z(e, d)) < 14
    f = lambda a, b, s, o=3: K.fbm(np.stack([a, b, 0 * a + 0.4], -1), o, s)  # noqa: E731
    gust = np.clip(0.60 + 2.0 * f(e / 620, 0 * e, 101, 2) + 0.8 * f(e / 190, 0 * e, 100, 2), 0.05, 1.7)
    run = e - 0.16 * d + (26 * f(e / 90, d / 95, 102, 3) + 5 * f(e / 16, d / 24, 109, 2)) * np.minimum(d / 80, 1)
    size = 1 + e.clip(0) / 5200                                            # farther off, only the broad falls can be seen
    long_ = (26 + 230 * np.clip(0.42 + 0.95 * f(e / (110 * size), 0 * e, 103) + 0.35 * f(run / (17 * size), 0 * e, 104), 0.03, 1.4)) * gust
    away = K.smoothstep(200, 1100, dist[on])                                 # close to us only the first few metres of each fall show
    x = d / (long_ * (0.16 + 0.84 * away))
    th = 0.0
    for lam, ln, a, sd in ((24.0, 300, 0.60, 105), (9.0, 130, 0.45, 106), (3.0, 70, 0.28, 107), (0.9, 26, 0.22, 110), (0.3, 9, 0.18, 111)):
        th = th + a * f(run / lam, d / ln, sd, 2) * np.exp(-(px / (0.45 * lam)) ** 2)
    puff = f(run / 34, d / 48, 108, 5)
    op = np.clip(0.12 + 0.36 * np.minimum(gust, 1.2) + 1.10 * th + 1.05 * puff * np.minimum(x * 1.5, 1) - 0.06 * x, 0, 1.25) * np.exp(-x ** 1.35) * (1 - np.exp(-(d + 1.5) / 2.5))
    op = np.clip(op * 0.95, 0, 0.93) * ok * (0.75 + 0.25 * away) * (0.35 + 0.65 * K.smoothstep(30, 140, dist[on]))
    sun_ = np.exp(-d / (8 + 22 * away + 38 * gust * (0.25 + 0.75 * away))) * (0.75 + 0.6 * th)
    c = np.clip(sun_, 0, 1.3)[:, None] * beam * 0.80 + amb * (0.22 + 0.40 * away + 0.20 * puff)[:, None]
    out = img.copy()
    out[on] = img[on] * (1 - op[:, None]) + c * op[:, None]
    return out


def dust(p, N):
    """What the city and the scouts throw up: rolling along the belts and hanging in a long wake."""
    import clouds
    out = np.zeros(p.shape[:-1])
    for c, k, dens in ((CITY, 1.0, 0.0060), (POOR, 0.13, 0.0060), *((c_, 0.05, 0.045) for c_ in SCOUTS)):
        L = c["length"]
        if k == 1.0:
            s, o = unway(p[..., 0], p[..., 1])
        else:
            ax = np.array([math.cos(c["yaw"]), math.sin(c["yaw"])])
            q = p[..., :2] - np.array(c["at"])
            s, o = q @ ax, q @ np.array([-ax[1], ax[0]])
        back = 0.46 * L - s
        on = np.nonzero((back > 0) & (back < (3.2 if k == 1 else 24) * L) & (np.abs(o) < 1100 * k + 0.1 * np.abs(back)) & (p[..., 2] < 420 * k + 20))[0]
        if not len(on):
            continue
        b, o, z, P = back[on], o[on], p[on, 2], p[on]
        n = 0.6 * clouds.tri(N[0], P / (900 * k + 30)) + 0.8 * clouds.tri(N[1], P / (330 * k + 12) + 0.3) + 0.45 * clouds.tri(N[1], P / (130 * k + 5) + 0.7)
        wake = np.maximum(b - 0.92 * L, 0)
        wide = (330 + 0 * b) * k + (0.09 if k == 1 else 0.022) * wake
        top = (34 + 40 * K.smoothstep(0.2 * L, 0.95 * L, b)) * k + (0.030 if k == 1 else 0.012) * wake
        body = np.exp(-np.maximum(np.abs(o + 20 * k * n) / wide - 0.72, 0) ** 2 / 0.06)
        h = np.exp(-np.maximum(z, 0) / np.maximum(top * np.clip(0.9 + 0.55 * n, 0.12, 3), 1.0))
        out[on] += dens * LOOK.get("dust", 1.0) * body * h * np.clip(0.62 + 0.55 * n, 0.04, 2.4) * K.smoothstep(0, 0.12 * L, b) * (0.30 + 0.70 * K.smoothstep(0.35 * L, 1.0 * L, b) if k == 1 else 1) * np.exp(-wake / ((1.6 if k == 1 else 8.0) * L))
    return out


def finish():
    from PIL import Image
    import jaladhi_water_shot as W
    w, h = (int(x) for x in arg("--size", "1939x811").split("x"))
    rgb, raw = W.read(os.path.join(OUT, "ws_dune_light.exr")), W.read(os.path.join(OUT, "ws_dune_place.exr"))
    d = rays(w, h)
    empty = raw.sum(-1) < 100
    pos = raw - 20000
    dist = np.where(empty, 60000.0, np.linalg.norm(pos - CAM, axis=-1))
    img = np.where(empty[..., None], sky_colour(d), rgb)
    # dusty air: thickest near the ground, gone a kilometre up
    zt = np.where(empty, 60000 * np.maximum(d[..., 2], 0) + CAM[2], np.maximum(pos[..., 2], 0))
    S = 420.0
    a_, b_ = np.exp(-CAM[2] / S), np.exp(-zt / S)
    dz = np.where(np.abs(zt - CAM[2]) < 1, 1, zt - CAM[2])
    mean = np.where(np.abs(zt - CAM[2]) < 1, a_, S * (a_ - b_) / dz)
    tau = np.minimum(dist / float(arg("--air", LOOK["haze"])) * mean * 1.6, 5)
    g = np.clip(d @ SUN, 0, 1)[..., None]
    air = np.array(LOOK["air"]) + np.array(LOOK["glow"]) * (0.10 * g + 0.45 * g ** 4)
    f = (1 - np.exp(-tau))[..., None]
    f = np.where(empty[..., None], f * 0.6, f)
    img = img * (1 - f) + air * f
    # the sand in the wind, marched small and laid over by depth
    N = noise_box()
    k = int(arg("--coarse", 3 if w > 1939 else 2 if w > 1200 else 1))
    dd, ds = d[::k, ::k].reshape(-1, 3), dist[::k, ::k].ravel()
    n = int(arg("--steps", 90))
    rng = np.random.default_rng(4)
    j = rng.random(len(dd))
    T, L = np.ones(len(dd)), np.zeros((len(dd), 3))
    phase = 0.62 + 0.75 * (1 - 0.36) / (1.36 - 1.2 * (dd @ SUN)) ** 1.5 * 0.42
    D = dunes()[0]
    beam, amb = np.array(LOOK["sun"]) * np.array(LOOK["sand"][1]) / LOOK["sand"][1][0] * 1.55, (np.array(LOOK["low"]) + LOOK["top"]) * np.array(LOOK["sand"][1]) / LOOK["sand"][1][0] * 0.30
    sl = SUN[2] / max(-(SUN @ WIND), 0.05)                             # how fast the dune's shadow falls away from the crest
    air_top = 260.0
    into = np.where(dd[:, 2] < 0, np.maximum(CAM[2] - air_top, 0) / np.maximum(-dd[:, 2], 1e-6), 0 if CAM[2] < air_top else 1e9)
    near = 12
    ways = ((veil, np.repeat(np.geomspace(near, 9000, n + 1)[None], len(dd), 0)), (dust, None))
    far_t = np.minimum(ds, 7000)
    for what, edge in ways:                                            # the crest's sand is in front, the city's dust behind it
        if edge is None:
            a = np.minimum(np.maximum(into, 20), far_t)[:, None]
            edge = a + (far_t[:, None] - a) * np.linspace(0, 1, n + 1) ** 1.0
        for i in range(n):
            t0, t1 = edge[:, i], np.minimum(edge[:, i + 1], ds)
            on = np.nonzero((t1 > t0) & (T > 0.02))[0]
            if not len(on):
                continue
            dt = (t1 - t0)[on]
            p = CAM + dd[on] * (t0[on] + dt * j[on])[:, None]
            den = what(p, N)
            hit = np.nonzero(den > 1e-6)[0]
            if not len(hit):
                continue
            p, q = p[hit], on[hit]
            lit = np.exp(-(0.5 * veil(p + SUN * 22, N) if what is veil else dust(p + SUN * 18, N) + dust(p + SUN * 50, N)) * 60)
            e_, u_ = p @ ALONG, p @ WIND
            uc, H = D.crest(e_)
            soft = 1 if what is veil else 5
            shade = np.where(u_ > uc, K.smoothstep(-10 * soft, 14 * soft, p[:, 2] - (H - sl * (u_ - uc))), 1.0)
            c = (lit * shade * phase[q])[:, None] * beam * (1 if what is veil else 0.8) + amb * ((0.15 + 0.85 * shade[:, None]) if what is veil else 1.35 * (0.6 + 0.4 * shade[:, None]))
            a = 1 - np.exp(-den[hit] * dt[hit])
            L[q] += (T[q] * a)[:, None] * c
            T[q] *= 1 - a
    log("sand in the wind")
    hh, ww = d[::k, ::k].shape[:2]
    T, L = T.reshape(hh, ww, 1), L.reshape(hh, ww, 3)
    ld = np.log(ds.reshape(hh, ww))                                    # soften the marching grain, not across edges in depth
    S_, wt = np.zeros((hh, ww, 4)), np.zeros((hh, ww, 1))
    TL = np.concatenate([L, T], -1)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            q_, l_ = np.roll(TL, (dy, dx), (0, 1)), np.roll(ld, (dy, dx), (0, 1))
            a = (np.exp(-((l_ - ld) / 0.12) ** 2) * math.exp(-(dx * dx + dy * dy) / 3.0))[..., None]
            S_ += q_ * a
            wt += a
    TL = S_ / wt
    TL = np.stack([W.up2(TL[..., i:i + 1], w, h)[..., 0] for i in range(4)], -1) if k > 1 else TL
    img = curtains(img, pos, empty, dist, w, beam, amb)
    img = img * TL[..., 3:] + TL[..., :3]
    img = O.bloom(img, 0.09, 1.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r2 = ((xx / w - 0.5) ** 2 + ((yy / h - 0.5) * h / w) ** 2)[..., None]
    img = img * (1 - 0.5 * r2)
    out = O.agx(img, float(arg("--contrast", 1.75)), float(arg("--sat", LOOK["sat"])), float(arg("--gain", LOOK["gain"])))
    out = np.clip(out + rng.normal(0, 0.007, (h, w, 1)), 0, 1)
    im = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
    if w > 1939:                                                       # made larger, brought down: clean edges
        w, h = 1939, round(h * 1939 / w)
        im = im.resize((w, h), Image.LANCZOS)
    im.save(arg("--out", os.path.join(OUT, "dune_shot.png")))
    t = Image.open(TARGET).convert("RGB").resize((w, h), 1)
    s = Image.new("RGB", (w, 2 * h + 8))
    s.paste(im, (0, 0))
    s.paste(t, (0, h + 8))
    s.save(os.path.join(OUT, "dune_shot_beside_target.jpg"), quality=90)
    log("finished")


if __name__ == "__main__" and len(sys.argv) > 1:
    {"build": build, "render": render, "finish": finish}[sys.argv[1]]()

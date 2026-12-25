"""The dune shot: white noon on Marudhara, low on the sand, a dune as tall as a mountain coming down on a city that is leaving.

Brief: Docs/image-prompts-round-2.md, C1 "The dune is coming" and C2 "the crest"; rulebook.md (white noon, low camera, the dune fills
the frame, no statues, no gold). Size targets: Docs/references/earlier-studies/Worlds-Marudhara.jpg and Cinematic-Worlds-02-Marudhara.jpg.

One dune, one formula: `height(x, y)` is the ground everywhere, built round a crest line that starts at our feet, climbs out of the
top of the frame and comes down again far to the right. The mesh follows the crest, so its edge stays sharp. Blowing sand, dust and
heat are put in afterwards from each pixel's real position.

    python3 Scripts/blender/marudhara_dune_shot.py build
    python3 Scripts/blender/marudhara_dune_shot.py render [--size 1939x811] [--samples 64] [--gpu]
    python3 Scripts/blender/marudhara_dune_shot.py finish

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

CAM = np.array([0.0, 0.0, 1.7])
HFOV = 66.0
HORIZON = 0.215                              # share of the frame's height under the horizon
WIND = K.unit([0.86, -0.50, 0.0])            # blows from behind the dune toward the plain
ALONG = np.array([0.50, 0.86, 0.0]) / math.hypot(0.50, 0.86)
SUN_EL = 45.0                                # high, and behind the dune
SUN = np.array([*(-WIND[:2] * math.cos(math.radians(SUN_EL))), math.sin(math.radians(SUN_EL))])
# the crest: where it runs on the ground, and how high it stands
CREST = np.array([(3.0, 34, 0.0), (0.5, 60, 1.6), (-9, 110, 8), (-30, 200, 30), (-66, 330, 84), (-135, 540, 200), (-235, 830, 400), (-270, 1130, 590),
                  (-150, 1480, 640), (120, 1900, 600), (470, 2400, 470), (930, 2920, 300), (1480, 3480, 150), (2250, 4150, 62), (3500, 5000, 22), (6000, 6300, 6)], float)
SCOUTS = [dict(at=(268.0, 545.0), yaw=math.radians(50), length=26.0), dict(at=(452.0, 905.0), yaw=math.radians(46), length=26.0)]
WALKERS = (17.0, 92.0)                       # a family crossing toward the platform with a sled
CITY = dict(at=(1610.0, 3130.0), yaw=math.radians(24), length=1700.0)
POOR = dict(at=(222.0, 830.0), yaw=math.radians(28), length=150.0)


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


def crest(e):
    """Downwind place and height of the crest at each distance along it, with the scallops the wind cuts in it."""
    n = K.fbm(np.stack([e / 260.0, 0 * e, 0 * e + 2], -1).reshape(-1, 3), 4, 3).reshape(np.shape(e))
    n2 = K.fbm(np.stack([e / 45.0, 0 * e, 0 * e + 7], -1).reshape(-1, 3), 3, 5).reshape(np.shape(e))
    H = np.maximum(smooth_curve(e, CE, CREST[:, 2]), 0)
    s = np.minimum(H / 60.0, 1)
    return smooth_curve(e, CE, CU) + (26 * n + 5 * n2) * s, H * (1 + 0.045 * n) + 1.4 * n2 * s


def dune(e, d):
    """Height of the dune at e along the crest and d downwind of it."""
    u, H = crest(e)
    del u
    H = np.maximum(H, 1e-3)
    lee, wd = np.maximum(d, 0), np.maximum(-d, 0)
    # the slip face: a small brow, a long steep fall, then a foot that runs out in fans
    x = lee / H
    z1 = H * (1 - 1.18 * x + 0.02 * np.exp(-(x / 0.03) ** 2) - 0.02)
    fh = 0.075 + 0.060 * K.smoothstep(60, 320, H)
    foot = fh * H * np.exp(-np.maximum(x - 0.55, 0) / 0.42)
    k = 0.055 * H + 1e-3
    z1 = np.logaddexp(z1 / k, foot / k) * k
    z1 = np.where(x < 0.45, np.minimum(z1, H), z1) - fh * H * np.exp(-1.6 / 0.42) * np.clip(x / 2.2, 0, 1)
    # tongues of sand that slipped, long ridges down the fall line, and where each came to rest
    q = np.stack([e / (7 + 0.050 * H), lee / (70 + 0.55 * H), 0 * e], -1).reshape(-1, 3)
    q2 = np.stack([e / (2.2 + 0.012 * H), lee / (40 + 0.2 * H), 0 * e + 4], -1).reshape(-1, 3)
    tong = K.fbm(q, 4, 11).reshape(np.shape(e))
    fine = K.fbm(q2, 3, 13).reshape(np.shape(e))
    on = K.smoothstep(0.015, 0.16, x) * K.smoothstep(2.4, 0.7, x)
    ridge = 1 - 2 * np.abs(fine)                                # slip lines: sharp little walls between tongues
    q3 = np.stack([e / (10 + 0.075 * H), lee / (9 + 0.10 * H), 0 * e + 12], -1).reshape(-1, 3)
    cut = K.fbm(q3, 4, 19).reshape(np.shape(e))                  # slumps under the lip: steps where a slab let go
    scar = (K.smoothstep(0.02, 0.07, cut) + 0.6 * K.smoothstep(-0.16, -0.12, cut)) * np.exp(-x / 0.16) * K.smoothstep(0.004, 0.02, x)
    z1 = z1 + on * H * (0.030 * tong + 0.0075 * ridge) - 0.013 * H * scar
    # the windward side: a long convex climb
    y = wd / H
    z2 = H * (1 - 0.01 * y - 0.010 * y ** 2)
    z2 = np.where(y > 6.0, H * 0.58 * np.exp(-np.maximum(y - 6.0, 0) * 0.13 / 0.58), z2)
    sw = K.fbm(np.stack([e / (30 + 0.35 * H), wd / (30 + 0.28 * H), 0 * e + 9], -1).reshape(-1, 3), 3, 17).reshape(np.shape(e))
    z2 = z2 + H * 0.022 * sw * K.smoothstep(0.02, 0.5, y)
    return np.where(d > 0, z1, z2)


def plain(x, y):
    p = np.stack([x, y, 0 * x], -1).reshape(-1, 3)
    r = np.hypot(x, y)
    return (0.7 * K.fbm(p / 420.0, 3, 31) + 0.16 * K.fbm(p / 38.0, 3, 33)).reshape(np.shape(x)) * K.smoothstep(4, 160, r) - 9.0 * (1 - np.exp(-np.maximum(r - 40, 0) / 1500.0))


def ground(x, y):
    e, u = x * ALONG[0] + y * ALONG[1], x * WIND[0] + y * WIND[1]
    uc, H = crest(e)
    z = np.where((e > CE[0]) & (H > 0.02), dune(e, u - uc), 0.0)
    return settle(z, plain(x, y), H)


def settle(z, z0, H):
    """Dune and plain run into each other without a seam."""
    k = 0.02 + 0.010 * np.minimum(H, 300)
    return np.logaddexp(z / k, z0 / k) * k - k * math.log(2) * np.exp(-np.abs(z - z0) / k)


def ripples(x, y, foot):
    """Wind ripples: long-crested, forking, steeper on the lee side; three sizes, each gone before the lens would blur it."""
    out = np.zeros(np.shape(x))
    p = np.stack([x, y, 0 * x], -1).reshape(-1, 3)
    for lam, amp, seed in ((0.19, 0.021, 1), (1.05, 0.055, 2), (8.5, 0.42, 3), (31.0, 1.5, 4)):
        w = K.fbm(p / (lam * 7.0), 3, 40 + seed).reshape(np.shape(x)) * 1.25 + K.fbm(p / (lam * 40.0), 2, 50 + seed).reshape(np.shape(x)) * 3.0
        a = 0.45 + 0.8 * np.clip(K.fbm(p / (lam * 16.0), 3, 60 + seed).reshape(np.shape(x)) + 0.35, 0, 1)
        ph = (x * WIND[0] + y * WIND[1]) / lam + w
        f = ph - np.floor(ph)
        prof = np.where(f < 0.70, 0.5 - 0.5 * np.cos(np.pi * f / 0.70), 0.5 + 0.5 * np.cos(np.pi * (f - 0.70) / 0.30))
        out += amp * a * (prof - 0.5) * np.exp(-(foot / (0.42 * lam)) ** 2) * (1 if lam < 5 else K.smoothstep(9 * lam, 20 * lam, np.hypot(x, y)))   # the big ones stay off our doorstep
    return out


def path(t, lane=0.0):
    """The city's road: out from under the dune's foot, across the plain to where it is now."""
    a = np.array([[-60, 1300], [330, 1900], [860, 2650], list(CITY["at"])], float)
    k = np.array([0, 0.3, 0.7, 1.0])
    q = np.stack([smooth_curve(t, k, a[:, 0]), smooth_curve(t, k, a[:, 1])], -1)
    d = np.gradient(q, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return q + np.stack([d[:, 1], -d[:, 0]], -1) * np.reshape(lane, (-1, 1)), d


ROADS = (  # tracks of small crawlers across the near sand: (points, half width of the pair, belt width)
    (np.array([[3.5, 4.5], [9, 14], [26, 48], [74, 150], [180, 372], [268, 545]], float), 2.1, 1.3),
    (np.array([[17, 5.0], [24, 21], [44, 66], [100, 190], [270, 540], [452, 905]], float), 3.4, 2.0))


def tracks(x, y, foot):
    """Belts pressed into hard sand: two flat lanes with cross bars, soft shoulders, half drifted over."""
    out, press = np.zeros(np.shape(x)), np.zeros(np.shape(x))
    r = np.hypot(x, y)
    for pts, half, belt in ROADS:
        k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        t = np.concatenate([np.arange(0, 120, 0.25), np.geomspace(120, k[-1], 900)])
        c = np.stack([smooth_curve(t, k, pts[:, 0]), smooth_curve(t, k, pts[:, 1])], -1)
        near = np.nonzero((r < 700).ravel())[0]
        q = np.stack([x.ravel()[near], y.ravel()[near]], -1)
        from mathutils.kdtree import KDTree
        kd = KDTree(len(c))
        for i, v in enumerate(c):
            kd.insert((*v, 0), i)
        kd.balance()
        # find the nearest point on a coarse net, then refine by projection
        idx = np.array([kd.find((*v, 0))[1] for v in q[::1]]) if len(q) < 4e5 else None
        if idx is None:
            order = np.argsort(c[:, 1])
            idx = order[np.clip(np.searchsorted(c[order, 1], q[:, 1]), 0, len(c) - 1)]
            for _ in range(4):
                cand = np.stack([np.clip(idx + o, 0, len(c) - 1) for o in (-24, -8, -3, -1, 0, 1, 3, 8, 24)], 1)
                dd = np.linalg.norm(c[cand] - q[:, None], axis=2)
                idx = cand[np.arange(len(q)), dd.argmin(1)]
        tan = np.gradient(c, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        rel = q - c[idx]
        s = t[idx] + (rel * tan[idx]).sum(1)
        off = rel[:, 0] * tan[idx, 1] - rel[:, 1] * tan[idx, 0]
        lane = np.abs(np.abs(off) - half)
        fill = np.clip(0.75 + 0.9 * K.fbm(np.stack([q[:, 0] / 3, q[:, 1] / 3, 0 * q[:, 0]], -1), 3, 71), 0.15, 1)
        inside = K.smoothstep(belt / 2 + 0.05, belt / 2 - 0.05, lane)
        bars = np.where((s / 0.42) % 1 < 0.42, 1.0, 0.0) * np.exp(-(foot.ravel()[near] / 0.16) ** 2)
        rim = np.exp(-((lane - belt / 2 - 0.12) / 0.12) ** 2)
        out.ravel()[near] += fill * (inside * (-0.060 + 0.028 * bars) + 0.030 * rim)
        press.ravel()[near] = np.maximum(press.ravel()[near], inside * fill)
    return out, press


def sheet(name, P, mat, press=None, foot=None):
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
    if press is not None:
        me.attributes.new("press", "FLOAT", "POINT").data.foreach_set("value", press.astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sand():
    """Pale quartz with a little amber and black in it: rough, bright, never shiny; coarser dark grains lie in the troughs."""
    import bpy
    import jaladhi_look as L
    m = bpy.data.materials.new("MAR_Sand")
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    g = n("ShaderNodeNewGeometry")
    pos = g.outputs["Position"]
    cd = n("ShaderNodeCameraData").outputs["View Distance"]
    near = n.ramp(n.math("DIVIDE", cd, 60.0), (0.0, 1.0), (1.0, 0.0))
    c = n.mix(n.ramp(n.noise(pos, 0.004, 5, 0.6), (0.35, 0.0), (0.65, 1.0)), (0.62, 0.515, 0.385), (0.72, 0.625, 0.490))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(pos, 0.06, 7, 0.65), (0.45, 0.0), (0.70, 0.6)), 0.6), c, (0.54, 0.445, 0.335))
    grain = n("ShaderNodeTexWhiteNoise", {"Vector": n("ShaderNodeVectorMath", {0: pos, 3: 260.0}, operation="SCALE").outputs[0]}).outputs["Value"]
    c = n.mix(n.math("MULTIPLY", n.ramp(grain, (0.0, 0.8), (0.10, 0.0)), near), c, (0.17, 0.12, 0.08))
    c = n.mix(n.math("MULTIPLY", n.ramp(grain, (0.90, 0.0), (1.0, 0.7)), near), c, (0.92, 0.88, 0.80))
    pr = n("ShaderNodeAttribute", attribute_name="press").outputs["Fac"]
    c = n.mix(n.math("MULTIPLY", pr, 0.35), c, (0.42, 0.34, 0.25))
    t.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Diffuse Roughness"].default_value = 0.8
    b.inputs["Specular IOR Level"].default_value = 0.25
    # ripples past where the mesh carries them, faded so they never crawl
    sc = n("ShaderNodeMapping", {"Vector": pos, "Rotation": (0, 0, math.atan2(-WIND[1], WIND[0]))})
    hs = 0.0
    for lam, amp, far in ((0.95, 0.060, 420.0), (7.5, 0.50, 3000.0)):
        w = n("ShaderNodeTexWave", {"Vector": sc.outputs[0], "Scale": 0.314 / lam, "Distortion": 9.0, "Detail": 3.0, "Detail Scale": 0.35, "Detail Roughness": 0.5}, wave_profile="SAW", bands_direction="X").outputs["Fac"]
        fade = n.math("MULTIPLY", n.ramp(n.math("DIVIDE", cd, far), (0.35, 1.0), (1.0, 0.0)), n.ramp(n.math("DIVIDE", cd, 45.0 * lam), (0.3, 0.0), (1.0, 1.0)))
        hs = n.math("ADD", hs, n.math("MULTIPLY", n.math("MULTIPLY", w, amp), fade))
    hs = n.math("ADD", hs, n.math("MULTIPLY", n.math("MULTIPLY", grain, 0.0016), near))
    t.links.new(n("ShaderNodeBump", {"Height": hs, "Strength": 1.0, "Distance": 1.0}).outputs[0], b.inputs["Normal"])
    return m


def rays(w, h):
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h)
    t = math.tan(math.radians(HFOV / 2))
    d = np.stack([X * t, np.ones_like(X), (Y - HORIZON) * 2 * h / w * t], -1)
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def land(mat, res=1.0):
    t = math.tan(math.radians(HFOV / 2)) * 1.12
    # near and far plain: a fan from under the lens, rows closer where they show more
    a = np.linspace(-t, t, int(1900 * res))
    r = np.concatenate([1 / np.linspace(1 / 2.2, 1 / 170.0, int(1300 * res)), np.geomspace(171, 14000, int(500 * res))])
    R, A = np.meshgrid(r, a, indexing="ij")
    x, y = R * A, R
    foot = np.maximum(R * 2 * t / len(a), np.gradient(r)[:, None] * 0.35)
    z = ground(x, y)
    # under the dune's own mesh the plain sinks out of the way
    e_, u_ = x * ALONG[0] + y * ALONG[1], x * WIND[0] + y * WIND[1]
    uc, H = crest(e_)
    q = (u_ - uc) / np.maximum(H, 1)
    z = z - (0.6 + 0.02 * H) * K.smoothstep(64, 84, e_) * K.smoothstep(-12.6, -12.0, q) * K.smoothstep(2.4, 2.2, q) * (H > 1.5)
    tr, press = tracks(x, y, foot)
    z = z + ripples(x, y, foot) * (1 - 0.92 * press) + tr
    sheet("plain", np.stack([x, y, z], -1), mat, press)
    # the dune, laid along its crest
    e = np.concatenate([np.arange(60, 700, 0.9 / res), np.geomspace(700, 6500, int(1500 * res))])
    s1 = np.concatenate([[0, 0.002, 0.005, 0.009], np.linspace(0.014, 1, int(300 * res)) ** 1.25 * 2.5])
    s2 = np.concatenate([[0, 0.002, 0.006, 0.012], np.linspace(0.02, 1, int(200 * res)) ** 1.3 * 13.0])
    uc, H = crest(e)
    for nm, s, sg in (("lee", s1, 1), ("windward", s2, -1)):
        E, S = np.meshgrid(e, s, indexing="ij")
        D = sg * S * np.maximum(H, 1)[:, None]
        Z = dune(E, D)
        Z[:, 0] = np.maximum(H, Z[:, 0])
        U = uc[:, None] + D
        x, y = E * ALONG[0] + U * WIND[0], E * ALONG[1] + U * WIND[1]
        Z = settle(Z, plain(x, y), H[:, None])
        ft = np.maximum(np.gradient(e)[:, None], np.abs(np.gradient(s))[None] * H[:, None])
        Z = Z + ripples(x, y, ft) * (1 if sg < 0 else 0.3)
        P = np.stack([x, y, Z], -1)
        sheet(nm, P if sg < 0 else P[:, ::-1], mat)
    log("land")


def camera(w, h):
    import bpy
    import fh_common as fh
    c = fh.camera("dune", CAM, CAM + [0, 100, 0], 28)
    c.data.sensor_fit = "HORIZONTAL"
    c.data.angle = math.radians(HFOV)
    c.data.shift_y = (0.5 - HORIZON) * h / w
    c.data.clip_start, c.data.clip_end = 0.1, 60000
    bpy.context.scene.camera = c


def sky_colour(d):
    """White at the rim, faintly blue overhead, blinding toward the sun."""
    up = np.clip(d[..., 2], 0, 1)[..., None]
    t = np.clip(d @ SUN, 0, 1)[..., None]
    c = np.array([1.06, 1.05, 1.03]) + (np.array([0.36, 0.58, 0.88]) - np.array([1.06, 1.05, 1.03])) * (1 - np.exp(-up * 2.1))
    return c + np.array([1.0, 0.97, 0.90]) * (0.55 * t ** 5 + 1.6 * t ** 40)


def light():
    import bpy
    from mathutils import Vector
    w, h = 512, 256
    lon, lat = np.meshgrid((np.arange(w) + 0.5) / w * 2 * math.pi - math.pi, math.pi / 2 - (np.arange(h) + 0.5) / h * math.pi)
    d = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    a = sky_colour(d)
    a = a * [0.72, 0.90, 1.28]        # in the shade only the blue overhead lights the sand
    a[lat < 0] = [0.42, 0.37, 0.31]
    a = a[:, ::-1]
    im = bpy.data.images.new("noon", w, h, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1))], -1).astype(np.float32).ravel())
    im.pack()
    wo = bpy.data.worlds.new("noon")
    bpy.context.scene.world = wo
    wo.use_nodes = True
    t = wo.node_tree
    e = t.nodes.new("ShaderNodeTexEnvironment")
    e.image = im
    t.links.new(e.outputs[0], t.nodes["Background"].inputs["Color"])
    t.nodes["Background"].inputs["Strength"].default_value = 0.23
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.color = 7.6, math.radians(0.55), (1.0, 0.965, 0.90)
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = Vector(SUN).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def build():
    import bpy
    import fh_common as fh
    fh.reset_scene()
    m = sand()
    land(m, float(arg("--res", 1.0)))
    if "--bare" not in sys.argv:
        import platform_city as PC
        z = lambda x, y: float(ground(np.array([x]), np.array([y]))[0])  # noqa: E731
        PC.place(CITY, POOR, z, log)
        PC.small_things(SCOUTS, WALKERS, z)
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


# ---------------------------------------------------------------------------- the air: blowing sand, dust, haze, heat
def noise_box():
    p = os.path.join(OUT, "sand_noise.npy")
    if not os.path.exists(p):
        import clouds
        a = np.stack([0.6 * clouds.noise3(64, 4, s, 5) + 0.4 * clouds.worley(64, 6, s + 9) for s in (3, 23)])
        a = (a - a.mean((1, 2, 3), keepdims=True)) / a.std((1, 2, 3), keepdims=True)
        np.save(p, a.astype(np.float32))
    return np.load(p)


def veil(p, N):
    """How thick the blowing sand is at p: a sheet off the crest that thickens, tears into plumes and falls back over a kilometre."""
    import clouds
    e, u, z = p @ ALONG, p @ WIND, p[..., 2]
    uc, H = np.interp(e, veil.e, veil.u), np.interp(e, veil.e, veil.h)
    d = u - uc
    big = H > 6
    s = np.clip(H / 500.0, 0.05, 1)
    dn = np.maximum(d, 0)
    # torn off the lip: fine threads along the wind, swelling as they lift; gone from sight within a couple of hundred metres
    q = np.stack([d / (420 * s + 30), e / (30 * s + 5), (z - H) / (46 * s + 6) - d / (260 * s + 30)], -1)
    a, b = clouds.tri(N[0], q * 0.9), clouds.tri(N[1], q * 1.9 + 0.31)
    gust = np.clip(0.75 + 0.75 * clouds.tri(N[0], np.stack([0 * e + 0.2, e / (900 * s + 100), 0 * e], -1)), 0.12, 2.2)
    top = 34 * s * (1 + 0.55 * a) * (1 - np.exp(-dn / (45 * s + 3))) - 0.10 * dn
    th = (0.8 + 4.5 * s) + 0.12 * dn
    r = (z - H - top) / th
    lip = np.exp(-r * r) * np.exp(-dn / (62 * s + 7)) * K.smoothstep(-22 * s - 1.5, 2, d) * np.clip(0.42 + 0.50 * a + 0.46 * b, 0, 2.6) ** 2.6
    # what stays in the air for a kilometre: an even thinning haze under the wind
    hang = np.exp(-(np.maximum(z - H, 0) / (45 * s + 5)) ** 2) * np.exp(-dn / (700 * s + 20)) * (dn > 0) * np.clip(0.8 + 0.25 * a, 0, 2)
    # and what slides back down the face in thin tongues, hugging it
    face = H - 1.18 * dn
    tongue = np.clip(clouds.tri(N[0], np.stack([dn / (1700 * s + 60), e / (44 * s + 8), 0 * e], -1)) - 0.35, 0, 2.5) ** 1.5
    fall = np.exp(-np.maximum(z - face, 0) / (2.5 + 6 * s)) * (d > 0) * (z > 0) * np.exp(-dn / (210 * s + 8)) * tongue
    return np.where(big, lip * gust * (0.42 + 3.6 * K.smoothstep(1650, 2300, e)) * float(arg("--veil", 0.017)) * (0.30 + 0.70 * s) + 0.00007 * hang + 0.0022 * fall, 0.0)


def dust(p, N):
    """The low wall behind each platform and along the dune's foot."""
    import clouds
    out = 0.0
    for c, k, dens in ((CITY, 1.0, 0.0026), (POOR, 0.24, 0.008), *((c_, 0.03, 0.012) for c_ in SCOUTS)):
        ax = np.array([math.sin(math.pi / 2 - c["yaw"]), math.cos(math.pi / 2 - c["yaw"])])
        q = p[..., :2] - np.array(c["at"])
        L = c["length"]
        s, o = q @ ax, q @ np.array([-ax[1], ax[0]])
        back = -(s - 0.52 * L)                                    # from the bow backwards
        wide = 170 * k + (0.13 if L > 60 else 0.05) * np.maximum(back, 0)
        n = clouds.tri(N[0], np.stack([p[..., 0], p[..., 1], p[..., 2] * 1.4], -1) / (330 * k + 40)) + 0.55 * clouds.tri(N[1], p / (110 * k + 14))
        top = (26 * k + (0.050 if L > 60 else 0.030) * np.maximum(back, 0) ** 0.98) * (1 + 0.45 * n)
        out = out + dens * np.exp(-(o / wide) ** 2) * np.exp(-np.maximum(p[..., 2], 0) / np.maximum(top * 0.55, 2)) * K.smoothstep(0, 0.16 * L, back) * np.exp(-back / (1.35 * L if L > 60 else 3.5 * L)) * np.clip(0.55 + 0.5 * n, 0, 2)
    return out


def finish():
    from PIL import Image
    import jaladhi_water_shot as W
    w, h = (int(x) for x in arg("--size", "1939x811").split("x"))
    rgb, raw = W.read(os.path.join(OUT, "ws_dune_light.exr")), W.read(os.path.join(OUT, "ws_dune_place.exr"))
    d = rays(w, h)
    empty = raw.sum(-1) < 100
    pos = raw - 20000
    dist = np.where(empty, 30000.0, np.linalg.norm(pos - CAM, axis=-1))
    sky = sky_colour(d)
    img = np.where(empty[..., None], sky, rgb)
    # clear hot air: thin, white, thicker near the ground
    z1 = np.where(empty, 30000 * np.maximum(d[..., 2], 0), np.maximum(pos[..., 2], 0))
    q = np.maximum(z1, 0.5) / 260.0
    tau = np.minimum(dist / float(arg("--air", 21000)) * (0.35 + 0.65 * (1 - np.exp(-q)) / q), 4)
    air = np.array([0.86, 0.93, 1.04]) + np.array([0.30, 0.27, 0.20]) * np.clip(d @ SUN, 0, 1)[..., None] ** 4
    f = np.where(empty, 0.0, 1 - np.exp(-tau))[..., None]
    img = img * (1 - f) + air * f
    # the sand in the wind, marched at half size and laid over by depth
    N = noise_box()
    veil.e = np.linspace(CE[0], CE[-1], 4000)
    veil.u, veil.h = crest(veil.e)
    k = 2 if w > 1200 else 1
    dd, ds = d[::k, ::k].reshape(-1, 3), dist[::k, ::k].ravel()
    n = int(arg("--steps", 90))
    rng = np.random.default_rng(4)
    j = rng.random(len(dd))
    edge = np.geomspace(35, 5200, n + 1) - 33
    T, L = np.ones(len(dd)), np.zeros((len(dd), 3))
    cos = dd @ SUN
    phase = 0.62 + 0.75 * (1 - 0.36) / (1.36 - 1.2 * cos) ** 1.5 * 0.42
    for i in range(n):
        t0, t1 = edge[i], np.minimum(edge[i + 1], ds)
        on = np.nonzero((t1 > t0) & (T > 0.02))[0]
        if not len(on):
            continue
        dt = t1[on] - t0
        p = CAM + dd[on] * (t0 + dt * j[on])[:, None]
        v, g = veil(p, N), dust(p, N)
        den = v + g
        # light: the sun through what lies toward it, and the white sky all round; dust in the dune's shade goes blue
        lit = np.exp(-(veil(p + SUN * 45, N) + dust(p + SUN * 25, N)) * 70)
        e_, u_ = p @ ALONG, p @ WIND
        dn = np.maximum(u_ - np.interp(e_, veil.e, veil.u), 0)
        shade = K.smoothstep(-25, 30, p[:, 2] - (np.interp(e_, veil.e, veil.h) - math.tan(math.radians(SUN_EL)) * dn))
        c = (lit * shade * phase[on])[:, None] * np.array([1.75, 1.62, 1.40]) + np.array([0.44, 0.475, 0.55]) * (0.55 + 0.45 * shade[:, None])
        a = 1 - np.exp(-den * dt)
        L[on] += (T[on] * a)[:, None] * c
        T[on] *= 1 - a
    log("sand in the wind")
    hh, ww = d[::k, ::k].shape[:2]
    T, L = T.reshape(hh, ww, 1), L.reshape(hh, ww, 3)
    # soften the marching grain, not across edges in depth
    ld = np.log(ds.reshape(hh, ww))
    S, wt = np.zeros((hh, ww, 4)), np.zeros((hh, ww, 1))
    TL = np.concatenate([L, T], -1)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            q_, l_ = np.roll(TL, (dy, dx), (0, 1)), np.roll(ld, (dy, dx), (0, 1))
            a = (np.exp(-((l_ - ld) / 0.12) ** 2) * math.exp(-(dx * dx + dy * dy) / 4.0))[..., None]
            S += q_ * a
            wt += a
    TL = S / wt
    TL = np.stack([W.up2(TL[..., i:i + 1], w, h)[..., 0] for i in range(4)], -1) if k > 1 else TL
    img = img * TL[..., 3:] + TL[..., :3]
    # heat: far things tremble and melt into the ground
    row = (1 - HORIZON) * h
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    band = np.exp(-((yy - row + 0.006 * h) / (0.020 * h)) ** 2) * (yy < row + 0.03 * h)
    nz = lambda a, b, s: K.vnoise(np.stack([xx / a, yy / b, 0 * xx + s], -1).reshape(-1, 3), int(s)).reshape(h, w)  # noqa: E731
    dx, dy = band * 2.2 * nz(w / 90, h / 260, 3) * w / 1939, band * 1.5 * nz(w / 60, h / 300, 5) * w / 1939
    sx, sy = np.clip(xx + dx, 0, w - 1.001), np.clip(yy + dy, 0, h - 1.001)
    x0, y0 = sx.astype(int), sy.astype(int)
    fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    img = (img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy) + (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy
    img = O.bloom(img, 0.09, 1.0)
    r2 = ((xx / w - 0.5) ** 2 + ((yy / h - 0.5) * h / w) ** 2)[..., None]
    img = img * (1 - 0.42 * r2)
    out = O.agx(img, float(arg("--contrast", 1.7)), float(arg("--sat", 1.22)), float(arg("--gain", 2.25)))
    # noon has no middle: lit sand near white, shade deep and cold
    c = float(arg("--curve", 0.75))
    lum = (out @ [0.2126, 0.7152, 0.0722])[..., None]
    x = np.clip((lum - 0.17) / 0.72, 0, 1)
    x = np.where(x < 0.75, 0.75 * (x / 0.75) ** 1.22, x)
    want = 0.045 + 0.93 * x * x * (3 - 2 * x)
    out = out * ((1 - c) + c * want / np.maximum(lum, 1e-3))
    cool = np.clip((0.62 - lum) / 0.26, 0, 1) * np.clip((lum - 0.02) / 0.10, 0, 1)
    out = out * (1 + cool * np.array([-0.15, -0.01, 0.17]))
    out = np.clip(out + rng.normal(0, 0.0075, (h, w, 1)), 0, 1)
    im = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
    im.save(arg("--out", os.path.join(OUT, "dune_shot.png")))
    t = Image.open(TARGET).convert("RGB").resize((w, h), 1)
    s = Image.new("RGB", (w, 2 * h + 8))
    s.paste(im, (0, 0))
    s.paste(t, (0, h + 8))
    s.save(os.path.join(OUT, "dune_shot_beside_target.jpg"), quality=90)
    log("finished")


if __name__ == "__main__" and len(sys.argv) > 1:
    {"build": build, "render": render, "finish": finish}[sys.argv[1]]()

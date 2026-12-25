"""One street of Marudhara, close up: homes of lapped shell riding level while the deck leans, with the queen's court shining above them; and,
with --poor, a lane on the platform that is falling behind.

This is the proof for the new homes (kits/marudhara_homes.py), before the platform cities are filled with them.
Target: Docs/references/earlier-studies/Worlds-Marudhara.jpg for light and air; the scripts for how people live.

    python3 Scripts/blender/marudhara_lane.py build [--poor]
    python3 Scripts/blender/marudhara_lane.py render [--poor] [--size 1358x568] [--samples 48]
    python3 Scripts/blender/marudhara_lane.py finish [--poor] [--out lane.png]

Add --people to render and finish for the close view of the people in it (same build).

Output: Renders/blender/world/marudhara/lane/ (not in Git).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import jaladhi_water_shot as WS  # noqa: E402
import marudhara_dune_shot as MD  # noqa: E402
import ocean as O  # noqa: E402

arg, log = WS.arg, WS.log
POOR = "--poor" in sys.argv
OUT = WS.OUT = os.path.join(HERE, "..", "..", "Renders", "blender", "world", "marudhara", "lane_poor" if POOR else "lane")
LEAN = -11.0 if POOR else 8.0         # the deck's fall across the street, degrees
RISE = 0.02 if POOR else 0.075        # and how it climbs ahead
WS.CAM = np.array([0.0, 0.0, 0.0])
WS.TURN, WS.HFOV = -4.0, 70.0
WS.EYE["above"], WS.HORIZON["above"] = 1.95, 0.30
PEOPLE = "--people" in sys.argv
if PEOPLE:                             # the same street, a few steps in, at eye height
    WS.CAM = np.array([0.42, 6.15, 0.42])
    WS.TURN, WS.HFOV = -10.0, 42.0
    WS.EYE["above"], WS.HORIZON["above"] = 1.42, 0.50
_a, _e = math.radians(128 if not POOR else 146), math.radians(47)
SUN = MD.SUN = np.array([math.sin(_a) * math.cos(_e), math.cos(_a) * math.cos(_e), math.sin(_e)])
deck = lambda x, y: x * math.tan(math.radians(LEAN)) * np.clip(1 - np.maximum(np.abs(x) - 30, 0) / 60, 0, 1) + RISE * y  # noqa: E731


def lens(half, w, h, cam=WS.camera):
    """For the close view, a real lens: sharp on the faces, soft behind them."""
    c = cam(half, w, h)
    if PEOPLE:
        c.data.dof.use_dof, c.data.dof.focus_distance, c.data.dof.aperture_fstop = True, 3.4, 1.6
        c.data.lens_unit = "FOV"
    return c


WS.camera = lens


def build():
    import bpy
    import fh_common as fh
    import dressed as DR
    import homes_make as M
    import marudhara_homes as MH
    from mathutils import Matrix
    fh.reset_scene()
    mats = M.surfaces("MAR", sea=False)
    town = fh.collection("street")
    r = np.random.default_rng(int(arg("--seed", 3)))
    lib = {}
    cast = DR.crowd("marudhara", os.path.join(HERE, "..", "..", "Renders", "blender", "world", "marudhara", "folk.blend"), mats)
    log("people", len(cast))
    crowd_ = fh.collection("people")
    some = lambda pose, x, y, z, yaw, only=None: DR.put(cast, pose, (x, y, z), yaw, r, crowd_, only)  # noqa: E731

    def home(kind, seed, p, yaw, s=1.0):
        if (kind, seed) not in lib:
            mk, info = MH.KINDS[kind](seed)
            o = mk.build(f"{kind}{seed}", mats, town)
            lib[kind, seed] = o.data, info
            bpy.data.objects.remove(o)
        me, info = lib[kind, seed]
        o = bpy.data.objects.new(kind, me)
        town.objects.link(o)
        o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(s, 4)
        return info
    mk = M.Maker(8 if POOR else 6)
    R = mk.r
    rich = 0.0 if POOR else 0.5
    if POOR:
        half = 3.0
        rows = [(-1, 10.2, 0, "mended", 18, 34), (-1, 16.6, 0, "poor_limpets", 6, 30), (-1, 22.4, 0, "mended", 8, 24), (-1, 27.4, 0, "poor_bud", 12, 20), (-1, 33.0, 0, "poor_lapped", 11, 25), (-1, 41, 0, "mended", 28, 10), (-1, 48, 0, "poor_beetle", 13, 20), (-1, 55, 0, "poor_limpets", 16, 0),
                (1, 11.4, 0, "mended", 38, -36), (1, 17.8, 0, "poor_lapped", 31, -34), (1, 22.8, 0, "poor_wound", 4, -70), (1, 29.4, 0, "poor_limpets", 26, -20), (1, 36.0, 0, "mended", 48, -15), (1, 42.5, 0, "poor_tower", 15, 0), (1, 48, 0, "poor_lapped", 21, -10), (1, 56, 0, "mended", 8, 0),
                (-1, 17.8, 1, "mended", 48, 25), (-1, 26, 1, "poor_limpets", 16, 20), (-1, 36.5, 1, "mended", 38, 10), (1, 14, 1, "mended", 28, -25), (1, 25.6, 1, "mended", 8, -10), (1, 33, 1, "poor_bud", 22, 0), (-1, 46, 1, "poor_limpets", 6, 0)]
    else:
        half = 3.7
        rows = [(-1, 10.6, 0, "bud", 2, 30), (-1, 17.6, 0, "lapped", 1, 34), (-1, 25.2, 0, "beetle", 3, 30), (-1, 32.6, 0, "wound", 4, 74), (-1, 39.6, 0, "limpets", 6, 25), (-1, 47, 0, "tower", 5, 10), (-1, 54, 0, "lapped", 11, 15), (-1, 62, 0, "bud", 12, 0),
                (1, 12.6, 0, "limpets", 26, -34), (1, 20.0, 0, "wound", 24, -64), (1, 27.2, 0, "tower", 15, -26), (1, 33.4, 0, "lapped", 21, -30), (1, 41.6, 0, "bud", 22, -20), (1, 48, 0, "beetle", 13, -26), (1, 55.4, 0, "wound", 14, -70), (1, 62, 0, "limpets", 16, 0),
                (-1, 16.0, 1, "tower", 25, 20), (-1, 23.5, 1, "limpets", 36, 26), (-1, 30.0, 1, "tower", 35, 10), (-1, 38, 1, "bud", 32, 20), (-1, 46, 1, "beetle", 23, 20), (-1, 55, 1, "tower", 5, 0),
                (1, 17.0, 1, "bud", 42, -24), (1, 24.4, 1, "lapped", 31, -30), (1, 33, 1, "beetle", 33, -26), (1, 40.4, 1, "tower", 45, 0), (1, 48, 1, "limpets", 46, 0), (1, 57, 1, "tower", 25, 0)]
    # the deck: old plate, lapped and patched, sand in every corner
    D = lambda u, v: np.stack([v, u, deck(v, u) + 0.0 * u], -1)  # noqa: E731
    mk.patches("plate", D, (-6, 44, -7.5, 7.5), [(0.30, 0.235, 0.17), (0.34, 0.28, 0.21), (0.25, 0.20, 0.155), (0.38, 0.30, 0.21)], 1.9, lift=0.02, thick=0.03, seam="rivet", res=0.5, jitter=0.03)
    big = lambda x0, x1, y0, y1, n: np.stack(np.meshgrid(np.linspace(y0, y1, n), np.linspace(x0, x1, n), indexing="ij")[::-1], -1)  # noqa: E731
    q = big(-90, 90, -12, 260, 80)
    mk.grid("plate", np.concatenate([q, (deck(q[..., 0], q[..., 1]) - 0.05)[..., None]], -1), (0.33, 0.265, 0.19))
    q = big(-9, 9, -4, 60, 240)
    import king_kit as K
    f = K.fbm(np.concatenate([q / [1.6, 5.0], 0 * q[..., :1]], -1).reshape(-1, 3), 5, 4).reshape(q.shape[:2])
    edge_ = np.clip((np.abs(q[..., 0] + 0.8 * np.sin(q[..., 1] * 0.23)) - half + 1.3) / 2.2, 0, 1)
    mk.grid("sand", np.concatenate([q, (deck(q[..., 0], q[..., 1]) - 0.10 + 0.20 * f + (0.42 if POOR else 0.26) * edge_ + 0.012 * np.sin(q[..., 1] * 26 + 5 * f + q[..., 0] * 3) + 0.05 * np.clip(f, 0, 1))[..., None]], -1), (0.60, 0.40, 0.25))
    edge = lambda sd, y: sd * (half + 0.5 * math.sin(y * 0.19 + sd * 1.3)) - 0.0035 * max(y - 30, 0) ** 2  # noqa: E731
    for i, (sd, y, up, kind, seed, turn) in enumerate(rows):
        if (kind, seed) not in lib:
            o = home(kind, seed, (0, 0, -500), 0)
        w, d = lib[kind, seed][1]["r"]
        if kind.endswith("wound"):
            w, d = d, w
        x = edge(sd, y) + sd * (d + 0.75 + (0 if not up else (4.6 if POOR else 7.2)))
        g = float(deck(x, y))
        fl = g + 0.95 + abs(math.tan(math.radians(LEAN))) * d * 0.7 + (0 if not up else R.uniform(2.6, 3.6) if POOR else R.uniform(4.2, 6.4))
        yaw = 90 * -sd + (0 if sd < 0 else 0)
        s = 1.0
        home(kind, seed, (x, y, fl), (90 if sd < 0 else -90) - turn, s)
        with mk.at(M.move(x, y, fl), M.rot(M.UP, 90 if sd < 0 else -90)):
            if POOR:
                MH.props(mk, R, w + 0.3, d + 0.5, fl - g + 0.25 if not up else 0.7)
            else:
                MH.cradle(mk, R, rich, w + 0.45, d + 0.55, fl - g if not up else 1.4, LEAN * sd if not up else 0)
            if up:       # carried on a stalk with a collar, like everything that has to stand on something that moves
                h = fl - g
                mk.lathe("shell" if not POOR else "plate", [(d * 0.62, -0.5), (d * 0.34, -1.4), (0.55, -2.2), (0.50, -h * 0.7), (0.75, -h - 0.4)], mk.vary(MH.tones(R, rich)[0]), 26)
                for z in (-1.9, -h * 0.6):
                    a = np.linspace(0, 6.283, 30)
                    mk.tube("steel", np.stack([0.66 * np.cos(a), 0.66 * np.sin(a), 0 * a + z], -1), 0.07, MH.IRON, 7, caps=False)
        if not up:
            xs = edge(sd, y) + sd * 0.62       # steps down to the leaning deck
            n = max(1, int((fl - deck(xs, y)) / 0.26))
            if POOR:
                MH.gear(mk, R, (xs, y, deck(xs, y)), 0.5, 0.35)
            for k in range(n):
                zz = fl - 0.20 - k * 0.27
                xk = edge(sd, y) + sd * (0.62 - 0.27 * k)
                if zz > deck(xk, y) + 0.05:
                    mk.plank("steel", (xk, y - 0.6, zz), (xk, y + 0.6, zz), 0.27, 0.05, mk.vary((0.30, 0.24, 0.17)), n=2)
            if POOR:
                ys = y - w - 0.2
                MH.scrap(mk, R, (edge(sd, ys) + sd * 0.5, ys, deck(edge(sd, ys) + sd * 0.5, ys)), 9)
                MH.scrap(mk, R, (edge(sd, y) + sd * 0.9, y + 0.8, deck(edge(sd, y) + sd * 0.9, y)), 5, 0.7)
            if y < 48:         # tanks, jars, somebody at the door
                yy = y + R.choice([-1, 1]) * (w + 0.1)
                xt = edge(sd, yy) + sd * 0.5
                MH.tank(mk, R, (xt, yy, deck(xt, yy) + 0.05), R.uniform(1.0, 1.6), R.uniform(0.34, 0.5))
                mk.tube("steel", M.bez([(x - sd * d * 0.75, y + (yy - y) * 0.8, fl - 0.02), (xt + sd * 0.3, yy, fl - 0.35), (xt, yy, deck(xt, yy) + 1.5)], 12), 0.035, MH.BRASS if not POOR else MH.IRON, 7)
                for _ in range(int(R.integers(2, 5 if not POOR else 8))):
                    yj = y + R.uniform(-w, w)
                    xj = edge(sd, yj) + sd * R.uniform(0.0, 0.6)
                    MH.jar(mk, R, (xj, yj, float(deck(xj, yj)) + 0.05), R.uniform(0.35, 0.75), MH.pick(R, [(0.27, 0.135, 0.080), (0.34, 0.225, 0.140), (0.10, 0.125, 0.130), (0.20, 0.095, 0.060)]))
                if R.random() < 0.65:
                    some(R.choice(["stand", "sit", "talk", "shade"]) if not POOR else R.choice(["stand", "crouch", "talk"]), x - sd * (d + 0.05), y + R.uniform(0.8, 1.3) * R.choice([-1, 1]), fl + 0.03, (90 if sd < 0 else -90) + R.uniform(-40, 40))
            if y < 45:             # rungs up the side, for whoever sweeps the sand off
                yl = y + R.choice([-1, 1]) * w * 0.55
                xl = x - sd * d * 0.55
                mk.ladder((xl - sd * 0.75, yl, fl), (xl + sd * 0.10, yl, fl + R.uniform(2.4, 3.4)), 0.42, (0.20, 0.155, 0.115), 0.020, 0.29)
    # cloth over the street: everybody's, tied to everybody's
    ties = [(13.0, 4.1, 5.0), (19.5, 4.6, 4.4), (27.0, 4.8, 5.4), (35, 5.6, 5.0), (43, 5.6, 6.2)]
    for j, (y, za, zb) in enumerate(ties):
        if POOR:
            za, zb = za * 0.70, zb * 0.70
        a, b = np.array([edge(-1, y) - 0.9, y, za + deck(-4, y)]), np.array([edge(1, y) + 0.9, y + R.uniform(-1, 1), zb + deck(4, y)])
        wd = R.uniform(2.0, 3.4)
        t0, t1 = (0.0, 0.62) if j % 2 == 0 else (0.36, 1.0)
        c = [a + (b - a) * t0, a + (b - a) * t1 + [0, 0.3, 0], a + (b - a) * t1 + [0, wd, R.uniform(-0.4, 0.5)], a + (b - a) * t0 + [0, wd * R.uniform(0.7, 1.1), R.uniform(-0.2, 0.7)]]
        q = MH.shade(mk, R, c, MH.pick(R, MH.CLOTHS), (np.array(MH.pick(R, MH.CLOTHS)), int(R.integers(5, 11))) if R.random() < 0.6 else None, 0.07, (4 * R.normal(), 5.0, 2.0), 2 + j % 2)
        del q
        for p, e in ((c[0], a), (c[1], b), (c[2], b + [0, wd, 0]), (c[3], a + [0, wd, 0])):
            if np.linalg.norm(p - e) > 0.3:
                mk.rope(p, e + [0.0, 0, 0.1], 0.04, 0.012)
            q = np.array([e[0] + 0.25 * np.sign(e[0]), e[1], 0])
            mk.pole((q[0], q[1], float(deck(q[0], q[1]))), e + [0.0, 0, 0.25], 0.05, (0.26, 0.19, 0.13), 0.008)
    for y in np.arange(12, 58, 3.7):          # water lines and cables slung from home to home
        a, b = np.array([edge(-1, y) - 2.5, y, R.uniform(4.5, 8) + deck(-6, y)]), np.array([edge(1, y) + 2.5, y + R.uniform(-3, 3), R.uniform(4.5, 8) + deck(6, y)])
        mk.rope(a, b, R.uniform(0.3, 0.9), R.choice([0.012, 0.018, 0.030]), (0.075, 0.055, 0.042), 26)
    # people and what they push
    MH.cart(mk, R, (1.0 if not POOR else -0.6, 13.6, float(deck(1.0, 13.6)) + 0.04), 80, (LEAN * 0.9, 0))
    on = lambda x, y: float(deck(x, y)) + 0.012  # noqa: E731
    walk = [("talk", -1.05, 9.3, 60, "woman"), ("stand", -0.05, 9.9, -35, "man"), ("stride", 0.75, 8.6, 172, "varun"), ("haul", 1.75, 11.6, 8, None), ("walk", -1.9, 13.2, 178, None), ("haul", 0.9, 15.4, 175, None),
            ("stride", -0.6, 16.5, 5, "woman"), ("walk", 2.0, 18.0, 180, None), ("talk", -2.4, 18.6, 80, None), ("stand", -1.6, 19.2, -60, "woman"), ("stride", 0.3, 21, 176, "man"), ("walk", -0.9, 23.5, 3, None), ("crouch", 2.5, 14.2, -70, None),
            ("haul", 1.2, 26, 0, None), ("walk", -0.3, 28, 178, None), ("stride", 1.6, 31, 183, None), ("talk", -1.7, 32, 90, None), ("walk", 0.4, 35, 2, None), ("stand", -0.8, 38, 40, None), ("walk", 1.0, 41, 180, None), ("haul", -1.2, 44, 5, None), ("walk", 0.2, 49, 180, None)]
    for pose, x, y, yaw, only in walk:
        some(pose, x, y, on(x, y), yaw + r.uniform(-8, 8), only)
    mats["sand"] = mats["rough"]
    o = mk.build("ties", mats, town)
    log("street", len(lib), "different homes,", len(o.data.vertices), "points in the ties")
    keys = list(lib)
    for _ in range(int(arg("--far", 420))):
        y, sd = r.uniform(24, 230), r.choice([-1, 1])
        off = r.uniform(17, 85) if y < 66 else r.uniform(3, 90)
        x = edge(sd, min(y, 60)) + sd * off
        z = float(deck(x, y)) + 1.0 + (r.uniform(0, 4) if POOR else r.uniform(0, 5) + 0.05 * y * r.random())
        home(*keys[r.integers(len(keys))], (x, y, z), (90 if sd < 0 else -90) + r.uniform(-60, 60), r.uniform(0.9, 1.25))
    for _ in range(60):
        y = r.uniform(50, 120)
        some(r.choice(["walk", "stride", "stand", "talk"]), r.uniform(-3, 3) + edge(-1, min(y, 60)) + 4, y, float(deck(0, y)) + 0.05, r.uniform(0, 360))
    if not POOR:       # her court: ring over ring, polished like a mirror, three times the size of anyone else's
        c = np.array([-34.0, 215.0, float(deck(-20, 215))])
        for ringn, (R_, n, z, s, kinds) in enumerate(((52, 17, 4, 2.6, ("court_lapped", "court_beetle", "court_fan")), (38, 13, 17, 3.0, ("court_fan", "court_bud")), (24, 9, 31, 3.3, ("court_tower", "court_fan")), (10, 4, 44, 4.0, ("court_tower", "court_bud")), (0, 1, 52, 6.0, ("court_tower",)))):
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * (ringn % 2)) / n
                k = kinds[i % len(kinds)]
                home(k, 60 + i % 3, tuple(c + [R_ * math.cos(a), R_ * math.sin(a), z]), math.degrees(a) + 90, s * r.uniform(0.85, 1.15))
        m2 = M.Maker(2)
        for R_, z in ((60, 4), (46, 17), (31, 31), (17, 44), (8, 52)):
            with m2.at(M.move(*c)):
                m2.lathe("shell", [(0.001, z), (R_, z), (R_ * 1.02, z + 1.6), (R_ * 1.05, z + 1.4), (R_ * 1.0, z - 2.5), (R_ * 0.8, z - 9), (R_ * 0.72, z - 15)], (0.80, 0.76, 0.69), 90)
        m2.build("court", mats, town)
    q = np.array([[(-9000, -400, -160), (9000, -400, -160)], [(-9000, 16000, -160), (9000, 16000, -160)]], float)     # the desert it rides over
    m3 = M.Maker(1)
    m3.grid("rough", q, (0.62, 0.42, 0.27))
    m3.build("desert", mats, town)
    log("court and beyond")
    MD.light()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "water_shot_above.blend"), compress=False)
    log("saved")


def finish():
    from PIL import Image
    w, h = (int(x) for x in arg("--size", "1358x568").split("x"))
    rgb, raw = WS.read(os.path.join(OUT, "ws_above_light.exr")), WS.read(os.path.join(OUT, "ws_above_place.exr"))
    cam = WS.CAM + [0, 0, WS.EYE["above"]]
    d, X, Y = WS.view_rays("above", w, h)
    empty = raw.sum(-1) < 100
    pos = raw - 20000
    dist = np.where(empty, 60000.0, np.linalg.norm(pos - cam, axis=-1))
    L_ = MD.LOOK
    img = np.where(empty[..., None], MD.sky_colour(d) * [0.66, 0.74, 0.84], rgb * float(arg("--key", 0.92)))
    zt = np.where(empty, 60000 * np.maximum(d[..., 2], 0) + cam[2], np.maximum(pos[..., 2], 0))
    S = 60.0                                                    # street dust: thick at the ankles, thin over the roofs
    dz = np.where(np.abs(zt - cam[2]) < 1, 1, zt - cam[2])
    mean = np.where(np.abs(zt - cam[2]) < 1, 1, S * (1 - np.exp(-np.maximum(zt - cam[2], -20) / S)) / dz)
    tau = np.minimum(dist / float(arg("--air", 800 if not POOR else 260)) * mean, 5)
    g = np.clip(d @ SUN, 0, 1)[..., None]
    air = np.array(L_["air"]) + np.array(L_["glow"]) * (0.10 * g + 0.45 * g ** 4)
    if POOR:
        air = air * [0.92, 0.80, 0.66]
    f = (1 - np.exp(-tau))[..., None]
    f = np.where(empty[..., None], f * 0.55, f)
    if PEOPLE:                        # the background is out of focus, so its air is too
        far = np.clip((dist - 5.0) / 3.0, 0, 1)[..., None]
        f = f * (1 - far) + O.blur(np.repeat(f, 3, -1), max(2, w // 130))[..., :1] * far
    img = img * (1 - f) + air * f
    img = O.bloom(img, 0.09, 1.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    img = img * (1 - 0.5 * ((xx / w - 0.5) ** 2 + ((yy / h - 0.5) * h / w) ** 2)[..., None])
    out = O.agx(img, float(arg("--contrast", 1.7)), float(arg("--sat", L_["sat"])), float(arg("--gain", L_["gain"])))
    out = np.clip(out + np.random.default_rng(1).normal(0, 0.005, (h, w, 1)), 0, 1)
    p = os.path.join(OUT, arg("--out", "people.png" if PEOPLE else "lane.png"))
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(p)
    log("finished", p)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"build": build, "render": lambda: WS.render("above"), "finish": finish}[sys.argv[1]]()

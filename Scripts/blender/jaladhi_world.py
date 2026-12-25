"""Jaladhi, built past the blockout: the carved stone kings, the salvage town on them, the harbour, the drowned city and the sea.

Every position comes from jaladhi_constants.py (the approved layout). The parts come from the kits:
king_kit (the kings and their hands), town_parts, boats_*, uw_modern, and jaladhi_look for stone, water, air and sky.

    python3 Scripts/blender/jaladhi_world.py                 # build, save the .blend, render every view
    python3 Scripts/blender/jaladhi_world.py --only aerial   # one view
    python3 Scripts/blender/jaladhi_world.py --fast          # small and quick
    python3 Scripts/blender/jaladhi_world.py --reuse         # render from the saved .blend without rebuilding

Output goes to Renders/blender/world/jaladhi/ (not in Git).
"""
import math
import os
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "kits"))
import fh_common as fh  # noqa: E402
import jaladhi_constants as J  # noqa: E402
import jaladhi_look as L  # noqa: E402

OUT = os.path.join(fh.OUT, "world", "jaladhi")
BLEND = os.path.join(OUT, "jaladhi_world.blend")
arg = lambda f, d=None: sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d  # noqa: E731
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:5.1f}s]", *a, flush=True)


# ---------------------------------------------------------------------------- the views, and the light in each
SUN = dict(elevation=17, azimuth=122)
VIEWS = {  # name: camera, look at, lens, air length, exposure
    "aerial": dict(cam=(26, -398, 172), look=(-6, -26, 22), lens=28, air=9000, exp=0.4, sunlight=8.6),
    "harbour": dict(cam=(190, -105, 2.3), look=(122, 0, 41), lens=22, air=1300, clouds=0.75, seed=5.0, exp=0.35),
    "hands": dict(cam=(-3, -258, 84), look=(-5, -112, 2), lens=33, air=6000, exp=0.35),
    "launch": dict(cam=(-150, -122, 3), look=(-192, 15, 63), lens=20, clouds=0.75, seed=9.0, air=1500, exp=0.35),
    "neela": dict(cam=(249.5, -21.5, 1.9), look=(238.5, -7.0, 4.6), lens=23, air=1500, exp=0.35),
    "street": dict(cam=(-38.6, -105.4, -11.9), look=(-14, -106.6, -14.4), lens=19, air=1e7, exp=0.75, under=True, sun=dict(elevation=58, azimuth=104), sunlight=13.0),
    "face": dict(cam=(62, -92, 58), look=(4, -8, 62), lens=42, air=1500, exp=0.35),
}


def view_setup(name):
    v = VIEWS[name]
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam_" + name) or fh.camera("cam_" + name, v["cam"], v["look"], v["lens"])
    cam.data.clip_start = 0.05
    sc.camera = cam
    s = dict(SUN, **v.get("sun", {}))
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("sun")]:
        bpy.data.objects.remove(o)
    for w in list(bpy.data.worlds):
        bpy.data.worlds.remove(w)
    L.golden_sky(s["elevation"], s["azimuth"], sun=v.get("sunlight", 6.4), clouds=v.get("clouds", 0.55), seed=v.get("seed", 2.0))
    a, e = math.radians(s["azimuth"]), math.radians(s["elevation"])
    L.set_air(v["air"], v.get("air_light", 0.8), (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)), v.get("under", False))
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = v["exp"]


def render(name, w, h, samples, path):
    sc = bpy.context.scene
    view_setup(name)
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising = "CPU", samples, True
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.03
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 6, 2, 2, 4, 64
    c.sample_clamp_indirect = 4.0
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.use_persistent_data = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log("rendered", name)


# ---------------------------------------------------------------------------- the sea
def sea(solids):
    """A fine sheet round the town, coarse beyond it to the horizon. Where stone or hulls stand near, 'shore' says foam."""
    trees = []
    for o in solids:
        me = o.data
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        M = np.array(o.matrix_world)
        v = v @ M[:3, :3].T + M[:3, 3]
        near = v[np.abs(v[:, 2]) < 1.3]
        trees.append(near[::3] if len(near) > 60000 else near)
    pts = np.concatenate(trees)
    from mathutils.kdtree import KDTree
    # grid the shore points so the tree stays small
    key = np.unique(np.round(pts[:, :2] / 0.7).astype(int), axis=0) * 0.7
    kd = KDTree(len(key))
    for i, p in enumerate(key):
        kd.insert((p[0], p[1], 0), i)
    kd.balance()
    step = 1.25
    xs, ys = np.arange(-330, 331, step), np.arange(-300, 121, step)
    ex = [-14000, -5000, -2000, -900, -500]
    X = np.concatenate([ex, xs, [500, 900, 2000, 5000, 14000]])
    Y = np.concatenate([[-14000, -5000, -2000, -900, -450], ys, [250, 500, 1000, 2500, 6000, 14000]])
    gx, gy = np.meshgrid(X, Y)
    v = np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], -1)
    n = np.arange(gx.size).reshape(gx.shape)
    f = np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, 1:], n[1:, :-1]], -1).reshape(-1, 4)
    shore = np.zeros(len(v), np.float32)
    inside = (np.abs(v[:, 0]) < 331) & (v[:, 1] > -301) & (v[:, 1] < 121)
    for i in np.nonzero(inside)[0]:
        d = kd.find((v[i, 0], v[i, 1], 0))[2]
        shore[i] = max(0.0, 1 - d / 5.0)
    import king_kit as K
    ob = K.mesh_object("sea", v, f, L.sea(), fh.collection("sea"))
    ob.data.attributes.new("shore", "FLOAT", "POINT").data.foreach_set("value", shore)
    return ob


# ---------------------------------------------------------------------------- the drowned city, as it shows through the water
def city_material():
    m = bpy.data.materials.new("JAL_DrownedCity")
    m.use_nodes = True
    n = L.N(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    geo = n("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    nz = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Normal"]}).outputs["Z"]
    base = n("ShaderNodeVertexColor", layer_name="Col").outputs["Color"]
    col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(pos, 0.35, 8, 0.65), (0.42, 0.0), (0.60, 1.0)), n.ramp(nz, (0.2, 0.25), (0.8, 0.9))), base, (0.075, 0.115, 0.040))
    col = n.mix(n.ramp(n.noise(pos, 0.12, 5), (0.52, 0.0), (0.66, 0.85)), col, (0.44, 0.40, 0.27))  # drifts of pale sand
    co = n.noise(pos, 0.8, 5, 0.6)
    col = n.mix(n.math("MULTIPLY", n.ramp(co, (0.62, 0.0), (0.66, 0.9)), n.ramp(nz, (0.3, 0.0), (0.7, 1.0))), col, n.mix(n.ramp(n.noise(pos, 0.06, 2), (0.45, 0.0), (0.55, 1.0)), (0.42, 0.10, 0.10), (0.46, 0.24, 0.10)))
    m.node_tree.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Emission Color"].default_value = (0.35, 0.80, 0.66, 1)
    z = n("ShaderNodeSeparateXYZ", {0: pos}).outputs["Z"]
    sh = n.ramp(n.math("DIVIDE", z, -30.0), (0.0, 1.0), (0.5, 0.6), (1.0, 0.0))
    m.node_tree.links.new(n.math("MULTIPLY", n.math("MULTIPLY", L.caustics(n, pos), sh), n.math("MULTIPLY", n.math("MAXIMUM", nz, 0.1), 0.13)), b.inputs["Emission Strength"])
    bp = n("ShaderNodeBump", {"Height": n.noise(pos, 1.3, 7, 0.65), "Strength": 0.8, "Distance": 0.6})
    m.node_tree.links.new(bp.outputs[0], b.inputs["Normal"])
    return L.submerge(m)


class Boxes:
    """Many boxes in one mesh, each with its own colour."""

    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def add(self, c, s, col, yaw=0.0, tilt=(0.0, 0.0)):
        h = np.array(s) / 2
        p = np.array([[x, y, z] for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * h
        R = np.array(Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(tilt[0], 3, "X") @ Matrix.Rotation(tilt[1], 3, "Y"))
        n = 8 * len(self.v)
        self.v.append(p @ R.T + c)
        self.f.append(np.array([[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]) + n)
        self.c.append(np.repeat([[*col, 1.0]], 8, 0))

    def build(self, name, mat, coll):
        import king_kit as K
        ob = K.mesh_object(name, np.concatenate(self.v), np.concatenate(self.f), mat, coll, smooth=False)
        a = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate(self.c).astype(np.float32).ravel())
        return ob


def drowned_city():
    """Streets 14 m down, roofs 4 to 11 m down, broken open: parapets, roof plant, stair heads, ribs of fallen floors, rubble."""
    import king_kit as K
    rng = np.random.default_rng(11)
    coll = fh.collection("drowned_city")
    m = city_material()
    # the ground: silted streets, sinking away round the kings where the old ruins fall into the dark
    X, Y = np.meshgrid(np.arange(-700, 701, 5.0), np.arange(-640, 520, 5.0))
    P = np.stack([X.ravel(), Y.ravel()], -1)
    d = np.min([np.hypot(P[:, 0] - x, P[:, 1] - y + 6) for x, y in J.KINGS.values()], 0)
    z = J.CITY_Z + 1.2 * K.fbm(np.column_stack([P / 23, 0 * P[:, 0]]), 4, 3)
    z -= 46 * K.smoothstep(66, 40, d)
    st = K.smoothstep(24, 17, np.abs(P[:, 1] - J.RACE_STREET[1])) * K.smoothstep(75, 60, np.abs(P[:, 0] + 14))
    z = z * (1 - st) + st * (J.CITY_Z - 0.3)
    av = (np.abs(P[:, 1] - J.RACE_STREET[1]) < 21) & (P[:, 0] > -88) & (P[:, 0] < 50)  # the avenue's cutting, dressed by jaladhi_street
    z[av] = J.AVENUE_Z - 1.0
    n = np.arange(X.size).reshape(X.shape)
    g = K.mesh_object("city_ground", np.column_stack([P, z]), np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, 1:], n[1:, :-1]], -1).reshape(-1, 4), m, coll)
    a = g.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.tile(np.array([0.13, 0.15, 0.12, 1], np.float32), len(P)))
    deep = K.mesh_object("deep_floor", [[-15000, -15000, -46], [15000, -15000, -46], [15000, 15000, -46], [-15000, 15000, -46]], [[0, 1, 2, 3]], m, coll)
    deep.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", [0.1, 0.1, 0.1, 1] * 4)
    b = Boxes()
    grey = lambda k: (0.15 * k, 0.165 * k, 0.15 * k)  # noqa: E731
    block, street = 40, 9
    yaw0 = math.radians(8)
    R = np.array([[math.cos(yaw0), -math.sin(yaw0)], [math.sin(yaw0), math.cos(yaw0)]])
    for i in range(-16, 17):
        for j in range(-14, 12):
            for (ox, oy) in ((-10, -10), (11, -9), (-9, 11), (10, 10)):
                c = R @ np.array([i * (block + street) + ox + rng.uniform(-2, 2), j * (block + street) + oy + rng.uniform(-2, 2)])
                if np.min([np.hypot(c[0] - x, c[1] - y + 6) for x, y in J.KINGS.values()]) < 70 or rng.random() < 0.08:
                    continue
                if abs(c[1] - J.RACE_STREET[1]) < 42 and -96 < c[0] < 60:
                    continue
                w, dp = rng.uniform(13, 21), rng.uniform(13, 21)
                far = np.hypot(c[0], c[1] + 60)
                if far > 620:
                    continue
                top = -11.5 + 7.0 * rng.random() ** 2.2 - 7 * K.smoothstep(380, 600, far)
                if top < J.CITY_Z + 1:
                    continue
                k = rng.uniform(0.7, 1.25)
                H = top - J.CITY_Z + 3
                yaw, tilt = yaw0 + rng.normal(0, 0.03), (rng.normal(0, 0.03), rng.normal(0, 0.03))
                q = lambda x, y, zz: np.array([c[0] + x * math.cos(yaw) - y * math.sin(yaw), c[1] + x * math.sin(yaw) + y * math.cos(yaw), zz])  # noqa: E731
                if rng.random() < 0.88:  # an open wreck: walls, columns and torn floors
                    for sx, sy, lx, ly in ((0, -1, w, 0.6), (0, 1, w, 0.6), (-1, 0, 0.6, dp), (1, 0, 0.6, dp)):
                        nseg = 4
                        for s in range(nseg):
                            hh = H * rng.uniform(0.35, 1.0)
                            off = (s + 0.5) / nseg - 0.5
                            b.add(q(sx * w / 2 + (off * w if lx > 1 else 0), sy * dp / 2 + (off * dp if ly > 1 else 0), J.CITY_Z - 3 + hh / 2),
                                  (lx / nseg + 0.05 if lx > 1 else 0.6, ly / nseg + 0.05 if ly > 1 else 0.6, hh), grey(k * rng.uniform(0.8, 1.1)), yaw)
                    for gx in np.linspace(-0.33, 0.33, 3):
                        for gy in np.linspace(-0.33, 0.33, 3):
                            if rng.random() < 0.8:
                                hh = H * rng.uniform(0.5, 1.02)
                                b.add(q(gx * w, gy * dp, J.CITY_Z - 3 + hh / 2), (0.8, 0.8, hh), grey(k), yaw)
                    for _ in range(3):
                        b.add(q(rng.uniform(-0.25, 0.25) * w, rng.uniform(-0.25, 0.25) * dp, J.CITY_Z + rng.uniform(1, H - 3)),
                              (rng.uniform(4, w * 0.6), rng.uniform(4, dp * 0.6), 0.35), grey(k * 1.1), yaw + rng.normal(0, 0.1), (rng.normal(0, 0.16), rng.normal(0, 0.16)))
                else:  # a whole roof with its parapet, plant and stair head
                    b.add(q(0, 0, J.CITY_Z - 3 + H / 2), (w, dp, H), grey(k), yaw, tilt)
                    for sx, sy, lx, ly in ((0, -1, w, 0.5), (0, 1, w, 0.5), (-1, 0, 0.5, dp), (1, 0, 0.5, dp)):
                        b.add(q(sx * (w / 2 - 0.25), sy * (dp / 2 - 0.25), top + 0.45), (lx, ly, 1.1), grey(k * 1.15), yaw, tilt)
                    for _ in range(rng.integers(2, 6)):
                        s = rng.uniform(1.2, 4.0)
                        b.add(q(rng.uniform(-0.33, 0.33) * w, rng.uniform(-0.33, 0.33) * dp, top + s * 0.25), (s, s * rng.uniform(0.6, 1.4), s * 0.5 + 0.6), grey(k * rng.uniform(0.6, 1.3)), yaw)
                    for r in np.linspace(-0.4, 0.4, rng.integers(3, 7)):
                        b.add(q(r * w, 0, top + 0.12), (0.18, dp * 0.9, 0.22), grey(k * 0.7), yaw, tilt)
                for _ in range(4):
                    s = rng.uniform(0.8, 3.0)
                    b.add(q(rng.uniform(-0.8, 0.8) * w, rng.uniform(-0.8, 0.8) * dp, J.CITY_Z + 0.2), (s, s * 0.8, s * 0.6), grey(k), rng.uniform(0, 3), (rng.normal(0, 0.4), rng.normal(0, 0.4)))
    b.build("city_blocks", m, coll)


def build():
    fh.reset_scene()
    import king_kit as K
    ck = fh.collection("kings")
    st = L.stone(tone=0.74)
    kings, info = K.build(ck, st)
    log("kings", sum(len(o.data.polygons) for o in kings))
    drowned_city()
    log("drowned city")
    solids = [o for o in kings if o.name.endswith(("body", "palm", "market"))]
    if "--street" in sys.argv:  # only the drowned street, for quick looks
        import jaladhi_street as S
        import jaladhi_town as T
        S.build(T.keep, T.put, log)
    elif "--bare" not in sys.argv:
        import jaladhi_town as T
        solids += T.build(kings, info, log)
    sea(solids)
    log("sea")
    for m in bpy.data.materials:
        if m.node_tree and not m.name.startswith(("JAL_Sea", "JAL_SunShafts", "JAL_Smoke")):
            L.submerge(m)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fast = "--fast" in sys.argv
    w, h, s = (768, 432, 24) if fast else (1920, 1080, 96)
    if arg("--size"):
        w, h = (int(x) for x in arg("--size").split("x"))
    s = int(arg("--samples", s))
    if "--reuse" in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    else:
        build()
        if "--nosave" not in sys.argv:
            bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=False)
            log("saved")
    only = arg("--only")
    for name in VIEWS:
        if "--norender" not in sys.argv and (only is None or name in only.split(",")):
            render(name, w, h, s, os.path.join(OUT, f"jaladhi_{name}{'_fast' if fast else ''}.png"))

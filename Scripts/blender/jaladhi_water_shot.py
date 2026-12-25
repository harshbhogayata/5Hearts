"""The water shot: one frame of the bigger Jaladhi, half above and half under the sea, taken as far as this can go.

Target: Docs/references/earlier-studies/Study-025-Drowned-Street-Split-Level.jpg.

A lens at the waterline sees two worlds, so this renders two: the harbour from just above the water and the drowned city from just
below, then joins them along the wave that touches the glass. Air and water are put in afterwards from each pixel's real position, so
the depth, the colour loss and the light shafts are volumes, not painted sheets (kits/ocean.py).

    python3 Scripts/blender/jaladhi_water_shot.py above build     # make and save the harbour half
    python3 Scripts/blender/jaladhi_water_shot.py under build     # make and save the drowned half
    python3 Scripts/blender/jaladhi_water_shot.py above render [--size 1939x811] [--samples 64] [--gpu]
    python3 Scripts/blender/jaladhi_water_shot.py under render
    python3 Scripts/blender/jaladhi_water_shot.py join            # air, water, light, waterline, film curve

Output: Renders/blender/world/jaladhi/water_shot*.png (not in Git).
"""
import math
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import ocean as O  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "Renders", "blender", "world", "jaladhi")
arg = lambda f, d=None: sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d  # noqa: E731
T0 = time.time()
CAM = np.array([5.0, -500.0, 0.0])
TURN = 5.0                                  # degrees east of north
HFOV = 86.0
SUN = dict(elevation=10.5, azimuth=12.0)    # just risen, in the gap between the middle king and his raised hand
EYE = dict(above=0.36, under=-0.16)
HORIZON = dict(above=0.520, under=0.452)    # where the horizon sits, as a share of the height from the bottom
LINE = 0.474                                # where the wave touches the glass, on average


def log(*a):
    print(f"[{time.time() - T0:5.1f}s]", *a, flush=True)


def sun_dir(under=False, shafts=False):
    """Toward the sun. Below, the net of light falls from behind the shoulder, on what faces the lens; the shafts in the water stand
    toward the real sun, where they glow."""
    az, el = (SUN["azimuth"], 40.0) if shafts else (169.0, 48.0) if under else (SUN["azimuth"], SUN["elevation"])
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])


def textures():
    """The net of light, traced once and kept."""
    p = os.path.join(OUT, "caustic.npy")
    if not os.path.exists(p):
        os.makedirs(OUT, exist_ok=True)
        c = O.Sea().caustic(6.0, O.refracted(sun_dir(under=True)) * [1.333, 1.333, 1])
        np.save(p, c)
    return np.load(p), 11.0


def camera(half, w, h):
    import bpy
    import fh_common as fh
    a = math.radians(TURN)
    loc = CAM + [0, 0, EYE[half]]
    c = fh.camera("split_" + half, loc, loc + [math.sin(a) * 100, math.cos(a) * 100, 0], 20)
    c.data.sensor_fit = "HORIZONTAL"
    c.data.angle = math.radians(HFOV)
    c.data.shift_y = (0.5 - HORIZON[half]) * h / w
    c.data.clip_start, c.data.clip_end = 0.05, 60000
    bpy.context.scene.camera = c
    return c


def render(half, load=True):
    """The lit picture and each pixel's place in the world, both as raw light."""
    import bpy
    w, h = (int(x) for x in arg("--size", "1939x811").split("x"))
    if load:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"water_shot_{half}.blend"))
    sc = bpy.context.scene
    camera(half, w, h)
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising = "CPU", int(arg("--samples", 64)), True
    if "--gpu" in sys.argv:  # any card Blender can see (not tried yet: there is none on the machine this was made on)
        q = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                q.compute_device_type = kind
            except TypeError:
                continue
            q.get_devices()
            if any(x.type == kind for x in q.devices):
                c.device = "GPU"
                for x in q.devices:
                    x.use = x.type == kind
                break
    c.use_adaptive_sampling, c.adaptive_threshold = True, float(arg("--noise", 0.02))
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 5, 3, 2, 3, 24
    c.sample_clamp_indirect = 3.0
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    s = sc.render.image_settings
    s.file_format, s.color_mode, s.color_depth = "OPEN_EXR", "RGB", "32"
    sc.render.filepath = os.path.join(OUT, f"ws_{half}_light.exr")
    if "--places" not in sys.argv:
        bpy.ops.render.render(write_still=True)
        log(half, "light")
        if "--light" in sys.argv:                 # a very full scene: do the second pass (--places) in a run of its own, it needs the memory
            return
    sc.camera.data.dof.use_dof = False
    m = bpy.data.materials.new("PLACE")
    m.cycles.emission_sampling = "NONE"        # a reading, not a lamp: else every home in the city is weighed up as a light
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    g, e, o = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    off = t.nodes.new("ShaderNodeVectorMath")
    off.inputs[1].default_value = (20000, 20000, 20000)
    t.links.new(g.outputs["Position"], off.inputs[0])
    t.links.new(off.outputs[0], e.inputs["Color"])
    t.links.new(e.outputs[0], o.inputs[0])
    sc.view_layers[0].material_override = m
    for ob in bpy.data.objects:
        if ob.data and any(ob.name.startswith(k) for k in ("smoke", "gobo", "bubbles", "st_shop0_b")):
            ob.hide_render = True
    c.samples, c.use_denoising, c.use_adaptive_sampling, c.pixel_filter_type = 1, False, False, "BOX"
    sc.render.filter_size = 0.01
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0
    for li in sc.world.node_tree.links[:]:
        if li.to_node.type == "BACKGROUND":
            sc.world.node_tree.links.remove(li)
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    sc.render.filepath = os.path.join(OUT, f"ws_{half}_place.exr")
    bpy.ops.render.render(write_still=True)
    log(half, "places")


def read(path):
    import bpy
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, im.channels)[::-1, :, :3].copy()


def view_rays(half, w, h):
    a = math.radians(TURN)
    f, r = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0])
    x = (np.arange(w) + 0.5) / w * 2 - 1
    y = (1 - (np.arange(h) + 0.5) / h - HORIZON[half]) * 2 * h / w
    t = math.tan(math.radians(HFOV / 2))
    X, Y = np.meshgrid(x * t, y * t)
    d = f + X[..., None] * r + Y[..., None] * np.array([0, 0, 1.0])
    return d / np.linalg.norm(d, axis=-1, keepdims=True), X, Y


# ---------------------------------------------------------------------------- the half above
def sea_mesh(sea, half, stones):
    """Water that is real geometry: rings of points round the camera, fine near it and coarse at the horizon, moved by the waves."""
    import bpy
    import king_kit as K
    from mathutils.kdtree import KDTree
    r = np.concatenate([np.geomspace(0.35, 40, 620), np.geomspace(40.5, 1500, 420), np.geomspace(1600, 40000, 30)])
    th = np.radians(TURN) + np.radians(np.linspace(-58, 58, 900))
    R, A = np.meshgrid(r, th, indexing="ij")
    x, y = CAM[0] + R * np.sin(A), CAM[1] + R * np.cos(A)
    cell = np.maximum(np.gradient(r)[:, None] * 2.2, R * math.radians(116) / 900 * 2.2)
    z, dx, dy = sea.at(x, y, cell)
    if half == "above":  # keep the wave right at the glass below the lens
        z = z - np.maximum(0, z - (EYE["above"] - 0.07)) * np.clip(1.5 - R / 5, 0, 1)
    else:
        z = z - np.minimum(0, z - (EYE["under"] + 0.07)) * np.clip(1.5 - R / 5, 0, 1)
    v = np.stack([x + dx, y + dy, z], -1)
    n = np.arange(R.size).reshape(R.shape)
    f = np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, 1:], n[1:, :-1]], -1).reshape(-1, 4)
    ob = K.mesh_object("sea", v.reshape(-1, 3), f[:, ::-1])
    shore = np.zeros(R.size, np.float32)
    if len(stones):
        key = np.unique(np.round(stones / 0.8).astype(int), axis=0) * 0.8
        kd = KDTree(len(key))
        for i, p in enumerate(key):
            kd.insert((p[0], p[1], 0), i)
        kd.balance()
        q = v.reshape(-1, 3)
        lo, hi = key.min(0) - 9, key.max(0) + 9
        for i in np.nonzero((q[:, 0] > lo[0]) & (q[:, 0] < hi[0]) & (q[:, 1] > lo[1]) & (q[:, 1] < hi[1]))[0]:
            shore[i] = max(0.0, 1 - kd.find((q[i, 0], q[i, 1], 0))[2] / 7.0)
    ob.data.attributes.new("shore", "FLOAT", "POINT").data.foreach_set("value", shore)
    crest = (z / 0.25).astype(np.float32).ravel()
    ob.data.attributes.new("crest", "FLOAT", "POINT").data.foreach_set("value", crest)
    del bpy
    return ob


def ripple_image(sea):
    """The finest waves as a picture, for the shader to bend light with where the mesh is too coarse."""
    import bpy
    q = sea.p[2]
    n = q["h"].shape[0]
    im = bpy.data.images.new("ripples", n, n, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    h = (q["h"] / (6 * q["h"].std()) + 0.5).T
    im.pixels.foreach_set(np.stack([h, h, h, np.ones_like(h)], -1).astype(np.float32).ravel())
    im.pack()
    return im


def sea_top(sea):
    """The surface from above: sky by angle, a deep clear body under it, light coming through the crests, foam at stone."""
    import bpy
    import jaladhi_look as L
    m = bpy.data.materials.new("JAL_SeaTop")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = L.N(t)
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    cd = n("ShaderNodeCameraData").outputs["View Distance"]
    im = ripple_image(sea)
    hs = 0.0
    for size, k, rot in ((4.1, 1.0, 0.0), (23.0, 3.2, 1.1), (97.0, 9.0, 2.3)):  # the same ripples again at larger sizes for the far water
        mp = n("ShaderNodeMapping", {"Vector": pos, "Rotation": (0, 0, rot), "Scale": (1 / size,) * 3})
        tx = n("ShaderNodeTexImage", {"Vector": mp.outputs[0]}, image=im, interpolation="Cubic")
        fade = n.math("MINIMUM", 1.0, n.math("DIVIDE", size * 9, cd))
        hs = n.math("ADD", hs, n.math("MULTIPLY", n.math("MULTIPLY", tx.outputs["Color"], 0.036 * k), fade))
    bp = n("ShaderNodeBump", {"Height": hs, "Strength": 1.0, "Distance": 1.0}).outputs[0]
    fr = n("ShaderNodeFresnel", {"IOR": 1.333, "Normal": bp}).outputs[0]
    gl = n("ShaderNodeBsdfGlossy", {"Roughness": n.ramp(n.math("DIVIDE", cd, 900.0), (0.0, 0.03), (1.0, 0.20)), "Normal": bp})
    crest = n("ShaderNodeAttribute", attribute_name="crest").outputs["Fac"]
    body = n.mix(n.ramp(crest, (0.0, 0.0), (0.7, 1.0)), (0.006, 0.075, 0.085), (0.020, 0.260, 0.220))
    dif = n("ShaderNodeBsdfDiffuse", {"Color": body, "Normal": bp})
    gw = n("ShaderNodeEmission", {"Color": body, "Strength": 0.60})
    bd = n("ShaderNodeAddShader", {0: dif.outputs[0], 1: gw.outputs[0]})
    w = n("ShaderNodeMixShader", {0: fr, 1: bd.outputs[0], 2: gl.outputs[0]})
    shore = n("ShaderNodeAttribute", attribute_name="shore").outputs["Fac"]
    fn = n.math("ADD", n.math("MULTIPLY", n.noise(pos, 0.7, 9, 0.72, 0.6), 0.6), n.math("MULTIPLY", n.noise(pos, 0.10, 3), 0.4))
    fo = n.ramp(n.math("ADD", n.math("MULTIPLY", shore, 0.62), n.math("SUBTRACT", fn, 0.52)), (0.40, 0.0), (0.58, 0.9))
    foam = n("ShaderNodeBsdfDiffuse", {"Color": (0.80, 0.84, 0.82, 1)})
    x = n("ShaderNodeMixShader", {0: fo, 1: w.outputs[0], 2: foam.outputs[0]})
    t.links.new(x.outputs[0], n("ShaderNodeOutputMaterial").inputs[0])
    return m


def clean_materials():
    """Air and water go in afterwards, so take the old depth fade out of every material."""
    import bpy
    for m in bpy.data.materials:
        t = m.node_tree
        if not t:
            continue
        for g in [x for x in t.nodes if x.type == "GROUP" and x.node_tree and x.node_tree.name == "FH_Depth"]:
            a, outs = g.inputs[0].links[0].from_socket, [li.to_socket for li in g.outputs[0].links]
            for o in outs:
                t.links.new(a, o)
            t.nodes.remove(g)


def build_above():
    import bpy
    import fh_common as fh
    import jaladhi_big as B
    import jaladhi_city as C
    import jaladhi_look as L
    import jaladhi_town as T
    import king_hands as KH
    fh.reset_scene()
    st = L.sea_stone(tone=1.2)
    obs, info = KH.build(fh.collection("kings"), st)
    log("kings")
    C.library(log)
    stone = C.Stone(obs)
    town = C.Town(stone)
    for k, n in (("king2_middle", (1500, 1300)), ("king3_west", (800, 700)), ("king1_east", (700, 600))):
        log(k, C.climb(town, k, info[k], n), town.n)
    C.shore(town, [(-120, -95, 62), (110, -95, 60), (0, -120, 55), (-215, -20, 60), (215, -20, 60), (-300, -10, 80), (300, 0, 80), (0, -120, 90)], 1100)
    r = random.Random(5)
    C.market(stone, r)
    C.life(town, 1700, 1500, 70)
    for a, b, sag, s in (((-128, 6, 78), (-232, 92, 76), 9, 1), ((128, 6, 78), (232, 92, 76), 9, 2), ((-120, -30, 60), (-250, 70, 52), 11, 3), ((120, -30, 60), (250, 70, 50), 11, 4),
                         ((-45, -40, 128), (-118, -6, 80), 6, 5), ((45, -40, 128), (118, -6, 80), 6, 6)):
        C.bridge(a, b, sag, seed=s)
    # the plank bridge from the Palm's thumb to the market
    from town_mesh import MB
    import town_parts as P
    a, b = np.array([B.PALM_THUMB[0] + 4, B.PALM_THUMB[1], 3.2]), np.array([B.MARKET_WRIST[0] - 24, B.MARKET_WRIST[1] - 12, 4.2])
    mb = MB()
    ln = float(np.linalg.norm((b - a)[:2]))
    P.plank_bridge(mb, random.Random(2), ln, w=2.2, bottom=16.0)
    o = mb.build("plank_bridge", T.coll("market"))
    o.location, o.rotation_euler = a, (0, 0, math.atan2(b[1] - a[1], b[0] - a[0]))
    for _ in range(40):
        T.folk(r, a + (b - a) * r.random() + [0, r.uniform(-0.7, 0.7), 0.05], r.choice([0, math.pi]) + math.pi / 2, ("walk", "carry", "talk"))
    boats(r, stone)
    C.age()
    clean_materials()
    sea = O.Sea()
    near = stone.v[(np.abs(stone.v[:, 2]) < 2.2)][:, :2]
    ob = sea_mesh(sea, "above", near)
    ob.data.materials.append(sea_top(sea))
    log("sea")
    sky()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "water_shot_above.blend"), compress=False)
    log("saved", len(bpy.data.objects), "objects,", town.n, "homes")


def fleet():
    """The harbour's boats, once each."""
    import bpy
    import boats_ships as BS
    import boats_working as BW
    out = {}
    for nm, fn in (("fishing", BW.town_fishing_boat), ("rowboat", BW.town_rowboat), ("skiff", BW.gopal_skiff), ("revati", BW.revati_boat), ("winch", BW.winch_boat), ("black", BS.black_ship), ("white", BS.white_ship)):
        c = fn()[0]
        if c.name in [q.name for q in bpy.context.scene.collection.children]:
            bpy.context.scene.collection.children.unlink(c)
        out[nm] = c
    return out


def boat(f, nm, x, y, yaw, z=0.0, s=1.0, roll=0.0):
    import bpy
    import jaladhi_town as T
    o = bpy.data.objects.new("boat_" + nm, None)
    o.instance_type, o.instance_collection = "COLLECTION", f[nm]
    o.location, o.rotation_euler, o.scale = (x, y, z), (roll, 0.02, yaw), (s, s, s)
    T.coll("boats").objects.link(o)
    return o


HERO = dict(x=-1.3, y=-485.0, yaw=math.radians(196))


def hero(coll):
    """The skiff at the left of the frame, bow toward us, empty: Neela is in the water."""
    import bpy
    import hero_boat as HB
    e = bpy.data.objects.new("hero", None)
    coll.objects.link(e)
    e.location, e.rotation_euler = (HERO["x"], HERO["y"], 0.17), (0.05, -0.02, HERO["yaw"])
    obs = HB.build(coll)
    for o in obs:
        o.parent = e   # the boat close by, at the left of the frame


def boats(r, stone):
    import jaladhi_big as B
    import jaladhi_town as T
    f = fleet()
    hero(T.coll("boats"))
    boat(f, "black", *B.BLACK_SHIP, math.pi / 2)
    boat(f, "white", *B.WHITE_SHIP, math.pi / 2)
    boat(f, "revati", B.MARKET_WRIST[0] - 34, B.MARKET_WRIST[1] - 22, 0.6)
    boat(f, "winch", 20, -318, 0.9)
    placed = [(HERO["x"], HERO["y"])]
    for _ in range(3000):
        if len(placed) > 64:
            break
        a, d = math.radians(TURN + r.uniform(-50, 50)), 46 + 300 * r.random() ** 1.1
        x, y = CAM[0] + d * math.sin(a), CAM[1] + d * math.cos(a)
        if any(math.hypot(x - q[0], y - q[1]) < 11 for q in placed) or (d < 90 and -0.16 < a - math.radians(TURN) < 0.25):
            continue
        h = stone.ray([x, y, 80], (0, 0, -1), 81)
        if h is not None:
            continue
        placed.append((x, y))
        yaw = r.uniform(0, 6.28)
        boat(f, r.choice(["fishing", "fishing", "rowboat", "skiff"] + (["revati", "winch"] if d > 95 and x < 40 else ["rowboat"])), x, y, yaw)
        for _ in range(r.choice([1, 2, 2, 3])):
            t = r.uniform(-1.0, 1.0)
            T.folk(r, (x + t * math.cos(yaw), y + t * math.sin(yaw), 0.30), yaw + math.pi / 2 + r.choice([0, math.pi]), ("row", "sit", "sit"))


def sky():
    """Light the world with the marched sky and a low sun."""
    import bpy
    import clouds
    p = os.path.join(OUT, "sky_dome.npy")
    if not os.path.exists(p):
        np.save(p, clouds.Sky(sun_dir()).dome())
    a = np.load(p)[:, ::-1]
    h, w = a.shape[:2]
    im = bpy.data.images.new("sky_dome", w, h, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1), np.float32)], -1).astype(np.float32).ravel())
    im.pack()
    wo = bpy.data.worlds.new("jaladhi_sky")
    bpy.context.scene.world = wo
    wo.use_nodes = True
    t = wo.node_tree
    e = t.nodes.new("ShaderNodeTexEnvironment")
    e.image = im
    t.links.new(e.outputs[0], t.nodes["Background"].inputs["Color"])
    t.nodes["Background"].inputs["Strength"].default_value = 0.85
    lamp(sun_dir(), 11.0, (1.0, 0.56, 0.25), 0.8)
    a, e = math.radians(118), math.radians(24)   # and the glow of the open eastern sky on the kings' faces, as one broad soft light
    lamp((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)), 5.0, (1.0, 0.66, 0.46), 24.0)


def lamp(d, power, col, size):
    import bpy
    from mathutils import Vector
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.color = power, math.radians(size), col
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


# ---------------------------------------------------------------------------- the half below
def out_there(w, u, z=0.0):
    """A place w metres ahead of the lens and u to its right."""
    a = math.radians(TURN)
    return np.array([CAM[0] + w * math.sin(a) + u * math.cos(a), CAM[1] + w * math.cos(a) - u * math.sin(a), z])


def under_top():
    """The surface seen from below: a window of sky overhead, a mirror of the sea toward the edges, and the sun broken up in the ripples."""
    import bpy
    import jaladhi_look as L
    m = bpy.data.materials.new("JAL_SeaUnder")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = L.N(t)
    g = n("ShaderNodeNewGeometry")
    pos, inc = g.outputs["Position"], g.outputs["Incoming"]
    im = bpy.data.images.get("ripples")
    hs = 0.0
    for size, k, rot in ((4.1, 1.0, 0.0), (17.0, 2.6, 1.1)):
        mp = n("ShaderNodeMapping", {"Vector": pos, "Rotation": (0, 0, rot), "Scale": (1 / size,) * 3})
        tx = n("ShaderNodeTexImage", {"Vector": mp.outputs[0]}, image=im, interpolation="Cubic")
        hs = n.math("ADD", hs, n.math("MULTIPLY", tx.outputs["Color"], 0.052 * k))
    bp = n("ShaderNodeBump", {"Height": hs, "Strength": 1.0, "Distance": 1.0}).outputs[0]
    cos = n.math("ABSOLUTE", n("ShaderNodeVectorMath", {0: inc, 1: bp}, operation="DOT_PRODUCT").outputs["Value"])
    win = n.ramp(cos, (0.60, 0.0), (0.76, 1.0))
    into = n("ShaderNodeVectorMath", {0: inc, 3: -1.0}, operation="SCALE").outputs[0]
    nn = n("ShaderNodeVectorMath", {0: bp, 3: -1.0}, operation="SCALE").outputs[0]
    zz = n("ShaderNodeSeparateXYZ", {0: bp}).outputs["Z"]
    face = n("ShaderNodeMix", data_type="VECTOR")
    t.links.new(n.math("GREATER_THAN", zz, 0.0), face.inputs["Factor"])
    t.links.new(bp, face.inputs[4])
    t.links.new(nn, face.inputs[5])
    rf = n("ShaderNodeVectorMath", {0: into, 1: face.outputs[1]}, operation="REFRACT")
    rf.inputs[3].default_value = 1.333
    s = sun_dir(under=True)
    glint = n.math("POWER", n.math("MAXIMUM", n("ShaderNodeVectorMath", {0: rf.outputs[0], 1: tuple(s)}, operation="DOT_PRODUCT").outputs["Value"], 0.0), 26.0)
    sky_c = n.mix(glint, (0.32, 0.56, 0.68), (7.0, 4.6, 2.5))
    e = n("ShaderNodeEmission", {"Color": sky_c, "Strength": 1.0})
    gl = n("ShaderNodeBsdfGlossy", {"Color": (0.10, 0.50, 0.62, 1), "Roughness": 0.04, "Normal": bp})
    vz = n.math("ABSOLUTE", n("ShaderNodeSeparateXYZ", {0: inc}).outputs["Z"])
    ed = n("ShaderNodeEmission", {"Color": n.mix(n.ramp(vz, (0.0, 0.0), (0.35, 1.0)), (0.006, 0.085, 0.115), (0.012, 0.16, 0.18)), "Strength": 1.0})
    gl = n("ShaderNodeAddShader", {0: gl.outputs[0], 1: ed.outputs[0]})
    x = n("ShaderNodeMixShader", {0: win, 1: gl.outputs[0], 2: e.outputs[0]})
    lp = n("ShaderNodeLightPath")
    y = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: x.outputs[0], 2: n("ShaderNodeBsdfTransparent").outputs[0]})
    t.links.new(y.outputs[0], n("ShaderNodeOutputMaterial").inputs[0])
    return m


def gobo():
    """The net of light itself: a sheet just over the water that only the sun's own rays see."""
    import bpy
    import jaladhi_look as L
    c, size = textures()
    n_ = c.shape[0]
    c = O.blur(np.tile(c, (3, 3)), max(1, n_ // 190))[n_:2 * n_, n_:2 * n_]   # the sun is a disc, not a point: no hard lines
    c = np.clip(0.14 + 0.86 * c / c.mean(), 0, 4.0) / 4.0
    im = bpy.data.images.new("caustic", n_, n_, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.stack([c.T] * 3 + [np.ones_like(c)], -1).astype(np.float32).ravel())
    im.pack()
    m = bpy.data.materials.new("JAL_Gobo")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = L.N(t)
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    tx = n("ShaderNodeTexImage", {"Vector": n("ShaderNodeVectorMath", {0: pos, 3: 1 / size}, operation="SCALE").outputs[0]}, image=im)
    lpn = n("ShaderNodeLightPath")
    lp = lpn.outputs["Is Shadow Ray"]
    patch = n.ramp(n.noise(pos, 0.16, 3), (0.38, 0.45), (0.60, 1.0))    # broken up: whole stretches stay calm
    keep = n.math("MULTIPLY", n.math("POWER", 0.935, lpn.outputs["Ray Length"]), patch)
    net = n.mix(keep, (0.26, 0.26, 0.26), tx.outputs["Color"])
    t.links.new(n("ShaderNodeBsdfTransparent", {"Color": n.mix(lp, (1, 1, 1), net)}).outputs[0], n("ShaderNodeOutputMaterial").inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1600, location=(CAM[0], CAM[1], 0.9))
    o = bpy.context.object
    o.name = "gobo"
    o.data.materials.append(m)


def rotunda(S, seed, r=9.0, floors=5, fh_=4.2, broken=0.25):
    """A drowned tower of the lost age: rings of floors on ribbed columns, the walls long gone, the top open to the light."""
    rng = np.random.default_rng(seed)
    k = S.Kit()
    a = np.linspace(0, 2 * math.pi, 73)
    for f in range(floors + 1):
        z = f * fh_
        cut = K_noise(a, seed + f)
        out = r * (1.04 - 0.02 * f) * np.where((f > floors - 2) & (cut > 0.15), 0.72, 1.0)
        inn = r * 0.45 * np.ones_like(a)
        ring = lambda q, zz: np.stack([q * np.cos(a), q * np.sin(a), zz + 0 * a], -1)  # noqa: E731
        k.sheet(np.array([ring(inn, z), ring(out, z), ring(out + 0.35, z - 0.12), ring(out + 0.35, z - 0.55), ring(out - 0.2, z - 0.7), ring(inn, z - 0.7), ring(inn, z)]), S.WHITE if f % 2 else (0.36, 0.38, 0.34))
        k.pipe(ring(out + 0.42, z - 0.32), 0.10, S.GOLD, 1.0, 6)
        if f == floors:
            break
        n = 14
        for i in range(n):
            b = 2 * math.pi * i / n + 0.1
            if f >= floors - 2 and rng.random() < broken:
                continue
            h = fh_ * (1 if f < floors - 1 or rng.random() > 0.4 else rng.uniform(0.3, 0.8))
            k.pipe([(r * 0.95 * math.cos(b), r * 0.95 * math.sin(b), z + q * h) for q in (0, 0.08, 0.1, 0.5, 0.86, 0.9, 1.0)], np.array([0.42, 0.42, 0.27, 0.23, 0.27, 0.46, 0.46]), S.WHITE, 0, 10)
            if f < floors - 1:  # round arches between them
                b1 = b + 2 * math.pi / n
                q = np.linspace(0, math.pi, 11)
                mid = b + (b1 - b) * (0.5 - 0.5 * np.cos(q))
                k.pipe(np.stack([r * 0.95 * np.cos(mid), r * 0.95 * np.sin(mid), z + h * 0.66 + h * 0.22 * np.sin(q)], -1), 0.13, S.WHITE if rng.random() < 0.7 else S.GOLD, 0, 6)
                if rng.random() < 0.35:
                    k.sheet(np.array([[(r * 0.93 * math.cos(x), r * 0.93 * math.sin(x), z + zz) for x in np.linspace(b + 0.05, b1 - 0.05, 5)] for zz in (0.0, h * rng.uniform(0.2, 0.7))]), S.NAVY if rng.random() < 0.5 else (0.10, 0.17, 0.20), thick=0.08)
        for x in np.linspace(0, 2 * math.pi, 40, endpoint=False):  # a wave parapet
            if rng.random() < 0.75 and f:
                k.lathe(((r + 0.05) * math.cos(x), (r + 0.05) * math.sin(x), z), [(0.12, 0), (0.07, 0.2), (0.12, 0.5), (0.05, 0.85)], S.WHITE, 0, 6)
    k.pipe([(0, 0, 0), (0, 0, floors * fh_ * 0.96)], r * 0.14, (0.30, 0.31, 0.28), 0, 16)
    return k


def K_noise(a, seed):
    import king_kit as K
    return K.vnoise(np.stack([2.4 * np.cos(a), 2.4 * np.sin(a), 0 * a + seed * 3.7], -1), seed)


def pylon(S, seed=3, r=6.4, h=21.0):
    """A mooring pylon of the first harbour, carved like the kings: ribbed shaft, bands of rolling waves, a broken crown under the surface."""
    import king_kit as K
    b = K.Bag()
    a = np.linspace(0, 2 * math.pi, 721)
    z = np.linspace(-3, h, 420)
    rr = r * (1.10 - 0.22 * (z + 3) / (h + 3) + 0.10 * np.exp(-((z - h) / 1.6) ** 2))
    flute = 0.16 * np.abs(np.sin(a * 13))
    g = np.array([np.stack([(q + flute * r / 6) * np.cos(a), (q + flute * r / 6) * np.sin(a), zz - 0.5 * max(0, (zz - h + 2.0) / 2.0) * (0.5 + 0.5 * np.sin(3 * a + 1)) * (zz > h - 2.0)], -1) for q, zz in zip(rr, z)])
    A_, Z_ = np.meshgrid(a, z)
    q = np.stack([np.cos(A_) * r, np.sin(A_) * r, Z_], -1).reshape(-1, 3)   # eaten by the sea: hollows, pits, thick crust in patches
    e = 0.42 * K.fbm(q / 3.0, 4, 5) + 0.16 * K.fbm(q / 0.7, 4, 6)
    crust = K.smoothstep(0.02, 0.30, K.fbm(q / 2.2 + 9, 4, 12)) * (0.28 + 0.22 * np.abs(K.fbm(q / 0.35, 3, 8)))
    pit = -0.55 * K.smoothstep(0.42, 0.62, K.vnoise(q / 0.9, 21)) * K.smoothstep(0.0, 0.3, K.fbm(q / 4.0, 3, 2))
    e = (e + crust + pit).reshape(A_.shape)
    e[:, -1] = e[:, 0]
    g = g + e[..., None] * np.stack([np.cos(A_), np.sin(A_), 0 * A_], -1)
    b.grid(g, closed_u=False)
    top = g[-1]
    b.grid(np.array([top, top * [0.55, 0.55, 1] - [0, 0, 1.4], top * [0.02, 0.02, 1] - [0, 0, 1.9]]))
    a = np.linspace(0, 2 * math.pi, 241)
    rr = r * (1.10 - 0.22 * (z + 3) / (h + 3) + 0.10 * np.exp(-((z - h) / 1.6) ** 2))
    d = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    for zz, hh, nw in ((h - 4.6, 2.3, 24), (h - 6.0, 0.9, 48), (h - 8.6, 1.9, 28), (h * 0.36, 2.4, 15), (1.0, 2.0, 17)):
        q = np.interp(zz + hh / 2, z, rr) + 0.55
        K.band(b, d * q + [0, 0, zz], np.tile([0, 0, 1.0], (241, 1)), d, hh, nw, 0.30, nv=36, thick=0.8, per=40, prof=lambda t: 0.16 * np.sin(np.pi * t))
    return b


def build_under():
    import bpy
    from mathutils import Euler, Matrix, Vector
    import fh_common as fh
    import jaladhi_big as B
    import jaladhi_city as C
    import jaladhi_folk as F
    import jaladhi_look as L
    import jaladhi_street as S
    import jaladhi_town as T
    import king_hands as KH
    import king_kit as K
    fh.reset_scene()
    rng = np.random.default_rng(12)
    st = L.sea_stone(tone=1.8)
    kc = fh.collection("kings")
    obs, _ = KH.build(kc, st, kings=("king2_middle",), levels=2)
    log("kings")
    dr, pave, gl, warm = S.drowned(), S.drowned("JAL_Paving", True), S.glass(), S.glow("JAL_OldLight", (0.62, 0.95, 0.60), 1.2)
    for m in (dr, pave):  # the net of light is real here, so the painted one goes
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0, 0, 0, 1)
    coll = T.coll("drowned")

    def piece(nm, k, g_=None, m2=None):
        T.keep(nm, k.ob(nm, dr))
        if g_ is not None and g_.v:
            T.keep(nm + "_b", g_.ob(nm + "_b", m2))

    def place(nm, w, u, z, yaw=0.0, s=1.0, tilt=(0, 0)):
        for q in (nm, nm + "_b"):
            if q in T.LIB:
                T.put(q, out_there(w, u, z), yaw - math.radians(TURN), s, "drowned", tilt)
    piece("st_arcade", *S.arcade(), warm)
    piece("st_viaduct", *S.arcade(11, bays=5, w=9.0, h=10.0, windows=False, back=False), warm)
    piece("st_dome0", *S.dome(2), warm)
    piece("st_dome1", *S.dome(3, 3.6, 5.2), warm)
    piece("st_shop0", *S.shop(40), gl)
    piece("st_shop1", *S.shop(41, body=(0.055, 0.115, 0.150)), gl)
    piece("st_horn", *S.horn(), S.glow("JAL_LampGlow", (0.72, 1.0, 0.70), 1.6))
    piece("st_tram", *S.tram(), gl)
    piece("rot0", rotunda(S, 5, 9.0, 5))
    piece("rot1", rotunda(S, 9, 7.0, 4, 4.4, 0.4))
    piece("rot2", rotunda(S, 14, 12.0, 4, 4.8, 0.3))
    T.keep("pylon", pylon(S).build("pylon", st))
    log("pieces")

    # the sea floor: an avenue 23 m down running toward the king, terraces beside it, and a reef rising at the left of the lens
    def floor(w, u):
        n1 = K.fbm(np.stack([w / 9.0, u / 9.0, 0 * w], -1), 4, 3)
        n2 = K.fbm(np.stack([w / 1.3, u / 1.3, 0 * w + 5], -1), 4, 8)
        side = K.smoothstep(10.5, 15.0, np.abs(u))
        z = -23.0 + 7.5 * side * (0.75 + 0.5 * n1) + 0.10 * n2 + 1.2 * side * n2
        return z - 60 * K.smoothstep(240, 330, w)
    wv, uv = np.concatenate([np.arange(-6, 60, 0.35), np.geomspace(60.5, 420, 150)]), np.linspace(-1, 1, 420)
    W, U = np.meshgrid(wv, uv, indexing="ij")
    U = np.sign(U) * np.abs(U) ** 1.3 * (30 + 1.25 * np.maximum(W, 0))
    zf = floor(W.ravel(), U.ravel())
    P = np.stack([CAM[0] + W * math.sin(math.radians(TURN)) + U * math.cos(math.radians(TURN)), CAM[1] + W * math.cos(math.radians(TURN)) - U * math.sin(math.radians(TURN)), zf.reshape(W.shape)], -1)
    b = K.Bag()
    b.grid(P.transpose(1, 0, 2))
    fl = b.build("floor", dr, coll)
    sand = np.tile(np.array([0.40, 0.36, 0.26, 0.0], np.float32), (W.size, 1))
    fl.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", sand.reshape(*W.shape, 4).transpose(1, 0, 2).ravel())
    X, Y = np.meshgrid(np.arange(8, 230, 0.8), np.arange(-9.5, 9.6, 0.5), indexing="ij")  # its paving, heaved and half buried
    zp = floor(X.ravel(), Y.ravel()).reshape(X.shape) + 0.16 - 0.35 * np.clip(K.fbm(np.stack([X.ravel() / 6, Y.ravel() / 5, 0 * X.ravel()], -1), 3, 21).reshape(X.shape), 0, 1)
    b = K.Bag()
    a = math.radians(TURN)
    b.grid(np.stack([CAM[0] + X * math.sin(a) + Y * math.cos(a), CAM[1] + X * math.cos(a) - Y * math.sin(a), zp], -1).transpose(1, 0, 2))
    b.build("floor_paving", pave, coll)

    # the lost city along it, nearest the eye most carefully
    place("pylon", 22.0, 16.8, -21.1, 0.4, 1.0, (0.03, -0.05))
    for nm, w, u, z, yaw, sc, tilt in (("rot0", 45.0, -22.0, -20.6, 0.3, 1.05, (0.03, 0.05)), ("rot1", 82.0, 27.0, -21.0, 1.0, 1.15, (-0.05, 0.04)), ("rot2", 92.0, -31.0, -21.0, 0.2, 1.05, (0.02, -0.04)),
                                       ("rot0", 128.0, 31.0, -21.5, 0.9, 1.15, (0.02, 0.05)), ("rot1", 140.0, -30.0, -21.0, 0.5, 1.2, (0.05, 0.02)), ("rot2", 185.0, 38.0, -21.5, 0.4, 1.1, (0, 0)), ("rot0", 196.0, -36.0, -21.5, 0.4, 1.2, (0, 0.03)),
                                       ("rot2", 150.0, -78.0, -22.0, 0.5, 1.3, (0, 0)), ("rot1", 165.0, 84.0, -22.0, 0.7, 1.4, (0, 0))):
        place(nm, w, u, z, yaw, sc, tilt)
    for i, w in enumerate((52, 76, 100, 124, 148, 172)):   # the avenue's own low arcades, some gone
        for u, yaw in ((15.5, -math.pi / 2), (-15.5, math.pi / 2)):
            if (i + (u > 0)) % 4 != 2:
                place("st_arcade", w, u, -22.6, yaw, 0.92, (rng.normal(0, 0.03), rng.normal(0, 0.03)))
    # one long footbridge high across the avenue, thin, sagging, its middle gone
    b = K.Bag()
    A, Z = out_there(58, -19.0, -5.2), out_there(66, 24.0, -4.4)
    side_ = K.unit(np.cross(Z - A, (0, 0, 1)))
    for lo, hi in ((0.0, 0.40), (0.52, 1.0)):
        t = np.linspace(lo, hi, 60)[:, None]
        droop = np.array([0, 0, -1.0]) * (1.2 * np.sin(np.pi * t) + 2.2 * np.exp(-((t - (hi if lo == 0 else lo)) / 0.05) ** 2))
        for o, h_, r_ in ((-1.2, 0, 0.26), (1.2, 0, 0.26), (-1.2, 1.5, 0.09), (1.2, 1.5, 0.09)):
            K.tube(b, A + (Z - A) * t + droop + side_ * o + [0, 0, h_], np.full(60, r_), n=8)
        K.tube(b, A + (Z - A) * t + droop, np.full(60, 1.3), flat=0.10, n=8)
        for q in range(0, 60, 3):
            c_ = (A + (Z - A) * t + droop)[q]
            for o in (-1.2, 1.2):
                K.tube(b, np.array([c_ + side_ * o + [0, 0, 0.1], c_ + side_ * o + [0, 0, 1.5]]), np.array([0.07, 0.07]), n=6)
    for f_ in (0.27, 0.80):
        c_ = A + (Z - A) * f_
        K.tube(b, np.array([[c_[0], c_[1], z_] for z_ in np.linspace(-24, c_[2] - 1.0, 30)]), 1.25 + 0.5 * np.linspace(1, 0, 30) ** 3 + 0.35 * (np.linspace(0, 1, 30) > 0.93), n=24)
    b.build("footbridge", dr, coll)
    for w, u, yaw in ((78, -7.6, -8), (96, 7.6, 172), (120, -7.4, 4)):
        place("st_horn", w, u, -22.8, math.radians(yaw), 1.0, (rng.normal(0, 0.05), rng.normal(0, 0.05)))

    # the reef by the lens: old broken stone, all of it grown over
    wv, uv = np.meshgrid(np.linspace(1.6, 13.0, 480), np.linspace(-13.0, 0.6, 560), indexing="ij")
    q = np.stack([wv.ravel(), uv.ravel(), 0 * wv.ravel()], -1)
    ridge = 1 - np.abs(K.fbm(q / 2.1, 5, 41))
    z = -4.9 + 3.6 * K.smoothstep(-0.5, -4.4, uv.ravel() + 0.05 * wv.ravel()) + 1.05 * (ridge - 0.72) * 2.0 + 0.42 * K.fbm(q / 0.55, 4, 9) + 0.16 * K.fbm(q / 0.17, 3, 19)
    z -= 9.0 * K.smoothstep(6.5, 12.5, wv.ravel()) + 5.0 * K.smoothstep(-1.2, 0.4, uv.ravel() + 0.25 * K.fbm(q / 1.1, 3, 4) * 3)
    z += 0.95 - 0.42 * np.maximum(0, uv.ravel() + 4.6) + 0.30 * K.fbm(q / 0.9 + 40, 4, 33)   # falling away toward the open water
    z = -0.42 - np.logaddexp(0, (-0.42 - z) * 3.0) / 3.0
    side = 0.5 * K.fbm(q / 0.8 + 30, 4, 12)
    R = np.stack([CAM[0] + (wv.ravel() + side) * math.sin(a) + (uv.ravel() + side) * math.cos(a), CAM[1] + (wv.ravel() + side) * math.cos(a) - (uv.ravel() + side) * math.sin(a), z], -1).reshape(*wv.shape, 3)
    b = K.Bag()
    b.grid(R.transpose(1, 0, 2))
    b.build("reefrock", reef_stone(L), coll)
    log("city and reef rock")

    # what grows
    reef = S.make_reef(T.keep)
    for m in bpy.data.materials:
        if m.name.startswith("JAL_Reef"):
            for x in m.node_tree.nodes:
                if x.type == "BSDF_PRINCIPLED":
                    x.inputs["Emission Color"].default_value = (0, 0, 0, 1)
    T.keep("bigfan", fan(S, 77).ob("bigfan", S.reef_mat("JAL_Reef_bigfan", (0.42, 0.035, 0.030), (0.95, 0.26, 0.17), 0.5)))
    bpy.context.view_layer.update()
    dg, sc = bpy.context.evaluated_depsgraph_get(), bpy.context.scene

    def root(o, d, far):
        ok, p, nn, _, ob, _ = sc.ray_cast(dg, Vector(o), Vector(d).normalized(), distance=far)
        return (p, nn if nn.dot(Vector(d)) < 0 else -nn, ob.name) if ok else None

    def plant(kind, p, nn, s, lean=0.6, yaw=None):
        v = (nn * (1 - lean) + Vector((0, 0, lean))).normalized() if kind != "kelp" else Vector((0, 0, 1))
        o = T.put(kind if kind == "bigfan" else rng.choice(reef[kind]), p - nn * 0.03, 0, s, "reef")
        o.rotation_euler = (v.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(rng.uniform(0, 6.28) if yaw is None else yaw, 3, "Z")).to_euler()
    n = 0
    for _ in range(5200):  # the near rock: mostly bare and dark, small crusts in its hollows
        w, u = rng.uniform(1.8, 10.5), rng.uniform(-11, 0.4)
        h = root(out_there(w, u, -0.3), (0, 0, -1), 9)
        if not h or h[2] != "reefrock":
            continue
        m = K.vnoise(np.array([[w / 0.8, u / 0.8, 1.0]]), 3)[0] + 0.5 * K.vnoise(np.array([[w / 0.3, u / 0.3, 4.0]]), 5)[0]
        if m < 0.22:
            continue
        kind, s = str(rng.choice(("turf", "cauliflower", "staghorn", "lettuce"), p=(0.52, 0.28, 0.10, 0.10))), rng.uniform(0.05, 0.17)
        if -h[0].z < 0.62 * s + 0.22:
            continue
        plant(kind, h[0], h[1], s)
        n += 1
    for w, u, s, yaw in ((5.2, -2.95, 1.55, 0.25), (6.6, -2.75, 1.10, -0.20)):  # two red fans on the rock's outer shoulder, against the blue
        h = root(out_there(w, u, -0.3), (0, 0, -1), 9)
        if h:
            plant("bigfan", h[0], Vector((0.35, 0, 1)).normalized(), s, 1.0, yaw - a)
    for _ in range(9000):  # the pylon and the nearer buildings, from the side and from above
        if rng.random() < 0.45:
            c = out_there(22, 16.8, rng.uniform(-22, -1.6))
            th = rng.uniform(0, 6.28)
            o = c + np.array([math.cos(th), math.sin(th), 0]) * 14
            h = root(o, (-math.cos(th), -math.sin(th), rng.normal(0, 0.1)), 14)
            if K.vnoise(np.array([[th * 2.2, c[2] / 3.2, 0.5]]), 6)[0] < 0.04:
                continue  # the carving shows between the reefs
        else:
            w, u = rng.uniform(18, 95), rng.uniform(-42, 42)
            h = root(out_there(w, u, -0.5), (0, 0, -1), 24)
        if not h or h[2].startswith("reefrock") or -h[0].z < 1.4:
            continue
        flat = h[1].z > 0.5
        onf = h[2].startswith("floor")
        off_ = (np.array(h[0]) - CAM) @ [math.cos(a), -math.sin(a), 0]
        if onf and (abs(rng.normal()) > 0.8 or (abs(off_) < 9 and rng.random() < 0.88)):   # the paving stays open
            continue
        near = np.linalg.norm(np.array(h[0]) - CAM) < 48
        kind = str(rng.choice(("grass", "turf", "staghorn", "cauliflower"), p=(0.34, 0.30, 0.18, 0.18)) if onf else rng.choice(("turf", "staghorn", "cauliflower", "tubes", "lettuce", "fan", "kelp"), p=(0.30, 0.16, 0.17, 0.11, 0.10, 0.06, 0.10)))
        if kind == "kelp" and flat:
            kind = "turf"
        plant(kind, h[0], h[1], rng.uniform(0.5, 1.25) * (1.0 if near else 1.8), 0.3 if not flat else 0.7)
        n += 1
    log("growth", n)

    # small cold lights in the shadows of the reef
    b = K.Bag()
    uu, vv = np.meshgrid(np.linspace(0, 2 * math.pi, 7), np.linspace(0, math.pi, 5))
    ball = np.stack([np.cos(uu) * np.sin(vv), np.sin(uu) * np.sin(vv), np.cos(vv)], -1)
    for _ in range(5200):
        w, u = rng.uniform(1.8, 8.0), rng.uniform(-9, 0.2)
        h = root(out_there(w, u, -0.3), (0, 0, -1), 9)
        if h and h[2].startswith("reef") and h[0].z < -0.7 and K.vnoise(np.array([[w * 1.6, u * 1.6, 7]]), 5)[0] > 0.12:
            b.grid(np.array(h[0]) + np.array(h[1]) * 0.012 + ball * rng.uniform(0.002, 0.0075))
    if b.v:
        b.build("cold_lights", S.glow("JAL_Cold", (0.08, 0.42, 1.0), 9.0), coll)

    # fish: a river of silver through the arches, and small bright ones over the reef
    T.keep("st_fish", S.fish().ob("st_fish", S._fish_mat()))
    for ctrl, cnt, spread, size in ((((52, 16, -9), (34, 6, -8), (24, -1, -10.5), (20, -9, -13)), 900, 1.1, (1.0, 1.7)), (((30, -22, -6), (22, -13, -5), (17, -7, -4.2), (15, -1, -4.6)), 420, 0.6, (0.8, 1.5)),
                                    (((9, -6, -2.2), (8, -3, -2.8), (7, -0.8, -3.0)), 70, 0.45, (0.6, 1.0))):
        c = np.array([out_there(*q) for q in ctrl])
        tt = np.linspace(0, 1, len(c))
        at = lambda t: np.array([np.interp(t, tt, c[:, i]) for i in range(3)]) + [0, 0, 0.5 * math.sin(t * 9)]  # noqa: E731
        for _ in range(cnt):
            t = rng.beta(1.5, 1.5)
            wd = spread * (0.35 + math.sin(math.pi * t))
            d = K.unit(at(min(1, t + 0.02)) - at(max(0, t - 0.02)))
            o = T.put("st_fish", at(t) + rng.normal(0, 1, 3) * [wd, wd, 0.5 * wd], 0, rng.uniform(*size), "fish")
            o.rotation_euler = Euler((rng.normal(0, 0.15), -math.asin(d[2]) + rng.normal(0, 0.08), math.atan2(d[1], d[0]) + rng.normal(0, 0.10)))

    # Neela on her way down the line from the boat, one breath at a time
    pose = dict(F.SWIM[1])
    F.person("diver", "neela", 1.70, pose, suit="neela", skin=0, curls=420, curl_len=0.14, flow=(0, 0.5, -0.9), fins=True, detail=2, seed=1)
    d = bpy.data.objects["diver"]
    d.location = out_there(14.0, 1.0, -2.6)
    d.rotation_euler = Euler((math.radians(132), math.radians(10), math.radians(66)))
    f = fleet()
    hero(T.coll("boats"))
    top, bot = out_there(12.6, -4.6, 0.15), out_there(24, 5.0, -20.5)
    t = np.linspace(0, 1, 60)
    rope = top + (bot - top) * t[:, None] + np.stack([0 * t, 0 * t, -1.5 * np.sin(np.pi * t)], -1)
    k = S.Kit()
    k.pipe(rope, 0.022, (0.40, 0.31, 0.17), 0, 8)
    k.ob("dive_line", dr, coll)
    bubbles(rng, d, K, S, coll)
    log("life")

    C.age()
    clean_materials()
    for o in obs:
        o.data.materials.clear()
        o.data.materials.append(st)
    sea = O.Sea()
    ripple_image(sea)
    ob = sea_mesh(sea, "under", np.zeros((0, 2)))
    ob.data.materials.append(under_top())
    gobo()
    wo = bpy.data.worlds.new("under")
    sc.world = wo
    wo.use_nodes = True
    n_ = L.N(wo.node_tree)
    z = n_("ShaderNodeSeparateXYZ", {0: n_("ShaderNodeTexCoord").outputs["Generated"]}).outputs["Z"]
    wo.node_tree.links.new(n_.ramp(n_.math("MULTIPLY_ADD", z, 0.5, 0.5), (0.0, (0.008, 0.045, 0.065)), (0.5, (0.04, 0.17, 0.21)), (1.0, (0.30, 0.55, 0.58))), wo.node_tree.nodes["Background"].inputs["Color"])
    ob.visible_diffuse = False
    lamp(O.refracted(sun_dir(under=True)), 62.0, (1.0, 0.82, 0.52), 0.4)
    # what stands between the sun and the water: the depth at which each beam ends
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ob.hide_set(True)
    bpy.data.objects["gobo"].hide_set(True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    s = O.refracted(sun_dir(shafts=True))
    g = 90
    gx, gy = np.linspace(CAM[0] - 90, CAM[0] + 130, g), np.linspace(CAM[1] - 15, CAM[1] + 205, g)
    dep = np.full((g, g), -60.0, np.float32)
    for i in range(g):
        for j in range(g):
            ok, p, *_ = sc.ray_cast(dg, Vector((gx[i], gy[j], -0.05)), Vector(-s), distance=120)
            if ok:
                dep[i, j] = p.z
    np.savez(os.path.join(OUT, "beams.npz"), dep=dep, x=gx[[0, -1]], y=gy[[0, -1]])
    ob.hide_set(False)
    bpy.data.objects["gobo"].hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "water_shot_under.blend"), compress=False)
    log("saved", len(bpy.data.objects))
    del B


def bubbles(rng, d, K, S, coll):
    b = K.Bag()
    u, v = np.meshgrid(np.linspace(0, 2 * math.pi, 9), np.linspace(0, math.pi, 6))
    s_ = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v) * 0.75], -1)
    p0 = np.array(d.location) + [0, 0, 0.1]
    for _ in range(260):
        q = rng.random() ** 0.8
        b.grid(p0 + [rng.normal(0.35 * math.sin(5 * q), 0.05 + 0.22 * q), rng.normal(0, 0.05 + 0.22 * q), q * 4.2] + s_ * rng.uniform(0.006, 0.028) * (1 + q))
    b.build("bubbles", S._bubble_mat(), coll)


def reef_stone(L):
    """Reef rock: dark, pitted, furred with algae, pink crust on it."""
    import bpy
    m = bpy.data.materials.new("JAL_ReefStone")
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    g = n("ShaderNodeNewGeometry")
    pos = g.outputs["Position"]
    nz = n("ShaderNodeSeparateXYZ", {0: g.outputs["Normal"]}).outputs["Z"]
    c = n.mix(n.noise(pos, 3.0, 8, 0.7), (0.010, 0.011, 0.010), (0.070, 0.058, 0.042))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(pos, 4.2, 9, 0.7), (0.52, 0.0), (0.60, 0.7)), n.ramp(nz, (0.1, 0.1), (0.7, 0.8))), c, n.mix(n.noise(pos, 11, 4), (0.018, 0.026, 0.012), (0.070, 0.055, 0.022)))
    c = n.mix(n.ramp(n.noise(pos, 2.1, 9, 0.75), (0.585, 0.0), (0.62, 0.9)), c, n.mix(n.noise(pos, 0.7, 2), (0.16, 0.035, 0.06), (0.19, 0.09, 0.13)))
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": 0.35}, samples=3).outputs["AO"]
    c = n.mix(n.ramp(ao, (0.25, 0.9), (0.85, 0.0)), c, (0.004, 0.006, 0.006))
    t.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    h = n.math("ADD", n.noise(pos, 5.0, 10, 0.72), n.math("MULTIPLY", n("ShaderNodeTexVoronoi", {"Vector": pos, "Scale": 13.0}).outputs["Distance"], 0.5))
    t.links.new(n("ShaderNodeBump", {"Height": h, "Strength": 1.0, "Distance": 0.13}).outputs[0], b.inputs["Normal"])
    return m


def fan(S, seed):
    """A big sea fan: a trunk, spreading ribs, and a fine net of twigs filling the plane between them."""
    rng = np.random.default_rng(seed)
    b = S.Grow()

    def limb(p, a, r, ln, dep):
        m = 6
        pts, q = [p], a
        for _ in range(m):
            q += rng.normal(0, 0.085) - 0.05 * (q - a)
            pts.append(pts[-1] + np.array([math.sin(q), rng.normal(0, 0.05) + 0.06 * math.sin(3 * q), math.cos(q)]) * ln / m)
        b.tube(pts, np.linspace(r, r * 0.72, m + 1), 1 - (dep + 1) / 8, 1 - dep / 8, 5 if dep < 4 else 9)
        if not dep:
            return
        for i in (3, 6):
            for sg in (-1, 1):
                if i == 6 or rng.random() < 0.85:
                    limb(pts[i], q + sg * rng.uniform(0.22, 0.55) * (1.25 if i == 3 else 0.7), r * (0.70 if i == 6 else 0.55), ln * rng.uniform(0.62, 0.86) * (0.8 if i == 3 else 1), dep - 1)
    for a0 in (-0.75, -0.28, 0.22, 0.70):
        limb(np.array([0.02 * a0, 0, -0.06]), a0, 0.017, 0.40, 5)
    return b


# ---------------------------------------------------------------------------- the join
def up2(a, w, h):
    """Smooth resize of a float picture."""
    ys, xs = (np.arange(h) + 0.5) / h * a.shape[0] - 0.5, (np.arange(w) + 0.5) / w * a.shape[1] - 0.5
    y0, x0 = np.clip(np.floor(ys).astype(int), 0, a.shape[0] - 1), np.clip(np.floor(xs).astype(int), 0, a.shape[1] - 1)
    y1, x1 = np.minimum(y0 + 1, a.shape[0] - 1), np.minimum(x0 + 1, a.shape[1] - 1)
    fy, fx = np.clip(ys - y0, 0, 1)[:, None, None], np.clip(xs - x0, 0, 1)[None, :, None]
    return ((a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy).astype(np.float32)


def finish_above(w, h):
    """Air: haze that thickens toward the water, gold on the sun's side; the marched sky behind everything."""
    import clouds
    rgb, raw = read(os.path.join(OUT, "ws_above_light.exr")), read(os.path.join(OUT, "ws_above_place.exr"))
    cam = CAM + [0, 0, EYE["above"]]
    d, X, Y = view_rays("above", w, h)
    s = sun_dir()
    S = clouds.Sky(s)
    k = max(1, w // 1000)
    ys = np.nonzero((d[:, w // 2, 2] > -0.02))[0]
    hh = ys.max() + 1
    dd = d[:hh:k, ::k]
    sky = S.march(dd.reshape(-1, 3), int(arg("--clouds", 130))).reshape(dd.shape)
    sky = O.blur(sky, 1)
    sky = np.concatenate([up2(sky, w, hh), np.repeat(up2(sky, w, hh)[-1:], h - hh, 0)])
    empty = raw.sum(-1) < 100
    pos = raw - 20000
    dist = np.where(empty, 60000, np.linalg.norm(pos - cam, axis=-1))
    z1 = np.where(empty, 60000 * np.maximum(d[..., 2], 0), np.maximum(pos[..., 2], 0.0))
    H = 120.0
    q = np.maximum(z1 - cam[2], 0.01) / H
    tau = dist / 3500.0 * (1 - np.exp(-q)) / q
    tau = np.where(empty, 0.10, 1.0) * np.minimum(tau, 3.2)   # the marched sky already has its own air
    f = (1 - np.exp(-tau))[..., None]
    t = np.clip((d @ s) * 0.5 + 0.5, 0, 1)[..., None]
    air = np.array([0.36, 0.33, 0.50]) + np.array([1.05, 0.44, 0.16]) * t ** 9 + np.array([2.4, 1.15, 0.36]) * t ** 60
    base = np.where(empty[..., None], sky, 1.25 * rgb)
    return base * (1 - f) + air * 0.80 * f


def finish_under(w, h):
    rgb, raw = read(os.path.join(OUT, "ws_under_light.exr")), read(os.path.join(OUT, "ws_under_place.exr"))
    cam = CAM + [0, 0, EYE["under"]]
    d, X, Y = view_rays("under", w, h)
    empty = raw.sum(-1) < 100
    pos = np.where(empty[..., None], cam + d * 400, raw - 20000)
    z = np.load(os.path.join(OUT, "beams.npz"))
    dep, (x0, x1), (y0, y1) = z["dep"], z["x"], z["y"]
    s = O.refracted(sun_dir(shafts=True))

    def shadow(sx, sy, zz):
        i, j = (sx - x0) / (x1 - x0) * (dep.shape[0] - 1), (sy - y0) / (y1 - y0) * (dep.shape[1] - 1)
        ok = (i >= 0) & (j >= 0) & (i <= dep.shape[0] - 1) & (j <= dep.shape[1] - 1)
        q = dep[np.clip(np.round(i).astype(int), 0, dep.shape[0] - 1), np.clip(np.round(j).astype(int), 0, dep.shape[1] - 1)]
        return np.where(ok, np.clip((zz - q) / 0.5 + 1.0, 0, 1), 1.0).astype(np.float32)
    c, size = textures()
    soft = O.blur(np.tile(c, (3, 3)), 5)[c.shape[0]:2 * c.shape[0], c.shape[0]:2 * c.shape[0]]  # beams are the net, blurred by depth, stretched into groups
    n = c.shape[0]
    big = O.blur(np.tile(np.random.default_rng(3).random((48, 48)).astype(np.float32), (3, 3)), 2)[48:96, 48:96]
    big = np.clip((big - big.mean()) / big.std() * 0.9 + 0.7, 0.02, 3.2)
    u = np.arange(4 * n) / n * size
    U, V = np.meshgrid(u, u, indexing="ij")
    beams = np.tile(soft ** 2.0, (4, 4)) * np.clip(O.look(big, U, V, 4 * size), 0, 9) ** 1.7
    beams = (beams / beams.mean()).astype(np.float32)
    down = np.maximum(-pos[..., 2], 0) / s[2]
    body = np.exp(-(O.SIGMA_A + 0.5 * O.SIGMA_S) * down[..., None] * 0.8)
    top = pos[..., 2] > -0.6
    body = np.where(top[..., None], 1.0, body)
    away = np.linalg.norm(pos - cam, axis=-1)[..., None]
    lift = 0.85 + float(arg("--lift", 0.9)) * np.clip((away - 3.0) / 19.0, 0, 1) ** 0.8   # the near reef sits in the shade of the boat, so the eye goes past it into the light
    # the net of light keeps its gold on the way to the eye, as the eye remembers it
    lum = rgb.max(-1, keepdims=True)
    hot = np.clip((lum - 0.25) / 0.9, 0, 1)
    far_ = np.minimum(away, 45)
    rgb = rgb * (0.45 + 0.55 * np.clip(lum / 0.5, 0, 1)) ** float(arg("--deep", 1.5))   # and what no beam finds sinks into the dark
    rgb = rgb * np.exp(hot * far_ * np.array([0.088, 0.000, -0.010]) * float(arg("--gold", 0.95)))
    out = O.water_light(lift * rgb * body, pos, cam, sun_dir(shafts=True), (beams, 4 * size), shadow, steps=int(arg("--steps", 72)), far=170.0, sun_power=float(arg("--beam", 5.0)), sky=(0.016, 0.205, 0.45))
    # where the avenue opens to the sea the water itself is bright, and the old city stands against it
    t = math.tan(math.radians(HFOV / 2))
    gx, gy = (np.arange(w) + 0.5) / w * 2 - 1 - 0.05, (1 - (np.arange(h) + 0.5) / h - HORIZON["under"]) * 2 * h / w
    well = np.exp(-(gx[None] / 0.30) ** 2 - ((gy[:, None] + 0.05) / 0.16) ** 2) * (1 - np.exp(-(np.minimum(away[..., 0], 170) / 70) ** 1.6))
    out = out + well[..., None] * np.array([0.010, 0.170, 0.290]) * float(arg("--well", 2.0))
    return particles(out, pos, cam, d, w, h, beams, 4 * size, s)


def particles(img, pos, cam, d, w, h, beams, size, s):
    """What drifts in all sea water, each speck a soft disc as wide as its blur, lit when a beam crosses it."""
    rng = np.random.default_rng(9)
    a = math.radians(TURN)
    f, r = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0])
    dist = np.linalg.norm(pos - cam, axis=-1)
    t = math.tan(math.radians(HFOV / 2))
    n = 2200
    z = rng.uniform(0.35, 3.0, n) ** 2
    px, py = rng.uniform(0, w, n), rng.uniform(0, h, n)
    X, Y = (px / w * 2 - 1) * t, (1 - py / h - HORIZON["under"]) * 2 * h / w * t
    P = cam + z[:, None] * (f + X[:, None] * r + Y[:, None] * np.array([0, 0, 1.0]))
    for i in np.nonzero(P[:, 2] < -0.05)[0]:
        rad = min(max(0.55, (0.7 * rng.uniform(0.4, 1.4) / z[i] + 1.1 * abs(1 / z[i] - 1 / 9.0)) * w / 1939), 5 * w / 1939)
        x, y, m = px[i], py[i], int(rad + 2)
        x0, x1, y0, y1 = max(0, int(x) - m), min(w, int(x) + m + 1), max(0, int(y) - m), min(h, int(y) + m + 1)
        if x1 <= x0 or y1 <= y0 or dist[int(y), int(x)] < z[i]:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        k = np.exp(-((xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2) / (0.62 * rad) ** 2)
        up = -P[i, 2] / s[2]
        b = float(O.look(beams, np.array(P[i, 0] + s[0] * up), np.array(P[i, 1] + s[1] * up), size))
        img[y0:y1, x0:x1] += (k[..., None] * np.array([0.55, 0.95, 0.85]) * (0.02 + 0.09 * b) * rng.uniform(0.3, 1.2) / max(1.0, rad / 1.5) ** 1.6).astype(np.float32)
    return img


def join():
    from PIL import Image
    w, h = (int(x) for x in arg("--size", "1939x811").split("x"))
    A = finish_above(w, h)
    log("air")
    U = finish_under(w, h)
    log("water")
    # the wave touching the glass, column by column: a long slope and a few soft bumps
    U = U * np.array([1.0, 0.93, 1.03])
    x = (np.arange(w) + 0.5) / w * 2 - 1
    line = (1 - LINE) * h + h * (0.0175 * np.sin(2.3 * x + 2.2) + 0.0085 * np.sin(5.1 * x + 0.4) + 0.0042 * np.sin(11.7 * x + 1.7) + 0.0016 * np.sin(27 * x))
    s_ = np.arange(h)[:, None] + 0.5 - line[None]           # pixels below the line
    k = np.clip(s_ + 0.5, 0, 1)[..., None]
    ga, gu = float(arg("--ga", 1.35)), float(arg("--gu", 1.0))
    img = A * ga * (1 - k) + U * gu * k
    # the thin curved edge of water climbing the glass: a lens a few pixels wide, dark in its body, with one bright rim that catches the sun
    e = 4.6 * w / 1939 * (1 + 0.35 * np.sin(9 * x + 1) + 0.2 * np.sin(23 * x))
    q = s_ / e[None]
    m = np.clip(1.3 - np.abs(q), 0, 1)[..., None]
    src = np.clip((line[None] - (30 + 70 * np.clip(q + 1, 0, 2)) * w / 1939).astype(int), 0, h - 1)
    bent = A[src, np.arange(w)[None].repeat(h, 0)] * ga
    under = O.blur(np.repeat(U[np.clip((line + 7 * w / 1939).astype(int), 0, h - 1), np.arange(w)][None], 64, 0), max(2, 20 * w // 1939))[32][None]
    glint = np.clip(0.55 + 0.5 * np.sin(31 * x + 3 * np.sin(7 * x)) + 0.4 * np.sin(73 * x + 1), 0, 1.4)[None, :, None] ** 2
    edge = 0.42 * under + 0.10 * bent + np.exp(-((q + 0.35) / 0.30) ** 2)[..., None] * (0.35 * bent + glint * np.array([1.5, 0.95, 0.50]))
    img = img * (1 - m) + edge * m
    img = O.bloom(img, 0.13, 0.9)
    r2 = ((x[None] * 0.62) ** 2 + ((np.arange(h) / h * 2 - 1)[:, None] * 0.45) ** 2)[..., None]
    img = img * (1 - 0.42 * r2)
    out = O.agx(img, float(arg("--contrast", 1.0)), 1.24, float(arg("--gain", 1.0)))
    out = out + (np.random.default_rng(1).normal(0, 0.006, (h, w, 1)))
    p = os.path.join(OUT, arg("--out", "water_shot.png"))
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p)
    tgt = os.path.join(HERE, "..", "..", "Docs", "references", "earlier-studies", "Study-025-Drowned-Street-Split-Level.jpg")
    T_ = Image.open(tgt).convert("RGB").resize((w, h))
    S_ = Image.new("RGB", (w, 2 * h + 8))
    S_.paste(Image.open(p), (0, 0))
    S_.paste(T_, (0, h + 8))
    S_.save(p.replace(".png", "_beside_target.jpg"), quality=90)
    log("joined")


if __name__ == "__main__":
    half, job = (sys.argv[1:] + ["", ""])[:2]
    os.makedirs(OUT, exist_ok=True)
    if half == "join":
        join()
    elif job == "build":
        {"above": build_above, "under": build_under}[half]()
    else:
        render(half)

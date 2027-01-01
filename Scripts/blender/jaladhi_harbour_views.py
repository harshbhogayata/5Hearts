"""The six cameras on the harbour (jaladhi_harbour.py), the plan to set beside the aerial, and the measured checks.

Each picture opens the one saved town, adds the sea, the sky and the light for that hour, gives every object the lightest copy of itself
that still holds up from that lens (kits/detail.py), renders the light and each pixel's place in the world, and puts the air in afterwards.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import jaladhi_harbour as H  # noqa: E402
import jaladhi_water_shot as WS  # noqa: E402
import ocean as O  # noqa: E402

arg, log = WS.arg, WS.log
FACES = 6.0e6                  # the most faces one picture may hold on an 8 GB machine without a graphics card (see kits/detail.py); raise it with --faces


def places():
    return {k: (np.array(v) if isinstance(v, list) and v and isinstance(v[0], (int, float)) else v) for k, v in json.load(open(H.PLACES)).items()}


def az(a, b):
    """Degrees east of north from a to b."""
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


def along(p, deg, m, z=0.0):
    return np.array([p[0] + m * math.sin(math.radians(deg)), p[1] + m * math.cos(math.radians(deg)), (p[2] if len(p) > 2 else 0.0) + z])


def views(P):
    """Where each camera stands and what it looks at. Every number here comes from the places the build recorded, so moving the house or
    the steps moves the cameras with them. `needs` is what has to be in frame with no stone in the way (see check)."""
    home, loft = P["home"], P["loft"]
    hf = H.HOME_FACES
    line = [np.array(q) for q in P["steps_line"]]
    tread = lambda z: min(line, key=lambda q: abs(q[2] - z))       # the tread nearest a height over the sea  # noqa: E731
    mid, foot = tread(5.0), tread(0.8)
    down = -np.array([*P["steps_dir"], 0.0])                       # down the steps, toward the water
    side = np.array([down[1], -down[0], 0.0])
    north_of_steps = math.degrees(math.atan2(down[0], down[1]))
    e0, w0 = P["race_start"], P["race_end"]
    return {
        "01": dict(name="whole-harbour", eye=along((40, -200, 0), 139, 1700, 440), look=(60, -160, 80), fov=42, sea="wide", air=(1500.0, 90.0), gain=1.45, contrast=1.26,
                   note="high south-east, looking north-west",
                   needs=dict(raised_hand=P["raised_wrist"], dock=(-90, -310, 3.0), market=(80, -300, 16), home=P["home_roof"])),
        "02": dict(name="arrival", eye=along(home, hf - 14, 21.0, 1.35 - 3.0), look=along(home, hf + 90, 2.6, 1.3), fov=62, sea="near", air=(3500.0, 120.0), gain=1.55, bow=True,
                   note="skiff height, under the elbow",
                   needs=dict(door=P["home_door"] + [0, 0, 1.0], landing=P["home_moor"], ladder=P["home_ladder"] + [0, 0, 1.3], piling=P["home_piles"][2] if isinstance(P["home_piles"], list) else home)),
        "03": dict(name="home-from-the-bridge", eye=np.array(P["walk_home"][0]) + [-2.2, 0.6, 2.6], look=np.array(P["home_table"]) + [1.0, 1.6, 0.6], fov=52, sea="near", air=(3500.0, 120.0), gain=1.3,
                   note="reverse angle, along the upper bridge to her porch",
                   needs=dict(porch=P["home_bridge"] + [0, 0, 0.2], ladder=P["home_ladder"] + [0, 0, 1.0], table=P["home_table"] + [0, 0, 0.4], seats=np.array(P["home_seats"][0]) + [0, 0, 0.5])),
        "04": dict(name="market-steps", eye=mid + [0, 0, 1.62], look=along(mid, 38, 100, 2.0), fov=90, varun=True, sea="near", air=(3500.0, 120.0), gain=1.5,
                   note="from the water steps, looking north-east",
                   needs=dict(varun=P["revati"] - down * H.VARUN_AT + [0, 0, H.FOREDECK_Z], east_elbow=(612, -30, 50), home=P["home_roof"], tower=np.array([*H.TOWER, 90.0])), behind=dict(raised_hand=P["raised_wrist"])),
        "05": dict(name="race-underwater", eye=np.array([*(e0[:2] + (e0[:2] - w0[:2]) / np.linalg.norm(e0[:2] - w0[:2]) * 1.5), -1.6]), look=np.array([*w0[:2], -6.0]), fov=86, sea="under", gain=1.0,
                   note="just under the surface, along the old street to the Palm's thumb",
                   needs=dict(thumb=np.array([*w0[:2], -1.0]), road=np.array([*((e0[:2] + w0[:2]) / 2), -13.5]))),
        # down the steps and across the sheltered water to the middle king's shoulder: the town on its steps, the paper fish, the rafted
        # boats and their fires, and the same homes as picture 04 by their own light. The kings' stone closes the view, so no horizon.
        "06": dict(name="festival-evening", eye=tread(7.5) + side * 1.2 + [0, 0, 1.6], look=along(tread(0.4), north_of_steps + 3.0, 45.0, -9.9), fov=90, sea="near", air=(2200.0, 80.0), gain=2.6, night=True,
                   note="festival evening, from the steps", steps_az=north_of_steps,
                   needs=dict(revati=P["revati"] + [0, 0, 1.0]), absent=dict(black_ship=P["black_ship"] + [0, 0, 8], white_ship=P["white_ship"] + [0, 0, 10], horizon=True)),
        # not one of the six: the bottom of the same steps with the lens tilted up, so the Held Sea's crest can be compared at both heights
        # (Q-004). From down here one wide lens holds the boy on Revati's foredeck, both crowns and the taller crest with sky over it.
        "07": dict(name="held-sea-study", eye=foot + [0, 0, 1.62], look=along(foot, 20, 100, 44.0), fov=100, varun=True, sea="near", air=(3500.0, 120.0), gain=1.5,
                   note="from the bottom of the steps, tilted up"),
    }


# ---------------------------------------------------------------------------- camera, rays
def camera(name, eye, look, fov):
    import bpy
    import fh_common as fh
    c = fh.camera("shot_" + name, tuple(float(q) for q in eye), tuple(float(q) for q in look), 20)
    c.data.sensor_fit, c.data.angle = "HORIZONTAL", math.radians(fov)
    c.data.clip_start, c.data.clip_end = 0.05, 60000
    bpy.context.scene.camera = c
    bpy.context.view_layer.update()
    return c


def frame(eye, look, fov, w, h):
    """The lens as plain numbers: where it is, its right, up and forward, and half its width and height at one metre."""
    eye, look = np.asarray(eye, float), np.asarray(look, float)
    f = H.unit(look - eye)
    r = H.unit(np.cross(f, (0, 0, 1)))
    u = np.cross(r, f)
    t = math.tan(math.radians(fov) / 2)
    return eye, r, u, f, t, t * h / w


def rays(fr, w, h):
    eye, r, u, f, tx, ty = fr
    x = ((np.arange(w) + 0.5) / w * 2 - 1) * tx
    y = (1 - (np.arange(h) + 0.5) / h * 2) * ty
    X, Y = np.meshgrid(x, y)
    d = f + X[..., None] * r + Y[..., None] * u
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def project(fr, p):
    """A world place in the picture: (across, down) as shares of the frame from its top left, and whether it is in front and inside."""
    eye, r, u, f, tx, ty = fr
    v = np.asarray(p, float) - eye
    z = float(v @ f)
    if z <= 0.01:
        return None, None, False
    x, y = float(v @ r) / z / tx, float(v @ u) / z / ty
    return 0.5 + x / 2, 0.5 - y / 2, abs(x) <= 1 and abs(y) <= 1


# ---------------------------------------------------------------------------- the sea
def city_depth(x, y):
    """How far down the drowned city lies under any place: roofs 4 to 11 m, streets 14 m, the avenues 24 m. One older grid, turned 14
    degrees off the kings' and no longer straight, many of its blocks fallen in. It only shows through the shallows round the town: further
    out the water keeps its secret, so the plan is something you find, not a pattern laid over the sea."""
    a = math.radians(14.0)
    u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    u, v = u + 11 * np.sin(v / 67.0 + 1.3) + 7 * np.sin(u / 113.0), v + 9 * np.sin(u / 71.0 + 0.7) + 6 * np.sin(v / 97.0 + 2.1)
    bu, bv = 82.0, 124.0
    iu, iv = np.floor(u / bu), np.floor(v / bv)
    fu, fv = u - iu * bu, v - iv * bv
    hsh = np.sin(iu * 127.1 + iv * 311.7) * 43758.5453
    rnd = hsh - np.floor(hsh)
    r2 = (rnd * 7.3) % 1.0
    # inside a block: separate buildings, each with its own roof, and alleys between them, so the plan reads as a city and not as tiles
    lu_n, lv_n = 2 + (rnd * 3.7 % 1.0 > 0.5), 3 + np.floor(r2 * 2.99)
    su, sv = (bu - 14) / lu_n, (bv - 14) / lv_n
    lu, lv = np.floor(np.clip(fu - 14, 0, None) / su), np.floor(np.clip(fv - 14, 0, None) / sv)
    gu, gv = np.clip(fu - 14, 0, None) - lu * su, np.clip(fv - 14, 0, None) - lv * sv
    h2 = np.sin(iu * 127.1 + iv * 311.7 + lu * 74.7 + lv * 19.3) * 43758.5453
    r3 = h2 - np.floor(h2)
    r4 = (r3 * 5.9) % 1.0
    roof = np.where((rnd < 0.30) | (r3 < 0.22), 12.3 + 1.6 * r4, 4.5 + 6.5 * r4)       # three blocks in ten have fallen in, and one building in five elsewhere
    roof = np.where((np.minimum(gu, su - gu) < 2.2) | (np.minimum(gv, sv - gv) < 2.2), 13.4, roof)     # the alleys
    part = (fu - 14 > (bu - 14) * (0.35 + 0.5 * r2)) & (rnd > 0.55)                    # and many blocks are only part standing
    dep = np.where((fu < 14) | (fv < 14), 14.0, np.where(part, 13.0, roof))
    dep = np.where(((iu % 5 == 0) & (fu < 30)) | ((iv % 4 == 0) & (fv < 26)), 24.0, dep)
    seen = np.clip(1.15 - np.hypot(x - 40, y + 230) / 700.0, 0, 1) ** 1.5
    dep = 15.0 + (dep - 15.0) * seen
    edge = np.clip((np.abs(x) - 2500) / 500, 0, 1) + np.clip((-1100 - y) / 400, 0, 1) + np.clip((y - 2000) / 1300, 0, 1)
    return dep + 60 * np.clip(edge, 0, 1)


def wet_stone():
    """Points of the kings' stone at the waterline, for the foam."""
    import bpy
    import king_kit as K
    out = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("king"):
            v, _ = K.arrays(o)
            out.append(v[np.abs(v[:, 2]) < 2.2][:, :2])
    return np.concatenate(out) if out else np.zeros((0, 2))


def sea_wide(P):
    """The sea for the aerial: one sheet over the whole harbour, fine in the town and coarse to the horizon, with the swell on it, foam
    where it meets stone, wakes behind the boats under way, and how deep the drowned city lies under every point of it."""
    import bpy
    import king_kit as K
    from mathutils.kdtree import KDTree
    sea = O.Sea()
    out = lambda a, b, n: np.geomspace(a, b, n)  # noqa: E731
    xs = np.concatenate([-out(860, 60000, 26)[::-1], np.arange(-850, 851, 3.0), out(860, 60000, 26)])
    ys = np.concatenate([-out(810, 60000, 26)[::-1], np.arange(-800, 461, 3.0), out(470, 60000, 30)])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    cell = np.maximum(np.gradient(xs)[:, None], np.gradient(ys)[None, :]) * 2.2
    z, dx, dy = sea.at(X, Y, cell)
    v = np.stack([X + dx, Y + dy, z], -1)
    n = np.arange(X.size).reshape(X.shape)
    f = np.stack([n[:-1, :-1], n[1:, :-1], n[1:, 1:], n[:-1, 1:]], -1).reshape(-1, 4)
    ob = K.mesh_object("sea", v.reshape(-1, 3), f)
    q = v.reshape(-1, 3)
    shore = np.zeros(X.size, np.float32)
    st = wet_stone()
    if len(st):
        key = np.unique(np.round(st / 1.5).astype(int), axis=0) * 1.5
        kd = KDTree(len(key))
        for i, p in enumerate(key):
            kd.insert((p[0], p[1], 0), i)
        kd.balance()
        lo, hi = key.min(0) - 9, key.max(0) + 9
        for i in np.nonzero((q[:, 0] > lo[0]) & (q[:, 0] < hi[0]) & (q[:, 1] > lo[1]) & (q[:, 1] < hi[1]))[0]:
            shore[i] = max(0.0, 1 - kd.find((q[i, 0], q[i, 1], 0))[2] / 8.0)
    for wx, wy, yaw, k in P.get("wakes", []):                       # a narrow V and a churned line behind each boat under way
        m = (np.abs(q[:, 0] - wx) < 95) & (np.abs(q[:, 1] - wy) < 95)
        i = np.nonzero(m)[0]
        back = -((q[i, 0] - wx) * math.cos(yaw) + (q[i, 1] - wy) * math.sin(yaw))
        lat = np.abs(-(q[i, 0] - wx) * math.sin(yaw) + (q[i, 1] - wy) * math.cos(yaw))
        on = (back > 1) & (back < 90)
        arm = np.exp(-((lat - 0.34 * back) / (1.6 + 0.035 * back)) ** 2) * np.exp(-back / 55) * 1.5
        mid = np.exp(-(lat / (1.3 + 0.03 * back)) ** 2) * np.exp(-back / 30) * 1.2
        shore[i] = np.maximum(shore[i], (k * on * np.maximum(arm, mid)).astype(np.float32))
    ob.data.attributes.new("shore", "FLOAT", "POINT").data.foreach_set("value", np.clip(shore, 0, 1))
    ob.data.attributes.new("crest", "FLOAT", "POINT").data.foreach_set("value", (z / 0.25).astype(np.float32).ravel())
    us = np.load(os.path.join(H.OUT, "under_stone.npz"))
    gi = np.clip(np.searchsorted(us["x"], q[:, 0]) - 1, 0, len(us["x"]) - 2)
    gj = np.clip(np.searchsorted(us["y"], q[:, 1]) - 1, 0, len(us["y"]) - 2)
    inside = (q[:, 0] > us["x"][0]) & (q[:, 0] < us["x"][-1]) & (q[:, 1] > us["y"][0]) & (q[:, 1] < us["y"][-1])
    stone = np.where(inside, us["dep"][gj, gi], 80.0)
    depth = np.minimum(city_depth(q[:, 0], q[:, 1]), stone)
    ob.data.attributes.new("depth", "FLOAT", "POINT").data.foreach_set("value", np.clip(depth / 40.0, 0, 1).astype(np.float32))
    m = WS.sea_top(sea)
    t = m.node_tree
    at = t.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "depth"
    rp = t.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.070, 0.30, 0.26, 1)          # stone just under the surface: pale
    e[1].position, e[1].color = 1.0, (0.003, 0.032, 0.070, 1)        # the deep: blue
    # a roof 5 m down is only a little paler than the street 14 m down: the old plan is found by looking, it is not painted on the sea
    for pos, col in ((0.11, (0.026, 0.160, 0.168, 1)), (0.28, (0.014, 0.112, 0.142, 1)), (0.36, (0.009, 0.088, 0.126, 1)), (0.60, (0.005, 0.058, 0.102, 1))):
        k = e.new(pos)
        k.color = col
    t.links.new(at.outputs["Fac"], rp.inputs["Fac"])
    for nd in t.nodes:
        if nd.type in ("BSDF_DIFFUSE", "EMISSION") and nd.inputs["Color"].is_linked:
            t.links.new(rp.outputs["Color"], nd.inputs["Color"])
        if nd.type == "EMISSION":
            nd.inputs["Strength"].default_value = 0.95
    ob.data.materials.append(m)
    del bpy
    return ob


def sea_near(eye, look, glow=1.5, night=False):
    """The sea for a camera near the water: the December mesh of rings round the lens."""
    sea = O.Sea()
    WS.CAM, WS.TURN = np.array([eye[0], eye[1], 0.0]), az(eye, look)
    WS.EYE["above"] = float(eye[2])
    ob = WS.sea_mesh(sea, "above", wet_stone())
    dry_hulls(ob, eye, ("festival",) if night else ())
    ob.data.materials.append(dry_sea(WS.sea_top(sea)))
    for nd in ob.data.materials[0].node_tree.nodes:
        if nd.type == "EMISSION":
            nd.inputs["Strength"].default_value = glow
    return ob


# ---------------------------------------------------------------------------- light
def morning(V):
    """Sky, sun and the soft light of the open east, as in the December views, an hour after sunrise."""
    import bpy
    WS.SUN = dict(H.SUN)
    key = os.path.join(H.OUT, "sky_for.txt")
    dome = os.path.join(H.OUT, "sky_dome.npy")
    if not (os.path.exists(key) and open(key).read() == str(WS.SUN)):
        if os.path.exists(dome):
            os.remove(dome)
        open(key, "w").write(str(WS.SUN))
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("sun")]:
        bpy.data.objects.remove(o)
    WS.sky()
    t = bpy.context.scene.world.node_tree
    bg = t.nodes["Background"]
    bg.inputs["Strength"].default_value *= V.get("fill", 1.0)
    src = bg.inputs["Color"].links[0].from_socket
    mx = t.nodes.new("ShaderNodeVectorMath")
    mx.operation, mx.inputs[1].default_value = "MULTIPLY", (0.72, 1.30, 1.12)      # the marched dome is violet at this hour; a clean blue suits the town
    t.links.new(src, mx.inputs[0])
    t.links.new(mx.outputs[0], bg.inputs["Color"])
    lamps = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("sun")]
    lamps[0].data.color, lamps[0].data.energy = (1.0, 0.78, 0.52), 11.0
    lamps[1].data.color, lamps[1].data.energy = (0.62, 0.78, 1.0), 1.3
    for o in bpy.data.objects:                                       # lamps lit by day read as orange blobs from far off: only the festival lights them
        if o.type == "LIGHT" and o.name.startswith(("market_lamp", "mohan_lamp")):
            o.data.energy *= 0.12


def evening(V):
    """Festival night: the last blue in the sky, no sun, and the town lit by what it burns."""
    import bpy
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("sun")]:
        bpy.data.objects.remove(o)
    wo = bpy.data.worlds.new("jaladhi_dusk")
    bpy.context.scene.world = wo
    wo.use_nodes = True
    import jaladhi_look as L
    n = L.N(wo.node_tree)
    z = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["Generated"]}).outputs["Z"]
    wo.node_tree.links.new(n.ramp(n.math("MULTIPLY_ADD", z, 0.5, 0.5), (0.45, (0.020, 0.030, 0.060)), (0.56, (0.050, 0.070, 0.130)), (1.0, (0.012, 0.020, 0.050))), wo.node_tree.nodes["Background"].inputs["Color"])
    wo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
    WS.lamp((-0.35, 0.25, 0.9), 0.10, (0.55, 0.68, 1.0), 6.0)          # what is left of the sky, from overhead
    fest = bpy.data.collections.get("festival")
    if fest:
        fest.hide_render = False
    for m in bpy.data.materials:                                    # every lamp that is lit at night, brighter against the dark
        t = m.node_tree
        if not t:
            continue
        for nd in t.nodes:
            if nd.type == "BSDF_PRINCIPLED" and m.name == "M_TOWN_Paper":
                nd.inputs["Emission Strength"].default_value = 1.1           # paper, not a lamp: the flame shows through it
            elif nd.type == "BSDF_PRINCIPLED" and (m.name in ("JAL_Glow", "JAL_HomeLight") or "Glow" in m.name or "glow" in m.name or "Light" in m.name):
                s = nd.inputs["Emission Strength"]
                if s.is_linked:
                    mul = t.nodes.new("ShaderNodeMath")
                    mul.operation, mul.inputs[1].default_value = "MULTIPLY", 2.2
                    src = s.links[0].from_socket
                    t.links.new(src, mul.inputs[0])
                    t.links.new(mul.outputs[0], s)
                else:
                    s.default_value = max(s.default_value, 1.0) * 2.6
            if nd.type == "EMISSION" and "Sea" not in m.name:
                nd.inputs["Strength"].default_value *= 2.0
    from mathutils import Vector
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name.startswith("market_lamp"):
            o.data.energy *= 0.5
        if o.type == "LIGHT" and o.name.startswith("fest_fire"):
            o.data.energy *= 6.0
        if fest and o.name.startswith("lanterns") and fest in o.users_collection:     # each string of fish lights the stone under it
            for u in (2.5, 7.5):
                ld = bpy.data.lights.new("fest_string", "POINT")
                ld.energy, ld.color, ld.shadow_soft_size = 60.0, (1.0, 0.50, 0.18), 0.25
                lo = bpy.data.objects.new("fest_string", ld)
                lo.location = o.matrix_world @ Vector((u, 0.0, -0.75))
                fest.objects.link(lo)
    del V


# ---------------------------------------------------------------------------- render and finish
def shoot(tag, w, h, samples, places=True):
    """The lit picture and each pixel's place in the world, both as raw light (after WS.render, for any camera)."""
    import bpy
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising = "CPU", samples, True
    c.use_adaptive_sampling, c.adaptive_threshold = True, float(arg("--noise", 0.02))
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 5, 3, 2, 3, 24
    c.sample_clamp_indirect = 3.0
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    s = sc.render.image_settings
    s.file_format, s.color_mode, s.color_depth = "OPEN_EXR", "RGB", "32"
    sc.render.filepath = os.path.join(H.OUT, f"{tag}_light.exr")
    bpy.ops.render.render(write_still=True)
    log(tag, "light")
    if not places:
        return
    m = bpy.data.materials.new("PLACE")
    m.cycles.emission_sampling = "NONE"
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
        if ob.data and ob.name.startswith(("smoke", "gobo", "bubbles")):
            ob.hide_render = True
        if ob.type == "LIGHT":
            ob.hide_render = True
    c.samples, c.use_denoising, c.use_adaptive_sampling, c.pixel_filter_type = 1, False, False, "BOX"
    sc.render.filter_size = 0.01
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0
    for li in sc.world.node_tree.links[:]:
        if li.to_node.type == "BACKGROUND":
            sc.world.node_tree.links.remove(li)
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    sc.render.filepath = os.path.join(H.OUT, f"{tag}_place.exr")
    bpy.ops.render.render(write_still=True)
    log(tag, "places")


def air(tag, fr, w, h, V):
    """Haze that thickens toward the water and with distance, gold on the sun's side; the marched sky behind everything. The air is an even
    layer that thins with height, so the same sum holds for a lens on the water and a lens half a kilometre up."""
    import clouds
    rgb, raw = WS.read(os.path.join(H.OUT, f"{tag}_light.exr")), WS.read(os.path.join(H.OUT, f"{tag}_place.exr"))
    eye = fr[0]
    d = rays(fr, w, h)
    empty = raw.sum(-1) < 100
    pos = raw - 20000
    s = WS.sun_dir()
    if V.get("night"):
        up = np.clip(d[..., 2:], 0, 1)
        sky = np.array([0.050, 0.070, 0.130]) * (1 - up) ** 3 + np.array([0.012, 0.020, 0.050]) * (1 - (1 - up) ** 3) + 0 * d
        glow = np.array([0.030, 0.040, 0.075])
    else:
        S = clouds.Sky(s)
        k = max(1, w // 800)
        dd = d[::k, ::k].copy()
        dd[..., 2] = np.maximum(dd[..., 2], 0.003)
        dd /= np.linalg.norm(dd, axis=-1, keepdims=True)
        sky = WS.up2(O.blur(S.march(dd.reshape(-1, 3), int(arg("--clouds", 110))).reshape(dd.shape), 1), w, h)
        t = np.clip((d @ s) * 0.5 + 0.5, 0, 1)[..., None]
        glow = (np.array([0.36, 0.33, 0.50]) + np.array([1.05, 0.44, 0.16]) * t ** 9 + np.array([2.4, 1.15, 0.36]) * t ** 60) * 0.80
    L, Hh = V.get("air", (3500.0, 120.0))
    dist = np.where(empty, 60000.0, np.linalg.norm(pos - eye, axis=-1))
    z1 = np.where(empty, eye[2] + 60000.0 * d[..., 2], pos[..., 2])
    z0, z1 = max(eye[2], 0.0), np.maximum(z1, 0.0)
    dz = np.where(np.abs(z1 - z0) < 0.5, 0.5, z1 - z0)
    tau = dist / L * Hh / np.abs(dz) * np.abs(np.exp(-z0 / Hh) - np.exp(-z1 / Hh))
    tau = np.where(empty, 0.10, 1.0) * np.minimum(tau, 3.2)
    f = (1 - np.exp(-tau))[..., None]
    base = np.where(empty[..., None], sky, 1.25 * rgb)
    return base * (1 - f) + glow * f, empty, pos


def grade(img, empty, V, w, h, out):
    from PIL import Image
    if not V.get("night"):
        blue = np.clip((img[..., 2:] - img[..., :1]) / np.maximum(img[..., 2:], 1e-6) * 2.2, 0.42, 1)
        img = np.where(empty[..., None], img * (1 + np.array([-0.26, 0.40, 0.12]) * blue), img * [0.97, 1.02, 1.0])
    img = img * float(arg("--gain", V.get("gain", 1.5)))
    img = O.bloom(img, 0.12 if not V.get("night") else 0.22, 1.0)
    x = np.linspace(-1, 1, w)
    r2 = ((x[None] * 0.6) ** 2 + ((np.arange(h) / h * 2 - 1)[:, None] * 0.42) ** 2)[..., None]
    pic = O.agx(img * (1 - float(V.get("vignette", 0.34)) * r2), float(arg("--contrast", V.get("contrast", 1.18))), 1.10, 1.0)
    Image.fromarray((np.clip(pic + np.random.default_rng(1).normal(0, 0.004, (h, w, 1)), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
    log("finished", out)


def bow_under_us(eye, look, off=0.0):
    """The bow of the skiff we are sitting in, as Neela sees it rowing home. She is rowing past her door to her dock, so the bow points
    `off` degrees to the right of where she looks. (The kit's skiff carries a festival lantern on its pole: that waits for the festival.)"""
    import bpy
    import hero_boat as HB
    a = math.atan2(look[1] - eye[1], look[0] - eye[0]) - math.radians(off)
    e = bpy.data.objects.new("by_us", None)
    bpy.context.scene.collection.objects.link(e)
    f = np.array([math.cos(a), math.sin(a), 0])
    e.location, e.rotation_euler = (eye[0] + f[0] * 2.4, eye[1] + f[1] * 2.4, 0.17), (0.02, -0.03, a)
    for o in HB.build(bpy.context.scene.collection):
        if "lantern" in o.name:
            bpy.data.objects.remove(o)
        else:
            o.parent = e


def crew(P, night):
    """Revati's boat as Chapter 2 has it: the boy standing on her foredeck, where the steps can see him, and Revati on the rowing thwart.
    (A scene built before these places were settled has them further aft, under the roof: this puts them right without a rebuild. By the
    end of the festival he is asleep on the steps, so at night the boy in the boat is left out.)"""
    import bpy
    d = np.array([*P["steps_dir"], 0.0])
    s = np.array([d[1], -d[0], 0.0])
    rv = np.array([P["revati"][0], P["revati"][1], 0.0])
    v, r = bpy.data.objects.get("char_varun_boat"), bpy.data.objects.get("char_revati")
    if v:
        v.location, v.hide_render = (rv + d * H.VARUN_AT + [0, 0, H.FOREDECK_Z]).tolist(), bool(night)
    if r:
        r.location = (rv + d * H.REVATI_AT[0] + s * H.REVATI_AT[1] + [0, 0, H.REVATI_AT[2]]).tolist()


def dry_hulls(ob, eye, shown=(), reach=120.0):
    """The sea is one sheet, so it runs straight through every boat and fills it. For each small hull near the lens, every point of the
    sheet is told how far inside that hull's waterline it lies (metres, negative outside), and dry_sea() then leaves the sheet out
    wherever that is above zero. The line falls on the hull's skin however coarse the sheet is there, and nothing else about the water
    changes. shown: collections that are hidden in the file but will be in this picture (the festival's rafted boats)."""
    import bpy
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    inside_by = np.full(len(co), -1.0, np.float32)
    shapes, done = {}, 0
    for o in bpy.data.objects:
        c = o.instance_collection
        if c is None or o.hide_render or any(q.hide_render and q.name not in shown for q in o.users_collection) or math.hypot(o.location[0] - eye[0], o.location[1] - eye[1]) > reach:
            continue
        if o.location[2] > 0.15:                                    # hauled out on a cradle: no sea in it to begin with
            continue
        if c.name not in shapes:                                    # the hull's outline where the sea meets it, once for each kind of boat
            hull = next((q for q in c.all_objects if q.type == "MESH" and q.name.endswith("_hull")), None)
            shapes[c.name] = None
            if hull is not None:
                m = hull.data
                v = np.empty(len(m.vertices) * 3, np.float32)
                m.vertices.foreach_get("co", v)
                v = (np.array(hull.matrix_world) @ np.column_stack([v.reshape(-1, 3), np.ones(len(m.vertices))]).T).T[:, :3]
                e = np.empty(len(m.edges) * 2, np.int32)
                m.edges.foreach_get("vertices", e)
                a, b = v[e[0::2]], v[e[1::2]]
                cross = (a[:, 2] * b[:, 2] < 0)
                if cross.sum() >= 12 and v[:, 0].max() - v[:, 0].min() < 16:
                    t = (a[cross, 2] / (a[cross, 2] - b[cross, 2]))[:, None]
                    w = a[cross] + (b[cross] - a[cross]) * t
                    bins = np.linspace(w[:, 0].min(), w[:, 0].max(), 33)
                    k = np.clip(np.digitize(w[:, 0], bins) - 1, 0, 31)
                    half = np.array([np.abs(w[k == i, 1]).max() if (k == i).any() else np.nan for i in range(32)])
                    mid = (bins[:-1] + bins[1:]) / 2
                    ok = ~np.isnan(half)
                    shapes[c.name] = (mid[ok], half[ok], float(w[:, 0].min()), float(w[:, 0].max()))
        sh = shapes[c.name]
        if sh is None:
            continue
        inv = np.linalg.inv(np.array(o.matrix_world))
        near = np.nonzero((np.abs(co[:, 0] - o.location[0]) < 9) & (np.abs(co[:, 1] - o.location[1]) < 9))[0]
        q = co[near] @ inv[:3, :3].T + inv[:3, 3]
        d = np.minimum(np.interp(q[:, 0], sh[0], sh[1]) - np.abs(q[:, 1]), np.minimum(q[:, 0] - sh[2], sh[3] - q[:, 0])) * float(o.scale[0])
        inside_by[near] = np.maximum(inside_by[near], np.clip(d, -1, 1))
        done += int((d > 0).any())
    me.attributes.new("hull", "FLOAT", "POINT").data.foreach_set("value", inside_by)
    log("dry hulls", done)


def dry_sea(m):
    """Leave the sea's surface out wherever dry_hulls() found it inside a hull."""
    t = m.node_tree
    out = next(nd for nd in t.nodes if nd.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket
    at = t.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "hull"
    gt = t.nodes.new("ShaderNodeMath")
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.0
    clear, mix = t.nodes.new("ShaderNodeBsdfTransparent"), t.nodes.new("ShaderNodeMixShader")
    t.links.new(at.outputs["Fac"], gt.inputs[0])
    t.links.new(gt.outputs[0], mix.inputs[0])
    t.links.new(src, mix.inputs[1])
    t.links.new(clear.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    return m


def view():
    import bpy
    import detail
    n = sys.argv[2]
    P = places()
    V = views(P)[n]
    w, h = (int(q) for q in arg("--size", "1600x900").split("x"))
    tag = f"v{n}"
    out = os.path.join(H.OUT, f"{n}-{V['name']}.png")
    if "--cam" in sys.argv:                                       # try another lens: ex,ey,ez,lx,ly,lz,fov
        q = [float(v) for v in arg("--cam").split(",")]
        V.update(eye=np.array(q[:3]), look=np.array(q[3:6]), fov=q[6])
    fr = frame(V["eye"], V["look"], V["fov"], w, h)
    json.dump(dict(eye=list(map(float, V["eye"])), look=list(map(float, V["look"])), fov=V["fov"], size=[w, h]), open(os.path.join(H.OUT, f"{tag}_camera.json"), "w"))
    if V["sea"] == "under":
        return under(n, V, P, w, h, out)
    if "--finish" not in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=H.BLEND)
        log("open")
        if V.get("bow"):
            bow_under_us(V["eye"], V["look"], 25.0)
        crew(P, V.get("night"))
        sea_wide(P) if V["sea"] == "wide" else sea_near(V["eye"], V["look"], 1.5 if not V.get("night") else 0.25, bool(V.get("night")))
        log("sea")
        evening(V) if V.get("night") else morning(V)
        cam = camera(n, V["eye"], V["look"], V["fov"])
        bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = w, h
        detail.fit(cam, w, log, float(arg("--detail", detail.EDGE_PX)), faces=float(arg("--faces", FACES)))
        shoot(tag, w, h, int(arg("--samples", 40 if not V.get("night") else 96)))
    else:
        WS.SUN = dict(H.SUN)
    img, empty, pos = air(tag, fr, w, h, V)
    grade(img, empty, V, w, h, out)


def under(n, V, P, w, h, out):
    """The race: the December water method (jaladhi_water_shot.py, the half below), pointed along the old street. Only what is within
    sight through water is kept, which is little: the hands, the street, the bridge, the boats overhead."""
    import bpy
    import detail
    from mathutils import Vector
    import jaladhi_look as L
    eye, look = np.asarray(V["eye"], float), np.asarray(V["look"], float)
    WS.CAM, WS.TURN, WS.HFOV = np.array([eye[0], eye[1], 0.0]), az(eye, look), float(V["fov"])
    WS.EYE["under"], WS.HORIZON["under"] = float(eye[2]), float(arg("--horizon", 0.54))
    WS.SUN = dict(H.SUN)
    if "--finish" not in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=H.BLEND)
        mid = (P["race_start"][:2] + P["race_end"][:2]) / 2
        for o in list(bpy.data.objects):                            # water hides everything past a couple of hundred metres
            keep = o.name.startswith(("king2_palm", "king2_market", "king2_sleeve", "king2_terraces"))
            if not keep and (o.name.startswith("king") or math.hypot(o.matrix_world.translation[0] - mid[0], o.matrix_world.translation[1] - mid[1]) > 170):
                bpy.data.objects.remove(o)
        for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
            bpy.data.objects.remove(o)
        log("open, kept", len(bpy.data.objects))
        sea = O.Sea()
        WS.ripple_image(sea)
        ob = WS.sea_mesh(sea, "under", np.zeros((0, 2)))
        m = WS.under_top()
        t = m.node_tree                                             # let the lens see up through the window of sky: the bridge and the hulls stand dark against it
        outn = next(nd for nd in t.nodes if nd.type == "OUTPUT_MATERIAL")
        src = outn.inputs[0].links[0].from_socket
        mixn = t.nodes.new("ShaderNodeMixShader")
        tr = t.nodes.new("ShaderNodeBsdfTransparent")
        lp = t.nodes.new("ShaderNodeLightPath")
        gm = t.nodes.new("ShaderNodeNewGeometry")
        dot = t.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        t.links.new(gm.outputs["Incoming"], dot.inputs[0])
        dot.inputs[1].default_value = (0, 0, -1)
        rmp = t.nodes.new("ShaderNodeMapRange")
        rmp.inputs[1].default_value, rmp.inputs[2].default_value, rmp.inputs[3].default_value, rmp.inputs[4].default_value = 0.62, 0.80, 0.0, 0.62
        t.links.new(dot.outputs["Value"], rmp.inputs[0])
        mul = t.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        t.links.new(rmp.outputs[0], mul.inputs[0])
        t.links.new(lp.outputs["Is Camera Ray"], mul.inputs[1])
        t.links.new(mul.outputs[0], mixn.inputs[0])
        t.links.new(src, mixn.inputs[1])
        t.links.new(tr.outputs[0], mixn.inputs[2])
        t.links.new(mixn.outputs[0], outn.inputs[0])
        ob.data.materials.append(m)
        WS.gobo()
        for mm in bpy.data.materials:                               # the net of light is real here, so the painted one goes
            if mm.name.startswith(("JAL_RaceDrowned", "JAL_RacePaving")):
                mm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0, 0, 0, 1)
        sc = bpy.context.scene
        wo = bpy.data.worlds.new("under")
        sc.world = wo
        wo.use_nodes = True
        n_ = L.N(wo.node_tree)
        z = n_("ShaderNodeSeparateXYZ", {0: n_("ShaderNodeTexCoord").outputs["Generated"]}).outputs["Z"]
        wo.node_tree.links.new(n_.ramp(n_.math("MULTIPLY_ADD", z, 0.5, 0.5), (0.0, (0.008, 0.045, 0.065)), (0.5, (0.04, 0.17, 0.21)), (1.0, (0.30, 0.55, 0.58))), wo.node_tree.nodes["Background"].inputs["Color"])
        ob.visible_diffuse = False
        WS.lamp(O.refracted(WS.sun_dir(under=True)), 62.0, (1.0, 0.82, 0.52), 0.4)
        cam = WS.camera("under", w, h)
        sc.render.resolution_x, sc.render.resolution_y = w, h
        detail.fit(cam, w, log, float(arg("--detail", detail.EDGE_PX)), faces=float(arg("--faces", FACES)))
        bpy.context.view_layer.update()
        ob.hide_set(True)
        bpy.data.objects["gobo"].hide_set(True)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        s = O.refracted(WS.sun_dir(shafts=True))
        g = 80
        gx, gy = np.linspace(eye[0] - 150, eye[0] + 70, g), np.linspace(eye[1] - 110, eye[1] + 110, g)
        dep = np.full((g, g), -60.0, np.float32)
        for i in range(g):
            for j in range(g):
                ok, p, *_ = sc.ray_cast(dg, Vector((gx[i], gy[j], -0.05)), Vector(-s), distance=120)
                if ok:
                    dep[i, j] = p.z
        np.savez(os.path.join(H.OUT, "beams.npz"), dep=dep, x=gx[[0, -1]], y=gy[[0, -1]])
        ob.hide_set(False)
        bpy.data.objects["gobo"].hide_set(False)
        log("beams")
        WS.render("under", load=False)
    from PIL import Image
    U = WS.finish_under(w, h) * np.array([1.0, 0.93, 1.03])
    img = O.bloom(U * float(arg("--gain", V.get("gain", 1.0))), 0.13, 0.9)
    x = np.linspace(-1, 1, w)
    r2 = ((x[None] * 0.62) ** 2 + ((np.arange(h) / h * 2 - 1)[:, None] * 0.45) ** 2)[..., None]
    pic = O.agx(img * (1 - 0.40 * r2), float(arg("--contrast", 1.0)), 1.24, 1.0)
    Image.fromarray((np.clip(pic + np.random.default_rng(1).normal(0, 0.006, (h, w, 1)), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
    log("finished", out)
    del n


def held_sea():
    """FX-26 / Q-004: picture 04 again with the Held Sea drawn in at its existing 900 m and at the proposed 2,100 m, for the owner to choose
    by eye. The wall is worked out pixel by pixel from the ring (centre and tower from jaladhi_constants.py) and only drawn where nothing
    in the town stands in front of it, so the two pictures differ in the wall's height and in nothing else."""
    from PIL import Image, ImageDraw
    import jaladhi_constants as J
    cam = json.load(open(os.path.join(H.OUT, "v07_camera.json")))
    w, h = cam["size"]
    fr = frame(cam["eye"], cam["look"], cam["fov"], w, h)
    d, eye = rays(fr, w, h), fr[0]
    raw = WS.read(os.path.join(H.OUT, "v07_place.exr"))
    empty = raw.sum(-1) < 100
    dist = np.where(empty, 1e9, np.linalg.norm(raw - 20000 - eye, axis=-1))
    base = np.asarray(Image.open(os.path.join(H.OUT, "07-held-sea-study.png")).convert("RGB"), float) / 255
    c, tower = np.array(J.HELD_SEA_CENTER, float), np.array(J.HELD_SEA_TOWER, float)
    R = float(np.linalg.norm(tower - c))
    o = eye[:2] - c
    a, b = (d[..., :2] ** 2).sum(-1), (d[..., :2] * o).sum(-1)
    t = (-b + np.sqrt(np.maximum(b * b - a * (o @ o - R * R), 0))) / np.maximum(a, 1e-9)
    zw = eye[2] + t * d[..., 2]
    bearing = np.arctan2(d[..., 0], d[..., 1])
    thin = np.exp(-((bearing - math.atan2(tower[0] - eye[0], tower[1] - eye[1])) / 0.20) ** 2)      # the near shoulder, where the tower stands in it
    made = []
    for crest, label in ((900, "Held Sea crest 900 m · existing (FX-26)"), (2100, "Held Sea crest 2,100 m · proposed for the larger kings (Q-004)")):
        vis = ((zw >= 0) & (zw <= crest) & (dist > t * np.linalg.norm(d, axis=-1)))[..., None]
        k = np.clip(zw / crest, 0, 1)[..., None]
        col = np.array([0.035, 0.30, 0.37]) * (1 - k ** 1.4) + np.array([0.30, 0.74, 0.72]) * k ** 1.4
        col = col + thin[..., None] * np.array([0.16, 0.14, 0.10]) * k
        edge = np.exp(-((crest - zw) / (crest * 0.004)) ** 2)[..., None] * 0.45                      # a still, clean edge, with sky above it
        alpha = (0.95 - 0.30 * thin[..., None] * k - 0.18 * k ** 3) * vis
        img = base * (1 - alpha) + np.clip(col + edge, 0, 1) * alpha
        img = np.where(vis, img, img * 1.0)
        im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, h - 34, w, h], fill=(8, 18, 24))
        dr.text((14, h - 26), label + " · drawn over a frame from the bottom of the steps, lens tilted up. Not a render of the effect", fill=(235, 240, 240))
        p = os.path.join(H.OUT, f"held-sea-{crest}.png")
        im.save(p)
        made.append(im)
        log("held sea", crest, "covers", round(float(vis.mean()) * 100), "% of the frame")
    both = Image.new("RGB", (w, 2 * h + 6), (8, 18, 24))
    both.paste(made[0], (0, 0))
    both.paste(made[1], (0, h + 6))
    both.save(os.path.join(H.OUT, "held-sea-compared.jpg"), quality=90)


def sheet():
    """The six pictures on one sheet, numbered as in the plan, for reviewing on a phone."""
    from PIL import Image, ImageDraw
    P = places()
    V = views(P)
    tw, th, pad, bar = 960, 540, 8, 30
    im = Image.new("RGB", (2 * tw + 3 * pad, 3 * (th + bar) + 4 * pad), (14, 20, 24))
    dr = ImageDraw.Draw(im)
    for i, (n, v) in enumerate(list(V.items())[:6]):
        p = os.path.join(H.OUT, f"{n}-{v['name']}.png")
        x, y = pad + (i % 2) * (tw + pad), pad + (i // 2) * (th + bar + pad)
        if os.path.exists(p):
            im.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        dr.text((x + 6, y + th + 8), f"{n} · {v['name'].replace('-', ' ')} · {v['note']}", fill=(230, 236, 236))
    im.save(os.path.join(H.OUT, "harbour-six-views.jpg"), quality=90)
    log("sheet")


def check():
    import jaladhi_harbour_check as K
    K.run()

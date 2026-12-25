"""Other views of the bigger Jaladhi, from the harbour half that jaladhi_water_shot.py builds and saves.

    python3 Scripts/blender/jaladhi_water_shot.py above build         # once: the kings, the town, the market
    python3 Scripts/blender/jaladhi_views.py kings|market [--size 1455x818] [--samples 40] [--cam x,y,z,azimuth,horizon,fov]

Output: Renders/blender/world/jaladhi/views/<view>.png (not in Git).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import jaladhi_water_shot as WS  # noqa: E402
import ocean as O  # noqa: E402

arg, log = WS.arg, WS.log
SRC = os.path.join(WS.OUT, "water_shot_above.blend")
VIEWS = {  # where the lens is, which way it looks (degrees east of north), where the horizon sits (share of the height from the bottom), how wide it sees; the sun
    "kings": dict(cam=(172.0, -262.0, 1.35), turn=-3.0, horizon=0.12, fov=84.0, sun=(19.0, 118.0), air=1.0, ga=1.5, mist=0.42),
    "market": dict(cam=(50.5, -302.2, 22.4), street=(48.0, -302.5, 20.5, 84.0), turn=79.0, horizon=0.36, fov=74.0, sun=(13.0, 212.0), air=0.6, ga=1.75, fill=1.5),
}


def main(view):
    import bpy
    from PIL import Image
    V = dict(VIEWS[view])
    if "--cam" in sys.argv:
        x, y, z, t, hz, f = (float(q) for q in arg("--cam").split(","))
        V.update(cam=(x, y, z), turn=t, horizon=hz, fov=f)
    WS.CAM, WS.EYE["above"] = np.array([V["cam"][0], V["cam"][1], 0.0]), V["cam"][2]
    WS.TURN, WS.HFOV, WS.HORIZON["above"] = V["turn"], V["fov"], V["horizon"]
    WS.SUN = dict(elevation=V["sun"][0], azimuth=V["sun"][1])
    w, h = (int(q) for q in arg("--size", "1455x818").split("x"))
    out = os.path.join(WS.OUT, "views", view)
    os.makedirs(out, exist_ok=True)
    WS.OUT = out
    if "--finish" not in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=SRC)
        log("open")
        for o in list(bpy.data.objects):
            if o.type == "LIGHT" and o.name.startswith("sun") or o.name == "sea":
                bpy.data.objects.remove(o)
        dome = os.path.join(out, "sky_dome.npy")
        key = os.path.join(out, "sky_for.txt")
        if not (os.path.exists(key) and open(key).read() == str(V["sun"])):
            if os.path.exists(dome):
                os.remove(dome)
            open(key, "w").write(str(V["sun"]))
        sea = O.Sea()
        ob = WS.sea_mesh(sea, "above", np.zeros((0, 2)))
        ob.data.materials.append(WS.sea_top(sea))
        for nd in ob.data.materials[0].node_tree.nodes:
            if nd.type == "EMISSION":
                nd.inputs["Strength"].default_value = 1.5
        WS.sky()
        t = bpy.context.scene.world.node_tree
        bg = t.nodes["Background"]
        bg.inputs["Strength"].default_value *= V.get("fill", 1.0)
        src = bg.inputs["Color"].links[0].from_socket
        mx = t.nodes.new("ShaderNodeVectorMath")
        mx.operation, mx.inputs[1].default_value = "MULTIPLY", (0.72, 1.36, 1.14)
        t.links.new(src, mx.inputs[0])
        t.links.new(mx.outputs[0], bg.inputs["Color"])
        lamps = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("sun")]
        lamps[0].data.color, lamps[0].data.energy = (1.0, 0.76, 0.50), 11.0
        lamps[1].data.color, lamps[1].data.energy = (0.62, 0.78, 1.0), 1.3
        if V.get("stand"):                                    # eye height above whatever stone or deck is there
            from mathutils import Vector
            dg = bpy.context.evaluated_depsgraph_get()
            ok, p_, *_ = bpy.context.scene.ray_cast(dg, Vector(V["cam"]), Vector((0, 0, -1)), distance=60)
            WS.EYE["above"] = (p_.z if ok else V["cam"][2] - 1.7) + 1.7
            log("eye", round(WS.EYE["above"], 1))
        if view in EXTRA:
            EXTRA[view](bpy, V)
        log("set")
        WS.render("above", load=False)
    img = WS.finish_above(w, h) * float(arg("--ga", V["ga"]))
    place = WS.read(os.path.join(out, "ws_above_place.exr"))
    top = place.sum(-1) < 100
    blue = np.clip((img[..., 2:] - img[..., :1]) / np.maximum(img[..., 2:], 1e-6) * 2.2, 0.42, 1)             # open sky only: clouds keep the sun's own colour
    img = np.where(top[..., None], img * (1 + np.array([-0.26, 0.40, 0.12]) * blue), img * [0.97, 1.02, 1.0])
    wet = np.clip((0.55 - np.abs(place[..., 2] - 20000)) / 0.4, 0, 1)[..., None] * (~top[..., None])           # low to the water it only mirrors stone: give it back its own green
    img = img * (1 - wet) + img * wet * [0.62, 1.06, 1.16]
    if V.get("mist"):                                                           # morning mist lying on the water between us and the town
        far = np.linalg.norm(place - 20000 - [*V["cam"][:2], WS.EYE["above"]], axis=-1)
        m = V["mist"] * (1 - np.exp(-np.maximum(far - 40, 0) / 220)) * np.exp(-np.maximum(place[..., 2] - 20000, 0) / 38) * ~top
        img = img * (1 - m[..., None]) + np.array([0.60, 0.56, 0.52]) * m[..., None] * float(arg("--mistlight", 1.0))
    img = O.bloom(img, 0.12, 1.0)
    x = np.linspace(-1, 1, w)
    r2 = ((x[None] * 0.6) ** 2 + ((np.arange(h) / h * 2 - 1)[:, None] * 0.42) ** 2)[..., None]
    pic = O.agx(img * (1 - 0.40 * r2), float(arg("--contrast", 1.2)), 1.10, float(arg("--gain", 1.0)))
    p = os.path.join(out, "..", arg("--out", view + ".png"))
    Image.fromarray((np.clip(pic + np.random.default_rng(1).normal(0, 0.005, (h, w, 1)), 0, 1) * 255 + 0.5).astype(np.uint8)).save(p)
    log("finished", p)


def boat_under_us(bpy, V):
    """The bow of the boat we're sitting in, and the one ahead of us."""
    import hero_boat as HB
    SIT = [m for m in bpy.data.meshes if m.name.startswith("jaladhi_") and "_sit" in m.name]
    a = math.radians(V["turn"])
    f, r = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0])
    for k, (ahead, side, yaw) in enumerate(((9.5, -3.4, 60), (34, 9, 20), (62, -20, 75))):
        e = bpy.data.objects.new(f"by_us{k}", None)
        bpy.context.scene.collection.objects.link(e)
        p = WS.CAM + f * ahead + r * side
        e.location, e.rotation_euler = (p[0], p[1], 0.17), (0.03, -0.02, math.radians(90 - V["turn"] + yaw))
        for o in HB.build(bpy.context.scene.collection):
            o.parent = e
        for n, (x, turn) in enumerate(((-0.45, 90), (-1.85, 90)) if k == 0 else ((-0.45, 90),)):      # on the thwarts, looking where they're going
            o = bpy.data.objects.new("by_us_folk", SIT[(k + n) % len(SIT)])
            bpy.context.scene.collection.objects.link(o)
            o.location, o.rotation_euler, o.parent = (x, 0, -0.10), (0, 0, math.radians(turn)), e


def bazaar(bpy, V):
    """The plank street through the cupped hand, in place of the old decks and canopies that stood in its way."""
    import dressed as DR
    import homes_make as M
    import jaladhi_bazaar as JB
    a = math.radians(V["street"][3])
    at, f = np.array(V["street"][:3]), np.array([math.sin(a), math.cos(a)])
    for o in list(bpy.data.objects):
        if any(c.name.startswith(("market", "homes", "folk", "life", "town")) for c in o.users_collection) or o.name.startswith(("bigtent", "bigdeck", "stall", "awning", "house", "folk", "lanterns", "bunting", "market_lamp")):
            q = np.array(o.matrix_world.translation[:2]) - at[:2]
            w, u = q @ f, abs(q @ [f[1], -f[0]])
            if -9 < w < 58 and u < 17 and o.location.z > 8:
                bpy.data.objects.remove(o)
    cast = DR.crowd("jaladhi", os.path.join(WS.OUT, "..", "..", "folk.blend"), None)
    mats = M.surfaces("JALB")

    def put(root, p, yaw, r, up):
        o = bpy.data.objects.new("bazaar_home", bpy.data.meshes[HOMES[int(r.integers(len(HOMES)))]])
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.parent = [float(q) for q in p], (0, 0, float(yaw)), root
    HOMES = sorted({o.data.name for o in bpy.data.objects if o.name.startswith("house") and o.data and "s" in o.name.split(".")[0][5:]})
    JB.street(mats, cast, at.tolist(), math.radians(-V["street"][3]), 50.0, 7, put)


EXTRA = {"kings": boat_under_us, "market": bazaar}

if __name__ == "__main__":
    main(sys.argv[1])

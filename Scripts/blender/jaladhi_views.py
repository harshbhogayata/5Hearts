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
    "kings": dict(cam=(172.0, -262.0, 1.35), turn=-3.0, horizon=0.12, fov=84.0, sun=(19.0, 118.0), air=1.0, ga=1.5),
    "market": dict(cam=(94.0, -360.0, 27.0), turn=-9.0, horizon=0.50, fov=64.0, sun=(16.0, 128.0), air=0.6, ga=1.6),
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
    out = os.path.join(WS.OUT, "views")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=SRC)
    log("open")
    WS.OUT = out
    if "--finish" not in sys.argv:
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
        src = bg.inputs["Color"].links[0].from_socket
        mx = t.nodes.new("ShaderNodeVectorMath")
        mx.operation, mx.inputs[1].default_value = "MULTIPLY", (0.68, 1.12, 1.04)
        t.links.new(src, mx.inputs[0])
        t.links.new(mx.outputs[0], bg.inputs["Color"])
        lamps = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("sun")]
        lamps[0].data.color, lamps[0].data.energy = (1.0, 0.76, 0.50), 11.0
        lamps[1].data.color, lamps[1].data.energy = (0.62, 0.78, 1.0), 1.3
        if view in EXTRA:
            EXTRA[view](bpy, V)
        log("set")
        WS.render("above", load=False)
    img = WS.finish_above(w, h) * float(arg("--ga", V["ga"]))
    top = WS.read(os.path.join(out, "ws_above_place.exr")).sum(-1) < 100
    img = np.where(top[..., None], img * [0.68, 1.16, 1.06], img * [0.96, 1.0, 1.0])
    img = O.bloom(img, 0.12, 1.0)
    x = np.linspace(-1, 1, w)
    r2 = ((x[None] * 0.6) ** 2 + ((np.arange(h) / h * 2 - 1)[:, None] * 0.42) ** 2)[..., None]
    pic = O.agx(img * (1 - 0.40 * r2), float(arg("--contrast", 1.2)), 1.10, float(arg("--gain", 1.0)))
    p = os.path.join(out, arg("--out", view + ".png"))
    Image.fromarray((np.clip(pic + np.random.default_rng(1).normal(0, 0.005, (h, w, 1)), 0, 1) * 255 + 0.5).astype(np.uint8)).save(p)
    log("finished", p)


def boat_under_us(bpy, V):
    """The bow of the boat we're sitting in, and the one ahead of us."""
    import hero_boat as HB
    a = math.radians(V["turn"])
    f, r = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0])
    for k, (ahead, side, yaw) in enumerate(((9.5, -3.4, 60), (34, 9, 20), (62, -20, 75))):
        e = bpy.data.objects.new(f"by_us{k}", None)
        bpy.context.scene.collection.objects.link(e)
        p = WS.CAM + f * ahead + r * side
        e.location, e.rotation_euler = (p[0], p[1], 0.17), (0.03, -0.02, math.radians(90 - V["turn"] + yaw))
        for o in HB.build(bpy.context.scene.collection):
            o.parent = e


EXTRA = {"kings": boat_under_us}

if __name__ == "__main__":
    main(sys.argv[1])

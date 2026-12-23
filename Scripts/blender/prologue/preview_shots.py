"""Small, quick pictures of the prologue's cameras in Blender, to check framing before using the graphics machine.

    python3 Scripts/blender/prologue/preview_shots.py                     # every camera
    python3 Scripts/blender/prologue/preview_shots.py Cam_King Cam_A2     # some of them
Pictures go to Renders/blender/shots/. The light is only a stand-in; Unreal's is the real one.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("..", "../kits", "../.."):
    sys.path.insert(0, os.path.join(HERE, d))
import bpy  # noqa: E402
import machine_kit as mk  # noqa: E402
import machine_layout as ml  # noqa: E402
import city_kit as ck  # noqa: E402
import mahanagar_old_kit as old  # noqa: E402
import people_kit as pk  # noqa: E402
import prologue_layout as pl  # noqa: E402
import prologue_shots as ps  # noqa: E402
from fh_common import OUT, reset_scene  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

DIR = os.path.join(OUT, "shots")


def flat(name, col, rough=0.8, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    if emit:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), emit
    return m


def main():
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    sc = bpy.context.scene
    stone = [flat(n, c, r, m) for n, c, r, m in zip(old.NAMES, ((.48, .46, .43), (.36, .34, .32), (.7, .46, .16), (.03, .027, .025), (.2, .12, .06), (.42, .40, .38), (.17, .10, .05),
                                                               (.55, .52, .48), (.46, .43, .39), (.40, .33, .25), (.12, .075, .045)),
                                                   (.8, .88, .4, .9, .46, .5, .85, .8, .9, .95, .8), (0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0))]
    stone.append(flat("M_MO_LimestonePlain", (.48, .46, .43)))
    mach = mk.materials()
    fbx = {}
    pieces = {n: fn().build(n, stone, 0) for n, fn in old.PIECES.items()}
    pieces.update({n: fn().build(n, mach, 0) for n, fn in mk.PIECES.items()})
    pieces.update({n: fn().build(n, stone, 0) for n, fn in ck.PIECES.items()})
    people = os.path.join(OUT, "people_kit")
    for f in sorted(os.listdir(people)):
        if f.endswith(".fbx"):
            before = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=os.path.join(people, f))
            o = (set(bpy.data.objects) - before).pop()
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            pieces[f[:-4]] = o
    fbx.update(pieces)
    for o in pieces.values():
        o.hide_render = True
    groups = {"machine": [], "strike": [], "doors": []}

    def put(p, group=None):
        o = bpy.data.objects.new(p["mesh"] + "_i", fbx[p["mesh"]].data)
        o.location = (p["x"], p["y"], p["z"])
        o.rotation_euler.z = math.radians(p["yaw"])
        o.scale = (p.get("scale", 1),) * 3
        sc.collection.objects.link(o)
        if group:
            groups[group].append(o)
        return o

    for p in pl.layout() + pl.clutter() + pl.crowd() + ps.cast():
        put(p, "doors" if "Door_" in p["mesh"] else None)
    for p in ml.crew():
        put(p, "machine")
    for g, m in zip(ml.RINGS, ml.poses()):
        put(dict(mesh="SM_MA_" + g["name"], x=0, y=0, z=0, yaw=0), "machine").matrix_world = Matrix.Translation((0, 0, ml.Z0)) @ Matrix(m).to_4x4()
    for n in ("Legs", "Shaft", "Lifts"):
        put(dict(mesh="SM_MA_" + n, x=0, y=0, z=0, yaw=0), "machine")
    needle = put(dict(mesh="SM_MA_Needle", x=0, y=0, z=0, yaw=0), "machine")
    b = put(dict(mesh="SM_MA_Beam", x=0, y=0, z=0, yaw=0), "strike")
    b.visible_shadow = needle.visible_shadow = False                         # the light sits inside the needle's point
    l = bpy.data.lights.new("strike", "POINT")
    l.energy, l.color, l.shadow_soft_size = 1.6e6, (.84, .92, 1), 0.5
    lo = bpy.data.objects.new("strike", l)
    lo.location = (0, 0, 2.6)
    lo.visible_camera = False
    sc.collection.objects.link(lo)
    groups["strike"].append(lo)
    w = bpy.data.worlds.new("dusk")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    lp, mix, a, b = (nt.nodes.new(n) for n in ("ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeBackground", "ShaderNodeBackground"))
    a.inputs[0].default_value, a.inputs[1].default_value = (.36, .345, .38, 1), 1.0
    b.inputs[0].default_value, b.inputs[1].default_value = (.115, .035, .04, 1), 1.0
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(a.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs[0])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_start, cam.data.clip_end = 0.05, 12000
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 14, True, 4
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 0.9
    sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get("W", 800)), int(os.environ.get("H", 450))
    sc.render.image_settings.file_format = "JPEG"
    want = [x for x in sys.argv[1:] if x.startswith("Cam_")]
    for s in ps.shots():
        if want and s["name"] not in want:
            continue
        for o in groups["machine"]:
            o.hide_render = s["state"] == "sealed"
        for o in groups["strike"]:
            o.hide_render = s["state"] != "strike"
        for o in groups["doors"]:
            side = -1 if "_W" in o.name else 1
            o.location = (0, 0, 0) if s["state"] == "sealed" else (side * ml.DOOR_SLIDE, 0, ml.DOOR_DROP)
        if s["state"] != "sealed":
            needle.location.z = ps.NEEDLE[s["state"]]
        cam.data.lens = s["mm"]
        t = float(os.environ.get("T", 0))                     # how far through its move, 0 to 1
        a, b = Vector(s["p0"]).lerp(Vector(s["p1"]), t), Vector(s["l0"]).lerp(Vector(s["l1"]), t)
        cam.location = a
        cam.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(DIR, s["name"] + (f"-{t:g}" if t else "") + ".jpg")
        bpy.ops.render.render(write_still=True)
        print("shot", s["name"], flush=True)


if __name__ == "__main__":
    main()

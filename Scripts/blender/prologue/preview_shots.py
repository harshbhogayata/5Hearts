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
import outer_kit as ok  # noqa: E402
import mahanagar_old_kit as old  # noqa: E402
import people_kit as pk  # noqa: E402
import prologue_layout as pl  # noqa: E402
import prologue_shots as ps  # noqa: E402
from fh_common import OUT, reset_scene  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

DIR = os.path.join(OUT, "shots")


def flat(name, col, rough=0.8, metal=0.0, emit=0.0):
    """A plain colour with uneven patches, a slightly different tone for each building, and the evening's haze over it.
    Dark openings in a few houses glow, as they do in Unreal: a few homes still have oil for a lamp."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = lambda k, **p: [n := nt.nodes.new("ShaderNode" + k), [setattr(n, x, v) for x, v in p.items()]][0]  # noqa: E731
    L = nt.links.new

    def calc(op, x, y=0.0, clamp=False):
        n = N("Math", operation=op, use_clamp=clamp)
        for i, v in enumerate((x, y)):
            L(v, n.inputs[i]) if hasattr(v, "node") else setattr(n.inputs[i], "default_value", v)
        return n.outputs[0]

    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    geo, info, cam = N("NewGeometry"), N("ObjectInfo"), N("CameraData")
    tone = None
    for scale, much in ((0.045, 0.7), (0.4, 0.45), (3.0, 0.25)):
        t = N("TexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, 3
        L(geo.outputs["Position"], t.inputs["Vector"])
        v = calc("ADD", calc("MULTIPLY", t.outputs[0], much), 1 - much / 2)
        tone = v if tone is None else calc("MULTIPLY", tone, v)
    if name not in ("M_MO_Marble", "M_CI_Earth"):
        tone = calc("MULTIPLY", tone, calc("ADD", calc("MULTIPLY", info.outputs["Random"], 0.34), 0.83))
    hsv = N("HueSaturation")
    hsv.inputs["Color"].default_value = (*col, 1)
    L(tone, hsv.inputs["Value"])
    L(hsv.outputs[0], b.inputs["Base Color"])
    if emit:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), emit
    if name == "M_MO_Interior":
        cell = N("TexWhiteNoise")
        snap = N("VectorMath", operation="SNAP")
        snap.inputs[1].default_value = (2.7, 2.7, 2.7)
        L(geo.outputs["Position"], snap.inputs[0])
        L(snap.outputs[0], cell.inputs["Vector"])
        lit = calc("MULTIPLY", calc("GREATER_THAN", info.outputs["Random"], 0.60), calc("GREATER_THAN", cell.outputs["Value"], 0.86))
        b.inputs["Emission Color"].default_value = (1.0, 0.44, 0.15, 1)
        L(calc("MULTIPLY", lit, 1.7), b.inputs["Emission Strength"])
    far = calc("SUBTRACT", 1.0, calc("EXPONENT", calc("DIVIDE", calc("MAXIMUM", calc("SUBTRACT", cam.outputs["View Distance"], 160.0), 0.0), -2300.0)))
    air, mix = N("Emission"), N("MixShader")
    air.inputs[0].default_value = (.105, .052, .058, 1)
    L(calc("MULTIPLY", far, 0.92), mix.inputs[0])
    L(b.outputs[0], mix.inputs[1])
    L(air.outputs[0], mix.inputs[2])
    L(mix.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def puffs(name, air, blaze, thick, smoke=False):
    """The same sums as the dust material in Scripts/unreal/build_prologue.py, for Cycles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda k, **p: [n := nt.nodes.new("ShaderNode" + k), [setattr(n, a, v) for a, v in p.items()]][0]  # noqa: E731
    L = nt.links.new

    def math_(op, a, b=0.0, clamp=False):
        n = N("Math", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            L(v, n.inputs[i]) if hasattr(v, "node") else setattr(n.inputs[i], "default_value", v)
        return n.outputs[0]

    def dot(a, b):
        n = N("VectorMath", operation="DOT_PRODUCT")
        L(a, n.inputs[0])
        L(b, n.inputs[1])
        return n.outputs["Value"]

    geo, tex, cam = N("NewGeometry"), N("TexCoord"), N("CameraData")
    noise = []
    for scale in (1.1, 3.8):
        n = N("TexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale * (0.05 if smoke else 1), 4
        L(tex.outputs["Object"], n.inputs["Vector"])
        noise.append(n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[0])
    A, B = noise
    f = math_("DIVIDE", math_("SUBTRACT", dot(geo.outputs["Normal"], geo.outputs["Incoming"]), 0.22), 0.78, True)      # gone before the outline, so no facets show
    soft = math_("MULTIPLY", math_("MULTIPLY", f, f), math_("SUBTRACT", 3.0, math_("MULTIPLY", f, 2.0)))
    body = math_("SUBTRACT", math_("MULTIPLY", math_("ADD", math_("MULTIPLY", A, 0.55), math_("MULTIPLY", B, 0.45)), 3.0), 0.95, True)
    body = math_("ADD", math_("MULTIPLY", body, 0.9), 0.10)
    xyz = N("SeparateXYZ")
    L(geo.outputs["Position"], xyz.inputs[0])
    rad = math_("SQRT", math_("ADD", math_("MULTIPLY", xyz.outputs[0], xyz.outputs[0]), math_("MULTIPLY", xyz.outputs[1], xyz.outputs[1])))
    near = math_("DIVIDE", math_("SUBTRACT", cam.outputs["View Distance"], 2.5), 16.0, True)
    low = math_("DIVIDE", math_("ADD", xyz.outputs[2], 1.5), 2.6, True) if not smoke else 1.0
    alpha = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", soft, body), math_("MULTIPLY", near, low)), thick, True)
    alpha = math_("MULTIPLY", alpha, math_("SUBTRACT", 1.0, geo.outputs["Backfacing"]))
    inward = N("CombineXYZ")
    L(math_("MULTIPLY", math_("DIVIDE", xyz.outputs[0], rad), -0.97), inward.inputs[0])
    L(math_("MULTIPLY", math_("DIVIDE", xyz.outputs[1], rad), -0.97), inward.inputs[1])
    inward.inputs[2].default_value = 0.243
    lit = math_("POWER", math_("ADD", math_("MULTIPLY", dot(geo.outputs["Normal"], inward.outputs[0]), 0.5), 0.5, True), 1.4)
    white = math_("MULTIPLY", math_("MULTIPLY", math_("EXPONENT", math_("DIVIDE", rad, -42.0)), blaze), math_("ADD", math_("MULTIPLY", lit, 0.84), 0.16))
    nz = N("SeparateXYZ")
    L(geo.outputs["Normal"], nz.inputs[0])
    dusk = math_("MULTIPLY", math_("ADD", math_("MULTIPLY", nz.outputs[2], 0.375), 0.875), math_("ADD", math_("MULTIPLY", B, 0.45), 0.75))
    col = N("CombineXYZ")
    for i, w in enumerate((0.84, 0.92, 1.0)):
        L(math_("ADD", math_("MULTIPLY", white, w), math_("MULTIPLY", dusk, air[i])), col.inputs[i])
    em, tr, mix, out = N("Emission"), N("BsdfTransparent"), N("MixShader"), N("OutputMaterial")
    L(col.outputs[0], em.inputs[0])
    L(alpha, mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs[0])
    return m


def main():
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    sc = bpy.context.scene
    stone = [flat(n, c, r, m) for n, c, r, m in zip(old.NAMES, ((.48, .46, .43), (.36, .34, .32), (.7, .46, .16), (.03, .027, .025), (.2, .12, .06), (.42, .40, .38), (.17, .10, .05),
                                                               (.55, .52, .48), (.46, .43, .39), (.40, .33, .25), (.12, .075, .045)),
                                                   (.8, .88, .4, .9, .46, .5, .85, .8, .9, .95, .8), (0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0))]
    stone.append(flat("M_MO_LimestonePlain", (.48, .46, .43)))
    stone += [flat("M_CI_Earth", (.30, .265, .235)), puffs("M_CI_Smoke", (.030, .020, .021), 0.0, 0.50, True)]
    mach = mk.materials()
    fbx = {}
    pieces = {n: fn().build(n, stone, 0) for n, fn in old.PIECES.items()}
    pieces.update({n: fn().build(n, mach, 0) for n, fn in mk.PIECES.items()})
    pieces.update({n: fn().build(n, stone, 0) for k in (ck, ok) for n, fn in k.PIECES.items()})
    for n in ("A", "B"):
        pieces["SM_CI_Smoke_" + n].data.polygons.foreach_set("use_smooth", [True] * len(pieces["SM_CI_Smoke_" + n].data.polygons))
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
        o.visible_shadow = "Smoke" not in p["mesh"]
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
    ring = put(dict(mesh="SM_MA_Dust", x=0, y=0, z=0, yaw=0), "strike")
    ring.data.materials.clear()
    ring.data.materials.append(puffs("dust", (.24, .205, .205), 3.6, 0.62))
    for f in ring.data.polygons:
        f.material_index, f.use_smooth = 0, True
    ring.visible_shadow = ring.visible_diffuse = ring.visible_glossy = False
    g, at = ps._granary()
    for q in ps.granary_lights():
        l = bpy.data.lights.new(q["name"], "SPOT" if q["inner"] else "POINT")
        l.energy, l.color, l.shadow_soft_size = q["cd"] * 4 * math.pi, [(c / 255) ** 2.2 for c in q["rgb"]], q["size"] / 100
        if q["inner"]:
            l.spot_size, l.spot_blend = math.radians(2 * q["outer"]), 1 - q["inner"] / q["outer"]
        o = bpy.data.objects.new(q["name"], l)
        o.location, o.visible_camera = at(*q["at"]), False
        sc.collection.objects.link(o)
    w = bpy.data.worlds.new("dusk")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    lp, mix, a, b = (nt.nodes.new(n) for n in ("ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeBackground", "ShaderNodeBackground"))
    a.inputs[0].default_value, a.inputs[1].default_value = (.36, .345, .38, 1), 1.0
    b.inputs[0].default_value, b.inputs[1].default_value = (.115, .035, .04, 1), 1.0
    sky = os.path.join(OUT, "..", "sky", "T_DuskSky.hdr")                     # the same painted sky as Unreal's, once make_dusk_sky.py has run
    if os.path.exists(sky):
        env, mp, tc = (nt.nodes.new("ShaderNode" + n) for n in ("TexEnvironment", "Mapping", "TexCoord"))
        env.image = bpy.data.images.load(sky)
        mp.inputs["Rotation"].default_value[2] = -math.pi / 2                 # the picture's middle is north
        nt.links.new(tc.outputs["Generated"], mp.inputs[0])
        nt.links.new(mp.outputs[0], env.inputs[0])
        nt.links.new(env.outputs[0], b.inputs[0])
        b.inputs[1].default_value = float(os.environ.get("SKY", 1.0))
    glow = bpy.data.lights.new("afterglow", "SUN")                            # what is left of the sun, low in the west
    glow.energy, glow.angle, glow.color = 0.55, 0.24, (1.0, 0.40, 0.25)
    go = bpy.data.objects.new("afterglow", glow)
    go.rotation_euler = Vector((0.88, -0.47, -0.09)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(go)
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(a.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs[0])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_start, cam.data.clip_end = 0.05, 12000
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 14, True, 4, 200
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = float(os.environ.get("EV", 0.35))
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
        if s["state"] == "strike":
            across, up = ps.strike_dust(float(os.environ.get("SEC", 0.7))) if s["name"] == "Cam_A2" else ps.strike_dust(0, float(os.environ.get("T", 0.4)))
            ring.scale = (across, across, up)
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

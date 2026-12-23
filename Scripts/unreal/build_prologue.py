"""Build the prologue's plaza in Unreal: import the old-Mahanagar pieces, make their materials, place
everything from Scripts/prologue_layout.py, and light it for the famine dusk in A1 v2.

Run it inside the editor without opening a window (see Cloud/unreal-python.sh):

    bash Cloud/unreal-python.sh Scripts/unreal/build_prologue.py

It can be run again at any time: it replaces what it made before. The pieces come from
Scripts/blender/kits/mahanagar_old_kit.py --export. Unreal is left-handed and works in centimetres, so
y is flipped and everything is multiplied by 100 on the way in.
"""
import glob
import hashlib
import math
import os
import sys

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
sys.path.insert(0, os.path.join(ROOT, "Scripts"))
import machine_layout as ml  # noqa: E402
import prologue_layout as pl  # noqa: E402
import prologue_shots as ps  # noqa: E402

KIT = os.path.join(ROOT, "Renders", "blender", "*_kit")
MESHES, MATS, MAP = "/Game/Prologue/Meshes", "/Game/Prologue/Materials", "/Game/Maps/Prologue_Plaza"
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(*a):
    unreal.log("FH: " + " ".join(str(x) for x in a))


# ------------------------------------------------------------------------------------ materials
class Graph:
    """A few shorthands for wiring a material by script."""

    def __init__(self, name):
        path = f"{MATS}/{name}"
        if EAL.does_asset_exist(path):
            self.m = EAL.load_asset(path)
            MEL.delete_all_material_expressions(self.m)
        else:
            self.m = tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
        self.x = -1800

    def node(self, cls, **props):
        e = MEL.create_material_expression(self.m, getattr(unreal, "MaterialExpression" + cls), self.x, len(props) * 40)
        self.x += 60
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def link(self, a, b, pin, out=""):
        MEL.connect_material_expressions(a, out, b, pin)
        return b

    def op(self, cls, a, b, **props):
        e = self.node(cls, **props)
        if hasattr(a, "get_class"):
            self.link(a, e, "A")
        else:
            e.set_editor_property("const_a", a)
        if hasattr(b, "get_class"):
            self.link(b, e, "B")
        else:
            e.set_editor_property("const_b", b)
        return e

    def noise(self, scale, levels=5, stretch=None, lo=0.0, hi=1.0):
        pos = self.node("WorldPosition")
        if stretch:
            v = self.node("Constant3Vector", constant=unreal.LinearColor(*stretch, 1))
            m = self.node("Multiply")
            self.link(pos, m, "A")
            self.link(v, m, "B")
            pos = m
        n = self.node("Noise", scale=scale, levels=levels, output_min=lo, output_max=hi, quality=1, turbulence=False,
                      noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
        self.link(pos, n, "Position")
        return n

    def color(self, rgb):
        return self.node("Constant3Vector", constant=unreal.LinearColor(*rgb, 1))

    def lerp(self, a, b, t):
        e = self.node("LinearInterpolate")
        self.link(a, e, "A") if hasattr(a, "get_class") else e.set_editor_property("const_a", a)
        self.link(b, e, "B") if hasattr(b, "get_class") else e.set_editor_property("const_b", b)
        self.link(t, e, "Alpha")
        return e

    def out(self, node, prop):
        MEL.connect_material_property(node, "", getattr(unreal.MaterialProperty, prop))

    def done(self):
        MEL.recompile_material(self.m)
        EAL.save_loaded_asset(self.m)
        return self.m


JOINTS = """
// Courses of big stone blocks on every upright face, and slabs on every flat one. Returns 0 in a joint, 1 on a block.
float3 p = P / 100.0;
float3 n = abs(N);
float2 uv; float2 size;
if (n.z > 0.7) { uv = p.xy; size = float2(SX, SX); }
else { uv = float2(n.x > n.y ? p.y : p.x, p.z); size = float2(SX, SZ); }
float row = floor(uv.y / size.y);
uv.x += frac(sin(row * 12.9898) * 43758.5453) * size.x;
float2 c = frac(uv / size);
float2 d = min(c, 1 - c) * size;
float e = min(d.x, d.y);
float id = frac(sin(dot(floor(uv / size), float2(127.1, 311.7))) * 43758.5453);
float px = length(fwidth(p));                                   // metres that one pixel covers here
float near = saturate(1.15 - px * 7.0);                         // small marks fade out before they'd turn into noise
return float3(lerp(0.90, smoothstep(0.004, 0.035, e), near), id, near);
"""


def stone(name, light, dark, sx, sz, rough, tint=0.10, joint_dark=0.55, wet=0.0):
    g = Graph(name)
    j = g.node("Custom", code=JOINTS.replace("SX", f"{sx:.3f}").replace("SZ", f"{sz:.3f}"),
               output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description="Blocks")
    ins = []
    for nm in ("P", "N"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    j.set_editor_property("inputs", ins)
    g.link(g.node("WorldPosition"), j, "P")
    g.link(g.node("VertexNormalWS"), j, "N")

    def ch(k):
        m = g.node("ComponentMask", r=k == 0, g=k == 1, b=k == 2, a=False)
        g.link(j, m, "")
        return m

    joint, ident, near = ch(0), ch(1), ch(2)
    big = g.noise(0.0011, 6)                               # broad weathering, tens of metres
    streak = g.noise(0.004, 5, stretch=(1.0, 1.0, 0.10))   # rain and soot running down
    fine = g.op("Multiply", g.noise(0.06, 5), near)        # pitting
    w = g.op("Add", g.op("Multiply", big, 0.8), g.op("Multiply", streak, 1.0))
    w = g.link(g.op("Subtract", w, 0.32), g.node("Saturate"), "")
    col = g.lerp(g.color(dark), g.color(light), w)
    shade = g.op("Add", g.op("Multiply", g.op("Multiply", ident, g.op("Add", g.op("Multiply", near, 0.7), 0.3)), tint * 2), 1.0 - tint)
    shade = g.op("Multiply", shade, g.op("Add", g.op("Multiply", fine, 0.16), 0.92))
    shade = g.op("Multiply", shade, g.op("Add", g.op("Multiply", joint, 1.0 - joint_dark), joint_dark))
    g.out(g.op("Multiply", col, shade), "MP_BASE_COLOR")
    r = g.op("Add", g.op("Multiply", fine, 0.18), rough - 0.09)
    if wet:                                                # worn smooth in patches, so the sky catches in it
        r = g.op("Subtract", r, g.op("Multiply", big, wet))
    g.out(r, "MP_ROUGHNESS")
    # bump from the joints and the pitting
    h = g.op("Add", g.op("Multiply", g.op("Multiply", joint, near), 0.8), g.op("Multiply", fine, 0.35))
    nrm = g.node("Custom", code="float hx = ddx(H), hy = ddy(H); float3 dx = ddx(P), dy = ddy(P); float3 n = normalize(N);"
                                " float3 a = cross(dy, n), b = cross(n, dx); float det = dot(dx, a);"
                                " float3 s = sign(det) * (hx * a + hy * b); return normalize(max(abs(det), 1e-4) * n - S * s);",
                 output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description="Bump")
    ins = []
    for nm in ("H", "P", "N", "S"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    nrm.set_editor_property("inputs", ins)
    g.link(h, nrm, "H")
    g.link(g.node("WorldPosition"), nrm, "P")
    g.link(g.node("VertexNormalWS"), nrm, "N")
    g.link(g.node("Constant", r=2.2), nrm, "S")
    g.m.set_editor_property("tangent_space_normal", False)
    g.out(nrm, "MP_NORMAL")
    return g.done()


def gold(name):
    """Thin gold leaf, rubbed through to the stone in places."""
    g = Graph(name)
    worn = g.link(g.op("Multiply", g.op("Subtract", g.noise(0.02, 6), 0.36), 7.0), g.node("Saturate"), "")
    g.out(g.lerp(g.color((0.40, 0.35, 0.28)), g.color((0.86, 0.55, 0.18)), worn), "MP_BASE_COLOR")
    g.out(worn, "MP_METALLIC")
    g.out(g.lerp(g.node("Constant", r=0.8), g.node("Constant", r=0.30), worn), "MP_ROUGHNESS")
    return g.done()


def plain(name, rgb, rough, metal=0.0):
    g = Graph(name)
    n = g.op("Add", g.op("Multiply", g.noise(0.02, 5), 0.5), 0.7)
    g.out(g.op("Multiply", g.color(rgb), n), "MP_BASE_COLOR")
    g.out(g.node("Constant", r=rough), "MP_ROUGHNESS")
    g.out(g.node("Constant", r=metal), "MP_METALLIC")
    return g.done()


def windows(name):
    """Dark openings. In the houses a few glow: one home in nine still has oil for its lamps."""
    g = Graph(name)
    g.out(g.color((0.020, 0.017, 0.015)), "MP_BASE_COLOR")
    g.out(g.node("Constant", r=0.95), "MP_ROUGHNESS")
    lamp = g.node("Custom", code="float a = step(0.89, R) * step(R, 0.9995); float h = frac(sin(dot(floor(P / 270.0), float3(12.99, 78.23, 37.72))) * 43758.5);"
                                 " float gate = step(R, 0.0005) * step(2200.0, P.z) * step(0.86, frac(h * 7.31));"        # and a few rooms high in the gates
                                 " return max(a * step(0.45, h), gate) * (0.35 + 0.65 * h) * float3(1.0, 0.44, 0.15) * 1.7;",
                  output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description="Lamps")
    ins = []
    for nm in ("R", "P"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    lamp.set_editor_property("inputs", ins)
    g.link(g.node("PerInstanceRandom"), lamp, "R")
    g.link(g.node("WorldPosition"), lamp, "P")
    g.out(lamp, "MP_EMISSIVE_COLOR")
    return g.done()


def cloth(name, rgb, spread, rough):
    """Crowd materials: each person gets their own shade, so two thousand copies don't look like copies."""
    g = Graph(name)
    v = g.node("PerInstanceRandom")
    a, b = tuple(c * (1 - spread) for c in rgb), tuple(min(1.0, c * (1 + spread)) for c in rgb)
    grime = g.op("Add", g.op("Multiply", g.noise(0.05, 4), 0.55), 0.68)
    g.out(g.op("Multiply", g.lerp(g.color(a), g.color(b), v), grime), "MP_BASE_COLOR")
    g.out(g.node("Constant", r=rough), "MP_ROUGHNESS")
    return g.done()


def bronze(name, bright, dark, green, rough):
    """Old cast bronze: dark, green where water sits, bright only where hands and cables have rubbed."""
    g = Graph(name)
    n = g.link(g.op("Multiply", g.op("Subtract", g.noise(0.0035, 5), 0.30), 1.7), g.node("Saturate"), "")
    m = g.link(g.op("Multiply", g.op("Subtract", g.noise(0.008, 5, stretch=(1.0, 1.0, 0.35)), 0.56), 3.2), g.node("Saturate"), "")
    g.out(g.lerp(g.lerp(g.color(dark), g.color(bright), n), g.color(green), m), "MP_BASE_COLOR")
    inv = g.link(m, g.node("OneMinus"), "")
    g.out(g.op("Multiply", inv, 0.92), "MP_METALLIC")
    g.out(g.op("Add", g.op("Multiply", m, 0.35), rough), "MP_ROUGHNESS")
    return g.done()


def glass(name):
    """Thick old glass, faintly green. Kept opaque and glossy for now: it reads as glass at this size."""
    g = Graph(name)
    n = g.noise(0.012, 4)
    g.out(g.lerp(g.color((0.035, 0.060, 0.052)), g.color((0.10, 0.155, 0.135)), n), "MP_BASE_COLOR")
    g.out(g.op("Add", g.op("Multiply", n, 0.16), 0.05), "MP_ROUGHNESS")
    g.out(g.node("Constant", r=0.9), "MP_SPECULAR")
    return g.done()


def glow(name, rgb, k):
    g = Graph(name)
    g.m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    g.out(g.color(tuple(c * k for c in rgb)), "MP_EMISSIVE_COLOR")
    return g.done()


def import_sky(name):
    """Bring in one of the HDR panoramas from Scripts/unreal/make_dusk_sky.py as a cube texture."""
    f = os.path.join(ROOT, "Renders", "sky", name + ".hdr")
    t = unreal.AssetImportTask()
    for k, v in dict(filename=f, destination_path=MATS, destination_name=name, replace_existing=True, automated=True, save=True).items():
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    tex = EAL.load_asset(f"{MATS}/{name}")
    log("sky", name, type(tex).__name__)
    return tex


def sky_dome():
    """An unlit shell round the world showing the painted sky. It gives no light: T_DuskLight does that."""
    tex = import_sky("T_DuskSky")
    g = Graph("M_MO_SkyDome")
    g.m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property("two_sided", True)
    s = g.node("TextureSampleParameterCube", texture=tex, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    d = g.op("Multiply", g.node("CameraVectorWS"), -1.0)
    g.link(d, s, "UVs")
    g.out(s, "MP_EMISSIVE_COLOR")
    return g.done()


def materials():
    return {
        "M_MO_Limestone": stone("M_MO_Limestone", (0.66, 0.635, 0.60), (0.47, 0.445, 0.415), 1.3, 0.55, 0.80),
        "M_MO_LimestoneRecess": stone("M_MO_LimestoneRecess", (0.50, 0.475, 0.445), (0.33, 0.31, 0.29), 1.2, 0.55, 0.88),
        "M_MO_Marble": stone("M_MO_Marble", (0.45, 0.42, 0.40), (0.33, 0.305, 0.29), 1.6, 1.6, 0.56, tint=0.11, joint_dark=0.55, wet=0.20),
        "M_MO_GoldLeaf": gold("M_MO_GoldLeaf"),
        "M_MO_Interior": windows("M_MO_Interior"),
        "M_MO_Bronze": plain("M_MO_Bronze", (0.22, 0.13, 0.06), 0.46, 1.0),
        "M_MO_Stain": plain("M_MO_Stain", (0.17, 0.105, 0.05), 0.85),
        "M_PE_Suit": cloth("M_PE_Suit", (0.60, 0.57, 0.51), 0.30, 0.9),
        "M_PE_Patch": cloth("M_PE_Patch", (0.40, 0.37, 0.32), 0.30, 0.92),
        "M_MO_Flame": glow("M_MO_Flame", (1.0, 0.50, 0.17), 14.0),
        "M_PE_White": plain("M_PE_White", (0.74, 0.72, 0.68), 0.5),
        "M_PE_Skin": cloth("M_PE_Skin", (0.20, 0.112, 0.070), 0.42, 0.55),
        "M_PE_Hair": cloth("M_PE_Hair", (0.030, 0.025, 0.023), 0.75, 0.6),
        "M_PE_Trim": gold("M_PE_Trim"),
        "M_PE_Brass": plain("M_PE_Brass", (0.48, 0.32, 0.12), 0.34, 1.0),
        "M_PE_Boot": cloth("M_PE_Boot", (0.075, 0.064, 0.054), 0.3, 0.85),
        "M_MA_Bronze": bronze("M_MA_Bronze", (0.34, 0.205, 0.105), (0.19, 0.115, 0.062), (0.15, 0.175, 0.13), 0.40),
        "M_MA_Worn": bronze("M_MA_Worn", (0.62, 0.40, 0.19), (0.28, 0.165, 0.075), (0.12, 0.15, 0.11), 0.26),
        "M_MA_Glass": glass("M_MA_Glass"),
        "M_MA_Iron": plain("M_MA_Iron", (0.055, 0.050, 0.046), 0.62, 0.8),
        "M_MA_Beam": glow("M_MA_Beam", (0.86, 0.94, 1.0), 60.0),
    }


# ------------------------------------------------------------------------------------ meshes
def assign(sm, mats):
    """Give every slot its material in one go: each separate change makes Unreal rebuild the whole piece."""
    slots, names, changed = list(sm.get_editor_property("static_materials")), [], False
    for sl in slots:
        key = str(sl.get_editor_property("imported_material_slot_name") or sl.get_editor_property("material_slot_name"))
        key = next((k for k in sorted(mats, key=len, reverse=True) if key.startswith(k)), None)
        names.append(key)
        if key and sl.get_editor_property("material_interface") != mats[key]:
            sl.set_editor_property("material_interface", mats[key])
            changed = True
    if changed:
        sm.set_editor_property("static_materials", slots)
        EAL.save_loaded_asset(sm)
    return names


NANITE = os.environ.get("FH_NANITE", "0") == "1"     # off: it crashes the L4 on Linux. Pieces then keep every triangle.


def size_m(sm):
    b = sm.get_bounding_box()
    return [round((getattr(b.max, a) - getattr(b.min, a)) / 100, 1) for a in "xyz"]


def import_meshes(mats):
    """Bring in each piece. One that comes in empty is deleted and left out: an empty Nanite piece placed in
    the level is the likely cause of the graphics card crashes on 23 December 2026."""
    out = {}
    for f in sorted(glob.glob(os.path.join(KIT, "SM_??_*.fbx"))):
        name = os.path.splitext(os.path.basename(f))[0]
        with open(f, "rb") as fh:                  # the FBX header holds its save time, so hash what comes after it
            stamp = hashlib.md5(fh.read()[4096:]).hexdigest() + ("-nanite" if NANITE else "-full")
        if EAL.does_asset_exist(f"{MESHES}/{name}") and "--all" not in os.environ.get("FH_ARGS", ""):
            old = EAL.load_asset(f"{MESHES}/{name}")
            if not list(old.get_editor_property("static_materials")) or max(size_m(old)) < 0.1:     # came in empty
                EAL.delete_asset(f"{MESHES}/{name}")
            elif EAL.get_metadata_tag(old, "fh_source") == stamp:
                assign(old, mats)
                out[name] = old
                log(name, "unchanged")
                continue
        t = unreal.AssetImportTask()
        for k, v in dict(filename=f, destination_path=MESHES, destination_name=name, replace_existing=True, automated=True, save=False).items():
            t.set_editor_property(k, v)
        ui = unreal.FbxImportUI()
        for k, v in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False,
                         mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items():
            ui.set_editor_property(k, v)
        d = ui.static_mesh_import_data
        d.set_editor_property("combine_meshes", True)
        d.set_editor_property("generate_lightmap_u_vs", False)
        d.set_editor_property("auto_generate_collision", False)
        d.set_editor_property("build_nanite", NANITE)
        t.set_editor_property("options", ui)
        tools.import_asset_tasks([t])
        sm = EAL.load_asset(f"{MESHES}/{name}")
        if not sm:
            log("IMPORT FAILED", name)
            continue
        if max(size_m(sm)) < 0.1:
            EAL.delete_asset(f"{MESHES}/{name}")
            log("REJECTED, came in empty:", name)
            continue
        ns = sm.get_editor_property("nanite_settings")
        if ns.get_editor_property("enabled") != NANITE:
            ns.set_editor_property("enabled", NANITE)
            sm.set_editor_property("nanite_settings", ns)
        if "_PE_" in name:                         # two thousand of these stand about, so far ones drop to a few hundred triangles
            try:
                o = unreal.StaticMeshReductionOptions() if hasattr(unreal, "StaticMeshReductionOptions") else unreal.EditorScriptingMeshReductionOptions()
                kind = unreal.StaticMeshReductionSettings if hasattr(unreal, "StaticMeshReductionSettings") else unreal.EditorScriptingMeshReductionSettings
                o.set_editor_property("auto_compute_lod_screen_size", False)
                o.set_editor_property("reduction_settings", [kind(a, b) for a, b in ((1.0, 1.0), (0.38, 0.16), (0.12, 0.05))])
                log(name, "levels of detail", unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(sm, o))
            except Exception as e:  # noqa: BLE001
                log(name, "kept at full detail:", str(e)[:120])
        names = assign(sm, mats)
        EAL.set_metadata_tag(sm, "fh_source", stamp)
        EAL.save_loaded_asset(sm)
        log(name, "size m", size_m(sm), "slots", names)
        out[name] = sm
    return out


# ------------------------------------------------------------------------------------ the level
def build_machine(sm, spawn, many):
    """The machine under the plaza, each ring turned on its own axle. Everything of it is named Machine_*, and
    shoot.py shows it only in the shots where it has risen. Strike_* is the white light, for the strike alone."""
    if "SM_MA_Ring_1" not in sm:
        log("no machine pieces yet")
        return

    def put(m, z=0.0, rot=None, label=None):
        a = spawn(unreal.StaticMeshActor, 0, 0, z, label=label or "Machine_" + m[6:])
        a.static_mesh_component.set_static_mesh(sm[m])
        a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        if rot:                                # Blender's right-handed turn, mirrored in y for Unreal
            ax = [unreal.Vector(*(rot[i][k] * (-1 if (i == 1) != (k == 1) else 1) for i in range(3))) for k in range(3)]
            a.set_actor_rotation(unreal.MathLibrary.make_rotation_from_axes(*ax), False)
        return a

    for g, rot in zip(ml.RINGS, ml.poses()):
        put("SM_MA_" + g["name"], ml.Z0, rot)
    put("SM_MA_Legs")
    put("SM_MA_Shaft")
    put("SM_MA_Needle", ml.NEEDLE_DOWN).static_mesh_component.set_editor_property("cast_shadow", False)    # the strike's light sits inside its point
    b = put("SM_MA_Beam", label="Strike_Beam")
    b.static_mesh_component.set_editor_property("cast_shadow", False)
    by = {}
    for p in ml.crew():
        by.setdefault(p["mesh"], []).append(p)
    for m, items in by.items():
        if m in sm:
            many("Machine_Crew_", m, items)
    for name, z, cd, radius, src in (("Strike_Light", 2.6, 190000.0, 42000.0, 45.0), ("Strike_Pit", -14.0, 70000.0, 9000.0, 80.0)):
        a = spawn(unreal.PointLight, 0, 0, z, label=name)
        c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=cd, light_color=unreal.Color(r=214, g=232, b=255),
                         attenuation_radius=radius, source_radius=src, soft_source_radius=src, volumetric_scattering_intensity=1.6).items():
            c.set_editor_property(k, v)


def build_level(sm):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist(MAP):
        les.load_level(MAP)
        eas.destroy_actors([a for a in eas.get_all_level_actors() if not isinstance(a, (unreal.WorldSettings,))])
    else:
        les.new_level(MAP)

    def spawn(cls, x=0, y=0, z=0, pitch=0, yaw=0, label=None):
        a = eas.spawn_actor_from_class(cls, unreal.Vector(x * 100, -y * 100, z * 100), unreal.Rotator(roll=0, pitch=pitch, yaw=-yaw))
        if label:
            a.set_actor_label(label)
        return a

    houses = {}
    n = 0
    for p in pl.layout() + pl.crowd():
        m = p["mesh"]
        if m not in sm:
            continue
        if "House" in m or "_PE_" in m:
            houses.setdefault(m, []).append(p)
            continue
        a = spawn(unreal.StaticMeshActor, p["x"], p["y"], p["z"], yaw=p["yaw"], label=f"{m}_{n:03d}")
        a.static_mesh_component.set_static_mesh(sm[m])
        n += 1
        if "Granary" in m:                     # an oil lamp either side of the door, and one by the counter
            yaw = math.radians(p["yaw"])
            for u, v, h in ((-6.6, -27.6, 2.9), (6.6, -27.6, 2.9), (15.6, -21.2, 2.5)):
                x, y = p["x"] + u * math.cos(yaw) - v * math.sin(yaw), p["y"] + u * math.sin(yaw) + v * math.cos(yaw)
                lamp = spawn(unreal.PointLight, x, y, p["z"] + h, label=f"Lamp_{n:03d}")
                lc = lamp.get_component_by_class(unreal.PointLightComponent)
                lc.set_mobility(unreal.ComponentMobility.MOVABLE)
                for k, w in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=9.0, light_color=unreal.Color(r=255, g=150, b=66),
                                 attenuation_radius=1500.0, source_radius=7.0, soft_source_radius=12.0, cast_shadows=False).items():
                    lc.set_editor_property(k, w)
                bulb = spawn(unreal.StaticMeshActor, x, y, p["z"] + h, label=f"Flame_{n:03d}")
                bulb.static_mesh_component.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Sphere"))
                bulb.static_mesh_component.set_material(0, EAL.load_asset(f"{MATS}/M_MO_Flame"))
                bulb.static_mesh_component.set_editor_property("cast_shadow", False)
                bulb.set_actor_scale3d(unreal.Vector(0.13, 0.13, 0.2))
        if "Granary" in m:                     # what is left of the daylight, falling through the hatch onto a bare floor
            hatch = spawn(unreal.SpotLight, p["x"], p["y"], p["z"] + 15.6, pitch=-90, label=f"Hatch_{n:03d}")
            hc = hatch.get_component_by_class(unreal.SpotLightComponent)
            hc.set_mobility(unreal.ComponentMobility.MOVABLE)
            soft = spawn(unreal.SpotLight, p["x"], p["y"], p["z"] + 15.4, pitch=-90, label=f"HatchSoft_{n:03d}")      # what it scatters round the walls
            sc = soft.get_component_by_class(unreal.SpotLightComponent)
            sc.set_mobility(unreal.ComponentMobility.MOVABLE)
            for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=55.0, light_color=unreal.Color(r=255, g=168, b=140),
                             attenuation_radius=4200.0, inner_cone_angle=20.0, outer_cone_angle=72.0, source_radius=120.0, cast_shadows=True).items():
                sc.set_editor_property(k, v)
            for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=5200.0, light_color=unreal.Color(r=255, g=176, b=150),
                             attenuation_radius=2600.0, inner_cone_angle=4.0, outer_cone_angle=9.0, source_radius=60.0,
                             volumetric_scattering_intensity=2.5).items():
                hc.set_editor_property(k, v)
    def many(label, m, items):                 # thousands of houses and people, one actor per kind
        a = spawn(unreal.Actor, label=label + m)
        sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        root = sub.k2_gather_subobject_data_for_instance(a)[0]
        h, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.HierarchicalInstancedStaticMeshComponent))
        comp = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        comp.set_static_mesh(sm[m])
        tr = [unreal.Transform(location=unreal.Vector(p["x"] * 100, -p["y"] * 100, p["z"] * 100),
                               rotation=unreal.Rotator(roll=0, pitch=0, yaw=-p["yaw"]),
                               scale=unreal.Vector(*(p["scale"],) * 3)) for p in items]
        comp.add_instances(tr, False, True)
        log(label + m, len(items), "copies")

    for m, items in houses.items():
        many("Crowd_" if "_PE_" in m else "City_", m, items)
    for p in ps.cast():
        if p["mesh"] in sm:
            a = spawn(unreal.StaticMeshActor, p["x"], p["y"], p["z"], yaw=p["yaw"], label="Cast_" + p["who"])
            a.static_mesh_component.set_static_mesh(sm[p["mesh"]])
            a.set_actor_scale3d(unreal.Vector(*(p["scale"],) * 3))
    build_machine(sm, spawn, many)

    # dusk, after A1 v2: a painted dark red sky, and separate cool light on the stone (see make_dusk_sky.py)
    dome = spawn(unreal.StaticMeshActor, label="SkyDome")
    dm = dome.static_mesh_component
    dm.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Sphere"))
    dm.set_material(0, sky_dome())
    dome.set_actor_scale3d(unreal.Vector(60000, 60000, 60000))
    for k, v in dict(cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False,
                     visible_in_ray_tracing=False, visible_in_real_time_sky_captures=False).items():
        try:
            dm.set_editor_property(k, v)
        except Exception as e:  # noqa: BLE001
            log("sky dome setting skipped", k, str(e)[:80])
    sun = spawn(unreal.DirectionalLight, z=200, label="Sun_Dusk")
    sun.set_actor_rotation(unreal.Rotator(roll=0, pitch=-5.0, yaw=28), False)       # it set in the north-west; this is its afterglow
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    for k, v in dict(intensity=0.55, light_color=unreal.Color(r=255, g=146, b=112), light_source_angle=14.0, atmosphere_sun_light=False,
                     volumetric_scattering_intensity=0.6).items():
        c.set_editor_property(k, v)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    light = spawn(unreal.SkyLight, z=100, label="SkyLight")
    lc = light.get_component_by_class(unreal.SkyLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    lc.set_editor_property("cubemap", import_sky("T_DuskLight"))
    lc.set_editor_property("intensity", 1.0)
    lc.set_editor_property("lower_hemisphere_is_black", False)
    fog = spawn(unreal.ExponentialHeightFog, z=-1, label="Haze")
    f = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for k, v in dict(fog_density=0.0048, fog_height_falloff=0.035, start_distance=16000.0, fog_cutoff_distance=2000000.0, fog_max_opacity=0.86).items():
        f.set_editor_property(k, v)
    for k in ("fog_inscattering_luminance", "fog_inscattering_color"):
        try:
            f.set_editor_property(k, unreal.LinearColor(0.085, 0.040, 0.044, 1))
            break
        except Exception:  # noqa: BLE001
            continue
    pp = spawn(unreal.PostProcessVolume, label="Grade")
    pp.set_editor_property("unbound", True)
    st = pp.get_editor_property("settings")
    for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_bias=0.55,
                     auto_exposure_apply_physical_camera_exposure=False, bloom_intensity=0.35, vignette_intensity=0.45,
                     film_grain_intensity=0.12, color_contrast=unreal.Vector4(1.0, 1.0, 1.0, 1.09), color_saturation=unreal.Vector4(1.0, 1.0, 1.0, 0.97), lumen_final_gather_quality=2.0, lumen_scene_detail=2.0,
                     lumen_scene_view_distance=120000.0, lumen_max_trace_distance=60000.0).items():
        st.set_editor_property("override_" + k, True)
        st.set_editor_property(k, v)
    pp.set_editor_property("settings", st)
    # the opening's cameras, from Scripts/prologue_shots.py
    for shot in ps.shots():
        name, loc, look, mm = shot["name"], shot["p0"], shot["l0"], shot["mm"]
        d = [b - a for a, b in zip(loc, look)]
        yaw = math.degrees(math.atan2(-d[1], d[0]))
        pitch = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
        cam = spawn(unreal.CineCameraActor, *loc, label=name)
        cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False)
        cc = cam.get_cine_camera_component()
        cc.set_editor_property("current_focal_length", mm)
        fb = cc.get_editor_property("filmback")
        fb.set_editor_property("sensor_width", 36.0)
        fb.set_editor_property("sensor_height", 20.25)
        cc.set_editor_property("filmback", fb)
        fs = cc.get_editor_property("focus_settings")
        fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
        cc.set_editor_property("focus_settings", fs)
    les.save_current_level()
    log("level saved", MAP, "actors", len(eas.get_all_level_actors()))


def main():
    for d in (MESHES, MATS, "/Game/Maps"):
        EAL.make_directory(d)
    mats = materials()
    log("materials", len(mats))
    build_level(import_meshes(mats))
    EAL.save_directory("/Game/Prologue", only_if_is_dirty=True, recursive=True)
    log("DONE")


main()

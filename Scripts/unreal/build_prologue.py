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
import re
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
        self.m.set_editor_property("used_with_instanced_static_meshes", True)     # or thousands of copies turn black outside the editor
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


# Surfaces made from the pictures in Scripts/unreal/make_textures.py. They're laid on in metres, so nothing needs
# unwrapping and a stone is the same size on every building.
TEX = os.path.join(ROOT, "Renders", "textures")


def texture(name, colour):
    f = os.path.join(TEX, name + ".png")
    with open(f, "rb") as fh:
        stamp = hashlib.md5(fh.read()).hexdigest() + "-whole"
    path = f"{MATS}/{name}"
    if EAL.does_asset_exist(path):
        old = EAL.load_asset(path)
        if EAL.get_metadata_tag(old, "fh_source") == stamp:
            return old
    t = unreal.AssetImportTask()
    for k, v in dict(filename=f, destination_path=MATS, destination_name=name, replace_existing=True, automated=True, save=False).items():
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    tex = EAL.load_asset(path)
    tex.set_editor_property("srgb", colour)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
    tex.set_editor_property("virtual_texture_streaming", False)
    tex.set_editor_property("never_stream", True)            # Unreal can't tell how close these are seen, and would load a blurred copy
    EAL.set_metadata_tag(tex, "fh_source", stamp)
    EAL.save_loaded_asset(tex)
    log("texture", name, tex.blueprint_get_size_x())
    return tex


STONE_CODE = """
float3 p = P / 100.0; float3 n = normalize(N); float3 a = abs(n);
float up = step(0.7, a.z);
float2 uv; float3 T, B;
if (up > 0.5) { uv = p.xy; T = float3(1, 0, 0); B = float3(0, 1, 0); }
else if (a.x > a.y) { uv = float2(p.y, p.z); T = float3(0, 1, 0); B = float3(0, 0, 1); }
else { uv = float2(p.x, p.z); T = float3(1, 0, 0); B = float3(0, 0, 1); }
float2 dx = ddx(uv), dy = ddy(uv);
float px = max(length(dx), length(dy));
float near = saturate(1.15 - px * 7.0);
float4 g1 = Texture2DSampleGrad(G, GSampler, uv / float2(13.0, 27.0), dx / float2(13.0, 27.0), dy / float2(13.0, 27.0));
float4 g2 = Texture2DSampleGrad(G, GSampler, uv / 53.0 + 0.37, dx / 53.0, dy / 53.0);
float4 g3 = Texture2DSampleGrad(G, GSampler, uv / 2.9, dx / 2.9, dy / 2.9);
// courses of stone, each block cut from its own part of the sheet
float2 size = up > 0.5 ? float2(SX, SX) : float2(SX, SZ);
float2 q = uv + (g3.ga - 0.5) * 0.030 * near;
float row = floor(q.y / size.y);
q.x += frac(sin(row * 12.9898) * 43758.5453) * size.x;
float2 cell = floor(q / size), c = frac(q / size);
float id = frac(sin(dot(cell, float2(127.1, 311.7))) * 43758.5453), id2 = frac(id * 57.31 + 0.21), id3 = frac(id * 131.7 + 0.53);
float2 d = min(c, 1.0 - c) * size;
float e = min(d.x, d.y);
float2 tuv = (uv + float2(id, id2) * 4.0 * BLOCKS) / SCALE;
float4 C0 = Texture2DSampleGrad(C, CSampler, tuv, dx / SCALE, dy / SCALE);
float4 M0 = Texture2DSampleGrad(M, MSampler, tuv, dx / SCALE, dy / SCALE);
float3 mean = Texture2DSampleGrad(C, CSampler, tuv, float2(1, 0), float2(0, 1)).rgb;       // the sheet's average colour
float calm = lerp(0.28, 1.0, near);                                                       // from far off each block shows only its average
float close = saturate(1.15 - px * 70.0);
float2 fuv = tuv * 5.3 + 0.17;
float4 C1 = Texture2DSampleGrad(C, CSampler, fuv, dx * 5.3 / SCALE, dy * 5.3 / SCALE);     // and close up there is grain inside the grain
float4 M1 = Texture2DSampleGrad(M, MSampler, fuv, dx * 5.3 / SCALE, dy * 5.3 / SCALE);
C0.rgb = lerp(mean, C0.rgb, calm) * lerp(1.0, C1.rgb / max(mean, 0.05), 0.55 * close);
float knock = saturate(g3.b * 1.5 - 0.62) * 0.065;                                  // corners knocked off here and there
float gap = (1.0 - M0.a) * 0.012;
float joint = 1.0 - (1.0 - smoothstep(0.003, max(0.015, px * 0.9), e - gap)) * BLOCKS * saturate(0.11 / max(px, 0.001)) * lerp(0.55, 1.0, near);
float broken = (1.0 - smoothstep(-0.012, 0.010, e - knock - gap)) * near * BLOCKS * step(0.004, knock);
float3 col = C0.rgb;
col *= lerp(1.0, lerp(0.80, 1.13, id3), lerp(0.22, 1.0, near) * BLOCKS);                // from far off, blocks melt into one wall
col = lerp(col, col * float3(0.86, 0.80, 0.74), broken);
col = lerp(col, col * float3(1.04, 0.98, 0.90), id2 * 0.6 * BLOCKS * lerp(0.3, 1.0, near));
col *= lerp(0.84, 1.10, g2.g);
float runs = saturate(g1.r * 1.75 - 0.50) * (1.0 - up);
col *= lerp(float3(1, 1, 1), float3(0.50, 0.46, 0.42), runs * RUNS * lerp(0.6, 1.0, near));
col = lerp(col, col * float3(0.34, 0.30, 0.27), 1.0 - joint);
float4 g5 = Texture2DSampleGrad(G, GSampler, uv / float2(37.0, 21.0) + 0.61, dx / float2(37.0, 21.0), dy / float2(37.0, 21.0));
col *= lerp(float3(1, 1, 1), float3(0.80, 0.66, 0.58), up * saturate(g5.b * 2.1 - 0.95) * 0.8);     // old rust and earth, trodden in
float low = exp(-max(0.0, p.z + 1.2) / 1.3) * (1.0 - up);                            // splashed and rubbed near the ground
col *= lerp(1.0, 0.60, low * saturate(g1.b * 0.7 + 0.45));
float dust = up * saturate(g2.g * 1.5 - 0.42 + (g3.a - 0.5) * 0.5) * DUST;
col = lerp(col, float3(0.40, 0.352, 0.305), dust);
col *= float3(TINT);
float2 ts = ((M0.rg * 2.0 - 1.0) * calm + (M1.rg * 2.0 - 1.0) * 0.6 * close) * BUMP * (1.0 - 0.6 * dust);
float2 jd = (d.x < d.y) ? float2(c.x < 0.5 ? -1.0 : 1.0, 0) : float2(0, c.y < 0.5 ? -1.0 : 1.0);
ts += jd * (1.0 - smoothstep(0.0, 0.024 + knock * 1.3, e)) * 0.80 * near * BLOCKS;
Bend = normalize(n + T * ts.x + B * ts.y);
float worn = saturate(g2.b * 1.3 - 0.35) * up;
Rough = saturate(1.0 - C0.a - POLISH * (0.35 + 0.65 * worn) * joint + dust * 0.25 - runs * 0.06);
Hollow = M0.b * lerp(0.55, 1.0, joint);
return col;
"""

METAL_CODE = """
float3 p = P / 100.0; float3 n = normalize(N); float3 a = abs(n);
float r = max(length(p.xy), 0.001); float2 rad = p.xy / r;
float ang = atan2(p.y, p.x), stepa = 0.2617994, k = round(ang / stepa);               // cast in lengths of fifteen degrees
float across = (ang - k * stepa) * r;
float2 uv; float3 T, B;
if (a.z > 0.72) { uv = float2(across, r); T = float3(-rad.y, rad.x, 0); B = float3(rad, 0); }
else if (abs(dot(n.xy, rad)) > 0.6) { uv = float2(across, p.z); T = float3(-rad.y, rad.x, 0); B = float3(0, 0, 1); }
else { uv = float2(r, p.z); T = float3(rad, 0); B = float3(0, 0, 1); }
float id = frac(sin(k * 12.9898 + floor(r / 6.0) * 4.137) * 43758.5453);
uv += float2(id, frac(id * 37.7)) * 3.0;
float2 dx = ddx(uv), dy = ddy(uv);
float cut = step(length(dx) + length(dy), 0.6);                                     // where two lengths meet, don't blur
dx *= cut; dy *= cut;
float4 C0 = Texture2DSampleGrad(C, CSampler, uv / 3.0, dx / 3.0, dy / 3.0);
float4 M0 = Texture2DSampleGrad(M, MSampler, uv / 3.0, dx / 3.0, dy / 3.0);
float4 C1 = Texture2DSampleGrad(C, CSampler, uv / 0.83 + 0.31, dx / 0.83, dy / 0.83);
float4 M1 = Texture2DSampleGrad(M, MSampler, uv / 0.83 + 0.31, dx / 0.83, dy / 0.83);
float4 g1 = Texture2DSampleGrad(G, GSampler, uv / float2(7.0, 15.0), dx / float2(7.0, 15.0), dy / float2(7.0, 15.0));
float3 col = C0.rgb * lerp(1.0, C1.rgb / 0.19, 0.35);
float green = saturate((C0.g / max(C0.r, 0.01) - 0.68) * 2.2);
green *= GREEN;
col = lerp(C0.rgb * float3(1.35, 1.0, 0.75) * 0.9, col, saturate(GREEN + 0.25));
float soot = saturate(g1.r * 1.7 - 0.45) * (1.0 - step(0.72, a.z));
col *= lerp(1.0, 0.52, soot * 0.8);
float dust = step(0.72, n.z) * saturate(g1.g * 1.4 - 0.45) * 0.55;
col *= BRIGHT;
col = lerp(col, float3(0.30, 0.255, 0.21), dust);
float2 ts = (M0.rg * 2.0 - 1.0) * 1.1 + (M1.rg * 2.0 - 1.0) * 0.5;
Bend = normalize(n + T * ts.x + B * ts.y);
Rough = saturate(1.0 - C0.a - POLISH + soot * 0.12 + dust * 0.4);
Metal = saturate(1.0 - green * 0.95) * (1.0 - dust) * 0.96;
Hollow = M0.b;
return col;
"""


def surface(name, code, sheet, outs, local=False, **put):
    g = Graph(name)
    for k, v in sorted(put.items(), key=lambda kv: -len(kv[0])):
        code = re.sub(rf"\b{k}\b", str(v), code)
    c = g.node("Custom", code=code, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description=name)
    ins, extra = [], []
    for nm in ("P", "N", "C", "M", "G"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    c.set_editor_property("inputs", ins)
    for nm, three in outs:
        co = unreal.CustomOutput()
        co.set_editor_property("output_name", nm)
        co.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3 if three else unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        extra.append(co)
    c.set_editor_property("additional_outputs", extra)
    pos, nor = g.node("WorldPosition"), g.node("VertexNormalWS")
    if local:                                              # things that move carry their marks with them
        t = g.node("TransformPosition", transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
                   transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
        pos = g.link(pos, t, "")
        t = g.node("Transform", transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                   transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
        nor = g.link(nor, t, "")
    g.link(pos, c, "P")
    g.link(nor, c, "N")
    for pin, tex, colour in (("C", sheet + "_C", True), ("M", sheet + "_N", False), ("G", "T_Grime", False)):
        o = g.node("TextureObject", texture=texture(tex, colour),
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if colour else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        g.link(o, c, pin)
    g.m.set_editor_property("tangent_space_normal", False)
    to = lambda out, prop: MEL.connect_material_property(c, out, getattr(unreal.MaterialProperty, prop))  # noqa: E731
    to("return", "MP_BASE_COLOR") or to("", "MP_BASE_COLOR")
    to("Rough", "MP_ROUGHNESS")
    to("Hollow", "MP_AMBIENT_OCCLUSION")
    if any(nm == "Metal" for nm, _ in outs):
        to("Metal", "MP_METALLIC")
    if local:
        t = g.node("Transform", transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                   transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        MEL.connect_material_expressions(c, "Bend", t, "")
        g.out(t, "MP_NORMAL")
    else:
        to("Bend", "MP_NORMAL")
    return g.done()


def rock(name, sheet="T_Limestone", SX="1.3", SZ="0.55", BLOCKS="1.0", SCALE="4.0", RUNS="1.0", DUST="0.6", TINT="1.0, 1.0, 1.0", BUMP="1.0", POLISH="0.0"):
    return surface(name, STONE_CODE, sheet, (("Bend", True), ("Rough", False), ("Hollow", False)),
                   SX=SX, SZ=SZ, BLOCKS=BLOCKS, SCALE=SCALE, RUNS=RUNS, DUST=DUST, TINT=TINT, BUMP=BUMP, POLISH=POLISH)


def cast(name, GREEN="1.0", BRIGHT="1.0", POLISH="0.0"):
    return surface(name, METAL_CODE, "T_Bronze", (("Bend", True), ("Rough", False), ("Metal", False), ("Hollow", False)), local=True,
                   GREEN=GREEN, BRIGHT=BRIGHT, POLISH=POLISH)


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
    """Dark openings. In the city a few glow: here and there a home still has oil for one lamp."""
    g = Graph(name)
    g.out(g.color((0.020, 0.017, 0.015)), "MP_BASE_COLOR")
    g.out(g.node("Constant", r=0.95), "MP_ROUGHNESS")
    lamp = g.node("Custom", code="float a = step(0.60, R) * step(R, 0.9995); float h = frac(sin(dot(floor(P / 270.0), float3(12.99, 78.23, 37.72))) * 43758.5);"
                                 " float gate = step(R, 0.0005) * step(2200.0, P.z) * step(0.86, frac(h * 7.31));"        # and a few rooms high in the gates
                                 " return max(a * step(0.86, h), gate) * (0.35 + 0.65 * h) * float3(1.0, 0.44, 0.15) * 1.7;",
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
    """Thick old glass, faintly green and rippled: you see through it face on, and it mirrors the sky at a slant."""
    g = Graph(name)
    m = g.m
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    m.set_editor_property("two_sided", False)
    n = g.noise(0.010, 4)
    fres = g.node("Fresnel", exponent=3.2, base_reflect_fraction=0.05)
    g.out(g.lerp(g.color((0.012, 0.021, 0.018)), g.color((0.034, 0.056, 0.047)), n), "MP_BASE_COLOR")
    g.out(g.op("Add", g.op("Multiply", n, 0.14), 0.04), "MP_ROUGHNESS")
    g.out(g.node("Constant", r=1.0), "MP_SPECULAR")
    g.out(g.link(g.op("Add", g.op("Add", g.op("Multiply", fres, 0.62), 0.24), g.op("Multiply", g.op("Subtract", n, 0.5), 0.35)), g.node("Saturate"), ""), "MP_OPACITY")
    return g.done()


def dust(name, air, blaze=0.0, thick=0.62, smoke=False):
    """One soft puff: thick in its middle, nothing at its rim, torn by noise that travels with it. It carries its own
    light, because Unreal lights see-through things only near the camera. air: its colour by dusk. blaze: how brightly
    the needle's white light burns in it, on the side that faces the machine. smoke: the same thing standing over the
    outer city, so it isn't tied to the plaza's middle and its billows are far bigger."""
    g = Graph(name)
    m = g.m
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", False)

    def custom(code, out, inputs):
        c = g.node("Custom", code=code, output_type=out, description="Dust")
        ins = []
        for nm in inputs:
            ci = unreal.CustomInput()
            ci.set_editor_property("input_name", nm)
            ins.append(ci)
        c.set_editor_property("inputs", ins)
        for nm, src in inputs.items():
            g.link(src, c, nm)
        return c

    F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3
    world, nor = g.node("WorldPosition"), g.node("VertexNormalWS")
    t = g.node("TransformPosition", transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
               transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    local = custom("return L + float3(0.0, 0.0, -14.0 * T);", F3, {"L": g.link(world, t, ""), "T": g.node("Time")})      # it boils slowly

    def torn(scale):
        n = g.node("Noise", scale=scale, levels=4, output_min=0.0, output_max=1.0, quality=1, turbulence=False, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
        return g.link(local, n, "Position")

    big, small = (torn(0.0009), torn(0.0032)) if smoke else (torn(0.011), torn(0.038))
    c = custom("float f = saturate((dot(normalize(N), normalize(V)) - 0.22) / 0.78); float r = length(P.xy) / 100.0;"
               " float body = saturate((A * 0.55 + B * 0.45) * 3.0 - 0.95);"
               " float soft = f * f * (3.0 - 2.0 * f);"
               f" return saturate(soft * lerp(0.10, 1.0, body) * {thick})" + (";" if smoke else " * saturate(1.3 - r / 170.0) * saturate((P.z + 150.0) / 260.0) * saturate((D - 250.0) / 1600.0);"),
               F1, {"P": world, "N": nor, "V": g.node("CameraVectorWS"), "A": big, "B": small, "D": g.node("PixelDepth")})
    e = custom("float3 n = normalize(N); float r = length(P.xy) / 100.0; float3 rad = float3(P.xy / max(length(P.xy), 1.0), 0.0);"
               f" float3 dusk = float3({air[0]}, {air[1]}, {air[2]}) * lerp(0.50, 1.25, n.z * 0.5 + 0.5) * lerp(0.75, 1.2, B);"
               " float lit = pow(saturate(dot(n, normalize(float3(-rad.xy, 0.25))) * 0.5 + 0.5), 1.4);"
               f" return dusk + float3(0.84, 0.92, 1.0) * {blaze} * exp(-r / 42.0) * (0.16 + 0.84 * lit) * lerp(0.7, 1.25, B);",
               F3, {"P": world, "N": nor, "B": small})
    g.out(e, "MP_EMISSIVE_COLOR")
    fade = g.node("DepthFade", fade_distance_default=320.0)                    # no hard line where a puff meets the paving
    if MEL.connect_material_expressions(c, "", fade, "InOpacity") or MEL.connect_material_expressions(c, "", fade, "Opacity"):
        g.out(fade, "MP_OPACITY")
    else:
        log("depth fade skipped for", name)
        g.out(c, "MP_OPACITY")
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
        "M_MO_Limestone": rock("M_MO_Limestone", SX="2.2", SZ="0.95", TINT="1.30, 1.38, 1.43", BUMP="1.15", RUNS="0.8"),
        "M_MO_LimestonePlain": rock("M_MO_LimestonePlain", BLOCKS="0.0", SCALE="2.6", TINT="1.30, 1.38, 1.43", BUMP="1.3", RUNS="0.7", DUST="0.35"),
        "M_MO_LimestoneEdge": rock("M_MO_LimestoneEdge", BLOCKS="0.0", RUNS="0.35", TINT="1.38, 1.50, 1.58", BUMP="1.7", SCALE="1.7"),
        "M_MO_LimestoneRecess": rock("M_MO_LimestoneRecess", SX="1.8", SZ="0.95", RUNS="1.1", TINT="0.96, 1.05, 1.12"),
        "M_MO_Plaster": rock("M_MO_Plaster", sheet="T_Plaster", BLOCKS="0.0", RUNS="1.0", TINT="1.14, 1.24, 1.32"),
        "M_MO_Marble": rock("M_MO_Marble", SX="2.1", SZ="2.1", DUST="0.55", TINT="0.63, 0.66, 0.735", BUMP="0.75", POLISH="0.34"),
        "M_MO_Cloth": cloth("M_MO_Cloth", (0.42, 0.35, 0.27), 0.45, 0.95),
        "M_MO_Wood": plain("M_MO_Wood", (0.115, 0.072, 0.044), 0.8),
        "M_MO_GoldLeaf": gold("M_MO_GoldLeaf"),
        "M_MO_Interior": windows("M_MO_Interior"),
        "M_MO_Bronze": cast("M_MO_Bronze", GREEN="0.8", BRIGHT="0.85"),
        "M_MO_Stain": plain("M_MO_Stain", (0.17, 0.105, 0.05), 0.85),
        "M_PE_Suit": cloth("M_PE_Suit", (0.76, 0.74, 0.70), 0.20, 0.9),
        "M_PE_Patch": cloth("M_PE_Patch", (0.60, 0.57, 0.51), 0.30, 0.92),
        "M_MO_Flame": glow("M_MO_Flame", (1.0, 0.50, 0.17), 14.0),
        "M_PE_White": plain("M_PE_White", (0.74, 0.72, 0.68), 0.5),
        "M_PE_Skin": cloth("M_PE_Skin", (0.20, 0.112, 0.070), 0.42, 0.55),
        "M_PE_Hair": cloth("M_PE_Hair", (0.030, 0.025, 0.023), 0.75, 0.6),
        "M_PE_Trim": gold("M_PE_Trim"),
        "M_PE_Brass": plain("M_PE_Brass", (0.48, 0.32, 0.12), 0.34, 1.0),
        "M_PE_Boot": cloth("M_PE_Boot", (0.075, 0.064, 0.054), 0.3, 0.85),
        "M_MA_Bronze": cast("M_MA_Bronze", GREEN="1.3", BRIGHT="1.35"),
        "M_MA_Worn": cast("M_MA_Worn", GREEN="0.25", BRIGHT="1.75", POLISH="0.14"),
        "M_MA_Glass": glass("M_MA_Glass"),
        "M_MA_Iron": cast("M_MA_Iron", GREEN="0.35", BRIGHT="0.42", POLISH="-0.12"),
        "M_MA_Dust": dust("M_MA_Dust", (0.24, 0.205, 0.205), 3.6),
        "M_MA_DustDusk": dust("M_MA_DustDusk", (0.23, 0.165, 0.155), thick=0.40),
        "M_CI_Earth": rock("M_CI_Earth", sheet="T_Plaster", BLOCKS="0.0", SCALE="6.0", RUNS="0.2", DUST="0.9", TINT="0.62, 0.60, 0.60", BUMP="1.4"),
        "M_CI_Smoke": dust("M_CI_Smoke", (0.022, 0.016, 0.017), thick=0.55, smoke=True),
        "M_PE_Eye": plain("M_PE_Eye", (0.46, 0.43, 0.40), 0.25),
        "M_PE_Grey": cloth("M_PE_Grey", (0.27, 0.26, 0.25), 0.35, 0.75),
        "M_PE_Ember": glow("M_PE_Ember", (1.0, 0.035, 0.012), 5.0),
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
            stamp = hashlib.md5(fh.read()[4096:]).hexdigest() + ("-nanite" if NANITE else "-full") + ("-5" if "SM_PE_" in name else "")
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
        if ("_PE_" in name or "_CI_" in name) and "Smoke" not in name:       # thousands of these, so far ones drop to a few hundred triangles
            try:
                o = unreal.StaticMeshReductionOptions() if hasattr(unreal, "StaticMeshReductionOptions") else unreal.EditorScriptingMeshReductionOptions()
                kind = unreal.StaticMeshReductionSettings if hasattr(unreal, "StaticMeshReductionSettings") else unreal.EditorScriptingMeshReductionSettings
                o.set_editor_property("auto_compute_lod_screen_size", False)
                o.set_editor_property("reduction_settings", [kind(a, b) for a, b in ((1.0, 1.0), (0.34, 0.40), (0.13, 0.15), (0.045, 0.07)) ] if "_PE_" in name else [kind(a, b) for a, b in ((1.0, 1.0), (0.45, 0.22), (0.14, 0.09), (0.045, 0.035))])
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
    put("SM_MA_Lifts")
    if "SM_MA_Plug" in sm:                     # the old stone is whole until the blow, then these pieces of it lift
        put("SM_MA_Plug", label="Stone_Plug")
        put("SM_MA_Slabs", label="Strike_Slabs")
    put("SM_MA_Needle", ml.NEEDLE_DOWN).static_mesh_component.set_editor_property("cast_shadow", False)    # the strike's light sits inside its point
    b = put("SM_MA_Beam", label="Strike_Beam")
    b.static_mesh_component.set_editor_property("cast_shadow", False)
    if "SM_MA_Dust" in sm:
        d = put("SM_MA_Dust", label="Strike_Dust")
        d.static_mesh_component.set_editor_property("cast_shadow", False)
        w, h = ps.strike_dust(0.7)
        d.set_actor_scale3d(unreal.Vector(w, w, h))        # as it stands half a second after the blow; the sequence grows it
        d = put("SM_MA_Dust", z=-2500.0, label="Rise_Dust")       # waits far below; the sequence brings it up as the doors move
        d.static_mesh_component.set_material(0, EAL.load_asset(f"{MATS}/M_MA_DustDusk"))
        d.static_mesh_component.set_editor_property("cast_shadow", False)
    by = {}
    for p in ml.crew():
        by.setdefault(p["mesh"], []).append(p)
    for m, items in by.items():
        if m in sm:
            many("Machine_Crew_", m, items)
    for name, z, cd, radius, src in (("Strike_Light", 2.6, 130000.0, 42000.0, 170.0), ("Strike_Pit", -14.0, 60000.0, 9000.0, 150.0)):
        a = spawn(unreal.PointLight, 0, 0, z, label=name)
        c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=cd, light_color=unreal.Color(r=214, g=232, b=255),
                         attenuation_radius=radius, source_radius=src, soft_source_radius=src, volumetric_scattering_intensity=0.35).items():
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
    star = ps._granary()[0]
    for p in pl.layout() + pl.clutter() + pl.crowd():
        m = p["mesh"]
        if m not in sm:
            continue
        if "_CI_" in m or "_PE_" in m:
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
        if "Granary" in m and math.hypot(p["x"] - star["x"], p["y"] - star["y"]) < 1:      # what is left of the daylight, inside the one we enter
            yaw = math.radians(p["yaw"])
            for w in ps.granary_lights():
                u, v, h = w["at"]
                cls, comp = (unreal.SpotLight, unreal.SpotLightComponent) if w["inner"] else (unreal.PointLight, unreal.PointLightComponent)
                a = spawn(cls, p["x"] + u * math.cos(yaw) - v * math.sin(yaw), p["y"] + u * math.sin(yaw) + v * math.cos(yaw), p["z"] + h, pitch=-90 if w["inner"] else 0, label=w["name"])
                lc = a.get_component_by_class(comp)
                lc.set_mobility(unreal.ComponentMobility.MOVABLE)
                r, g, b = w["rgb"]
                put = dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=w["cd"], light_color=unreal.Color(r=r, g=g, b=b), attenuation_radius=4200.0,
                           source_radius=w["size"], cast_shadows=True, volumetric_scattering_intensity=2.5 if w["name"] == "Hatch" else 0.2)
                if w["inner"]:
                    put.update(inner_cone_angle=w["inner"], outer_cone_angle=w["outer"])
                for k, val in put.items():
                    lc.set_editor_property(k, val)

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
        if "Smoke" in m:
            comp.set_editor_property("cast_shadow", False)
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
    for k, v in dict(fog_density=0.0048, fog_height_falloff=0.035, start_distance=16000.0, fog_cutoff_distance=2000000.0, fog_max_opacity=0.86,
                     enable_volumetric_fog=True, volumetric_fog_distance=42000.0, volumetric_fog_extinction_scale=0.55,
                     volumetric_fog_scattering_distribution=0.35).items():
        try:
            f.set_editor_property(k, v)
        except Exception as e:  # noqa: BLE001
            log("fog setting skipped", k, str(e)[:80])
    try:                                         # a second, even haze, so the far city fades into the sky instead of ending in a line
        far = f.get_editor_property("second_fog_data")
        for k, v in dict(fog_density=0.0045, fog_height_falloff=0.002, fog_height_offset=0.0).items():
            far.set_editor_property(k, v)
        f.set_editor_property("second_fog_data", far)
    except Exception as e:  # noqa: BLE001
        log("second haze skipped", str(e)[:120])
    for k in ("fog_inscattering_luminance", "fog_inscattering_color"):
        try:
            f.set_editor_property(k, unreal.LinearColor(0.080, 0.050, 0.056, 1))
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

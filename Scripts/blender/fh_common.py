"""Shared helpers for the Five Hearts Blender scripts.

Units are metres, +Y is north, +X is east, and z = 0 is sea level on Jaladhi.
Run a script with plain Python once Blender's module is installed (see README.md):

    python3 Scripts/blender/jaladhi_layout.py
"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "Renders", "blender")  # Renders/ is ignored by Git


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    return sc


_mats = {}


def mat(name, color, rough=0.8, alpha=1.0, emit=0.0, metal=0.0):
    """A simple Principled material, cached by name. color is (r, g, b) in 0..1."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*color, alpha)  # used by Workbench previews
    _mats[name] = m
    return m


def _finish(obj, name, m, coll):
    obj.name = name
    if m:
        obj.data.materials.append(m)
    if coll:
        for c in obj.users_collection:
            c.objects.unlink(obj)
        coll.objects.link(obj)
    return obj


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def box(name, center, size, m=None, coll=None, rot=(0, 0, 0)):
    """An axis box: center (x, y, z), size (dx, dy, dz), rotation in degrees."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center,
                                    rotation=tuple(math.radians(r) for r in rot))
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, name, m, coll)


def cyl(name, center, radius, depth, m=None, coll=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=center,
                                        rotation=tuple(math.radians(r) for r in rot))
    return _finish(bpy.context.object, name, m, coll)


def sphere(name, center, size, m=None, coll=None):
    """An ellipsoid with diameters size (dx, dy, dz)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.5, location=center)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, name, m, coll)


def limb(name, a, b, r_a, r_b=None, m=None, coll=None):
    """A tapered round segment from point a to point b (a cone frustum), for arms and legs."""
    a, b = Vector(a), Vector(b)
    d = b - a
    r_b = r_a if r_b is None else r_b
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r_a, radius2=r_b, depth=d.length,
                                    location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    _finish(o, name, m, coll)
    # a ball at the joint so segments read as one limb
    sphere(name + "_joint", a, (2 * r_a,) * 3, m, coll)
    return o


def text(label, loc, size, m, coll=None, rot=(90, 0, 0)):
    """A flat text label (for section drawings). rot (90,0,0) faces -Y; (90,0,90) faces +X."""
    bpy.ops.object.text_add(location=loc, rotation=tuple(math.radians(r) for r in rot))
    o = bpy.context.object
    o.data.body = label
    o.data.size = size
    o.data.align_x = "LEFT"
    return _finish(o, "label_" + label[:24], m, coll)


def sun_and_sky(elevation_deg=14, azimuth_deg=120, strength=3.0):
    """Golden morning: a low sun from the east-south-east and a physical sky."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sun_elevation = math.radians(elevation_deg)
        sky.sun_rotation = math.radians(azimuth_deg)
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.35
    except Exception:
        bg.inputs["Color"].default_value = (0.75, 0.82, 0.9, 1)
    bpy.ops.object.light_add(type="SUN")
    s = bpy.context.object
    s.data.energy = strength
    s.data.color = (1.0, 0.86, 0.66)
    s.rotation_euler = (math.radians(90 - elevation_deg), 0, math.radians(azimuth_deg + 90))
    return s


def camera(name, loc, look_at, lens=35, ortho_scale=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.name = name
    c.data.clip_end = 30000
    c.data.clip_start = 1
    direction = Vector(look_at) - Vector(loc)
    c.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale:
        c.data.type = "ORTHO"
        c.data.ortho_scale = ortho_scale
    else:
        c.data.lens = lens
    return c


def render(cam, filename, width=1280, height=720, samples=24, engine="CYCLES", hide=(), show_only=None):
    """Render one camera to Renders/blender/<filename>.png. hide: collections to hide."""
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.engine = engine
    if engine == "CYCLES":
        sc.cycles.device = "CPU"
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 4
    for c in bpy.data.collections:
        hidden = c.name in hide or (show_only is not None and c.name not in show_only)
        c.hide_render = hidden
    os.makedirs(OUT, exist_ok=True)
    sc.render.filepath = os.path.join(OUT, filename + ".png")
    bpy.ops.render.render(write_still=True)
    for c in bpy.data.collections:
        c.hide_render = False
    print("rendered", sc.render.filepath)
    return sc.render.filepath


def save_blend(filename):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, filename + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=p)
    print("saved", p)
    return p


def export_fbx(filename, collections=None):
    """Export for Unreal: metres in Blender become centimetres in Unreal (scale 1.0, apply units)."""
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, filename + ".fbx")
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and (collections is None or any(c.name in collections for c in o.users_collection)):
            o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=p, use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z")
    print("exported", p)
    return p


def arg(flag):
    return flag in sys.argv

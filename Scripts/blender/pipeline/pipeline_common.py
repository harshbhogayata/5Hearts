"""Shared rules for the asset pipeline: names, triangle budgets, the scale figure and FBX export.

Used by clean_generated.py and test_clean.py. Units are metres, Z is up, and every asset faces
+X, which is forward in Unreal. Docs/build/asset-pipeline.md explains the rules in plain words.
"""
import csv
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # Scripts/blender, for fh_common

import bpy  # noqa: E402

from fh_common import REPO, box, limb, mat, sphere  # noqa: E402

BUILD_LIST = os.path.join(REPO, "Docs", "build", "chapters-01-02-build-list.csv")
ID_RE = re.compile(r"^[A-Z]+-\d+$")
PART_RE = re.compile(r"^[A-Za-z0-9]+$")

# LOD0 triangle budgets, by the id's prefix and the asset's largest real size.
# (prefix, largest size up to this many metres, LOD0 triangles, kind, Nanite suggested)
# Generated models arrive with 0.5 to 1 million triangles, so the cleaner nearly always reduces.
BUDGETS = [
    ("PROP", 0.6, 8_000, "hand prop", False),
    ("PROP", 3.0, 20_000, "prop", False),
    ("PROP", math.inf, 40_000, "large prop", True),
    ("BOAT", 6.0, 40_000, "small boat", True),
    ("BOAT", 20.0, 80_000, "working boat", True),
    ("BOAT", math.inf, 150_000, "ship or floating structure", True),
    ("CRE", 2.0, 30_000, "small creature (rigged later)", False),
    ("CRE", math.inf, 80_000, "large creature base mesh", False),
    ("CHR", math.inf, 30_000, "costume or armour piece", False),
    ("SET", 10.0, 60_000, "set piece", True),
    ("SET", math.inf, 300_000, "large set piece", True),
    ("FX", math.inf, 5_000, "effect mesh", False),
]
DEFAULT_BUDGET = (20_000, "unlisted asset", False)
KIT_FACTOR = 0.5  # a kit piece is one of many copies, so it gets half the budget

# Each LOD keeps this share of LOD0's triangles. These match the reduction Unreal's own
# auto-LODs use for most LOD groups (100%, 50%, 25%, 12.5%).
LOD_RATIOS = (1.0, 0.5, 0.25, 0.125)


def lookup(asset_id):
    """The build-list row for an id like BOAT-03, or None when it isn't listed."""
    if not os.path.exists(BUILD_LIST):
        return None
    with open(BUILD_LIST, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("id") == asset_id:
                return row
    return None


def budget_for(asset_id, largest_size_m, build_type=None):
    """(triangles, kind, nanite_suggested) for LOD0, from the id prefix and real size."""
    prefix = asset_id.split("-")[0]
    for p, up_to, tris, kind, nanite in BUDGETS:
        if p == prefix and largest_size_m <= up_to:
            break
    else:
        tris, kind, nanite = DEFAULT_BUDGET
    if build_type == "kit":
        tris, kind = int(tris * KIT_FACTOR), kind + ", kit piece"
    return tris, kind, nanite


def asset_name(asset_id, part=None):
    """Unreal static mesh name: SM_BOAT-03, or SM_PROP-50_crate for one piece of a kit."""
    return f"SM_{asset_id}" + (f"_{part}" if part else "")


def material_name(asset_id, part=None, index=0, count=1):
    base = f"M_{asset_id}" + (f"_{part}" if part else "")
    return base if count == 1 else f"{base}_{index + 1}"


def texture_name(asset_id, part, role):
    return f"T_{asset_id}" + (f"_{part}" if part else "") + f"_{role}"


# ---------------------------------------------------------------------------- scale figure

def human_figure(coll, height=1.8):
    """A plain standing figure, feet at z = 0, facing +X, for scale in previews.
    Returns an empty that carries the figure; move the empty to move the figure."""
    s = height / 1.8
    m = mat("scale_figure", (0.32, 0.46, 0.62), 0.7)
    root = bpy.data.objects.new(f"scale_figure_{height:.1f}m", None)
    coll.objects.link(root)
    parts = []
    for side in (-1, 1):
        y = 0.11 * side * s
        parts.append(limb(f"fig_leg{side}", (0, y, 0.08 * s), (0, y, 0.92 * s), 0.07 * s, 0.085 * s, m, coll))
        parts.append(box(f"fig_foot{side}", (0.05 * s, y, 0.04 * s), (0.26 * s, 0.1 * s, 0.08 * s), m, coll))
        parts.append(limb(f"fig_arm{side}", (0, 0.24 * side * s, 1.45 * s), (0.02 * s, 0.27 * side * s, 0.82 * s),
                          0.05 * s, 0.04 * s, m, coll))
    parts.append(box("fig_hips", (0, 0, 0.98 * s), (0.22 * s, 0.36 * s, 0.18 * s), m, coll))
    parts.append(limb("fig_torso", (0, 0, 1.05 * s), (0, 0, 1.45 * s), 0.16 * s, 0.2 * s, m, coll))
    parts.append(limb("fig_neck", (0, 0, 1.47 * s), (0, 0, 1.58 * s), 0.05 * s, None, m, coll))
    parts.append(sphere("fig_head", (0.01 * s, 0, 1.685 * s), (0.2 * s, 0.17 * s, 0.23 * s), m, coll))
    for o in list(coll.objects):
        if o.name.startswith("fig_"):
            o.parent = root
    return root


# ---------------------------------------------------------------------------- FBX export

def export_fbx(path, objects, embed_textures=True):
    """Export the given objects for Unreal with the same axis and unit settings as
    fh_common.export_fbx (metres in Blender arrive as centimetres in Unreal, at true size).

    Unlike fh_common.export_fbx this also exports empties, which is how a LOD group is written.
    Textures are embedded so the FBX stands alone; Unreal unpacks them on import."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"EMPTY", "MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z",
        mesh_smooth_type="FACE",  # write smoothing groups so Unreal doesn't warn about missing ones
        use_mesh_modifiers=True, add_leaf_bones=False, use_custom_props=False, bake_anim=False,
        path_mode="COPY" if embed_textures else "STRIP", embed_textures=embed_textures)
    return path

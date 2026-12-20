"""Clean a generated or scanned model into an Unreal-ready static mesh.

TRELLIS.2 (see Cloud/trellis/) and photo scans give a dense mesh at no particular size, turned
any way, with its pivot wherever the generator left it. This script turns one into an asset that
drops into Unreal at true size, sits on the ground at its pivot and has LODs:

    python3 Scripts/blender/pipeline/clean_generated.py raw.glb --id BOAT-03 --length 7.5
    python3 Scripts/blender/pipeline/clean_generated.py bucket.obj --id PROP-08 --height 0.35
    python3 Scripts/blender/pipeline/clean_generated.py crate.glb --id PROP-50 --part crate --height 0.5

Steps, in order: import (GLB, glTF, OBJ, FBX, PLY, STL); join into one mesh with transforms
applied; merge by distance; remove degenerate faces, duplicate faces, loose vertices and edges and
small floating fragments; fix normals so they point outward; stand it up (--rotate) and turn its
long side onto X; scale to the real size given; put the pivot at the base centre; decimate to a
triangle budget; make LODs; keep the UVs and textures (unwrap only if there are none); name
everything by the tracker id; export FBX at true size; render a 4-view Workbench turnaround with a
1.8 m figure; write a JSON report.

Output goes to Renders/blender/pipeline/<SM name>/ (ignored by Git):
    SM_BOAT-03.fbx                 LOD0 to LOD3 in one LOD group, textures embedded
    lods/SM_BOAT-03_LOD1.fbx ...   each lower LOD on its own, as a fallback (see below)
    textures/T_BOAT-03_*.png       the model's textures, renamed, for building materials in Unreal
    SM_BOAT-03_turnaround.png      4 views with a 1.8 m figure and a ground grid
    SM_BOAT-03_lods.png            the LODs side by side, flat shaded
    SM_BOAT-03_report.json         sizes, triangles per LOD, open edges, UV and material status, warnings

The asset faces +X, which is forward in Unreal. The straightening step can only find the long
side, not which end is the front: if the bow or face points the wrong way on the turnaround,
run again with --turn 180 (or 90 / -90).

How Unreal reads the LODs (what this script relies on):
- Epic's page "Importing Static Mesh LODs using FBX" (Unreal 5.9 docs, checked 20 Dec 2026):
  LODs come in from an FBX LOD group, and "Import Mesh LODs" (Mesh > Advanced in the import
  dialog) must be on, otherwise only the group's base mesh is imported. All LODs must share the
  same pivot and occupy the same space. The docs set no naming rule for LODs: the order of the
  group's children is the LOD order, and names follow the default naming rules.
- Blender's FBX exporter writes an empty as an FBX LOD group when the empty has the custom
  property fbx_type = "LodGroup" (io_scene_fbx/export_fbx_bin.py, fbx_data_empty_elements, in
  Blender 5.3). test_clean.py reads the written file back and checks for a "LodGroup" node
  attribute with LOD0, LOD1, ... connected in that order.
- The group is named SM_<id> and its children SM_<id>_LOD0, SM_<id>_LOD1, ... (the usual Unreal
  convention). They are created in order and their names sort in the same order, so the LOD
  order holds whichever way an importer reads them.
- Epic's page tells Maya and 3ds Max users to turn on animation export for LODs. That is about
  those exporters; this file has no animation, so bake_anim stays off.
- Fallback: if an import shows only LOD0, check "Import Mesh LODs" first. Otherwise open the mesh
  in the Static Mesh Editor and use LOD Import on each lods/SM_<id>_LOD<n>.fbx.
- With Nanite on, Unreal ignores these LODs and builds its own fallback mesh. The LODs still
  matter for anything that can't use Nanite (glass, some masked materials, non-Nanite platforms).
"""
import argparse
import json
import math
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import bpy  # noqa: E402  (bmesh only exists once bpy is loaded)
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import fh_common  # noqa: E402
import pipeline_common as pc  # noqa: E402
from fh_common import box, camera, collection, contact_sheet, mat, out_dir, render, reset_scene  # noqa: E402

FIGURE_HEIGHT = 1.8


# ---------------------------------------------------------------------------- arguments

def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Clean a generated or scanned model into an Unreal-ready static mesh.")
    p.add_argument("source", help="raw model: .glb .gltf .obj .fbx .ply .stl")
    p.add_argument("--id", required=True, help="tracker id from the build list, e.g. BOAT-03")
    p.add_argument("--part", help="piece name for one part of a kit, e.g. crate gives SM_PROP-50_crate")
    size = p.add_mutually_exclusive_group(required=True)
    size.add_argument("--length", type=float, help="real length in metres: the long side across the ground")
    size.add_argument("--height", type=float, help="real height in metres")
    size.add_argument("--width", type=float, help="real width in metres: the short side across the ground")
    p.add_argument("--tris", type=int, help="LOD0 triangle budget (default: by category and size, see pipeline_common.BUDGETS)")
    p.add_argument("--lods", type=int, default=4, help="number of LODs including LOD0, 1 to 6 (default 4)")
    p.add_argument("--rotate", default="0,0,0", help="X,Y,Z degrees applied first, to stand a model upright")
    p.add_argument("--turn", type=float, default=0.0, help="degrees about Z after straightening, e.g. 180 to put the bow on +X")
    p.add_argument("--no-straighten", action="store_true", help="don't turn the long side onto X")
    p.add_argument("--pivot", choices=("base", "center"), default="base", help="base centre (default) or box centre")
    p.add_argument("--min-part", type=float, default=0.02,
                   help="drop separate pieces smaller than this share of the largest piece (0 keeps everything)")
    p.add_argument("--merge", type=float, default=1e-5, help="merge distance as a share of the model's size")
    p.add_argument("--sharp-angle", type=float, default=40.0, help="edges sharper than this many degrees stay hard")
    p.add_argument("--out", help="output folder (default Renders/blender/pipeline/<SM name>)")
    p.add_argument("--res", default="960x540", help="preview size per view (960x540 or smaller)")
    p.add_argument("--no-render", action="store_true", help="skip the preview renders")
    p.add_argument("--blend", action="store_true", help="also save a .blend for inspection")
    a = p.parse_args(argv)
    if not pc.ID_RE.match(a.id):
        p.error(f"--id should look like BOAT-03, got {a.id!r}")
    if a.part and not pc.PART_RE.match(a.part):
        p.error("--part should be letters and digits only")
    if not 1 <= a.lods <= 6:
        p.error("--lods should be 1 to 6")
    try:
        a.rotate = tuple(float(v) for v in a.rotate.split(","))
        assert len(a.rotate) == 3
    except (ValueError, AssertionError):
        p.error("--rotate takes three numbers, e.g. 90,0,0")
    return a


# ---------------------------------------------------------------------------- mesh helpers

def fresh_scene():
    reset_scene()
    # fh_common caches materials by name; a factory reset deletes them, so empty the caches too.
    fh_common._mats.clear()
    fh_common._slot_mats.clear()


def coords(me):
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(np.float64)


def tri_count(me):
    n = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_total", n)
    return int((n - 2).sum())


def bounds(me):
    co = coords(me)
    return co.min(0), co.max(0)


def island_labels(n_verts, edges):
    """Connected pieces by vertex: an array where verts in the same piece share a label.
    Union-find in numpy (hook to the smaller root, then pointer jumping), fast on millions of edges."""
    parent = np.arange(n_verts, dtype=np.int64)
    if len(edges) == 0:
        return parent
    a, b = edges[:, 0], edges[:, 1]
    while True:
        pa, pb = parent[a], parent[b]
        if np.array_equal(pa, pb):
            return parent
        lo = np.minimum(pa, pb)
        np.minimum.at(parent, pa, lo)
        np.minimum.at(parent, pb, lo)
        while True:
            pp = parent[parent]
            if np.array_equal(pp, parent):
                break
            parent = pp


def mesh_islands(me):
    """(per-vertex piece index, number of pieces)."""
    ed = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ed)
    lab = island_labels(len(me.vertices), ed.reshape(-1, 2).astype(np.int64))
    uniq, inv = np.unique(lab, return_inverse=True)
    return inv, len(uniq)


def gltf_json(path):
    with open(path, "rb") as f:
        if f.read(4) == b"glTF":
            f.read(8)
            length, _ = struct.unpack("<II", f.read(8))
            return json.loads(f.read(length))
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------- steps

def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    info = {"format": ext.lstrip(".")}
    if ext in (".glb", ".gltf"):
        # TRELLIS.2 writes WebP textures (EXT_texture_webp). Blender only loads them with
        # import_webp_texture on, and that option skips PNG/JPEG textures, so set it per file.
        used = gltf_json(path).get("extensionsUsed", [])
        info["webp_textures"] = "EXT_texture_webp" in used
        bpy.ops.import_scene.gltf(filepath=path, import_webp_texture=info["webp_textures"])
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)  # converts OBJ's Y-up to Blender's Z-up
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".ply":
        bpy.ops.wm.ply_import(filepath=path)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=path)
    else:
        raise SystemExit(f"Can't read {ext} files: use GLB, glTF, OBJ, FBX, PLY or STL.")
    return [o for o in bpy.data.objects if o not in before], info


def join_meshes(objs, name):
    """Bake every object's transform (and its parents') into its mesh, then join them all."""
    meshes = [o for o in objs if o.type == "MESH" and len(o.data.polygons)]
    if not meshes:
        raise SystemExit("No mesh with faces in the file.")
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.modifiers.clear()
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
    for o in objs:
        if o not in meshes:
            bpy.data.objects.remove(o, do_unlink=True)
    target = max(meshes, key=lambda o: len(o.data.polygons))
    if len(meshes) > 1:
        with bpy.context.temp_override(active_object=target, object=target,
                                       selected_objects=meshes, selected_editable_objects=meshes):
            bpy.ops.object.join()
    target.name = name
    target.data.name = name
    return target, len(meshes)


def merge_and_clean(obj, dist):
    """Merge by distance, then remove degenerate and duplicate faces and loose verts and edges."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    v0, f0 = len(bm.verts), len(bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist)
    merged = v0 - len(bm.verts)
    f1 = len(bm.faces)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges[:])
    degenerate = f1 - len(bm.faces)
    bm.verts.index_update()
    seen, dup = set(), []
    for f in bm.faces:
        key = tuple(sorted(v.index for v in f.verts))
        if key in seen:
            dup.append(f)
        else:
            seen.add(key)
    if dup:
        bmesh.ops.delete(bm, geom=dup, context="FACES_ONLY")
    wire = [e for e in bm.edges if not e.link_faces]
    if wire:
        bmesh.ops.delete(bm, geom=wire, context="EDGES")
    lone = [v for v in bm.verts if not v.link_faces]
    if lone:
        bmesh.ops.delete(bm, geom=lone, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.update()
    return {"merged_vertices": merged, "degenerate_faces_removed": max(degenerate, 0),
            "duplicate_faces_removed": len(dup), "loose_edges_removed": len(wire),
            "loose_vertices_removed": len(lone), "faces_before": f0}


def drop_fragments(obj, min_part):
    """Remove separate pieces much smaller than the largest piece: the floating crumbs
    generators and scanners leave around a model. Done before measuring, so they can't
    throw off the size or the pivot."""
    me = obj.data
    inv, k = mesh_islands(me)
    co = coords(me)
    mins = np.full((k, 3), np.inf)
    maxs = np.full((k, 3), -np.inf)
    np.minimum.at(mins, inv, co)
    np.maximum.at(maxs, inv, co)
    diag = np.linalg.norm(maxs - mins, axis=1)
    loop_start = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_start", loop_start)
    corner_vert = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", corner_vert)
    faces_per = np.bincount(inv[corner_vert[loop_start]], minlength=k)
    small = diag < min_part * diag.max() if min_part > 0 else np.zeros(k, bool)
    drop = np.nonzero(small[inv])[0]
    if len(drop):
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in drop], context="VERTS")
        bm.to_mesh(me)
        bm.free()
        me.update()
    return {"pieces_found": int(k), "pieces_removed": int(small.sum()),
            "fragment_faces_removed": int(faces_per[small].sum())}


def fix_normals(obj, sharp_deg):
    """Point every face outward, then shade smooth with hard edges above sharp_deg."""
    me = obj.data
    me.update()
    before = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("normal", before)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lim = math.radians(sharp_deg)
    hard = 0
    for e in bm.edges:
        sharp = len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim
        e.smooth = not sharp
        hard += sharp
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    if "custom_normal" in me.attributes:  # imported custom normals no longer match the cleaned mesh
        me.attributes.remove(me.attributes["custom_normal"])
    me.update()
    after = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("normal", after)
    flipped = int(((before.reshape(-1, 3) * after.reshape(-1, 3)).sum(1) < 0).sum())
    return {"faces_flipped_outward": flipped, "hard_edges": hard}


def straighten(obj):
    """Turn about Z so the footprint's smallest bounding rectangle lines up with X and Y,
    long side on X. Returns the angle in degrees. Leaves an already square-on model alone."""
    co = coords(obj.data)[:, :2]
    if len(co) > 60000:
        co = co[np.random.default_rng(0).choice(len(co), 60000, replace=False)]
    c = co - co.mean(0)

    def area(deg):
        t = math.radians(deg)
        x = c[:, 0] * math.cos(t) - c[:, 1] * math.sin(t)
        y = c[:, 0] * math.sin(t) + c[:, 1] * math.cos(t)
        return (x.max() - x.min()) * (y.max() - y.min())

    coarse = np.arange(0, 90, 0.5)
    best = float(coarse[np.argmin([area(a) for a in coarse])])
    fine = np.arange(best - 0.5, best + 0.5, 0.05)
    best = float(fine[np.argmin([area(a) for a in fine])])
    if area(best) > 0.99 * area(0.0):
        best = 0.0
    if best:
        obj.data.transform(Matrix.Rotation(math.radians(best), 4, "Z"))
    lo, hi = bounds(obj.data)
    if hi[1] - lo[1] > 1.005 * (hi[0] - lo[0]):  # clearly longer, not a round thing's rounding error
        obj.data.transform(Matrix.Rotation(math.radians(90), 4, "Z"))
        best += 90.0
    return best


def place(obj, axis, size, pivot):
    """Scale uniformly so the chosen side is `size` metres, then move the pivot."""
    lo, hi = bounds(obj.data)
    dims = hi - lo
    current = {"length": dims[0], "width": dims[1], "height": dims[2]}[axis]
    if current <= 0:
        raise SystemExit(f"The model has no {axis} to scale.")
    s = size / current
    obj.data.transform(Matrix.Scale(s, 4))
    lo, hi = bounds(obj.data)
    centre = (lo + hi) / 2
    target = Vector((centre[0], centre[1], lo[2] if pivot == "base" else centre[2]))
    obj.data.transform(Matrix.Translation(-target))
    obj.data.update()
    return s


def decimated_copy(src, ratio, name, coll):
    """A copy of src reduced to `ratio` of its triangles (collapse decimation keeps UVs)."""
    obj = bpy.data.objects.new(name, src.data.copy())
    coll.objects.link(obj)
    if ratio < 0.999:
        mod = obj.modifiers.new("decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        old = obj.data
        obj.modifiers.clear()
        obj.data = me
        bpy.data.meshes.remove(old)
    obj.data.name = name
    return obj


def unwrap(obj):
    # Edit-mode operators need the real active object; a context override isn't enough for them.
    for o in bpy.context.scene.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")


def drop_unused_slots(me):
    """Remove material slots no face uses (e.g. left behind by removed fragments)."""
    if not me.materials:
        return 0
    idx = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", idx)
    idx = np.clip(idx, 0, len(me.materials) - 1)
    used = sorted(set(np.unique(idx).tolist()))
    dropped = len(me.materials) - len(used)
    if dropped:
        keep = [me.materials[i] for i in used]
        remap = np.zeros(len(me.materials), np.int32)
        for new, old in enumerate(used):
            remap[old] = new
        me.materials.clear()
        for m in keep:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", remap[idx])
        me.update()
    return dropped


ROLE_BY_SOCKET = {"Base Color": "BaseColor", "Normal": "Normal", "Roughness": "Roughness",
                  "Metallic": "Metallic", "Alpha": "Opacity", "Emission Color": "Emissive",
                  "Occlusion": "Occlusion"}


def texture_role(node):
    """What an image feeds, found by following its links to the shader (e.g. BaseColor, Normal,
    MetallicRoughness for glTF's packed map)."""
    reached, todo, seen = set(), [node], set()
    while todo:
        n = todo.pop()
        if n.name in seen:
            continue
        seen.add(n.name)
        for out in n.outputs:
            for link in out.links:
                to = link.to_node
                if to.bl_idname == "ShaderNodeBsdfPrincipled" or to.bl_idname == "ShaderNodeGroup":
                    reached.add(link.to_socket.name)
                else:
                    todo.append(to)
    if "Base Color" in reached:
        return "BaseColor"
    if {"Metallic", "Roughness"} <= reached:
        return "MetallicRoughness"
    for socket, role in ROLE_BY_SOCKET.items():
        if socket in reached:
            return role
    return "Texture"


def tidy_materials(obj, asset_id, part, tex_dir, warnings):
    """Name materials M_<id> and save their textures as T_<id>_<role>.png. The FBX embeds
    the PNGs (not the WebP originals, which Unreal may not read)."""
    me = obj.data
    dropped = drop_unused_slots(me)
    if not any(me.materials):
        me.materials.clear()
        me.materials.append(mat(pc.material_name(asset_id, part), (0.6, 0.6, 0.6), 0.7))
        warnings.append("No material in the source: added a grey placeholder slot.")
        placeholder = True
    else:
        placeholder = False
    out, used, done = [], {}, {}
    count = len(me.materials)
    for i, m in enumerate(me.materials):
        if m is None:
            m = mat(pc.material_name(asset_id, part, i, count), (0.6, 0.6, 0.6), 0.7)
            me.materials[i] = m
            warnings.append(f"Material slot {i + 1} was empty: filled with a grey placeholder ({m.name}).")
        m.name = pc.material_name(asset_id, part, i, count)
        entry = {"name": m.name, "textures": []}
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.bl_idname != "ShaderNodeTexImage" or n.image is None:
                continue
            img = n.image
            if img.name in done:
                n.image = done[img.name][0]
                entry["textures"].append(done[img.name][1])
                continue
            role = texture_role(n)
            used[role] = used.get(role, 0) + 1
            tname = pc.texture_name(asset_id, part, role) + ("" if used[role] == 1 else f"_{used[role]}")
            w, h = img.size
            t = {"role": role, "name": tname, "size": [w, h], "source_format": img.file_format}
            if w == 0 or h == 0:
                warnings.append(f"Texture {img.name} has no pixels (missing file?).")
                t["file"] = None
            else:
                os.makedirs(tex_dir, exist_ok=True)
                path = os.path.join(tex_dir, tname + ".png")
                img.file_format = "PNG"
                img.save(filepath=path)
                new = bpy.data.images.load(path)
                new.name = tname
                new.colorspace_settings.name = img.colorspace_settings.name
                n.image = new
                t["file"] = os.path.relpath(path, os.path.dirname(tex_dir))
                if max(w, h) > 4096:
                    warnings.append(f"{tname} is {w}x{h}; Unreal textures above 4096 cost a lot of memory.")
                if w & (w - 1) or h & (h - 1):
                    warnings.append(f"{tname} is {w}x{h}, not a power of two, so Unreal can't mip-map it well.")
            done[img.name] = (n.image, t)
            entry["textures"].append(t)
        out.append(entry)
    textured = any(e["textures"] for e in out)
    status = "placeholder" if placeholder else ("textured" if textured else "colour only, no textures")
    return {"status": status, "unused_slots_removed": dropped, "materials": out}


def mesh_checks(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    over = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    wire = sum(1 for e in bm.edges if e.is_wire)
    bm.free()
    _, pieces = mesh_islands(me)
    return {"open_boundary_edges": boundary, "edges_with_3plus_faces": over, "wire_edges": wire,
            "non_manifold_edges": boundary + over + wire, "pieces": pieces}


def uv_report(me):
    if not me.uv_layers:
        return {"layers": [], "inside_0_1": None}
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    inside = bool(len(uv) == 0 or (uv.min() >= -1e-4 and uv.max() <= 1 + 1e-4))
    return {"layers": [u.name for u in me.uv_layers], "inside_0_1": inside}


# ---------------------------------------------------------------------------- previews

VIEWS = [  # (label, azimuth of the camera in degrees from +X, elevation)
    ("front", 0, 10),
    ("right", -90, 10),
    ("back", 180, 10),
    ("three-quarter", -40, 30),
]


def view_frame(points, az, el, aspect, pad=1.12):
    """Camera location, look-at point and ortho scale that fit `points` in an ortho view."""
    az, el = math.radians(az), math.radians(el)
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    right = (-d).cross(Vector((0, 0, 1))).normalized()
    up = right.cross(-d).normalized()
    pr = [p.dot(right) for p in points]
    pu = [p.dot(up) for p in points]
    pd = [p.dot(d) for p in points]
    centre = right * (max(pr) + min(pr)) / 2 + up * (max(pu) + min(pu)) / 2
    scale = max(max(pr) - min(pr), (max(pu) - min(pu)) * aspect) * pad
    loc = centre + d * (max(pd) + 2.0 + scale)
    return loc, centre, scale, right, up


def box_corners(lo, hi):
    return [Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


def grid_step(dims):
    """Ground grid spacing in metres, from the asset's size: 10 m for very big assets, 1 m for
    most, 10 cm for hand-sized ones. Every tenth line is drawn bold."""
    big = float(dims.max())
    return 10.0 if big > 40 else (1.0 if big >= 1.5 else 0.1)


def setup_preview_scene(lo, hi, textured):
    sc = bpy.context.scene
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "TEXTURE" if textured else "MATERIAL"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_object_outline = True
    sc.display.render_aa = "8"
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("preview_bg")
    sc.world.color = (0.09, 0.09, 0.1)

    dims = hi - lo
    big = float(max(dims.max(), FIGURE_HEIGHT))
    step = grid_step(dims)
    ext = math.ceil((big / 2 + 3.0) / step) * step
    g = collection("ground")
    ground = mat("preview_ground", (0.42, 0.42, 0.4), 0.9)
    line = mat("preview_grid", (0.22, 0.22, 0.22), 0.9)
    box("ground", (0, 0, -0.008), (2 * ext, 2 * ext, 0.01), ground, g)
    n = int(round(ext / step))
    for i in range(-n, n + 1):
        w = step * (0.03 if i % 10 else 0.06)
        box(f"grid_x{i}", (i * step, 0, -0.0025), (w, 2 * ext, 0.002), line, g)
        box(f"grid_y{i}", (0, i * step, -0.0025), (2 * ext, w, 0.002), line, g)
    # a red arrow on the ground in front of the asset, pointing +X (Unreal's forward)
    red = mat("preview_forward", (0.85, 0.12, 0.08), 0.6)
    size = float(max(dims[0], dims[1]))
    length = max(0.35 * size, 0.25)
    x0 = hi[0] + 0.1 * length
    thick = 0.03 * length
    box("forward_shaft", (x0 + length * 0.3, 0, thick / 2), (length * 0.6, length * 0.14, thick), red, g)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=length * 0.26, depth=length * 0.4,
                                    location=(x0 + length * 0.8, 0, thick / 2), rotation=(0, math.radians(90), 0))
    head = bpy.context.object
    head.scale = (thick / (length * 0.26), 1, 1)  # flatten the cone into a triangle lying on the ground
    head.name = "forward_head"
    head.data.materials.append(red)
    for c in head.users_collection:
        c.objects.unlink(head)
    g.objects.link(head)
    arrow_pts = [Vector((x0, -0.26 * length, 0)), Vector((x0 + length, 0.26 * length, thick))]
    return pc.human_figure(collection("figure"), FIGURE_HEIGHT), arrow_pts


def render_previews(name, lods, out, res, header):
    """4-view turnaround with the figure, and one image of the LODs side by side."""
    from PIL import Image, ImageDraw, ImageFont
    width, height = res
    aspect = width / height
    lod0 = lods[0]
    lo, hi = bounds(lod0.data)
    textured = any(n.bl_idname == "ShaderNodeTexImage" and n.image
                   for m in lod0.data.materials if m and m.node_tree for n in m.node_tree.nodes)
    figure, arrow_pts = setup_preview_scene(lo, hi, textured)
    views_dir = os.path.join(out, "views")
    os.makedirs(views_dir, exist_ok=True)
    model_pts = box_corners(lo, hi)
    paths = []
    for i, (label, az, el) in enumerate(VIEWS):
        # put the figure to the left of the asset as this camera sees it
        a = math.radians(az)
        left = Vector((math.sin(a), -math.cos(a), 0))
        reach = max(p.dot(left) for p in model_pts)
        figure.location = left * (reach + 0.5)
        fl = figure.location
        fig_pts = box_corners((fl.x - 0.3, fl.y - 0.3, 0), (fl.x + 0.3, fl.y + 0.3, FIGURE_HEIGHT))
        loc, look, scale, _, _ = view_frame(model_pts + fig_pts + arrow_pts, az, el, aspect)
        cam = camera(f"preview_{label}", tuple(loc), tuple(look), ortho_scale=scale)
        paths.append(render(cam, os.path.join(views_dir, f"{name}_{i + 1}_{label}"), width, height,
                            engine="BLENDER_WORKBENCH", hide=("lods_low",)))
    sheet = os.path.join(out, f"{name}_turnaround.png")
    contact_sheet(paths, sheet, cols=2)
    _add_header(sheet, header, Image, ImageDraw, ImageFont)

    # LODs side by side, flat shaded so the triangle reduction shows
    if len(lods) > 1:
        dx = float(hi[0] - lo[0]) * 1.25 + 0.1
        for i, o in enumerate(lods):
            o.location.x = i * dx
            o.data.shade_flat()
        pts = []
        for o in lods:
            pts += box_corners(lo + np.array([o.location.x, 0, 0]), hi + np.array([o.location.x, 0, 0]))
        loc, look, scale, right, up = view_frame(pts, -90, 12, aspect, pad=1.2)
        cam = camera("preview_lods", tuple(loc), tuple(look), ortho_scale=scale)
        p = render(cam, os.path.join(views_dir, f"{name}_lods"), width, height,
                   engine="BLENDER_WORKBENCH", hide=("figure", "ground"))
        im = Image.open(p).convert("RGB")
        draw = ImageDraw.Draw(im)
        font = _font(ImageFont, 16)
        for o in lods:
            centre = Vector((o.location.x + (lo[0] + hi[0]) / 2, 0, lo[2]))
            sx = ((centre - look).dot(right) / scale + 0.5) * width
            sy = (0.5 - (centre - look).dot(up) / (scale / aspect)) * height
            draw.text((sx - 40, min(sy + 8, height - 22)), f"{o.name[-4:]}  {tri_count(o.data):,}",
                      fill=(255, 255, 255), font=font)
        lod_sheet = os.path.join(out, f"{name}_lods.png")
        im.save(lod_sheet)
        for o in lods:
            o.location.x = 0
    else:
        lod_sheet = None
    return sheet, lod_sheet


def _font(ImageFont, size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _add_header(path, text, Image, ImageDraw, ImageFont):
    im = Image.open(path).convert("RGB")
    bar = 44
    out = Image.new("RGB", (im.width, im.height + bar), (18, 18, 18))
    out.paste(im, (0, bar))
    ImageDraw.Draw(out).text((12, 10), text, fill=(240, 240, 240), font=_font(ImageFont, 22))
    out.save(path)


# ---------------------------------------------------------------------------- main

def clean(a):
    t0 = time.time()
    src = os.path.abspath(a.source)
    if not os.path.exists(src):
        raise SystemExit(f"No such file: {src}")
    name = pc.asset_name(a.id, a.part)
    out_dir("pipeline")
    out = os.path.abspath(a.out) if a.out else out_dir(f"pipeline/{name}")
    os.makedirs(out, exist_ok=True)
    res = tuple(int(v) for v in a.res.lower().split("x"))
    if res[0] > 960 or res[1] > 540:
        raise SystemExit("--res should be 960x540 or smaller")
    row = pc.lookup(a.id)
    warnings = []
    if row is None:
        warnings.append(f"{a.id} isn't in {os.path.relpath(pc.BUILD_LIST, pc.REPO)}; budget uses the id prefix only.")

    fresh_scene()
    objs, info = import_model(src)
    obj, n_objects = join_meshes(objs, name)
    me = obj.data
    source = {"file": src, **info, "objects": n_objects, "vertices": len(me.vertices),
              "triangles": tri_count(me), "materials": len([m for m in me.materials if m]),
              "uv_layers": len(me.uv_layers)}
    had_uvs = len(me.uv_layers) > 0

    if any(a.rotate):
        rx, ry, rz = (math.radians(v) for v in a.rotate)
        me.transform(Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X"))

    lo, hi = bounds(me)
    merge_dist = a.merge * float(np.linalg.norm(hi - lo))
    steps = {"merge_distance_source_units": merge_dist}
    steps.update(merge_and_clean(obj, merge_dist))
    steps.update(drop_fragments(obj, a.min_part))
    steps.update(fix_normals(obj, a.sharp_angle))
    steps["straighten_degrees"] = 0.0 if a.no_straighten else round(straighten(obj), 2)
    if a.turn:
        me.transform(Matrix.Rotation(math.radians(a.turn), 4, "Z"))
    steps["turn_degrees"] = a.turn
    axis, size = next((k, v) for k, v in (("length", a.length), ("height", a.height), ("width", a.width)) if v)
    steps["scale_factor"] = place(obj, axis, size, a.pivot)
    lo, hi = bounds(me)
    dims = hi - lo
    if steps["fragment_faces_removed"] > 0.05 * max(source["triangles"], 1):
        warnings.append(f"Removed {steps['fragment_faces_removed']} faces as fragments (over 5%); check the turnaround.")

    # budget and LODs
    build_type = row.get("build type") if row else None
    default_tris, kind, nanite = pc.budget_for(a.id, float(max(dims)), build_type)
    budget = a.tris or default_tris
    clean_tris = tri_count(me)
    asset = collection("asset")
    low = collection("lods_low")
    for c in obj.users_collection:
        c.objects.unlink(obj)
    asset.objects.link(obj)
    obj.name = obj.data.name = name + "_work"  # free the final name for the exported mesh
    ratio0 = min(1.0, budget / max(clean_tris, 1))
    lod_names = [f"{name}_LOD{i}" for i in range(a.lods)] if a.lods > 1 else [name]
    lod0 = decimated_copy(obj, ratio0, lod_names[0], asset)
    bpy.data.objects.remove(obj, do_unlink=True)
    if not had_uvs:
        unwrap(lod0)
        warnings.append("The source had no UVs: unwrapped with Smart UV Project. Textures need baking or a tiling material.")
    material = tidy_materials(lod0, a.id, a.part, os.path.join(out, "textures"), warnings)
    lods = [lod0]
    for i in range(1, a.lods):
        lods.append(decimated_copy(lod0, 0.5 ** i, lod_names[i], low))

    # name, group and export
    files = {}
    if a.lods > 1:
        group = bpy.data.objects.new(name, None)
        asset.objects.link(group)
        group["fbx_type"] = "LodGroup"  # Blender writes this empty as an FBX LOD group
        for o in lods:
            o.parent = group
        files["fbx"] = pc.export_fbx(os.path.join(out, f"{name}.fbx"), [group] + lods)
        for o in lods[1:]:
            files[o.name] = pc.export_fbx(os.path.join(out, "lods", f"{o.name}.fbx"), [o], embed_textures=False)
    else:
        files["fbx"] = pc.export_fbx(os.path.join(out, f"{name}.fbx"), lods)

    checks = mesh_checks(lod0.data)
    if checks["open_boundary_edges"]:
        warnings.append(f"{checks['open_boundary_edges']} open edges (holes or open shells). Fine for props seen from "
                        "outside; Nanite and shadows still work, but the mesh can't be used for water volume or booleans.")
    if checks["edges_with_3plus_faces"] or checks["wire_edges"]:
        warnings.append(f"{checks['edges_with_3plus_faces']} edges shared by 3+ faces and {checks['wire_edges']} wire edges.")
    uv = uv_report(lod0.data)
    uv["status"] = "kept from source" if had_uvs else "unwrapped (Smart UV Project)"
    if len(uv["layers"]) > 1:
        warnings.append(f"{len(uv['layers'])} UV layers; Unreal uses the first for textures.")
    if budget < clean_tris / 40:
        warnings.append(f"Cut from {clean_tris:,} to {budget:,} triangles (over 40x). Baked textures may smear; "
                        "consider a higher TRELLIS decimation target or a rebake.")
    lod_report = []
    for o in lods:
        l_lo, l_hi = bounds(o.data)
        lod_report.append({"name": o.name, "triangles": tri_count(o.data), "vertices": len(o.data.vertices),
                           "dimensions_m": [round(float(v), 4) for v in (l_hi - l_lo)]})

    report = {
        "asset": name, "id": a.id, "part": a.part,
        "build_list": {k: row.get(k) for k in ("name", "category", "build type", "build route", "priority")} if row else None,
        "source": source,
        "target": {axis: size, "pivot": a.pivot},
        "dimensions_m": {"x_length": round(float(dims[0]), 4), "y_width": round(float(dims[1]), 4),
                         "z_height": round(float(dims[2]), 4)},
        "pivot": "base centre (z = 0 at the lowest point)" if a.pivot == "base" else "bounding box centre",
        "facing": "+X (Unreal forward)",
        "budget": {"lod0_triangles": budget, "from": "--tris" if a.tris else f"default for {kind}",
                   "nanite_suggested": nanite},
        "triangles_after_cleanup": clean_tris,
        "lods": lod_report,
        "steps": steps,
        "checks": checks,
        "uv": uv,
        "material": material,
        "files": {},
        "warnings": warnings,
    }

    if a.blend:
        files["blend"] = os.path.join(out, f"{name}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=files["blend"])
    if not a.no_render:
        header = (f"{name}   {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} m (L x W x H)   "
                  f"LOD0 {lod_report[0]['triangles']:,} tris   figure {FIGURE_HEIGHT} m   "
                  f"grid {grid_step(dims):g} m   red arrow = +X (forward)")
        files["turnaround"], lod_sheet = render_previews(name, lods, out, res, header)
        if lod_sheet:
            files["lod_sheet"] = lod_sheet
    report["files"] = {k: os.path.relpath(v, out) for k, v in files.items()}
    report["seconds"] = round(time.time() - t0, 1)
    rp = os.path.join(out, f"{name}_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    report["report_path"] = rp
    report["out"] = out
    print(f"cleaned {name}: {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} m, LODs "
          + ", ".join(f"{l['triangles']:,}" for l in lod_report) + f" tris, {len(warnings)} warnings -> {out}")
    for w in warnings:
        print("  warning:", w)
    return report


def main(argv=None):
    return clean(parse_args(argv))


if __name__ == "__main__":
    main()

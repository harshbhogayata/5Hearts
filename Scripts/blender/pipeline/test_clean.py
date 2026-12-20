"""Test for clean_generated.py: build deliberately messy models, clean them, check the results.

    python3 Scripts/blender/pipeline/test_clean.py

Case 1, a boat as TRELLIS.2 might hand it over (GLB with WebP textures): built 100x too big,
turned 37 degrees, pivot far from the model, every face split off (duplicate vertices), the cabin's
normals flipped inward, a small crumb floating off the stern, and the mast as a separate child
object. The cleaner must give a 7.5 m boat lying along X, pivot at the base centre, with LODs.

Case 2, a scanned bucket (OBJ, no UVs, no material, lying on its side, open top, in centimetres):
the cleaner must stand it up, scale it to 0.35 m, unwrap it and keep it under the hand-prop budget.

Everything is written to Renders/blender/pipeline/test/ (ignored by Git). Exits 1 if a check fails.
"""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import bpy  # noqa: E402  (bmesh only exists once bpy is loaded)
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import clean_generated as clean  # noqa: E402
from fh_common import out_dir  # noqa: E402

FAILS = []


def check(ok, what):
    print(("  ok    " if ok else "  FAIL  ") + what)
    if not ok:
        FAILS.append(what)


def near(a, b, rel):
    return abs(a - b) <= rel * abs(b)


def join(objs):
    with bpy.context.temp_override(active_object=objs[0], object=objs[0],
                                   selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    return objs[0]


def simple_mat(name, color, image=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    if image:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# ---------------------------------------------------------------------------- case 1: the boat

def build_messy_boat(path):
    clean.fresh_scene()
    # hull: an ellipsoid 750 x 220 x 120 units (a 7.5 m boat built in centimetres), bottom at z = 0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.5)
    hull = bpy.context.object
    hull.data.transform(Matrix.Translation((0, 0, 60)) @ Matrix.Diagonal((750, 220, 120, 1)))
    bm = bmesh.new()
    bm.from_mesh(hull.data)
    bmesh.ops.split_edges(bm, edges=bm.edges[:])  # every face on its own: duplicate vertices everywhere
    bm.to_mesh(hull.data)
    bm.free()
    img = bpy.data.images.new("hull_grid", 256, 256)
    img.generated_type = "COLOR_GRID"
    img.pack()
    hull.data.materials.append(simple_mat("hull", (1, 1, 1), img))
    # cabin with its normals flipped inward
    bpy.ops.mesh.primitive_cube_add(size=1)
    cabin = bpy.context.object
    cabin.data.transform(Matrix.Translation((-100, 0, 140)) @ Matrix.Diagonal((200, 150, 100, 1)))
    bm = bmesh.new()
    bm.from_mesh(cabin.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(cabin.data)
    bm.free()
    cabin.data.materials.append(simple_mat("cabin", (0.8, 0.3, 0.2)))
    # a 6-unit crumb floating off the stern
    bpy.ops.mesh.primitive_cube_add(size=6)
    crumb = bpy.context.object
    crumb.data.transform(Matrix.Translation((500, 300, 50)))
    body = join([hull, cabin, crumb])
    body.name = "messy_body"
    body.data.transform(Matrix.Translation((120, -80, 30)))  # geometry well away from the origin
    # mast as a separate child object: 400 units tall, top at z = 500 (so 5.0 m overall)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=8, depth=400)
    mast = bpy.context.object
    mast.name = "messy_mast"
    mast.data.transform(Matrix.Translation((150 + 120, -80, 300 + 30)))
    mast.parent = body
    body.location = (300, -200, 50)
    body.rotation_euler = (0, 0, math.radians(37))
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB")
    webp_textures(path)
    return 7.5, 2.2, 5.0


def webp_textures(path):
    """Rewrite a GLB's PNG textures as WebP with EXT_texture_webp required, the way TRELLIS.2's
    exporter (trimesh, extension_webp=True) writes them."""
    import io
    from PIL import Image
    data = open(path, "rb").read()
    jlen = struct.unpack("<I", data[12:16])[0]
    gl = json.loads(data[20:20 + jlen])
    blen = struct.unpack("<I", data[20 + jlen:24 + jlen])[0]
    binary = data[28 + jlen:28 + jlen + blen]
    views = [binary[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in gl["bufferViews"]]
    for im in gl.get("images", []):
        buf = io.BytesIO()
        Image.open(io.BytesIO(views[im["bufferView"]])).save(buf, "WEBP", lossless=True)
        views[im["bufferView"]] = buf.getvalue()
        im["mimeType"] = "image/webp"
    for tex in gl.get("textures", []):
        tex["extensions"] = {"EXT_texture_webp": {"source": tex.pop("source")}}
    for key in ("extensionsUsed", "extensionsRequired"):
        gl[key] = sorted(set(gl.get(key, [])) | {"EXT_texture_webp"})
    out = b""
    for v, raw in zip(gl["bufferViews"], views):
        out += b"\0" * (-len(out) % 4)
        v["byteOffset"], v["byteLength"] = len(out), len(raw)
        out += raw
    out += b"\0" * (-len(out) % 4)
    gl["buffers"][0]["byteLength"] = len(out)
    js = json.dumps(gl).encode()
    js += b" " * (-len(js) % 4)
    total = 12 + 8 + len(js) + 8 + len(out)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js)
        f.write(struct.pack("<I4s", len(out), b"BIN\0") + out)


def fbx_lod_group(path):
    """(group name, child names in connection order) for the LodGroup in an FBX file."""
    sys.path.append(os.path.join(bpy.utils.system_resource("SCRIPTS"), "addons_core"))
    from io_scene_fbx import parse_fbx
    root, _ = parse_fbx.parse(path)
    objects = next(e for e in root.elems if e.id == b"Objects")
    conns = [tuple(c.props[:3]) for c in next(e for e in root.elems if e.id == b"Connections").elems]
    models = {e.props[0]: e.props[1].split(b"\x00")[0].decode() for e in objects.elems if e.id == b"Model"}
    lod_attrs = {e.props[0] for e in objects.elems if e.id == b"NodeAttribute" and e.props[2] == b"LodGroup"}
    groups = [parent for _, child, parent in conns if child in lod_attrs]
    if not groups:
        return None, []
    g = groups[0]
    return models.get(g), [models[c] for _, c, p in conns if p == g and c in models]


def world_stats(obj):
    """World-space bounds, and for each separate piece the share of faces whose normal points
    away from the piece's centre (all the test pieces are convex, so it should be ~1)."""
    me = obj.data
    M = np.array(obj.matrix_world)
    co = clean.coords(me) @ M[:3, :3].T + M[:3, 3]
    n = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("normal", n)
    c = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("center", c)
    N = np.linalg.inv(M[:3, :3]).T
    n = n.reshape(-1, 3) @ N.T
    c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    inv, k = clean.mesh_islands(me)
    centroid = np.stack([np.bincount(inv, co[:, i], k) / np.bincount(inv, minlength=k) for i in range(3)], 1)
    ls = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_start", ls)
    cv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", cv)
    fi = inv[cv[ls]]
    outward = (n * (c - centroid[fi])).sum(1) > 0
    shares = [float(outward[fi == i].mean()) for i in range(k) if (fi == i).any()]
    return co.min(0), co.max(0), shares


def test_boat(base):
    print("\nCase 1: messy boat GLB")
    src = os.path.join(base, "messy_boat.glb")
    L, W, H = build_messy_boat(src)
    out = os.path.join(base, "SM_BOAT-03")
    r = clean.main([src, "--id", "BOAT-03", "--length", str(L), "--tris", "6000", "--out", out])
    name = "SM_BOAT-03"
    d = r["dimensions_m"]
    check(r["source"]["webp_textures"], "WebP textures detected in the GLB")
    check(r["source"]["objects"] == 2, f"joined 2 objects (got {r['source']['objects']})")
    check(near(d["x_length"], L, 0.005), f"length {d['x_length']} m is {L}")
    check(near(d["y_width"], W, 0.01), f"width {d['y_width']} m is {W} (the 37 degree turn is gone)")
    check(near(d["z_height"], H, 0.01), f"height {d['z_height']} m is {H}")
    check(near(r["steps"]["scale_factor"], 0.01, 0.01), f"scale factor {r['steps']['scale_factor']:.5f} is 0.01")
    check(r["steps"]["merged_vertices"] > 10000, f"merged {r['steps']['merged_vertices']} duplicate vertices")
    check(r["steps"]["pieces_removed"] == 1 and r["steps"]["pieces_found"] == 4,
          f"removed the crumb: {r['steps']['pieces_removed']} of {r['steps']['pieces_found']} pieces")
    check(r["steps"]["faces_flipped_outward"] >= 6, f"flipped {r['steps']['faces_flipped_outward']} inward faces")
    tris = [lod["triangles"] for lod in r["lods"]]
    check(len(tris) == 4, f"4 LODs: {tris}")
    check(4800 <= tris[0] <= 6000 * 1.02, f"LOD0 {tris[0]} triangles is within the 6000 budget")
    check(all(0.35 <= b / a <= 0.65 for a, b in zip(tris, tris[1:])), "each LOD has about half the triangles of the last")
    check(r["uv"]["status"] == "kept from source", "UVs kept")
    texs = [t for m in r["material"]["materials"] for t in m["textures"]]
    check(r["material"]["status"] == "textured" and any(t["role"] == "BaseColor" for t in texs),
          f"base colour texture kept ({[t['name'] for t in texs]})")
    # hull, cabin, and the mast, which had no material, so it gets a grey placeholder
    check([m["name"] for m in r["material"]["materials"]] == ["M_BOAT-03_1", "M_BOAT-03_2", "M_BOAT-03_3"]
          and any("slot 3 was empty" in w for w in r["warnings"]),
          f"materials renamed: {[m['name'] for m in r['material']['materials']]}")
    for f in [f"{name}.fbx", f"{name}_report.json", f"{name}_turnaround.png", f"{name}_lods.png",
              "textures/T_BOAT-03_BaseColor.png"] + [f"lods/{name}_LOD{i}.fbx" for i in (1, 2, 3)]:
        check(os.path.exists(os.path.join(out, f)), f"wrote {f}")

    group, children = fbx_lod_group(os.path.join(out, f"{name}.fbx"))
    check(group == name and children == [f"{name}_LOD{i}" for i in range(4)],
          f"FBX has LodGroup {group} with children in order {children}")

    # read the FBX back, as Unreal will, and measure it
    clean.fresh_scene()
    bpy.ops.import_scene.fbx(filepath=os.path.join(out, f"{name}.fbx"))
    lods = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
    check(sorted(lods) == [f"{name}_LOD{i}" for i in range(4)], f"FBX meshes {sorted(lods)}")
    lo, hi, shares = world_stats(lods[f"{name}_LOD0"])
    dims = hi - lo
    check(abs(lo[2]) < 0.001, f"FBX: base at z = {lo[2]:.4f} m")
    check(abs((lo[0] + hi[0]) / 2) < 0.01 and abs((lo[1] + hi[1]) / 2) < 0.01,
          f"FBX: centred on the pivot ({(lo[0] + hi[0]) / 2:.4f}, {(lo[1] + hi[1]) / 2:.4f})")
    check(near(dims[0], L, 0.005) and near(dims[1], W, 0.01) and near(dims[2], H, 0.01),
          f"FBX: true size {dims[0]:.3f} x {dims[1]:.3f} x {dims[2]:.3f} m")
    check(len(shares) == 3 and min(shares) > 0.97, f"FBX: normals point outward on all 3 pieces ({shares})")
    check([clean.tri_count(lods[f'{name}_LOD{i}'].data) for i in range(4)] == tris, "FBX: triangle counts match the report")


# ---------------------------------------------------------------------------- case 2: the bucket

def build_messy_bucket(path):
    clean.fresh_scene()
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=15, depth=35, end_fill_type="NGON", location=(0, 0, 17.5))
    b = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(b.data)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    bmesh.ops.delete(bm, geom=[top], context="FACES_ONLY")  # an open bucket
    upright = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1]
    bmesh.ops.subdivide_edges(bm, edges=upright, cuts=10)
    for v in bm.verts:  # taper: 12 cm radius at the bottom, 15 at the rim (mesh z runs -17.5 to 17.5)
        k = 0.8 + 0.2 * (v.co.z + 17.5) / 35
        v.co.x *= k
        v.co.y *= k
    bm.to_mesh(b.data)
    bm.free()
    b.data.transform(Matrix.Rotation(math.radians(-90), 4, "X"))  # lying on its side
    bpy.ops.wm.obj_export(filepath=path, export_uv=False, export_materials=False)
    return 0.35, 0.30


def test_bucket(base):
    print("\nCase 2: scanned bucket OBJ")
    src = os.path.join(base, "messy_bucket.obj")
    H, D = build_messy_bucket(src)
    out = os.path.join(base, "SM_PROP-08")
    r = clean.main([src, "--id", "PROP-08", "--height", str(H), "--rotate", "90,0,0", "--out", out])
    d = r["dimensions_m"]
    check(near(d["z_height"], H, 0.005), f"stood up and scaled: height {d['z_height']} m")
    check(near(d["x_length"], D, 0.01) and near(d["y_width"], D, 0.01), f"rim {d['x_length']} x {d['y_width']} m")
    check(r["steps"]["straighten_degrees"] == 0.0, "a round bucket isn't turned")
    check(r["budget"]["lod0_triangles"] == 8000 and "hand prop" in r["budget"]["from"],
          f"default budget: {r['budget']}")
    check(r["lods"][0]["triangles"] == r["triangles_after_cleanup"] == 1470,
          f"under budget, so LOD0 isn't reduced ({r['lods'][0]['triangles']} triangles)")
    check(r["uv"]["status"].startswith("unwrapped") and r["uv"]["layers"], "no UVs in the source, so unwrapped")
    check(r["material"]["status"] == "placeholder" and r["material"]["materials"][0]["name"] == "M_PROP-08",
          "placeholder material M_PROP-08")
    check(r["checks"]["open_boundary_edges"] == 64 and any("open edges" in w for w in r["warnings"]),
          f"open rim reported ({r['checks']['open_boundary_edges']} open edges)")
    check(r["build_list"] and r["build_list"]["name"] == "Varun's bucket", "found PROP-08 in the build list")
    for f in ["SM_PROP-08.fbx", "SM_PROP-08_report.json", "SM_PROP-08_turnaround.png"]:
        check(os.path.exists(os.path.join(out, f)), f"wrote {f}")


def main():
    base = out_dir("pipeline/test")
    test_boat(base)
    test_bucket(base)
    print()
    if FAILS:
        print(f"{len(FAILS)} check(s) failed:")
        for f in FAILS:
            print("  -", f)
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()

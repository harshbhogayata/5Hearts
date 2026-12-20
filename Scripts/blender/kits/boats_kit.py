"""Five Hearts boats and machines kit, pass 1.

Builds Jaladhi's boats from scripted hulls with their working parts as separate, pivoted
objects; exports one FBX per boat for Unreal; renders a lineup, the cargo carrier open and
closed with a 12-year-old in the dry box, and close-ups; writes a JSON list of every pivot.

    python3 Scripts/blender/kits/boats_kit.py              # everything (about a minute)
    python3 Scripts/blender/kits/boats_kit.py --fast       # smaller renders
    python3 Scripts/blender/kits/boats_kit.py --no-export  # skip the FBX files

Output (git-ignored): Renders/blender/kits/boats/ (PNGs, contact sheet, .blend, pivots JSON)
and Renders/blender/kits/boats/fbx/ (one FBX per boat). The doc is Docs/build/kit-boats.md.

Modules: boats_hull.py (hull-from-profiles generator and mesh helpers), boats_parts.py
(oars, rowlocks, deck props, scale figures), boats_carrier.py (BOAT-05), boats_working.py
(BOAT-01, 03, 04, 18), boats_ships.py (BOAT-08, 09), boats_raft.py (BOAT-14).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import boats_hull as H  # noqa: E402
import boats_parts as BP  # noqa: E402
import boats_carrier as BC  # noqa: E402
import boats_working as BW  # noqa: E402
import boats_ships as BS  # noqa: E402
import boats_raft as BR  # noqa: E402

fc = H.fc
SUB = "kits/boats"


# ---------------------------------------------------------------------------- reports
def tri_count(coll):
    dg = bpy.context.evaluated_depsgraph_get()
    total, per = 0, {}
    for o in coll.all_objects:
        if o.type != "MESH":
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        o.evaluated_get(dg).to_mesh_clear()
        per[o.name] = n
        total += n
    return total, per


def bbox(coll):
    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    bpy.context.view_layer.update()
    for o in coll.all_objects:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def pivots(coll, root):
    bpy.context.view_layer.update()
    rows = []
    inv = root.matrix_world.inverted()
    for o in sorted(coll.all_objects, key=lambda o: o.name):
        if "fh_kind" not in o:
            continue
        p = inv @ o.matrix_world.translation
        rows.append({
            "part": o.name, "parent": o.parent.name if o.parent else None, "kind": o["fh_kind"],
            "axis": o.get("fh_axis"), "min": o.get("fh_min"), "max": o.get("fh_max"),
            "open_pose": o.get("fh_open"), "note": o.get("fh_note", ""),
            "pivot_m": [round(v, 3) for v in p],
            "pivot_unreal_cm": [round(p.x * 100, 1), round(-p.y * 100, 1), round(p.z * 100, 1)],
            "rest_rotation_deg": [round(math.degrees(a), 1) for a in o["fh_base_rot"]] if "fh_base_rot" in o else None,
        })
    sockets = [{"socket": o.name, "parent": o.parent.name if o.parent else None,
                "at_m": [round(v, 3) for v in inv @ o.matrix_world.translation]}
               for o in sorted(coll.all_objects, key=lambda o: o.name) if o.name.startswith("SOCKET_")]
    return rows, sockets


def export_kit(coll, filename):
    """One FBX per boat: meshes plus SOCKET_ empties, rest pose, true size in Unreal."""
    path = os.path.join(fc.out_dir(SUB + "/fbx"), filename + ".fbx")
    bpy.ops.object.select_all(action="DESELECT")
    for o in coll.all_objects:
        if o.type == "MESH" or (o.type == "EMPTY" and o.name.startswith("SOCKET_")):
            o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z",
                             object_types={"MESH", "EMPTY"}, use_custom_props=True, mesh_smooth_type="FACE",
                             add_leaf_bones=False, use_mesh_modifiers=True)
    return path


# ---------------------------------------------------------------------------- render helpers
def setup_workbench(sc):
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_object_outline = True
    sh.show_shadows = False
    w = bpy.data.worlds.new("kit_bg")
    w.color = (0.56, 0.63, 0.70)
    sc.world = w
    sc.view_settings.view_transform = "Standard"


def cam(name, loc, look, lens=35, ortho=None, near=0.05, far=3000):
    c = fc.camera(name, loc, look, lens, ortho)
    c.data.clip_start = near
    c.data.clip_end = far
    return c


def ghost(objs, on):
    m = bpy.data.materials.get("M_ghost") or fc.mat("M_ghost", (0.95, 0.75, 0.2), 0.5, alpha=0.18)
    m.surface_render_method = "BLENDED"
    for o in objs:
        for s in o.material_slots:
            if on:
                s.link = "OBJECT"
                s.material = m
            else:
                s.link = "DATA"


def contact_sheet(paths, out_path, cols=3, cell=(960, 540)):
    """Tile renders into one sheet, letterboxed so wide side elevations keep their shape."""
    from PIL import Image, ImageDraw
    ims = [(p, Image.open(p).convert("RGB")) for p in paths if os.path.exists(p)]
    cw, ch = cell
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cw * cols, ch * rows), (18, 18, 18))
    for i, (p, im) in enumerate(ims):
        k = min(cw / im.width, ch / im.height)
        im = im.resize((int(im.width * k), int(im.height * k)))
        x0 = (i % cols) * cw + (cw - im.width) // 2
        y0 = (i // cols) * ch + (ch - im.height) // 2
        sheet.paste(im, (x0, y0))
        ImageDraw.Draw(sheet).text(((i % cols) * cw + 10, (i // cols) * ch + 8), os.path.basename(p), fill=(255, 255, 255))
    sheet.save(out_path)
    return out_path


def place(root, x, y=0.0, z=0.0):
    root.location = (x, y, z)


# ---------------------------------------------------------------------------- main
def main():
    sc = fc.reset_scene()
    fast = fc.arg("--fast")
    W, Ht = (640, 360) if fast else (960, 540)
    fc.out_dir(SUB)

    boats = {}
    print("building BOAT-05 carrier")
    c05, p05 = BC.build()
    boats["BOAT-05"] = dict(coll=c05, parts=p05, root=p05["cage"], name="cargo carrier")
    print("building BOAT-04 winch boat")
    c04, p04, i04 = BW.winch_boat()
    boats["BOAT-04"] = dict(coll=c04, parts=p04, root=p04["hull"], name="Dhruv's winch boat", info=i04)
    print("building BOAT-01, 03, 18")
    c01, p01, _ = BW.gopal_skiff()
    boats["BOAT-01"] = dict(coll=c01, parts=p01, root=p01["hull"], name="Gopal's skiff")
    c03, p03, _ = BW.revati_boat()
    boats["BOAT-03"] = dict(coll=c03, parts=p03, root=p03["hull"], name="Revati's boat")
    c18a, p18a, _ = BW.town_fishing_boat()
    boats["BOAT-18a"] = dict(coll=c18a, parts=p18a, root=p18a["hull"], name="town fishing boat")
    c18b, p18b, _ = BW.town_rowboat()
    boats["BOAT-18b"] = dict(coll=c18b, parts=p18b, root=p18b["hull"], name="town rowboat")
    print("building BOAT-14 raft (3 variants)")
    c14, p14 = BR.raft("intact")
    boats["BOAT-14"] = dict(coll=c14, parts=p14, root=p14["deck"], name="ferry raft")
    c14p, p14p = BR.raft("patched")
    boats["BOAT-14p"] = dict(coll=c14p, parts=p14p, root=p14p["deck"], name="ferry raft, patched with a door")
    c14b, p14b = BR.raft("broken")
    boats["BOAT-14b"] = dict(coll=c14b, parts=p14b, root=None, name="ferry raft, broken up")
    print("building BOAT-08, 09 ships")
    c08, p08, _ = BS.black_ship()
    boats["BOAT-08"] = dict(coll=c08, parts=p08, root=p08["hull"], name="the king's black ship")
    c09, p09, i09 = BS.white_ship()
    boats["BOAT-09"] = dict(coll=c09, parts=p09, root=p09["hull"], name="the white Mahanagar ship", info=i09)

    # ---- reports and export, all at the origin in the rest pose
    report = {}
    for bid, b in boats.items():
        lo, hi = bbox(b["coll"])
        tris, per = tri_count(b["coll"])
        root = b["root"]
        piv, socks = pivots(b["coll"], root) if root else ([], [])
        if root is None:
            piv = [{"part": o.name, "kind": "physics piece", "note": o.get("fh_note", "")}
                   for o in sorted(b["coll"].objects, key=lambda o: o.name) if o.parent is None]
        hull_obj = b["parts"].get("hull") or b["parts"].get("deck") or b["parts"].get("cage")
        hsize = None
        if hull_obj is not None:
            hd = hull_obj.dimensions
            hsize = {"length": round(hd.x, 2), "beam": round(hd.y, 2), "depth": round(hd.z, 2)}
        report[bid] = {
            "name": b["name"], "collection": b["coll"].name, "hull_size_m": hsize,
            "size_m": {"length": round(hi.x - lo.x, 2), "beam": round(hi.y - lo.y, 2), "height": round(hi.z - lo.z, 2),
                       "lowest_z": round(lo.z, 2), "highest_z": round(hi.z, 2)},
            "triangles": tris, "objects": len([o for o in b["coll"].all_objects if o.type == "MESH"]),
            "moving_parts": piv, "sockets": socks,
            "triangles_by_object": dict(sorted(per.items(), key=lambda kv: -kv[1])),
        }
        print(f"{bid:9s} {b['name']:34s} L {hi.x - lo.x:6.2f}  B {hi.y - lo.y:5.2f}  H {hi.z - lo.z:5.2f}  tris {tris:7d}")
    report["BOAT-05"]["drybox_interior_m"] = dict(zip(("length", "width", "height_lid_shut", "floor_z"),
                                                      [round(v, 3) for v in BC.interior()]))
    if not fc.arg("--no-export"):
        for bid, b in boats.items():
            fname = f"{bid}_{b['coll'].name.split('_', 3)[-1]}"
            p = export_kit(b["coll"], fname)
            report[bid]["fbx"] = os.path.relpath(p, fc.REPO)
    with open(os.path.join(fc.out_dir(SUB), "boats_kit_report.json"), "w") as f:
        json.dump(report, f, indent=1)

    # ---- lay the boats out for the renders
    setup_workbench(sc)
    prev = fc.collection("KIT_PREVIEW_not_exported")
    prev_c = fc.collection("KIT_PREVIEW_carrier")
    sea = fc.collection("KIT_PREVIEW_sea")
    labels = fc.collection("KIT_PREVIEW_labels")
    order = ["BOAT-05", "BOAT-18b", "BOAT-01", "BOAT-18a", "BOAT-14", "BOAT-03", "BOAT-04", "BOAT-08", "BOAT-09"]
    x = 0.0
    centres = {}
    for bid in order:
        lo, hi = bbox(boats[bid]["coll"])
        gap = 1.6 if bid not in ("BOAT-08", "BOAT-09") else 8.0
        place(boats[bid]["root"], x + gap - lo.x)
        centres[bid] = x + gap - lo.x
        x += gap + (hi.x - lo.x)
    # raft variants behind the intact raft
    rx = centres["BOAT-14"]
    place(boats["BOAT-14p"]["root"], rx, 9.0)
    for o in boats["BOAT-14b"]["coll"].objects:
        if o.parent is None:
            o.location += Vector((rx, 18.0, 0))
    bpy.context.view_layer.update()

    # sea, figures and labels
    wm = fc.mat("M_preview_water", (0.15, 0.55, 0.58), 0.1, alpha=0.45)
    wm.surface_render_method = "BLENDED"
    fc.box("preview_sea", (x / 2, 10, -0.02), (x + 60, 140, 0.02), wm, sea)
    lo_c, _ = bbox(boats["BOAT-05"]["coll"])
    BP.figure("preview_human_1p8m", prev, 1.8, "stand", (lo_c.x - 1.2, 0.0, 0.0), -90)   # faces the camera
    BP.figure("preview_human_on_black_ship", prev, 1.8, "stand",
              (centres["BOAT-08"] + 2.0, -2.6, boats["BOAT-08"]["parts"]["hull"].location.z + 4.25), -90)
    lm = fc.mat("M_preview_label", (1, 1, 1), 0.5, emit=1.0)
    for bid in order:
        lo, hi = bbox(boats[bid]["coll"])
        size = 0.7 if hi.x - lo.x < 20 else 3.0
        fc.text(bid, (lo.x, lo.y - 0.5, hi.z + 0.4 + size * 0.2), size, lm, labels)

    # Dhruv's winch boat with the carrier hanging off its arm (a collection instance)
    b4 = boats["BOAT-04"]
    tip = bpy.data.objects["SOCKET_cable_out"].matrix_world.translation.copy()
    drum = bpy.data.objects["SOCKET_cable_drum"].matrix_world.translation.copy()
    mast = bpy.data.objects["SOCKET_masthead"].matrix_world.translation.copy()
    topl = bpy.data.objects["SOCKET_topping_lift"].matrix_world.translation.copy()
    attach_h = bpy.data.objects["SOCKET_cable"].matrix_world.translation.z - boats["BOAT-05"]["root"].location.z
    base_z = 1.35
    c05.instance_offset = boats["BOAT-05"]["root"].location.copy()
    inst = bpy.data.objects.new("preview_carrier_on_winch_boat", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = c05
    inst.location = (tip.x, tip.y, base_z)
    prev.objects.link(inst)
    mb = H.MB()
    mb.tube([drum, mast + Vector((0, 0, 0.08)), tip + Vector((0, 0.05, 0.1))], 0.012, "steel_galv", n=5)
    mb.tube([tip, Vector((tip.x, tip.y, base_z + attach_h))], 0.012, "steel_galv", n=5)
    mb.tube([mast + Vector((0, 0, 0.1)), topl], 0.012, "steel_galv", n=5)
    hook = bpy.data.objects["SOCKET_crane_hook"].matrix_world.translation.copy()
    mb.tube([hook, hook - Vector((0, 0, 5.0))], 0.03, "steel_galv", n=6)
    mb.box(hook - Vector((0, 0, 5.3)), (0.35, 0.25, 0.5), "mn_gold")
    mb.build("preview_cables", prev, smooth=None)
    BP.figure("preview_human_on_winch_boat", prev, 1.8, "stand", (centres["BOAT-04"] - 2.6, 0.6, 1.2), 0)

    # ---- renders
    paths = []

    def R(c, name, show, h=None):
        paths.append(fc.render(c, f"{SUB}/{name}", W, h or Ht, engine="BLENDER_WORKBENCH", show_only=show))

    all_boats = [boats[b]["coll"].name for b in order]
    small = [boats[b]["coll"].name for b in order[:7]]
    lo_s, _ = bbox(boats["BOAT-05"]["coll"])
    _, hi_s = bbox(boats["BOAT-04"]["coll"])
    x0s, x1s = lo_s.x - 3.0, hi_s.x + 1.0
    cx_small = (x0s + x1s) / 2
    side_h = int(W / 3)
    R(cam("lineup_small_side", (cx_small, -300, 3.2), (cx_small, 0, 3.2), ortho=x1s - x0s, near=1),
      "boats_lineup_small_side", small + [prev.name, labels.name], side_h)
    R(cam("lineup_small", (cx_small - 8, -44, 11), (cx_small - 3, 0, 1.5), 22), "boats_lineup_small",
      small + [prev.name, sea.name, labels.name])
    R(cam("lineup_side", (x / 2, -400, 9), (x / 2, 0, 9), ortho=x * 1.02, near=1), "boats_lineup_all_side",
      all_boats + [prev.name, labels.name], side_h)
    R(cam("lineup_all", (x * 0.18, -95, 60), (x * 0.55, 10, 0), 28, near=0.5), "boats_lineup_all",
      all_boats + [prev.name, sea.name, labels.name])

    # the carrier, open and closed, with a 12-year-old (1.45 m) in the dry box
    car = boats["BOAT-05"]
    o0 = car["root"].location.copy()
    ix, iy, ih, floor = BC.interior()
    BP.figure("preview_child_1p45m", prev_c, 1.45, "sit", o0 + Vector((-0.5, 0, floor)), 0, "ref_child")
    fc.box("preview_deck", o0 + Vector((0, 0, -0.03)), (8, 8, 0.05), fc.mat("M_preview_deck", (0.42, 0.36, 0.3)), prev_c)
    BP.figure("preview_neela_1p68m", prev_c, 1.68, "stand", o0 + Vector((0.5, -1.55, 0)), 90)
    show_c = [c05.name, prev_c.name]
    ghost_objs = [car["parts"][k] for k in ("drybox", "lid", "seal")]
    ghost_objs += [o for k, o in car["parts"].items() if k.startswith("clamp_")]
    ghost_objs += [car["parts"]["hood"]]
    views = {"a": ((3.1, -2.3, 4.5), (-0.15, 0, 1.55)), "b": ((0.5, -3.6, 4.9), (0, 0.1, 1.5))}
    for state in ("open", "closed"):
        BC.pose(car["parts"], state)
        if state == "closed":
            ghost(ghost_objs, True)
        for v, (loc, look) in views.items():
            if state == "closed":
                loc = (loc[0] * 1.15, loc[1] * 1.15, loc[2] * 0.62)
            c = cam(f"carrier_{state}_{v}", o0 + Vector(loc), o0 + Vector(look), 32)
            R(c, f"carrier_{state}_{v}" + ("_boxghosted" if state == "closed" else ""), show_c)
        ghost(ghost_objs, False)
    BC.pose(car["parts"], "closed")
    c = cam("carrier_closed_ext", o0 + Vector((2.9, -4.4, 2.6)), o0 + Vector((0, 0, 1.75)), 35)
    R(c, "carrier_closed_exterior", show_c)
    BC.pose(car["parts"], "released")
    c = cam("carrier_released", o0 + Vector((1.2, -2.4, 2.5)), o0 + Vector((0, -0.3, 1.95)), 35)
    R(c, "carrier_test_ring_pulled", show_c)
    BC.pose(car["parts"], "closed")

    # close-ups
    w4 = centres["BOAT-04"]
    R(cam("winch", (w4 + 9, -17, 8), (w4 - 0.5, -2.5, 2.5), 32), "winch_boat_with_carrier",
      [c04.name, c05.name, prev.name, sea.name])
    s1 = centres["BOAT-01"]
    H.pose_collection(c01, 0)
    R(cam("skiff", (s1 + 4.2, -4.4, 2.9), (s1 - 0.2, 0, 0.2), 35), "skiff_gopal", [c01.name, prev.name])
    s3 = centres["BOAT-03"]
    R(cam("revati", (s3 + 6.0, -7.0, 7.6), (s3 - 0.4, 0.3, 0.6), 35), "revati_boat", [c03.name, prev.name])
    sb, sa = centres["BOAT-18b"], centres["BOAT-18a"]
    R(cam("town", ((sa + sb) / 2 + 2, -19, 9.5), ((sa + sb) / 2 + 0.5, 0, 0.0), 30), "town_boats_and_skiff",
      [c18a.name, c18b.name, c01.name, prev.name])
    s8 = centres["BOAT-08"]
    R(cam("black", (s8 + 40, -48, 22), (s8 + 2, 0, 6), 32, near=0.5), "black_ship", [c08.name, prev.name, sea.name])
    s9 = centres["BOAT-09"]
    H.set_part(boats["BOAT-09"]["parts"]["loading_ramp"], 95)
    R(cam("white", (s9 + 45, -62, 20), (s9, 0, 6), 32, near=0.5), "white_ship_ramp_down", [c09.name, prev.name, sea.name])
    H.set_part(boats["BOAT-09"]["parts"]["loading_ramp"], 0)
    R(cam("rafts", (rx + 15, 9, 12), (rx, 9, -0.3), 26), "ferry_raft_variants", [c14.name, c14p.name, c14b.name])

    sheet = os.path.join(fc.out_dir(SUB), "boats_contact_sheet.png")
    contact_sheet(paths, sheet, cols=3)
    print("contact sheet", sheet)
    fc.save_blend(f"{SUB}/boats_kit")


if __name__ == "__main__":
    main()

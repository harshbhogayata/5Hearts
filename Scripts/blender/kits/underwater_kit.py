"""Five Hearts: the underwater architecture kit for Jaladhi's drowned history.

Builds three families of modular pieces, each piece one mesh named KIT_UW_<family>_<piece>_<variant>
with its pivot at the centre of its base and one material slot per surface type:
  - Modern: the drowned glass-and-steel city (towers, slabs, columns, stair cores, office dressing,
    the street on its deck over the avenue, lamp posts, vehicle shells).        (uw_modern.py)
  - Palace: the old palace (domes, arcades, columns, carved walls, mosaic floors, steps).  (uw_palace.py)
  - Ancient: the first kings' city and the Gate (blocks, the wall, the Gate, its halls, the altar
    with the copper spool and bronze clamps).                                  (uw_ancient.py)
Then assembles four vignettes from kit pieces only (uw_vignettes.py), renders kit sheets and
vignettes with Workbench, writes a contact sheet and a stats table, exports one FBX per piece and
saves a .blend. Everything goes to Renders/blender/kits/underwater/ (ignored by Git).

Run from the repo root:
    python3 Scripts/blender/kits/underwater_kit.py            # everything
    python3 Scripts/blender/kits/underwater_kit.py --fast     # small renders, no export
    python3 Scripts/blender/kits/underwater_kit.py --only gate      # only renders whose name has 'gate'
    python3 Scripts/blender/kits/underwater_kit.py --no-render      # build, export and save only
"""
import csv
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # Scripts/blender: fh_common, jaladhi_constants
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from fh_common import (OUT, arg, collection, camera, contact_sheet, export_fbx, out_dir, render,  # noqa: E402
                       reset_scene, save_blend, text)
import uw_ancient  # noqa: E402
import uw_geom  # noqa: E402
import uw_modern  # noqa: E402
import uw_palace  # noqa: E402
import uw_vignettes as VG  # noqa: E402

SUB = "kits/underwater"
FAST = arg("--fast")
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
RES = (480, 270) if FAST else (960, 540)

# Kit sheets: rows of pieces, front row first. Names are without the KIT_UW_<family>_ prefix.
SHEETS = [
    ("kit_modern_1_towers", "Modern", 14, 16,
     [["Tower_StoneHand", "Tower_A_Whole", "Tower_B_Broken", "Tower_C_Leaning", "Tower_D_Stump", "Block_Low"]]),
    ("kit_modern_2_structure", "Modern", 10, 30,
     [["FloorSlab_A_Whole", "FloorSlab_B_BrokenEdge", "FloorSlab_C_BrokenCorner", "FloorSlab_D_Collapsed"],
      ["Column_A", "Column_B_Snapped", "StairCore_A", "StairCore_B_Broken"],
      ["ColumnGrid_A", "ColumnGrid_B_Broken"]]),
    ("kit_modern_3_street", "Modern", 10, 26,
     [["Kerb_A", "Kerb_B_Broken", "Car_A", "LampPost_A", "LampPost_B_Bent", "DeckColumn_A"],
      ["Shopfront_A", "Shopfront_B_Broken", "Bus_A", "Bus_B_OnSide"],
      ["Road_A", "Road_B_BrokenHole", "Road_C_BrokenEnd"]]),
    ("kit_modern_4_office", "Modern", 10, 26,
     [["Desk_A", "Desk_B_Overturned", "Chair_A", "FilingCabinet_A", "FilingCabinet_B_Open", "NoticeBoard_A"],
      ["DeskBank_A", "Partition_Glass_A", "Partition_Glass_B_Broken"],
      ["Ceiling_B_FallenSlab", "Ceiling_A_Suspended"]]),
    ("kit_palace_1_domes", "Palace", 10, 20,
     [["Rubble_DomeShards_A", "Pavilion_A", "Portal_A"], ["Dome_A_Whole", "Dome_B_Broken", "Dome_C_Great"]]),
    ("kit_palace_2_parts", "Palace", 10, 26,
     [["HallFloor_A_Mosaic", "HallFloor_B_Broken", "Steps_A", "Steps_B_Broken"],
      ["Column_A", "Column_B_Snapped", "Column_C_Fallen", "Arch_A", "Arch_B_Broken", "Arch_C_Fallen"],
      ["WallPanel_A_Carved", "WallPanel_B_WaveScreen", "WallPanel_C_Broken", "Balcony_A"]]),
    ("kit_ancient_1_gate", "Ancient", 18, 12, [["Wall_A", "Gate_A", "Wall_B_Breach"]]),
    ("kit_ancient_2_halls", "Ancient", 24, 14, [["Hall_A", "Hall_B_Collapsed", "Hall_C_Last", "Hall_DoorWall_A"]]),
    ("kit_ancient_3_parts", "Ancient", 10, 24,
     [["WallBlock_A", "WallBlock_B_Carved", "WallBlock_C_Split", "Fin_Carved_A"],
      ["Beam_Carved_A", "Face_Sleeping_A", "Rubble_FallenSlabs_A"]]),
    ("kit_ancient_4_altar", "Ancient", 30, 24, [["Altar_A"]]),
]


def setup_workbench(world_color, shadows=True):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_shadows = shadows
    sh.shadow_intensity = 0.45
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.cavity_ridge_factor = 1.0
    sh.cavity_valley_factor = 1.2
    sh.show_specular_highlight = True
    sc.display.light_direction = (0.45, -0.55, 0.7)
    try:
        sc.display.render_aa = "8"
    except Exception:
        pass
    if sc.world is None:
        sc.world = bpy.data.worlds.new("uw_world")
    sc.world.color = world_color


def cam_dir(az, el):
    """Direction a camera looks: az degrees from north towards east, el degrees down."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)))


def fit_ortho(cam, objs, margin=1.06, aspect=16 / 9):
    bpy.context.view_layer.update()
    Minv = cam.matrix_world.inverted()
    pts = []
    for o in objs:
        for c in o.bound_box:
            pts.append(Minv @ (o.matrix_world @ Vector(c)))
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    cam.location = cam.location + cam.matrix_world.to_3x3() @ Vector((cx, cy, 0))
    cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * aspect) * margin


def layout_sheet(k, sid, fam, az, el, rows, kits):
    """Lay one sheet's pieces out in rows at their true size, with a 1.8 m figure, a scale bar and
    a name under every piece. Returns (camera, collections to show)."""
    R = collection("REF_Sheet_" + sid)
    ox = 20000.0 + 1500.0 * k
    prefix = f"KIT_UW_{fam}_"
    objs = []
    late = []   # labels made before the camera exists; turned to face it below
    # first pass: how wide the sheet is, so the label size can follow it
    rows_items = []
    span0 = 0.0
    for row in rows:
        items = []
        for n in row:
            o = kits[prefix + n]
            bb = [Vector(c) for c in o.bound_box]
            items.append((o, n, min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb)))
        rows_items.append(items)
        span0 = max(span0, sum(i[3] - i[2] for i in items) * 1.15)
    size = max(0.09, span0 / 46)
    # second pass: each piece gets a slot as wide as itself or its label, whichever is wider
    row_y = 0.0
    width = 0.0
    placed = []
    for r, items in enumerate(rows_items):
        gap = max(0.5, 0.08 * max(i[3] - i[2] for i in items))
        x = ox
        depth = 0.0
        for o, n, x0, x1, y0, y1 in items:
            slot = max(x1 - x0, len(n) * 0.56 * size + size)
            o.location = (x + slot / 2 - (x0 + x1) / 2, row_y - y0, 0.0)
            placed.append((o, x + slot / 2, row_y, r, (y1 - y0)))
            x += slot + gap
            depth = max(depth, y1 - y0)
        width = max(width, x - ox)
        # leave room behind tall pieces, so they don't hide the row behind them
        maxh = max(i[0].dimensions.z for i in items)
        row_y += depth + max(gap * 1.5, size * 3, 0.8 * maxh / math.tan(math.radians(max(el, 5))))
    span = width
    # the altar set: the spool and clamps sit on the altar, and a copy beside it shows them pried free
    if sid == "kit_ancient_4_altar":
        alt = kits["KIT_UW_Ancient_Altar_A"]
        ax, ay, _ = alt.location
        kits["KIT_UW_Ancient_CopperSpool_A"].location = (ax, ay, uw_ancient.ALTAR_TOP + 0.02)
        kits["KIT_UW_Ancient_BronzeClamp_A"].location = (ax - uw_ancient.CLAMP_OUT, ay, uw_ancient.ALTAR_TOP)
        kits["KIT_UW_Ancient_BronzeClamp_B_Strap"].location = (ax, ay, uw_ancient.ALTAR_TOP)
        objs += [kits["KIT_UW_Ancient_CopperSpool_A"], kits["KIT_UW_Ancient_BronzeClamp_A"], kits["KIT_UW_Ancient_BronzeClamp_B_Strap"]]
        objs.append(VG.inst(kits["KIT_UW_Ancient_BronzeClamp_A"], "Sheet", R, (ax + uw_ancient.CLAMP_OUT, ay, uw_ancient.ALTAR_TOP)))
        # pried free: the same pieces lying beside the altar
        objs.append(VG.inst(kits["KIT_UW_Ancient_CopperSpool_A"], "Sheet", R, (ax + 3.2, ay - 0.2, 0.0), rz=20))
        objs.append(VG.inst(kits["KIT_UW_Ancient_BronzeClamp_A"], "Sheet", R, (ax + 2.6, ay - 1.7, 0.07), rz=70, ry=90))
        objs.append(VG.inst(kits["KIT_UW_Ancient_BronzeClamp_A"], "Sheet", R, (ax + 3.6, ay - 1.8, 0.07), rz=20, ry=90))
        objs.append(VG.inst(kits["KIT_UW_Ancient_BronzeClamp_B_Strap"], "Sheet", R, (ax + 4.6, ay - 0.5, 0.0), rz=80))
        span = max(span, 8.5)
        for txt, x in (("held down", ax), ("pried free", ax + 3.6)):
            t = text(txt, (x, ay - 2.6, 0.12), 0.2, VG.ref_mat("REF_Label"), R)
            t.data.align_x = "CENTER"
            objs.append(t)
            late.append(t)
    objs += [p[0] for p in placed]
    # camera direction first, so labels can face it
    d = cam_dir(az, el)
    cam = camera("cam_" + sid, (0, 0, 0), tuple(d), ortho_scale=10)
    cam.location = Vector((ox + span / 2, row_y / 2, 0)) - d * 4000
    rot = cam.rotation_euler.copy()
    for t in late:
        t.rotation_euler = rot
    for o, cx, ry, r, dep in placed:
        nm = o.name.replace(prefix, "")
        if r == 0:   # front row: the name on the ground in front
            loc = (cx, ry - size * 1.5, size * 0.45)
        else:        # rows behind: the name floats just above the piece
            loc = (cx, ry + dep / 2, o.dimensions.z + size * 0.7)
        t = text(nm, loc, size, VG.ref_mat("REF_Label"), R)
        t.data.align_x = "CENTER"
        t.rotation_euler = rot
        objs.append(t)
    # a 1.8 m figure at the front left, and a scale bar along the front
    fig = VG.figure(f"REF_{sid}_figure_1.8m", R, (ox - max(1.0, size * 2.5), -0.5, 0.0), rz=0)
    objs.append(fig)
    unit = next(u for u in (0.5, 1, 2, 5, 10, 20, 50) if span / u <= 24)
    mb = uw_geom.MB()
    mb2 = uw_geom.MB()
    for i in range(10):
        uw_geom.box_mm(mb if i % 2 == 0 else mb2, (ox + i * unit, -size * 3.4, 0), (ox + (i + 1) * unit, -size * 3.4 + unit * 0.12, unit * 0.06), "x")
    objs.append(VG.ref_obj(mb, f"REF_{sid}_scale_w", R, "REF_ScaleW"))
    objs.append(VG.ref_obj(mb2, f"REF_{sid}_scale_k", R, "REF_ScaleK"))
    t = text(f"scale bar: {unit:g} m per block      figure: 1.8 m", (ox, -size * 5.0, size * 0.4), size * 0.9, VG.ref_mat("REF_Label"), R)
    t.rotation_euler = rot
    objs.append(t)
    VG.plane(f"REF_{sid}_ground", R, (ox + span / 2, span * 1.5, -0.03), (span * 4 + 200, span * 6 + 200), "REF_Ground")
    fit_ortho(cam, objs)
    return cam, [f"KIT_UW_{fam}", R.name]


def main():
    t0 = time.time()
    reset_scene()
    out_dir(SUB)
    kits = {}
    meta = []
    for fam, mod in (("Modern", uw_modern), ("Palace", uw_palace), ("Ancient", uw_ancient)):
        coll = collection(f"KIT_UW_{fam}")
        for o, sheet, note in mod.build(coll):
            o["kit_note"] = note
            kits[o.name] = o
            meta.append((o, fam, note))
    print(f"built {len(kits)} pieces in {time.time() - t0:.1f}s")

    cams = []
    for k, (sid, fam, az, el, rows) in enumerate(SHEETS):
        cam, show = layout_sheet(k, sid, fam, az, el, rows, kits)
        cams.append((sid, cam, show, (0.17, 0.2, 0.23), {"shadows": sid != "kit_ancient_1_gate"}))
    vcams = VG.build_all()
    worlds = {"StoneHand": (0.04, 0.2, 0.22), "Street": (0.05, 0.22, 0.2), "Palace": (0.02, 0.1, 0.16), "Gate": (0.004, 0.015, 0.03)}
    for name, loc, look, lens, (V, refc), opts in vcams:
        c = camera("cam_" + name, loc, look, lens)
        if "clip_start" in opts:
            c.data.clip_start = opts["clip_start"]
        cams.append((name, c, ["VIG_" + V, refc], worlds[V], opts))
    print(f"laid out in {time.time() - t0:.1f}s")

    paths = []
    if not arg("--no-render"):
        for name, cam, show, wc, opts in cams:
            if ONLY and ONLY not in name:
                continue
            setup_workbench(wc, opts.get("shadows", True))
            hidden = [bpy.data.objects[n] for n in opts.get("hide", [])]
            for o in hidden:
                o.hide_render = True
            p = render(cam, f"{SUB}/{name}", RES[0], RES[1], engine="BLENDER_WORKBENCH", show_only=show)
            for o in hidden:
                o.hide_render = False
            paths.append(p)
        if not ONLY:
            contact_sheet(paths, os.path.join(OUT, SUB, "contact_sheet.png"), cols=3)

    # stats for the doc
    with open(os.path.join(OUT, SUB, "kit_stats.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "family", "triangles", "size_x_m", "size_y_m", "size_z_m", "materials", "note"])
        for o, fam, note in meta:
            d = o.dimensions
            w.writerow([o.name, fam, uw_geom.tris(o), f"{d.x:.2f}", f"{d.y:.2f}", f"{d.z:.2f}",
                        " ".join(m.name.replace("M_UW_", "") for m in o.data.materials), note])
    print("stats written")

    if not FAST and not arg("--no-export") and not ONLY:
        out_dir(SUB + "/fbx")
        tmp = collection("_export")
        for o, fam, note in meta:
            loc = o.location.copy()
            o.location = (0, 0, 0)
            tmp.objects.link(o)
            export_fbx(f"{SUB}/fbx/{o.name}", collections=["_export"])
            tmp.objects.unlink(o)
            o.location = loc
        bpy.data.collections.remove(tmp)
        save_blend(f"{SUB}/underwater_kit")
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()

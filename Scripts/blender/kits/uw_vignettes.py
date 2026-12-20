"""Underwater kit vignettes: places from the script assembled from kit pieces only.

Each vignette is built from linked copies of the kit meshes (the way Unreal instances them) at
its true place and depth on Jaladhi. Things that are not part of this kit (the stone hand, the
middle king's hands, the sea surface, the sea floor, a diver for scale, Neela's rope and the
carrier's cable) are drawn as see-through reference shapes in their own REF_ collection.
"""
import math

import bpy
from mathutils import Vector

from fh_common import collection, mat, text
from jaladhi_constants import (ABYSS_Z, CITY_Z, GATE_Y, MARKET_CENTER, MARKET_RADIUS, OFFICE_FLOOR_Z, PALM_CENTER,
                               PALM_SIZE, PLATEAU, RACE_STREET, RUIN_TOP, STONE_HAND, ABYSS_Y)
from uw_geom import MB, box_mm, cyl, lathe, loft, rng_for, tube, M4
import uw_ancient as AN
import uw_modern as MO

_n = {}


def ref_mat(name):
    cols = {"REF_Hero": ((0.78, 0.66, 0.5), 0.6, 0.35, 0.0), "REF_Water": ((0.25, 0.65, 0.75), 0.1, 0.18, 0.4),
            "REF_Seabed": ((0.16, 0.2, 0.18), 0.9, 1.0, 0.0), "REF_Figure": ((1.0, 0.42, 0.08), 0.5, 1.0, 0.8),
            "REF_Rope": ((0.95, 0.8, 0.35), 0.6, 1.0, 0.5), "REF_Label": ((1.0, 0.97, 0.9), 0.5, 1.0, 2.0),
            "REF_Ground": ((0.52, 0.54, 0.55), 0.9, 1.0, 0.0), "REF_ScaleW": ((0.95, 0.95, 0.95), 0.5, 1.0, 0.3),
            "REF_ScaleK": ((0.05, 0.05, 0.05), 0.5, 1.0, 0.0)}
    c, r, a, e = cols[name]
    return mat(name, c, r, alpha=a, emit=e)


def ref_obj(mb, name, coll, m):
    """Finish a reference mesh with a single REF material (not a kit surface)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in mb.verts], [], [list(f[0]) for f in mb.faces])
    me.update()
    for p, f in zip(me.polygons, mb.faces):
        p.use_smooth = f[2]
    me.materials.append(ref_mat(m))
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def inst(kit, vig, coll, loc, rz=0.0, rx=0.0, ry=0.0, parent=None):
    """A linked copy of a kit piece: shares its mesh, as an Unreal instance would."""
    src = bpy.data.objects[kit] if isinstance(kit, str) else kit
    short = src.name.replace("KIT_UW_", "")
    k = (vig, short)
    _n[k] = _n.get(k, 0) + 1
    o = bpy.data.objects.new(f"VIG_{vig}_{short}_{_n[k]:02d}", src.data)
    coll.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    if parent is not None:
        o.parent = parent
    return o


def figure(name, coll, loc, rz=0.0, swim=False, helmet=False):
    """A 1.8 m person for scale (a diver when swim/helmet), bright orange."""
    mb = MB()
    for sx in (-1, 1):
        cyl(mb, (sx * 0.1, 0, 0.0), (sx * 0.1, 0, 0.86), 0.065, 0.085, 8, "x")
        cyl(mb, (sx * 0.1, -0.05, 0.0), (sx * 0.1, -0.28 if swim else -0.12, 0.03), 0.06, 0.04, 6, "x")
    loft(mb, [[(0.17 * math.cos(a), 0.1 * math.sin(a), 0.86) for a in [k * math.tau / 10 for k in range(10)]],
              [(0.16 * math.cos(a), 0.1 * math.sin(a), 1.1) for a in [k * math.tau / 10 for k in range(10)]],
              [(0.21 * math.cos(a), 0.12 * math.sin(a), 1.45) for a in [k * math.tau / 10 for k in range(10)]]], "x", smooth=True)
    cyl(mb, (0, 0, 1.45), (0, 0, 1.55), 0.05, 0.05, 6, "x")
    r = 0.16 if helmet else 0.11
    lathe(mb, [(0.0, 0.0), (r * 0.7, 0.02), (r, r * 0.6), (r * 0.95, r * 1.2), (r * 0.6, r * 1.7), (0.0, r * 1.8)], 10, "x",
          center=(0, 0, 1.8 - r * 1.8))
    for sx in (-1, 1):
        if swim:
            tube(mb, [(sx * 0.2, 0, 1.42), (sx * 0.32, -0.15, 1.6), (sx * 0.25, -0.4, 1.75)], 0.045, 6, "x")
        else:
            tube(mb, [(sx * 0.21, 0, 1.42), (sx * 0.26, 0.02, 1.15), (sx * 0.24, -0.04, 0.85)], 0.045, 6, "x")
    o = ref_obj(mb, name, coll, "REF_Figure")
    o.location = loc
    if swim:
        o.rotation_euler = (math.radians(-80), 0, math.radians(rz))
    else:
        o.rotation_euler = (0, 0, math.radians(rz))
    return o


def plane(name, coll, center, size, m, rot=(0, 0, 0)):
    mb = MB()
    hx, hy = size[0] / 2, size[1] / 2
    ids = [mb.v(p) for p in ((-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0))]
    mb.face(ids, "x")
    o = ref_obj(mb, name, coll, m)
    o.location = center
    o.rotation_euler = tuple(math.radians(r) for r in rot)
    return o


def label(txt, loc, size, coll, rot=(90, 0, 0)):
    t = text(txt, loc, size, ref_mat("REF_Label"), coll, rot)
    t.data.align_x = "CENTER"
    return t


def line(name, coll, pts, r=0.05, m="REF_Rope"):
    mb = MB()
    tube(mb, pts, r, 6, "x", caps=True)
    return ref_obj(mb, name, coll, m)


def empty(name, coll, loc, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    coll.objects.link(e)
    e.location = loc
    e.rotation_euler = tuple(math.radians(r) for r in rot)
    return e


# ---------------------------------------------------------------------------- 1. the stone hand tower
def stone_hand(cams):
    """Neela's morning dive: the tower leaning on the stone hand's wrist, its top floor 12 m down."""
    V = "StoneHand"
    C = collection("VIG_StoneHand")
    R = collection("REF_StoneHand")
    HX, HY = STONE_HAND
    tower = bpy.data.objects["KIT_UW_Modern_Tower_StoneHand"]
    lv = tower["levels"]
    top_floor = lv[-2]               # slab top of the top floor, local
    lean = 5.0
    bz = OFFICE_FLOOR_Z - top_floor * math.cos(math.radians(lean))
    bx = HX + 26.0
    by = HY + 6.0
    frame = empty("VIG_StoneHand_TowerFrame", C, (bx, by, bz), (0, -lean, 0))
    inst(tower, V, C, (0, 0, 0), parent=frame)
    z = top_floor
    # the office floor: desks in rows, a chair on the ceiling, glass partitions, cabinets, a failing ceiling
    for x in (-7.4, 7.4):
        for y in (-5.2, -2.4, 0.9):
            inst("KIT_UW_Modern_DeskBank_A", V, C, (x, y, z), rz=0, parent=frame)
    for x, y, r in ((-8.5, -6.2, 10), (-6.0, -4.3, 190), (7.0, -1.4, 170), (8.8, 1.9, 200), (-6.6, 0.0, 15)):
        inst("KIT_UW_Modern_Chair_A", V, C, (x, y, z), rz=r, parent=frame)
    ceiling = z + MO.FLOOR_H - MO.SLAB_T
    inst("KIT_UW_Modern_Chair_A", V, C, (1.2, -0.6, ceiling), rx=180, rz=30, parent=frame)     # the chair on the ceiling
    for i, x in enumerate((-9.9, -6.85, -3.8)):
        inst("KIT_UW_Modern_Partition_Glass_B_Broken" if i == 1 else "KIT_UW_Modern_Partition_Glass_A", V, C,
             (x, 3.2, z), parent=frame)
    for i, x in enumerate((4.6, 5.1, 5.6, 6.1)):
        inst("KIT_UW_Modern_FilingCabinet_B_Open" if i == 2 else "KIT_UW_Modern_FilingCabinet_A", V, C,
             (x + 2.0, 13.9, z), rz=180, parent=frame)
    inst("KIT_UW_Modern_Ceiling_B_FallenSlab", V, C, (-3.2, 6.4, z), rz=12, parent=frame)
    inst("KIT_UW_Modern_Desk_B_Overturned", V, C, (-0.8, 9.0, z), rz=70, parent=frame)
    inst("KIT_UW_Modern_FilingCabinet_B_Open", V, C, (-1.0, 12.2, z), rz=200, parent=frame)
    for x, y in ((7.5, -3.75), (7.5, 3.75), (-7.5, -3.75)):
        grid_top = bpy.data.objects["KIT_UW_Modern_Ceiling_A_Suspended"]["grid_top"]
        inst("KIT_UW_Modern_Ceiling_A_Suspended", V, C, (x, y, ceiling - 0.55 - grid_top), parent=frame)
    inst("KIT_UW_Modern_NoticeBoard_A", V, C, (-0.6, -11.3, z), parent=frame)
    # reference: the stone hand (hero asset), the sea, the hollow floor, Neela on her rope
    mb = MB()
    cyl(mb, (HX, HY, -125), (HX, HY, 0), 13, 10, 24, "x")
    lathe(mb, [(0, -11), (9, -9), (13, 0), (12, 9), (7, 13), (0, 14)], 16, "x", center=(HX, HY, 4))
    for f, ox in enumerate((-10, -3.5, 3.5, 10)):
        cyl(mb, (HX + ox, HY - 1, 12), (HX + ox * 1.15, HY - 3, 30 - abs(ox) * 0.4), 4.2, 3.2, 10, "x")
    cyl(mb, (HX + 13, HY - 2, 6), (HX + 19, HY - 8, 16), 4.5, 3.5, 10, "x")
    ref_obj(mb, "REF_StoneHand_hero_placeholder", R, "REF_Hero")
    plane("REF_StoneHand_sea_surface", R, (HX + 20, HY, 0), (220, 220), "REF_Water")
    plane("REF_StoneHand_hollow_floor", R, (HX + 20, HY, bz - 0.5), (220, 220), "REF_Seabed")
    D = 4 * MO.BAY
    win_local = Vector((-3 * MO.BAY / 2 + 3.0, -D / 2 - MO.FACADE_OFF, z + 1.6))   # the broken window the rope runs to
    win = M4((bx, by, bz), ry=-lean) @ win_local
    knuckle = Vector((HX + 5, HY - 9, 12))
    line("REF_StoneHand_rope_line", R, [knuckle, knuckle.lerp(win, 0.5) + Vector((0, 0, -1.5)), win], 0.1)
    figure("REF_StoneHand_Neela_1.8m", R, tuple(win + Vector((-0.6, -2.2, 0.4))), rz=180, swim=True)
    lab_rot = (90, 0, 0)
    label("sea level 0 m", (bx + 26, by - 20, 0.8), 2.0, R, rot=lab_rot)
    label(f"office floor {OFFICE_FLOOR_Z:.0f} m", (bx + 26, by - 20, OFFICE_FLOOR_Z - 0.6), 2.0, R, rot=lab_rot)
    label(f"tower foot {bz:.0f} m", (bx + 26, by - 20, bz + 1.0), 2.0, R, rot=lab_rot)
    label("stone hand (hero, not in kit)", (HX - 6, HY - 16, 33), 2.0, R, rot=lab_rot)
    cams.append(("vig_stonehand_1_dive", (bx - 6, by - 125, -14.0), (bx - 10, by, -26.0), 28, (V, "REF_StoneHand"), {}))
    inside_a = M4((bx, by, bz), ry=-lean) @ Vector((-9.6, -2.5, z + 1.7))
    inside_b = M4((bx, by, bz), ry=-lean) @ Vector((6.0, 4.0, z + 1.0))
    cams.append(("vig_stonehand_2_office", tuple(inside_a), tuple(inside_b), 16, (V, "REF_StoneHand"),
                 {"clip_start": 0.05, "shadows": False}))


# ---------------------------------------------------------------------------- 2. the drowned street
def street(cams):
    """The racers' street between the middle king's hands, 14 m down, its roadway broken open onto
    the avenue below: shopfronts, a bus on its side, leaning lamp posts."""
    V = "Street"
    C = collection("VIG_Street")
    R = collection("REF_Street")
    rng = rng_for(301)
    sx, sy = RACE_STREET
    deck_base = CITY_Z - MO.DECK
    av_floor = CITY_Z - 8.0                    # the avenue's road surface
    av_base = av_floor - MO.DECK
    ys = [sy - 52.5 + 15 * k for k in range(8)]   # eight 15 m lengths, south to north
    pieces = ["Road_A", "Road_A", "Road_B_BrokenHole", "Road_A", "Road_C_BrokenEnd", None, "Road_C_BrokenEnd", "Road_A"]
    for y, p in zip(ys, pieces):
        if p is None:
            continue
        rz = 180 if (p == "Road_C_BrokenEnd" and y > sy) else 0
        inst("KIT_UW_Modern_" + p, V, C, (sx, y, deck_base), rz=rz)
    # the avenue below: its road, shop bays down both sides, columns holding the deck
    for y in ys:
        inst("KIT_UW_Modern_Road_A", V, C, (sx, y, av_base))
    for side in (-1, 1):
        for k in range(16):
            y = ys[0] - 7.5 + MO.BAY * (k + 0.5)
            p = "Shopfront_B_Broken" if rng.random() < 0.4 else "Shopfront_A"
            inst("KIT_UW_Modern_" + p, V, C, (sx + side * (MO.ROAD_W / 2 + 0.6), y, av_floor + 0.15),
                 rz=90 if side < 0 else -90)
        for y in ys[::2]:
            inst("KIT_UW_Modern_DeckColumn_A", V, C, (sx + side * 4.9, y + 7.5, av_floor + 0.15))
        # low broken blocks along the street, standing on the avenue level
        for k, y in enumerate((ys[0] + 8, ys[3] + 2, ys[6] - 4)):
            inst("KIT_UW_Modern_Block_Low", V, C, (sx + side * 17.2, y, av_floor), rz=0 if side > 0 else 180)
    inst("KIT_UW_Modern_Bus_B_OnSide", V, C, (sx - 0.5, ys[2] + 1.5, av_floor), rz=28)
    inst("KIT_UW_Modern_Car_A", V, C, (sx + 2.0, ys[0] + 3.0, CITY_Z), rz=12)
    inst("KIT_UW_Modern_Car_A", V, C, (sx - 1.6, ys[5] - 2.0, av_floor), rz=-25)
    for k, y in enumerate(ys):
        for side in (-1, 1):
            if pieces[k] is None or (pieces[k] == "Road_C_BrokenEnd" and side > 0):
                continue
            p = "LampPost_B_Bent" if rng.random() < 0.35 else "LampPost_A"
            inst("KIT_UW_Modern_" + p, V, C, (sx + side * 5.3, y + 4.0, CITY_Z + 0.15), rz=90 if side < 0 else -90)
    # lamp posts in the avenue stand where the deck has gone, leaning
    for x, dy, p, r in ((5.3, -3.0, "LampPost_A", 14), (-5.3, 4.0, "LampPost_B_Bent", -8), (5.3, 6.5, "LampPost_A", -22)):
        inst("KIT_UW_Modern_" + p, V, C, (sx + x, ys[5] + dy, av_floor + 0.15), rz=-90 if x > 0 else 90, ry=r)
    for k in range(7):
        inst("KIT_UW_Modern_Kerb_B_Broken" if k % 2 else "KIT_UW_Modern_Kerb_A", V, C,
             (sx + rng.uniform(-4, 4), ys[5] + rng.uniform(-8, 8), av_floor + 0.15), rz=rng.uniform(0, 180))
    # reference: the hands at the surface, the sea, a racer
    mb = MB()
    px, py = PALM_CENTER
    box_mm(mb, (px - PALM_SIZE[0] / 2, py - PALM_SIZE[1] / 2, -3.5), (px + PALM_SIZE[0] / 2, py + PALM_SIZE[1] / 2, 1.5), "x")
    mx, my = MARKET_CENTER
    cyl(mb, (mx, my, -6), (mx, my, 3.0), MARKET_RADIUS, MARKET_RADIUS, 32, "x")
    ref_obj(mb, "REF_Street_king_hands_placeholder", R, "REF_Hero")
    plane("REF_Street_sea_surface", R, (sx, sy, 0), (260, 220), "REF_Water")
    plane("REF_Street_city_floor", R, (sx, sy, av_base - 0.1), (260, 220), "REF_Seabed")
    figure("REF_Street_racer_1.8m", R, (sx + 1.5, ys[1], CITY_Z + 1.6), rz=0, swim=True)
    label("the Palm (hero)", (px, py - 38, 3), 2.5, R, rot=(60, 0, 20))
    label("the market hand (hero)", (mx, my - 34, 5), 2.5, R, rot=(60, 0, 20))
    label(f"street {CITY_Z:.0f} m", (sx + 2, ys[0] - 9, CITY_Z + 0.4), 1.6, R, rot=(60, 0, 20))
    label(f"avenue {av_floor:.0f} m", (sx + 2, ys[0] - 9, av_floor + 0.4), 1.6, R, rot=(60, 0, 20))
    cams.append(("vig_street_1_aerial", (sx + 14, ys[0] - 34, 16), (sx - 1, ys[3] + 2, CITY_Z - 6), 26, (V, "REF_Street"),
                 {"hide": ["REF_Street_sea_surface"]}))
    cams.append(("vig_street_2_avenue", (sx + 2.6, ys[0] + 2, av_floor + 2.2), (sx - 1.0, ys[3] + 2, av_floor + 5.5), 18,
                 (V, "REF_Street"), {"clip_start": 0.05, "hide": ["REF_Street_sea_surface"], "shadows": False}))


# ---------------------------------------------------------------------------- 3. the palace domes
def _square_hall(V, C, cx, cy, z, side_bays, piece, dome=None, bay=4.5):
    """Four walls of kit pieces round a square, a dome on top. piece: a kit name or a list per side."""
    half = side_bays * bay / 2
    sides = (("S", 0), ("E", 90), ("N", 180), ("W", 270))
    for si, (sname, rz) in enumerate(sides):
        p = piece[si] if isinstance(piece, (list, tuple)) else piece
        for k in range(side_bays):
            t = -half + bay * (k + 0.5)
            ca, sa = math.cos(math.radians(rz)), math.sin(math.radians(rz))
            lx, ly = t, -half
            x, y = cx + lx * ca - ly * sa, cy + lx * sa + ly * ca
            pk = p[k] if isinstance(p, (list, tuple)) else p
            if pk:
                inst("KIT_UW_Palace_" + pk, V, C, (x, y, z), rz=rz)
    if dome:
        inst("KIT_UW_Palace_" + dome, V, C, (cx, cy, z + 8.0))


def palace(cams):
    """A cluster of the old palace's domes on the slope north of the towers, about 80 m down: a hall
    under a whole dome, a hall under the dome broken open on its mosaic floor, the great dome, the
    east hall's dark doorway at the top of its steps, a colonnade, pavilions and rubble."""
    V = "Palace"
    C = collection("VIG_Palace")
    R = collection("REF_Palace")
    rng = rng_for(401)
    py = 2600.0
    slope_len = ABYSS_Y - PLATEAU[1]
    pz = RUIN_TOP + (py - PLATEAU[1]) / slope_len * (-150 - RUIN_TOP)
    px = 0.0
    z = pz
    # terrace of mosaic floor tiles
    for i in range(-3, 4):
        for j in range(-3, 7):
            p = "HallFloor_B_Broken" if (i, j) in ((2, -1), (-2, 1)) else "HallFloor_A_Mosaic"
            inst("KIT_UW_Palace_" + p, V, C, (px + i * 8.0, py + j * 8.0 + 4, z - 0.5), rz=90 * ((i + j) % 4))
    # hall 1: arcades under the whole dome
    _square_hall(V, C, px - 15.0, py + 6.0, z, 4, ["Arch_A", "Arch_A", "WallPanel_A_Carved", ["Arch_A", "WallPanel_B_WaveScreen", "WallPanel_B_WaveScreen", "Arch_A"]],
                 "Dome_A_Whole")
    # hall 2: under the broken dome, its mosaic floor open to the water
    _square_hall(V, C, px + 9.0, py + 10.0, z, 4,
                 [["Arch_A", "Arch_B_Broken", "Arch_A", "Arch_A"], "WallPanel_A_Carved", ["WallPanel_C_Broken", "WallPanel_A_Carved", "WallPanel_C_Broken", None],
                  "Arch_A"], "Dome_B_Broken")
    # the great dome behind
    _square_hall(V, C, px - 4.0, py + 40.0, z, 5, "WallPanel_A_Carved", None)
    inst("KIT_UW_Palace_Dome_C_Great", V, C, (px - 4.0, py + 40.0, z + 8.0))
    # the east hall: its doorway at the head of the steps, dark behind
    inst("KIT_UW_Palace_Portal_A", V, C, (px + 28.0, py + 4.0, z), rz=-90)
    for k, y in enumerate((-3.25, 11.25, 15.75, -7.75)):
        p = ("WallPanel_A_Carved", "WallPanel_B_WaveScreen", "WallPanel_C_Broken", "WallPanel_A_Carved")[k]
        inst("KIT_UW_Palace_" + p, V, C, (px + 28.0, py + y, z), rz=-90)
    inst("KIT_UW_Palace_Balcony_A", V, C, (px + 28.0, py - 3.25, z + 3.6), rz=-90)
    # steps up onto the terrace from the sea floor
    inst("KIT_UW_Palace_Steps_A", V, C, (px + 6.0, py - 24.0 - 4.7, z - 1.2))
    inst("KIT_UW_Palace_Steps_B_Broken", V, C, (px - 14.0, py - 24.0 - 4.7, z - 1.2))
    # a colonnade along the south edge, some fallen
    for k in range(7):
        x = px - 22.0 + k * 6.0
        p = ["Column_A", "Column_A", "Column_B_Snapped", "Column_A", "Column_C_Fallen", "Column_A", "Column_B_Snapped"][k]
        inst("KIT_UW_Palace_" + p, V, C, (x, py - 13.0, z), rz=rng.uniform(-10, 10) if "Fallen" in p else 0)
    inst("KIT_UW_Palace_Pavilion_A", V, C, (px - 26.0, py - 4.0, z))
    inst("KIT_UW_Palace_Pavilion_A", V, C, (px + 22.0, py + 26.0, z))
    inst("KIT_UW_Palace_Rubble_DomeShards_A", V, C, (px + 12.0, py - 6.0, z))
    inst("KIT_UW_Palace_Arch_C_Fallen", V, C, (px + 9.0, py + 10.0, z), rz=20)
    # reference: the sea floor sloping north towards the abyss, a diver
    slope_ang = math.degrees(math.atan2(-150 - RUIN_TOP, slope_len))
    plane("REF_Palace_slope", R, (px, py + 10, z - 1.2), (180, 160), "REF_Seabed", rot=(slope_ang, 0, 0))
    figure("REF_Palace_diver_1.8m", R, (px + 24.0, py + 4.0, z), rz=-90)
    label(f"palace terrace, about {abs(z):.0f} m down", (px - 22, py - 30, z + 1.5), 2.2, R, rot=(90, 0, 40))
    cams.append(("vig_palace_1_domes", (px + 88, py - 60, z + 42), (px - 2, py + 16, z + 8), 30, (V, "REF_Palace"), {}))
    cams.append(("vig_palace_2_broken_dome", (px + 30, py - 22, z + 36), (px + 9, py + 11, z + 2), 30, (V, "REF_Palace"), {}))


# ---------------------------------------------------------------------------- 4. the Gate
def gate(cams):
    """The Gate on the abyss floor, 600 m down: 200 m of carved stone over one door, the wall
    running away on both sides, the halls behind it and the altar with the copper spool."""
    V = "Gate"
    C = collection("VIG_Gate")
    R = collection("REF_Gate")
    gx, gy, gz = 0.0, GATE_Y, ABYSS_Z
    inst("KIT_UW_Ancient_Gate_A", V, C, (gx, gy, gz))
    for side in (-1, 1):
        for k in range(8):
            x = side * (AN.BASE_W / 2 + 20.0 + 40.0 * k)
            p = "Wall_B_Breach" if (side, k) in ((1, 3), (-1, 5)) else "Wall_A"
            inst("KIT_UW_Ancient_" + p, V, C, (gx + x, gy + AN.WALL_Y, gz))
    halls = ["Hall_A", "Hall_B_Collapsed", "Hall_C_Last"]
    for k, (h, y0) in enumerate(zip(halls, AN.HALL_Y)):
        inst("KIT_UW_Ancient_" + h, V, C, (gx, gy + y0, gz))
        if k < 2:
            inst("KIT_UW_Ancient_Hall_DoorWall_A", V, C, (gx, gy + y0 + AN.HALL_L, gz))
    # the altar on the last hall's dais, the spool in its cradles, the clamps over it (separate objects)
    ax, ay, az = gx, gy + AN.HALL_Y[2] + 15.0, gz + 1.8
    inst("KIT_UW_Ancient_Altar_A", V, C, (ax, ay, az))
    inst("KIT_UW_Ancient_CopperSpool_A", V, C, (ax, ay, az + AN.ALTAR_TOP + 0.02))
    for sx in (-1, 1):
        inst("KIT_UW_Ancient_BronzeClamp_A", V, C, (ax + sx * AN.CLAMP_OUT, ay, az + AN.ALTAR_TOP))
    inst("KIT_UW_Ancient_BronzeClamp_B_Strap", V, C, (ax, ay, az + AN.ALTAR_TOP))
    # fallen blocks and slabs about the foot of the Gate
    rng = rng_for(501)
    for k in range(10):
        p = rng.choice(["WallBlock_A", "WallBlock_B_Carved", "WallBlock_C_Split"])
        inst("KIT_UW_Ancient_" + p, V, C, (gx + rng.choice((-1, 1)) * rng.uniform(16, 70), gy - rng.uniform(4, 30), gz), rz=rng.uniform(0, 180))
    inst("KIT_UW_Ancient_Rubble_FallenSlabs_A", V, C, (gx + 44, gy - 14, gz), rz=30)
    # reference: the abyss floor, a diver at the threshold, the carrier's cable down to the roof hole
    plane("REF_Gate_abyss_floor", R, (gx, gy + 100, gz - 0.05), (1400, 900), "REF_Seabed")
    figure("REF_Gate_diver_1.8m", R, (gx + 2.0, gy - 6.0, gz + 0.8), rz=10, helmet=True)
    hx0, hx1, hy0, hy1 = AN.ROOF_HOLE
    cx, cy = gx + (hx0 + hx1) / 2, gy + (hy0 + hy1) / 2
    line("REF_Gate_carrier_cable", R, [(cx, cy, gz + 420), (cx, cy, gz + 10)], 0.25)
    label("the Gate, 200 m, on the abyss floor 600 m down", (gx, gy - 60, gz + 216), 8.0, R, rot=(90, 0, -34))
    cams.append(("vig_gate_1_wide", (gx - 230, gy - 330, gz + 40), (gx + 10, gy + 20, gz + 92), 24, (V, "REF_Gate"), {}))
    cams.append(("vig_gate_2_threshold", (gx + 5.0, gy - 58.0, gz + 4.0), (gx, gy, gz + 15.0), 24, (V, "REF_Gate"),
                 {"clip_start": 0.05}))
    hc = gy + AN.HALL_Y[2]
    cams.append(("vig_gate_3_last_hall", (gx - 6.5, hc + 3.0, gz + 5.5), (gx + 1.5, hc + 24.0, gz + 8.0), 18, (V, "REF_Gate"),
                 {"clip_start": 0.05, "shadows": False}))


def build_all():
    cams = []
    stone_hand(cams)
    street(cams)
    palace(cams)
    gate(cams)
    return cams

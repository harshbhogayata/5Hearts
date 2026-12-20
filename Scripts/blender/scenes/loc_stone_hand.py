"""The stone hand dive site and the drowned tower's office floor (SET-17, SET-18, SET-19).

Scenes 1.1 (the morning dive), 1.2 (the borrowed skiff) and 2.13 (the optional deep dive into the
atrium). Chapter 10 repeats 1.1 on the same route, so the office floor is laid out to be reused.

PROPOSAL (differs from the scale model, which stands the hand upright with its palm in the air):
the script needs coral thick on the palm, boats tied to the fingers and a stone knuckle at the
water anchoring Neela's rope, so this layout lays a left hand palm-up with its palm a couple of
metres under the surface (a sunlit coral reef), the four fingers rising out of the water from
their knuckles on the south edge and curling up to fingertips about 30 m high (the scale model's
height), and the thumb on the east by the wrist. The wrist dives north into the deep, and the
tower leans west against it (the scale model's 9 degree lean), its top floor at OFFICE_FLOOR_Z.
The rope runs from the thumb's knuckle down the wrist to the office's broken window.
Because the tower needs floors under the office (2.13), the sea floor round the hand drops to a
basin about 66 m deep, below the drowned city's 14 m streets.

Run: python3 Scripts/blender/scenes/loc_stone_hand.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, SKY_GOLD, SEA_SHALLOW, SEA_MID, beam, begin, box, char, cyl, limb, path,  # noqa: E402
                          plan, render_all, section_water, shot, slot, sphere, water, seabed)
from mathutils import Euler, Vector  # noqa: E402  (after bpy is loaded)

begin("stone_hand", "The stone hand and the drowned office floor (SET-17, SET-18, SET-19)", sky=SKY_GOLD, sun=(95, 10))
rnd = random.Random(17)

HX, HY = J.STONE_HAND
BASIN_Z = -66.0                 # local sea floor round the hand (proposed; the town's streets are at CITY_Z)
PALM_TOP = -1.8                 # the coral reef on the palm, sunlit, a breath down
KNUCKLE_Z = 0.6                 # knuckles awash: boats tie here
TIP_Z = 30.0                    # fingertips, as the scale model
LEAN = -9.0                     # the tower leans west onto the wrist (degrees about the north axis)
OFFICE = Vector((HX + 21.0, HY + 25.0, J.OFFICE_FLOOR_Z))   # centre of the office floor (the pivot of the lean)
FLOOR_H = 3.6
R = Euler((0, math.radians(LEAN), 0)).to_matrix()


def tw(p):
    """Tower-local (x east, y north, z up from the office floor) to world, with the lean."""
    return tuple(OFFICE + R @ Vector(p))


def tbox(name, c, s, m, coll=None):
    return box(name, tw(c), s, m, coll or C["massing"], rot=(0, LEAN, 0))


def tslot(aid, c, s, **kw):
    return slot(aid, tw(c), s, rot=(0, LEAN, 0), **kw)


# ---------------------------------------------------------------------------- water and sea floor
water((HX, HY), 3000)
BC, BS = (HX + 10, HY + 20), 170       # the basin: centre and width
for name, c, sz in (("n", (BC[0], BC[1] + BS / 2 + 182.5), (900, 365)), ("s", (BC[0], BC[1] - BS / 2 - 182.5), (900, 365)),
                    ("e", (BC[0] + BS / 2 + 182.5, BC[1]), (365, BS)), ("w", (BC[0] - BS / 2 - 182.5, BC[1]), (365, BS))):
    box("drowned_city_ground_" + name, (c[0], c[1], (J.CITY_Z + BASIN_Z - 4) / 2), (sz[0], sz[1], J.CITY_Z - BASIN_Z + 4),
        M("city"), C["massing"])
seabed(BC, (BS, BS), z=BASIN_Z, m="ruin", name="basin_floor")
section_water((HX + 10, HY + 60), (300, 0.5), BASIN_Z)
# drowned modern blocks round the basin rim
for i in range(22):
    a = rnd.uniform(0, math.tau)
    r = rnd.uniform(95, 260)
    x, y = HX + 10 + r * math.cos(a), HY + 20 + r * math.sin(a)
    top = rnd.uniform(-11, -4)
    box(f"drowned_block{i}", (x, y, (J.CITY_Z + top) / 2), (rnd.uniform(14, 36), rnd.uniform(14, 36), top - J.CITY_Z),
        M("city"), C["massing"])

# ---------------------------------------------------------------------------- the stone hand (massing)
K = C["kings"]
sphere("stonehand_palm", (HX, HY, PALM_TOP - 4.5), (32, 30, 9), M("stone_wet"), K)
sphere("stonehand_heel", (HX - 2, HY + 9, PALM_TOP - 3), (26, 16, 8), M("stone_wet"), K)
WRIST = (HX - 1, HY + 15, -5)
limb("stonehand_forearm", WRIST, (HX + 8, HY + 85, BASIN_Z - 4), 10, 12.5, M("stone_deep"), K)
FINGERS = {}
for name, ox, r, tip in (("index", 10.5, 3.4, TIP_Z), ("middle", 3.5, 3.5, TIP_Z + 1), ("ring", -3.5, 3.3, TIP_Z - 1.5),
                          ("little", -10.5, 2.9, TIP_Z - 6)):
    kn = (HX + ox, HY - 12, KNUCKLE_Z)
    mid = (HX + ox * 1.05, HY - 21, 12)
    tp = (HX + ox * 1.05, HY - 18, tip - r)
    limb(f"stonehand_{name}_lower", kn, mid, r, r * 0.95, M("stone"), K)
    limb(f"stonehand_{name}_upper", mid, tp, r * 0.95, r * 0.85, M("stone"), K)
    sphere(f"stonehand_{name}_tip", tp, (1.7 * r,) * 3, M("stone"), K)
    FINGERS[name] = kn
THUMB_KNUCKLE = (HX + 13.5, HY + 6, KNUCKLE_Z)
limb("stonehand_thumb_lower", THUMB_KNUCKLE, (HX + 21, HY + 3, 8), 4.2, 3.9, M("stone"), K)
limb("stonehand_thumb_upper", (HX + 21, HY + 3, 8), (HX + 24, HY - 4, 14.5), 3.9, 3.4, M("stone"), K)
sphere("stonehand_thumb_tip", (HX + 24, HY - 4, 14.5), (6.4, 6.4, 6.4), M("stone"), K)
for i in range(40):  # coral on the palm
    a, rr = rnd.uniform(0, math.tau), rnd.uniform(0, 12)
    sphere("coral", (HX + rr * math.cos(a), HY - 2 + rr * math.sin(a) * 0.9, PALM_TOP + 0.2),
           (rnd.uniform(0.8, 2.2), rnd.uniform(0.8, 2.2), rnd.uniform(0.5, 1.4)), M("coral"), C["massing"])

# ---------------------------------------------------------------------------- the leaning tower
T = C["massing"]
W2 = 11.0
tbox("tower_shaft", (0, 0, -17.8), (22, 22, 34.4), M("tower"))                  # floors under the office (seen outside)
# the podium round the atrium: walls, a floor and a roof with the broken skylight beside the shaft
for name, c, sz in (("n", (4, 24, -45), (40, 0.5, 20)), ("s", (4, -12, -45), (40, 0.5, 20)),
                    ("e", (24, 6, -45), (0.5, 36, 20)), ("w", (-16, 6, -45), (0.5, 36, 20)),
                    ("roof_a", (-2, 6, -35), (28, 36, 0.5)), ("roof_b", (23, 6, -35), (2, 36, 0.5)),
                    ("roof_c", (17, 0.5, -35), (10, 25, 0.5)), ("roof_d", (17, 22.5, -35), (10, 3, 0.5)),
                    ("floor", (4, 6, -55), (40, 36, 0.5))):
    tbox("podium_" + name, c, sz, M("tower"))
tbox("podium_skylight_glass", (14.5, 17, -35), (5, 8, 0.1), M("glass"))  # half the skylight still glazed
for i in range(4):
    tbox("atrium_gallery", (4, 23 - 0.0, -51 + i * 4), (40, 3, 0.3), M("tower"))
# the office floor itself, built to be reused in Chapter 10. Local frame: broken window in the south
# face (toward the hand), the current runs north up the aisle to the collapsed section at the far end.
HOLE = (-6.5, 8.0, 5.0, 4.0)            # the collapsed floor section (x, y, width, depth), down to the floors below
for name, c, sz in (("s", (0, -2.5), (22, 17)), ("n", (0, 10.5), (22, 1)), ("w", (-10, 8), (2, 4)), ("e", (3.5, 8), (15, 4))):
    tbox("office_floor_" + name, (c[0], c[1], -0.15), (sz[0], sz[1], 0.3), M("city"))
tbox("office_ceiling", (0, 0, FLOOR_H + 0.2), (22, 22, 0.4), M("tower"))
for gx in (-7.3, 0, 7.3):
    for gy in (-7.3, 0, 7.3):
        if (gx, gy) != (7.3, 7.3):
            tbox("office_column", (gx, gy, FLOOR_H / 2), (0.7, 0.7, FLOOR_H), M("tower"))
tbox("stair_core", (7.5, 7.5, FLOOR_H / 2), (5, 5, FLOOR_H), M("tower"))
WIN_X = -3.5                             # the broken window, south face
for side, c, sz in (("n", (0, W2, FLOOR_H / 2), (22, 0.1, FLOOR_H)), ("e", (W2, 0, FLOOR_H / 2), (0.1, 22, FLOOR_H)),
                    ("w", (-W2, 0, FLOOR_H / 2), (0.1, 22, FLOOR_H)),
                    ("s_w", ((-W2 + WIN_X - 1.25) / 2, -W2, FLOOR_H / 2), (WIN_X - 1.25 + W2, 0.1, FLOOR_H)),
                    ("s_e", ((W2 + WIN_X + 1.25) / 2, -W2, FLOOR_H / 2), (W2 - WIN_X - 1.25, 0.1, FLOOR_H))):
    tbox("office_glass_" + side, c, sz, M("glass"))
WINDOW = (WIN_X, -W2, 1.6)
for x in (-8.2, -6.4, 0.6, 2.4):        # desks in rows either side of the aisle the current runs up
    for y in (-7.5, -4.5, -1.5, 1.5):
        tbox("desk", (x, y, 0.38), (1.5, 0.8, 0.75), M("wood_dark"))
tbox("partition_etched", (5.0, -2.0, 1.7), (0.08, 12, 3.4), M("glass"))

# ---------------------------------------------------------------------------- slots
slot("SET-17", (HX + 4, HY - 6, 12), (58, 52, 40), part="the hand above water")
slot("SET-17", (HX + 2, HY + 30, -32), (26, 70, 60), part="wrist and forearm into the deep")
tslot("SET-18", (0, 0, FLOOR_H / 2 + 0.1), (22.2, 22.2, FLOOR_H + 0.6), part="top floor, 12 m down", alpha=0.14)
tslot("SET-19", (4, 6, -45), (40.4, 36.4, 20.4), part="atrium under a broken skylight")
rope_a = (THUMB_KNUCKLE[0] - 1.5, THUMB_KNUCKLE[1] + 2.0, KNUCKLE_Z + 0.5)
rope_b = tw((WINDOW[0] - 0.2, WINDOW[1], WINDOW[2]))
beam("rope_line", rope_a, rope_b, 0.05, 0.05, M("rope"))
d = Vector(rope_b) - Vector(rope_a)
e = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_euler()
slot("PROP-04", tuple((Vector(rope_a) + Vector(rope_b)) / 2), (0.25, d.length, 0.25),
     rot=tuple(math.degrees(v) for v in e), part="knuckle to the broken window")
SLAB = (-2.6, 7.6, 0.25)
tslot("PROP-05", SLAB, (3.0, 2.2, 0.35), part="slab of fallen ceiling")
tslot("PROP-05", (-0.8, 6.0, 0.35), (1.4, 0.6, 0.6), part="old tank, trapped air")
tslot("PROP-05", (2.4, -1.5, 0.3), (1.0, 0.45, 0.45), part="second tank under a desk")
tslot("PROP-05", (-1.2, 9.2, 0.1), (2.0, 0.12, 0.12), part="pipe")
tslot("PROP-02", (-2.6, 7.5, 0.0), (0.7, 0.7, 0.5), part="this morning's coil")
tslot("PROP-03", (-2.0, 8.2, 0.05), (0.5, 0.25, 0.1), part="the wire, where the slab lay")
tslot("PROP-06", (-3.0, -3.0, 0.4), (12.5, 10, 0.8), part="rusted desks in rows", alpha=0.15)
tslot("PROP-06", (-3.5, -2.5, FLOOR_H - 0.4), (0.6, 0.6, 0.8), part="chair stuck to the ceiling")
tslot("PROP-06", (5.0, -2.0, 1.7), (0.15, 12, 3.4), part="etched glass partitions")
tslot("PROP-06", (6.0, 4.9, 1.5), (0.8, 0.1, 0.6), part="ALL STAFF TO UPPER FLOORS")
tslot("PROP-06", (-8.2, -4.5, 0.85), (0.15, 0.15, 0.15), part="cup, coral through the handle")
tslot("PROP-06", (-6.4, 1.5, 0.78), (0.4, 0.3, 0.02), part="child's drawing under the desk pad")
tslot("FX-02", (-3.5, -3.0, 1.8), (4, 14, 3.4), part="bars of light from the windows", alpha=0.12)
tslot("FX-03", (-3.4, -1.0, 0.3), (2.5, 18, 0.4), part="silt streaks toward the far end", alpha=0.15)
tslot("FX-06", (-0.8, 6.0, 0.75), (0.6, 0.4, 0.2), part="silver pocket of air")
tslot("CRE-04", (-3.5, -4, 2.2), (2, 4, 1), part="fish in the bars of light")
tslot("SET-19", (HOLE[0], HOLE[1], -1.8), (HOLE[2], HOLE[3], 3.6), part="collapsed section, down to the floors below")
slot("CRE-04", (HX - 4, HY - 4, PALM_TOP + 1.5), (10, 6, 2), part="fish lifting off the coral")
tslot("CRE-04", (15, 15, -42), (8, 8, 6), part="fish hanging like dust (2.13)", when=("2.13",))
slot("PROP-49", (HX, HY - 2, PALM_TOP), (26, 22, 2), part="coral thick on the palm", alpha=0.15)
SKIFF = (THUMB_KNUCKLE[0] + 5.0, THUMB_KNUCKLE[1] - 7.0, 0.35)
slot("BOAT-01", SKIFF, (1.6, 5.0, 0.8), rot=(0, 0, 25), part="tied to the thumb")
slot("PROP-07", (SKIFF[0], SKIFF[1], 0.55), (0.6, 0.4, 0.3), part="bag under the bench")
KAVI_BOAT = (FINGERS["index"][0] + 4.5, FINGERS["index"][1] - 6.5, 0.3)
slot("BOAT-02", KAVI_BOAT, (1.4, 4.0, 0.7), rot=(0, 0, -10), part="tied to the next finger")
slot("CRE-06", (HX, HY - 10, 24), (30, 20, 8), part="gulls", when=("1.2",))

# ---------------------------------------------------------------------------- characters
char("neela", "1.1a", (HX + 8, HY + 3, -1.0), heading=45, pose="swim", tag="neela_past_the_hand")
char("neela", "1.1b", tw((-3.4, 5.6, 0.6)), heading=0, pose="swim", tag="neela_at_the_slab")
char("kavi", "1.1b", tw((WIN_X, -W2 - 0.9, 1.4)), heading=0, pose="swim", tag="kavi_at_the_window")
char("neela", "1.1c", (HX + 16, HY + 9, -6), heading=0, tag="neela_rising")
char("neela", "1.2", (SKIFF[0] - 1.1, SKIFF[1], -1.1), heading=90, tag="neela_off_the_skiff")
char("kavi", "1.2", (KAVI_BOAT[0] - 1.0, KAVI_BOAT[1], -1.2), heading=60, tag="kavi_off_his_boat")
char("neela", "2.13", tw((12, 12, -44)), heading=0, pose="swim", tag="neela_in_the_atrium")
char("varun", "2.13", tw((12, 11.4, -43.3)), heading=0, pose="swim", tag="varun_on_her_back")
path("current_1.1", [tw((WIN_X, -10, 0.4)), tw((-3.4, 0, 0.4)), tw((-3.0, 6.5, 0.4))], m="path2", r=0.05, step=0.8,
     when=("1.1b",))

# ---------------------------------------------------------------------------- cameras
plan("top", (HX + 8, HY + 6), 110, top=40, note="Plan: hand palm-up with the coral reef, fingers curling up from "
     "their knuckles on the south edge, the thumb by the wrist, the rope down to the leaning tower.")
plan("section", (HX + 10, HY + 4, -24), 110, side="south", depth=80, bg=(0.86, 0.86, 0.84),
     note="Cutaway from the south: the hand, the wrist diving into the basin, the tower leaning on it, the office 12 m "
          "down, the atrium below.", labels=False)
pc = plan("office", tuple(OFFICE[:2]), 26,
          note="The office floor from above, square to the tower's lean (ceiling removed): broken window in the "
               "south face, desks in rows, the current running north up the aisle to the slab, the coil and the tank, "
               "the collapsed section beside them; stairwell north-east.")
pc.location = tw((0, 0, 30))
pc.rotation_euler = (0, math.radians(LEAN), 0)
pc.data.clip_start = 30 - FLOOR_H + 0.2
shot("1.1a_high", (HX + 38, HY - 42, 46), (HX + 6, HY + 6, -3), 30, scene="1.1a",
     note="1.1: 'The camera hangs high and looks down into the sea: Neela, small, sliding head-first past the stone "
          "hand. Fish lift off the coral as she passes.'", char_labels=False, labels=False)
shot("1.1b_window", tw((WIN_X + 3.0, -W2 - 9.0, 3.2)), tw((WIN_X, -W2, 1.3)), 28, scene="1.1b", bg=SEA_SHALLOW,
     note="1.1: 'The line ends at a broken window on the tower's top floor.' Underwater, the rope going in; Kavi will "
          "hang here.", char_labels=False)
shot("1.1b_office", tw((WIN_X, -W2 + 0.8, 1.6)), tw((-3.0, 8.0, 0.6)), 22, scene="1.1b", bg=SEA_MID,
     note="1.1: 'Inside is an office two hundred years drowned. Rusted desks in rows. A chair stuck to the ceiling. Fish "
          "moving through bars of light from the windows.' Up the aisle, with the current.",
     hide_slots=("SET-18", "FX-02", "FX-03"))
shot("1.1b_slab", tw((0.2, 4.2, 1.7)), tw((-2.6, 7.4, 0.2)), 28, scene="1.1b", bg=SEA_MID,
     note="1.1: 'The coil... just visible under a slab of fallen ceiling. Near it, an old tank lies on its side with a "
          "silver pocket of trapped air wobbling inside its cracked top.'", hide_slots=("SET-18", "FX-02", "FX-03"),
     char_labels=False)
shot("1.1b_kavi", tw((-3.2, 6.4, 1.3)), tw((WIN_X, -W2, 1.5)), 30, scene="1.1b", bg=SEA_MID,
     note="1.1: 'A shadow at the broken window. Kavi, Mohan's son, seventeen, hangs in the water with his cheeks full.' "
          "Seen from the slab, down the aisle.", hide_slots=("SET-18", "FX-02", "FX-03"), labels=False, char_labels=False)
shot("1.1c_rise", (HX + 12, HY + 4, -15), (HX + 17, HY + 11, 0.0), 22, scene="1.1c", bg=SEA_SHALLOW,
     note="1.1: 'The camera follows from below as she rises toward the bright skin of the surface and breaks it.'",
     labels=False, char_labels=False)
shot("1.2_skiff", (HX + 44, HY - 50, 2.0), (HX + 14, HY - 6, 3), 30,
     note="1.2: 'The borrowed skiff is tied to one of the stone fingers... Tied to the next finger is Kavi's little "
          "rowboat, the one everyone calls the surprised boat.'")
shot("2.13_atrium", tw((6, 4, -54)), tw((17, 17, -30)), 18, scene="2.13", bg=SEA_MID,
     note="2.13 (optional): 'into floors nobody has seen in two hundred years: a drowned atrium, light falling through a "
          "broken skylight, fish hanging in it like dust.'", hide_slots=("SET-19",))

render_all()

"""The market's water steps and Revati's mooring (SET-15): Chapter 2's main stage.

Scenes 1.11 (Revati's boat), 1.14 (leaving Varun), 2.1 (festival morning), 2.2 (the race),
2.3 (the honoured guest), 2.4 (the Standing Tide), 2.5 (the Held Sea), 2.6 ("Get up.") and
2.17 (the celebration). Seen from the harbour in 1.3 and 1.21.

Layout: the water steps run down north-west from the market gate landing (the heel of the cupped
hand, just west of the wrist) into the sheltered water inside the middle king's left elbow. Revati's
boat lies bow-on to the foot of the steps, mast forward, net locker at the stern; Vasundhara noses
her hired boat in beside it (2.3), so kneeling in it she is level with Varun on the bottom step.
From the steps:
- west, across the gap between the hands and over the low Palm, the black ship's bow and its dais
  (the king's death, 2.4) and the Standing Tide ring round the Palm;
- south-east, over the market, the band platform on the index finger (the trumpet player);
- south, along the ledge, Mohan's slipway on the outside of the little finger;
- north-east, over the king's sunken forearm, the gap between the middle and first kings: where the
  drawdown pulls Revati's boat, where the Held Sea wall stands with the drowned tower in its near
  shoulder, and where Neela's house shows under the first king's elbow.
The race (2.2): dive from the bottom step, down under the gate landing and the wrist, west along
the old street (RACE_STREET, proposed east-west) under the plank bridge, up at the Palm's thumb.

Run: python3 Scripts/blender/scenes/loc_market_steps.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, KING_ARMS, SKY_DAY, SKY_GOLD, SKY_DUSK, SKY_NIGHT, SEA_SHALLOW, STEPS_HEADING,  # noqa: E402
                          STEPS_RISE, BLACK_SHIP_LEN, HELD_SEA_TOWER, arm, beam, begin, box, char, crowd, cyl,
                          held_sea_wall, hulls, king_body, market_hand, neela_house_massing, palm, path, plan,
                          plank_bridge, polar, race_street, render_all, ships, shot, slot, sphere, standing_tide_ring,
                          third_king_hand, water, seabed)

begin("market_steps", "Market water steps and Revati's mooring (SET-15)", sky=SKY_DAY, sun=(150, 45))
rnd = random.Random(15)
MC = J.MARKET_CENTER
FZ = J.MARKET_FLOOR_Z

# ---------------------------------------------------------------------------- context
water(MC, 6000)
seabed((MC[0], MC[1] + 200), (3400, 3400))
for name, (cx, cy) in J.KINGS.items():
    king_body(name, cx, cy, seed=len(name))
for k, chain in KING_ARMS.items():
    for side in ("left", "right"):
        arm(f"{k}_{side}", chain[side])
third_king_hand()
palm()
SH = ships()
hulls()
neela_house_massing()
mh = market_hand(stalls=True, keep_clear=[(MC[0] + 18, MC[1] - 12, 6)])
BA, BB = plank_bridge(mh["gate"])
race_street()
for name, (a, b) in (("rope_bridge_west", ((-135, 25, J.SHOULDER_Z + 14), (-40, 0, J.SHOULDER_Z + 14))),
                     ("rope_bridge_east", ((40, 0, J.SHOULDER_Z + 14), (125, 30, J.SHOULDER_Z + 14)))):
    beam(name, a, b, 1.0, 0.3, M("rope"))
SLIP = mh["slipway"]
box("slipway_ramp", (SLIP[0] - 2.5, SLIP[1], 0.7), (8, 5, 0.4), M("stone"), C["massing"], rot=(0, -10, 0))
box("dhruv_boat_massing", (mh["dhruv"][0], mh["dhruv"][1], 0.9), (5, 16, 1.8), M("hull"), C["massing"], rot=(0, 0, 20))

U = (math.cos(math.radians(STEPS_HEADING)), math.sin(math.radians(STEPS_HEADING)))   # down the steps
V = (-U[1], U[0])                                                                    # across them
TOPS = mh["steps_top"]
FOOT = mh["steps_foot"]


def step(i, across=0.0):
    """A point on water step i (0 = top) of 10, 'across' metres to the side."""
    d = 0.55 * i + 0.3
    return (TOPS[0] + U[0] * d + V[0] * across, TOPS[1] + U[1] * d + V[1] * across, FZ - (i + 1) * STEPS_RISE / 10)


def boat_pt(c, heading, lx, ly, lz):
    """A point in a boat's frame: x to starboard, y to the bow, heading = compass bearing of the bow."""
    h = math.radians(heading)
    fx, fy = math.sin(h), math.cos(h)
    return (c[0] + ly * fx + lx * fy, c[1] + ly * fy - lx * fx, lz)


# Revati's boat: bow-on to the foot of the steps, stern out into the pool
RH = 90 - STEPS_HEADING + 180                   # compass bearing of her bow: back up the steps (south-east)
DOWN = (RH + 180) % 360                         # compass bearing down the steps, out to the water
RV = (FOOT[0] + U[0] * 6.0 + V[0] * 1.6, FOOT[1] + U[1] * 6.0 + V[1] * 1.6, 0.2)
MOORED = ("1.3", "1.11", "1.14", "1.21", "2.1", "2.2", "2.3", "2.4", "2.4b", "2.6", "2.17")


def revati_boat(c, h, when):
    for o in (box("revati_hull", c, (3.6, 11, 1.6), M("hull"), C["massing"], rot=(0, 0, -h)),
              box("revati_roof", boat_pt(c, h, 0, -0.5, 1.9), (2.6, 3.2, 0.2), M("wood"), C["massing"], rot=(0, 0, -h)),
              box("revati_net_locker", boat_pt(c, h, 0, -4.6, 1.35), (1.6, 1.2, 0.7), M("wood_dark"), C["massing"],
                  rot=(0, 0, -h)),
              cyl("revati_mast", boat_pt(c, h, 0, 2.8, 5.0), 0.15, 8.0, M("wood_dark"), C["massing"], verts=8)):
        o["when"] = ",".join(when)


revati_boat(RV, RH, MOORED)
MAST = boat_pt(RV, RH, 0, 2.8, 5.0)

# ---------------------------------------------------------------------------- the effects of Chapter 2
RING = standing_tide_ring(when=("2.4", "2.4b"))
held_sea_wall(when=("2.5", "2.5b"))

# ---------------------------------------------------------------------------- slots
slot("SET-15", (FOOT[0] + U[0] * -2.5, FOOT[1] + U[1] * -2.5, 1.3), (6.0, 7.0, 3.6), rot=(0, 0, STEPS_HEADING - 90),
     part="the water steps down to Revati's boat", alpha=0.12)
slot("BOAT-03", (RV[0], RV[1], 1.8), (3.8, 11.2, 4.6), rot=(0, 0, -RH), part="nets, roof, net locker at the stern",
     alpha=0.14, when=MOORED)
slot("BOAT-03", MAST, (0.5, 0.5, 8.0), part="mast, cracked mast step", when=MOORED)
slot("PROP-33", boat_pt(RV, RH, 0.3, 2.8, 3.0), (0.15, 0.15, 3.0), part="the memorial rope on the mast")
slot("PROP-32", boat_pt(RV, RH, 0.4, 0.8, 1.2), (2.4, 2.6, 0.6), part="heaped nets, needle and shuttle")
slot("PROP-34", boat_pt(RV, RH, -0.6, -4.3, 1.8), (0.12, 0.12, 0.06), part="the station's medicine tin",
     when=("1.11", "2.1"))
slot("PROP-27", boat_pt(RV, RH, 0.9, -2.0, 1.3), (0.4, 0.4, 0.2), part="Revati's fried bread", when=("1.11", "2.1", "2.17"))
VB = (step(9, -2.2)[0] + U[0] * 2.6, step(9, -2.2)[1] + U[1] * 2.6, 0.25)
slot("BOAT-12", VB, (1.4, 4.0, 0.7), rot=(0, 0, -RH), part="nosed in beside Revati's", when=("2.3",))
slot("PROP-44", boat_pt(VB, RH, 0, 1.5, 1.1), (0.04, 0.04, 0.04), part="a sweet in white-and-gold paper",
     when=("2.3",))
TENDER = (FOOT[0] - 32, FOOT[1] + 18, 0.8)
slot("BOAT-10", TENDER, (3.0, 10, 2.0), rot=(0, 0, 60), part="standing off at a polite distance", when=("2.3",))
slot("BOAT-10", (FOOT[0] - 4.0, FOOT[1] - 5.0, 0.8), (3.0, 10, 2.0), rot=(0, 0, 45), part="in to the steps for her",
     when=("2.6",))
KAVI_BOAT = (step(9, 3.4)[0] + U[0] * 2.2, step(9, 3.4)[1] + U[1] * 2.2, 0.3)
slot("BOAT-02", KAVI_BOAT, (1.4, 4.0, 0.7), rot=(0, 0, -RH), part="lantern on the bow", when=("2.2", "2.6", "2.17"))
GOPAL = (FOOT[0] + 6.5, FOOT[1] + 4.0, 0.6)
slot("BOAT-06", GOPAL, (3.0, 9.0, 3.0), rot=(0, 0, 45), part="below the steps")
slot("CRE-05", (GOPAL[0] - 0.4, GOPAL[1] + 0.4, 2.6), (0.3, 0.3, 0.2), part="crab clamped in his hair", when=("2.6",))
slot("PROP-25", (GOPAL[0] + 0.5, GOPAL[1] - 0.5, 1.5), (1.6, 2.4, 0.9), rot=(0, 0, 45), part="betting slate, sprats",
     when=("2.1", "2.2", "2.17"))
BAND = polar(MC, -35, 25.0, FZ + 7.5)
slot("PROP-30", (BAND[0], BAND[1], BAND[2] + 0.8), (4, 3, 1.4), part="the band, the trumpet player's full cheeks",
     when=("2.4", "2.4b", "2.17"))
LANTERN = (FOOT[0] - 9.0, FOOT[1] + 3.0, 9.0)
slot("FX-16", LANTERN, (0.5, 0.3, 0.3), part="one lantern hanging in the stillness", when=("2.4", "2.4b", "2.5"))
slot("FX-16", (-20, -80, 40), (160, 120, 50), part="hundreds of lanterns rising over the harbour", alpha=0.03, when=("2.4",))
slot("PROP-29", step(9, -0.5)[:2] + (2.2,), (0.4, 0.25, 0.25), part="Varun's lopsided lantern, rising sideways",
     when=("2.4",))
x0, x1, y0, y1 = RING
slot("FX-22", ((x0 + x1) / 2, (y0 + y1) / 2, 5), (x1 - x0, y1 - y0, 10), part="ring of standing water round the Palm",
     alpha=0.05, when=("2.4", "2.4b"))
slot("FX-23", ((x0 + x1) / 2 + 40, (y0 + y1) / 2 + 20, 20), (200, 150, 40), part="three seconds of stillness",
     alpha=0.04, when=("2.4b",))
slot("FX-25", (J.BLACK_SHIP[0], J.BLACK_SHIP[1], -0.5), (110, 110, 1.5), part="drawdown opens round the black ship",
     alpha=0.08, when=("2.5",))
slot("FX-24", (step(5)[0], step(5)[1], 1.0), (3.0, 3.0, 2.0), part="the sea climbs the steps round her", when=("2.5", "2.5b"))
slot("FX-26", (HELD_SEA_TOWER[0], HELD_SEA_TOWER[1], 300), (300, 300, 600),
     part="the Held Sea wall's thin near shoulder", alpha=0.05, when=("2.5", "2.5b"))
slot("SET-21", (HELD_SEA_TOWER[0], HELD_SEA_TOWER[1], 41), (36, 36, 110), part="the tower inside the wall's shoulder")
slot("SET-41", (82, 15, J.SHOULDER_Z + 12), (100, 40, 8), part="bunting of paper fish between the shoulders", alpha=0.08,
     when=("2.1", "2.2", "2.3", "2.4"))
slot("SET-41", (J.BLACK_SHIP[0], SH["black_bow"][1] - 4, 6.2), (6.2, 5.2, 1.8), part="the dais on the black ship's bow",
     when=("2.3", "2.4", "2.4b", "2.5"))
slot("SET-42", (0, -110, 1), (120, 80, 3), part="boats jumbled, bunting torn, lanterns on the water", alpha=0.05,
     when=("2.6",))
slot("SET-44", (FOOT[0] - 16, FOOT[1] + 8, 1.2), (24, 14, 2.4), part="boats rafted together, cooking fires", when=("2.17",))
slot("FX-17", (FOOT[0] - 16, FOOT[1] + 8, 3.0), (6, 4, 3), part="cooking fires on the rafted boats", when=("2.17",))
slot("SET-44", (SLIP[0], SLIP[1], 3.5), (1.0, 1.0, 1.0), part="Mohan's slipway lamp, lit", when=("2.17",))
slot("FX-15", (step(9, -1.8)[0] + U[0] * 0.7, step(9, -1.8)[1] + U[1] * 0.7, 0.0), (0.8, 0.8, 0.3),
     part="the sea holds her hand", when=("2.17",))
slot("PROP-09", (step(9, 0.0)[0], step(9, 0.0)[1], -0.0 + 0.5), (0.03, 0.3, 0.03), part="the straw in her lap", when=("2.17",))
slot("PROP-19", (step(3, 2.0)[0], step(3, 2.0)[1], step(3)[2] + 0.6), (0.25, 0.08, 0.1), part="Bhairav still carving",
     when=("2.17",))
slot("CRE-06", (-10, -60, 30), (80, 60, 15), part="gulls frozen in the air", alpha=0.05, when=("2.4b",))

# ---------------------------------------------------------------------------- characters
# 1.11 and 1.14 on Revati's boat
char("revati", "1.11", boat_pt(RV, RH, -0.6, -3.0, 0.9), heading=RH, pose="sit")
char("tara", "1.11", boat_pt(RV, RH, -0.2, -2.0, 0.9), heading=RH + 160, pose="sit")
char("varun", "1.11", boat_pt(RV, RH, 0.8, -1.6, 0.9), heading=RH - 90, pose="sit")
char("neela", "1.11", boat_pt(RV, RH, 0.9, 0.8, 0.9), heading=RH - 120, pose="sit")
char("varun", "1.14", boat_pt(RV, RH, 0, -4.6, 1.7), heading=RH + 180, pose="sit", tag="varun_on_the_net_locker")
char("revati", "1.14", boat_pt(RV, RH, -0.6, -2.4, 0.9), heading=RH, pose="sit")
char("neela", "1.14", step(4, 0.5), heading=RH, tag="neela_climbing_the_steps")
# 2.2 the race
for i in range(6):
    char("kid" if i else "diver", "2.2", step(9, -2.2 + i * 0.9), heading=DOWN, pose="crouch",
         tag=f"racer{i}")
char("kavi", "2.2", boat_pt(KAVI_BOAT, RH, 0, 0, 0.5), heading=RH + 180, tag="kavi_waving")
char("neela", "2.2", boat_pt(RV, RH, -0.5, -0.5, 2.0), heading=270, pose="sit", tag="neela_on_the_roof")
char("varun", "2.2", boat_pt(RV, RH, 0.5, -0.5, 2.0), heading=270, pose="sit", tag="varun_on_the_roof")
char("gopal", "2.2", boat_pt(GOPAL, 45, 0, 0, 1.2), heading=270)
char("old_man", "2.2", (J.PALM_THUMB[0] - 2, J.PALM_THUMB[1] - 2, J.PALM_TOP_Z), heading=60, tag="old_man_judging")
# 2.3 the honoured guest
char("vasundhara", "2.3", boat_pt(VB, RH, 0, 0.9, 0.3), heading=RH, pose="kneel", tag="vasundhara_kneeling_in_her_boat")
char("varun", "2.3", step(9, -1.4), heading=RH + 180, tag="varun_on_the_bottom_step")
char("tara", "2.3", boat_pt(RV, RH, -0.4, 0.5, 0.9), heading=RH + 200, tag="tara_behind_revati")
char("revati", "2.3", boat_pt(RV, RH, 0.2, 1.4, 0.9), heading=RH + 200)
char("neela", "2.3", step(6, 0.4), heading=RH + 180)
char("ratnakar", "2.3", (J.BLACK_SHIP[0], SH["black_bow"][1] - 4, 7.0), heading=80, tag="the_king_on_the_dais")
char("bhairav", "2.3", (J.BLACK_SHIP[0] - 1.2, SH["black_bow"][1] - 5.5, 7.0), heading=80)
# 2.4 the Standing Tide, and 2.4b the stillness
for sc in ("2.4", "2.4b"):
    char("neela", sc, step(5, 0.4), heading=250)
    char("vasundhara", sc, step(5, -1.0), heading=250)
    char("varun", sc, boat_pt(RV, RH, 0.4, -0.5, 2.0), heading=250, tag="varun_with_his_lantern")
    char("tara", sc, boat_pt(RV, RH, -0.5, -0.8, 2.0), heading=250)
    char("revati", sc, boat_pt(RV, RH, -0.9, -1.4, 0.9), heading=250, tag="revati_holding_taras_coat")
    char("ratnakar", sc, (J.BLACK_SHIP[0], SH["black_bow"][1] - 4, 7.0), heading=80, tag="the_king_fist_raised")
    char("bhairav", sc, (J.BLACK_SHIP[0] - 1.2, SH["black_bow"][1] - 5.5, 7.0), heading=80)
    char("trumpet", sc, (BAND[0], BAND[1], BAND[2] + 0.2), heading=300)
crowd("2.4", (mh["gate"][0], mh["gate"][1]), 10, (6, 5), FZ, seed=24, heading=250)
# 2.5 the Held Sea
char("neela", "2.5", step(6, -0.8), heading=40, tag="neela_open_hand")
char("vasundhara", "2.5", step(0, 1.6), heading=RH, tag="vasundhara_lantern_girl_on_her_hip")
char("lantern_girl", "2.5", (step(0, 1.2)[0], step(0, 1.2)[1], step(0)[2] + 0.9), heading=RH)
DRIFT = (FOOT[0] + 26, FOOT[1] + 28, 0.3)
char("varun", "2.5", (DRIFT[0], DRIFT[1], 1.2), heading=225, tag="varun_looking_back")
char("revati", "2.5", (DRIFT[0] + 1.0, DRIFT[1] + 1.2, 1.0), heading=225, pose="sit")
char("tara", "2.5", (DRIFT[0] + 0.4, DRIFT[1] + 1.8, 1.0), heading=225, pose="sit")
slot("BOAT-03", (DRIFT[0], DRIFT[1], 1.0), (3.8, 11.2, 2.4), rot=(0, 0, -40), part="sliding out on the drawdown",
     when=("2.5",), alpha=0.14)
revati_boat((DRIFT[0], DRIFT[1], 0.2), 40, ("2.5",))
for i in range(24):  # the drawdown: a circle opening round the black ship
    a = i * math.tau / 24
    sphere("path_drawdown_ring", (J.BLACK_SHIP[0] + 48 * math.cos(a), J.BLACK_SHIP[1] + 48 * math.sin(a), 0.5),
           (2.5, 2.5, 2.5), M("path2"), C["paths"])["when"] = "2.5"
path("revati_drift_2.5", [RV, (FOOT[0] + 10, FOOT[1] + 12, 0.3), DRIFT, (88, -15, 0.3), (100, 40, 0.3)], r=0.4, step=4,
     when=("2.5",))
# 2.6 "Get up."
char("dhruv", "2.6", step(7, -1.6), heading=RH, pose="kneel", tag="dhruv_first_down")
char("neela", "2.6", step(5, 0.6), heading=RH + 180)
char("varun", "2.6", step(5, 1.2), heading=RH + 160)
char("revati", "2.6", boat_pt(RV, RH, 0, -4.6, 1.7), heading=RH + 90, pose="sit", tag="revati_on_her_net_locker")
char("kavi", "2.6", boat_pt(KAVI_BOAT, RH, 0, 0.5, 0.5), heading=RH)
char("gopal", "2.6", boat_pt(GOPAL, 45, 0, 0, 1.2), heading=250, tag="gopal_crab_in_his_hair")
char("vasundhara", "2.6", step(9, -2.4), heading=225, tag="vasundhara_into_the_tender")
crowd("2.6", (step(6)[0], step(6)[1]), 9, (4, 4), step(6)[2], seed=26, pose="kneel", heading=RH + 180)
char("mohan", "2.6", (SLIP[0] - 1.0, SLIP[1], 1.6), heading=10)
# 2.17 the celebration
char("neela", "2.17", step(9, -1.8), heading=RH + 180, pose="sit", tag="neela_feet_in_the_water")
char("varun", "2.17", (step(9, -1.8)[0] - V[0] * 0.5, step(9, -1.8)[1] - V[1] * 0.5, step(9)[2] + 0.3), heading=RH + 180,
     pose="lie", tag="varun_asleep_in_her_lap")
char("revati", "2.17", boat_pt(RV, RH, 0, 1.0, 0.9), heading=RH + 180, pose="sit")
char("bhairav", "2.17", step(3, 2.0), heading=RH + 200, pose="sit", tag="bhairav_carving")
char("dhruv", "2.17", step(6, -2.0), heading=RH + 200, tag="dhruv_raising_a_cup")
char("gopal", "2.17", boat_pt(GOPAL, 45, 0, 0, 1.2), heading=250)
char("kavi", "2.17", boat_pt(KAVI_BOAT, RH, 0, 0.5, 0.5), heading=RH)
char("mohan", "2.17", (SLIP[0] - 1.0, SLIP[1], 1.6), heading=10)
for i in range(4):
    char("kid", "2.17", step(2, -1.5 + i * 1.0), heading=RH + 180, tag=f"kid{i}_playing_the_held_sea")
RACE = [FOOT, (30, -74, -8), (J.MARKET_WRIST[0], J.MARKET_WRIST[1], -10), (34, -96, -12.5), (14, J.RACE_STREET[1], -12.5),
        (-36, J.RACE_STREET[1], -12.5), (J.PALM_THUMB[0], J.PALM_THUMB[1], 0)]
path("race_2.2", RACE, r=0.35, step=3, when=("2.2",))
for i, x in enumerate((6, 0, -5)):  # racers along the street, underwater
    char("kid", "2.2", (x, J.RACE_STREET[1] + (i - 1) * 1.5, -12.0 + i * 0.4), heading=270, pose="swim", tag=f"racer_swim{i}")
path("vasundhara_2.3", [(J.WHITE_SHIP[0] + 9, J.WHITE_SHIP[1] + 34, 0.3), (-70, -60, 0.3), (-20, -62, 0.3),
                        (VB[0], VB[1], 0.3)], r=0.35, step=4, when=("2.3",))

# ---------------------------------------------------------------------------- cameras
plan("top", (FOOT[0] - 20, FOOT[1] - 6), 110, top=10, note="Plan: the water steps, Revati's boat bow-on at their "
     "foot, Vasundhara's boat beside it, Gopal's and Kavi's boats; the plank bridge, the gap between the hands, the race "
     "route along the street to the Palm's thumb; the ledge south to the slipway.")
plan("held_sea", (300, 200), 3600, top=2000, labels=False,
     note="Plan of the Held Sea wall round the town, its thin near shoulder in the north-east with the tower inside, "
          "and the sightline from the steps between the middle and first kings.")
shot("1.11_nets", (step(2, -1.5)[0], step(2, -1.5)[1], step(2)[2] + 1.6), boat_pt(RV, RH, 0, -1.5, 1.0), 26,
     note="1.11: 'Revati's boat is moored at the bottom of the market's water steps: a broad old working boat with a "
          "mast, nets heaped everywhere, and a net locker at the stern. From the mast hangs the Salt Strike memorial.'",
     char_labels=False, hide_slots=("SET-15",))
shot("1.14_locker", boat_pt(RV, RH, 2.6, -8.5, 1.6), boat_pt(RV, RH, 0, -3.0, 2.0), 30,
     note="1.14: 'The camera stays behind for a moment. Varun, on the net locker, turns to watch her go. Then he looks "
          "down at the water.' Neela climbing the steps beyond him.", labels=False)
shot("2.2_race_start", (FOOT[0] + U[0] * 14 + V[0] * 4, FOOT[1] + U[1] * 14 + V[1] * 4, 1.6), step(8), 30,
     note="2.2: 'Racers crouch along the bottom of the market's water steps. Kavi, with the surprised boat tied up behind "
          "him, stands and waves both arms at Neela.' Neela and Varun watch from Revati's roof.", char_labels=False)
shot("2.2_underwater", (11, J.RACE_STREET[1] - 3, -10.5), (-30, J.RACE_STREET[1], -12.5), 26, bg=SEA_SHALLOW,
     note="2.2: 'Underwater, a stream of young divers along the drowned street, bubbles, fins with eyes painted on "
          "them.' West along the street under the plank bridge toward the Palm's thumb.", labels=False)
shot("2.3_rowing_in", (step(4, 1.0)[0], step(4, 1.0)[1], step(4)[2] + 1.7), (-60, -64, 1.0), 32,
     note="2.3: 'Now she rows herself across the harbour from the white ship in a small hired boat, alone at the oars. A "
          "Mahanagar tender follows at a polite distance.'", char_labels=False, hide_slots=("SET-15",))
shot("2.3_kneel", (step(9, -0.4)[0], step(9, -0.4)[1], step(9)[2] + 1.0), boat_pt(VB, RH, 0, 0.9, 1.1), 35,
     note="2.3: 'When she kneels in the boat, the camera kneels too, at Varun's height. Keep the knot to a passing "
          "shot.'", labels=False, char_labels=False, hide_slots=("SET-15",))
shot("2.4_both_sides", (step(1, -0.2)[0], step(1, -0.2)[1], step(1)[2] + 2.6), (-30, -84, 1.5),
     24, note="2.4: 'keep both sides of the festival in frame: Neela on the steps, Varun on Revati's boat just below her "
              "with his sideways lantern. The king's death is small and far away': his silhouette at the bow.",
     big_slots=False, char_labels=False, hide_slots=("SET-15",))
shot("2.4b_stillness", (BAND[0] - 9.0, BAND[1] + 9.0, BAND[2] + 2.2), (BAND[0], BAND[1], BAND[2] + 1.6), 35,
     scene="2.4b", note="2.4: 'The stillness holds on two things: one lantern in the air, and the trumpet player's full "
                        "cheeks.' (The hanging lantern is over the water off the steps; this is the trumpet.)",
     char_labels=False)
shot("2.5_drawdown", (5, -40, 34), (J.BLACK_SHIP[0], J.BLACK_SHIP[1], 0), 28,
     note="2.5: 'The drawdown must read as a circle opening round the black ship before it spreads.'",
     char_labels=False, labels=False)
shot("2.5_wall", (step(7, 1.4)[0], step(7, 1.4)[1], step(7)[2] + 1.7), (150, 90, 105), 16,
     note="2.5: 'Set the wall by how tall it looks from the steps: it fills the sky behind the stone kings, and the "
          "kings and Varun's boat stay in the shot. One sightline throughout: the northern tower in the wall's near "
          "shoulder.'", char_labels=False, labels=False, hide_slots=("SET-15",))
shot("2.5b_open_hand", (step(6, 0.5)[0], step(6, 0.5)[1], step(6)[2] + 1.85), (70, -25, 22), 24,
     scene="2.5", note="2.5: 'Neela looks at her hand.' 'The open hand, blue light on it.' Over her shoulder: her hand, "
                       "the wall and the town painted blue.", labels=False, char_labels=False, hide_slots=("SET-15",))
shot("2.6_get_up", (step(3, 1.8)[0], step(3, 1.8)[1], step(3)[2] + 1.7), step(8, -1.2), 26,
     note="2.6: 'On the steps, Dhruv kneels. First down again. Others follow: a ripple of people going down on the steps "
          "and in the boats.' 'Get up. Dhruv. Get up.'", char_labels=False, hide_slots=("SET-15",))
shot("2.17_wide", (FOOT[0] - 40, FOOT[1] - 30, 9), (FOOT[0] + 10, FOOT[1] + 15, 12), 26, bg=SKY_NIGHT,
     note="2.17: 'The festival lanterns are lit on the kings' shoulders after all. Boats rafted together, cooking fires on "
          "their decks. The band is playing again, up the finger. Mohan's slipway lamp is lit.'", char_labels=False)
shot("2.17_last_face", (step(9, -1.8)[0] + U[0] * 1.4 - V[0] * 0.5, step(9, -1.8)[1] + U[1] * 1.4 - V[1] * 0.5, 0.95),
     (step(9, -1.8)[0], step(9, -1.8)[1], step(9)[2] + 0.85), 50, bg=SKY_NIGHT,
     note="2.17: 'At the end, close on her face, lit by lanterns and fire. Then the fade.' Feet in the water, Varun "
          "asleep in her lap. No ship, no spire, no horizon.", labels=False, char_labels=False, hide_slots=("SET-15",))

render_all()

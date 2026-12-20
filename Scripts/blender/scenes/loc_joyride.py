"""The harbour on the sea: Chapter 2's joy ride, and the harbour wides (SET-05, SET-20, SET-09).

Scenes 2.13 (the joy ride: the race under the drowned street and into the avenue, the open harbour,
the run round the three kings, the leap from the third king's fingers), 2.4 (the Standing Tide seen
from the harbour) and 1.3 (the town opening up as the channel ends, from the high camera).

Layout of the ride (all at the scale model's numbers):
- the race: from the market's water steps, under the wrist, west along the old street (RACE_STREET,
  proposed east-west), down through a broken roadway into the avenue beneath it, through the silver
  fish, up at the Palm's thumb, where Kavi rows in and Bhairav waits in the launch;
- the open harbour south of the hands: Tara's kids' boat, the old fisherman rowing against the
  current, the three divers off the market steps;
- the run round the kings: east past the first king's elbow and Neela's house, back west under the
  cupped market hand (the market leaning out over its rim), round the third king;
- the fingers: the sea climbs the third king's raised right arm and fountains up through its spread
  fingers (about 140 m up), throwing them into the air above the whole town (about 175 m).

Run: python3 Scripts/blender/scenes/loc_joyride.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, KING_ARMS, SKY_DAY, SEA_SHALLOW, HARBOUR_HULLS, HULL_SIZE, THIRD_KING_WRIST,  # noqa: E402
                          FIRST_KING_ELBOW, AVENUE_Z, RACE_STREET_X, arm, beam, begin, box, char, crowd, cyl, hulls,
                          king_body, market_hand, neela_house_massing, palm, path, plan, plank_bridge, polar,
                          race_street, render_all, ships, shot, slot, sphere, standing_tide_ring, third_king_hand,
                          water, seabed)

begin("joyride", "The harbour on the sea: the joy ride (SET-05, SET-20, SET-09)", sky=SKY_DAY, sun=(120, 50))
rnd = random.Random(13)
MC = J.MARKET_CENTER
RY = J.RACE_STREET[1]

# ---------------------------------------------------------------------------- the town
water((0, 0), 8000)
seabed((0, 300), (4000, 4000))
for name, (cx, cy) in J.KINGS.items():
    king_body(name, cx, cy, seed=len(name))
for k, chain in KING_ARMS.items():
    for side in ("left", "right"):
        arm(f"{k}_{side}", chain[side])
TIPS = third_king_hand()
palm()
SH = ships()
hulls()
neela_house_massing()
mh = market_hand(stalls=True)
plank_bridge(mh["gate"])
rs = race_street(avenue=True)
for name, (a, b) in (("rope_bridge_west", ((-135, 25, J.SHOULDER_Z + 14), (-40, 0, J.SHOULDER_Z + 14))),
                     ("rope_bridge_east", ((40, 0, J.SHOULDER_Z + 14), (125, 30, J.SHOULDER_Z + 14)))):
    beam(name, a, b, 1.0, 0.3, M("rope"))
for i in range(30):  # drowned blocks round the town, roofs a breath down
    x, y = rnd.uniform(-500, 500), rnd.uniform(-450, 350)
    if any(math.dist((x, y), k) < 75 for k in J.KINGS.values()) or (-130 < x < 110 and -190 < y < -60):
        continue
    top = rnd.uniform(-11, -4)
    box("drowned_block", (x, y, (J.CITY_Z + top) / 2), (rnd.uniform(14, 36), rnd.uniform(14, 36), top - J.CITY_Z),
        M("city"), C["massing"])
for i in range(10):  # the drowned towers to the north, like broken teeth
    x, y = rnd.uniform(-900, 900), rnd.uniform(950, 1900)
    h = rnd.uniform(30, 110)
    box("north_tower", (x, y, (J.CITY_Z + h) / 2), (rnd.uniform(25, 40), rnd.uniform(25, 40), h - J.CITY_Z), M("tower"),
        C["massing"], rot=(rnd.uniform(-5, 5), 0, rnd.uniform(0, 30)))
for i in range(26):  # the town out on the water
    x, y = rnd.uniform(-160, 220), rnd.uniform(-230, -130)
    box("town_boat", (x, y, 0.3), (1.8, rnd.uniform(4, 8), 0.9), M("wood"), C["massing"], rot=(0, 0, rnd.uniform(0, 180)))
# the avenue's broken roadway, bus and lamp posts
BREAK = (2.0, RY)
box("broken_roadway_edge", (BREAK[0] + 7, RY, J.CITY_Z - 1.5), (3, 12, 3), M("stone_wet"), C["massing"], rot=(0, 25, 0))
BUS = (-14.0, RY - 3.0, AVENUE_Z + 1.3)
box("bus_on_its_side", BUS, (11.0, 2.6, 2.5), M("weed"), C["massing"])
for i, x in enumerate((-30, -22, -6, 6)):
    beam("lamp_post", (x, RY + 6.5, AVENUE_Z), (x + 1.5, RY + 5.5, AVENUE_Z + 6.0), 0.2, 0.2, M("dark"))
RING = standing_tide_ring(when=("2.4",))

# ---------------------------------------------------------------------------- the ride (paths)
FOOT = mh["steps_foot"]
THUMB = (J.PALM_THUMB[0] + 4, J.PALM_THUMB[1] - 2, 0.3)
race = [FOOT, (30, -74, -8), (J.MARKET_WRIST[0], J.MARKET_WRIST[1], -10), (30, -96, -12.5), (BREAK[0] + 8, RY, -12.5),
        (BREAK[0], RY, AVENUE_Z + 2), (-32, RY, AVENUE_Z + 2), THUMB]
path("race_2.13", race, r=0.18, step=3, when=("2.13a", "2.13b"))
run = [THUMB, (0, -170, 0.5), (120, -140, 0.5), (215, -60, 0.5), (258, -12, 0.5), (215, -40, 0.5), (110, -150, 0.5),
       (45, -158, 0.5), (-60, -175, 0.5), (-150, -160, 0.5), (-235, -40, 0.5), (-232, 22, 30), (-232, 18, 62),
       THIRD_KING_WRIST, (-226, 10, 140), (-226, 2, 175)]
path("run_round_the_kings_2.13", run, r=0.4, step=12, when=("2.13c", "2.13d", "2.13e", "2.13f", "2.13g"))
APEX = run[-1]
LAND = (-205, -45, 0)
path("the_fall_2.13", [APEX, (-218, -20, 120), (-210, -35, 40), LAND], r=0.8, step=12, when=("2.13g",))

# ---------------------------------------------------------------------------- slots
slot("SET-05", (THIRD_KING_WRIST[0], THIRD_KING_WRIST[1], THIRD_KING_WRIST[2] + 12), (44, 22, 46),
     part="raised hand, fingers spread, about 140 m up")
slot("SET-02", (0, 20, 0), (520, 120, 220), part="the three kings, chests in the sea", alpha=0.03)
slot("SET-04", (-5, -112, 6), (160, 90, 30), part="the Palm and the market hand, the gap between", alpha=0.04)
slot("SET-09", (20, -150, 0.5), (420, 220, 1.0), part="the working water between the kings and the hulls", alpha=0.03)
for i, (x, y, r) in enumerate(HARBOUR_HULLS):
    slot("SET-07", (x, y, 0), (HULL_SIZE[0] + 1, HULL_SIZE[1] + 1, HULL_SIZE[2] + 1), rot=(0, 0, r), part="hull harbour",
         label=(i == 1))
for name, (cx, cy) in J.KINGS.items():
    slot("SET-06", (cx, cy - 2, J.SHOULDER_Z + 62), (34, 34, 12), part="houses lashed to the crown", label=(name == "king2_middle"))
slot("SET-21", (0, 1420, 30), (1800, 950, 120), part="the drowned towers to the north", alpha=0.03)
slot("SET-20", ((RACE_STREET_X[0] + RACE_STREET_X[1]) / 2, RY, J.CITY_Z), (abs(RACE_STREET_X[0] - RACE_STREET_X[1]), 12, 1.0),
     part="the old drowned street between the hands")
slot("SET-20", (BREAK[0] + 4, RY, J.CITY_Z - 5), (10, 12, 10), part="the broken roadway")
slot("SET-20", (-10, RY, (AVENUE_Z + J.CITY_Z) / 2), (60, 28, J.CITY_Z - AVENUE_Z), part="the avenue: shopfronts, lamp posts",
     alpha=0.12)
slot("SET-20", BUS, (11.2, 2.8, 2.7), part="a bus on its side, furred with weed")
slot("CRE-04", (-18, RY + 1, AVENUE_Z + 4), (8, 6, 5), part="thousands of silver fish", when=("2.13a",))
slot("BOAT-02", (THUMB[0] + 14, THUMB[1] - 1, 0.3), (1.4, 4.0, 0.7), rot=(0, 0, 80), part="lantern on the bow; Kavi rowing in",
     when=("2.13b",))
slot("FX-36", (THUMB[0] + 15, THUMB[1] - 1, 2.4), (0.8, 0.8, 1.0), part="the curl of water on Kavi's head", when=("2.13b",))
slot("BOAT-13", (THUMB[0] + 6, THUMB[1] - 9, 0.6), (2.8, 9.5, 1.6), rot=(0, 0, 70), part="Bhairav judges from the launch",
     when=("2.13b",))
KIDS = (20, -175, 0.4)
slot("BOAT-18", KIDS, (2.2, 6.0, 0.9), rot=(0, 0, 30), part="the kids' boat, Tara at the bow", when=("2.13c",))
OLD = (-40, -215, 0.3)
slot("BOAT-18", OLD, (1.4, 4.2, 0.7), rot=(0, 0, 10), part="the old fisherman, rowing against the current", when=("2.13c",))
slot("FX-35", (75, -135, 0.5), (30, 4, 1.0), rot=(0, 0, -10), part="the current that tows three whooping divers",
     when=("2.13c",))
slot("FX-33", (130, -190, 2), (6, 10, 4), part="a boat lifted on a mound of water", when=("2.13c",))
slot("FX-32", (85, -160, 1.5), (5, 8, 3), part="a ramp of water to jump", when=("2.13c",))
slot("BOAT-06", (-95, -190, 0.6), (3.0, 9.0, 3.0), rot=(0, 0, 60), part="Gopal's boat", when=("2.13c",))
slot("PROP-48", (-94, -189, 2.0), (0.12, 0.12, 0.12), part="the tin cup the sea sets on his deck", when=("2.13c",))
slot("FX-29", (60, -158, 1.0), (40, 6, 2), part="riding the surge, skimming", when=("2.13c", "2.13d", "2.13e"))
slot("FX-34", (-226, 15, 75), (26, 24, 150), part="the sea climbs the arm and fountains through the fingers",
     when=("2.13f", "2.13g"))
slot("FX-31", LAND, (14, 14, 12), part="the plume where they land", when=("2.13g",))
slot("FX-22", ((RING[0] + RING[1]) / 2, (RING[2] + RING[3]) / 2, 5), (RING[1] - RING[0], RING[3] - RING[2], 10),
     part="the Standing Tide ring", alpha=0.05, when=("2.4",))
slot("BOAT-18", (RING[1] + 6, -150, 0.3), (1.8, 5.0, 0.8), rot=(0, 0, 120), part="the fishing boat the king flips",
     when=("2.4",))

# ---------------------------------------------------------------------------- characters
char("neela", "1.3", (205, -150, 0.4), heading=300, pose="sit", tag="neela_rowing_in")
char("neela", "2.13a", (-20, RY - 0.5, AVENUE_Z + 2), heading=270, pose="swim", tag="neela_in_the_avenue")
char("varun", "2.13a", (-19.4, RY - 0.5, AVENUE_Z + 2.6), heading=270, pose="swim", tag="varun_on_her_back")
char("neela", "2.13b", (THUMB[0], THUMB[1], -0.9), heading=90, tag="neela_surfacing")
char("varun", "2.13b", (THUMB[0] + 0.6, THUMB[1], -0.6), heading=90)
char("kavi", "2.13b", (THUMB[0] + 14, THUMB[1] - 1, 0.5), heading=260, pose="sit", tag="kavi_rowing_like_a_madman")
char("bhairav", "2.13b", (THUMB[0] + 6, THUMB[1] - 9, 0.9), heading=330)
char("neela", "2.13c", (60, -158, 0.4), heading=270, tag="neela_riding")
char("varun", "2.13c", (60.4, -157.6, 1.3), heading=270, pose="crouch", tag="varun_on_her_back")
char("tara", "2.13c", (KIDS[0], KIDS[1] + 2.0, 0.8), heading=210, tag="tara_me_next")
crowd("2.13c", KIDS, 4, (1.6, 4.0), 0.8, seed=3, name="kid", pose="sit")
char("old_man", "2.13c", OLD[:2] + (0.6,), heading=190, pose="sit")
for i in range(3):
    char("diver", "2.13c", (88 - i * 4, -133 - i * 0.6, -0.6), heading=280, tag=f"diver{i}_on_the_current")
char("neela", "2.13d", (226, -24, 0.4), heading=20, tag="neela_past_the_elbow")
char("varun", "2.13d", (226.3, -23.6, 1.3), heading=20, pose="crouch")
char("neela", "2.13e", (66, -150, 0.4), heading=290, tag="neela_under_the_market")
RAIL = polar(MC, -57, 27.5)
crowd("2.13e", RAIL, 12, (12, 4), J.MARKET_FLOOR_Z + 1.2, seed=5, heading=200)
char("neela", "2.13f", (-226, 14, 92), heading=0, tag="neela_up_the_arm")
char("neela", "2.13g", APEX, heading=120, tag="neela_in_the_air")
char("varun", "2.13g", (APEX[0] + 0.5, APEX[1], APEX[2] + 0.6), heading=120, pose="crouch")
crowd("2.4", (-10, -150), 30, (120, 50), 0.6, seed=4, heading=300)
char("crowd", "2.4", (RING[1] + 9, -150, -0.5), heading=270, tag="man_in_the_water")
char("kid", "2.4", (RING[1] + 10, -151.5, -0.5), heading=270, tag="his_daughter")

# ---------------------------------------------------------------------------- cameras
plan("top", (0, -60), 560, top=60, note="Plan of the ride: the race (steps, under the wrist, the street, the avenue, up at "
     "the thumb), the open harbour, the run round the three kings, the climb up the third king's arm.")
shot("1.3_town_opens", (215, -250, 115), (10, -40, 0), 30,
     note="1.3: 'As the channel opens, the camera lifts off the skiff and rises high over the harbour, looking down: "
          "turquoise water, and under it, dimly, the kings' shoulders and drowned streets going down into blue.'",
     scene="1.3", char_labels=False)
shot("2.4_standing_tide", (-5, -215, 14), (-70, -112, 4), 30,
     note="2.4: 'All around the Palm, the sea climbs into a ring of standing water three storeys high: glassy, perfectly "
          "still, sharp at the edges.' A tongue of it flips a small fishing boat that drifted too near.",
     char_labels=False)
shot("2.13a_avenue", (8, RY + 1.5, AVENUE_Z + 3.5), (-30, RY - 1, AVENUE_Z + 1.5), 26, scene="2.13a", bg=SEA_SHALLOW,
     note="2.13: 'through a broken roadway into the avenue beneath it... Broken shopfronts, a bus on its side furred with "
          "weed, lamp posts leaning, all of it lit green through the cracks above. Halfway, a school of silver fish.'",
     char_labels=False, hide_slots=("SET-20",))
shot("2.13b_thumb", (THUMB[0] - 4, THUMB[1] - 14, 3.2), (THUMB[0] + 9, THUMB[1] - 1, 0.6), 30, scene="2.13b",
     note="2.13: 'They come up at the Palm's thumb. Kavi arrives, rowing like a madman.' 'Row faster.' 'The fish won.' "
          "Bhairav judging from the launch.", char_labels=False)
shot("2.13c_ride", (78, -154, 5.0), (30, -160, 0.5), 22, scene="2.13c",
     note="2.13: 'Behind and above her, low over the water, wide enough to show speed.' The open harbour: the kids' "
          "boat, the divers on the current, the old fisherman.", char_labels=False)
shot("2.13d_elbow", (222, -48, 4.0), (236, -6, 5.0), 26, scene="2.13d",
     note="2.13: 'She takes the run-up round all three kings... past the first king's elbow and her own house on its "
          "stilts.'", char_labels=False)
shot("2.13e_market_rail", (76, -158, 1.8), (RAIL[0], RAIL[1], 6.0), 24, scene="2.13e",
     note="2.13: 'under the middle king's cupped hand where the whole market leans out over the rail to watch.'",
     char_labels=False)
shot("2.13f_arm", (-160, -70, 40), (-224, 14, 90), 28, scene="2.13f",
     note="2.13: 'The sea climbs the third king's arm and up through its fingers in a fountain. Let go on the crest, and "
          "it throws them into the air above the town.'", char_labels=False)
shot("2.13g_apex", (-262, -30, 205), (70, 10, -30), 20, scene="2.13g",
     note="2.13: 'At the fingers, the camera rises with them and holds the whole town in one frame: the three kings, the "
          "harbour full of boats, the market in its stone hand, the black ship and the white one at the Palm, the "
          "drowned towers to the north.'", char_labels=False)

render_all()

"""The Palm (SET-12): the middle king's right hand held flat at sea level, where the king's ships dock.

Scenes 1.6 (rowing in to the queue), 1.7 (the share and Bhairav), 1.15 (dusk on the ships),
1.19 (the spyglass), 2.5 (Bhairav at the rail, seen from the black ship) and 2.7 (the broadcast).
Chapter 3 reuses it for the sale and the burning.

Layout: the boats queue along the Palm's east edge (facing the gap between the hands), tied to
stone bollards; the long tithe table stands just inside that edge, so the line of kneeling divers
runs between the table and the boats. The black ship lies alongside the west edge, bow north, its
dais (Chapter 2) at the bow; the white ship lies outboard of it. The white ship reaches 20 m further
north than the black ship, so the loading ramp and crane cross open water from the Palm's north-west
corner to the white ship's forward deck, and the man at the rail (1.15) stands there, in clear view.

Run: python3 Scripts/blender/scenes/loc_palm.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, KING_ARMS, SKY_DAY, SKY_GOLD, SKY_DUSK, GATE_Y_PROPOSED, BLACK_SHIP_LEN,  # noqa: E402
                          WHITE_SHIP_LEN, arm, beam, begin, box, char, crowd, cyl, hulls, king_body, market_hand, palm,
                          path, plan, plank_bridge, render_all, ships, shot, slot, sphere, third_king_hand, water, seabed,
                          neela_house_massing)

begin("palm", "The Palm (SET-12)", sky=SKY_DAY, sun=(110, 30))
rnd = random.Random(12)

PX, PY = J.PALM_CENTER
PW, PL = J.PALM_SIZE
TOP = J.PALM_TOP_Z
EAST = PX + PW / 2          # the dock edge the queue ties up to
WEST = PX - PW / 2
NORTH = PY + PL * 0.5 - 0.0
BX, BY = J.BLACK_SHIP
WX, WY = J.WHITE_SHIP
BOW = BY + BLACK_SHIP_LEN / 2
WBOW = WY + WHITE_SHIP_LEN / 2

# ---------------------------------------------------------------------------- context
water((PX, PY), 3000)
seabed((PX, PY), (1400, 1400))
for name, (cx, cy) in J.KINGS.items():
    king_body(name, cx, cy, seed=len(name))
for k, chain in KING_ARMS.items():
    for side in ("left", "right"):
        arm(f"{k}_{side}", chain[side])
third_king_hand()
palm()
mh = market_hand()
plank_bridge(mh["gate"])
ships(lit_windows=True)
hulls()
neela_house_massing()
for i in range(18):  # town boats out in the harbour
    x, y = rnd.uniform(-160, 200), rnd.uniform(-240, -150)
    box(f"town_boat{i}", (x, y, 0.3), (1.8, rnd.uniform(4, 8), 0.9), M("wood"), C["massing"], rot=(0, 0, rnd.uniform(0, 180)))

# ---------------------------------------------------------------------------- the Palm's furniture (massing)
BOLLARDS = [(EAST - 1.2, y) for y in range(-88, -152, -6)]
for i, (x, y) in enumerate(BOLLARDS):
    cyl(f"bollard{i}", (x, y, TOP + 0.45), 0.35, 0.9, M("carved"), C["massing"], verts=10)
TABLE = (EAST - 8.0, -111.0)       # the long tithe table, facing east to the queue
box("tithe_table", (TABLE[0], TABLE[1], TOP + 0.45), (1.0, 6.0, 0.9), M("wood_dark"), C["massing"])
RAMP_A = (WEST + 1.0, NORTH - 6.0, TOP)
RAMP_B = (WX + 7.5, NORTH - 6.0, 7.2)
beam("loading_ramp", RAMP_A, RAMP_B, 2.4, 0.3, M("white_ship"))
box("crate_stack", (WEST + 6, NORTH - 10, TOP + 1.2), (4, 3, 2.4), M("wood"), C["massing"])
cyl("crane_post", (WX + 2, NORTH - 3, 13), 0.6, 12, M("white_ship"), C["massing"])
beam("crane_jib", (WX + 2, NORTH - 3, 18.5), (WEST + 4, NORTH - 9, 14), 0.6, 0.6, M("white_ship"))

# ---------------------------------------------------------------------------- slots
slot("SET-12", (PX, PY, TOP - 1.5), (PW + 2, PL + 2, 3.2), part="the Palm: dock edge east, ships west")
slot("PROP-16", (TABLE[0], TABLE[1], TOP + 0.45), (1.2, 6.2, 0.95), part="long tithe table, scales, ledgers")
slot("PROP-16", (TABLE[0] + 0.3, TABLE[1] - 4.0, TOP + 0.4), (1.0, 1.0, 0.8), part="the share crate")
slot("PROP-16", (EAST - 1.2, -119.5, TOP + 0.45), (0.9, 64, 0.95), part="stone bollards along the edge", alpha=0.18)
slot("PROP-17", (WEST + 6, NORTH - 10, TOP + 1.2), (4.2, 3.2, 2.5), part="crates stamped 'Spire works'")
slot("PROP-17", tuple((a + b) / 2 for a, b in zip(RAMP_A, RAMP_B)), (20.0, 2.6, 1.0),
     rot=(0, math.degrees(math.atan2(RAMP_B[2] - RAMP_A[2], RAMP_A[0] - RAMP_B[0])), 0), part="loading ramp")
slot("PROP-17", (WX + 2, NORTH - 3, 13), (1.5, 1.5, 12), part="crane on the white ship")
slot("BOAT-08", (BX, BY, 3.0), (10.5, BLACK_SHIP_LEN, 10), part="bow north, cabin aft, pennants")
slot("BOAT-09", (WX, WY, 6.0), (14.5, WHITE_SHIP_LEN, 17), part="ramp and crane forward")
slot("SET-41", (BX, BOW - 4, 6.2), (6.2, 5.2, 1.8), part="the dais on the bow", when=("2.3", "2.4", "2.5"))
slot("FX-50", (WX + 7.3, WY - 6, 8.5), (0.4, 60, 12), part="the white ship's flank as a screen", when=("2.7",))
slot("FX-25", (BX, BY, -0.5), (110, 110, 1.5), part="drawdown opens round the black ship", alpha=0.08, when=("2.5x",))
slot("FX-39", (0, GATE_Y_PROPOSED, 150), (120, 120, 300), part="the spire falls, far north", when=("2.7",))
SKIFF = (EAST + 2.2, TABLE[1] + 1.0, 0.35)
slot("BOAT-01", SKIFF, (1.6, 5.0, 0.8), part="in the queue; a floorboard over the hidden piece", when=("1.6", "1.7"))
slot("PROP-07", (SKIFF[0], SKIFF[1] + 0.8, 0.55), (0.6, 0.4, 0.3), part="the catch bag", when=("1.6",))
slot("PROP-02", (TABLE[0], TABLE[1] + 0.5, TOP + 1.0), (0.9, 0.6, 0.25), part="coils on the table", when=("1.7",))
slot("BOAT-06", (EAST + 3.0, -96.0, 0.6), (3.0, 9.0, 3.0), part="Gopal's boat in the queue", when=("1.6", "1.7"))
slot("CRE-05", (EAST + 1.7, -94.0, 1.6), (0.35, 0.35, 0.35), part="crab bucket on the gunwale", when=("1.6", "1.7"))
slot("BOAT-02", (EAST + 2.0, -124.0, 0.3), (1.4, 4.0, 0.7), part="Kavi's boat in the queue", when=("1.6", "1.7"))
slot("BOAT-18", (EAST + 2.2, -137.0, 0.4), (2.2, 22, 1.0), part="the queue of boats", when=("1.6", "1.7"), alpha=0.2)
slot("PROP-19", (BX + 1.0, BOW - 9.0, 5.6), (0.25, 0.08, 0.1), part="driftwood fish and knife", when=("1.15", "1.19"))
slot("PROP-20", (BX - 0.5, BY + 1.0, 5.7), (0.5, 0.06, 0.06), part="spyglass", when=("1.19",))
slot("BOAT-12", (WX + 8.6, WBOW - 6, 0.3), (1.4, 4.0, 0.7), part="Vasundhara's hired boat, before she rows", when=("2.3",))
slot("BOAT-10", (WX + 9.0, WBOW + 6, 0.8), (3.0, 10, 2.0), part="the tender", when=("2.3",))

# ---------------------------------------------------------------------------- characters
# 1.6: rowing in
char("neela", "1.6", (SKIFF[0] + 40, SKIFF[1] - 28, 0.35), heading=300, pose="sit")
char("varun", "1.6", (SKIFF[0] + 40.8, SKIFF[1] - 26.6, 0.35), heading=300, pose="sit")
# 1.7: the share
NEELA_KNEEL = (EAST - 2.5, TABLE[1] + 1.8, TOP)
CRATE = (EAST - 4.2, TABLE[1] + 5.2, TOP)
box("crate_varun_stands_on", (CRATE[0], CRATE[1], TOP + 0.3), (0.8, 0.8, 0.6), M("wood"), C["massing"])
char("neela", "1.7", NEELA_KNEEL, heading=320, pose="kneel")
char("varun", "1.7", (CRATE[0], CRATE[1], TOP + 0.6), heading=180)
char("bhairav", "1.7b", (CRATE[0], CRATE[1] + 1.6, TOP), heading=180, tag="bhairav_stops")
char("bhairav", "1.7a", (EAST - 3.2, -99.0, TOP), heading=180, tag="bhairav_walks_the_line")
char("dhruv", "1.7", (TABLE[0] + 1.6, TABLE[1] - 1.5, TOP), heading=270, pose="kneel")
char("diver", "1.7", (TABLE[0] + 1.4, TABLE[1] + 1.8, TOP), heading=270, tag="arguing_diver", pose="kneel")
for i, dy in enumerate((-1.8, 0.0, 1.8)):
    char("tithe_counter", "1.7", (TABLE[0] - 1.1, TABLE[1] + dy, TOP), heading=90, tag=f"tithe_counter{i}")
for i, y in enumerate((-98, -122, -134, -146)):
    char("guard", "1.7", (EAST - 1.8, y, TOP), heading=90, tag=f"guard{i}")
char("guard", "1.7", (SKIFF[0], SKIFF[1], 0.5), heading=0, tag="guard_in_her_skiff")
for i, (x, y) in enumerate(((WEST + 5, NORTH - 8), (WEST + 2, NORTH - 6.5), (WEST - 6, NORTH - 6))):
    char("mahanagar_soldier", "1.7", (x, y, TOP if x > WEST else 4.5), heading=270, tag=f"mahanagar_soldier{i}")
for i in range(26):  # the line of kneeling townsfolk and divers between the table and the boats
    y = -150 + i * 2.2
    if abs(y - NEELA_KNEEL[1]) < 3 or abs(y - TABLE[1]) < 4:
        continue
    char("crowd", "1.7", (EAST - rnd.uniform(2.0, 4.5), y, TOP), heading=90 + rnd.uniform(-30, 30), pose="kneel",
         label=False, tag=f"kneeling{i:02d}")
path("bhairav_1.7", [(BX + 4, BOW - 6, TOP), (EAST - 3, -95, TOP), (CRATE[0], CRATE[1] + 1.6, TOP)], r=0.12, step=1.5,
     when=("1.7",))
# 1.15 and 1.19: the ships at dusk
char("shamsher", "1.15", (WX + 6.4, WBOW - 9, 7.2), heading=90)
char("bhairav", "1.15", (BX + 2.0, BOW - 8.0, 5.0), heading=60)
char("bhairav", "1.19", (BX, BY + 2.0, 5.0), heading=180, pose="sit")
# 2.5: Bhairav at the rail with the dead king at his feet
char("bhairav", "2.5", (BX + 1.5, BOW - 3.0, 6.9), heading=75)
char("ratnakar", "2.5", (BX + 0.2, BOW - 3.5, 6.9), heading=90, pose="lie", tag="the_dead_king")
# 2.7: the broadcast crowd on the Palm, facing the white ship's flank
crowd("2.7", (PX + 6, PY + 6), 40, (26, 34), TOP, seed=27, heading=265)
char("neela", "2.7", (EAST - 3.0, NORTH - 6.0, TOP), heading=255)
char("varun", "2.7", (EAST - 2.2, NORTH - 6.6, TOP), heading=255)

# ---------------------------------------------------------------------------- cameras
plan("top", (PX + 4, PY - 2), 120, top=12, note="Plan: queue and bollards along the east edge, the tithe table, the "
     "black ship bow north alongside the west edge, the white ship outboard, ramp and crane at the north-west corner.")
shot("1.6_approach", (SKIFF[0] + 41.5, SKIFF[1] - 31.5, 2.0), (WX, WY + 10, 8), 30,
     note="1.6: 'Ahead, the Palm: the king's black ship, and beside it the white-and-gold Mahanagar ship, where soldiers "
          "in mirrored visors are loading crates up a ramp.' From the skiff in the press of boats.", char_labels=False)
shot("1.7_queue", (EAST + 6, -140, 3.5), (EAST - 4, -108, 1.5), 28,
     note="1.7: 'Soldiers walk the line of boats, jabbing into hulls with their spear butts. At the table the "
          "tithe-counters read marks aloud.'", char_labels=False)
shot("1.7_wave", (NEELA_KNEEL[0] + 0.4, NEELA_KNEEL[1] + 0.8, TOP + 1.6), (EAST - 3, -150, TOP + 0.6), 28,
     note="1.7: 'The crowd goes down in a wave from the far end of the dock, so the player sees it coming.'",
     labels=False, char_labels=False)
shot("1.7_boots", (EAST - 3.4, -103.0, TOP + 0.3), (EAST - 3.2, -99.0, TOP + 0.6), 24, scene="1.7a", also=("1.7",),
     note="1.7: 'The camera doesn't look at him until the crowd kneels, and we see him first as boots and a dripping "
          "cloak passing the kneeling line.'", labels=False, char_labels=False)
shot("1.7_eye_level", (NEELA_KNEEL[0] + 0.45, NEELA_KNEEL[1] - 0.25, TOP + 1.1), (CRATE[0], CRATE[1] + 0.8, TOP + 1.9),
     28, scene="1.7b", also=("1.7",), char_labels=False, note="1.7: 'When he stops in front of Varun, the camera sits at Neela's kneeling eye level, looking up at both "
              "of them.'", labels=False)
shot("1.15_rail", (WEST + 12, NORTH - 1.5, TOP + 1.8), (WX + 6.4, WBOW - 9, 8.5), 45, bg=SKY_GOLD,
     note="1.15: 'A man stands at the rail, watching the town... the sun is behind him, and his face stays in shadow.' "
          "Low sun in the west; a silhouette, never closer than a mid-shot. Crates swing aboard on the crane.")
shot("1.15_bhairav", (BX - 1.5, BOW - 12.0, 7.0), (J.NEELA_HOUSE[0], J.NEELA_HOUSE[1], 4), 30, bg=SKY_GOLD,
     note="1.15: 'Bhairav from behind, then from the side, with the winch boat a speck in the corner of the frame.' "
          "The winch boat leaves Neela's landing under the first king's elbow.", labels=False)
shot("1.19_spyglass", (BX + 3.5, BY + 9, 6.8), (BX - 0.3, BY - 9, 6.2), 30, bg=SKY_GOLD,
     note="1.19: 'Bhairav sits alone on the deck... looking aft at the lit windows of the king's cabin.' 'Keep it to a "
          "look. No push-in on his face.'")
shot("2.5_rail", (BX - 1.8, BOW - 5.5, 8.6), (mh["steps_foot"][0], mh["steps_foot"][1], 2.0), 40,
     note="2.5: 'the black ship's deck. Bhairav at the rail, the king's body a heap of cloak at his feet. His eyes go "
          "first to Revati's boat at the foot of the market steps.' Over his shoulder to the steps.")
shot("2.7_broadcast", (EAST + 6, NORTH - 30, 4.0), (WX + 7, WY - 4, 10), 26, bg=SKY_DUSK,
     note="2.7: 'The white Mahanagar ship's whole flank lights up as a screen.' 'The ship's flank as a screen; Girish "
          "beside her in the same frame.' The crowd on the Palm; Neela at its edge with Varun.", char_labels=False)
shot("2.7_spire_falls", (WEST + 6, NORTH - 4, TOP + 1.7), (WEST + 6, 3000, 80), 35, bg=SKY_DUSK, big_slots=True,
     note="2.7: 'Far to the north, a streak of white fire falls out of the sky into the sea, above where the Gate is.' "
          "From the Palm's west half the gap between the middle and third kings frames it.", char_labels=False)

render_all()

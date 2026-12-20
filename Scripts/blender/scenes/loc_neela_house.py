"""Neela's house and breakfast deck (SET-10, SET-11): the home stage of Chapters 1 and 2.

Scenes 1.4 (breath contest), 1.5 (breakfast), 1.22-1.24 (night), 2.1 (waking), 2.8 (the hunt),
2.9-2.11 (supper, breath lesson, open hand) and 2.12 (dawn). The house stands on stilts in the
crook of the first king's left arm, its elbow resting on the water just north-west of it.

Levels (the script's "landing", "low deck" and "roof"):
- the landing: a floating pontoon where the skiff ties up (the swell carries a neighbour's away);
- the low deck at the foot of the house, a hand's height above the water, where they eat with
  their feet in the sea, where the hunt happens and where Kiran's net hatch is cut: under it,
  a net box hangs half in the water ("a dark box over the water", Varun "lying in the wet");
- a ladder from the low deck up to the porch and the blue door (torn away in the hunt);
- the house floor (NEELA_FLOOR_Z) and a low tin roof with a ladder up to it.

Run: python3 Scripts/blender/scenes/loc_neela_house.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, S, SKY_DAY, SKY_GOLD, SKY_NIGHT, SEA_SHALLOW, FIRST_KING_ELBOW,  # noqa: E402
                          KING_ARMS, NEELA_LOW_DECK_Z, arm, beam, begin, box, char, cyl, house, king_body,
                          limb, path, section_water, plan, render_all, ships, shot, slot, sphere, water, seabed, palm, market_hand)

begin("neela_house", "Neela's house and breakfast deck (SET-10, SET-11)", sky=SKY_DAY, sun=(100, 20))

NX, NY = J.NEELA_HOUSE
FZ = J.NEELA_FLOOR_Z           # house floor
DZ = NEELA_LOW_DECK_Z          # the low deck: a hand's height above the water
RZ = FZ + 2.4                  # eaves
ROOF = RZ + 0.45               # top of the low tin roof, where Varun lies with his head in the bucket
HW, HD = 8.0, 6.0              # house footprint, east-west by north-south
SOUTH = NY - HD / 2            # the south wall, with the blue door
DECK_S = SOUTH - 5.5           # the low deck runs from under the porch to here

# ---------------------------------------------------------------------------- context: water, king, town
water((NX, NY), 3000)
seabed((NX, NY - 40), (500, 400))
section_water((NX + 6, NY - 6), (0.5, 60), J.ROOF_Z[0])
for i, (x, y, w, d, top) in enumerate(((228, -40, 26, 20, -6), (262, -30, 22, 30, -9), (255, 12, 30, 18, -5),
                                        (205, -10, 18, 24, -8), (280, -2, 20, 20, -10))):
    box(f"drowned_block{i}", (x, y, (J.CITY_Z + top) / 2), (w, d, top - J.CITY_Z), M("city"), C["massing"])
k1 = J.KINGS["king1_east"]
king_body("king1_east", *k1, seed=1)
arm("king1_left", KING_ARMS["king1_east"]["left"])
arm("king1_right", KING_ARMS["king1_east"]["right"])
# the first king's left hand hangs from the wrist to the water, as in Astra's aerial (not in the scale model)
wr = KING_ARMS["king1_east"]["left"][2]
sphere("king1_left_hand", (wr[0] - 2, wr[1] - 6, wr[2] - 6), (14, 9, 16), M("stone"), C["kings"])
for f in range(4):
    limb(f"king1_left_finger{f}", (wr[0] - 7 + f * 3.5, wr[1] - 8, wr[2] - 10), (wr[0] - 8 + f * 3.8, wr[1] - 10, -1.5),
         1.7, 1.4, M("stone"), C["kings"])
# the middle king and the Palm far to the west, for the night view of the white ship glowing
king_body("king2_middle", *J.KINGS["king2_middle"], seed=2, houses=False)
arm("king2_left", KING_ARMS["king2_middle"]["left"])
arm("king2_right", KING_ARMS["king2_middle"]["right"])
palm()
market_hand(stalls=False)
ships()
sphere("station_light", (-2600, 2600, 3200), (40, 40, 40), M("white"), C["massing"])  # Mahanagar's station

# neighbours along the first king's flank, joined by rope bridges at floor level
NEIGH = [(NX + 15, NY + 2, 0), (NX + 27, NY - 6, 8), (NX + 20, NY - 27, -6), (NX - 14, NY - 31, 4), (NX + 36, NY - 22, 15)]
for i, (x, y, r) in enumerate(NEIGH):
    house(f"neighbour{i}", x, y, FZ, 6.5, 5.5, 2.6, rot=r)
    box(f"neighbour{i}_deck", (x, y - 4.2, DZ - 0.1), (6, 3, 0.2), M("plank"), C["massing"], rot=(0, 0, r))
BRIDGE = ((NX + HW / 2, NY - 1, FZ + 0.1), (NEIGH[0][0] - 3.2, NEIGH[0][1] - 1, FZ + 0.1))
beam("rope_bridge_next_house", BRIDGE[0], BRIDGE[1], 0.9, 0.12, M("plank"))
beam("rope_bridge_neighbours", (NEIGH[0][0] + 3, NEIGH[0][1] - 2, FZ + 0.1), (NEIGH[1][0] - 3, NEIGH[1][1] + 1, FZ + 0.1),
     0.9, 0.12, M("plank"))
beam("rope_bridge_south", (NX + 2, NY - 3, FZ + 0.1), (NEIGH[2][0] - 1, NEIGH[2][1] + 2.8, FZ + 0.1), 0.9, 0.12, M("plank"))

# ---------------------------------------------------------------------------- the house (massing)
H = C["massing"]
for sx in (-HW / 2 + 0.4, 0, HW / 2 - 0.4):
    for sy in (-HD / 2 + 0.4, HD / 2 - 0.4):
        cyl("house_stilt", (NX + sx, NY + sy, (FZ + J.ROOF_Z[0]) / 2), 0.22, FZ - J.ROOF_Z[0], M("wood_dark"), H, verts=8)
box("house_floor", (NX, NY, FZ - 0.1), (HW, HD, 0.2), M("plank"), H)
for name, c, s in (("wall_n", (NX, NY + HD / 2 - 0.05, FZ + 1.2), (HW, 0.1, 2.4)),
                   ("wall_w_n", (NX - HW / 2 + 0.05, NY + 1.6, FZ + 1.2), (0.1, 2.8, 2.4)),
                   ("wall_w_s", (NX - HW / 2 + 0.05, NY - 2.35, FZ + 1.2), (0.1, 1.3, 2.4)),
                   ("wall_w_under", (NX - HW / 2 + 0.05, NY - 0.5, FZ + 0.5), (0.1, 1.8, 1.0)),
                   ("wall_w_over", (NX - HW / 2 + 0.05, NY - 0.5, FZ + 2.2), (0.1, 1.8, 0.4)),
                   ("wall_e", (NX + HW / 2 - 0.05, NY, FZ + 1.2), (0.1, HD, 2.4)),
                   ("wall_s_left", (NX - 2.6, SOUTH + 0.05, FZ + 1.2), (2.8, 0.1, 2.4)),
                   ("wall_s_mid", (NX + 0.7, SOUTH + 0.05, FZ + 1.2), (1.8, 0.1, 2.4)),
                   ("wall_s_win_under", (NX + 2.4, SOUTH + 0.05, FZ + 0.5), (1.6, 0.1, 1.0)),
                   ("wall_s_win_over", (NX + 2.4, SOUTH + 0.05, FZ + 2.2), (1.6, 0.1, 0.4)),
                   ("wall_s_right", (NX + 3.6, SOUTH + 0.05, FZ + 1.2), (0.8, 0.1, 2.4))):
    box("house_" + name, c, s, M("wood"), H)
box("house_window_w_sill", (NX - HW / 2, NY - 0.5, FZ + 1.0), (0.2, 1.4, 0.1), M("wood_dark"), H)
box("blue_door", (NX - 0.7, SOUTH - 0.02, FZ + 1.0), (1.0, 0.08, 2.0), M("blue_door"), H)
box("house_roof", (NX, NY, RZ + 0.2), (HW + 0.8, HD + 0.8, 0.5), M("tin"), H, rot=(3, 0, 0))
box("porch", (NX, SOUTH - 0.7, FZ - 0.1), (HW, 1.4, 0.2), M("plank"), H)
for i in range(int(HW / 0.2)):  # deck boards with gaps, so Varun sees lamplight through them from the net box
    box("low_deck_board", (NX - HW / 2 + 0.1 + i * 0.2, (SOUTH + DECK_S) / 2, DZ - 0.05), (0.14, SOUTH - DECK_S, 0.1),
        M("plank"), H)
for x in (NX - 3.6, NX, NX + 3.6):
    for y in (SOUTH - 1.5, DECK_S + 0.3):
        cyl("deck_post", (x, y, (DZ + J.ROOF_Z[0]) / 2), 0.16, DZ - J.ROOF_Z[0], M("wood_dark"), H, verts=6)
LADDER_X = NX - 3.0
beam("ladder_deck_to_porch", (LADDER_X, SOUTH - 1.5, DZ), (LADDER_X, SOUTH - 1.4, FZ), 0.5, 0.08, M("wood_dark"))
beam("ladder_porch_to_roof", (NX + HW / 2 + 0.3, SOUTH - 0.8, FZ), (NX + HW / 2 + 0.3, NY - 1.5, ROOF), 0.5, 0.08,
     M("wood_dark"))
LANDING = (NX + HW / 2 + 2.0, DECK_S + 1.6, 0.12)
box("landing_pontoon", LANDING, (3.0, 2.2, 0.3), M("wood"), H)
HATCH = (NX + 2.6, SOUTH - 2.4)
box("net_hatch_frame", (HATCH[0], HATCH[1], DZ + 0.01), (1.3, 1.0, 0.04), M("wood_dark"), H)
for name, c, sz in (("n", (0, 0.63), (1.6, 0.04, 0.65)), ("s", (0, -0.63), (1.6, 0.04, 0.65)),
                    ("e", (0.78, 0), (0.04, 1.3, 0.65)), ("w", (-0.78, 0), (0.04, 1.3, 0.65))):
    box("net_box_" + name, (HATCH[0] + c[0], HATCH[1] + c[1], DZ - 0.42), sz, M("wood_dark"), H)
box("net_box_floor", (HATCH[0], HATCH[1], -0.27), (1.6, 1.3, 0.04), M("wood_dark"), H)

# ---------------------------------------------------------------------------- slots (hero assets)
slot("SET-10", (NX, NY, FZ + 1.6), (HW + 0.8, HD + 0.8, 3.3), part="house, blue door, stilts")
slot("SET-10", LANDING, (3.0, 2.2, 0.35), part="landing")
slot("SET-10", (LADDER_X, SOUTH - 1.45, (DZ + FZ) / 2), (0.6, 0.4, FZ - DZ), part="ladder (torn away 2.8)", when=("1.4", "1.5", "1.22", "2.1", "2.8"))
slot("SET-10", (HATCH[0], HATCH[1], (DZ - 0.25) / 2), (1.6, 1.3, DZ + 0.25), part="Kiran's net hatch and box")
slot("SET-11", (NX, (SOUTH + DECK_S) / 2, DZ - 0.1), (HW, SOUTH - DECK_S, 0.25), part="low deck")
TABLE = (NX - 0.4, DECK_S + 0.9, DZ)
slot("SET-11", (TABLE[0], TABLE[1], DZ + 0.22), (1.2, 0.7, 0.45), part="battered table")
slot("SET-03", (FIRST_KING_ELBOW[0], FIRST_KING_ELBOW[1], FIRST_KING_ELBOW[2]), (20, 20, 20), part="the elbow")
BUCKET = (NX + 1.6, SOUTH + 1.3, ROOF)
slot("PROP-08", (BUCKET[0], BUCKET[1], ROOF + 0.18), (0.34, 0.34, 0.36), part="on the roof")
slot("PROP-09", (BUCKET[0] + 0.12, BUCKET[1] + 0.18, ROOF + 0.4), (0.03, 0.03, 0.3), lsize=0.05)
slot("PROP-10", (NX + 3.4, NY + 1.8, ROOF + 1.1), (0.18, 0.18, 2.2), part="roof post with the marks")
slot("PROP-11", (NX + 0.4, SOUTH - 0.06, FZ + 1.4), (0.4, 0.04, 0.5), part="by the blue door")
slot("PROP-12", (NX - 2.6, NY + HD / 2 - 0.12, FZ + 1.1), (1.3, 0.05, 0.9), part="by the hammock")
slot("PROP-13", (NX - 1.2, NY + HD / 2 - 0.2, FZ + 1.9), (1.0, 0.25, 0.3), part="over the hammock")
slot("PROP-15", (NX - 1.6, NY + HD / 2 - 0.8, FZ + 0.9), (2.4, 0.9, 0.5), part="Varun's hammock")
slot("PROP-15", (NX + 2.0, NY + 1.4, FZ + 0.03), (0.8, 1.9, 0.06), part="spare mat", when=("1.22", "1.23", "2.9", "2.11", "2.12"))
slot("PROP-15", (NX - HW / 2 + 0.45, NY - 0.6, FZ + 0.23), (0.5, 1.8, 0.45), part="bench")
slot("PROP-14", (NX - HW / 2 + 0.45, NY - 0.9, FZ + 0.6), (0.4, 0.4, 0.35), part="helmet mid-repair")
slot("PROP-14", (NX - HW / 2 + 0.12, NY + 1.0, FZ + 1.5), (0.06, 0.7, 0.7), part="Kiran's fins, one cracked")
slot("PROP-15", (NX + HW / 2 - 0.6, SOUTH + 0.6, FZ + 0.45), (0.8, 0.7, 0.9), part="stove and pot")
slot("PROP-15", (NX, NY, RZ - 0.3), (0.25, 0.25, 0.4), part="hissing oil lamp", when=("1.22", "1.23", "2.9", "2.10"))
slot("PROP-15", (TABLE[0], TABLE[1], DZ + 0.55), (0.9, 0.5, 0.2), part="rice pot, fish, two bowls", when=("1.5",))
SKIFF = (LANDING[0] + 2.6, LANDING[1] - 0.5, 0.35)
slot("BOAT-01", SKIFF, (1.6, 5.0, 0.8), part="tied at the landing", when=("1.4", "1.6", "1.22"))
slot("BOAT-04", (NX + 17, DECK_S - 6, 1.0), (5.0, 16, 2.5), rot=(0, 0, 90), part="waiting at the landing, late afternoon", when=("1.15",))
slot("BOAT-05", (NX + 17, DECK_S - 3.0, 3.6), (2.2, 2.2, 2.6), part="dry box unclamped (Varun climbs in)", when=("1.15",))
slot("BOAT-13", (NX - HW / 2 - 2.6, DECK_S + 2.0, 0.6), (2.6, 9.0, 1.4), part="tied at her deck, Day 2", when=("2.11", "2.12"))
SHAMSHER_BOAT = (NX + 1.0, DECK_S - 3.0, 0.5)
slot("BOAT-11", SHAMSHER_BOAT, (2.0, 6.5, 1.2), rot=(0, 0, 80), part="Shamsher's small boat", when=("2.8",))
L1, L2 = (NX - 12, NY - 52, 0.6), (NX + 8, NY - 60, 0.6)
slot("BOAT-11", L1, (2.4, 11, 1.4), rot=(0, 0, -15), part="launch one, one lamp", when=("2.8",))
slot("BOAT-11", L2, (2.4, 11, 1.4), rot=(0, 0, 10), part="launch two, one lamp", when=("2.8",))
slot("FX-49", (L1[0], L1[1] + 2, 2.4), (0.6, 0.6, 0.6), part="launch lamp")
slot("FX-49", (L2[0], L2[1] + 2, 2.4), (0.6, 0.6, 0.6), part="launch lamp")
slot("PROP-45", (NX + HW / 2 - 0.4, DECK_S + 0.3, DZ + 0.6), (1.2, 1.2, 1.6), part="net wrapped round a stilt", when=("2.8",))
slot("PROP-46", (HATCH[0] + 1.1, HATCH[1] - 0.6, DZ + 1.3), (0.7, 0.15, 0.15), part="levelled, then lowered", when=("2.8",))
slot("PROP-19", (NX - 2.8, DECK_S + 1.0, DZ + 0.55), (0.25, 0.08, 0.1), part="Bhairav carving, 2.9-2.11", when=("2.9", "2.10", "2.11"))
slot("SET-43", (LADDER_X, SOUTH - 1.45, (DZ + FZ) / 2), (0.3, 0.3, FZ - DZ - 0.2), part="rope where the ladder was",
     alpha=0.5, when=("2.9", "2.10", "2.11", "2.12"))
slot("SET-43", (NEIGH[2][0] - 1, NEIGH[2][1] + 3.5, 0.8), (2.4, 11, 1.4), rot=(0, 0, 70), part="launch in the next pilings", when=("2.9", "2.11", "2.12"))
slot("SET-43", (NX + 40, NY - 32, 0.12), (3.0, 2.2, 0.35), part="a neighbour's landing, two houses down", when=("2.12",))
slot("FX-15", (NX - 1.6, DECK_S - 0.4, 0.0), (0.8, 0.8, 0.3), part="her open hand in the sea", when=("1.24", "2.11"))
slot("FX-36", (NX - HW / 2 + 0.4, DECK_S + 0.3, 0.0), (0.5, 0.5, 0.2), part="the straw bobbing at the stilt", when=("1.4",))
slot("FX-37", (NX, NY - 8, 0.5), (34, 30, 3), part="hunt swell round the stilts", alpha=0.08, when=("2.8x",))
slot("FX-28", (NX, NY - 8, 0.05), (60, 60, 0.1), part="the commanded flat water, 2.11", alpha=0.06, when=("2.11",))
slot("FX-16", (k1[0], k1[1], J.SHOULDER_Z + 14), (110, 30, 6), part="lanterns along the shoulders", alpha=0.08, when=("1.24",))

# ---------------------------------------------------------------------------- characters at the key beats
char("varun", "1.4", (BUCKET[0] - 1.0, BUCKET[1], ROOF), heading=90, pose="lie")
char("neela", "1.4", (BUCKET[0] - 0.3, BUCKET[1] + 0.9, ROOF), heading=180, pose="sit")
char("neela", "1.5", (TABLE[0] - 0.9, DECK_S + 0.2, DZ), heading=170, pose="sit")
char("varun", "1.5", (TABLE[0] + 0.9, DECK_S + 0.2, DZ), heading=110, pose="sit")
char("varun", "1.23", (NX - 1.6, NY + HD / 2 - 0.8, FZ + 0.75), heading=270, pose="lie")
char("neela", "1.23", (NX - 1.4, NY + 1.4, FZ), heading=0, pose="sit")
char("neela", "1.24", (NX - 1.6, DECK_S + 0.15, DZ), heading=185, pose="sit")
char("neela", "2.8", (HATCH[0] - 1.0, HATCH[1] - 1.0, DZ), heading=160)
char("varun", "2.8", (HATCH[0], HATCH[1], -0.05), heading=0, pose="lie", tag="varun_in_net_box")
char("shamsher", "2.8", (HATCH[0] + 0.2, HATCH[1] - 0.2, DZ), heading=-20)
char("hunter", "2.8", (HATCH[0] + 1.3, HATCH[1] - 0.5, DZ), heading=-60, tag="hunter_weapon")
char("hunter", "2.8", (NX - 2.0, DECK_S + 0.6, DZ), heading=30, tag="hunter_net_a")
char("hunter", "2.8", (NX - 0.6, DECK_S + 0.4, DZ), heading=10, tag="hunter_net_b")
char("bhairav", "2.8", ((BRIDGE[0][0] + BRIDGE[1][0]) / 2, (BRIDGE[0][1] + BRIDGE[1][1]) / 2, FZ + 0.15), heading=270)
char("bhairav", "2.11", (NX - 2.8, DECK_S + 1.3, DZ), heading=200, pose="sit")
char("neela", "2.11", (NX - 1.6, DECK_S + 0.15, DZ), heading=185, pose="sit", tag="neela_open_hand")
char("neighbour", "2.12", (NX + 34, NY - 28, -0.9), heading=120)
path("launches_2.8", [(NX - 140, NY - 120, 0.4), L1[:2] + (0.4,), (NX - 2, DECK_S - 1.5, 0.4)], m="path", r=0.4, step=4)
path("bhairav_2.8", [(NEIGH[0][0], NEIGH[0][1], FZ + 0.2), BRIDGE[1], BRIDGE[0], (NX + HW / 2 + 0.3, SOUTH - 0.8, FZ),
                     (HATCH[0] - 0.4, HATCH[1] - 0.9, DZ + 0.1)], m="path2", r=0.12, step=0.8)

# ---------------------------------------------------------------------------- cameras
plan("top", (NX + 4, NY - 10), 56, top=8,
     note="Plan (everything above 8 m hidden): house, low deck, landing, net hatch, neighbours and rope bridges.")
plan("section", (HATCH[0] - 0.3, NY - 6, 2.0), 20, side="west", depth=6.0,
     note="Cutaway through the net hatch, seen from the west: roof, porch at floor level, low deck a hand's height "
          "above the sea, Kiran's net box hanging half in it.")
shot("1.4_arrival", (NX + 4, DECK_S - 17, 1.3), (NX + 0.5, NY - 3, 3.2), 28,
     note="1.4: 'Neela's house: tin roof, stilts, blue door. A ladder runs from the landing up to a low deck, and another "
          "up to the roof.' From the skiff coming in to the landing; Varun flat on the roof.", char_labels=False)
shot("1.4_bucket", (BUCKET[0] + 4.5, BUCKET[1] - 5.0, ROOF + 2.6), (BUCKET[0] - 0.8, BUCKET[1] + 0.8, ROOF), 26,
     note="1.4: 'Varun lies flat on the roof with his head in a bucket of water... a reed straw pokes up over the rim.' "
          "Neela sits beside him on the hot tin; the roof post with the breath marks behind them.")
shot("1.5_breakfast", (NX + 3.6, DECK_S - 3.6, 1.1), (TABLE[0], TABLE[1] - 0.2, 0.45), 30,
     note="1.5: 'The low deck at the foot of the house, a hand's height above the water. A battered table... They sit "
          "with their feet in the sea.'", char_labels=False)
shot("1.5_right", (TABLE[0] - 0.6, DECK_S - 2.3, 0.95), (TABLE[0] - 0.9, DECK_S + 0.2, 0.85), 45,
     note="1.5: 'On \"right?\", hold on Neela. Nothing else moves.' Seated eye level, from the water.", labels=False,
     char_labels=False)
shot("1.23_hammock", (NX - 0.4, NY + 0.2, FZ + 1.1), (NX - 1.7, NY + HD / 2 - 0.8, FZ + 0.85), 30,
     note="1.23: 'Close, at hammock height: his face and her hand.' Lamp turned low; the shelf and the boat-names "
          "wall beside him.", bg=SKY_NIGHT, char_labels=False)
shot("1.24_wide", (NX + 34, NY - 58, 3.0), (NX - 50, NY + 10, 30), 22,
     note="1.24: 'Wide first: Neela small on the deck under the kings.' Kings black against the stars, festival "
          "lanterns along their shoulders.", bg=SKY_NIGHT,
     labels=False, char_labels=False)
shot("1.24_hand", (NX - 0.3, DECK_S - 1.9, 0.95), (NX - 1.5, DECK_S - 0.1, 0.3), 32,
     note="1.24: 'Then close on her hand in the water.' The water closes round her open fingers.", bg=SKY_NIGHT,
     char_labels=False)
shot("1.24_view", (NX - 1.6, DECK_S + 0.4, DZ + 1.0), (J.WHITE_SHIP[0], J.WHITE_SHIP[1], 12), 55,
     note="1.24: 'The white Mahanagar ship glowing at the Palm.' Neela's view west from the deck edge, under the first "
          "king's forearm, past the market hand. (The station's light sits high in the north-west sky.)", bg=SKY_NIGHT,
     labels=False, char_labels=False)
shot("2.8_launches", (NX + 2.4, SOUTH + 0.8, FZ + 1.55), (L1[0] + 6, L1[1], 0.5), 30,
     note="2.8: 'VARUN (at the window): There's lamps.' 'Two long launches come across the black water, one lamp each.'",
     bg=SKY_NIGHT, char_labels=False)
shot("2.8_shamsher", (HATCH[0] + 3.0, HATCH[1] + 0.8, DZ + 1.7), (HATCH[0] + 0.2, HATCH[1] - 0.2, DZ + 1.4), 40,
     note="2.8: 'Shamsher's face is lit by one lamp, side-on, visor up.' He stands on the boards over the hatch, "
          "Neela facing him with the knife.", bg=SKY_NIGHT, labels=False)
shot("2.8_hatch", (HATCH[0] - 0.45, HATCH[1] + 0.35, -0.15), (HATCH[0] + 0.25, HATCH[1] - 0.25, 3.0), 18,
     note="2.8: 'Varun never sees Shamsher's face: from inside the hatch he sees boots, water and lamplight through the "
          "boards.'", bg=SKY_NIGHT, labels=False, char_labels=False, hide_slots=("SET-10", "SET-11"))
shot("2.8_bhairav", (NX + 3.4, DECK_S + 0.4, DZ + 1.6), ((BRIDGE[0][0] + BRIDGE[1][0]) / 2, BRIDGE[0][1], FZ + 1.0), 30,
     note="2.8: 'Bhairav comes across the rope bridge from the next house: no cloak, blade already out.' Then down the "
          "roof ladder to the deck (green dots).", bg=SKY_NIGHT, also=("2.8x",))
shot("2.11_flat", (NX - 24, DECK_S - 26, 11), (NX + 1, NY - 9, 0), 26,
     note="2.11: 'On a command, a wide shot of the water around the house going flat, then Bhairav's eyes on her closed "
          "hand.'", bg=SKY_NIGHT, char_labels=False, labels=False)
shot("2.12_dawn", (NX + 48, NY - 50, 4), (NX + 10, NY - 16, 2), 30,
     note="2.12: 'A neighbour is up to his waist in the water, wading after his landing, which last night's swell carried "
          "two houses down.' Bhairav's launch tied at her deck.", bg=SKY_GOLD)

render_all()

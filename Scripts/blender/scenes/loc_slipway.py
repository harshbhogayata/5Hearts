"""Mohan's slipway, the ledge and Dhruv's winch boat (SET-16; BOAT-04, BOAT-05).

Scenes 1.12 (Mohan's slipway), 1.13 (Dhruv's winch boat and the carrier check), 1.14 (Mohan
follows Neela; leaving Varun), 2.1 (Mohan asleep at dawn) and 2.17 (the slipway lamp lit).

Layout: the ledge runs south from the foot of the market's water steps along the outside of the
cupped hand's little-finger side. The slipway is cut into the outside of the little finger and the
ledge runs straight across the top of it, so there is no way round. The slip falls west into the
water; a new bow sits on it, Mohan's stool at its eye, the apprentice's practice planks just south,
Kavi's gear laid out on the stone; Mohan's punt and Kavi's surprised boat tie up at the slip's foot.
Past the slipway, Dhruv's winch boat lies along the outside of the ring finger with its winch arm
over the outboard side and the yellow carrier hanging at deck height. The breakwater hull where
Tara jumps is in view to the south-west.

Run: python3 Scripts/blender/scenes/loc_slipway.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, KING_ARMS, SKY_DAY, SKY_GOLD, SKY_NIGHT, SLIPWAY_ANGLE, DHRUV_MOORING_ANGLE,  # noqa: E402
                          HARBOUR_HULLS, HULL_SIZE, arm, beam, begin, box, char, cyl, hulls, king_body, market_hand, palm,
                          path, plan, plank_bridge, polar, render_all, ships, shot, slot, sphere, third_king_hand, water,
                          seabed)

begin("slipway", "Mohan's slipway, the ledge and Dhruv's winch boat (SET-16)", sky=SKY_DAY, sun=(200, 45))
MC = J.MARKET_CENTER
R = J.MARKET_RADIUS

# ---------------------------------------------------------------------------- context
water(MC, 3000)
seabed(MC, (1400, 1400))
for name, (cx, cy) in J.KINGS.items():
    king_body(name, cx, cy, seed=len(name), houses=(name == "king2_middle"))
for k, chain in KING_ARMS.items():
    for side in ("left", "right"):
        arm(f"{k}_{side}", chain[side])
third_king_hand()
palm()
ships()
hulls()
mh = market_hand(stalls=True)
plank_bridge(mh["gate"])
box("revati_boat_massing", (mh["steps_foot"][0] - 4.5, mh["steps_foot"][1] + 3.0, 0.8), (3.6, 11, 1.6), M("hull"), C["massing"],
    rot=(0, 0, 45))

# a local frame at the slipway: 'along' runs south down the ledge, 'out' runs away from the hand
th = math.radians(SLIPWAY_ANGLE)
O = (math.cos(th), math.sin(th))
T = (-math.sin(th), math.cos(th))
SL = polar(MC, SLIPWAY_ANGLE, R + 4.2, 1.1)     # where the ledge crosses the top of the slip


def lp(along, out, z):
    return (SL[0] + T[0] * along + O[0] * out, SL[1] + T[1] * along + O[1] * out, z)


ROT = SLIPWAY_ANGLE - 90   # box rotation that lines local x up with 'along'... and y with 'out'
SLIP_LEN, SLIP_DROP = 13.0, 2.2
beam("slip_ramp", lp(0, 1.0, 1.0), lp(0, 1.0 + SLIP_LEN, 1.0 - SLIP_DROP), 5.0, 0.5, M("stone"))
for k in (-1, 1):
    beam("slip_rail", lp(k * 2.0, 1.0, 1.3), lp(k * 2.0, 1.0 + SLIP_LEN, 1.3 - SLIP_DROP), 0.25, 0.25, M("wood_dark"))
BOW = lp(0, 6.5, 2.0)                      # the new bow on the slip, bow toward the finger
beam("new_bow_hull", lp(0, 3.6, 1.9), lp(0, 9.6, 1.5), 2.0, 1.4, M("plank"))
cyl("slipway_lamp_post", lp(-3.2, 0.6, 2.6), 0.08, 3.0, M("wood_dark"), C["massing"], verts=6)
sphere("slipway_lamp", lp(-3.2, 0.6, 4.2), (0.35, 0.35, 0.45), M("lamp"), C["massing"])

# Dhruv's winch boat along the outside of the ring finger, winch arm over the outboard side
DA = math.radians(DHRUV_MOORING_ANGLE)
DO = (math.cos(DA), math.sin(DA))                   # outboard
DT = (-math.sin(DA), math.cos(DA))                  # along the hand, toward the bow
DH = (math.degrees(math.atan2(DT[0], DT[1]))) % 360  # compass heading of the bow
DC = polar(MC, DHRUV_MOORING_ANGLE, R + 9.5, 0.4)


def dp(fwd, out, z):
    return (DC[0] + DT[0] * fwd + DO[0] * out, DC[1] + DT[1] * fwd + DO[1] * out, z)


beam("winch_boat_hull", dp(-8, 0, 0.4), dp(8, 0, 0.4), 5.0, 2.2, M("hull"))
beam("winch_boat_wheelhouse", dp(-5.5, 0, 2.4), dp(-3.0, 0, 2.4), 2.6, 1.8, M("wood"))
cyl("winch_post", dp(1.5, 1.2, 3.5), 0.3, 5.0, M("dark"), C["massing"], verts=8)
beam("winch_arm", dp(1.5, 1.2, 5.8), dp(1.5, 5.2, 5.6), 0.35, 0.35, M("dark"))
CARRIER = dp(1.5, 5.0, 2.6)
box("carrier_cage", CARRIER, (2.2, 2.2, 2.4), M("yellow"), C["massing"])
beam("carrier_cable", (CARRIER[0], CARRIER[1], 3.8), (CARRIER[0], CARRIER[1], 5.6), 0.05, 0.05, M("dark"))
DECK = 1.5
TARA_HULL = HARBOUR_HULLS[1]

# ---------------------------------------------------------------------------- slots
slot("SET-16", lp(0, 6.0, 0.6), (5.6, 14.0, 2.6), rot=(0, 0, SLIPWAY_ANGLE + 90), part="slipway cut into the little finger")
for i in range(len(mh["ledge"]) - 1):
    a, b = mh["ledge"][i], mh["ledge"][i + 1]
    slot("SET-16", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.1), (2.0, math.dist(a[:2], b[:2]), 0.7),
         rot=(0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90), part="the ledge: no way round" if i == 2 else "",
         label=(i == 2))
slot("PROP-35", (BOW[0], BOW[1], 2.0), (2.2, 6.2, 1.6), rot=(0, 0, SLIPWAY_ANGLE + 90), part="a new bow with a wet eye")
slot("BOAT-19", lp(0.9, 4.0, 2.4), (0.05, 0.5, 0.35), rot=(0, 0, SLIPWAY_ANGLE + 90), part="the matched new pair")
slot("PROP-35", lp(1.6, 3.3, 1.35), (0.5, 0.5, 0.55), part="Mohan's stool, paint pots, brushes")
slot("PROP-35", lp(4.5, 1.0, 1.6), (1.4, 0.3, 1.0), rot=(0, 0, ROT), part="the apprentice's practice planks")
slot("BOAT-19", lp(4.5, 0.85, 1.6), (1.2, 0.05, 0.5), rot=(0, 0, ROT), part="practice eyes, none matching")
slot("PROP-36", lp(-1.8, -0.3, 1.45), (1.2, 0.8, 0.1), part="Kavi's gear laid out like Neela's")
slot("SET-16", lp(-3.2, 0.6, 3.1), (0.5, 0.5, 3.4), part="the slipway lamp")
slot("SET-44", lp(-3.2, 0.6, 4.2), (0.6, 0.6, 0.6), part="the lamp lit", when=("2.17",))
slot("BOAT-07", lp(3.4, 10.5, 0.3), (1.8, 5.0, 0.6), rot=(0, 0, SLIPWAY_ANGLE + 90), part="Mohan's work punt")
slot("BOAT-02", lp(-3.0, 11.0, 0.3), (1.4, 4.0, 0.7), rot=(0, 0, SLIPWAY_ANGLE + 90), part="Kavi's surprised boat")
for i, (al, ou) in enumerate(((7.0, 9.0), (-6.5, 7.0), (9.5, 13.0))):
    slot("BOAT-18", lp(al, ou, 0.4), (1.8, 6.0, 0.9), rot=(0, 0, SLIPWAY_ANGLE + 90 + i * 15), part="every boat with new eyes",
         when=("2.1",))
slot("BOAT-04", dp(0, 0, 1.3), (5.2, 16.4, 3.6), rot=(0, 0, -DH), part="moored past the slipway")
slot("PROP-38", dp(1.5, 3.0, 4.8), (1.0, 4.6, 2.6), rot=(0, 0, -DH + 90), part="winch arm and cable")
slot("PROP-38", dp(-1.0, -1.2, DECK + 0.3), (1.0, 1.0, 0.5), part="coils of new line; the signal line")
slot("BOAT-05", CARRIER, (2.3, 2.3, 2.5), part="yellow cage, new ballast plates under it")
slot("BOAT-05", (CARRIER[0], CARRIER[1], 4.15), (1.5, 1.1, 0.7), part="the sealed dry box at the top")
slot("PROP-37", (CARRIER[0], CARRIER[1], 4.55), (0.4, 0.4, 0.3), part="the emergency hood, clipped in the lid")
slot("SET-07", (TARA_HULL[0], TARA_HULL[1], 1.5), (HULL_SIZE[0] + 1, HULL_SIZE[1] + 1, HULL_SIZE[2] + 1),
     rot=(0, 0, TARA_HULL[2]), part="the breakwater hull where Tara keeps score")
slot("PROP-24", lp(-0.8, 2.6, 2.6), (0.2, 0.05, 0.1), part="Kavi's fan of white notes (if gave)", when=("1.12",))

# ---------------------------------------------------------------------------- characters
char("mohan", "1.12", lp(1.6, 3.3, 1.0), heading=(90 - SLIPWAY_ANGLE + 180) % 360 - 60, pose="sit")
char("kavi", "1.12", lp(-0.6, 2.6, 1.0), heading=(90 - SLIPWAY_ANGLE) % 360 + 120)
char("apprentice", "1.12", lp(4.6, 1.8, 1.1), heading=(90 - SLIPWAY_ANGLE + 180) % 360, pose="sit")
char("varun", "1.12", lp(-3.0, 8.6, 1.0), heading=(90 - SLIPWAY_ANGLE) % 360, tag="varun_at_the_surprised_boat")
char("neela", "1.12", lp(-1.0, -0.2, 1.1), heading=(90 - SLIPWAY_ANGLE + 90) % 360)
char("dhruv", "1.13", dp(-1.0, 0.8, DECK), heading=DH + 60)
char("neela", "1.13", dp(1.5, 2.0, DECK), heading=(DH + 90) % 360, tag="neela_checking_the_carrier")
char("varun", "1.13", dp(2.8, 1.4, DECK), heading=(DH + 120) % 360, tag="varun_circling")
char("jaya", "1.13", dp(-3.0, -1.2, DECK), heading=DH + 180)
char("jaya_brother", "1.13", dp(-4.2, 0.6, DECK), heading=DH + 140, pose="sit")
char("kavi", "1.13", dp(4.5, -0.8, DECK), heading=DH, pose="crouch", tag="kavi_coiling_line")
char("neela", "1.14", lp(8.0, -0.2, 1.1), heading=(90 - SLIPWAY_ANGLE + 90) % 360 + 180)
char("mohan", "1.14", lp(10.0, -0.2, 1.1), heading=(90 - SLIPWAY_ANGLE + 90) % 360 + 180, tag="mohan_brush_in_hand")
char("tara", "1.14", (TARA_HULL[0] + 6, TARA_HULL[1] + 1, 3.0), heading=40, tag="tara_on_the_hull")
char("varun", "1.14", (TARA_HULL[0] + 3, TARA_HULL[1] + 1.5, 3.0), heading=40, tag="varun_on_the_hull")
char("mohan", "2.1", lp(1.6, 3.3, 1.0), heading=(90 - SLIPWAY_ANGLE + 180) % 360 - 60, pose="sit", tag="mohan_asleep")
char("neela", "2.1", lp(-6.0, -0.2, 1.1), heading=(90 - SLIPWAY_ANGLE + 90) % 360, tag="neela_passing")
char("varun", "2.1", lp(-6.6, 0.4, 1.1), heading=(90 - SLIPWAY_ANGLE + 90) % 360, tag="varun_passing")
char("mohan", "2.17", lp(1.6, 3.3, 1.0), heading=(90 - SLIPWAY_ANGLE + 180) % 360 - 60, pose="sit", tag="mohan_lifts_his_brush")
path("ledge_walk", [mh["steps_foot"][:2] + (1.5,), lp(0, 0, 1.5), dp(0, -3.2, 1.5)], r=0.12, step=1.5,
     when=("1.12", "1.14"))

# ---------------------------------------------------------------------------- cameras
plan("top", (SL[0] + 2, SL[1] - 6), 70, top=8, note="Plan: the ledge from the water steps south along the little-finger "
     "side, across the top of the slipway, to Dhruv's winch boat outside the ring finger; the punt and Kavi's boat at the "
     "slip's foot.")
shot("1.12_walkthrough", lp(-9.0, 22.0, 3.6), lp(1.0, 2.0, 1.6), 30,
     note="1.12: 'A slipway cut into the outside of the cupped hand's little finger... the ledge from Revati's boat runs "
          "straight through the slipway; there's no way round it.'", char_labels=False)
shot("1.12_eye", lp(5.0, 2.0, 3.0), lp(0.8, 3.6, 1.9), 30,
     note="1.12: 'Mohan sits on a stool painting an eye on someone's new bow with a fine brush, tongue between his "
          "teeth.' Kavi beside him handing brushes.", labels=False)
shot("1.12_surprised_boat", lp(-1.8, 13.5, 0.9), lp(-3.0, 8.6, 1.9), 30,
     note="1.12: 'Varun leans down and looks the boat in its higher eye. It looks back.' From the water, past the "
          "surprised boat's bow.", labels=False, char_labels=False)
shot("1.12_apprentice", lp(2.0, 3.8, 2.6), lp(4.6, 1.2, 1.7), 30,
     note="1.12: 'Off to one side, Mohan's apprentice, a boy of about twelve, paints practice eyes on scrap planks. None "
          "of them match.'", char_labels=False)
shot("1.13_carrier", dp(-3.8, 2.4, DECK + 2.0), (CARRIER[0], CARRIER[1], 3.2), 28,
     note="1.13: 'From the arm hangs the cargo carrier, a heavy yellow cage... lowered to deck height. At its top is a "
          "sealed dry box with a hinged lid.' Neela checks it; Varun circles it.", char_labels=False)
shot("1.13_offer", dp(4.0, 3.6, DECK + 1.6), dp(-1.0, 0.6, DECK + 1.4), 32,
     note="1.13: 'Dhruv turns to Neela properly.' Jaya checking her seals and her brother eating behind them.",
     char_labels=False)
shot("1.13_palm_look", dp(-6.5, 1.4, DECK + 1.8), (J.PALM_CENTER[0] + 11, J.PALM_CENTER[1] + 7, 1.5), 40,
     note="1.13: 'Neela looks back toward the Palm, where the table stands empty now.'", labels=False, char_labels=False)
MO = lp(10.0, -0.2, 1.1)
HD = math.atan2(TARA_HULL[1] - MO[1], TARA_HULL[0] - MO[0])
shot("1.14_ledge", (MO[0] - math.cos(HD) * 2.2 + math.sin(HD) * 1.0, MO[1] - math.sin(HD) * 2.2 - math.cos(HD) * 1.0, 3.0),
     (TARA_HULL[0], TARA_HULL[1], 2.0), 24,
     note="1.14: 'Mohan has followed Neela along the ledge, his brush still in his hand... He looks over at Varun, out on "
          "the hull with Tara.'", char_labels=False)
shot("2.1_asleep", lp(-4.5, 13.0, 4.2), lp(1.4, 3.3, 1.5), 30, bg=SKY_GOLD,
     note="2.1: 'On the slipway under the market, Mohan is asleep on his stool, brush still in his hand. Every boat around "
          "him has new eyes, still wet.'", char_labels=False)
shot("2.17_lamp", lp(-12.0, 16.0, 3.0), lp(-2.0, 1.0, 2.5), 30, bg=SKY_NIGHT,
     note="2.17: 'Mohan's slipway lamp is lit.' Mohan paints and lifts his brush.", char_labels=False)

render_all()

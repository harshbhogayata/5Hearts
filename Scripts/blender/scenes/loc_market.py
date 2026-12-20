"""The plank bridge, the market gate and the market in the cupped hand (SET-13, SET-14).

Scenes 1.8 (the market gate), 1.9 (the salvage buyer), 1.10 (around the market, optional) and the
market's part in 2.13 and 2.17. The market is the middle king's cupped left hand at the waterline:
a stone bowl 60 m across with its floor at MARKET_FLOOR_Z, the fingers curling up round it.

Layout (finger order: see MARKET_FINGERS in scene_common.py, a proposal):
- the plank bridge runs from the Palm's thumb to the gate landing at the heel of the hand, just west
  of the wrist; two soldiers stand at its market end, the poster wall is the wrist's west face;
- the water steps run down north-west from the landing (Gopal's boat ties up at their foot, and
  Revati's boat: see loc_market_steps.py);
- inside: the salvage buyer, the rice seller, lamp oil and sweet tea just inside the gate; the
  plaza steps in the middle; the divers' table under the middle finger (south); the band platform
  up the index finger (south-east); the tide board at the base of the thumb (east); the far-side
  water steps and the ferry raft outside, between thumb and index.

Run: python3 Scripts/blender/scenes/loc_market.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, KING_ARMS, SKY_DAY, MARKET_FINGERS, arm, beam, begin, box, char, crowd, cyl,  # noqa: E402
                          hulls, king_body, market_hand, palm, plank_bridge, polar, path, plan, render_all, ships, shot,
                          slot, section_water, sphere, third_king_hand, water, seabed, neela_house_massing)

begin("market", "Plank bridge, market gate and the market (SET-13, SET-14)", sky=SKY_DAY, sun=(120, 40))
rnd = random.Random(14)
MC = J.MARKET_CENTER
FZ = J.MARKET_FLOOR_Z

# ---------------------------------------------------------------------------- context
water(MC, 3000)
seabed(MC, (1400, 1400))
section_water((MC[0], MC[1] + 30), (0.5, 120), J.CITY_Z)
for name, (cx, cy) in J.KINGS.items():
    king_body(name, cx, cy, seed=len(name), houses=(name == "king2_middle"))
for k, chain in KING_ARMS.items():
    for side in ("left", "right"):
        arm(f"{k}_{side}", chain[side])
third_king_hand()
palm()
ships()
hulls()
neela_house_massing()
NAMED = [polar(MC, a, r) for a, r in ((140, 20.5), (156, 20.5), (170, 20.0), (104, 20.0), (-150, 20.5))]
CAMS = [(MC[0] + 6, MC[1] - 2), (MC[0] - 4.5, MC[1] + 7.5), polar(MC, -80, 21)[:2], polar(MC, 13, 25.5)[:2],
        polar(MC, 140, 20.5)[:2]]
mh = market_hand(stalls=True, keep_clear=[(p[0], p[1], 4.5) for p in NAMED] + [(c[0], c[1], 6.0) for c in CAMS])
BA, BB = plank_bridge(mh["gate"])
G = mh["gate"]
F = mh["fingers"]
box("revati_boat_massing", (mh["steps_foot"][0] - 4.5, mh["steps_foot"][1] + 3.0, 0.8), (3.6, 11, 1.6), M("hull"), C["massing"])

# ---------------------------------------------------------------------------- the market's furniture (massing)
WALL = (J.MARKET_WRIST[0] - 7.9, J.MARKET_WRIST[1] - 1.6, FZ + 1.7)      # against the wrist's west face, whitewashed
box("poster_wall", WALL, (0.5, 6.5, 3.4), M("white"), C["massing"])
for i in range(4):  # the plaza steps, where kids fold lanterns
    box(f"plaza_step{i}", (MC[0], MC[1], FZ + 0.18 + i * 0.35), (10 - 2 * i, 10 - 2 * i, 0.35), M("stone"), C["massing"])
BAND = polar(MC, MARKET_FINGERS["index"], 25.0, FZ + 7.5)   # on the inside of the index finger, under its curl
box("band_platform", BAND, (6, 5, 0.4), M("plank"), C["massing"], rot=(0, 0, MARKET_FINGERS["index"]))
BAND_STAIR_FOOT = polar(MC, MARKET_FINGERS["index"] + 12, 15, FZ)
beam("band_stair", BAND_STAIR_FOOT, polar(MC, MARKET_FINGERS["index"] + 6, 23.5, BAND[2]), 1.4, 0.3, M("plank"))
DIVERS = polar(MC, MARKET_FINGERS["middle"], 21, FZ)
box("divers_table", (DIVERS[0], DIVERS[1], FZ + 0.4), (3.0, 1.0, 0.8), M("wood_dark"), C["massing"])
box("divers_awning", (DIVERS[0], DIVERS[1], FZ + 2.6), (5.0, 3.5, 0.12), M("cloth2"), C["massing"])
TIDE = polar(MC, MARKET_FINGERS["thumb"] - 2, 25.5, FZ)
box("tide_board", (TIDE[0], TIDE[1], FZ + 1.1), (0.12, 1.3, 1.0), M("dark"), C["massing"], rot=(0, 0, 15))
BUYER = polar(MC, 140, 20.5, FZ)
RICE = polar(MC, 156, 20.5, FZ)
OIL = polar(MC, 170, 20.0, FZ)
TEA = polar(MC, 104, 20.0, FZ)
FRY = polar(MC, -150, 20.5, FZ)
for name, p, col in (("buyer", BUYER, "cloth"), ("rice", RICE, "cloth3"), ("oil", OIL, "cloth2"), ("tea", TEA, "cloth"),
                     ("fry", FRY, "cloth3")):
    box(f"{name}_stall", (p[0], p[1], FZ + 0.5), (2.4, 1.2, 1.0), M("wood"), C["massing"])
    box(f"{name}_awning", (p[0], p[1], FZ + 2.5), (3.4, 2.6, 0.12), M(col), C["massing"])
RAFT = (mh["ferry_foot"][0] + 3.0, mh["ferry_foot"][1] - 1.0, 0.25)

# ---------------------------------------------------------------------------- slots
bl = math.dist(BA[:2], BB[:2])
brot = math.degrees(math.atan2(BB[1] - BA[1], BB[0] - BA[0]))
slot("SET-13", tuple((a + b) / 2 for a, b in zip(BA, BB)), (bl, 2.4, 1.2), rot=(0, 0, brot), part="plank bridge from the Palm's thumb")
slot("SET-13", (G[0], G[1], FZ - 0.5), (9.2, 8.2, 1.4), rot=(0, 0, 120), part="the market gate landing on the wrist")
slot("SET-14", (MC[0], MC[1], FZ + 6), (64, 64, 18), part="market floor in the cupped hand, climbing the fingers")
slot("SET-14", BAND, (6.2, 5.2, 3.0), part="band platform up the first finger")
slot("SET-14", (MC[0], MC[1], FZ + 0.7), (10.2, 10.2, 1.4), part="plaza steps")
slot("PROP-23", (WALL[0] - 0.35, WALL[1], WALL[2]), (0.2, 6.4, 3.2), part="posters; NOT ONE COIL under the whitewash")
GOPAL = (mh["steps_foot"][0] + 4.8, mh["steps_foot"][1] + 4.6, 0.6)
slot("BOAT-06", GOPAL, (3.0, 9.0, 3.0), rot=(0, 0, 45), part="at the water steps, striped awning")
slot("PROP-25", (GOPAL[0] + 0.6, GOPAL[1] - 0.8, 1.5), (1.6, 2.6, 0.9), rot=(0, 0, 45), part="fish crates; Varun in the third")
slot("CRE-05", (GOPAL[0] + 1.2, GOPAL[1] - 1.6, 2.1), (0.3, 0.3, 0.2), part="crab on the third crate's lid")
slot("PROP-24", (GOPAL[0] - 0.5, GOPAL[1] + 0.3, 2.3), (0.16, 0.02, 0.08), part="a white note held to the light")
slot("PROP-26", (BUYER[0], BUYER[1], FZ + 1.3), (3.5, 2.8, 2.6), part="awning, scales, scratch pick")
slot("PROP-17", (BUYER[0] - 2.4, BUYER[1] + 1.0, FZ + 0.4), (1.4, 1.0, 0.8), part="crates with the station's mark")
slot("PROP-24", (BUYER[0] + 0.3, BUYER[1] - 0.2, FZ + 1.05), (0.16, 0.08, 0.02), part="notes counted out", when=("1.9",))
slot("PROP-02", (BUYER[0] - 0.3, BUYER[1] - 0.2, FZ + 1.15), (0.6, 0.6, 0.3), part="her coil on the scales", when=("1.9",))
slot("PROP-27", (RICE[0], RICE[1], FZ + 1.3), (3.5, 2.8, 2.6), part="rice sacks, chalked prices")
slot("PROP-27", (OIL[0], OIL[1], FZ + 1.3), (3.5, 2.8, 2.6), part="jars of lamp oil")
slot("PROP-27", (TEA[0], TEA[1], FZ + 1.3), (3.5, 2.8, 2.6), part="sweet-tea stall")
slot("PROP-27", (FRY[0], FRY[1], FZ + 1.3), (3.5, 2.8, 2.6), part="fry stall: honey-dough twists, sprats")
slot("PROP-28", (TIDE[0], TIDE[1], FZ + 1.1), (0.3, 1.4, 1.1), rot=(0, 0, 15), part="TURN: SUNDOWN, and '-20'")
for i, a in enumerate((128, 175, -120, 40)):
    p = polar(MC, a, 26, FZ)
    slot("PROP-29", (p[0], p[1], FZ + 0.6), (1.6, 1.6, 1.2), part="lanterns stacked for tomorrow")
slot("PROP-29", (MC[0] + 2, MC[1] - 3, FZ + 1.5), (1.4, 1.0, 0.3), part="lanterns being folded")
slot("PROP-30", (BAND[0], BAND[1], BAND[2] + 0.8), (4, 3, 1.4), part="small trumpet, drum, five-piece band")
slot("PROP-31", (DIVERS[0], DIVERS[1], FZ + 1.0), (3.2, 1.6, 0.6), part="fins and line under the awning")
slot("BOAT-14", RAFT, (3.0, 5.0, 0.5), rot=(0, 0, -8), part="tied at the far-side steps")
slot("SET-40", (MC[0], MC[1], FZ + 3), (58, 58, 8), part="lanterns everywhere, stages hammered", alpha=0.05,
     when=("1.8", "1.9", "1.10"))

# ---------------------------------------------------------------------------- characters
MID = tuple((a + b) / 2 for a, b in zip(BA, BB))
char("neela", "1.8", (MID[0], MID[1] - 0.4, MID[2] + 0.12), heading=80)
char("varun", "1.8", (MID[0] + 0.3, MID[1] + 0.45, MID[2] + 0.12), heading=80)
for i, dy in enumerate((-1.6, 1.6)):
    char("guard", "1.8", (BB[0] + 1.6, BB[1] + dy, FZ), heading=250, tag=f"guard{i}_at_the_bridge")
char("gopal", "1.8", (GOPAL[0] - 0.6, GOPAL[1] + 0.8, 1.2), heading=200)
char("diver", "1.8", (WALL[0] - 2.2, WALL[1] - 1.2, FZ), heading=90, tag="diver_at_the_poster")
char("diver", "1.8", (WALL[0] - 2.4, WALL[1] + 0.6, FZ), heading=100, tag="second_diver_at_the_poster")
char("woman", "1.8", (mh["steps_top"][0] - 2.0, mh["steps_top"][1] + 2.5, 1.9), heading=135, tag="woman_with_a_basket")
char("woman", "1.8", (mh["steps_top"][0] - 2.6, mh["steps_top"][1] + 1.7, 1.7), heading=135, tag="her_friend")
char("neela", "1.9", (BUYER[0] + 1.4, BUYER[1] - 1.4, FZ), heading=300)
char("varun", "1.9", (BUYER[0] + 2.0, BUYER[1] - 0.6, FZ), heading=280)
char("buyer", "1.9", (BUYER[0] - 0.8, BUYER[1] + 0.4, FZ), heading=120)
char("rice_seller", "1.9", (RICE[0] - 0.6, RICE[1] + 0.6, FZ), heading=120)
for i in range(5):
    char("trumpet" if i == 0 else "band", "1.10", (BAND[0] - 2 + i, BAND[1] + (i % 2) * 1.0, BAND[2] + 0.2), heading=300,
         tag="trumpet" if i == 0 else f"band{i}")
char("lantern_girl", "1.10", (MC[0] + 1.0, MC[1] + 3.2, FZ + 0.7), heading=330, pose="sit")
for i in range(4):
    char("kid", "1.10", (MC[0] - 3 + i * 1.6, MC[1] + 4.3, FZ + 0.35), heading=0, pose="sit", tag=f"kid{i}_folding")
for i in range(3):
    char("diver", "1.10", (DIVERS[0] - 1 + i, DIVERS[1] + 0.9, FZ), heading=180, pose="sit", tag=f"diver{i}_at_the_table")
char("old_man", "1.10", (TIDE[0] - 1.6, TIDE[1] - 1.2, FZ), heading=70)
char("ferry_woman", "1.10", (RAFT[0], RAFT[1], 0.5), heading=270)
char("neela", "1.10", (MC[0] - 2.0, MC[1] + 7.0, FZ), heading=180, tag="neela_wandering")
crowd("1.9", (MC[0] - 6, MC[1] + 6), 14, (20, 16), FZ, seed=9)
crowd("1.10", (MC[0] + 4, MC[1] - 4), 16, (30, 26), FZ, seed=10)

# ---------------------------------------------------------------------------- cameras
plan("top", (MC[0] - 28, MC[1] + 6), 120, top=12, note="Plan: the plank bridge from the Palm's thumb to the gate "
     "landing, the poster wall on the wrist, the water steps down north-west, the stalls, the plaza steps, the divers' "
     "table under the middle finger, the band up the index finger, the tide board at the thumb, the far steps.")
plan("section", (MC[0], MC[1] + 2, 6), 90, side="south", depth=40, labels=False,
     note="Cutaway from the south through the bowl: market floor at 3 m, the fingers curling up to about 22 m, the "
          "band platform on the index finger, the wrist and the king's chest behind.")
shot("1.8_gate_wide", (BA[0] - 2.0, BA[1] - 2.5, 3.9), (G[0] + 2, G[1], 7.0), 28,
     note="1.8: 'The plank bridge from the Palm lands on the middle king's stone wrist, where the market begins. Two of "
          "the king's soldiers stand at the market end... Above, the market climbs the cupped hand's stone fingers.'",
     char_labels=False)
shot("1.8_bridge", (MID[0] - 5.5, MID[1] - 1.8, 4.2), (BB[0] + 1.6, BB[1], 3.9), 40,
     note="1.8: 'Halfway across the plank bridge... straight at the two soldiers at the end of the bridge.' 'Both closed "
          "helmets turn toward them.'", char_labels=False)
shot("1.8_posters", (WALL[0] - 6.0, WALL[1] - 2.5, FZ + 1.7), (WALL[0], WALL[1], WALL[2]), 30,
     note="1.8: 'The poster wall. New posters, bright: CHANCELLOR VASUNDHARA... Beside them, older ones, rain-stained'; "
          "'NOT ONE COIL' ghosting through whitewash. Two divers in front of it.", char_labels=False)
shot("1.8_third_crate", (mh["steps_top"][0] - 0.5, mh["steps_top"][1] + 0.5, FZ + 1.5), (GOPAL[0], GOPAL[1], 1.4), 30,
     note="1.8: 'Below it, at the water steps, Gopal's fish boat: a striped awning, empty fish crates stacked on deck, "
          "and the crab's bucket on the gunwale.' 'The third crate on Gopal's deck has the crab sitting on its lid.'")
shot("1.9_buyer", (BUYER[0] + 6.5, BUYER[1] - 4.5, FZ + 1.8), (BUYER[0] - 0.5, BUYER[1] + 0.5, FZ + 1.0), 30,
     note="1.9: 'Under an awning, the salvage buyer: narrow, sour, a scratch pick tucked behind one ear, a set of scales, "
          "and crates stamped with the white-and-gold mark... Next to the buyer, the rice seller.'")
shot("1.10_band", (MC[0] + 6, MC[1] - 2, FZ + 1.8), (BAND[0], BAND[1], BAND[2] + 1.2), 30,
     note="1.10: 'climb the steps up the first finger to the band's platform, under the lanterns. Five musicians. The "
          "trumpet player is a big man with a small trumpet.'", char_labels=False)
shot("1.10_lanterns", (MC[0] - 4.5, MC[1] + 7.5, FZ + 1.7), (MC[0] + 0.5, MC[1] - 3.0, FZ + 0.6), 30,
     note="1.10: 'Varun runs to the kids folding paper fish lanterns on the plaza steps.' 'It's a sock.'",
     char_labels=False)
shot("1.10_divers", (DIVERS[0] - 3.0, DIVERS[1] + 6.5, FZ + 1.7), (DIVERS[0] + 2.0, DIVERS[1] - 8.0, 1.0), 28,
     note="1.10: 'walk under the awning beneath the middle finger, where three divers sit repairing fins and splicing "
          "line.' Neela looks past them at the water.", char_labels=False)
shot("1.10_tide_board", (TIDE[0] - 6.0, TIDE[1] - 3.0, FZ + 1.7), (TIDE[0], TIDE[1], FZ + 1.1), 32,
     note="1.10: 'walk past the slate at the base of the thumb, where the harbourmaster chalks the day's turn. Someone "
          "has chalked TURN: SUNDOWN.'")
shot("1.10_ferry", (mh["ferry_foot"][0] - 9.0, mh["ferry_foot"][1] + 2.5, FZ + 1.8), (RAFT[0], RAFT[1], 0.4), 28,
     note="1.10: 'go to the water steps on the far side of the hand, where she ties up her raft.'")

render_all()

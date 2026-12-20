"""The descent column and the Gate (SET-26, SET-23; with SET-21/22/24/25/27/28).

Scenes 1.16 (going down), 1.17 (the halls), 1.18 (the eye and the rise) and 1.20 (the surface at
sunset). The spire site of 2.15 is over the same rim.

PROPOSAL (differs from the scale model): the script sinks Neela beside one vertical cable past
drowned towers, then palace domes, then the dark, then the top of the Gate. The scale model puts
the Gate 900 m out on the abyss floor (GATE_Y), with only open water above it. Here the cable drops
just off the abyss's south rim: tower stumps stand on the rim lip (one breaks the surface, as 2.15
needs), palace domes and walls sit on the lip and on a ledge of the cliff, the cliff falls sheer
into the dark, and the Gate stands at the cliff's foot (GATE_Y_PROPOSED, 60 m past ABYSS_Y).

The Gate is drawn as a stepped gateway, its tiers carved as waves (rulebook, Jaladhi): 200 m tall, its carved front face vertical
and facing the cliff across a narrow canyon, its back stepping in as it rises. Part of its roof has
fallen in at the top; the carrier's cable runs down that shaft into the last hall, beside the
altar, whose back wall is broken open onto the abyss floor and the first kings' city, where the
god lies. The Gate is one door in a wall that runs east and west for miles.

Run: python3 Scripts/blender/scenes/loc_descent_gate.py [--fast] [--only <shot>] [--norender]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import (C, J, M, SKY_GOLD, SKY_DUSK, SEA_SHALLOW, SEA_MID, SEA_DEEP, SEA_BLACK, GATE_Y_PROPOSED,  # noqa: E402
                          RIM_Z, beam, begin, box, char, cyl, limb, path, plan, render_all, section_water, shot, slot,
                          sphere, water, seabed)

begin("descent_gate", "The descent column and the Gate (SET-26, SET-23)", sky=SKY_GOLD, sun=(260, 8))
rnd = random.Random(26)

CLIFF = J.ABYSS_Y                       # the abyss's south wall, a vertical face from the rim down to the floor
FLOOR = J.ABYSS_Z
FRONT = CLIFF + 12.0                    # the Gate's carved front face: a 12 m canyon between it and the cliff
DEPTH, WIDTH, GH = 60.0, 160.0, J.GATE_H
TOP = FLOOR + GH
CABLE = (0.0, FRONT + 24.0)             # the carrier's cable: just off the rim, down through the fallen roof
ARCH_W, ARCH_H = 20.0, 45.0

# ---------------------------------------------------------------------------- water, rim, cliff, floor
water((0, CLIFF), 4000)
section_water((-58, CLIFF + 300), (0.5, 1800), FLOOR)
for name, c, sz in (("rock", (CLIFF - 400, (RIM_Z + FLOOR - 50) / 2), (800, RIM_Z - FLOOR + 50)),  # ground, for the section
                    ("floor", (CLIFF + 700, FLOOR - 25), (1400, 50))):
    box("section_ground_" + name, (-60, c[0], c[1]), (1.0, sz[0], sz[1]), M("ruin"), C["section_only"])
slope_len = 600
box("rim_slope", (0, CLIFF - slope_len / 2, RIM_Z - 40), (3000, slope_len, 80), M("ruin"), C["massing"])
seabed((0, CLIFF - 2600), (3000, 3400), z=RIM_Z + 30, m="ruin", name="slope_beyond")
box("cliff", (0, CLIFF - 30, (RIM_Z + FLOOR) / 2 - 20), (3000, 60, RIM_Z - FLOOR + 40), M("ruin"), C["massing"])
box("cliff_ledge", (12, CLIFF + 8, -112), (60, 16, 6), M("ruin"), C["massing"])
seabed((0, CLIFF + 1500), (3000, 3000), z=FLOOR, m="ruin", name="abyss_floor")

# the towers layer: modern towers standing on the rim lip, one a stump breaking the surface
TOWERS = [("tower_a", (-34, CLIFF - 22), 28, -12, 4), ("tower_b", (38, CLIFF - 30), 24, 16, -3),
          ("tower_c", (6, CLIFF - 48), 30, -26, 2)]
for name, (x, y), w, top, tilt in TOWERS:
    box(name, (x, y, (RIM_Z + top) / 2), (w, w, top - RIM_Z), M("tower"), C["massing"], rot=(tilt, 0, 12))
    for k in range(int((top - RIM_Z) / 4)):
        if k % 2 == 0:
            box(name + "_floorline", (x, y, RIM_Z + k * 4 + 2), (w + 0.4, w + 0.4, 0.4), M("glass"), C["massing"],
                rot=(tilt, 0, 12))
# the domes layer: the old palace on the rim lip and on the cliff's ledge
DOMES = [((-22, CLIFF - 14), 26, RIM_Z), ((30, CLIFF - 6), 22, RIM_Z), ((12, CLIFF + 8), 20, -109)]
for i, ((x, y), d, base) in enumerate(DOMES):
    box(f"palace_drum{i}", (x, y, base + 4), (d * 0.9, d * 0.9, 8), M("stone_deep"), C["massing"])
    sphere(f"palace_dome{i}", (x, y, base + 8), (d, d, d * 0.8), M("stone_deep"), C["massing"])
box("palace_wall", (-5, CLIFF - 3, RIM_Z + 14), (90, 4, 28), M("stone_deep"), C["massing"])
for k in range(5):
    box("carved_balcony", (-40 + k * 20, CLIFF + 2, -128), (10, 4, 1.2), M("carved"), C["massing"])

# ---------------------------------------------------------------------------- the Gate: a stepped gate tower
G = C["kings"]
TIERS = 8
for i in range(TIERS):
    z0 = FLOOR + i * GH / TIERS
    h = GH / TIERS
    w = WIDTH - i * 11
    d = DEPTH - i * 3.8
    cz = z0 + h / 2
    t = 8.0
    if i < 2:   # the arch through the front at the bottom
        side = (w - ARCH_W) / 2
        for sgn in (-1, 1):
            box(f"gate_front_{i}", (sgn * (ARCH_W / 2 + side / 2), FRONT + t / 2, cz), (side, t, h), M("carved"), G)
    else:
        box(f"gate_front_{i}", (0, FRONT + t / 2, cz), (w, t, h), M("carved"), G)
    if i == 0:  # the broken back wall of the last hall
        side = (w - 30) / 2
        for sgn in (-1, 1):
            box(f"gate_back_{i}", (sgn * (15 + side / 2), FRONT + d - t / 2, cz), (side, t, h), M("carved"), G)
    else:
        box(f"gate_back_{i}", (0, FRONT + d - t / 2, cz), (w, t, h), M("carved"), G)
    for sgn in (-1, 1):
        box(f"gate_side_{i}", (sgn * (w / 2 - t / 2), FRONT + d / 2, cz), (t, d, h), M("carved"), G)
# the roof, fallen in round the cable
w, d = WIDTH - (TIERS - 1) * 11, DEPTH - (TIERS - 1) * 3.8
hx0, hx1, hy0, hy1 = -12.0, 12.0, CABLE[1] - 9, CABLE[1] + 9
for name, (x0, x1, y0, y1) in (("w", (-w / 2, hx0, FRONT, FRONT + d)), ("e", (hx1, w / 2, FRONT, FRONT + d)),
                               ("s", (hx0, hx1, FRONT, hy0)), ("n", (hx0, hx1, hy1, FRONT + d))):
    box("gate_roof_" + name, ((x0 + x1) / 2, (y0 + y1) / 2, TOP - 3), (x1 - x0, y1 - y0, 6), M("carved"), G)
# the wall the Gate is one door in, running away for miles
for sgn in (-1, 1):
    box("gate_wall", (sgn * (WIDTH / 2 + 1500), FRONT + 25, FLOOR + 60), (3000, 30, 120), M("stone_deep"), G)
# inside: the halls (partitions), the altar, a fallen beam
box("hall_partition_e", (22, FRONT + 26, FLOOR + 22), (4, 36, 44), M("carved"), G)
box("hall_partition_w", (-22, FRONT + 26, FLOOR + 22), (4, 36, 44), M("carved"), G)
box("hall_cross_e", (45, FRONT + 26, FLOOR + 22), (40, 4, 44), M("carved"), G)
ALTAR = (0, FRONT + 38, FLOOR)
box("altar", (ALTAR[0], ALTAR[1], FLOOR + 1.2), (6, 3, 2.4), M("carved"), G)
CARRIER_DOWN = (CABLE[0] + 3.0, CABLE[1], FLOOR + 1.3)
box("carrier_cage", CARRIER_DOWN, (2.2, 2.2, 2.4), M("yellow"), C["massing"], )

# Ratnapuri and the god on the abyss floor beyond the wall
for i in range(40):
    x, y = rnd.uniform(-700, 700), rnd.uniform(FRONT + 120, FRONT + 1800)
    if abs(x) < 60 and y < FRONT + 300:
        continue
    if rnd.random() < 0.4:
        sphere("ratnapuri_dome", (x, y, FLOOR + 4), (30, 30, 22), M("stone_deep"), C["massing"])
    else:
        box("ratnapuri_block", (x, y, FLOOR + 6), (rnd.uniform(20, 50), rnd.uniform(20, 50), 12), M("stone_deep"), C["massing"])
EYE = (30, FRONT + 820, FLOOR + 32)
HEAD = (40, FRONT + 1050, FLOOR + 150)
body = [HEAD, (200, FRONT + 1500, FLOOR + 60), (520, FRONT + 1900, FLOOR + 50), (600, FRONT + 2700, FLOOR + 45),
        (300, FRONT + 3400, FLOOR + 40)]
for i in range(len(body) - 1):
    limb("god_body", body[i], body[i + 1], 90 if i == 0 else 70, 70, M("ruin"), C["massing"])

# ---------------------------------------------------------------------------- the boats on the surface
BOAT = (CABLE[0] - 5.0, CABLE[1] + 2.0, 0.4)
box("winch_boat_hull", BOAT, (5, 16, 2.2), M("hull"), C["massing"])
box("winch_boat_wheelhouse", (BOAT[0], BOAT[1] - 4.5, 2.4), (2.6, 2.6, 1.8), M("wood"), C["massing"])
beam("winch_arm", (BOAT[0] + 1.2, BOAT[1], 5.8), (CABLE[0], CABLE[1], 5.6), 0.35, 0.35, M("dark"))
box("carrier_cage_surface", (CABLE[0], CABLE[1], 2.6), (2.2, 2.2, 2.4), M("yellow"), C["massing"])
SKIFF = (BOAT[0], BOAT[1] - 13.0, 0.3)
beam("tow_line", (BOAT[0], BOAT[1] - 8, 0.8), (SKIFF[0], SKIFF[1] + 2.5, 0.6), 0.04, 0.04, M("rope"))
beam("carrier_cable", (CABLE[0], CABLE[1], 5.6), (CABLE[0], CABLE[1], FLOOR + 2.5), 0.06, 0.06, M("dark"))

# ---------------------------------------------------------------------------- slots
slot("SET-26", (CABLE[0], CABLE[1], FLOOR / 2), (30, 30, -FLOOR), part="the column beside the cable", alpha=0.05)
slot("PROP-38", (CABLE[0], CABLE[1], (5.6 + FLOOR) / 2), (0.3, 0.3, 5.6 - FLOOR), part="the carrier's cable", label=False)
slot("PROP-38", (CABLE[0] + 0.6, CABLE[1] - 0.8, -40), (0.15, 0.15, 80), part="Dhruv's signal line to her harness",
     when=("1.16a", "1.16b"), label=False)
slot("SET-27", (0, CLIFF + 20, 0.5), (400, 300, 1.0), part="open water over the rim; spire site in 2.15", alpha=0.04)
slot("SET-28", (8, CLIFF - 25, RIM_Z + 40), (120, 60, 90), part="rim ruins: tower stumps and palace walls", alpha=0.06)
for name, (x, y), w, top, tilt in TOWERS:
    slot("SET-21", (x, y, (RIM_Z + top) / 2), (w + 1, w + 1, top - RIM_Z), rot=(tilt, 0, 12),
         part="tower stump breaking the surface" if top > 0 else "drowned tower, weed-furred", alpha=0.1)
slot("SET-22", (DOMES[2][0][0], DOMES[2][0][1], -100), (22, 22, 18), part="the broken dome, a mosaic floor of sea creatures",
     alpha=0.14)
slot("SET-22", (4, CLIFF - 10, RIM_Z + 12), (80, 28, 26), part="palace domes and carved balconies", alpha=0.08)
slot("SET-23", (0, FRONT + DEPTH / 2, FLOOR + GH / 2), (WIDTH + 2, DEPTH + 2, GH + 2), part="the Gate: 200 m, carved front")
slot("SET-24", (0, FRONT + DEPTH / 2, FLOOR + 22), (WIDTH - 20, DEPTH - 10, 44), part="carved halls with collapsed floors",
     alpha=0.08)
slot("SET-25", (0, FRONT + 900, FLOOR + 10), (1400, 1600, 20), part="abyss floor and the first kings' city", alpha=0.04)
slot("PROP-51", (0, FRONT - 0.5, TOP - 14), (WIDTH - 77, 1.0, 12), part="the lintel: the long starred creature, children on it")
slot("PROP-51", (-28, FRONT - 0.5, TOP - 60), (8, 1.5, 6), part="a sea king's eye, bigger than she is")
slot("PROP-51", (26, FRONT - 1.5, FLOOR + 95), (14, 3, 10), part="a carved hand big enough to stand in")
slot("PROP-51", (40, FRONT + 26, FLOOR + 22), (34, 1.5, 30), part="the procession wall, second hall")
slot("PROP-42", (ARCH_W / 2 + 1, FRONT - 1.0, FLOOR + 2.0), (2.0, 1.0, 3.0), part="Kiran's guide rope on a carved fin")
slot("PROP-43", (52, FRONT + 18, FLOOR + 12), (0.4, 0.4, 0.5), part="a lost diver's lamp on a ledge, second hall")
slot("PROP-40", (ALTAR[0], ALTAR[1], FLOOR + 3.0), (2.0, 2.0, 1.4), part="the copper spool clamped to the altar")
slot("BOAT-05", CARRIER_DOWN, (2.3, 2.3, 2.5), part="in the last hall, beacon blinking", when=("1.17", "1.18"))
slot("BOAT-05", (CABLE[0], CABLE[1], 2.6), (2.3, 2.3, 2.5), part="hanging from the arm, ready", when=("1.16a", "1.20"))
slot("PROP-41", (-4, ALTAR[1] - 6, FLOOR + 0.6), (7, 1.0, 1.0), rot=(0, 0, 20), part="the carved beam across Varun's leg",
     when=("1.17", "1.18"))
slot("FX-07", (0, FRONT + 30, FLOOR + 10), (60, 50, 20), part="the halls' slow breathing water", alpha=0.05,
     when=("1.17",))
slot("FX-13", (CABLE[0], CABLE[1] + 10, FLOOR / 2), (14, 14, -FLOOR), part="the column of calm light, the rise",
     alpha=0.06, when=("1.18b",))
slot("FX-08", (CABLE[0] - 2.0, CABLE[1] - 4.0, -300.5), (1.2, 5, 1.2), part="her helmet lamp: the only light",
     when=("1.16d",))
slot("CRE-01", tuple((a + b) / 2 for a, b in zip(body[0], body[-1])), (900, 2500, 200), part="the god lying along the floor",
     alpha=0.05)
slot("CRE-01", HEAD, (420, 300, 300), part="its lifted head: the Gate a doorway before its face", alpha=0.08)
slot("CRE-02", EYE, (90, 12, 70), part="the eye, unlit, level with the hall", alpha=0.25)
slot("FX-09", EYE, (110, 14, 85), part="a faint curve slowly widening", alpha=0.08, when=("1.18",))
slot("FX-10", (200, FRONT + 1700, FLOOR + 80), (800, 2200, 160), part="light running along it like coastal lamps",
     alpha=0.04, when=("1.18b",))
slot("BOAT-04", BOAT, (5.2, 16.4, 3.6), part="Dhruv's winch boat on the turn")
slot("BOAT-01", SKIFF, (1.6, 5.0, 0.8), part="Gopal's skiff towing astern")
slot("FX-14", (BOAT[0], BOAT[1], 0.05), (120, 120, 0.1), part="the glass-flat circle", alpha=0.08, when=("1.20",))
slot("FX-02", (CABLE[0], CABLE[1], -75), (60, 60, 150), part="gold goes green, green goes blue, then black", alpha=0.03)
slot("CRE-04", (TOWERS[0][1][0] + 8, TOWERS[0][1][1] + 10, -40), (10, 8, 6), part="fish turning through empty floors")
slot("PROP-49", (TOWERS[0][1][0], TOWERS[0][1][1] + 14.5, -45), (28, 1.0, 60), rot=(0, 0, 12), part="weed fur", alpha=0.1)

# ---------------------------------------------------------------------------- characters
char("dhruv", "1.16a", (BOAT[0] - 0.8, BOAT[1] + 1.0, 1.5), heading=90)
char("neela", "1.16a", (BOAT[0] + 2.2, BOAT[1] + 2.5, 1.5), heading=90, pose="sit", tag="neela_sealing_her_suit")
char("jaya", "1.16a", (BOAT[0] + 1.5, BOAT[1] - 2.0, 1.5), heading=90, tag="jaya_if_crew")
char("jaya_brother", "1.16a", (BOAT[0] + 0.5, BOAT[1] - 3.5, 1.5), heading=90, tag="brother_if_crew")
for sc, z in (("1.16b", -35), ("1.16c", -118), ("1.16d", -300), ("1.16e", -392)):
    char("neela", sc, (CABLE[0] - 2.0, CABLE[1] - 1.0, z), heading=180, tag="neela_sinking")
char("neela", "1.16f", (6, FRONT - 3.0, FLOOR + 110), heading=0, tag="neela_down_the_face")
char("neela", "1.16g", (ARCH_W / 2 + 2.5, FRONT - 2.5, FLOOR), heading=0, tag="neela_at_the_threshold")
char("neela", "1.17", (ALTAR[0] - 1.5, ALTAR[1] - 2.5, FLOOR), heading=0, tag="neela_at_the_altar")
char("varun", "1.17", (CARRIER_DOWN[0] - 1.8, CARRIER_DOWN[1] + 1.0, FLOOR), heading=180, tag="varun_in_the_hood")
char("jaya", "1.17", (-30, FRONT + 20, FLOOR), heading=90, tag="jaya_danger_sign")
for sc in ("1.18", "1.18b"):
    char("neela", sc, (-3.0, ALTAR[1] - 5.0, FLOOR), heading=10, pose="crouch", tag="neela_pulling_at_the_beam")
    char("varun", sc, (-4.5, ALTAR[1] - 6.0, FLOOR), heading=0, pose="lie", tag="varun_pinned")
char("neela", "1.20", (BOAT[0] + 4.0, BOAT[1] + 1.0, -1.2), heading=270, tag="neela_helmet_off")
char("varun", "1.20", (BOAT[0] + 4.6, BOAT[1] + 1.8, -0.9), heading=270)
char("dhruv", "1.20", (BOAT[0] + 0.8, BOAT[1] + 1.0, 1.5), heading=90)
char("jaya", "1.20", (BOAT[0] - 0.5, BOAT[1] - 2.0, 1.5), heading=90, tag="jaya_if_crew")
path("neela_descent_1.16", [(CABLE[0] - 2, CABLE[1] - 1, 0), (CABLE[0] - 2, CABLE[1] - 1, TOP + 10),
                            (6, FRONT - 3, TOP - 20), (6, FRONT - 3, FLOOR + 1), (0, FRONT - 3, FLOOR + 1),
                            (0, FRONT + 15, FLOOR + 1), (ALTAR[0] - 1.5, ALTAR[1] - 2.5, FLOOR + 1)], r=1.2, step=8)

# ---------------------------------------------------------------------------- cameras
plan("section", (45, CLIFF + 160, -300), 1180, side="east", depth=110, labels=True, bg=(0.86, 0.86, 0.84),
     note="Cutaway from the east down the whole column: the boat and the cable, tower stumps on the rim lip, palace "
          "domes on the lip and the cliff ledge, the sheer dark cliff, the Gate at its foot with the cable down its "
          "fallen roof into the last hall, the abyss floor running north to the god.")
plan("gate_plan", (0, FRONT + 40), 220, top=FLOOR + 30, labels=True,
     note="The Gate's floor plan (all above 30 m off the floor hidden): canyon and cliff south, the arch, side halls, "
          "the last hall with the altar and the carrier under the shaft, the broken back wall to the north.")
shot("1.16a_turn", (28, CABLE[1] - 34, 4.5), (BOAT[0], BOAT[1] - 4, 1.5), 28,
     note="1.16: 'Twenty minutes before sundown, on the turn: low gold light lying on the water. Dhruv's winch boat, with "
          "Gopal's skiff tied astern. The carrier hangs from the arm, ready.'", scene="1.16a")
shot("1.16b_towers", (10, CABLE[1] + 4, -28), (TOWERS[0][1][0], TOWERS[0][1][1], -40), 26, scene="1.16b", bg=(0.10, 0.40, 0.30),
     note="1.16: 'The drowned towers. Sunlight still reaches this deep. Glass and steel furred with weed, schools of fish "
          "turning through empty floors. The gold goes green.'", char_labels=False)
shot("1.16c_domes", (8, CABLE[1] + 3, -112), (DOMES[2][0][0], DOMES[2][0][1], -104), 26, scene="1.16c", bg=SEA_MID,
     note="1.16: 'The palace domes. Older, deeper. The green goes blue, and she turns on her helmet lamp. Carved "
          "balconies. Through a broken dome, a mosaic floor of sea creatures.'", char_labels=False)
shot("1.16d_dark", (8, CABLE[1] + 6, -296), (CABLE[0] - 2, CABLE[1] - 1, -300), 35, scene="1.16d", bg=SEA_BLACK,
     note="1.16: 'The dark. For a long moment, nothing but the cable and her lamp.'", char_labels=False)
shot("1.16e_gate_top", (26, CABLE[1] + 24, TOP + 22), (0, CABLE[1], TOP - 6), 28, scene="1.16e", bg=SEA_BLACK,
     note="1.16: 'Then, rising out of the dark below her, stone: the top of the Gate.' The cable runs on down into the "
          "fallen roof.", char_labels=False)
shot("1.16f_face", (70, CLIFF + 6, FLOOR + 30), (0, FRONT, FLOOR + 120), 22, scene="1.16f", bg=SEA_BLACK,
     note="1.16: 'She sinks past the lintel and down its face, and keeps sinking. Her lamp is the only light, and it "
          "shows how small she is.' Up the canyon between the cliff and the carved face.", char_labels=False)
shot("1.16g_threshold", (ARCH_W / 2 + 7, FRONT - 9, FLOOR + 3.0), (ARCH_W / 2 + 1, FRONT, FLOOR + 1.5), 30, scene="1.16g",
     bg=SEA_BLACK, note="1.16 (optional): 'At the Gate's threshold, an old guide rope is tied off to a carved fin, green "
                        "with growth and still holding. It's a diver's knot.'", char_labels=False)
shot("1.17_last_hall", (-16, FRONT + 14, FLOOR + 4.5), (6, FRONT + 75, FLOOR + 2), 24, scene="1.17", bg=SEA_BLACK,
     note="1.17: 'The carrier sits on the floor beside the altar, its beacon blinking, the blue from the broken roof on "
          "its cage. Beyond the altar, the broken back wall, and the dark.'")
shot("1.18_eye", (-6.5, ALTAR[1] - 8.0, FLOOR + 2.4), EYE, 35, scene="1.18", bg=SEA_BLACK,
     note="1.18: 'The camera has settled over Neela's shoulder as she pulls, so the black beyond the broken wall fills "
          "the frame.' The eye has been out there, level with them, the whole time.", char_labels=False)
shot("1.18b_pullback", (-40, CLIFF + 5, TOP + 40), (20, FRONT + 420, FLOOR + 70), 24, scene="1.18b", bg=SEA_DEEP,
     note="1.18: 'the camera pulls back and up, slowly, until Neela and Varun are two specks at the Gate's broken back "
          "wall and the god's lifted head fills the frame beyond it.'", char_labels=False)
shot("1.20_circle", (45, CABLE[1] - 70, 26), (BOAT[0], BOAT[1], 0), 30, scene="1.20", bg=SKY_DUSK,
     note="1.20: 'They burst out into a circle of glass-flat sea around Dhruv's boat, with the sunset lying on it "
          "without a ripple.'", char_labels=False)

render_all()

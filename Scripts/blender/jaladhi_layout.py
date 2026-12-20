"""Jaladhi scale model, pass 1: the layout proposal.

A true-scale blockout of Neela's town and what lies under it, to settle the waterline on the
three stone kings, their poses, the distances between places and the water depths before any
real art. Everything is simple shapes. Units are metres; +Y is north; sea level is z = 0.

The proposal (see Docs/build/jaladhi-layout.md):
- Three kings, 300 m tall, stand buried in the drowned city with their feet on the ancient
  floor 235 m down. The sea reaches their shoulders, so their heads, shoulders and raised hands
  stand above the water, as the rulebook says the town clings to.
- The drowned modern city lies 14 m down around them (one breath for a diver), on top of the
  ruins of ancient Ratnapuri. Its broken towers stand out of the sea to the north.
- North of the city the floor falls away: palace domes on the slope, then the abyss, with the
  200 m Gate at the bottom.

Run:  python3 Scripts/blender/jaladhi_layout.py          (renders and saves)
      python3 Scripts/blender/jaladhi_layout.py --fast   (quick low-resolution previews)
"""
import bpy
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from fh_common import (arg, box, camera, collection, cyl, export_fbx, limb, mat, render,
                       reset_scene, save_blend, sphere, sun_and_sky, text)

random.seed(7)
reset_scene()

# ---------------------------------------------------------------------------- numbers
from jaladhi_constants import (ABYSS_Y, ABYSS_Z, CITY_Z, FEET_Z, KING_H, PLATEAU, RUIN_TOP, SEA,  # noqa: E402
                               SHOULDER_Z, NEELA_HOUSE, STONE_HAND, GATE_Y, PALM_CENTER, PALM_SIZE, PALM_TOP_Z,
                               MARKET_CENTER, MARKET_RADIUS, MARKET_FLOOR_Z, MARKET_WRIST, PALM_THUMB,
                               BLACK_SHIP, WHITE_SHIP, MARKET_FINGERS, RACE_STREET, RACE_STREET_X,
                               RACE_STREET_W, RIM_Z, KING_ARMS, KING1_HAND_TIPS_Z, HARBOUR_HULLS, HULL_SIZE,
                               BLACK_SHIP_LEN, BLACK_SHIP_BEAM, WHITE_SHIP_LEN, WHITE_SHIP_BEAM, NEELA_HOUSE_FLOOR,
                               NEELA_DECK_Z, NEELA_FLOOR_Z, STONE_HAND_PALM_TOP, STONE_HAND_KNUCKLE_Z, STONE_HAND_TIP_Z,
                               STONE_HAND_BASIN, STONE_HAND_OFFICE, OFFICE_FLOOR_Z)
DOMES_Z = (-60, -150)     # the palace domes on the slope to the north

# ---------------------------------------------------------------------------- materials
stone = mat("stone", (0.62, 0.56, 0.47), 0.9)
stone_wet = mat("stone_wet", (0.16, 0.32, 0.33), 0.6)
stone_deep = mat("stone_deep", (0.05, 0.15, 0.18), 0.8)
ruin = mat("ruin", (0.03, 0.08, 0.10), 0.9)
city = mat("drowned_city", (0.05, 0.22, 0.25), 0.8)
tower = mat("tower", (0.42, 0.46, 0.45), 0.5, metal=0.3)
wood = mat("wood", (0.42, 0.28, 0.16), 0.8)
tin = mat("tin_roof", (0.55, 0.57, 0.58), 0.4, metal=0.6)
blue_door = mat("blue_door", (0.10, 0.30, 0.75), 0.6)
hull_m = mat("hull", (0.38, 0.20, 0.14), 0.7)
black = mat("black_ship", (0.04, 0.04, 0.05), 0.4)
white = mat("white_ship", (0.92, 0.90, 0.84), 0.3)
gold = mat("gold", (0.85, 0.65, 0.25), 0.3, metal=0.9)
rope = mat("rope", (0.55, 0.45, 0.30), 0.9)
cloth = mat("awning", (0.75, 0.32, 0.18), 0.8)
water = mat("water", (0.0, 0.33, 0.38), 0.02, alpha=0.55)
water_side = mat("water_section", (0.05, 0.40, 0.55), 0.3, alpha=0.22)
ruin_see = mat("ruin_section", (0.03, 0.08, 0.10), 0.9, alpha=0.18)
city_see = mat("city_section", (0.05, 0.22, 0.25), 0.8, alpha=0.5)
label = mat("label", (1.0, 0.95, 0.85), 0.5, emit=2.0)
red = mat("marker", (0.9, 0.15, 0.1), 0.5, emit=1.0)

C_KINGS = collection("kings")
C_TOWN = collection("town")
C_CITY = collection("drowned_city")
C_DEEP = collection("deep")
C_WATER = collection("water_surface")
C_SECTION = collection("section_water")
C_LABELS = collection("labels")


def depth_mat(z):
    """Underwater stone darkens with depth, so the aerial view reads as clear turquoise water."""
    if z > -3:
        return stone
    if z > -40:
        return stone_wet
    return stone_deep


# ---------------------------------------------------------------------------- the kings
def king(name, cx, cy, left, right, left_hand, right_hand):
    """A 300 m king facing south. left/right are joint chains [shoulder, elbow, wrist, tip]
    in world coordinates; *_hand is 'flat', 'cup', 'spread' or 'none'."""
    torso_mid = (FEET_Z + 150 + SHOULDER_Z) / 2
    # legs and hips, buried in the ruins
    for side in (-1, 1):
        limb(f"{name}_leg{side}", (cx + side * 18, cy, FEET_Z + 150), (cx + side * 20, cy, FEET_Z), 19, 14,
             stone_deep, C_KINGS)
    # torso: shoulders 80 m wide, narrowing to the hips
    box(f"{name}_chest", (cx, cy, SHOULDER_Z - 30), (82, 42, 60), depth_mat(SHOULDER_Z - 50), C_KINGS)
    box(f"{name}_belly", (cx, cy, torso_mid - 30), (64, 38, 110), stone_deep, C_KINGS)
    # neck, head and crown
    cyl(f"{name}_neck", (cx, cy, SHOULDER_Z + 6), 11, 14, stone, C_KINGS)
    sphere(f"{name}_head", (cx, cy - 2, SHOULDER_Z + 30), (28, 32, 38), stone, C_KINGS)
    sphere(f"{name}_nose", (cx, cy - 18, SHOULDER_Z + 30), (5, 6, 9), stone, C_KINGS)
    limb(f"{name}_crown", (cx, cy - 2, SHOULDER_Z + 46), (cx, cy - 2, SHOULDER_Z + 60), 14, 17, stone, C_KINGS)
    for i in range(6):  # crown points
        a = i * math.tau / 6
        limb(f"{name}_crownpt{i}", (cx + 15 * math.cos(a), cy - 2 + 15 * math.sin(a), SHOULDER_Z + 60),
             (cx + 17 * math.cos(a), cy - 2 + 17 * math.sin(a), SHOULDER_Z + 72), 3, 0.8, stone, C_KINGS)
    for side, chain, hand in ((-1, right, right_hand), (1, left, left_hand)):
        sh, el, wr, tip = chain
        sphere(f"{name}_shoulder{side}", sh, (26, 26, 26), depth_mat(sh[2]), C_KINGS)
        limb(f"{name}_upper{side}", sh, el, 11, 9, depth_mat(min(sh[2], el[2])), C_KINGS)
        limb(f"{name}_fore{side}", el, wr, 9, 7, depth_mat(min(el[2], wr[2])), C_KINGS)
        if hand == "flat":
            # the Palm: a hand twice life size, flat at sea level, fingers pointing south
            px, py = PALM_CENTER
            pw, pl = PALM_SIZE
            box(f"{name}_palm_flat", (px, py + pl * 0.18, PALM_TOP_Z - 2.5), (pw, pl * 0.64, 5), stone, C_KINGS)
            for f in range(4):
                fx = px - pw / 2 + 5 + f * (pw - 10) / 3
                box(f"{name}_palmfinger{f}", (fx, py - pl * 0.32, PALM_TOP_Z - 2.7), (7.5, pl * 0.36, 4.6), stone, C_KINGS)
            box(f"{name}_palmthumb", PALM_THUMB[:2] + (PALM_TOP_Z - 2.6,), (9, 22, 4.8), stone, C_KINGS, rot=(0, 0, 30))
        elif hand == "cup":
            # the market: a cupped hand at the waterline, a bowl with the fingers curled up round it
            mx, my = MARKET_CENTER
            cyl(f"{name}_bowl", (mx, my, MARKET_FLOOR_Z - 6), MARKET_RADIUS, 12, stone, C_KINGS, verts=40)
            for fname, ang in MARKET_FINGERS.items():  # palm up: thumb on the outside (east), little finger west
                a = math.radians(ang)
                rx, ry = mx + MARKET_RADIUS * math.cos(a), my + MARKET_RADIUS * math.sin(a)
                top = 14 if fname == "thumb" else 22
                limb(f"{name}_cupfinger_{fname}", (rx, ry, MARKET_FLOOR_Z - 4), (rx * 0.92 + mx * 0.08, ry * 0.92 + my * 0.08, top),
                     4.5, 3.6, stone, C_KINGS)  # a finger about 7 m across at twice life size
        elif hand == "spread":
            sphere(f"{name}_palm", wr, (24, 12, 26), stone, C_KINGS)
            for f, (ox, oz) in enumerate(((-12, 20), (-4, 26), (4, 27), (12, 22), (-18, 6))):
                limb(f"{name}_finger{f}", (wr[0] + ox * 0.5, wr[1], wr[2] + 8), (wr[0] + ox, wr[1], wr[2] + oz), 3.5, 2.8,
                     stone, C_KINGS)


S = SHOULDER_Z
# The first king (east): left elbow down on the water, where Neela's house stands on stilts.
A = KING_ARMS
king("king1_east", 165, 30, left=A["king1_east"]["left"] + [None], right=A["king1_east"]["right"] + [None],
     left_hand="none", right_hand="none")
# his left hand hangs from the wrist down to the water beside Neela's house, as in Astra's aerial
_wr = A["king1_east"]["left"][2]
sphere("king1_east_left_hand", (_wr[0] - 2, _wr[1] - 6, _wr[2] - 6), (14, 9, 16), stone, C_KINGS)
for f in range(4):
    limb(f"king1_east_left_finger{f}", (_wr[0] - 7 + f * 3.5, _wr[1] - 8, _wr[2] - 10),
         (_wr[0] - 8 + f * 3.8, _wr[1] - 10, KING1_HAND_TIPS_Z), 1.7, 1.4, stone, C_KINGS)
# The middle king: his right hand flat at sea level to the west (the Palm, where ships dock);
# his left hand cupped and rising from the water (the market), its wrist at the water steps.
king("king2_middle", 0, 0,
     left=A["king2_middle"]["left"] + [MARKET_CENTER + (MARKET_FLOOR_Z,)],
     right=A["king2_middle"]["right"] + [(PALM_CENTER[0], PALM_CENTER[1] - 35, 0)],
     left_hand="cup", right_hand="flat")
# The third king (west): his right hand raised high, fingers spread to the sky.
king("king3_west", -175, 25,
     left=A["king3_west"]["left"] + [None], right=A["king3_west"]["right"] + [None],
     left_hand="none", right_hand="spread")

# ---------------------------------------------------------------------------- the town on the kings
def house(name, x, y, z, w=7, d=6, h=4.5, coll=C_TOWN):
    box(name, (x, y, z + h / 2), (w, d, h), wood, coll)
    box(name + "_roof", (x, y, z + h + 0.4), (w + 1, d + 1, 0.8), tin, coll)


for k, (cx, cy) in enumerate(((165, 28), (0, -2), (-175, 23))):  # houses lashed to each crown
    for i in range(7):
        a = i * math.tau / 7 + k
        house(f"crown{k}_h{i}", cx + 9 * math.cos(a), cy + 9 * math.sin(a), S + 57 + random.uniform(0, 4), 5, 4, 3.5)
    for i in range(10):  # and along the shoulders
        side = -1 if i % 2 else 1
        house(f"shoulder{k}_h{i}", cx + side * random.uniform(20, 42), cy + random.uniform(-14, 10), S + 12, 6, 5, 4)

# Neela's house: tin roof, blue door, on stilts in the water below the first king's elbow.
NX, NY = NEELA_HOUSE
_hw, _hd = NEELA_HOUSE_FLOOR
for sx in (-_hw / 2 + 0.3, _hw / 2 - 0.3):
    for sy in (-_hd / 2 + 0.3, _hd / 2 - 0.3):
        cyl(f"neela_stilt_{sx}_{sy}", (NX + sx, NY + sy, (CITY_Z + NEELA_FLOOR_Z) / 2), 0.25, NEELA_FLOOR_Z - CITY_Z, wood,
            C_TOWN, verts=8)
house("neela_house", NX, NY, NEELA_FLOOR_Z, _hw, _hd, 3.2)
box("neela_door", (NX, NY - _hd / 2 - 0.05, NEELA_FLOOR_Z + 1.05), (1.0, 0.1, 2.0), blue_door, C_TOWN)
box("neela_deck", (NX, NY - _hd / 2 - 1.6, NEELA_DECK_Z - 0.15), (6, 3, 0.3), wood, C_TOWN)  # a hand's height above the water
cyl("neela_roof_bucket", (NX + 2, NY, 8.0), 0.35, 0.5, tin, C_TOWN, verts=10)

# The market in the cupped hand: stalls and awnings in the bowl, steps down the wrist to the water.
mx, my = MARKET_CENTER
for i in range(26):
    r, a = random.uniform(4, MARKET_RADIUS - 8), random.uniform(0, math.tau)
    x, y = mx + r * math.cos(a), my + r * math.sin(a)
    box(f"stall{i}", (x, y, MARKET_FLOOR_Z + 1.5), (5, 4, 3), wood, C_TOWN)
    box(f"awning{i}", (x, y, MARKET_FLOOR_Z + 3.3), (6, 5, 0.3), cloth, C_TOWN)
for i in range(6):  # the market's water steps, down the wrist to the sea
    box(f"step{i}", (MARKET_WRIST[0] - 6, MARKET_WRIST[1] - 4 - i * 1.4, MARKET_FLOOR_Z - i * 0.6), (8, 1.6, 0.5), stone, C_TOWN)

# The plank bridge from the Palm's thumb to the market wrist.
box("plank_bridge", ((PALM_THUMB[0] + MARKET_WRIST[0]) / 2, (PALM_THUMB[1] + MARKET_WRIST[1]) / 2, 2.4),
    (math.dist(PALM_THUMB[:2], MARKET_WRIST[:2]), 2.2, 0.4), wood, C_TOWN,
    rot=(0, 0, math.degrees(math.atan2(MARKET_WRIST[1] - PALM_THUMB[1], MARKET_WRIST[0] - PALM_THUMB[0]))))

# Rope bridges between the kings' shoulders.
for a, b in (((125, 30, S + 14), (40, 0, S + 14)), ((-40, 0, S + 14), (-135, 25, S + 14))):
    limb("rope_bridge", a, b, 0.4, 0.4, rope, C_TOWN)

# Old ship hulls moored as harbours, south of the kings.
for i, (x, y, r) in enumerate(HARBOUR_HULLS):
    box(f"hull_harbour{i}", (x, y, -1.5), HULL_SIZE, hull_m, C_TOWN, rot=(0, 0, r))

# The king's black ship and the white Mahanagar ship alongside the Palm.
box("black_ship", BLACK_SHIP + (1.5,), (BLACK_SHIP_BEAM, BLACK_SHIP_LEN, 7), black, C_TOWN)
box("black_ship_house", (BLACK_SHIP[0], BLACK_SHIP[1] - 8, 7), (8, 14, 5), black, C_TOWN)
box("white_ship", WHITE_SHIP + (2.5,), (WHITE_SHIP_BEAM, WHITE_SHIP_LEN, 9), white, C_TOWN)
box("white_ship_house", (WHITE_SHIP[0], WHITE_SHIP[1] - 8, 10), (11, 24, 8), white, C_TOWN)

# A skiff for scale: 5 m.
box("skiff_for_scale", (120, -200, 0.4), (1.6, 5, 0.8), wood, C_TOWN)

# ---------------------------------------------------------------------------- the drowned modern city
# The ground: one continuous plateau from the stone hand to past the towers. The drowned modern
# city is a layer on top (streets at -14 m); under it, the ruins of ancient Ratnapuri fill down
# past the kings' feet. North of the towers the floor slopes away, then drops into the abyss.
(_bcx, _bcy), _bw, _bfz = STONE_HAND_BASIN
_x0, _x1, _y0, _y1 = -1100, 1100, PLATEAU[0], PLATEAU[1]
_hx0, _hx1, _hy0, _hy1 = _bcx - _bw / 2, _bcx + _bw / 2, _bcy - _bw / 2, _bcy + _bw / 2
for _n, (ax0, ax1, ay0, ay1) in enumerate(((_x0, _x1, _hy1, _y1), (_x0, _x1, _y0, _hy0), (_x0, _hx0, _hy0, _hy1), (_hx1, _x1, _hy0, _hy1))):
    box(f"city_floor_{_n}", ((ax0 + ax1) / 2, (ay0 + ay1) / 2, (CITY_Z + RUIN_TOP) / 2), (ax1 - ax0, ay1 - ay0, CITY_Z - RUIN_TOP), city,
        C_CITY)
box("stonehand_basin_floor", (_bcx, _bcy, _bfz - 2), (_bw, _bw, 4), ruin, C_CITY)  # sunk round the stone hand
_low = _bfz - 4  # below the basin floor the ruin fill is solid; above it, it wraps round the basin
box("ruin_fill", (0, sum(PLATEAU) / 2, (_low + ABYSS_Z - 20) / 2), (2200, PLATEAU[1] - PLATEAU[0], _low - ABYSS_Z + 20), ruin, C_DEEP)
for _n, (ax0, ax1, ay0, ay1) in enumerate(((_x0, _x1, _hy1, _y1), (_x0, _x1, _y0, _hy0), (_x0, _hx0, _hy0, _hy1), (_hx1, _x1, _hy0, _hy1))):
    box(f"ruin_fill_upper_{_n}", ((ax0 + ax1) / 2, (ay0 + ay1) / 2, (RUIN_TOP + _low) / 2), (ax1 - ax0, ay1 - ay0, RUIN_TOP - _low),
        ruin, C_DEEP)


def near_king(x, y, r=70):
    return any((x - kx) ** 2 + (y - ky) ** 2 < r * r for kx, ky in ((165, 30), (0, 0), (-175, 25)))


for i in range(170):  # low drowned blocks around the kings, their roofs a few metres down
    x, y = random.uniform(-600, 600), random.uniform(-560, 420)
    in_street = (min(RACE_STREET_X) - 10 < x < max(RACE_STREET_X) + 10 and abs(y - RACE_STREET[1]) < RACE_STREET_W)
    in_basin = _hx0 - 10 < x < _hx1 + 10 and _hy0 - 10 < y < _hy1 + 10
    if near_king(x, y) or (abs(x) < 30 and -140 < y < 0) or in_street or in_basin:  # keep the gap, the street and the basin clear
        continue
    top = random.uniform(-11, -4)
    w, d = random.uniform(14, 40), random.uniform(14, 40)
    box(f"block{i}", (x, y, (CITY_Z + top) / 2), (w, d, top - CITY_Z), city, C_CITY)

# The old drowned street between the middle king's hands, where the young divers race: east-west,
# under the plank bridge, from under the market's heel to below the Palm's thumb.
_rx0, _rx1 = RACE_STREET_X
box("race_street", ((_rx0 + _rx1) / 2, RACE_STREET[1], CITY_Z + 0.2), (abs(_rx0 - _rx1), RACE_STREET_W, 0.4), stone_wet, C_CITY)

# The drowned towers to the north, standing out of the sea like broken teeth.
for i in range(18):
    x, y = random.uniform(-900, 900), random.uniform(900, 1900)
    h = random.uniform(30, 110)
    tilt = random.uniform(-6, 6)
    box(f"tower{i}", (x, y, (CITY_Z + h) / 2), (random.uniform(25, 45), random.uniform(25, 45), h - CITY_Z), tower,
        C_CITY, rot=(tilt, random.uniform(-4, 4), random.uniform(0, 30)))

# The stone hand, a short row south-east, with a drowned tower leaning on its wrist.
HX, HY = STONE_HAND
# A left hand lying palm up: the coral reef on the palm a breath down, the fingers curling up out of
# the sea from knuckles awash, where boats tie up (1.2); the forearm runs down into a basin.
sphere("stonehand_palm", (HX, HY, STONE_HAND_PALM_TOP - 4.5), (32, 30, 9), stone_wet, C_TOWN)
limb("stonehand_forearm", (HX - 1, HY + 15, -5), (HX + 8, HY + 85, STONE_HAND_BASIN[2] - 4), 10, 12.5, stone_wet, C_TOWN)
for f, (ox, r, dt) in enumerate(((10.5, 3.4, 0), (3.5, 3.5, 1), (-3.5, 3.3, -1.5), (-10.5, 2.9, -6))):
    kn = (HX + ox, HY - 12, STONE_HAND_KNUCKLE_Z)
    mid = (HX + ox * 1.05, HY - 21, 12)
    limb(f"stonehand_finger{f}_lower", kn, mid, r, r * 0.95, stone, C_TOWN)
    limb(f"stonehand_finger{f}_upper", mid, (HX + ox * 1.05, HY - 18, STONE_HAND_TIP_Z + dt - r), r * 0.95, r * 0.85, stone, C_TOWN)
limb("stonehand_thumb", (HX + 13.5, HY + 6, STONE_HAND_KNUCKLE_Z), (HX + 24, HY - 4, 14.5), 4.2, 3.4, stone, C_TOWN)
# the drowned tower leans on the wrist from the basin floor; its top floor is the office, 12 m down
_ox, _oy = STONE_HAND_OFFICE
_bz = STONE_HAND_BASIN[2]
box("stonehand_tower", (_ox, _oy, (_bz + OFFICE_FLOOR_Z + 3) / 2), (22, 22, OFFICE_FLOOR_Z + 3 - _bz), tower, C_CITY,
    rot=(0, -9, 0))

# ---------------------------------------------------------------------------- the deep: domes, abyss, Gate
SLOPE_DROP = -150 - RUIN_TOP  # the slope falls from -40 m to -150 m between the plateau and the abyss
slope_len = ABYSS_Y - PLATEAU[1]
slope_ang = math.degrees(math.atan2(SLOPE_DROP, slope_len))  # negative: falling to the north
box("slope", (0, (PLATEAU[1] + ABYSS_Y) / 2, (RUIN_TOP - 150) / 2 - 250), (2200, slope_len + 40, 500), ruin, C_DEEP,
    rot=(slope_ang, 0, 0))
box("slope_under", (0, (PLATEAU[1] + ABYSS_Y) / 2, (-400 + ABYSS_Z - 20) / 2), (2200, slope_len, -400 - ABYSS_Z + 20), ruin, C_DEEP)
for i in range(14):  # palace domes on the slope, older and deeper than the towers
    x, y = random.uniform(-500, 500), random.uniform(PLATEAU[1] + 150, ABYSS_Y - 150)
    z = RUIN_TOP + (y - PLATEAU[1]) / slope_len * SLOPE_DROP
    sphere(f"dome{i}", (x, y, z + 6), (40, 40, 34), stone_deep, C_DEEP)
box("abyss_floor", (0, ABYSS_Y + 1500, ABYSS_Z - 10), (2200, 3000, 20), ruin, C_DEEP)
# The rim above the Gate, where the descent (1.16) starts: tower stumps on the lip (one breaks the
# surface), palace domes at their feet, then the sheer wall down to the Gate. Matches loc_descent_gate.
for i, (x, dy, w, top, tilt) in enumerate(((-34, -22, 28, -12, 4), (38, -30, 24, 16, -3), (6, -48, 30, -26, 2))):
    box(f"rim_tower{i}", (x, ABYSS_Y + dy, (RIM_Z + top) / 2), (w, w, top - RIM_Z), tower, C_DEEP, rot=(tilt, 0, 12))
for i, (x, dy, d) in enumerate(((-22, -14, 26), (30, -6, 22))):
    sphere(f"rim_dome{i}", (x, ABYSS_Y + dy, RIM_Z + 8), (d, d, d * 0.8), stone_deep, C_DEEP)
GY = GATE_Y
box("gate_left", (-55, GY, ABYSS_Z + 85), (40, 40, 170), stone_deep, C_DEEP)
box("gate_right", (55, GY, ABYSS_Z + 85), (40, 40, 170), stone_deep, C_DEEP)
box("gate_lintel", (0, GY, ABYSS_Z + 185), (160, 44, 30), stone_deep, C_DEEP)
box("gate_halls", (0, GY + 90, ABYSS_Z + 60), (130, 140, 120), stone_deep, C_DEEP)
for side in (-1, 1):  # the wall the Gate stands in, running away for miles
    box(f"gate_wall{side}", (side * 1000, GY + 20, ABYSS_Z + 70), (1800, 30, 140), stone_deep, C_DEEP)

# ---------------------------------------------------------------------------- water
bpy.ops.mesh.primitive_plane_add(size=12000, location=(0, 1500, SEA))
w = bpy.context.object
w.name = "sea_surface"
w.data.materials.append(water)
for c in w.users_collection:
    c.objects.unlink(w)
C_WATER.objects.link(w)
box("section_water", (320, 1500, (SEA + ABYSS_Z) / 2 - 10), (2, 9000, -ABYSS_Z + 20), water_side, C_SECTION)

# ---------------------------------------------------------------------------- labels for the sections
for txt, z in (("Sea level 0 m", 3), (f"Drowned city streets {CITY_Z:.0f} m", CITY_Z - 12),
               ("Ancient Ratnapuri ruins", -120), (f"Kings' feet {FEET_Z:.0f} m", FEET_Z + 4)):
    text(txt, (330, -290, z), 11, label, C_LABELS, rot=(90, 0, 90))
text(f"Kings {KING_H:.0f} m tall", (330, 90, SHOULDER_Z + 80), 11, label, C_LABELS, rot=(90, 0, 90))
for txt, y, z in (("The town", -300, 160), ("Drowned towers", 1000, 160), ("Palace domes -60 to -150 m", 2350, 0),
                  (f"Abyss {ABYSS_Z:.0f} m", ABYSS_Y + 300, ABYSS_Z + 300), ("The Gate, 200 m", GY + 250, ABYSS_Z + 240)):
    text(txt, (330, y, z), 60, label, C_LABELS, rot=(90, 0, 90))

# ---------------------------------------------------------------------------- render
sun = sun_and_sky(elevation_deg=16, azimuth_deg=115)
_sc = bpy.context.scene
try:
    _sc.view_settings.view_transform = "AgX"
    _sc.view_settings.look = "AgX - Punchy"
except Exception:
    pass
_sc.view_settings.exposure = -0.7


def see_through(on):
    """For the sections, show the buried kings through the drowned city and the ruins."""
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data.materials:
            continue
        m = o.data.materials[0]
        if on and m.name in ("ruin", "drowned_city"):
            o["_m"] = m.name
            o.data.materials[0] = ruin_see if m.name == "ruin" else city_see
        elif not on and "_m" in o:
            o.data.materials[0] = bpy.data.materials[o["_m"]]
            del o["_m"]
fast = arg("--fast")
W, H, SM = (640, 360, 8) if fast else (1280, 720, 24)

views = [
    # the rulebook's Jaladhi camera: high, looking down into the sea
    ("jaladhi_01_aerial", camera("cam_aerial", (520, -760, 430), (10, -20, -10), lens=30), (C_SECTION.name, C_LABELS.name)),
    # from a skiff in the channel, as the town opens up (Chapter 1, scene 3)
    ("jaladhi_02_harbour", camera("cam_harbour", (140, -215, 2.5), (40, 0, 60), lens=22), (C_SECTION.name, C_LABELS.name)),
    # the Palm and the market hand, from the water steps' side
    ("jaladhi_03_hands", camera("cam_hands", (-75, -30, 48), (30, -100, 6), lens=26), (C_SECTION.name, C_LABELS.name)),
]
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
for fname, cam, hide in views:
    if only is None or only in fname:
        render(cam, fname, W, H, SM, hide=hide)
if only:
    raise SystemExit

# sections: a side view from the east, with the water drawn as a tinted volume
see_through(True)
sec_town = camera("cam_section_town", (900, -60, -55), (0, -60, -55), ortho_scale=660)
render(sec_town, "jaladhi_04_section_town", W, H, SM, hide=(C_WATER.name,))
sec_long = camera("cam_section_long", (2500, 2450, -250), (0, 2450, -250), ortho_scale=6400)
render(sec_long, "jaladhi_05_section_to_the_gate", W * 2, H // 2, SM, hide=(C_WATER.name,))
see_through(False)

if not fast:
    save_blend("jaladhi_layout_pass1")
    export_fbx("jaladhi_layout_pass1", collections=[C_KINGS.name, C_TOWN.name, C_CITY.name, C_DEEP.name])

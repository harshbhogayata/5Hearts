"""Shared numbers for Jaladhi, from the layout awaiting approval (Docs/build/jaladhi-layout.md).

Every Jaladhi script imports these, so moving a king or deepening the city changes all of them.
Units are metres; +Y is north; +X is east; sea level is z = 0.
"""
SEA = 0.0
KING_H = 300.0
FEET_Z = -215.0            # the kings stand on the ancient floor
SHOULDER_Z = FEET_Z + 250  # +35 m: chests break the water; shoulders stand above it like cliffs
CITY_Z = -14.0             # the drowned modern city's streets: one breath down
ROOF_Z = (-11.0, -4.0)     # drowned rooftops, lowest and highest
RUIN_TOP = -40.0           # below the modern city, the fill of ancient Ratnapuri
ABYSS_Z = -600.0           # the abyss floor
ABYSS_Y = 3600.0           # how far north the abyss edge begins
PLATEAU = (-900, 2000)     # the drowned city's south and north edges, in y
# The Gate stands on the abyss floor at the foot of its south wall, 200 m tall. The descent (1.16)
# sinks beside one cable past drowned towers, palace domes, the dark and then the Gate, and the
# rulebook says diving deeper means going back in time, so the Gate sits right under the rim where
# towers and palace walls stand, not out in open water.
GATE_Y = ABYSS_Y + 60
GATE_H = 200.0
RIM_Z = -150.0             # the slope's depth where it reaches the abyss edge

# King centres (x, y); each faces south.
KINGS = {"king1_east": (165, 30), "king2_middle": (0, 0), "king3_west": (-175, 25)}

# Neela's house on stilts below the first king's elbow: floor 3 m above the water. The breakfast
# deck is "a hand's height above the water" and they eat with their feet in the sea (1.5).
NEELA_HOUSE = (240, -8)
NEELA_FLOOR_Z = 3.0
NEELA_DECK_Z = 0.4

# The middle king's hands. Astra's aerial reference makes the kings' hands about twice life
# size for statues this big, which leaves room for a real dock and a real market.
PALM_CENTER = (-55, -118)    # the Palm: a flat hand at sea level, 38 m wide, 70 m to the fingertips
PALM_SIZE = (38, 70)
PALM_TOP_Z = 1.5
MARKET_CENTER = (45, -112)   # the market: a cupped hand at the waterline, a bowl 60 m across
MARKET_RADIUS = 30.0
MARKET_FLOOR_Z = 3.0         # the bowl's floor; the fingers curl up around it to about 22 m
MARKET_WRIST = (40, -82, 1)  # where the plank bridge from the Palm's thumb lands, and the water steps
PALM_THUMB = (-33, -95, 1.5)
# The market hand's fingers, in degrees anticlockwise from east round MARKET_CENTER. A left hand
# held palm up has its thumb on the outside (east) and its little finger on the inside (west),
# which also puts Mohan's slipway (outside the little finger) on the ledge by the water steps.
MARKET_FINGERS = {"thumb": 15, "index": -35, "middle": -80, "ring": -125, "little": -165}
# The old drowned street between his hands, at CITY_Z. It runs east-west under the plank bridge,
# from under the market's heel to below the Palm's thumb, so the race (2.2) swims along it.
RACE_STREET = (-5, -105)
RACE_STREET_X = (14.0, -40.0)
RACE_STREET_W = 12.0
AVENUE_Z = CITY_Z - 10       # the avenue under the broken roadway

# The stone hand dive site, a short row south-east; the drowned tower leans on its wrist.
STONE_HAND = (560, -680)
OFFICE_FLOOR_Z = -12.0       # the tower's top floor, where Neela's rope line ends

# Ships at the Palm, both moored along its outer (west) side, so the gap between the hands stays open.
BLACK_SHIP = (-81, -122)     # 55 m long
WHITE_SHIP = (-100, -112)    # 75 m long, alongside the black ship

# ---------------------------------------------------------------------------- moved in from the scene layouts
# (pass 2, 20 December 2026: one source for the scale model and every scene layout)

# The kings' arms as joint chains [shoulder, elbow, wrist].
KING_ARMS = {
    "king1_east": {"left": [(205, 30, SHOULDER_Z), (232, 4, 1), (214, -30, 14)],
                   "right": [(125, 30, SHOULDER_Z), (112, 14, -40), (106, -12, -95)]},
    "king2_middle": {"left": [(40, 0, SHOULDER_Z), (66, -36, -24), MARKET_WRIST],
                     "right": [(-40, 0, SHOULDER_Z), (-62, -40, -20), (-55, -84, -1)]},
    "king3_west": {"left": [(-135, 25, SHOULDER_Z), (-124, 12, -40), (-118, -10, -95)],
                   "right": [(-215, 25, SHOULDER_Z), (-232, 18, 62), (-226, 8, 112)]},
}
# The first king's left hand hangs from the wrist to the water beside Neela's house (Astra's aerial).
KING1_HAND_TIPS_Z = -1.5

# Old ship hulls moored as harbours, south of the kings: (x, y, heading in degrees). The west one moved from
# (-130, -150) on 24 December 2026: with real hulls and houses on it, it ran into the white ship.
HARBOUR_HULLS = [(-164, -166, 10), (-40, -175, -4), (60, -170, 6), (150, -150, -12), (230, -110, 30)]
HULL_SIZE = (78, 13, 9)

# The ships at the Palm, bows north: the black ship against the Palm's west edge, the white ship
# outboard of it, reaching further north, with a gangway of about 20 m from the Palm's north-west corner.
BLACK_SHIP_LEN, BLACK_SHIP_BEAM = 55, 10
WHITE_SHIP_LEN, WHITE_SHIP_BEAM = 75, 14

# The market hand round MARKET_CENTER, in degrees anticlockwise from east.
MARKET_WRIST_ANGLE = 100      # where the forearm meets the bowl
MARKET_GATE_ANGLE = 120       # the market gate landing, where the plank bridge lands
STEPS_HEADING = 135           # the water steps run down north-west from the gate landing
FERRY_STEPS_ANGLE = -8        # the far-side steps (the ferry raft), between thumb and index
SLIPWAY_ANGLE = -168          # Mohan's slipway, cut into the outside of the little finger
DHRUV_MOORING_ANGLE = -132    # Dhruv's winch boat, outside the ring finger

# The Held Sea (Chapter 2, scene 5): a ring round the town through the hero tower in its near shoulder.
HELD_SEA_CENTER = (60, -300)
HELD_SEA_H = 900
HELD_SEA_TOWER = (900, 1000)

# The stone hand: a left hand lying palm up, the coral reef on the palm a breath down, the fingers
# curling up out of the sea from knuckles awash (boats tie to them), the tower leaning on the wrist
# from a basin sunk round the hand, so the tower has floors below the office.
STONE_HAND_PALM_TOP = -1.8
STONE_HAND_KNUCKLE_Z = 0.6
STONE_HAND_TIP_Z = 30.0
STONE_HAND_BASIN = ((STONE_HAND[0] + 10, STONE_HAND[1] + 20), 170, -66.0)   # centre, width, floor
STONE_HAND_OFFICE = (STONE_HAND[0] + 21, STONE_HAND[1] + 25)                # the office floor's centre

# Neela's house: a 6 x 4 m room with a porch and side walkway on a 7.4 x 5.1 m floor (the town kit).
NEELA_HOUSE_FLOOR = (7.4, 5.1)

# The tide: a working value, small, so the breakfast deck (0.4 m) stays just dry at high water.
TIDE_RANGE = 0.5              # metres from low to high water


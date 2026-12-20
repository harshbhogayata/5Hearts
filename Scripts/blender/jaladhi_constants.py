"""Shared numbers for Jaladhi, from the approved-pending layout (Docs/build/jaladhi-layout.md).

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
GATE_Y = ABYSS_Y + 900     # the Gate stands on the abyss floor, 200 m tall
GATE_H = 200.0

# King centres (x, y); each faces south.
KINGS = {"king1_east": (165, 30), "king2_middle": (0, 0), "king3_west": (-175, 25)}

# Neela's house on stilts below the first king's elbow: floor 3 m above the water, deck 1 m.
NEELA_HOUSE = (240, -8)
NEELA_FLOOR_Z = 3.0
NEELA_DECK_Z = 1.0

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
RACE_STREET = (-5, -105)     # the old drowned street between his hands, at CITY_Z

# The stone hand dive site, a short row south-east; the drowned tower leans on its wrist.
STONE_HAND = (560, -680)
OFFICE_FLOOR_Z = -12.0       # the tower's top floor, where Neela's rope line ends

# Ships at the Palm, both moored along its outer (west) side, so the gap between the hands stays open.
BLACK_SHIP = (-81, -122)     # 55 m long
WHITE_SHIP = (-100, -112)    # 75 m long, alongside the black ship

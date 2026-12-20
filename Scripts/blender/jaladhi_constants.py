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

# The middle king's hands.
PALM_CENTER = (-44, -103)   # the Palm: a flat hand at sea level, 26 x 46 m, top 1.5 m up
PALM_SIZE = (26, 46)
PALM_TOP_Z = 1.5
MARKET_WRIST = (34, -78, 2)  # the cupped market hand rises from the water here...
MARKET_TIP = (34, -116, 15)  # ...to its fingers here; stalls terrace up between
RACE_STREET = (0, -95)       # the old drowned street between his hands, at CITY_Z

# The stone hand dive site, a short row south-east; the drowned tower leans on its wrist.
STONE_HAND = (560, -680)
OFFICE_FLOOR_Z = -12.0       # the tower's top floor, where Neela's rope line ends

# Ships at the Palm.
BLACK_SHIP = (-82, -105)     # 64 m
WHITE_SHIP = (-108, -60)     # 92 m

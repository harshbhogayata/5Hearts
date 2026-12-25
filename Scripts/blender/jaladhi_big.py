"""The bigger Jaladhi (pass 3, 25 December 2026): the owner asked for bigger kings and a bigger world.

Everything in jaladhi_constants.py still holds unless it is changed here. The world build and the water shot read this file; the scale
model and the scene layouts still stand on pass 2 until this size is approved in pictures (see Docs/build/jaladhi-bigger.md).

The kings are three times as tall and stand a little deeper, so the sea reaches their collars and their shoulders keep the height the
scenes were written for. They stand closer for their size, so the water between two shoulders is still about 90 m, as before.
"""
from jaladhi_constants import *  # noqa: F401,F403
import jaladhi_constants as _P2

BODY = 3.0                    # times the pass 2 kings
KING_H = 900.0
SHOULDER_Z = 45.0             # cliffs of fifteen storeys; a crown's town stands near 240 m
FEET_Z = SHOULDER_Z - 750.0   # deep in the buried ruins
DROP = SHOULDER_Z - BODY * _P2.SHOULDER_Z   # world z = BODY * model z + DROP
KINGS = {"king1_east": (360, 110), "king2_middle": (0, 0), "king3_west": (-360, 110)}

# the middle king's hands and all that lies between them grow by less, so the Palm, the market and the bridge stay places to walk
HANDS = 1.7
_OLD, _NEW = (-5.0, -112.0), (-5.0, -300.0)


def hand(x, y, z=None):
    """A pass 2 place on or between the middle king's hands, at its new spot."""
    p = (_NEW[0] + HANDS * (x - _OLD[0]), _NEW[1] + HANDS * (y - _OLD[1]))
    return p if z is None else (*p, HANDS * z)


PALM_CENTER = hand(*_P2.PALM_CENTER)          # (-90, -310)
PALM_SIZE = tuple(HANDS * v for v in _P2.PALM_SIZE)   # 65 x 119 m
PALM_TOP_Z = 2.4
MARKET_CENTER = hand(*_P2.MARKET_CENTER)      # (80, -300)
MARKET_RADIUS = HANDS * _P2.MARKET_RADIUS     # 51 m
MARKET_FLOOR_Z = 15.0         # 'one hand raised and cupped': the water steps climb the wrist
MARKET_AIM = (0.60, -0.80)                    # its fingers point south-east, so the open side of the hand, and the market, face the harbour
MARKET_WRIST = (MARKET_CENTER[0] - 51 * MARKET_AIM[0], MARKET_CENTER[1] - 51 * MARKET_AIM[1], 11.0)
MARKET_FINGERS = {k: v + 37 for k, v in _P2.MARKET_FINGERS.items()}
PALM_THUMB = hand(*_P2.PALM_THUMB)
RACE_STREET = (-5.0, -288.0)
RACE_STREET_X = tuple(-5.0 + HANDS * (x + 5.0) for x in _P2.RACE_STREET_X)
RACE_STREET_W = 14.0
BLACK_SHIP = (-140, -316)
WHITE_SHIP = (-164, -300)

KING_ARMS = {  # shoulder, elbow, wrist
    "king1_east": {"left": [(480, 110, SHOULDER_Z), (612, -30, 50), (560, -178, 62)], "right": [(240, 110, SHOULDER_Z), (200, 62, -180), (182, -16, -345)]},
    "king2_middle": {"left": [(120, 0, SHOULDER_Z), (98, -188, -125), MARKET_WRIST], "right": [(-120, 0, SHOULDER_Z), (-150, -150, -95), hand(-55, -84, -1)]},
    "king3_west": {"left": [(-240, 110, SHOULDER_Z), (-207, 71, -180), (-189, 5, -345)], "right": [(-480, 110, SHOULDER_Z), (-531, 89, 126), (-513, 59, 276)]},
}
NEELA_HOUSE = (618, -66)      # under the first king's elbow, which is now a stone roof about 12 m over the water
HARBOUR_HULLS = [(-250, -420, 12), (-330, -300, 70), (250, -430, -14), (330, -330, 28), (450, -260, -36), (-60, -520, 4), (150, -545, -8), (-420, -190, 40)]


def model(p):
    """World to the space king_kit carves in: pass 2 metres, shoulders at 35."""
    return (p[0] / BODY, p[1] / BODY, (p[2] - DROP) / BODY)

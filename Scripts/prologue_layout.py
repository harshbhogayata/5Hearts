"""Where everything stands in the prologue's plaza. One source for the Blender preview and the Unreal level.

Metres. +Y is north, the plaza's centre is the origin, z = 0 is the paving. Yaw is in degrees,
anticlockwise from above; every piece's front faces -Y at yaw 0. The sizes follow A1 v2
(Docs/references/round-2/A1-old-mahanagar-v2.png) and the handoff log.
"""
import json
import math
import os
import random

PLAZA_R = 135.0        # the upper plaza; 270 m across
APRON_R = 262.0        # the lower paving round it, out past the gates
APRON_Z = -1.2
DOOR_R = 55.0          # the paired doors over the machine's pit, 110 m across
GOLD_RINGS = (70.0, 100.0, 128.0)
GATE_R = 222.0
GRANARY_R = 176.0
KING_PLATFORM_Z = 130.0


def face_centre(x, y):
    """The yaw that turns a piece's front (-Y) toward the middle of the plaza."""
    return math.degrees(math.atan2(-y, -x)) + 90.0


def layout(seed=11):
    rnd = random.Random(seed)
    out = [dict(mesh="SM_MO_Plaza", x=0, y=0, z=0, yaw=0), dict(mesh="SM_MO_Door_W", x=0, y=0, z=0, yaw=0),
           dict(mesh="SM_MO_Door_E", x=0, y=0, z=0, yaw=0)]
    kinds = {90: "SM_MO_KingGate", 45: "SM_MO_Gate_B", 135: "SM_MO_Gate_A", 0: "SM_MO_Gate_A", 180: "SM_MO_Gate_C",
             -45: "SM_MO_Gate_C", -135: "SM_MO_Gate_B", -90: "SM_MO_Gate_A"}
    for ang, m in kinds.items():
        a = math.radians(ang)
        r = GATE_R + (14 if ang == 90 else 0)
        x, y = r * math.cos(a), r * math.sin(a)
        out.append(dict(mesh=m, x=x, y=y, z=APRON_Z, yaw=face_centre(x, y)))
    for i, ang in enumerate((67.5, 112.5, 22.5, 157.5, -22.5, -157.5)):
        a = math.radians(ang)
        x, y = GRANARY_R * math.cos(a), GRANARY_R * math.sin(a)
        out.append(dict(mesh="SM_MO_Granary_Scalloped" if i == 1 else "SM_MO_Granary", x=x, y=y, z=APRON_Z,
                        yaw=face_centre(x, y)))
    # the city behind: flat roofs in loose blocks, thinning into haze
    placed, grid = [], {}
    tries = 0
    while len(placed) < 4200 and tries < 60000:
        tries += 1
        r = math.sqrt(rnd.uniform(310 ** 2, 2000 ** 2))
        a = rnd.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if abs((math.degrees(a) + 22.5) % 45 - 22.5) < 0.8 + 700 / r:  # avenues running out through the gates
            continue
        cell = (int(x // 22), int(y // 22))
        if any((x - px) ** 2 + (y - py) ** 2 < (18 + r * 0.004) ** 2
               for i in (-1, 0, 1) for j in (-1, 0, 1) for px, py in grid.get((cell[0] + i, cell[1] + j), ())):
            continue
        grid.setdefault(cell, []).append((x, y))
        placed.append((x, y))
        out.append(dict(mesh=f"SM_MO_House_{rnd.choice('AABBCCDE')}", x=x, y=y, z=APRON_Z,
                        yaw=math.degrees(a) + 90 + rnd.choice((0, 90, 180, 270)) + rnd.uniform(-4, 4),
                        scale=rnd.uniform(0.8, 1.35)))
    return out


def king_position():
    k = next(p for p in layout() if p["mesh"] == "SM_MO_KingGate")
    return k["x"], k["y"], k["z"] + KING_PLATFORM_Z


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = layout()
    with open(os.path.join(here, "prologue_layout.json"), "w") as f:
        json.dump([{k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()} for p in data], f, indent=0)
    print(len(data), "pieces; king stands at", tuple(round(v, 1) for v in king_position()))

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
GATE_R = 232.0
GRANARY_R = 176.0
KING_PLATFORM_Z = 126.0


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
        r = GATE_R + (34 if ang == 90 else 0)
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


ADULTS = ("Stand_A", "Stand_A", "Stand_B", "Stand_C", "Stand_C", "Bowl_A", "Bowl_B", "Bowl_B", "Old", "Mother")
KIDS = ("Child_A", "Child_B")
SEATED = ("Sit_A", "Sit_A", "Sit_B", "Crouch")
GATE_SIZE = {"SM_MO_KingGate": 1.0, "SM_MO_Gate_A": 0.64, "SM_MO_Gate_B": 0.73, "SM_MO_Gate_C": 0.57}
GATE_FLOORS = (52.7, 63.7, 74.7, 87.0, 98.8, 110.5)


def crowd(seed=5):
    """About 2,000 people, after A1 v2: a long curving queue from each granary's shuttered counter, small loose
    groups round the lower paving, a few on the gates' walkways, and the middle of the plaza left clear."""
    rnd = random.Random(seed)
    out = []

    def put(kind, x, y, z, yaw):
        out.append(dict(mesh="SM_PE_" + kind, x=x, y=y, z=z, yaw=yaw, scale=rnd.uniform(0.94, 1.04)))

    def ground(x, y):
        r = math.hypot(x, y)
        return 0.0 if r < PLAZA_R - 0.6 else (0.16 if r < PLAZA_R else (-0.6 if r < PLAZA_R + 1.6 else APRON_Z))

    pieces = layout()
    for g in [p for p in pieces if "Granary" in p["mesh"]]:
        c, s = math.cos(math.radians(g["yaw"])), math.sin(math.radians(g["yaw"]))
        world = lambda u, v, g=g, c=c, s=s: (g["x"] + u * c - v * s, g["y"] + u * s + v * c)  # noqa: E731
        a = math.radians(30)
        cx, cy = world(25.4 * math.sin(a), -25.4 * math.cos(a))
        ex, ey = world(33.0 * math.sin(a), -33.0 * math.cos(a))
        r1, a1 = math.hypot(ex, ey), math.atan2(ey, ex)
        turn = math.copysign(1, math.sin(math.atan2(cy, cx) - math.atan2(g["y"], g["x"])))
        # out from the counter, then along the foot of the kerb
        line, n = [(cx, cy), (ex, ey)], rnd.randint(150, 215)
        r_end = PLAZA_R + 5.5
        for i in range(1, 70):
            t = min(1.0, i / 9)
            r = r1 + (r_end - r1) * t * t * (3 - 2 * t) + 1.1 * math.sin(i * 0.33)
            line.append((r * math.cos(a1 + turn * i * 1.6 / r_end), r * math.sin(a1 + turn * i * 1.6 / r_end)))
        seg, k, d = 0.0, 0, 0.0
        for i in range(n):
            d = (i // 2) * rnd.uniform(0.60, 0.66)
            while k < len(line) - 2 and d > seg + math.dist(line[k], line[k + 1]):
                seg += math.dist(line[k], line[k + 1])
                k += 1
            (x0, y0), (x1, y1) = line[k], line[k + 1]
            L = math.dist(line[k], line[k + 1])
            t = (d - seg) / L
            nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            side = (0.34 if i % 2 else -0.34) + rnd.gauss(0, 0.13)
            x, y = x0 + (x1 - x0) * t + nx * side, y0 + (y1 - y0) * t + ny * side
            face = math.degrees(math.atan2(y0 - y1, x0 - x1)) + 90 + rnd.gauss(0, 16)
            kind = rnd.choice(KIDS) if rnd.random() < 0.13 else (rnd.choice(SEATED) if i > 40 and rnd.random() < 0.05 else rnd.choice(ADULTS))
            put(kind, x, y, ground(x, y), face)
        for _ in range(13):                            # resting against the wall, where it used to be warm
            b = math.radians(rnd.choice((rnd.uniform(48, 150), rnd.uniform(-150, -28))))
            q = 24.75 if rnd.random() < 0.8 else 26.6
            x, y = world(q * math.sin(b), -q * math.cos(b))
            put(rnd.choice(SEATED[:3]), x, y, g["z"], g["yaw"] + math.degrees(b) + rnd.gauss(0, 14))
    n = 0
    while n < 640:                                     # loose groups, most of them on the lower paving
        inner = rnd.random() < 0.17
        r = rnd.uniform(96, 131) if inner else rnd.triangular(140, 186, 146)
        a = rnd.uniform(0, 2 * math.pi)
        gx, gy = r * math.cos(a), r * math.sin(a)
        if any(math.hypot(gx - p["x"], gy - p["y"]) < 31 for p in pieces if "Granary" in p["mesh"]):
            continue
        size = rnd.choice((1, 1, 2, 2, 3, 3, 4, 5, 7)) if not inner else rnd.choice((1, 1, 2, 3))
        sit = rnd.random() < 0.28
        for i in range(size):
            b = 2 * math.pi * i / size + rnd.uniform(-0.5, 0.5)
            q = 0.0 if size == 1 else 0.42 + 0.13 * size + rnd.uniform(-0.12, 0.2)
            x, y = gx + q * math.cos(b), gy + q * math.sin(b)
            kind = rnd.choice(SEATED[:3]) if sit and rnd.random() < 0.8 else (rnd.choice(KIDS) if rnd.random() < 0.2 else ("Walk" if size == 1 and rnd.random() < 0.7 else rnd.choice(ADULTS)))
            put(kind, x, y, ground(x, y), math.degrees(b) - 90 + rnd.gauss(0, 22) if size > 1 else rnd.uniform(0, 360))
            n += 1
    for g in pieces:                                   # people still live in the gates
        k = GATE_SIZE.get(g["mesh"])
        if not k:
            continue
        c, s = math.cos(math.radians(g["yaw"])), math.sin(math.radians(g["yaw"]))
        for _ in range(26 if k == 1 else 15):
            z = rnd.choice(GATE_FLOORS[:5] if k > 0.6 else (52.7, 74.7, 98.8))
            u, v = rnd.uniform(-21, 21) * k, -(16.4 + 2.0) * k
            put(rnd.choice(ADULTS[:6]), g["x"] + u * c - v * s, g["y"] + u * s + v * c, g["z"] + z * k, g["yaw"] + rnd.gauss(0, 40))
    return out


def king_position():
    k = next(p for p in layout() if p["mesh"] == "SM_MO_KingGate")
    return k["x"], k["y"], k["z"] + KING_PLATFORM_Z


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = layout()
    with open(os.path.join(here, "prologue_layout.json"), "w") as f:
        json.dump([{k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()} for p in data], f, indent=0)
    print(len(crowd()), "people;", len(data), "pieces; king stands at", tuple(round(v, 1) for v in king_position()))

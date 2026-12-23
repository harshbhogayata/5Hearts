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
    out += streets(rnd)
    return out


def streets(rnd):
    """The city behind: ring streets and lanes with houses shoulder to shoulder facing them, thinning into haze.
    Wide avenues run out through every gate."""
    out = []
    r, ring = 306.0, 0
    while r < 1980:
        street = 7.5 if ring % 3 else 13.0
        for face in (1, -1):                               # both sides of the street
            q = r + street / 2 + 7.5 if face > 0 else r - street / 2 - 7.5
            if q < 296:
                continue
            a = rnd.uniform(0, 0.05)
            while a < 2 * math.pi:
                kind = rnd.choice("AABBCCDEEFGGH")
                k = rnd.uniform(0.86, 1.12) * (1 + 0.10 * (r > 900))
                w = {"A": 21, "B": 21.5, "C": 21, "D": 22, "E": 24.5, "F": 22, "G": 13.5, "H": 22.5}[kind] * k * rnd.uniform(0.90, 0.99)
                step = w / q
                m = a + step / 2
                a += step + (rnd.uniform(2.2, 4.5) / q if rnd.random() < 0.28 else rnd.uniform(-0.6, 0.4) / q)
                if abs((math.degrees(m) + 22.5) % 45 - 22.5) < 0.9 + 1150 / q:              # the avenues
                    continue
                if rnd.random() < 0.035 + 0.10 * (r / 2000) ** 2:                           # yards and fallen houses
                    continue
                if r > 950:                                                                  # far off, roofs hide the streets: fewer will do
                    a += rnd.uniform(0.2, 1.4) * step
                    if r > 1400 and rnd.random() < 0.30:
                        continue
                x, y = q * math.cos(m), q * math.sin(m)
                yaw = math.degrees(m) - 90 if face > 0 else math.degrees(m) + 90            # fronts look onto the street
                out.append(dict(mesh=f"SM_CI_House_{kind}", x=x + rnd.gauss(0, 0.35), y=y + rnd.gauss(0, 0.35), z=APRON_Z,
                                yaw=yaw + rnd.gauss(0, 1.6), scale=k))
        r += street + 30.0 * (1.0 if r < 950 else 1.55 if r < 1400 else 2.1)
        ring += 1
    return out


PARAPET = (-124.3, -171.3, 29.75, 114.8)


def clutter(seed=23):
    """What a starving city leaves lying about: empty carts and baskets near the queues, families' shelters against the
    granaries and gates, fallen stone under the ribs, dry troughs, and lamp posts round the kerb."""
    rnd = random.Random(seed)
    out = []

    def put(m, x, y, yaw, scale=1.0, z=None):
        out.append(dict(mesh="SM_CI_" + m, x=x, y=y, z=APRON_Z if z is None else z, yaw=yaw, scale=scale))

    pieces = layout()
    for g in pieces:
        c, s = math.cos(math.radians(g["yaw"])), math.sin(math.radians(g["yaw"]))
        at = lambda u, v: (g["x"] + u * c - v * s, g["y"] + u * s + v * c)  # noqa: E731, B023
        if "Granary" in g["mesh"]:
            for u, v, m, yaw in ((9.5, -31.5, "Cart", 25), (-13.5, -29.0, "Cart", 200), (19.5, -24.5, "Baskets", 40), (-8.2, -28.2, "Baskets", 130)):
                if rnd.random() < 0.85:
                    put(m, *at(u + rnd.uniform(-1.5, 1.5), v + rnd.uniform(-1, 1)), g["yaw"] + yaw + rnd.uniform(-30, 30))
            for _ in range(5):
                b = math.radians(rnd.choice((rnd.uniform(55, 160), rnd.uniform(-160, -40))))
                put("Shelter", *at(27.6 * math.sin(b), -27.6 * math.cos(b)), g["yaw"] + math.degrees(b), rnd.uniform(0.9, 1.05))
        k = GATE_SIZE.get(g["mesh"])
        if k:
            for _ in range(9):
                u, v = rnd.choice((-1, 1)) * rnd.uniform(24, 88) * k, -rnd.uniform(24, 46) * k
                put("Rubble_" + rnd.choice("AABCC"), *at(u, v), rnd.uniform(0, 360), rnd.uniform(0.7, 1.4))
            for _ in range(5):
                put("Shelter", *at(rnd.choice((-1, 1)) * rnd.uniform(20, 60) * k, -(48 + rnd.uniform(0, 5)) * k), g["yaw"] + rnd.uniform(-25, 25))
            for u in (-1, 1):
                put("Trough", *at(u * 21 * k, -50 * k), g["yaw"])
    for i in range(48):                                    # lamp posts just outside the kerb
        a = 2 * math.pi * (i + 0.5) / 48
        put("LampPost", (PLAZA_R + 3.0) * math.cos(a), (PLAZA_R + 3.0) * math.sin(a), math.degrees(a) - 90)
    for _ in range(26):                                    # odd things out on the paving
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(PLAZA_R + 8, 214)
        x, y = r * math.cos(a), r * math.sin(a)
        if any(math.hypot(x - g["x"], y - g["y"]) < 30 for g in pieces if "Granary" in g["mesh"]):
            continue
        put(rnd.choice(("Cart", "Baskets", "Rubble_C", "Rubble_C", "Shelter")), x, y, rnd.uniform(0, 360))
    for _ in range(14):                                    # and a few chips and cracks of stone inside the kerb
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(108, 131)
        put("Rubble_C", r * math.cos(a), r * math.sin(a), rnd.uniform(0, 360), rnd.uniform(0.35, 0.7), 0.0)
    put("Parapet", *PARAPET[:2], PARAPET[3], 1.0, PARAPET[2])      # the south-west gate's balcony, where the first shot begins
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
    # the ones who came nearest, south of the doors, watching. The needle's last shot looks over their shoulders.
    ox, oy = 30.7, -95.0
    fx, fy = -ox / math.hypot(ox, oy), -oy / math.hypot(ox, oy)
    for kind, ahead, across in (("Mother", 7.4, -3.3), ("Stand_A", 8.3, -4.3), ("Child_A", 7.9, -2.5), ("Stand_C", 11.5, -6.6), ("Old", 12.4, -5.6), ("Stand_B", 13.5, -9.6),
                                ("Stand_C", 8.8, 4.0), ("Child_B", 9.3, 3.2), ("Stand_A", 9.7, 5.2), ("Bowl_B", 13.2, 7.6), ("Stand_B", 14.3, 8.7), ("Stand_A", 17.5, -3.4),
                                ("Mother", 18.6, 4.4), ("Stand_C", 19.2, 5.4), ("Stand_A", 21.0, -8.0), ("Crouch", 6.6, 6.4)):
        x, y = ox + fx * ahead + fy * across, oy + fy * ahead - fx * across
        put(kind, x, y, 0.0, math.degrees(math.atan2(-y, -x)) + 90 + rnd.gauss(0, 9))
    return out


def king_position():
    k = next(p for p in layout() if p["mesh"] == "SM_MO_KingGate")
    return k["x"], k["y"], k["z"] + KING_PLATFORM_Z


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = layout()
    with open(os.path.join(here, "prologue_layout.json"), "w") as f:
        json.dump([{k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()} for p in data], f, indent=0)
    print(len(crowd()), "people;", len(clutter()), "props;", len(data), "pieces; king stands at", tuple(round(v, 1) for v in king_position()))

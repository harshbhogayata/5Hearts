"""The plan of old Mahanagar beyond the plaza. Plain Python, so Blender and Unreal both read it.

The city grew round its warmth. Every neighbourhood has a riser in its middle: a small tower of hollow ribs that
once brought the fire bird's warm air up out of the ground, and low hollow walls that carried it from one riser to the
next (Docs/bible/rulebook.md, "shared warmth"). So streets ring their own riser, not the plaza. It's the third
year without a harvest: the river is dry, trees are bare, and in the hungry districts south and west of the river
people have pulled barricades across the avenues.

Metres, +Y north, the plaza's centre is the origin. See prologue_layout.py for the plaza itself.
"""
import math
import random
from functools import lru_cache

APRON_R, APRON_Z = 262.0, -1.2
FIRST, LAST = 299.0, 2060.0                 # where houses start, and where the last ones stand
RIVER_HALF, QUAY, BED = 52.0, 24.0, 8.5     # half the dry river's width, the paved bank beside it, and how deep it lies
AVENUE = 9.5                                # half an avenue's width
WAY = [(-6200, 3300), (-3900, 1900), (-2600, 960), (-1700, 560), (-1190, 150), (-880, -230), (-480, -500), (0, -575), (470, -520), (960, -640), (1500, -1080), (2300, -1430), (3900, -2300), (6200, -3900)]


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


@lru_cache(None)
def river_line():
    """The river's middle, a point about every 12 metres."""
    out = []
    for i in range(1, len(WAY) - 2):
        a, b, c, d = WAY[i - 1], WAY[i], WAY[i + 1], WAY[i + 2]
        n = max(2, int(math.dist(b, c) / 12))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out


@lru_cache(None)
def _river_cells():
    cells = {}
    for i, (x, y) in enumerate(river_line()):
        cells.setdefault((int(x // 190), int(y // 190)), []).append(i)
    return cells


def river(x, y):
    """How far a point is from the river's middle (999 if nowhere near), and which side: +1 is the plaza's side."""
    line, cells = river_line(), _river_cells()
    cx, cy = int(x // 190), int(y // 190)
    best, at = 999.0, None
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in cells.get((cx + i, cy + j), ()):
                d = math.hypot(x - line[k][0], y - line[k][1])
                if d < best:
                    best, at = d, k
    if at is None or at >= len(line) - 1:
        return best, 0
    (x0, y0), (x1, y1) = line[at], line[at + 1]
    L = math.dist(line[at], line[at + 1])
    s = ((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / L
    return (min(best, abs(s)) if best < 40 + 1.2 * abs(s) else best), (1 if s > 0 else -1)


def beyond(x, y):
    """Is this across the river from the plaza?"""
    line = river_line()
    k = min(range(0, len(line) - 1, 6), key=lambda i: (line[i][0] - x) ** 2 + (line[i][1] - y) ** 2)
    (x0, y0), (x1, y1) = line[k], line[k + 1]
    return (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0) < 0


def ground(x, y):
    """The height of the land: level round the plaza, then rolling gently up to hills behind the last houses."""
    r = math.hypot(x, y)
    if r <= APRON_R + 40:
        return APRON_Z
    a = math.atan2(y, x)
    hill = _smooth((r - 520) / 1500) * (31 + 17 * math.sin(2 * a + 0.6) + 9 * math.sin(3 * a + 2.4) + 5 * math.sin(5 * a + 1.0))
    roll = _smooth((r - 330) / 420) * (3.0 * math.sin(x / 190 + 0.4) * math.sin(y / 230 + 1.1) + 1.7 * math.sin(x / 97 + 2) * math.sin(y / 113))
    z = hill + roll
    d, _ = river(x, y)
    if d < 190:
        w = _smooth(1 - (d - 70) / 115)
        z += (hill * 0.45 - z) * w
    if r > 2050:
        u, v = _smooth((r - 2050) / 2300), _smooth((r - 4200) / 2600)
        z += u * max(12.0, 74 + 48 * math.sin(3 * a + 1.0) + 34 * math.sin(7 * a + 2.0) + 19 * math.sin(13 * a + 0.5) + 9 * math.sin(29 * a)) * (1 - 0.35 * v)
        z += v * max(30.0, 190 + 85 * math.sin(2 * a + 2.2) + 60 * math.sin(5 * a + 0.4) + 38 * math.sin(11 * a + 1.7) + 17 * math.sin(23 * a + 3))
    return APRON_Z + z


def avenue_angle(k, r):
    """Avenue k leaves the plaza dead straight through its gate, then bends as old roads do."""
    t = _smooth((r - 560) / 700)
    return math.radians(45 * k) + t * (0.085 * math.sin((r - 560) / 430 + 1.9 * k) + 0.05 * math.sin(2.6 * k))


def off_avenue(x, y):
    """Distance from the nearest avenue's middle."""
    r, a = math.hypot(x, y), math.atan2(y, x)
    k0 = round(math.degrees(a) / 45)
    return min(abs((a - avenue_angle(k % 8, r) + math.pi) % (2 * math.pi) - math.pi) * r for k in (k0 - 1, k0, k0 + 1))


def edge(a):
    """Where the city stops, in this direction."""
    return 1890 + 105 * math.sin(3 * a + 1) + 70 * math.sin(5 * a + 0.3)


# ------------------------------------------------------------------------------------ no two buildings in one place
class Lots:
    """Remembers what ground is taken, as turned rectangles."""
    CELL = 44.0

    def __init__(self):
        self.cells = {}

    @staticmethod
    def box(x, y, yaw, hx, hy, cx=0.0, cy=0.0):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        return (x + cx * c - cy * s, y + cx * s + cy * c, c, s, hx, hy)

    def _near(self, b):
        r = math.hypot(b[4], b[5])
        q = self.CELL
        for i in range(int((b[0] - r) // q), int((b[0] + r) // q) + 1):
            for j in range(int((b[1] - r) // q), int((b[1] + r) // q) + 1):
                yield i, j

    def free(self, b, slack=0.45):
        seen = set()
        for key in self._near(b):
            for o in self.cells.get(key, ()):
                if id(o) in seen:
                    continue
                seen.add(id(o))
                dx, dy = o[0] - b[0], o[1] - b[1]
                if dx * dx + dy * dy > (math.hypot(b[4], b[5]) + math.hypot(o[4], o[5])) ** 2:
                    continue
                cc, ss = abs(b[2] * o[2] + b[3] * o[3]), abs(b[2] * o[3] - b[3] * o[2])
                if (abs(dx * b[2] + dy * b[3]) < b[4] + o[4] * cc + o[5] * ss - slack and abs(-dx * b[3] + dy * b[2]) < b[5] + o[4] * ss + o[5] * cc - slack
                        and abs(dx * o[2] + dy * o[3]) < o[4] + b[4] * cc + b[5] * ss - slack and abs(-dx * o[3] + dy * o[2]) < o[5] + b[4] * ss + b[5] * cc - slack):
                    return False
        return True

    def take(self, b):
        for key in self._near(b):
            self.cells.setdefault(key, []).append(b)


# Each building's ground plan: (middle x, middle y, half width, half depth), from the kits' own printout
FOOT = {"House_A": (-0.7, 0, 9.4, 5.9), "House_B": (0.6, 0, 9.8, 6.2), "House_C": (0.2, 0, 9.3, 5.5), "House_D": (0.1, 0, 10.2, 5.2), "House_E": (0, 0, 11.8, 6.2), "House_F": (0.3, 0, 11.0, 5.9),
        "House_G": (0, 0, 5.5, 5.5), "House_I": (0, 0, 4.3, 4.6), "House_J": (0, -0.4, 5.2, 5.2), "House_H": (0.95, 0, 10.3, 6.3),
        "Gallery_A": (0, 0, 24.5, 8.6), "Gallery_B": (0, 0, 17.0, 8.6), "Tower_A": (1.5, 0, 7.8, 6.2), "Tower_B": (0, 0, 5.8, 5.6), "Hovel_A": (0, 0, 9, 7.6), "Hovel_B": (0, 0, 9, 7.6), "Hovel_C": (0, 0, 9, 7.6),
        "Ruin_A": (0, 0, 9, 7), "Ruin_B": (0, 0, 9, 7), "Hall": (0, 0, 20.8, 9.2), "Cistern": (0, 0, 6.5, 6.5)}
FOOT_R = {"Riser_A": 33.0, "Riser_B": 20.0, "Riser_C": 29.0}
KINDS = {"gallery": "ABBDDEFFFHHI", "common": "AABBCDDEFFGHI", "hungry": "AABCCGIJJE", "works": "AABCDEGHI"}
DUCT = 30.0                                 # one length of warm wall


@lru_cache(None)
def wards(seed=4):
    """The neighbourhoods: where each one's middle is, what sort it is, and what stands in the middle."""
    rnd = random.Random(seed)
    out = []
    for ring, (n, r0, off) in enumerate(((8, 392, 22.5), (16, 850, 11.25), (22, 1290, 8.2), (30, 1720, 5.0))):
        for i in range(n):
            a = math.radians(off + 360 / n * i + rnd.uniform(-1, 1) * (3.0 if ring else 1.2))
            r = r0 * rnd.uniform(0.94, 1.06)
            if not ring:                                          # right behind the granaries, as in A1; the king's gate is wider, so its two stand further back
                r = 376 if i in (1, 2) else rnd.uniform(302, 312)
            x, y = r * math.cos(a), r * math.sin(a)
            for _ in range(12):                                    # not in the river, nor on an avenue
                d, _s = river(x, y)
                if ring and d < 118:
                    line = river_line()
                    q = min(line, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                    L = max(1.0, math.hypot(x - q[0], y - q[1]))
                    x, y = x + (x - q[0]) / L * 14, y + (y - q[1]) / L * 14
                if ring and off_avenue(x, y) < 48:
                    k = round(math.degrees(math.atan2(y, x)) / 45)
                    b = avenue_angle(k % 8, math.hypot(x, y))
                    s = 1 if math.sin(math.atan2(y, x) - b) > 0 else -1
                    x, y = x - s * math.sin(b) * 12, y + s * math.cos(b) * 12
            far = beyond(x, y)
            r = math.hypot(x, y)
            kind = "gallery" if ring == 0 else "hungry" if (far and rnd.random() < 0.85) or (ring == 3 and rnd.random() < 0.4) else "works" if rnd.random() < 0.14 else "common"
            mid = rnd.choices(("Riser_A", "Riser_B", "Riser_C", "Cistern", None),
                              ((1, 0, 0, 0, 0), (5, 4, 1, 1, 0), (2, 4, 2, 2, 2), (1, 3, 2, 2, 4))[ring])[0]
            if kind == "hungry" and mid == "Riser_A" and rnd.random() < 0.6:
                mid = "Riser_C"
            out.append(dict(x=x, y=y, kind=kind, mid=mid, ring=ring, yaw=rnd.uniform(0, 360), scale=rnd.uniform(0.96, 1.04) if ring == 0 else rnd.uniform(0.84, 1.1) if mid and "Riser" in mid else 1.0,
                            grid=rnd.random() < (0.0 if ring == 0 else 0.55), turn=math.degrees(math.atan2(y, x)) + rnd.uniform(-24, 24)))
    return out


def _put(out, m, x, y, yaw, scale=1.0, z=None):
    out.append(dict(mesh="SM_CI_" + m, x=x, y=y, z=ground(x, y) if z is None else z, yaw=yaw, scale=scale))


def ducts():
    """Which risers are joined, inner ring to outer: (from, to). Some were never mended after they fell."""
    ws = [w for w in wards() if w["mid"] and "Riser" in w["mid"]]
    out = []
    for w in ws:
        inner = [v for v in ws if v["ring"] < w["ring"] and v["ring"] >= w["ring"] - 2]
        if inner:
            v = min(inner, key=lambda v: math.hypot(v["x"] - w["x"], v["y"] - w["y"]))
            if math.hypot(v["x"] - w["x"], v["y"] - w["y"]) < 640:
                out.append((v, w))
    first = sorted((w for w in ws if w["ring"] == 0), key=lambda w: math.atan2(w["y"], w["x"]))
    return out, first


@lru_cache(None)
def city(gates=(), seed=17):
    """Every building beyond the plaza. gates: ((x, y, yaw, half width, half depth), ...) already standing."""
    rnd = random.Random(seed)
    out, lots = [], Lots()
    for g in gates:
        lots.take(Lots.box(*g))

    def ok(x, y, pad):
        r = math.hypot(x, y)
        if r < FIRST + pad or r > edge(math.atan2(y, x)) or off_avenue(x, y) < AVENUE + 1.5 + pad:
            return False
        return river(x, y)[0] > RIVER_HALF + QUAY + pad * 0.8

    def build(m, x, y, yaw, scale=1.0, must=False):
        cx, cy, hx, hy = (0, 0, FOOT_R[m], FOOT_R[m]) if m in FOOT_R else FOOT[m]
        b = Lots.box(x, y, yaw, hx * scale, hy * scale, cx * scale, cy * scale)
        if not (must or (ok(b[0], b[1], min(hx, hy) * scale) and lots.free(b))):
            return False
        lots.take(b)
        _put(out, m, x, y, yaw, scale)
        return True

    ws = wards()
    for w in ws:                                                          # what the neighbourhoods grew round
        if w["mid"]:
            build(w["mid"], w["x"], w["y"], w["yaw"], w["scale"], must=True)
        x, y, r = w["x"], w["y"], FOOT_R.get(w["mid"], 9.0) * w["scale"]
        w["open"] = r + rnd.uniform(9, 15)                               # the square round it
        for _ in range(rnd.randint(2, 6)):
            a, q = rnd.uniform(0, 2 * math.pi), r + rnd.uniform(4.5, 8)
            _put(out, "Tree_" + rnd.choice("ABC"), x + q * math.cos(a), y + q * math.sin(a), rnd.uniform(0, 360), rnd.uniform(0.75, 1.25))
        for _ in range(rnd.randint(1, 4)):
            a, q = rnd.uniform(0, 2 * math.pi), r + rnd.uniform(2, 8)
            _put(out, rnd.choice(("Cart", "Trough", "Shelter", "Shelter", "Rubble_A", "Baskets")), x + q * math.cos(a), y + q * math.sin(a), rnd.uniform(0, 360))
    pairs, _first = ducts()
    for v, w in pairs:                                                    # the warm walls between them, with a lane down each side
        L = math.hypot(w["x"] - v["x"], w["y"] - v["y"])
        ux, uy = (w["x"] - v["x"]) / L, (w["y"] - v["y"]) / L
        a, b = FOOT_R[v["mid"]] * v["scale"] * 0.80, L - FOOT_R[w["mid"]] * w["scale"] * 0.80
        n = max(1, round((b - a) / DUCT))
        k = (b - a) / (n * DUCT)
        yaw = math.degrees(math.atan2(uy, ux))
        fallen = {rnd.randrange(n) for _ in range(n // 5)} if w["ring"] > 1 else ({rnd.randrange(n)} if rnd.random() < 0.4 else set())
        for i in range(n):
            q = a + (i + 0.5) * DUCT * k
            x, y = v["x"] + ux * q, v["y"] + uy * q
            if off_avenue(x, y) < AVENUE + 3 or river(x, y)[0] < RIVER_HALF + 8:          # a gap where a street or the river crosses
                continue
            if i in fallen:
                for _ in range(3):
                    _put(out, "Rubble_B", x + rnd.uniform(-9, 9) * ux, y + rnd.uniform(-9, 9) * uy, rnd.uniform(0, 360), rnd.uniform(0.9, 1.5))
                continue
            _put(out, "Duct", x, y, yaw, k, ground(x, y))
            lots.take(Lots.box(x, y, yaw, DUCT / 2 * k, 4.6))
    for k in range(8):                                                    # long gallery houses look onto the plaza between its gates
        for side in (-1, 1):
            for off, m in ((44, "Gallery_A"), (91, "Gallery_B")):
                a = math.radians(45 * k) + side * off / 314
                build(m, 314 * math.cos(a), 314 * math.sin(a), math.degrees(a) - 90 + rnd.gauss(0, 0.8), rnd.uniform(0.95, 1.04))
    for w in ws:                                                          # the tall ones, near each square
        want = {"gallery": 9, "common": 6, "works": 4, "hungry": 3}[w["kind"]]
        for _ in range(want * 5):
            if want <= 0:
                break
            a, q = rnd.uniform(0, 2 * math.pi), w["open"] + rnd.uniform(9, 90)
            m = rnd.choice(("Tower_A", "Tower_B", "Gallery_A", "Gallery_B") if w["kind"] == "gallery" else ("Tower_A", "Tower_B", "Gallery_B", "Hall") if w["kind"] == "works" else ("Tower_A", "Tower_B", "Gallery_B"))
            want -= build(m, w["x"] + q * math.cos(a), w["y"] + q * math.sin(a), math.degrees(a) - 90 if not w["grid"] else w["turn"] + 90 * rnd.randrange(4), rnd.uniform(0.9, 1.08))
    for _ in range(30):                                                   # water towers, wherever they fit
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(325, 1700)
        build("Cistern", r * math.cos(a), r * math.sin(a), rnd.uniform(0, 360), rnd.uniform(0.9, 1.15))

    def mine(w, x, y):
        """Does this spot belong to ward w, clear of the lane between it and the next?"""
        d = math.hypot(x - w["x"], y - w["y"])
        return all(math.hypot(x - v["x"], y - v["y"]) - d > 15 for v in w["next"])

    for w in ws:
        w["next"] = sorted((v for v in ws if v is not w), key=lambda v: math.hypot(v["x"] - w["x"], v["y"] - w["y"]))[:9]
        far = math.hypot(w["x"], w["y"])
        sparse = _smooth((far - 850) / 900)                                # far off, roofs hide the streets: fewer will do
        poor = w["kind"] == "hungry"

        def one(x, y, yaw, w=w, sparse=sparse, poor=poor):
            r = math.hypot(x, y)
            gone = _smooth((r - edge(math.atan2(y, x)) + 420) / 420) ** 1.4
            if rnd.random() < 0.03 + 0.16 * sparse + 0.75 * gone + (0.06 if poor else 0) or not mine(w, x, y):
                return
            if poor and rnd.random() < 0.40:
                m = "Hovel_" + rnd.choice("ABC")
            elif rnd.random() < (0.075 if poor else 0.02):
                m = "Ruin_" + rnd.choice("AB")
            elif w["kind"] == "works" and rnd.random() < 0.05:
                m = "Hall"
            else:
                m = "House_" + rnd.choice(KINDS[w["kind"]])
            k = rnd.uniform(0.88, 1.12) * (1 + 0.10 * sparse)
            a = yaw + rnd.gauss(0, 4.5 if poor else 1.6)
            if not build(m, x + rnd.gauss(0, 0.3), y + rnd.gauss(0, 0.3), a, k):       # something's in the way: a narrow house may still fit
                t = math.radians(a)
                any(build("House_" + rnd.choice("GIIJ"), x + d * math.cos(t), y + d * math.sin(t), a, k * 0.92) for d in (0, 5, -5))

        def width():
            return rnd.choice((21, 21.5, 22, 22.5, 24, 13.5)) * (1 + 0.35 * sparse) * rnd.uniform(0.94, 1.08)

        if w["grid"]:                                                     # rows of streets, turned their own way
            t = math.radians(w["turn"])
            c, s = math.cos(t), math.sin(t)
            v, face = -260.0, 1
            while v < 260:
                u = -260.0 + rnd.uniform(0, 8)
                while u < 260:
                    step = width()
                    u += step / 2
                    if math.hypot(u, v) > w["open"] + 8:
                        one(w["x"] + u * c - v * s, w["y"] + u * s + v * c, w["turn"] + (0 if face > 0 else 180))
                    u += step / 2 + (rnd.uniform(3.5, 6) if rnd.random() < 0.22 else 0)
                v += 15.4 if face > 0 else 15.4 + rnd.choice((6.5, 6.5, 9.0))      # back to back, then a street
                face = -face
        else:                                                             # rings of streets round the riser
            q, face = w["open"] + 8, 1
            while q < 275:
                a = rnd.uniform(0, 0.3)
                stop = a + 2 * math.pi
                while a < stop:
                    step = width() / q
                    m = a + step / 2
                    one(w["x"] + q * math.cos(m), w["y"] + q * math.sin(m), math.degrees(m) + (90 if face > 0 else -90))
                    a += step + (rnd.uniform(3.5, 6) / q if rnd.random() < 0.22 else 0)
                q += 15.4 if face > 0 else 15.4 + rnd.choice((6.5, 6.5, 9.0))
                face = -face
    for w in ws:                                                          # and small ones wherever a gap was left, as cities do
        r = math.hypot(w["x"], w["y"])
        for _ in range(260 if r < 700 else 170 if r < 1000 else 60 if r < 1500 else 0):
            q, a = 200 * math.sqrt(rnd.uniform(0.02, 1)), rnd.uniform(0, 2 * math.pi)
            x, y = w["x"] + q * math.cos(a), w["y"] + q * math.sin(a)
            if q > w["open"] + 7 and mine(w, x, y):
                face = w["turn"] + 90 * rnd.randrange(4) if w["grid"] else math.degrees(a) + rnd.choice((90, -90))
                build(rnd.choice(("House_G", "House_I", "House_J", "House_J", "Hovel_A", "Hovel_C") if w["kind"] == "hungry" else ("House_G", "House_I", "House_I", "House_J")), x, y, face, rnd.uniform(0.82, 1.0))
    for w in ws:
        w.pop("next", None)
    # the avenues: bare trees near the plaza, and barricades where the hungry districts begin
    for k in range(8):
        for i in range(60):
            r = 300 + 26 * i
            a = avenue_angle(k, r)
            for s in (-1, 1):
                x, y = r * math.cos(a) - s * (AVENUE - 2.2) * math.sin(a), r * math.sin(a) + s * (AVENUE - 2.2) * math.cos(a)
                if i < 34 and river(x, y)[0] > RIVER_HALF + 6 and rnd.random() < 0.72:
                    _put(out, "Tree_" + rnd.choice("ABC"), x, y, rnd.uniform(0, 360), rnd.uniform(0.7, 1.2))
    cold = [w for w in ws if w["mid"] == "Riser_A"]                        # people burn what they have at the foot of the cold towers
    for i, w in enumerate(sorted(cold, key=lambda w: abs(math.degrees(math.atan2(w["y"], w["x"])) - 112.5))):
        if i in (0, 4, 7):
            _put(out, "Smoke_A", w["x"], w["y"], 14.0 * i, 0.62 if i == 0 else 0.5, ground(w["x"], w["y"]) + 47 * w["scale"])
    for b in barricades():
        _put(out, "Barricade", b["x"], b["y"], b["yaw"], 1.0)
        if b["smoke"]:
            _put(out, "Smoke_" + b["smoke"], b["x"] + 3, b["y"] + 2, b["turn"], b["scale"])
    # along the dry river
    line = river_line()
    for i in range(0, len(line) - 1, 3):
        (x0, y0), (x1, y1) = line[i], line[i + 1]
        if math.hypot(x0, y0) > 1900:
            continue
        L = math.dist(line[i], line[i + 1])
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for s in (-1, 1):
            if rnd.random() < 0.8:
                q = s * (RIVER_HALF + rnd.uniform(9, 15))
                x, y = x0 + nx * q, y0 + ny * q
                if off_avenue(x, y) > AVENUE + 4:
                    _put(out, "Tree_" + rnd.choice("ABC"), x, y, rnd.uniform(0, 360), rnd.uniform(0.8, 1.3))
        if rnd.random() < 0.55:                                          # boats lie where the water left them
            q = rnd.uniform(-0.78, 0.78) * RIVER_HALF
            _put(out, "Barge", x0 + nx * q, y0 + ny * q, yaw + rnd.gauss(0, 28), rnd.uniform(0.8, 1.15), ground(x0, y0) - BED + 0.25)
    return out


@lru_cache(None)
def barricades():
    """Across the avenues south and west of the river, and a few nearer in. Some are burning."""
    out = []
    rnd = random.Random(9)
    for k in range(8):
        for r in (700, 905, 1130, 1400):
            a = avenue_angle(k, r)
            x, y = r * math.cos(a), r * math.sin(a)
            far = beyond(x, y)
            if river(x, y)[0] < RIVER_HALF + 14 or not (far or (k in (1, 2, 3) and r in (905, 1400))):
                continue
            smoke = rnd.choice("AABB") if (far and rnd.random() < 0.62) or not far else ""
            out.append(dict(x=x, y=y, yaw=math.degrees(a) - 90, smoke=smoke, turn=rnd.uniform(-14, 14), scale=rnd.uniform(0.75, 1.25)))
    return out


if __name__ == "__main__":
    import collections
    import time
    t = time.time()
    c = city()
    print(len(c), "pieces in", round(time.time() - t, 1), "s;", len(wards()), "wards", collections.Counter(w["kind"] for w in wards()), collections.Counter(w["mid"] for w in wards()))
    print(collections.Counter(p["mesh"][6:] for p in c))

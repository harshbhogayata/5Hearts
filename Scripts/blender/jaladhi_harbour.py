"""The harbour of the three kings: the six review pictures asked for in Docs/build/jaladhi-harbour-plan.md.

One town, built once, photographed six times, so the same roof, dock, bridge ends, neighbours and waterline are in every picture.
It stands on the bigger layout (jaladhi_big.py, "pass 3"), which is still a study: nothing here changes a shared number, a script or the
tracker. Where the plan asks for something the December build lacked, it is added here and listed in Docs/build/jaladhi-harbour-review.md.

    python3 Scripts/blender/jaladhi_harbour.py build                 # about 13 minutes; needs 5 GB of memory
    python3 Scripts/blender/jaladhi_harbour.py view 01 [--size 1440x810] [--samples 32]      # 01 to 06, one at a time (6 to 10 minutes each, up to 6 GB)
    python3 Scripts/blender/jaladhi_harbour.py check                 # measures each picture's pass conditions and the scale questions, and draws a north-up plan
    python3 Scripts/blender/jaladhi_harbour.py view 07 --size 1200x675 --samples 20          # a frame from the bottom of the steps, lens tilted up
    python3 Scripts/blender/jaladhi_harbour.py held                  # that frame with the Held Sea drawn in at 900 m and at 2,100 m (Q-004)
    python3 Scripts/blender/jaladhi_harbour.py sheet                 # the six pictures on one sheet

Output: Renders/blender/world/jaladhi/harbour/ (not in Git). The finished pictures are copied to Docs/references/harbour/ by hand.
"""
import json
import math
import os
import random
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import jaladhi_water_shot as WS  # noqa: E402
import ocean as O  # noqa: E402

arg, log = WS.arg, WS.log
ROOT = WS.OUT if os.path.basename(WS.OUT) != "harbour" else os.path.dirname(WS.OUT)      # this file may be loaded twice: as the script and as a module
OUT = WS.OUT = os.path.join(ROOT, "harbour")
BLEND = os.path.join(OUT, "harbour.blend")
PLACES = os.path.join(OUT, "places.json")

# ---------------------------------------------------------------------------- where things are (pass 3 study; metres, +x east, +y north)
HOME = (618.0, -66.0)            # jaladhi_big.NEELA_HOUSE
HOME_FACES = 140.0               # her door looks south-east, toward the dive site and the sunrise: degrees east of north
STEPS_FOOT = (34.0, -245.0)      # the water steps: down the north slope of the market wrist into the sheltered water
STEPS_TOP = (30.0, -268.5)
GATE_Z = 16.5                    # where the steps stop climbing: the market floor is 15 m up (jaladhi_big.MARKET_FLOOR_Z)
BRIDGE_Y = (-282.0, -270.0)      # the plank bridge: where it leaves the Palm's thumb and where it lands on the wrist's western tip (found on the stone)
SLIP = (80.0, -346.0)            # Mohan's slipway, outside the little finger
TOWER = (900.0, 1000.0)          # the hero tower the Held Sea stands round (jaladhi_constants.HELD_SEA_TOWER)
SUN = dict(elevation=22.0, azimuth=118.0)        # an hour after sunrise, over the east king's shoulder: gold in the light, blue in the shade
VARUN_AT, FOREDECK_Z = 4.2, 1.24  # on Revati's boat: the boy stands this far forward of her middle, on the foredeck, this high over the sea
REVATI_AT = (0.2, 0.35, -0.03)   # and Revati sits on the rowing thwart: forward, to one side, and where her feet come


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def turn(yaw):
    """Local (x right, -y front) to the world for something facing `yaw` degrees east of north."""
    a = math.radians(180.0 - yaw)
    c, s = math.cos(a), math.sin(a)
    return a, lambda p, at: np.array([at[0] + p[0] * c - p[1] * s, at[1] + p[0] * s + p[1] * c, at[2] + (p[2] if len(p) > 2 else 0.0)])


class Yard:
    """The new parts of the town, and a list of named places for the cameras and the checks."""

    def __init__(self, stone, mats, cast, coll):
        import bpy
        self.bpy, self.stone, self.mats, self.cast, self.coll = bpy, stone, mats, cast, coll
        self.r = np.random.default_rng(2027)
        self.at = {}            # name -> world place
        self.homes = 0          # households added

    def put(self, made, name, at, faces, coll=None):
        """Set a kit piece in the world. Returns a function from its own places to the world's."""
        mk, info = made
        o = mk.build(name, self.mats, coll or self.coll)
        a, to = turn(faces)
        at = np.array([at[0], at[1], at[2] if len(at) > 2 else 0.0])
        o.location, o.rotation_euler = at.tolist(), (0, 0, a)
        return (lambda p: to(p, at)), info

    def link(self, a, b, seed=1, sag=None, name="walk"):
        """A plank walk from a to b."""
        import jaladhi_elbow as E
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        ln = float(math.hypot(d[0], d[1]))
        mk, info = E.link(seed, ln, float(d[2]), sag=sag)
        o = mk.build(name, self.mats, self.coll)
        o.location, o.rotation_euler = a.tolist(), (0, 0, math.atan2(d[1], d[0]))
        on = info["yard"]["on"]
        return lambda t: a + np.array([d[0] * t, d[1] * t, float(on(np.array([t]))[0][2])])

    def person(self, pose, at, faces, only=None, size=1.0, name="someone", coll=None):
        import dressed as DR
        o = DR.put(self.cast, pose, at, 180.0 - faces, self.r, coll or self.coll, only)
        o.name, o.scale = name, (size,) * 3
        return o

    def down(self, x, y, z=200.0, far=None):
        h = self.stone.ray([x, y, z], (0, 0, -1), far or z + 80)
        return None if h is None else h[0]

    def up(self, x, y, z=0.3, far=300.0):
        h = self.stone.ray([x, y, z], (0, 0, 1), far)
        return None if h is None else h[0]


# ---------------------------------------------------------------------------- the east elbow (plan, section 2)
def elbow(Y, T, fleet):
    """Neela's home under the stone, the walk to it, and the neighbours: on stone, under stone, afloat."""
    import jaladhi_elbow as E
    import jaladhi_homes as JH
    r, at = Y.r, Y.at
    H = np.array([*HOME, 0.0])
    to, info = Y.put(E.neela_house(), "SET-10_neela_house", H, HOME_FACES)
    y = info["yard"]
    for k in ("bridge", "door", "table", "hatch", "moor", "skiff", "ladder", "bucket", "rain"):
        at["home_" + k] = to(y[k])
    at["home"], at["home_roof"] = H + [0, 0, 3.0], to((0.6, -0.6, info["h"]))
    at["home_seats"] = [to(p) for p in y["seats"]]
    at["home_piles"] = [to((px, py, 0.0)) for px, py in y["piles"]]
    c = Y.up(*HOME)
    at["home_ceiling"] = float(c[2]) if c is not None else None
    tb = E.breakfast_table()[0].build("SET-11_breakfast_table", Y.mats, Y.coll)       # its own object, so it lifts out for the Crown ending
    tb.location, tb.rotation_euler = at["home_table"].tolist(), (0, 0, turn(HOME_FACES)[0] + 0.2)
    Y.homes += 1
    # Neela and Varun at the edge of the low deck, feet in the sea (stand-ins from the town's cast, for scale and for the view from the bridge)
    f = HOME_FACES
    for i, (p, size, only) in enumerate(zip(at["home_seats"], (1.0, 0.74), ("woman", "man"))):
        fwd = np.array([math.sin(math.radians(f)), math.cos(math.radians(f)), 0])
        Y.person("sit", p + fwd * 0.30 + [0, 0, -0.45 * size], f + (12 if i else -8), only, size, "char_neela" if i == 0 else "char_varun")
    # the net maker's, 20 m up the lane: its terrace is the crossroads of the upper walks
    L1 = np.array([602.5, -46.5, 0.0])
    d = at["home_bridge"] - L1
    lf = math.degrees(math.atan2(d[0], d[1]))
    lo, li = Y.put(E.net_loft(), "home_net_loft", L1, lf)
    ly = li["yard"]
    at["loft"], at["loft_south"], at["loft_north"] = L1 + [0, 0, 4.4], lo(ly["south"]), lo(ly["north"])
    on = Y.link(at["loft_south"], at["home_bridge"], 3, name="walk_home")             # the upper bridge to her porch
    at["walk_home"] = [on(t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    Y.person("walk", on(0.62) + [0, 0, 0.04], lf, None, 1.0)
    for p, pose in zip(ly["stand"], ("stand", "crouch", "talk")):
        Y.person(pose, lo(p), lf + float(r.uniform(-80, 80)))
    Y.homes += 1
    # the shared landing on the arm: hung where the stone comes low enough to reach, two galleries and a ladder
    best = None
    for x in np.arange(584, 604, 2.0):
        for yy in np.arange(-14, 14, 2.0):
            c = Y.up(x, yy)
            if c is not None and 7.0 < c[2] < 9.5 and (best is None or abs(c[2] - 8.2) < abs(best[2] - 8.2)):
                best = c
    best = best if best is not None else np.array([594.0, -2.0, 8.0])
    g0 = np.array([best[0], best[1], 4.7])
    wall = math.degrees(math.atan2(g0[0] - L1[0], g0[1] - L1[1]))           # the landing faces back down the lane
    go, gi = Y.put(E.gallery(31, 8.0, 2.4, float(best[2] - 4.7), hoist=False), "home_shared_landing", g0, wall + 180)
    at["landing"], at["landing_ceiling"] = g0, float(best[2])
    on = Y.link(at["loft_north"], go((0.0, -2.4, 0.0)), 4, name="walk_landing")
    at["walk_landing"] = [on(t) for t in (0.0, 0.5, 1.0)]
    for t in (0.3, 0.7):
        Y.person("walk", on(t) + [0, 0, 0.04], wall + (0 if t < 0.5 else 180))
    for p in gi["yard"]["stand"][:2]:
        Y.person("talk", go(p), wall + float(r.uniform(-60, 60)))
    # up the armour: galleries under the lips of the scales on the arm's outer face, a short ladder from each to the next, homes on them,
    # and at the top the crowded home with its hoist
    face, prev, n = 90.0, None, 0
    for z in np.arange(8.5, 64.0, 5.2):
        yy = 6.0 + 7.0 * math.sin(z * 0.23)
        h = Y.stone.ray([690.0, yy, z], (-1, 0, 0), 140)
        if h is None:
            continue
        p, nrm = h[0], h[1]
        face = math.degrees(math.atan2(nrm[0], nrm[1]))
        lip = Y.stone.ray(p + nrm * 1.2 + [0, 0, 0.3], (0, 0, 1), 12)
        drop = float(lip[2]) if lip is not None else 3.4
        top = z > 58
        made = E.crown_home(41) if top else E.gallery(60 + n, float(r.uniform(5.0, 7.5)), 1.9, min(drop, 5.5), hoist=(n == 3), home=True)
        go2, gi2 = Y.put(made, "home_crown" if top else f"home_gallery{n}", p + nrm * 0.25, face)
        here = go2((0.0, -1.0, 0.0))
        if prev is not None:
            lad = E.Maker(90 + n)
            lad.ladder(prev + [0, 0, 0.0], here + [0, 0, 0.6], 0.46)
            lad.build(f"home_ladder{n}", Y.mats, Y.coll)
        else:
            on = Y.link(go((2.5, -2.4, 0.0)), here, 7, name="walk_armour")       # from the shared landing out to the first of them
            at["walk_armour"] = [on(0.0), on(1.0)]
        if not top and n % 2 == 1:
            T.put(f"house{int(r.integers(JH.HOUSES))}s", go2((float(r.uniform(-1, 1)), -0.9, 0.3)), turn(face)[0], 0.55, "homes")
            Y.homes += 1
        for q in gi2["yard"]["stand"][: int(r.integers(1, 3))]:
            Y.person(str(r.choice(["stand", "talk", "haul"])), go2(q), face + float(r.uniform(-70, 70)))
        if "hauler" in gi2["yard"]:
            Y.person("haul", go2(gi2["yard"]["hauler"]), face)
            at["hoist" if not top else "crown_hoist"] = go2(gi2["yard"]["load"])
        prev, n = here, n + 1
        if top:
            at["crown_home"] = p
            Y.homes += 3
    at["galleries"] = n
    # afloat: the shared kitchen in a broken hull, across the lane from the loft, with a dock on drums at its gangway
    K0 = np.array([586.0, -34.0, 0.0])
    ko, ki = Y.put(E.kitchen_hull(), "home_kitchen_hull", K0, 118.0)
    at["kitchen"], at["kitchen_fires"] = K0, [ko(p) for p in ki["yard"]["fires"]]
    for p in ki["yard"]["seats"][:5]:
        Y.person("sit", ko(p) + [0, 0, -0.45], 118.0 + (0 if p[1] > -4.0 else 180))
    for p in ki["yard"]["stand"][:2]:
        Y.person("stand", ko(p), 118.0 + 180)
    gw = ko(ki["yard"]["gangway"])
    do, di = Y.put(E.float_dock(25, 3), "home_kitchen_dock", gw + turn(118.0)[1]((3.6, -0.4, 0.0), np.zeros(3)) * [1, 1, 0] - [0, 0, gw[2]], 118.0)
    at["kitchen_dock"], at["kitchen_gangway"] = do((0, 0, 0.26)), gw
    Y.homes += 6                      # six families cook here
    # the boat painter's slip, in the shade and out of the wind, with a boat hauled out and her new eye wet
    P0 = np.array([597.0, -90.0, 0.0])
    po, pi = Y.put(E.painter_slip(), "home_painter_slip", P0, 100.0)
    at["painter"] = P0
    WS.boat(fleet, "rowboat", *po(pi["yard"]["cradle"])[:2], turn(100.0)[0], 0.42, 1.0, 0.0)
    for p, pose in zip(pi["yard"]["stand"], ("crouch", "stand")):
        Y.person(pose, po(p), 100.0 + 90)
    Y.homes += 1
    # the trader's loading deck at the mouth of the lane, clear of the stone, two boats alongside
    T0 = np.array([641.0, -112.0, 0.0])
    tro, ti = Y.put(E.trader_deck(), "home_trader_deck", T0, 165.0)
    at["trader"] = T0
    for p, nm in zip(ti["yard"]["berths"], ("fishing", "rowboat")):
        WS.boat(fleet, nm, *tro(p)[:2], turn(165.0)[0] + 0.1)
    for p, pose in zip(ti["yard"]["stand"], ("haul", "talk", "stand")):
        Y.person(pose, tro(p), 165.0 + float(r.uniform(-90, 90)))
    Y.homes += 1
    # the rest of the neighbourhood: households on their own pilings along both sides of the lane, none on Neela's.
    # The lane itself stays open water: wide enough for two boats to pass and for the ferry to pole between stops.
    lane = [(662.0, -150.0), (636.0, -92.0), (612.0, -80.0), (596.0, -58.0), (592.0, -26.0), (600.0, -8.0)]
    at["lane"] = lane
    seg = lambda p: min(_seg_d(p, lane[i], lane[i + 1]) for i in range(len(lane) - 1))  # noqa: E731
    taken = [(HOME[0], HOME[1], 12.5), (L1[0], L1[1], 8.5), (K0[0], K0[1], 10.5), (P0[0], P0[1], 9.5), (T0[0], T0[1], 9.5), (g0[0], g0[1], 6.0)]
    for m_, rad in ((16.0, 9.0), (28.0, 10.0), (40.0, 11.0), (54.0, 11.0)):     # the way in to her dock stays open water, and so does what the bridge looks across
        for off in (-22.0, 0.0, 26.0):
            q = H + m_ * np.array([math.sin(math.radians(HOME_FACES + off)), math.cos(math.radians(HOME_FACES + off)), 0.0])
            taken.append((q[0], q[1], rad))
    for t in (0.25, 0.5, 0.75):
        q = at["loft_south"] + (at["home_bridge"] - at["loft_south"]) * t
        taken.append((q[0] - 6.0, q[1] - 4.0, 7.0))
    want, tries = 19, 0
    while want and tries < 4000:
        tries += 1
        x, yy = float(r.uniform(566, 668)), float(r.uniform(-150, 6))
        dl = seg((x, yy))
        if not 7.5 < dl < 30 or any(math.hypot(x - a, yy - b) < c + 5.0 for a, b, c in taken):
            continue
        if Y.down(x, yy, 14.0, 16.0) is not None:                      # stone in the way
            continue
        c = Y.up(x, yy)
        roofed = c is not None
        tall = roofed and c[2] > 14 and r.random() < 0.3
        i = int(r.integers(JH.HOUSES))
        near = min(lane, key=lambda q: math.hypot(q[0] - x, q[1] - yy))
        faces = math.degrees(math.atan2(near[0] - x, near[1] - yy)) + float(r.uniform(-25, 25))      # doors to the lane
        z = float(r.uniform(2.6, 4.4))
        T.put(f"house{i}w", (x, yy, z), turn(faces)[0], float(r.uniform(0.95, 1.1)), "homes", (float(r.normal(0, 0.02)), float(r.normal(0, 0.03))))
        if tall:
            T.put(f"house{int(r.integers(JH.HOUSES))}s", (x + float(r.uniform(-0.6, 0.6)), yy + float(r.uniform(-0.6, 0.6)), z + 5.3), turn(faces)[0] + 0.4, 0.9, "homes")
            Y.homes += 1
        T.folk(random.Random(tries), (x + 2.6 * math.sin(math.radians(faces)), yy + 2.6 * math.cos(math.radians(faces)), z + 0.02))
        taken.append((x, yy, 4.5))
        Y.homes += 1
        want -= 1
    at["elbow_households"] = Y.homes
    # the ferry raft, poling up the lane between stops; washing and paper fish from house to house
    import boats_raft as BR
    try:
        rc = BR.raft("intact")
        rc = rc[0] if isinstance(rc, (tuple, list)) else rc
        if rc.name in [q.name for q in Y.bpy.context.scene.collection.children]:
            Y.bpy.context.scene.collection.children.unlink(rc)
        fleet["raft"] = rc
        WS.boat(fleet, "raft", 621.0, -86.0, math.radians(35))
        at["ferry"] = (621.0, -86.0)
    except Exception as e:     # the raft is dressing; the neighbourhood stands without it
        log("no raft:", e)
    import jaladhi_city as C
    rr = random.Random(9)
    hs = [np.array([a, b, 7.0]) for a, b, c in taken[6:] if c == 4.5]
    for p in hs[::2]:
        q = min((h for h in hs if 6 < np.linalg.norm(h - p) < 26), key=lambda h: np.linalg.norm(h - p), default=None)
        if q is not None:
            C.line(p, q, rr)
    log("elbow:", Y.homes, "households,", n, "galleries, ceiling over home", at["home_ceiling"])


def _seg_d(p, a, b):
    p, a, b = np.asarray(p[:2], float), np.asarray(a, float), np.asarray(b, float)
    t = np.clip(((p - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)
    return float(np.linalg.norm(p - a - t * (b - a)))


# ---------------------------------------------------------------------------- the market wrist: steps, bridge, ledge, slip (plan, section 1)
def wrist(Y, T, fleet, stone_mat):
    """The water steps cut into the wrist with Revati's mooring below them, the plank bridge across the race to the Palm's thumb, the ledge
    round the heel of the hand, and Mohan's slipway outside the little finger."""
    import bpy
    import jaladhi_elbow as E
    import king_kit as K
    from town_mesh import MB
    import town_parts as P
    r, at = Y.r, Y.at
    # the steps: as wide as a street at the water, narrowing to the gate; each tread follows the stone under it
    f0, t0 = np.array(STEPS_FOOT), np.array(STEPS_TOP)
    d = unit(t0 - f0)
    s = np.array([d[1], -d[0]])
    run = float(np.linalg.norm(t0 - f0)) + 4.0
    n = int(run / 0.36)
    n0 = n
    v, f, z, zs = [], [], -1.6, []
    for k in range(n0):
        a0, a1 = -4.0 + run * k / n0, -4.0 + run * (k + 1) / n0 + 0.03
        c = f0 + d * (a0 + a1) / 2
        half = 7.5 - 1.5 * k / n0 + 0.15 * math.sin(k * 1.3)
        g = [Y.down(*(c + s * q), 60.0) for q in np.linspace(-half * 0.8, half * 0.8, 5)]     # no stone stands up through a tread
        g = max((q[2] for q in g if q is not None), default=None)
        z = max(z + 0.17, (g + 0.12) if g is not None else z)
        if z > GATE_Z:                                       # the gate: the market floor, a little above it where the cuff is thick
            break
        zs.append(z)
        q = [c + d * (a0 - (a0 + a1) / 2) - s * half, c + d * (a0 - (a0 + a1) / 2) + s * half, c + d * (a1 - (a0 + a1) / 2) + s * half, c + d * (a1 - (a0 + a1) / 2) - s * half]
        b = len(v)
        v += [(*p, z + float(r.normal(0, 0.008))) for p in q] + [(*p, z - 2.6) for p in q]
        f += [(b, b + 1, b + 2, b + 3), (b + 4, b + 5, b + 1, b), (b + 7, b + 4, b, b + 3), (b + 5, b + 6, b + 2, b + 1)]
    K.mesh_object("SET-15_water_steps", np.array(v), np.array(f), stone_mat, Y.coll, smooth=False)
    k0 = int(np.argmin(np.abs(np.array(zs) - 0.0)))
    foot = f0 + d * (-4.0 + run * k0 / n0)
    at["steps_foot"], at["steps_top"] = np.array([*foot, 0.0]), np.array([*(f0 + d * (-4.0 + run * len(zs) / n0)), zs[-1]])
    n = len(zs)
    at["steps_dir"], at["steps_rise"], at["steps_count"] = d.tolist(), float(zs[-1]), n
    pt = lambda up, side=0.0: np.array([*(f0 + d * (-4.0 + run * (min(n - 1, k0 + up) + 0.5) / n0) + s * side), zs[min(n - 1, k0 + up)]])  # noqa: E731
    at["steps_low"], at["steps_mid"], at["steps_high"] = pt(4), pt(int((n - k0) * 0.45)), pt(int((n - k0) * 0.85))
    at["steps_line"] = [pt(i) for i in range(0, n - k0)]         # the middle of every tread, from the waterline up
    # Revati's broad old boat, bow-on at the foot, her mast forward with the memorial rope; Gopal's beside her
    rv = foot - d * 8.5 - s * 5.0                        # east of the steps' middle, so the view north-east from them takes her in
    yaw = math.atan2(d[1], d[0])
    WS.boat(fleet, "revati", rv[0], rv[1], yaw)
    at["revati"] = np.array([rv[0], rv[1], 0.6])
    mk = E.Maker(71)                                     # one knot for each dead striker
    top = np.array([*(rv + d * 2.2), 6.2])
    P_ = mk.rope(top, top + [0.5, 0.3, -4.4], 0.3, 0.02, (0.50, 0.40, 0.25), 18)
    for i in range(3, 17):
        with mk.at(E.move(*P_[i])):
            mk.lathe("rope", [(0.001, -0.045), (0.045, -0.02), (0.05, 0.0), (0.045, 0.02), (0.001, 0.045)], (0.46, 0.36, 0.22), 7)
    mk.build("PROP-33_memorial_rope", Y.mats, Y.coll)
    Y.person("stride", (rv[0] + d[0] * VARUN_AT, rv[1] + d[1] * VARUN_AT, FOREDECK_Z), math.degrees(math.atan2(d[0], d[1])), "varun", 1.0, "char_varun_boat")      # on the foredeck, in plain sight of the steps
    Y.person("sit", (rv[0] + d[0] * REVATI_AT[0] + s[0] * REVATI_AT[1], rv[1] + d[1] * REVATI_AT[0] + s[1] * REVATI_AT[1], REVATI_AT[2]), math.degrees(math.atan2(d[0], d[1])) + 90, "woman", 1.0, "char_revati")
    gp = foot - d * 4.5 + s * 6.5
    WS.boat(fleet, "skiff", gp[0], gp[1], yaw + 0.35)
    at["gopal"] = np.array([gp[0], gp[1], 0.3])
    rr = random.Random(12)
    for k in range(28):                                  # the town on its steps
        up, side = rr.randrange(3, n - k0 - 2), rr.uniform(-5.5, 5.5)
        T.folk(rr, pt(up, side * 0.9) + [0, 0, 0.02], None, ("stand", "talk", "walk", "sit", "carry"))
    # the plank bridge from the Palm's thumb to the wrist's tip: its bents stand south of the old street, so the swimmers' line is clear
    def edge(y, xs, zmin):
        """Going along xs at this y, the first place the stone stands zmin or more out of the sea."""
        for x in xs:
            g = Y.down(x, y, 60.0)
            if g is not None and g[2] >= zmin:
                return np.array([x, y, g[2]])
        return None
    A, B_ = edge(BRIDGE_Y[0], np.arange(-46.0, -80.0, -1.0), 1.5), edge(BRIDGE_Y[1], np.arange(-24.0, 14.0, 1.0), 2.5)
    a = (A if A is not None else np.array([-60.0, BRIDGE_Y[0], 2.4])) + [-1.5, 0, 0.3]
    b = (B_ if B_ is not None else np.array([-6.0, BRIDGE_Y[1], 3.0])) + [1.5, 0, 0.3]
    # the old street crosses the channel between his hands, a few metres north of the bridge, in water with no stone under it
    e0, w0 = np.array([b[0] - 7.5, b[1] + 5.0]), np.array([a[0] + 6.0, a[1] + 5.0])
    for _ in range(8):
        if all(Y.stone.ray([*(e0 + (w0 - e0) * t), -0.05], (0, 0, -1), 18.0) is None for t in np.linspace(0, 1, 9)):
            break
        e0, w0 = e0 + [-1.0, 1.5], w0 + [1.0, 1.5]
    at["street"] = [e0.tolist(), w0.tolist()]
    at["race_route"] = [foot.tolist(), [float(b[0] - 2.0), float(foot[1] - 6.0)], e0.tolist(), w0.tolist()]       # over the sunken forearm, round the wrist's tip, along the street
    mb = MB()
    P.plank_bridge(mb, random.Random(2), float(np.linalg.norm((b - a)[:2])), w=2.2, bottom=16.0)
    o = mb.build("SET-13_plank_bridge", T.coll("market"))
    o.location, o.rotation_euler = a.tolist(), (0, math.atan2(a[2] - b[2], np.linalg.norm((b - a)[:2])), math.atan2(b[1] - a[1], b[0] - a[0]))
    at["bridge_a"], at["bridge_b"] = a, b
    for _ in range(16):
        t = rr.random()
        T.folk(rr, a + (b - a) * t + [0, rr.uniform(-0.6, 0.6), 0.05], rr.choice([0, math.pi]) + math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2, ("walk", "carry", "talk"))
    # up from the bridge over the cuff to the gate at the head of the steps, and the ledge round the heel to the slipway
    catwalk(Y, "SET-13_gate_walk", [b[:2], (2.0, -272.5), (15.0, -269.5), tuple(at["steps_top"][:2])], None, 2.0)
    ledge = [b[:2], (-7.0, -289.0), (2.0, -303.5), (16.0, -313.0), (36.0, -323.0), (56.0, -334.0), (70.0, -343.5), (SLIP[0] - 4.0, SLIP[1] + 1.0)]
    catwalk(Y, "SET-16_ledge", ledge, 2.3, 1.5, folk=(T, rr, 9))
    at["ledge"] = [list(p) for p in ledge]
    # Mohan's slipway: the new bow on the slip, his stool at its eye, his lamp
    so, si = Y.put(E.painter_slip(61), "SET-16_mohan_slipway", (*SLIP, 0.0), 180.0)
    at["slip"] = np.array([*SLIP, 1.0])
    WS.boat(fleet, "fishing", *so(si["yard"]["cradle"])[:2], turn(180.0)[0], 0.55, 1.0, 0.0)
    Y.person("crouch", so(si["yard"]["stand"][0]), 90.0, "man", 1.0, "char_mohan")
    ld = bpy.data.lights.new("mohan_lamp", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 60.0, (1.0, 0.55, 0.22), 0.12
    lo = bpy.data.objects.new("mohan_lamp", ld)
    lo.location = (so(si["yard"]["stand"][0]) + [0.4, 0.3, 2.0]).tolist()
    Y.coll.objects.link(lo)
    at["slip_lamp"] = np.array(lo.location)
    log("wrist: steps", n, "treads to", round(zs[-1], 1), "m; bridge", round(float(np.linalg.norm((b - a)[:2])), 1), "m")


def catwalk(Y, name, pts, z=None, w=1.5, folk=None):
    """Planks along a line: laid on the stone where z is None, or carried at height z on brackets and piles along the stone's edge."""
    import jaladhi_elbow as E
    import jaladhi_homes as JH
    mk = E.Maker(zlib.crc32(name.encode()) % 1000)
    r = mk.r
    pts = [np.asarray(p, float)[:2] for p in pts]
    path = []
    for a, b in zip(pts[:-1], pts[1:]):
        m = max(2, int(np.linalg.norm(b - a) / 0.26))
        path += [a + (b - a) * t for t in np.linspace(0, 1, m, endpoint=False)]
    path.append(pts[-1])
    zz = []
    for p in path:
        g = Y.down(p[0], p[1], 60.0) if z is None else None
        zz.append(((g[2] + 0.22) if g is not None else (zz[-1] if zz else 3.0)) if z is None else z)
    zz = np.array(zz)
    if z is None:                                       # no riser taller than a step
        for i in range(1, len(zz)):
            zz[i] = np.clip(zz[i], zz[i - 1] - 0.2, zz[i - 1] + 0.2)
    for i in range(len(path) - 1):
        d = unit(path[i + 1] - path[i])
        s = np.array([d[1], -d[0]])
        if r.random() < 0.02:
            continue
        mk.plank("wood", (*(path[i] - s * (w / 2 + r.uniform(0, 0.08))), zz[i]), (*(path[i] + s * (w / 2 + r.uniform(0, 0.08))), zz[i] + r.normal(0, 0.006)), 0.245, 0.045, mk.vary(JH.pick(r, JH.WOODS), 0.14), up=(0, 0, 1))
        if i % 11 == 0:
            for sg in (-1, 1):
                p = np.array([*(path[i] + s * sg * w / 2), zz[i]])
                mk.pole(p - [0, 0, 5.5 if z is not None else 0.1], p + [0, 0, 1.0], 0.05 if z is None else 0.09, JH.pick(r, JH.WOODS), 0.01, lash=False, n=6)
                if i + 11 < len(path):
                    q = np.array([*(path[i + 11] + s * sg * w / 2), zz[i + 11]])
                    mk.rope(p + [0, 0, 0.95], q + [0, 0, 0.95], 0.06, 0.015, n=8)
    mk.build(name, Y.mats, Y.coll)
    if folk:
        T, rr, k = folk
        for _ in range(k):
            i = rr.randrange(2, len(path) - 2)
            T.folk(rr, (*path[i], zz[i] + 0.05), None, ("walk", "carry", "stand"))


# ---------------------------------------------------------------------------- the whole harbour (plan, section 1)
def breakwaters(Y, T, fleet):
    """South: old ship hulls moored end to end as broken breakwaters, lived in, with gaps a boat can take and one broad way in from the dive site."""
    import jaladhi_homes as JH
    r, at = Y.r, Y.at
    sizes = [(150, 24, 15), (118, 20, 12), (176, 27, 17)]
    for i, (ln, bm, ht) in enumerate(sizes):
        T.wreck(900 + i, ln, bm, ht)
    # two arcs with the fairway between them; every gap is at least three boat-lengths. (x, y, heading east of north, which hull)
    arc = [(-430, -385, 50, 0), (-300, -470, 70, 2), (-135, -515, 84, 1), (5, -528, 92, 0),                    # the western arc
           (255, -515, 100, 2), (405, -462, 116, 0), (515, -388, 132, 1), (590, -300, 152, 1)]                 # the eastern arc
    at["hulls"], at["fairway"] = [], [(520.0, -900.0), (170.0, -640.0), (125.0, -522.0), (20.0, -400.0)]
    rr = random.Random(31)
    for k, (x, y, hd, which) in enumerate(arc):
        ln, bm, ht = sizes[which]
        a = math.radians(90.0 - hd)
        o = T.put(f"wreck{900 + which}", (x, y, 0), a, 1.0, "harbour")
        o.rotation_euler = (math.radians(rr.uniform(-5, 5)), 0, a)
        at["hulls"].append([x, y, hd, ln])
        ax, sd = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for j in range(int(ln / 13)):                      # homes along its back, a landing and boats in its lee
            t = -ln * 0.30 + ln * 0.60 * (j + rr.random() * 0.6) / max(1, int(ln / 13) - 1)
            kq = max(0.0, 1 - abs(2 * t / ln) ** 2.6) ** 0.6
            p = np.array([x, y]) + ax * t + sd * rr.uniform(-0.25, 0.25) * bm * kq
            T.put(f"house{rr.randrange(JH.HOUSES)}s", (p[0], p[1], ht * (0.18 + 0.80 * kq) + 0.4), a + rr.choice([0, math.pi]) + rr.uniform(-0.3, 0.3), rr.uniform(0.9, 1.1), "homes")
            if rr.random() < 0.7:
                T.folk(rr, (p[0] + rr.uniform(-3, 3), p[1] + rr.uniform(-3, 3), ht * (0.18 + 0.80 * kq) + 0.5))
            Y.homes += 1
        lee = 1 if y < -400 else -1
        for j in range(3):
            q = np.array([x, y]) + ax * rr.uniform(-0.3, 0.3) * ln + sd * lee * (bm / 2 + 6 + 5 * j)
            WS.boat(fleet, rr.choice(["fishing", "rowboat", "fishing", "skiff"]), q[0], q[1], a + rr.uniform(-0.3, 0.3))
    # Tara's hull: the nearest one to the market, children on the keel
    tx, ty, thd, which = 185.0, -412.0, 80, 1
    a = math.radians(90.0 - thd)
    T.put(f"wreck{900 + which}", (tx, ty, 0), a, 0.62, "harbour")
    at["tara_hull"] = [tx, ty, thd]
    for j in range(7):
        t = rr.uniform(-22, 22)
        T.folk(rr, (tx + math.cos(a) * t, ty + math.sin(a) * t, 12 * 0.62 * 0.95), None, ("stand", "talk", "sit"))
    log("breakwaters", len(arc) + 1)


def cuff(Y, T):
    """West: the raised hand's cuff, lived in, below the bare fingers."""
    import jaladhi_big as B
    import jaladhi_homes as JH
    E_, W_ = (np.array(p, float) for p in B.KING_ARMS["king3_west"]["right"][1:])
    ax = unit(W_ - E_)
    rr, made = random.Random(41), 0
    for _ in range(900):
        t = rr.uniform(0.50, 0.93)
        c = E_ + (W_ - E_) * t
        a = rr.uniform(0, 2 * math.pi)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        d = unit(d - ax * (d @ ax))
        h = Y.stone.ray(c + d * 90, -d, 100)
        if h is None or h[1][2] < -0.2:
            continue
        p = h[0] + h[1] * 1.8
        T.put(f"house{rr.randrange(JH.HOUSES)}s", p, math.atan2(h[1][1], h[1][0]) + math.pi / 2, rr.uniform(0.8, 1.05), "homes")
        made += 1
        if made >= 64:
            break
    Y.at["cuff_homes"], Y.at["raised_wrist"], Y.at["raised_elbow"] = made, W_, E_
    Y.homes += made
    log("cuff", made)


def north(Y):
    """North: the drowned towers' broken cores, standing in open sea out to the haze. The hero tower is one of them."""
    import jaladhi_elbow as E
    at, rr = Y.at, random.Random(51)
    kinds = []
    for k in range(5):
        mk = E.Maker(300 + k)
        r = mk.r
        w, h = r.uniform(16, 30), r.uniform(70, 190)
        cols = [(0.30, 0.31, 0.30), (0.24, 0.26, 0.27), (0.36, 0.35, 0.32)]
        for f in range(int(h / 4.2)):
            z = -16 + 4.2 * f
            gone = max(0.0, (z / h - 0.55) * 1.6)
            q = np.array([(-w, -w), (w, -w), (w, w), (-w, w), (-w, -w)], float) / 2
            q = q * (1 - 0.5 * gone * r.random()) + r.normal(0, 0.3 + 2.5 * gone, (5, 2))
            q[-1] = q[0]
            ring = np.column_stack([q, np.full(5, z)])
            mk.grid("rough", np.array([ring, ring * [0.96, 0.96, 1] + [0, 0, 0.5], ring * [0.96, 0.96, 1] + [0, 0, 0.5], ring * [0.001, 0.001, 1] + [0, 0, 0.5]]), cols[f % 3], smooth=False)
            if r.random() > gone * 1.2:
                for i in range(4):                          # the columns left on this floor, and a strip of wall where any survives
                    for t in np.linspace(0.1, 0.9, 4):
                        if r.random() < 0.75 - gone * 0.5:
                            p = q[i] + (q[i + 1] - q[i]) * t
                            mk.tube("rough", [(*p, z + 0.5), (*p, z + 4.2)], 0.45, cols[0], 4, smooth=False)
                    if r.random() < 0.45 - 0.4 * gone:
                        mk.grid("plate", np.array([[(*q[i], z + 0.5), (*q[i + 1], z + 0.5)], [(*q[i], z + 4.2), (*q[i + 1], z + 4.2)]]), (0.10, 0.17, 0.20) if r.random() < 0.6 else (0.26, 0.27, 0.26), smooth=False)
        c = w * 0.22
        mk.grid("rough", np.array([[(sx * c, sy * c, -16), (sx * c, sy * c, h * r.uniform(0.85, 1.05))] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]).transpose(1, 0, 2), (0.22, 0.23, 0.23), smooth=False)
        o = mk.build(f"SET-21_tower{k}", Y.mats, Y.coll)
        kinds.append((o.data, h))
        Y.bpy.data.objects.remove(o)
    spots = [(TOWER[0], TOWER[1], 1, 1.15, 0.05)]
    while len(spots) < 46:
        x, y = rr.uniform(-2400, 2600), rr.uniform(430, 3400)
        if all(math.hypot(x - q[0], y - q[1]) > 150 for q in spots):
            spots.append((x, y, rr.randrange(5), rr.uniform(0.6, 1.25), rr.uniform(-0.09, 0.09)))
    for i, (x, y, k, s, lean) in enumerate(spots):
        o = Y.bpy.data.objects.new("SET-21_hero_tower" if i == 0 else "SET-21_tower", kinds[k][0])
        o.location, o.scale, o.rotation_euler = (x, y, 0), (s, s, s), (lean, lean * 0.6, rr.uniform(0, 6.28))
        Y.coll.objects.link(o)
    at["tower"], at["tower_top"], at["towers"] = np.array([*TOWER, 0.0]), float(kinds[1][1] * 1.15 - 16), len(spots)
    log("north towers", len(spots))


def race(Y, T):
    """Between his hands, one breath down: the old street the racers swim, from under the wrist's tip to the Palm's thumb."""
    import jaladhi_folk as F
    import jaladhi_street as S
    import king_kit as K
    import jaladhi_big as B
    bpy, at = Y.bpy, Y.at
    e0, w0 = np.array(at["street"][0]), np.array(at["street"][1])
    d = unit(w0 - e0)
    s = np.array([-d[1], d[0]])                      # to the swimmers' left as they go west: south, the bridge's side
    ln = float(np.linalg.norm(w0 - e0))
    Z = B.CITY_Z
    dr, pave, gl = S.drowned("JAL_RaceDrowned"), S.drowned("JAL_RacePaving", True), S.glass()
    warm = S.glow("JAL_RaceLight", (0.62, 0.95, 0.60), 1.0)
    coll = T.coll("race")
    xs, ys = np.arange(-26, ln + 40, 0.8), np.arange(-46, 46.1, 0.8)
    X, Yv = np.meshgrid(xs, ys, indexing="ij")
    q = np.stack([X.ravel() / 7.0, Yv.ravel() / 7.0, 0 * X.ravel()], -1)
    side = K.smoothstep(7.5, 12.0, np.abs(Yv.ravel()))
    z = Z + 0.18 * K.fbm(q * 5, 3, 8) + side * (2.2 + 1.8 * K.fbm(q, 3, 3)) + 6.0 * K.smoothstep(ln + 6, ln + 30, X.ravel())
    P = np.stack([e0[0] + d[0] * X.ravel() + s[0] * Yv.ravel(), e0[1] + d[1] * X.ravel() + s[1] * Yv.ravel(), z], -1).reshape(*X.shape, 3)
    b = K.Bag()
    b.grid(P.transpose(1, 0, 2))
    fl = b.build("SET-20_race_floor", dr, coll)
    sand = np.tile(np.array([0.40, 0.36, 0.26, 0.0], np.float32), (X.size, 1))
    fl.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", sand.reshape(*X.shape, 4).transpose(1, 0, 2).ravel())
    X2, Y2 = np.meshgrid(np.arange(-14, ln + 8, 0.7), np.arange(-7.0, 7.1, 0.5), indexing="ij")
    zp = Z + 0.16 - 0.30 * np.clip(K.fbm(np.stack([X2.ravel() / 6, Y2.ravel() / 5, 0 * X2.ravel()], -1), 3, 21), 0, 1)
    b = K.Bag()
    b.grid(np.stack([e0[0] + d[0] * X2.ravel() + s[0] * Y2.ravel(), e0[1] + d[1] * X2.ravel() + s[1] * Y2.ravel(), zp], -1).reshape(*X2.shape, 3).transpose(1, 0, 2))
    b.build("SET-20_race_paving", pave, coll)

    def piece(nm, k, g_=None, m2=None):
        T.keep(nm, k.ob(nm, dr))
        if g_ is not None and g_.v:
            T.keep(nm + "_b", g_.ob(nm + "_b", m2))

    def place(nm, along, off, zz, yaw=0.0, sc=1.0):
        p = e0 + d * along + s * off
        for qn in (nm, nm + "_b"):
            if qn in T.LIB:
                T.put(qn, (p[0], p[1], zz), yaw + math.atan2(d[1], d[0]) - math.pi / 2, sc, "race", (float(Y.r.normal(0, 0.03)), float(Y.r.normal(0, 0.03))))
    piece("race_arcade", *S.arcade(), warm)
    piece("race_shop0", *S.shop(40), gl)
    piece("race_shop1", *S.shop(41, body=(0.055, 0.115, 0.150)), gl)
    piece("race_horn", *S.horn(), S.glow("JAL_RaceLamp", (0.72, 1.0, 0.70), 1.4))
    piece("race_tram", *S.tram(), gl)
    for i, al in enumerate(np.arange(2, ln + 6, 9.5)):      # shop fronts and arcades both sides, some gone; the roofs 4 to 11 m down
        for sg, yaw in ((1, math.pi / 2), (-1, -math.pi / 2)):
            if (i + (sg > 0)) % 5 == 3:
                continue
            place(("race_arcade", "race_shop0", "race_shop1")[(i + (sg > 0)) % 3], al, sg * 11.5, Z + 0.1, yaw, 0.95)
    place("race_tram", ln * 0.55, -3.6, Z + 0.3, math.radians(7), 1.0)
    for al, off in ((8, 6.3), (24, -6.3), (ln - 6, 6.3)):
        place("race_horn", al, off, Z + 0.1, 0.0, 1.0)
    # the racers, strung out along it, and the line they keep: mid-street, four metres down
    at["race_line"] = [np.array([*(e0 + d * t), -4.0 - 2.2 * math.sin(math.pi * min(1.0, t / ln))]) for t in np.linspace(0, ln, 12)]
    for i, (al, off, dz) in enumerate(((5.5, -1.3, -2.7), (9.5, 1.7, -3.7), (13.5, -0.5, -4.9), (19.0, 1.3, -5.7), (25.0, -1.6, -5.9), (31.0, 0.5, -4.6), (ln - 3.0, -0.4, -2.2))):
        F.person(f"racer{i}", ("man", "woman")[i % 2], 1.58 + 0.03 * i, dict(F.SWIM[i % len(F.SWIM)]), suit=None, wear=i % 3, skin=i % 3, fins=True, detail=1, seed=20 + i)
        o = bpy.data.objects[f"racer{i}"]
        p = e0 + d * al + s * off
        o.location = (p[0], p[1], dz)
        o.rotation_euler = (math.radians(90 + (10 if al < 20 else -12 if al > ln - 8 else 0) + 5 * math.sin(i)), math.radians(4 * math.cos(i)), math.atan2(d[0], -d[1]))      # face down, head first along the street
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    at["race_start"], at["race_end"], at["race_len"] = np.array([*e0, 0.0]), np.array([*w0, 0.0]), ln
    log("race street", round(ln, 1), "m")


def festival(Y, T, fleet):
    """The evening of the second day (2.17), dressed on the same steps and kept in a collection of its own, switched off in every morning
    picture: boats rafted off the foot of the steps with a cooking fire on each, paper fish over the steps, the town sitting out, children
    playing the Held Sea with their hands alone, and Neela at the edge with her feet in the water and Varun asleep in her lap."""
    import bpy
    import jaladhi_elbow as E
    at = Y.at
    coll = T.coll("festival")
    rr = random.Random(88)
    d = np.array(at["steps_dir"])
    s = np.array([d[1], -d[0]])
    foot, line = at["steps_foot"][:2], at["steps_line"]
    up_az = math.degrees(math.atan2(d[0], d[1]))
    fput = lambda name, loc, yaw=0.0, scale=1.0: T.put(name, loc, yaw, scale, "festival")  # noqa: E731
    fires = []
    for row in range(3):
        for col in range(5):
            if row == 0 and col in (1, 2, 3):                # Revati's boat lies here, and the water in front of Neela stays open
                continue
            p = foot - d * (10.0 + 6.5 * row + rr.uniform(-1, 1)) + s * (-17.0 + 8.5 * col + rr.uniform(-1.5, 1.5))
            yaw = math.atan2(d[1], d[0]) + rr.uniform(-0.5, 0.5) + (math.pi / 2 if rr.random() < 0.4 else 0)
            o = bpy.data.objects.new("boat_festival", None)
            o.instance_type, o.instance_collection = "COLLECTION", fleet[rr.choice(["fishing", "rowboat", "fishing", "skiff"])]
            o.location, o.rotation_euler = (p[0], p[1], 0.0), (0, 0.02, yaw)
            coll.objects.link(o)
            for j in range(rr.choice([2, 3, 3])):
                t = rr.uniform(-1.1, 1.1)
                fput(f"folk_sit_{rr.randrange(5)}", (p[0] + t * math.cos(yaw), p[1] + t * math.sin(yaw), 0.30), yaw + math.pi / 2 + rr.choice([0, math.pi]), rr.uniform(0.9, 1.05))
            ld = bpy.data.lights.new("fest_fire", "POINT")
            ld.energy, ld.color, ld.shadow_soft_size = 26.0, (1.0, 0.42, 0.12), 0.14
            lo = bpy.data.objects.new("fest_fire", ld)
            lo.location = (p[0] + 0.5 * math.cos(yaw), p[1] + 0.5 * math.sin(yaw), 0.85)
            coll.objects.link(lo)
            fires.append([float(p[0]), float(p[1])])
    at["fest_fires"] = fires
    mk = E.Maker(88)                                         # poles along the steps' edges, paper fish strung across from pole to pole
    for i in (5, 15, 27, 40):
        c = np.asarray(line[min(i, len(line) - 1)], float)
        a, b = c + [*(s * -9.0), 4.4], c + [*(s * 9.0), 4.6]
        m = c + [0, 0, 3.7]
        for q in (a, b):
            mk.pole(q - [0, 0, 4.6], q + [0, 0, 0.1], 0.06, (0.24, 0.20, 0.15), 0.01, lash=False, n=7)
        for p0, p1 in ((a, m), (m, b)):
            dd = p1 - p0
            ln = float(np.linalg.norm(dd))
            o = fput("lanterns", p0, 0.0, (ln / 10.0, 1.25, 1.25))
            o.rotation_euler = (0, -math.asin(dd[2] / ln), math.atan2(dd[1], dd[0]))
    mk.build("fest_poles", Y.mats, coll)
    # Neela at the edge, feet in the water, Varun asleep in her lap; the lantern girl with one hand out flat, and the wave
    edge = np.asarray(line[1], float) + [*(s * 1.5), 0.0]
    fwd = np.array([-d[0], -d[1], 0.0])
    Y.person("sit", edge + fwd * 0.30 + [0, 0, -0.42], up_az + 180, "woman", 1.0, "char_neela_festival", coll)
    Y.person("sit", edge + fwd * 0.42 + [*(s * 0.12), -0.06], up_az + 150, "man", 0.62, "char_varun_asleep", coll)
    girl = np.asarray(line[11], float) + [*(s * -3.0), 0.02]
    Y.person("stand", girl, up_az + 180, "woman", 0.72, "char_lantern_girl", coll)
    for k, (u, v_) in enumerate(((3.2, -0.8), (4.1, 0.5), (2.6, 1.3), (5.0, -0.2))):
        q = girl - np.array([*(d * -u), 0.0]) * -1 + np.array([*(s * v_), 0.0])
        q = girl + np.array([*(-d * u), 0.0]) + np.array([*(s * v_), 0.0])
        q[2] = float(np.asarray(line[max(0, 11 - int(u / 0.36))], float)[2]) + 0.02
        Y.person("stride" if k < 3 else "crouch", q, up_az, "varun" if k < 3 else "man", 0.9 if k < 3 else 0.68, "char_wave_child", coll)
    at["fest_neela"], at["fest_girl"] = edge, girl
    for k in range(34):                                      # everybody else, sitting out the evening on the stone
        i = rr.randrange(3, len(line) - 3)
        q = np.asarray(line[i], float) + [*(s * rr.uniform(-8.0, 8.0)), 0.02]
        if np.linalg.norm(q[:2] - edge[:2]) < 2.2 or np.linalg.norm(q[:2] - girl[:2]) < 6.0 and q[1] > girl[1]:
            continue
        pose = rr.choice(["sit", "sit", "stand", "talk"])
        fput(f"folk_{pose}_{rr.randrange(5)}", q + ([0, 0, -0.40] if pose == "sit" else [0, 0, 0]) + (np.array([*(-d * 0.3), 0.0]) if pose == "sit" else 0), rr.uniform(0, 6.28) if pose != "sit" else math.atan2(-d[1], -d[0]) + math.pi / 2 + rr.uniform(-0.4, 0.4), rr.uniform(0.9, 1.05))
    coll.hide_render = True
    log("festival dressed:", len(fires), "fires")



def boats_out(Y, T, fleet, keep):
    """The ships at the Palm, and the harbour's boats: most tied up in somebody's lee, the rest under way along the open lanes."""
    import jaladhi_big as B
    at = Y.at
    WS.boat(fleet, "black", *B.BLACK_SHIP, math.pi / 2)
    WS.boat(fleet, "white", *B.WHITE_SHIP, math.pi / 2)
    WS.boat(fleet, "winch", 112.0, -352.0, 0.4)                 # Dhruv's, outside the ring finger
    at["black_ship"], at["white_ship"] = np.array([*B.BLACK_SHIP, 0.0]), np.array([*B.WHITE_SHIP, 0.0])
    at["black_bow"] = np.array([B.BLACK_SHIP[0], B.BLACK_SHIP[1] + 27.0, 6.0])      # the dais, where the king stands in 2.4
    rr = random.Random(77)
    lanes = [at["fairway"], [(20.0, -400.0), (-20.0, -330.0), (-24.0, -300.0)], [(125.0, -522.0), (330.0, -400.0), (560.0, -215.0), (662.0, -150.0)] + at["lane"][1:3],
             [(20.0, -400.0), (60.0, -236.0)], [(-500.0, -330.0), (-210.0, -330.0), (-175.0, -300.0)]]
    at["lanes"] = lanes
    placed, wakes = [], []
    clear = lambda x, y, m: all(math.hypot(x - a, y - b) > m for a, b in placed) and all(math.hypot(x - a, y - b) > c for a, b, c in keep)  # noqa: E731
    for ln in lanes:                                            # under way: spaced along each lane, just off its centre line
        pts = [np.array(p) for p in ln]
        seg = [float(np.linalg.norm(b - a)) for a, b in zip(pts[:-1], pts[1:])]
        tot, t = sum(seg), rr.uniform(20, 70)
        while t < tot - 15:
            u, i = t, 0
            while u > seg[i]:
                u, i = u - seg[i], i + 1
            dd = unit(pts[i + 1] - pts[i])
            fw = rr.choice([1, -1])
            p = pts[i] + dd * u + np.array([dd[1], -dd[0]]) * fw * rr.uniform(4, 9)
            if clear(p[0], p[1], 14) and Y.down(p[0], p[1], 30.0, 34.0) is None:
                yaw = math.atan2(dd[1] * fw, dd[0] * fw)
                WS.boat(fleet, rr.choice(["fishing", "rowboat", "skiff", "fishing", "revati"]), p[0], p[1], yaw)
                for k in range(rr.choice([1, 2, 2])):
                    T.folk(rr, (p[0] + rr.uniform(-0.8, 0.8) * math.cos(yaw), p[1] + rr.uniform(-0.8, 0.8) * math.sin(yaw), 0.30), yaw + math.pi / 2, ("row", "sit", "sit"))
                placed.append((p[0], p[1]))
                wakes.append((float(p[0]), float(p[1]), float(yaw), rr.uniform(0.5, 1.0)))
            t += rr.uniform(45, 110)
    moored = 0
    for _ in range(5000):                                       # tied up or drifting at work, all over the basin, never in a lane
        if moored >= 90:
            break
        x, y = rr.uniform(-560, 700), rr.uniform(-560, -90)
        if not clear(x, y, 13) or any(_seg_d((x, y), a, b) < 16 for ln in lanes for a, b in zip(ln[:-1], ln[1:])):
            continue
        if Y.down(x, y, 40.0, 44.0) is not None or Y.up(x, y) is not None and rr.random() < 0.5:
            continue
        yaw = rr.uniform(0, 6.28)
        WS.boat(fleet, rr.choice(["fishing", "fishing", "rowboat", "skiff", "rowboat"]), x, y, yaw)
        for k in range(rr.choice([0, 1, 2])):
            T.folk(rr, (x + rr.uniform(-0.8, 0.8) * math.cos(yaw), y + rr.uniform(-0.8, 0.8) * math.sin(yaw), 0.30), yaw + math.pi / 2, ("row", "sit", "sit"))
        placed.append((x, y))
        moored += 1
    at["wakes"], at["boats"], at["boat_spots"] = wakes, len(placed), [[float(a), float(b)] for a, b in placed]
    log("boats", len(placed), "of them under way", len(wakes))


# ---------------------------------------------------------------------------- build
def build():
    import bpy
    import detail
    import fh_common as fh
    import jaladhi_big as B
    import jaladhi_city as C
    import jaladhi_look as L
    import jaladhi_town as T
    import king_hands as KH
    os.makedirs(OUT, exist_ok=True)
    fh.reset_scene()
    st = L.sea_stone(tone=1.2)
    obs, info = KH.build(fh.collection("kings"), st)
    log("kings")
    C.library(log)
    stone = C.Stone(obs)
    # the December town, unchanged: the crowns, the shoulders, the shore streets, the market in the hand, the rope bridges
    town = C.Town(stone)
    for k, n in (("king2_middle", (1500, 1300)), ("king3_west", (800, 700)), ("king1_east", (700, 600))):
        log(k, C.climb(town, k, info[k], n), town.n)
    C.shore(town, [(-120, -95, 62), (110, -95, 60), (0, -120, 55), (-215, -20, 60), (215, -20, 60), (-300, -10, 80), (300, 0, 80), (0, -120, 90)], 1100)
    C.shore(town, [(520, -40, 46), (505, -105, 40), (540, 20, 34)], 150)      # and the sheltered water inside the east king's arm: the home district
    r = random.Random(5)
    C.market(stone, r)
    C.life(town, 1700, 1500, 70)
    for a, b, sag, s in (((-128, 6, 78), (-232, 92, 76), 9, 1), ((128, 6, 78), (232, 92, 76), 9, 2), ((-120, -30, 60), (-250, 70, 52), 11, 3), ((120, -30, 60), (250, 70, 50), 11, 4),
                         ((-45, -40, 128), (-118, -6, 80), 6, 5), ((45, -40, 128), (118, -6, 80), 6, 6)):
        C.bridge(a, b, sag, seed=s)
    log("december town", town.n, "homes")
    mats = {k: bpy.data.materials[f"JAL_{k.capitalize()}"] for k in ("plate", "tin", "wood", "paint", "cloth", "rope", "steel", "shell", "rough", "dark", "glow", "glass")}
    cast = {m.name: m for m in bpy.data.meshes if m.name.startswith("jaladhi_") and m.name.count("_") == 2 and "~" not in m.name and "." not in m.name}
    Y = Yard(stone, mats, cast, fh.collection("harbour_new"))
    Y.homes = 0
    fleet = WS.fleet()
    elbow(Y, T, fleet)
    wrist(Y, T, fleet, st)
    breakwaters(Y, T, fleet)
    cuff(Y, T)
    north(Y)
    race(Y, T)
    festival(Y, T, fleet)
    keep = [(HOME[0], HOME[1], 26.0), (Y.at["revati"][0], Y.at["revati"][1], 14.0), (SLIP[0], SLIP[1] - 8, 12.0), (-140.0, -316.0, 60.0), (-164.0, -300.0, 60.0)] + \
           [(h[0], h[1], h[3] / 2 + 12) for h in Y.at["hulls"]] + [(185.0, -412.0, 50.0)]
    boats_out(Y, T, fleet, keep)
    Y.at["new_households"], Y.at["december_homes"] = Y.homes, town.n
    # what lies under the water, for the aerial: how far down the kings' stone is at every place (their shoulders, arms and hands under the sea)
    gx, gy = np.arange(-900, 901, 6.0), np.arange(-760, 421, 6.0)
    dep = np.full((len(gy), len(gx)), 80.0, np.float32)
    for j, yy in enumerate(gy):
        for i, xx in enumerate(gx):
            h = stone.ray([xx, yy, -0.05], (0, 0, -1), 80.0)
            if h is not None:
                dep[j, i] = h[2]
    np.savez(os.path.join(OUT, "under_stone.npz"), dep=dep, x=gx, y=gy)
    log("stone under the sea mapped")
    C.age()
    WS.clean_materials()
    for o in bpy.data.objects:                                   # the kit's own smoke sheets read as grey cards from the air: kept, but only a third
        if o.name.startswith("smoke") and random.Random(zlib.crc32(o.name.encode())).random() < 0.66:
            bpy.data.objects.remove(o)
    json.dump({k: (v.tolist() if isinstance(v, np.ndarray) else [q.tolist() if isinstance(q, np.ndarray) else q for q in v] if isinstance(v, list) else v) for k, v in Y.at.items()},
              open(PLACES, "w"), indent=1, default=float)
    log("places", len(Y.at))
    n_new, n_old = Y.homes, town.n
    del Y, stone, town                                           # the ray-cast trees are over a gigabyte: let them go before the lighter copies are made
    import gc
    gc.collect()
    if "--nodetail" not in sys.argv:
        detail.make(log)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=False)
    log("saved", len(bpy.data.objects), "objects;", n_old, "December homes +", n_new, "households")
    del B


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else ""
    os.makedirs(OUT, exist_ok=True)
    if job == "build":
        build()
    else:
        import jaladhi_harbour_views as V
        {"view": V.view, "check": V.check, "held": V.held_sea, "sheet": V.sheet}[job]()

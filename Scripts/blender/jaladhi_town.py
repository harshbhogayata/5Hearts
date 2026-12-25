"""The living town of Jaladhi: houses, scaffolds, stalls, bridges, boats, wreck-hull harbours, broken towers and people.

Called by jaladhi_world.py. Houses are put together from the town kit's own panels, roofs and decks, then placed by dropping rays
onto the carved kings, so every stilt stands on real stone. One mesh per type, instanced hundreds of times.
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

import fh_common as fh
import jaladhi_constants as J
import jaladhi_look as L
import king_kit as K
import town_parts as P
from town_mesh import MB, R, T, tube, rod, vary, beam, sheet, catenary

COLL = {}
LIB = {}


def coll(name):
    if name not in COLL:
        COLL[name] = fh.collection(name)
    return COLL[name]


def keep(name, ob):
    """Move a finished mesh into the library: its data gets instanced, the original leaves the scene."""
    LIB[name] = ob.data
    ob.data.use_fake_user = True
    bpy.data.objects.remove(ob)


def put(name, loc, yaw=0.0, scale=1.0, where="town", tilt=(0, 0)):
    o = bpy.data.objects.new(name, LIB[name])
    o.location = loc
    o.rotation_euler = (tilt[0], tilt[1], yaw)
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    coll(where).objects.link(o)
    return o


# ---------------------------------------------------------------------------- houses
WALLS = ["plank_v", "plank_h", "sheet", "salvage", "porthole", "window", "sheet", "salvage", "plank_v"]
CLOTH = [(0.70, 0.30, 0.14), (0.16, 0.24, 0.42), (0.80, 0.66, 0.42), (0.55, 0.16, 0.13), (0.30, 0.42, 0.44), (0.78, 0.50, 0.20)]


def room(mb, rng, nx, ny, z, door=True):
    """Four walls of 2 m panels, 2 nx by 2 ny metres."""
    for i in range(nx):
        x = -nx + 1 + 2 * i
        P.wall_panel(mb, rng, "door" if door and i == nx // 2 else rng.choice(WALLS), M=T(x, -ny, z))
        P.wall_panel(mb, rng, rng.choice(WALLS), M=T(x, ny, z) @ R(0, 0, 180))
    for j in range(ny):
        y = -ny + 1 + 2 * j
        P.wall_panel(mb, rng, rng.choice(WALLS), M=T(-nx, y, z) @ R(0, 0, -90))
        P.wall_panel(mb, rng, rng.choice(WALLS), M=T(nx, y, z) @ R(0, 0, 90))
    for x in (-nx, nx):
        for y in (-ny, ny):
            P.corner_post(mb, rng, M=T(x, y, z))
    if door:
        P.door_plank(mb, rng, paint=rng.choice([None, None, (0.42, 0.16, 0.11), (0.20, 0.34, 0.30), (0.55, 0.42, 0.20)]), M=T(-nx + 1 + 2 * (nx // 2) - 0.44, -ny, z + 0.02) @ R(0, 0, rng.uniform(0, 70)))


def roof(mb, rng, nx, ny, z, kind):
    if kind == "gable":
        P.roof_gable(mb, rng, nx + 0.55, ny + 0.5, rng.uniform(17, 26), ny, M=T(0, 0, z))
    elif kind == "vault":
        P.roof_vault(mb, rng, nx + 0.5, ny + 0.4, rng.uniform(0.9, 1.3), ny, M=T(0, 0, z))
    else:
        P.roof_shed(mb, rng, nx + 0.6, -ny - 1.0, ny + 0.6, rng.uniform(5, 9), (-ny, ny), M=T(0, 0, z))


def stilts(mb, rng, hx, hy, length, z=-0.3):
    pts = [(sx * hx, sy * hy) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in pts:
        P.stilt_post(mb, rng, length, rng.choice(["timber", "timber", "pipe"]), r=0.13, footing=False, M=T(x, y, z - length))
    for (x0, y0), (x1, y1) in ((pts[0], pts[1]), (pts[2], pts[3]), (pts[0], pts[2]), (pts[1], pts[3])):
        for k in range(int(length // 3.2)):
            a, b = z - 3.2 * k - 0.2, z - 3.2 * (k + 1)
            if rng.random() < 0.85:
                if rng.random() < 0.5:
                    a, b = b, a
                rod(mb, "wood", vary((0.36, 0.26, 0.17), rng), (x0, y0, a), (x1, y1, b), 0.055, n=5)


def house(seed, nx, ny, storeys, kind, length):
    rng = random.Random(seed)
    mb = MB()
    P.deck(mb, rng, 2 * nx + 1.8, 2 * ny + 2.4)
    stilts(mb, rng, nx + 0.6, ny + 0.8, length)
    z = 0.0
    room(mb, rng, nx, ny, z)
    z += P.WALL_H
    if storeys == 2:
        P.deck(mb, rng, 2 * nx + 1.4, 2 * ny + 1.2, M=T(0, 0, z + 0.3))
        z += 0.3
        mx, my = max(1, nx - rng.randint(0, 1)), ny
        room(mb, rng, mx, my, z)
        for x in np.arange(-nx, nx, 2.0):
            P.railing(mb, rng, 2.0, "rope", M=T(x + 0.9, -ny - 0.5, z))
        z += P.WALL_H
        nx, ny = mx, my
    roof(mb, rng, nx, ny, z, kind)
    fy = -ny - 1.1
    P.railing(mb, rng, 2.0, rng.choice(["rope", "plank"]), M=T(nx - 1.0, fy, 0) if rng.random() < 0.8 else T(-nx + 1.0, fy, 0))
    for _ in range(rng.randint(2, 5)):
        x, y = rng.choice([(rng.uniform(-nx, nx), -ny - rng.uniform(0.35, 0.8)), (rng.choice([-1, 1]) * (nx + 0.45), rng.uniform(-ny, ny))])
        rng.choice([P.crate_slat, P.barrel_drum, P.barrel_wood, P.basket, P.rope_coil, P.sack])(mb, rng, M=T(x, y, 0) @ R(0, 0, rng.uniform(0, 360)))
    if rng.random() < 0.75:  # a cloth awning off the front
        c = rng.choice(CLOTH)
        w = rng.uniform(1.4, 2.6)
        x = rng.uniform(-nx + 0.4, nx - 0.4)
        g = [[(x - w / 2 + w * i / 6, -ny - 0.05 - 1.7 * j / 4, 2.35 - 0.55 * j / 4 - 0.16 * math.sin(math.pi * i / 6) * math.sin(math.pi * j / 4)) for i in range(7)] for j in range(5)]
        sheet(mb, "sailcloth", vary(c, rng), g, thick=0.01)
        for sx in (-1, 1):
            rod(mb, "wood", (0.4, 0.3, 0.2), (x + sx * w / 2, -ny - 1.7, 0), (x + sx * w / 2, -ny - 1.72, 1.85), 0.035, n=5)
    if rng.random() < 0.5:
        P.washing_line(mb, rng, 2 * nx + 0.6, 0.3, M=T(-nx - 0.3, -ny - 1.15, 2.1))
    if rng.random() < 0.5:
        P.ladder_timber(mb, rng, 3.4, M=T(nx + 0.35, 0.3, 0) @ R(0, -9, 0) @ R(0, 0, 90))
    if rng.random() < 0.6:  # a mast with a pennant, a stovepipe
        h = rng.uniform(2.5, 5.0)
        x, y = nx + 0.5, ny + 0.6
        rod(mb, "wood", (0.40, 0.31, 0.21), (x, y, 0), (x, y, z + h), 0.05, n=5)
        c = rng.choice(CLOTH)
        sheet(mb, "sailcloth", c, [[(x + 0.05 + 0.32 * i, y + 0.06 * math.sin(i * 1.4), z + h - 0.1 - 0.5 * j * (1 - i / 7)) for i in range(6)] for j in range(2)], thick=0.006, up=(0, 1, 0))
    if rng.random() < 0.6:
        x, y = rng.uniform(-nx * 0.5, nx * 0.5), rng.uniform(-ny * 0.5, ny * 0.5)
        rod(mb, "metal", (0.20, 0.17, 0.15), (x, y, z - 0.3), (x, y, z + 1.9), 0.09, n=8)
    return mb


def scaffold(seed, levels, w=4.0, d=2.4):
    """Open bamboo staging with decks: how the town climbs a king's flank."""
    rng = random.Random(seed)
    mb = MB()
    H = 2.7
    for x in (-w / 2, 0, w / 2):
        for y in (-d / 2, d / 2):
            rod(mb, "wood", vary((0.42, 0.32, 0.20), rng), (x, y, -6), (x + rng.uniform(-0.1, 0.1), y, levels * H + rng.uniform(0.3, 2.2)), 0.06, n=5)
    for k in range(levels + 1):
        z = k * H
        P.deck(mb, rng, w + 0.5, d, bearers=False, M=T(0, 0, z))
        for y in (-d / 2, d / 2):
            rod(mb, "wood", vary((0.42, 0.32, 0.20), rng), (-w / 2 - 0.5, y, z - 0.18), (w / 2 + 0.5, y, z - 0.18), 0.05, n=5)
            rod(mb, "rope", (0.55, 0.45, 0.30), (-w / 2, y, z + 0.95), (w / 2, y, z + 0.95), 0.02, n=4)
        if k < levels:
            s = rng.choice([-1, 1])
            rod(mb, "wood", vary((0.42, 0.32, 0.20), rng), (-s * w / 2, -d / 2, z), (s * w / 2, -d / 2, z + H), 0.045, n=5)
            P.ladder_timber(mb, rng, H + 0.4, M=T(rng.uniform(-1.2, 1.2), d / 2 - 0.45, z) @ R(8, 0, 0))
        if rng.random() < 0.6:
            c = rng.choice(CLOTH)
            x0 = rng.uniform(-w / 2, 0)
            sheet(mb, "sailcloth", vary(c, rng), [[(x0 + 0.4 * i, -d / 2 - 0.05 - 0.03 * math.sin(i * 2), z + 0.9 - 0.32 * j) for i in range(6)] for j in range(3)], thick=0.008, up=(0, 1, 0))
        for _ in range(2):
            if rng.random() < 0.6:
                rng.choice([P.crate_slat, P.barrel_drum, P.sack, P.basket])(mb, rng, M=T(rng.uniform(-w / 2, w / 2), rng.uniform(-0.5, 0.5), z))
    return mb


def awning(seed):
    rng = random.Random(seed)
    mb = MB()
    w, d, c, c2 = rng.uniform(4, 7), rng.uniform(3, 5), rng.choice(CLOTH), rng.choice(CLOTH)
    n, m = 12, 8
    g = [[(-w / 2 + w * i / n, -d / 2 + d * j / m, 2.7 + 0.5 * j / m - 0.75 * math.sin(math.pi * i / n) * math.sin(math.pi * j / m)) for i in range(n + 1)] for j in range(m + 1)]
    sheet(mb, "sailcloth", lambda k, cc: c if (k // 2) % 2 or seed % 2 else c2, g, thick=0.01)
    for sx in (-1, 1):
        for sy, z in ((-1, 2.7), (1, 3.2)):
            rod(mb, "wood", vary((0.42, 0.32, 0.20), rng), (sx * w / 2, sy * d / 2, 0), (sx * w / 2, sy * d / 2, z + 0.5), 0.05, n=5)
    return mb


# ---------------------------------------------------------------------------- people, from the same anatomy as the kings
SKIN = [(0.28, 0.145, 0.085), (0.36, 0.20, 0.12), (0.20, 0.10, 0.06)]
WEAR = [((0.045, 0.060, 0.105), (0.030, 0.036, 0.055)), ((0.10, 0.12, 0.17), (0.05, 0.05, 0.06)), ((0.30, 0.13, 0.05), (0.04, 0.05, 0.085)),
        ((0.36, 0.30, 0.20), (0.09, 0.075, 0.06)), ((0.22, 0.055, 0.045), (0.05, 0.045, 0.05)), ((0.09, 0.17, 0.17), (0.04, 0.05, 0.06))]


def person(name, pose, wear, skin, long_hair=False, suit=False):
    """A towns-person about 1.7 m tall, or a diver in a full dark dive suit. pose: {bone prefix: (axis, degrees)} applied down the chain."""
    key = "king3_west"
    v = K.DATA[key + "_v"].astype(float) * 1.72
    hd = K.DATA[key + "_head"].astype(float) * 1.72
    v = v * [0.80, 0.86, 1.0]
    hd = hd * [0.80, 0.86, 1.0]
    A = {b: (np.eye(3), np.zeros(3)) for b in K.BONES}
    order = {"upperleg01": ["upperleg02", "lowerleg01", "lowerleg02", "foot", "toe"], "lowerleg01": ["lowerleg02", "foot", "toe"],
             "upperarm01": ["upperarm02", "lowerarm01", "lowerarm02", "wrist", "metacarpal", "finger"], "lowerarm01": ["lowerarm02", "wrist", "metacarpal", "finger"]}
    trunk = pose.get("trunk")
    if trunk:
        piv = hd[K.BI["spine04"]]
        Rm = K.rot(*trunk)
        for b in K.BONES:
            if not b.startswith(("upperleg", "lowerleg", "foot", "toe", "pelvis", "root", "spine05")):
                A[b] = (Rm, piv - Rm @ piv)
    for j in ("upperarm01", "lowerarm01", "upperleg01", "lowerleg01"):
        for s in "LR":
            if (j, s) in pose:
                bn = f"{j}.{s}"
                M0, T0 = A[bn]
                piv = M0 @ hd[K.BI[bn]] + T0
                Rm = K.rot(*pose[(j, s)])
                for b in K.BONES:
                    if b == bn or (b.endswith("." + s) and b.startswith(tuple(order[j]))):
                        M1, T1 = A[b]
                        A[b] = (Rm @ M1, Rm @ (T1 - piv) + piv)
    Ms, Ts = np.stack([A[b][0] for b in K.BONES]), np.stack([A[b][1] for b in K.BONES])
    wi, wv = K.DATA["w_idx"], K.DATA["w_val"]

    def part(*pre):
        ids = [i for i, b in enumerate(K.BONES) if b.startswith(pre)]
        return np.where(np.isin(wi, ids), wv, 0).sum(1)
    hands = part("wrist", "metacarpal", "finger")
    head = part("head", "eye", "jaw", "levator", "oculi", "orbicularis", "oris", "risorius", "special", "temporalis", "tongue")
    neck = part("neck")
    legs = part("lowerleg", "upperleg")
    feet = part("foot", "toe")
    fore = part("lowerarm")
    me = K.mesh_object("tmp", v, K.QUADS)
    _, nrm = K.arrays(me)
    bpy.data.meshes.remove(me.data)
    zrel = v[:, 2] / 1.72
    tunic = (zrel > 0.40) & (head < 0.4) & (hands < 0.5) & (neck < 0.6) & (feet < 0.5)
    trousers = (zrel <= 0.40) & (feet < 0.5)
    cloth, trouser = WEAR[wear]
    col = np.tile(np.array(SKIN[skin]), (len(v), 1))
    col[tunic & (fore < 0.6)] = cloth
    col[trousers] = trouser
    belt = tunic & (np.abs(zrel - 0.58) < 0.012) & (fore < 0.1) & (part("upperarm") < 0.1)
    col[belt] = (0.20, 0.13, 0.06)
    if suit:  # neck to ankle and wrist, with pale seams at the waist and shins
        body = (head < 0.4) & (hands < 0.5) & (neck < 0.8)
        col[body] = (0.018, 0.028, 0.055)
        col[belt | (np.abs(zrel - 0.27) < 0.008) & (legs > 0.5)] = (0.32, 0.26, 0.15)
    hair = (head > 0.5) & ((v[:, 1] > hd[K.BI["head"]][1] - 0.012 + 0.45 * np.maximum(0, hd[K.BI["head"]][2] + 0.115 - v[:, 2])) & (v[:, 2] > hd[K.BI["head"]][2] - 0.01) | (v[:, 2] > hd[K.BI["head"]][2] + 0.125))
    col[hair] = (0.012, 0.010, 0.010)
    fold = 0.010 * K.vnoise(v * [16, 16, 5], 3)  # loose, hanging cloth
    v = v + nrm * ((0.036 + fold) * tunic + (0.036 + fold) * trousers + 0.02 * hair)[:, None]
    flare = tunic * K.smoothstep(0.58, 0.42, zrel) * (part("upperarm", "lowerarm", "wrist", "finger", "metacarpal") < 0.1)
    v[:, :2] *= 1 + 0.35 * flare[:, None]
    pv = np.einsum("nk,nkij,nj->ni", wv, Ms[wi], v) + np.einsum("nk,nki->ni", wv, Ts[wi])
    pv[:, 2] -= pose.get("drop", 0.0)
    b = K.Bag()
    b.add(pv, K.QUADS)
    cols = [col]
    hM, hT = A["head"]
    if long_hair:  # a bun and a plait
        c0 = hM @ (hd[K.BI["head"]] + [0, 0.10, 0.075]) + hT
        s = np.array([[math.cos(a) * math.sin(p), math.sin(a) * math.sin(p), math.cos(p)] for p in np.linspace(0, math.pi, 7) for a in np.linspace(0, 2 * math.pi, 9)]).reshape(7, 9, 3)
        n0 = b.n
        b.grid(c0 + s * 0.058 - [0, 0, pose.get("drop", 0.0)])
        cols.append(np.tile([0.012, 0.010, 0.010], (b.n - n0, 1)))
    ob = K.mesh_object(name, np.concatenate(b.v), np.concatenate(b.f), bpy.data.materials.get("JAL_People") or people_material())
    a = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    c = np.concatenate(cols)
    a.data.foreach_set("color", np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel())
    keep(name, ob)


def people_material():
    m = bpy.data.materials.new("JAL_People")
    m.use_nodes = True
    n = L.N(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    c = n("ShaderNodeVertexColor", layer_name="Col").outputs["Color"]
    r = n("ShaderNodeObjectInfo").outputs["Random"]
    hs = n("ShaderNodeHueSaturation", {"Hue": 0.5, "Saturation": 1.0, "Value": n.math("MULTIPLY_ADD", r, 0.7, 0.7), "Color": c})
    m.node_tree.links.new(hs.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


X, Y_, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
POSES = {
    "stand": {("upperarm01", "L"): (Y_, 33), ("upperarm01", "R"): (Y_, -33), ("lowerarm01", "L"): (X, -12)},
    "talk": {("upperarm01", "L"): (Y_, 33), ("upperarm01", "R"): (Y_, -26), ("lowerarm01", "R"): (X, -75), ("lowerarm01", "L"): (X, -20)},
    "walk": {("upperleg01", "L"): (X, -24), ("lowerleg01", "L"): (X, 12), ("upperleg01", "R"): (X, 20), ("lowerleg01", "R"): (X, 18), ("upperarm01", "L"): (Y_, 34),
             ("upperarm01", "R"): (Y_, -34), ("lowerarm01", "R"): (X, -30), ("lowerarm01", "L"): (X, -8), "trunk": (X, 4)},
    "carry": {("upperleg01", "L"): (X, -20), ("lowerleg01", "L"): (X, 14), ("upperleg01", "R"): (X, 14), ("lowerleg01", "R"): (X, 12), ("upperarm01", "L"): (X, -40),
              ("upperarm01", "R"): (X, -40), ("lowerarm01", "R"): (X, -50), ("lowerarm01", "L"): (X, -50), "trunk": (X, 8)},
    "sit": {("upperleg01", "L"): (X, -82), ("upperleg01", "R"): (X, -78), ("lowerleg01", "L"): (X, 80), ("lowerleg01", "R"): (X, 70), ("upperarm01", "L"): (Y_, 30),
            ("upperarm01", "R"): (Y_, -30), ("lowerarm01", "R"): (X, -55), ("lowerarm01", "L"): (X, -50), "trunk": (X, 10), "drop": 0.44},
    "row": {("upperleg01", "L"): (X, -72), ("upperleg01", "R"): (X, -72), ("lowerleg01", "L"): (X, 50), ("lowerleg01", "R"): (X, 50), ("upperarm01", "L"): (X, -48),
            ("upperarm01", "R"): (X, -48), ("lowerarm01", "R"): (X, -30), ("lowerarm01", "L"): (X, -30), "trunk": (X, 22), "drop": 0.44},
}
POSES["swim"] = {("upperarm01", "L"): (X, -165), ("upperarm01", "R"): (X, -160), ("lowerarm01", "L"): (X, -5), ("upperleg01", "L"): (X, 8), ("upperleg01", "R"): (X, -14), ("lowerleg01", "R"): (X, 24), ("lowerleg01", "L"): (X, 10)}
FOLK = []


def make_people():
    rng = random.Random(4)
    for p in POSES:
        for i in range(5):
            nm = f"folk_{p}_{i}"
            person(nm, POSES[p], rng.randrange(len(WEAR)), rng.randrange(3), long_hair=i % 2 == 0, suit=p == "swim")
            FOLK.append(nm)


def folk(rng, loc, yaw=None, poses=("stand", "talk", "walk", "carry")):
    return put(f"folk_{rng.choice(poses)}_{rng.randrange(5)}", loc, rng.uniform(0, 6.28) if yaw is None else yaw, rng.uniform(0.9, 1.05), "people")


# ---------------------------------------------------------------------------- the wreck-hull harbours
def hull_material():
    m = bpy.data.materials.new("JAL_WreckPlate")
    m.use_nodes = True
    n = L.N(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    c = n("ShaderNodeVertexColor", layer_name="Col").outputs["Color"]
    col = n.mix(n.ramp(n.noise(pos, 0.7, 8, 0.7), (0.44, 0.0), (0.60, 0.9)), c, (0.16, 0.062, 0.026))
    st = n("ShaderNodeVectorMath", {0: pos, 1: (1.5, 1.5, 0.1)}, operation="MULTIPLY").outputs[0]
    col = n.mix(n.ramp(n.noise(st, 1.0, 5), (0.52, 0.0), (0.66, 0.7)), col, (0.05, 0.035, 0.028))
    # the drowned age's shell metal: a mother-of-pearl sheen where the grime has worn off
    fr = n("ShaderNodeLayerWeight", {"Blend": 0.4}).outputs["Facing"]
    ph = n.math("FRACT", n.math("MULTIPLY_ADD", fr, 1.7, n.noise(pos, 0.25, 3)))
    pearl = n.ramp(ph, (0.0, (0.10, 0.30, 0.34)), (0.35, (0.26, 0.17, 0.36)), (0.7, (0.38, 0.26, 0.20)), (1.0, (0.10, 0.30, 0.34)))
    col = n.mix(n.ramp(n.noise(pos, 0.45, 6, 0.6), (0.36, 0.65), (0.50, 0.0)), col, pearl)
    m.node_tree.links.new(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.55
    m.node_tree.links.new(n.math("MULTIPLY_ADD", n.noise(pos, 1.2, 6), 0.7, 0.12), b.inputs["Roughness"])
    m.node_tree.links.new(n("ShaderNodeBump", {"Height": n.noise(pos, 2.0, 7, 0.6), "Strength": 0.5, "Distance": 0.12}).outputs[0], b.inputs["Normal"])
    return m


def wreck(seed, length=J.HULL_SIZE[0], beam=J.HULL_SIZE[1] + 4, height=J.HULL_SIZE[2] + 1.5):
    """An old ship's shell lying on its side: ribs, and salvaged plates riveted over them with gaps where plates are gone."""
    rng = np.random.default_rng(seed)
    nl, na = 46, 15
    bend = rng.choice([-1, 1]) * 9

    def at(u, a, out=0.0):
        t = 2 * u - 1
        k = max(0.0, 1 - abs(t) ** 2.6) ** 0.6 * (0.94 + 0.06 * math.cos(3 * t))
        w, h = beam / 2 * (0.12 + 0.88 * k) + out, height * (0.18 + 0.82 * k) + out
        return np.array([t * length / 2, w * math.cos(a) + bend * t * t, max(-4.0, h * math.sin(a)) + 0.35 * height * max(0, t) ** 4 - 0.6])
    b, cols = K.Bag(), []
    tones = [(0.13, 0.13, 0.13), (0.20, 0.20, 0.20), (0.17, 0.10, 0.07), (0.10, 0.15, 0.17), (0.26, 0.24, 0.20), (0.09, 0.09, 0.11)]
    a0, a1 = -0.35, math.pi + 0.35

    def quadpatch(u0, u1, p0, p1, off, col):
        g = np.array([[at(u0 + (u1 - u0) * i / 2, p0 + (p1 - p0) * j / 3, off) for i in range(3)] for j in range(4)])
        lo = np.array([[at(u0 + (u1 - u0) * i / 2, p0 + (p1 - p0) * j / 3, off - 0.14) for i in range(3)] for j in range(4)])
        n0 = b.n
        b.grid(g)
        e = np.concatenate([g[0], g[1:, -1], g[-1, ::-1][1:], g[::-1, 0][1:]])
        f = np.concatenate([lo[0], lo[1:, -1], lo[-1, ::-1][1:], lo[::-1, 0][1:]])
        b.grid(np.stack([f, e]))
        cols.append(np.tile(np.array(col) * rng.uniform(0.6, 1.3), (b.n - n0, 1)))
    holes = [(rng.uniform(0.1, 0.9), rng.uniform(0.2, 2.6), rng.uniform(0.04, 0.09), rng.uniform(0.25, 0.55)) for _ in range(9)]
    for i in range(nl):
        for j in range(na):
            u0, u1 = i / nl, (i + 1) / nl
            p0, p1 = a0 + (a1 - a0) * j / na, a0 + (a1 - a0) * (j + 1) / na
            um, pm = (u0 + u1) / 2, (p0 + p1) / 2
            if any(((um - h[0]) / h[2]) ** 2 + ((pm - h[1]) / h[3]) ** 2 < 1 for h in holes) or rng.random() < 0.05:
                continue
            quadpatch(u0 - 0.001, u1 + 0.0016, p0 - 0.01, p1 + 0.012, rng.uniform(0, 0.12), tones[rng.integers(len(tones))])
            if rng.random() < 0.10:
                quadpatch(u0 + 0.004, u1 + 0.006, p0 + 0.04, p1 - 0.02, 0.24, tones[rng.integers(len(tones))])
    for i in range(0, nl + 1, 2):  # the ribs
        a = np.linspace(a0, a1, 30)
        pts = np.array([at(min(0.995, max(0.005, i / nl)), q, -0.45) for q in a])
        n0 = b.n
        K.tube(b, pts, np.full(30, 0.28), up=(1, 0, 0), flat=1.0, n=6)
        cols.append(np.tile([0.10, 0.075, 0.06], (b.n - n0, 1)))
    ob = K.mesh_object(f"wreck{seed}", np.concatenate(b.v), np.concatenate(b.f), bpy.data.materials.get("JAL_WreckPlate") or hull_material(), smooth=False)
    ca = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    c = np.concatenate(cols)
    ca.data.foreach_set("color", np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel())
    keep(f"wreck{seed}", ob)


# ---------------------------------------------------------------------------- placing it all
def build(kings, info, log):
    rng = random.Random(21)
    solids = []
    # the library
    spec = [(2, 2, 1, "gable"), (2, 2, 1, "shed"), (2, 2, 2, "gable"), (2, 1, 1, "shed"), (3, 2, 1, "vault"), (2, 2, 1, "vault"), (3, 2, 2, "shed"),
            (2, 2, 2, "vault"), (1, 2, 2, "shed"), (3, 2, 1, "gable")]
    for i, (nx, ny, st, kind) in enumerate(spec):
        for ln, tag in ((8.0, "s"), (17.0, "w")):
            keep(f"house{i}{tag}", house(100 + i, nx, ny, st, kind, ln).build("h"))
    for i in range(5):
        keep(f"scaffold{i}", scaffold(300 + i, 2 + i % 3, w=3.6 + 0.6 * (i % 3)).build("s"))
    for i in range(6):
        keep(f"awning{i}", awning(400 + i).build("a"))
    for nm, fn in (("stall0", P.stall_awning), ("stall1", P.stall_leanto), ("stall2", P.stall_canopy), ("stall3", P.stall_salvage), ("ridge", P.awning_ridge),
                   ("crate", P.crate_lidded), ("slat", P.crate_slat), ("drum", P.barrel_drum), ("barrel", P.barrel_wood), ("sack", P.sack), ("nets", P.net_pile), ("rack", P.net_rack),
                   ("coil", P.rope_coil), ("tithe", P.tithe_table), ("bench", P.bench), ("bitt", P.bitt_metal), ("jar", P.jar), ("basket", P.basket)):
        for v in range(2):
            mb = MB()
            fn(mb, random.Random(zl(nm) + v))
            keep(f"{nm}.{v}", mb.build(nm))
    for nm, fn in (("bollard", lambda m, r: P.bollard_stone(m, r, roped=True)), ("bunting", lambda m, r: P.bunting_fish(m, r, 14.0, 1.1)),
                   ("lanterns", lambda m, r: P.lantern_string(m, r, 10.0, 0.9, 11)), ("washing", lambda m, r: P.washing_line(m, r, 9.0, 0.7)),
                   ("ladder6", lambda m, r: P.ladder_bolted(m, r, 6.0)), ("catwalk", lambda m, r: (P.deck(m, r, 6.0, 1.8), stilts(m, r, 2.7, 0.7, 17.0))),
                   ("steps", lambda m, r: P.water_steps(m, r, 6.0, 3.6, water_z=0.6)), ("lantern", lambda m, r: P.fish_lantern(m, r, 0.6, P.PAPER_COLS[0]))):
        mb = MB()
        fn(mb, random.Random(zl(nm)))
        keep(nm, mb.build(nm))
    make_people()
    make_reef()
    log("library", len(LIB))

    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene

    def drop(x, y, z=130.0):
        ok, p, n, _, ob, _ = sc.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)), distance=z + 3)
        return (p, n, ob.name) if ok and p.z > -1 else None

    def across(o, d, dist=80):
        ok, p, n, _, ob, _ = sc.ray_cast(dg, Vector(o), Vector(d), distance=dist)
        return (p, n, ob.name) if ok else None

    todo = []  # placed after all rays are cast, so houses never stand on houses by accident
    spots = []

    def free(p, r):
        if any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (1.3 * (p[2] - q[2])) ** 2 < (r + q[3]) ** 2 for q in spots):
            return False
        spots.append((*p, r))
        return True

    for kn, inf in info.items():
        cx, cy = inf["c"][:2]
        # the crown town: rings of houses on tall stilts inside the crest, stacked toward the middle
        cc, (ax, ay) = np.array(inf["crown_c"]), inf["crown_r"]
        for ring, (k, n, lift) in enumerate(((0.80, 13, 4.6), (0.50, 8, 7.6), (0.12, 3, 11.0), (0.95, 11, 8.8))):
            for i in range(n):
                a = 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n + ring
                p = cc + np.array([math.cos(a) * ax * k, math.sin(a) * ay * k, lift + rng.uniform(-0.8, 1.0)])
                if free(p, 1.9):
                    todo.append((f"house{rng.randrange(10)}s", p, a + math.pi / 2 + rng.uniform(-0.3, 0.3), 0.86))
        # the shoulders, collar and upper back
        for _ in range(5200):
            x, y = cx + rng.uniform(-68, 68), cy + rng.uniform(-30, 30)
            if abs(x - cx) < 21 and y < cy + 6:
                continue  # keep his face and chest clear
            h = drop(x, y)
            if not h or h[1].z < 0.16 or h[0].z < 9 or h[0].z > 64 or h[2].endswith(("crown", "hair")):
                continue
            z = h[0].z + rng.uniform(0.8, 2.6)
            if free((x, y, z), 2.15):
                a = math.atan2(y - cy, x - cx) + math.pi / 2 + rng.uniform(-0.35, 0.35)
                todo.append((f"house{rng.randrange(10)}s", (x, y, z), a, 0.92))
                if rng.random() < 0.55 and free((x, y, z + 5.2), 2.0):
                    todo.append((f"house{rng.randrange(10)}s", (x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), z + 5.4), a + rng.uniform(-0.3, 0.3), 0.88))
        # staging up his flanks and round the crown
        for _ in range(900):
            a = rng.uniform(-0.45, math.pi + 0.45)
            z = rng.uniform(2, 44)
            d = Vector((-math.cos(a), -math.sin(a) * 0.8, 0)).normalized()
            o = Vector((cx, cy, z)) - d * 95
            h = across(o, d, 110)
            if not h or abs(h[1].z) > 0.75 or (h[0].x - cx) ** 2 + (h[0].y - cy) ** 2 > 75 ** 2:
                continue
            p = h[0] - d * 1.5
            up = across(o + Vector((0, 0, 6)), d, 110)
            if not up or (up[0] - h[0]).length > 11:
                continue  # nothing behind its upper floors to lean on
            if free(p, 2.3):
                todo.append((f"scaffold{rng.randrange(5)}" if rng.random() < 0.6 else f"house{rng.randrange(10)}s", p, math.atan2(d.y, d.x) - math.pi / 2 + rng.uniform(-0.1, 0.1), 0.95))
        for i in range(60):
            a = rng.uniform(-0.4, math.pi + 0.3)
            o = cc + np.array([math.cos(a) * 60, math.sin(a) * 60, rng.uniform(-9, 0)])
            d = Vector((-math.cos(a), -math.sin(a), 0))
            h = across(o, d, 70)
            if h and free(h[0], 2.3):
                todo.append((f"scaffold{rng.randrange(5)}", h[0] - d * 1.3, math.atan2(d.y, d.x) - math.pi / 2, 0.85))
        # the stilt village on the water, close round his back and sides
        for _ in range(1100):
            a = rng.uniform(-0.5, math.pi + 0.5)
            d = Vector((-math.cos(a), -math.sin(a), 0))
            h = across(Vector((cx, cy, 1.0)) - d * 95, d, 110)
            if not h:
                continue
            out = abs(rng.gauss(0, 10)) + 2.6
            p = h[0] - d * out
            p.z = rng.uniform(2.2, 4.2)
            if drop(p.x, p.y, 12) or abs(p.x - J.NEELA_HOUSE[0] - 4) < 17 and p.y < 12 or not free(p, 3.1):
                continue
            todo.append((f"house{rng.randrange(10)}w", p, a + math.pi / 2 + rng.choice([0, 0, 1.57, 3.14]) + rng.uniform(-0.12, 0.12), 1.0))
            if rng.random() < 0.6:
                q = p - d * 4.2
                todo.append(("catwalk", (q.x, q.y, p.z - 0.4), a + math.pi / 2, 1.0))
        # ladders from the shoulder to the crown, up the back of his hair
        for sx in (-1, 1):
            a = math.pi / 2 + sx * 0.75
            d = Vector((-math.cos(a), -math.sin(a), 0))
            for k in range(7):
                z = cc[2] - 8 - 6 * k
                h = across(Vector((cc[0], cc[1], z + 3)) - d * 60, d, 70)
                if h:
                    todo.append(("ladder6", h[0] - d * 0.3 - Vector((0, 0, 3)), math.atan2(d.y, d.x) - math.pi / 2, 1.0))
    homes = [t for t in todo if t[0].startswith("house")]
    log("houses", len(homes), "pieces", len(todo))

    # Neela's house, piece for piece as the town kit lays it out, and her neighbours
    neela_house(log)
    nx, ny = J.NEELA_HOUSE
    for i, (dx, dy, t) in enumerate(((31, 5, "house1w"), (24, 19, "house0w"))):
        todo.append((t, (nx + dx, ny + dy, J.NEELA_FLOOR_Z), rng.uniform(-0.1, 0.1), 1.0))
    for nm, p, yaw, s in todo:
        put(nm, p, yaw, s * rng.uniform(0.95, 1.05))
    # people on the decks, lines of bunting, lanterns and washing between neighbours
    for nm, p, yaw, s in rng.sample(homes, min(len(homes), 480)):
        for _ in range(rng.choice([1, 1, 2, 3])):
            f = Vector((rng.uniform(-1.8, 1.8), -2.75 * s, 0.02))
            f.rotate(Matrix.Rotation(yaw, 3, "Z"))
            folk(rng, Vector(p) + f)
    hs = [Vector(t[1]) for t in homes]
    for a in rng.sample(hs, min(len(hs), 330)):
        near = [b for b in hs if 7 < (b - a).length < 24 and abs(b.z - a.z) < 7]
        if near:
            b = rng.choice(near)
            d = b - a
            nm, ln = rng.choice([("bunting", 14.0), ("bunting", 14.0), ("washing", 9.0), ("lanterns", 10.0)])
            o = put(nm, a + Vector((0, 0, 4.2)), math.atan2(d.y, d.x), (d.length / ln, 1.2, 1.2))
            o.rotation_euler = (0, -math.asin(d.z / d.length), math.atan2(d.y, d.x))

    # rope bridges from king to king, two to a gap
    def bridge(a, b, sag, w=1.1):
        a, b = Vector(a), Vector(b)
        d = b - a
        mb = MB()
        P.rope_bridge(mb, random.Random(int(abs(a.x) + 9)), math.hypot(d.x, d.y), sag, w=w, dz=d.z, washing=False, chamfer=0.0)
        o = mb.build("rope_bridge", coll("town"))
        o.location, o.rotation_euler = a, (0, 0, math.atan2(d.y, d.x))
        n = int(d.length / 5)
        for i in range(n):
            t = rng.uniform(0.05, 0.95)
            p = a + d * t
            p.z += -4 * sag * t * (1 - t) + 0.05
            folk(rng, p, math.atan2(d.y, d.x) + rng.choice([1, -1]) * math.pi / 2, ("walk", "carry", "walk"))

    def top(x, y):
        h = drop(x, y)
        return (x, y, h[0].z + 0.4) if h else (x, y, 40)
    for a, b in (((52, -2), (113, 28)), ((50, 10), (116, 40)), ((-52, -2), (-123, 23)), ((-50, 10), (-126, 33))):
        bridge(top(*a), top(*b), 5.5)

    # ---- the middle king's hands
    mx, my = J.MARKET_CENTER
    F = J.MARKET_FLOOR_Z
    pt, mw = Vector((J.PALM_THUMB[0] - 9, J.PALM_THUMB[1] + 1, J.PALM_THUMB[2])), Vector((mx + 29.5 * math.cos(math.radians(118)), my + 29.5 * math.sin(math.radians(118)), F))
    d = mw - pt
    mb = MB()
    P.plank_bridge(mb, random.Random(5), math.hypot(d.x, d.y), w=2.4, bay=3.0, water=2.0, bottom=14.0)
    o = mb.build("plank_bridge", coll("town"))
    o.location, o.rotation_euler = (pt.x, pt.y, 2.5), (0, 0, math.atan2(d.y, d.x))
    for _ in range(26):
        t = rng.random()
        p = pt + d * t
        folk(rng, (p.x, p.y + rng.uniform(-0.7, 0.7), 2.52), math.atan2(d.y, d.x) + rng.choice([1, -1]) * math.pi / 2, ("walk", "carry", "walk", "stand"))
    put("steps", (mw.x - 4, mw.y + 5, -0.6), math.radians(J.STEPS_HEADING - 270), 1.0)
    # stalls: rings on the floor with lanes between, awnings above, more on the terraces
    for r, n in ((21.0, 19), (14.5, 12), (7.5, 6)):
        for i in range(n):
            a = 2 * math.pi * (i + rng.uniform(-0.15, 0.15)) / n + r
            deg = math.degrees(a) % 360
            if abs((deg - J.MARKET_GATE_ANGLE + 180) % 360 - 180) < 13 or abs((deg - J.FERRY_STEPS_ANGLE + 180) % 360 - 180) < 9:
                continue
            p = (mx + r * math.cos(a), my + r * math.sin(a), F)
            put(rng.choice(["stall0", "stall1", "stall2", "stall3", "stall0", "ridge"]) + f".{rng.randrange(2)}", p, a - math.pi / 2, rng.uniform(1.05, 1.3), "market")
            if rng.random() < 0.72:
                put(f"awning{rng.randrange(6)}", (p[0], p[1], F + rng.uniform(0, 0.6)), a - math.pi / 2 + rng.uniform(-0.2, 0.2), rng.uniform(0.85, 1.1), "market")
            for _ in range(3):
                q = rng.uniform(1.2, 2.6)
                b = a + rng.uniform(-0.12, 0.12)
                put(rng.choice(["crate", "slat", "drum", "barrel", "sack", "basket", "jar"]) + f".{rng.randrange(2)}", (mx + (r + q) * math.cos(b), my + (r + q) * math.sin(b), F), rng.uniform(0, 6), 1.15, "market")
    for _ in range(210):
        r, a = 23.5 * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
        folk(rng, (mx + r * math.cos(a), my + r * math.sin(a), F + 0.03))
    for r, z in ((25.3, 4.45), (27.4, 5.95)):  # the terraces: sellers on mats, people sitting
        for _ in range(46):
            a = rng.uniform(0, 2 * math.pi)
            p = (mx + r * math.cos(a), my + r * math.sin(a), z)
            if rng.random() < 0.5:
                folk(rng, p, a - math.pi / 2, ("sit",))
            else:
                put(rng.choice(["crate", "sack", "basket", "jar", "drum"]) + f".{rng.randrange(2)}", p, a, 1.1, "market")
    ring = [Vector((mx + 27 * math.cos(math.radians(a)), my + 27 * math.sin(math.radians(a)), 15.0)) for a in J.MARKET_FINGERS.values()]
    for i in range(len(ring)):
        for j in range(i + 1, len(ring)):
            d = ring[j] - ring[i]
            if d.length < 62:
                put("bunting", ring[i], math.atan2(d.y, d.x), (d.length / 14.0, 2.0, 2.0), "market")

    # the Palm: the tithe quay
    px, py = J.PALM_CENTER
    quay = lambda x, y: (lambda h: (x, y, h[0].z) if h and h[0].z < 6 else None)(drop(x, y, 30))  # noqa: E731
    for i in range(3):
        p = quay(px - 2, py + 14 - 7.4 * i)
        if p:
            put("tithe.0", p, math.pi / 2, 1.0, "market")
            put(f"awning{i}", p, math.pi / 2, 1.05, "market")
    for i in range(70):
        x, y = px + rng.uniform(-13, 13), py + rng.uniform(-6, 24)
        p = quay(x, y)
        if p:
            k = rng.random()
            if k < 0.62:
                folk(rng, p)
            else:
                for q in range(rng.randint(1, 4)):
                    put(rng.choice(["crate", "crate", "slat", "drum", "coil", "nets", "sack"]) + f".{rng.randrange(2)}", (p[0] + rng.uniform(-1, 1), p[1] + rng.uniform(-1, 1), p[2] + 0.02), rng.uniform(0, 6), 1.2, "market")
    for i in range(24):  # the queue of divers paying the king's share
        p = quay(px + 3.5 + 0.5 * math.sin(i), py + 22 - i * 1.05)
        if p:
            folk(rng, p, math.pi / 2 + rng.uniform(-0.3, 0.3), ("stand", "carry", "talk"))
    for y in np.arange(-34, 26, 9.5):
        for s in (-1, 1):
            for off in np.arange(19, 8, -1.0):
                p = quay(px + s * off, py + y)
                if p and p[2] > 0.8:
                    put("bollard", p, 0, 1.5, "market")
                    break

    # ---- boats, ships and wreck harbours
    import boats_ships as BS
    import boats_working as BW
    fleet = {}
    for nm, fn in (("fishing", BW.town_fishing_boat), ("rowboat", BW.town_rowboat), ("skiff", BW.gopal_skiff), ("revati", BW.revati_boat), ("winch", BW.winch_boat),
                   ("black", BS.black_ship), ("white", BS.white_ship)):
        c = fn()[0]
        if c.name in [q.name for q in sc.collection.children]:
            sc.collection.children.unlink(c)
        fleet[nm] = c

    def boat(nm, x, y, yaw, z=0.0):
        o = bpy.data.objects.new("boat_" + nm, None)
        o.instance_type, o.instance_collection = "COLLECTION", fleet[nm]
        o.location, o.rotation_euler = (x, y, z), (rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.02), yaw)
        coll("boats").objects.link(o)
        return o
    boat("black", *J.BLACK_SHIP, math.pi / 2)
    boat("white", *J.WHITE_SHIP, math.pi / 2)
    # a skiff close to the harbour camera, rowing in: the thing of known size in that picture
    boat("skiff", 170.5, -75.0, math.radians(112))
    for t, ps in ((-0.7, "row"), (0.9, "sit"), (1.6, "sit")):
        folk(rng, (170.5 + t * math.cos(math.radians(112)), -75.0 + t * math.sin(math.radians(112)), 0.22), math.radians(112) + (math.pi * 1.5 if ps == "row" else math.pi / 2), (ps,))
    b = boat("revati", mw.x - 9, mw.y + 7, math.radians(35))
    placed = []
    for i in range(420):
        x, y = rng.uniform(-260, 290), rng.uniform(-255, -20)
        if len(placed) > 74 or drop(x, y, 90) or any(math.hypot(x - q[0], y - q[1]) < 9 for q in placed):
            continue
        if abs(x + 90) < 24 and abs(y + 115) < 48 or math.hypot(x - 180, y + 90) < 27 or math.hypot(x + 150, y + 122) < 12 or math.hypot(x - 246, y + 16) < 14:
            continue
        if any(math.hypot((x - h[0]), (y - h[1]) * 2.4) < 46 for h in J.HARBOUR_HULLS):
            continue
        placed.append((x, y))
        yaw = rng.uniform(0, 6.28)
        nm = rng.choice(["fishing", "fishing", "rowboat", "skiff", "revati", "winch"])
        boat(nm, x, y, yaw)
        for k in range(rng.choice([1, 2, 2, 3])):
            t = rng.uniform(-1.0, 1.0)
            folk(rng, (x + t * math.cos(yaw), y + t * math.sin(yaw), 0.30), yaw + math.pi / 2 + rng.choice([0, math.pi]), ("row", "sit", "sit"))
    for i, (x, y, deg) in enumerate(J.HARBOUR_HULLS):
        wreck(500 + i)
        o = put(f"wreck{500 + i}", (x, y, 0), math.radians(deg), 1.0, "harbour")
        solids.append(o)
        ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        w = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)  # noqa: E731
        for u in np.arange(-33, 34, 5.6):
            for side in (-1, 1):
                if rng.random() < 0.82:
                    q = w(u + rng.uniform(-1, 1), side * (9.6 + rng.uniform(0, 2.0)) + 9 * (u / 39) ** 2 * 0)
                    put(f"house{rng.randrange(10)}w", (*q, rng.uniform(2.0, 3.0)), math.radians(deg) + (0 if side < 0 else math.pi), 0.9)
                    if rng.random() < 0.7:
                        q2 = w(u, side * 14.5)
                        put("catwalk", (*q2, 1.4), math.radians(deg), 1.0)
                        for _ in range(2):
                            q3 = w(u + rng.uniform(-2.5, 2.5), side * 14.5)
                            folk(rng, (*q3, 1.42))
            if rng.random() < 0.55:
                put(f"house{rng.randrange(10)}s", (*w(u, rng.uniform(-2, 2)), 10.8), math.radians(deg) + rng.uniform(-0.2, 0.2), 0.8)

    # ---- the broken towers to the north
    import uw_modern as UM
    from uw_geom import MB as _MB  # noqa: F401
    tc = fh.collection("tower_library")
    tl = []
    for i, (fl, fr) in enumerate(((26, (62.0, 1.7, -0.6)), (24, (52.0, -1.5, 0.9)), (18, (38.0, 0.8, 1.5)), (28, (66.0, -1.3, -1.4)))):
        t = UM.office_tower(f"JAL_Tower{i}", tc, bays=(4, 4), floors=fl, seed=700 + i, pane_broken=0.6, fracture=(*fr, 11.0), core=(3, 3))
        tl.append(t)
    r2 = random.Random(7)
    for i in range(20):
        if i == 0:
            x, y = J.HELD_SEA_TOWER
        else:
            x, y = (r2.uniform(-1000, 1000), r2.uniform(780, 1900)) if i % 3 else (o.location.x + r2.uniform(40, 80), o.location.y + r2.uniform(-40, 60))
        t = tl[i % 4]
        o = bpy.data.objects.new(f"tower{i}", t.data)
        s = r2.uniform(0.95, 1.6)
        o.scale = (s, s, s)
        o.location = (x, y, J.CITY_Z - 4)
        o.rotation_euler = (r2.uniform(-0.3, 0.3), r2.uniform(-0.3, 0.3), r2.uniform(0, 3))
        coll("towers").objects.link(o)
    sc.collection.children.unlink(tc)

    race_street(rng, dg, log)
    b, at = K.Bag(), []  # breakfast smoke over the roofs, leaning on the breeze
    for p in rng.sample(hs, 26) + [Vector((mx + rng.uniform(-18, 18), my + rng.uniform(-18, 18), F + 3)) for _ in range(5)]:
        ht, ph = rng.uniform(14, 30), rng.uniform(0, 6)
        t = np.linspace(0, 1, 22)
        cxs = p.x - 9 * t ** 1.5 + 1.0 * np.sin(5 * t + ph) * t
        cys = p.y + 3 + 0.8 * np.cos(4 * t + ph)
        wd = 0.5 + 5.5 * t ** 0.8
        g = np.array([[[cxs[j] + wd[j] * (i / 8 - 0.5), cys[j], p.z + 3.8 + ht * t[j]] for i in range(9)] for j in range(22)])
        b.grid(g)
        at += [[i / 8, t[j], 1] for j in range(22) for i in range(9)]
    o = b.build("smoke", L.smoke(), coll("smoke"))
    o.data.attributes.new("shaft", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(at, np.float32).ravel())
    # coral and weed where the stone meets the sea, and on Neela's stilts
    for (cx, cy), n, r in ([(k, 260, 95) for k in J.KINGS.values()] + [(J.MARKET_CENTER, 150, 60)]):
        for _ in range(n):
            a = rng.uniform(0, 2 * math.pi)
            d = Vector((-math.cos(a), -math.sin(a), 0))
            zz = -abs(rng.gauss(0, 2.2))
            h = across(Vector((cx, cy, zz)) - d * r, d, r + 10)
            if h and h[2].startswith("king"):
                deep = -zz  # nothing grows out into the air
                if deep < 0.35:
                    continue
                o = put(rng.choice(REEF), h[0] - d * 0.05, 0, min(rng.uniform(0.8, 2.4), deep / 0.75), "reef")
                o.rotation_euler = (h[1] * 0.8 + Vector((0, 0, 0.6))).to_track_quat("Z", "Y").to_euler()
    for _ in range(46):
        sx, sy = rng.choice([(-3, -2.7), (0.6, -2.7), (4.2, -2.7), (-3, 1.9), (4.2, 1.9), (-3, -5.7), (0, -5.7), (3, -5.7), (3.3, -5.2), (4.9, -5.2)])
        a = rng.uniform(0, 6.28)
        o = put(rng.choice(REEF), (nx + sx + 0.13 * math.cos(a), ny + sy + 0.13 * math.sin(a), rng.uniform(-2.2, -0.9)), 0, rng.uniform(0.35, 0.7), "reef")
        o.rotation_euler = (rng.uniform(0.6, 1.2) * -math.sin(a), rng.uniform(0.6, 1.2) * math.cos(a), 0)
    for dx, dy, dz, k, yaw in ((-1.2, -5.75, J.NEELA_DECK_Z, 1.0, 0.15), (-0.35, -5.75, J.NEELA_DECK_Z, 0.68, -0.2)):  # breakfast, feet in the sea
        put("folk_sit_0" if k == 1.0 else "folk_sit_3", (nx + dx, ny + dy, dz + 0.02), yaw, k, "people")

    # gulls
    g = np.array([[-0.62, 0.10, 0.10], [-0.30, -0.02, 0.16], [0, -0.06, 0.02], [0.30, -0.02, 0.16], [0.62, 0.10, 0.10], [-0.30, 0.14, 0.14], [0, 0.16, 0.02], [0.30, 0.14, 0.14], [0, -0.26, 0.0], [0, 0.34, 0.0]])
    gf = [[0, 1, 5, 5], [1, 2, 6, 5], [2, 3, 7, 6], [3, 4, 7, 7], [1, 8, 2, 2], [2, 8, 3, 3], [5, 6, 9, 9], [6, 7, 9, 9]]
    gm = fh.mat("JAL_Gull", (0.85, 0.85, 0.82), 0.8, emit=0.22)
    keep("gull", K.mesh_object("gull", g, gf, gm))
    for _ in range(90):
        put("gull", (rng.uniform(-190, 190), rng.uniform(-190, 20), rng.uniform(14, 95)), rng.uniform(0, 6.28), rng.uniform(0.9, 1.5), "gulls", (rng.uniform(-0.4, 0.4), 0))

    # age every plain material the kits brought
    for m in bpy.data.materials:
        if m.name.startswith("M_TOWN_"):
            L.weather(m, 0.38 if "Paper" not in m.name else 0.1, rust="Metal" in m.name, bump=0.4)
        elif m.name.startswith("M_UW_"):
            L.weather(m, 0.7, rust=True, scale=0.25, bump=0.4)
        elif m.name.startswith("M_") and not any(k in m.name for k in ("light", "glow", "window", "eye", "mn_")):
            L.weather(m, 0.5, rust="steel" in m.name, bump=0.35)
    log("town placed", len(bpy.data.objects), "objects")
    return solids


def reef(seed, kind):
    """One coral head: branching, fan or tube; or a clump of ribbon weed."""
    rng = random.Random(seed)
    b = K.Bag()
    if kind == "weed":
        for _ in range(16):
            x, y, h = rng.gauss(0, 0.35), rng.gauss(0, 0.35), rng.uniform(1.0, 3.4)
            ph, an = rng.uniform(0, 6), rng.uniform(0, 6)
            z = np.linspace(0, h, 12)
            sway = 0.25 * z + 0.12 * np.sin(z * 2.2 + ph)
            w = 0.07 * np.sin(np.pi * np.clip(z / h * 0.9 + 0.1, 0, 1)) + 0.01
            c = np.stack([x + sway, y + 0.1 * np.sin(z * 1.7 + ph), z * 0.93], -1)
            s = np.array([math.cos(an), math.sin(an), 0])
            b.grid(np.stack([c - s * w[:, None], c, c + s * w[:, None]], 1))
        return b

    def grow(p, d, r, L_, depth):
        n = 5
        pts = [p]
        for i in range(n):
            d = K.unit(d + np.array([rng.gauss(0, 0.16), rng.gauss(0, 0.16 if kind != "fan" else 0.03), 0.06]))
            pts.append(pts[-1] + d * L_ / n)
        K.tube(b, pts, np.linspace(r, r * (0.72 if depth else 0.45), n + 1), up=(0.3, 1, 0.1), flat=1.0, n=6)
        if depth:
            for _ in range(rng.choice([2, 3, 3])):
                a = rng.uniform(-1.0, 1.0)
                e = np.array([math.sin(a), rng.gauss(0, 0.55) if kind != "fan" else rng.gauss(0, 0.05), math.cos(a) * 0.9])
                grow(pts[rng.choice([3, 4, 5])], K.unit(d * 0.6 + e * 0.8), r * 0.66, L_ * rng.uniform(0.62, 0.88), depth - 1)
    if kind == "tube":
        for _ in range(24):
            a, r0 = rng.uniform(0, 6.28), rng.uniform(0, 0.3)
            K.tube(b, [np.array([r0 * math.cos(a), r0 * math.sin(a), 0]) + np.array([0.25 * math.cos(a), 0.25 * math.sin(a), 1]) * t * rng.uniform(0.35, 0.8) for t in (0, 0.5, 1)], [0.035, 0.045, 0.052], up=(0.2, 1, 0), flat=1.0, n=12)
    else:
        for _ in range(4):
            grow(np.array([rng.gauss(0, 0.12), rng.gauss(0, 0.12), -0.05]), K.unit([rng.gauss(0, 0.35), rng.gauss(0, 0.35) if kind != "fan" else 0, 1]), 0.055, 0.42, 3)
    return b


REEF = []


def make_reef():
    cols = {"pink": ((0.55, 0.12, 0.17), (0.75, 0.36, 0.34)), "orange": ((0.60, 0.20, 0.05), (0.80, 0.45, 0.14)), "violet": ((0.30, 0.14, 0.45), (0.56, 0.40, 0.66)), "cream": ((0.55, 0.45, 0.28), (0.75, 0.68, 0.50))}
    mats = {k: L.living("JAL_Coral_" + k, *v) for k, v in cols.items()}
    weed = L.living("JAL_Weed", (0.05, 0.13, 0.025), (0.16, 0.24, 0.05))
    for i, (kind, c) in enumerate((("branch", "pink"), ("branch", "orange"), ("fan", "violet"), ("tube", "cream"), ("branch", "violet"), ("fan", "pink"), ("tube", "orange"))):
        keep(f"coral{i}", reef(40 + i, kind).build("c", mats[c]))
        REEF.append(f"coral{i}")
    for i in range(3):
        keep(f"weed{i}", reef(60 + i, "weed").build("w", weed))


def race_street(rng, dg, log):
    """The drowned street the young divers race, 14 m down between the middle king's hands, dressed with the underwater kit."""
    import uw_modern as UM
    lib = fh.collection("street_library")
    x1, x0 = J.RACE_STREET_X
    y, z, w = J.RACE_STREET[1], J.CITY_Z, J.RACE_STREET_W

    def piece(nm, fn, *a, **kw):
        keep(nm, fn("JAL_" + nm, lib, *a, **kw))
    piece("road", UM.road)
    piece("roadhole", UM.road, broken="hole", seed=41)
    for i in range(3):
        piece(f"shop{i}", UM.shopfront, broken=i != 1, seed=70 + i)
    piece("lamp", UM.lamp_post)
    piece("lampbent", UM.lamp_post, bent=True)
    piece("bus", UM.bus_shell, on_side=False)
    piece("car", UM.car_shell)
    bpy.context.scene.collection.children.unlink(lib)
    s = "street"
    for i, xx in enumerate(np.arange(x0 - 22, x1 + 16, 15.0)):
        put("roadhole" if i == 2 else "road", (xx, y, z - 1.0), math.pi / 2, 1.0, s)
    for i, xx in enumerate(np.arange(x0 - 18, x1 + 14, 7.6)):
        for side in (-1, 1):
            tl = rng.uniform(-0.04, 0.04)
            put(f"shop{(i + (side > 0)) % 3}", (xx, y + side * (w / 2 + 0.2), z), 0 if side > 0 else math.pi, 1.0, s, (tl, tl))
    for i, xx in enumerate(np.arange(x0 - 10, x1 + 8, 12.0)):
        put("lamp" if i % 2 else "lampbent", (xx, y + (4.8 if i % 2 else -4.8), z), 0 if i % 2 else math.pi, 1.0, s, (rng.uniform(-0.1, 0.1), 0.05))
    put("bus", (x0 + 37, y + 2.6, z), math.radians(-9), 1.0, s, (0.07, 0.02))
    put("car", (x0 + 19, y - 2.6, z), math.radians(20), 1.0, s)
    for i in range(620):
        xx, yy = rng.uniform(x0 - 22, x1 + 2), y + rng.choice([-1, 1]) * abs(rng.gauss(w / 2 - 0.5, 0.9))
        k = rng.random()
        if k < 0.30:
            put(f"weed{rng.randrange(3)}", (xx, yy, z), rng.uniform(0, 6.28), rng.uniform(0.35, 1.0), s)
        elif k < 0.80:
            put(rng.choice(REEF), (xx, yy, z), rng.uniform(0, 6.28), rng.uniform(0.7, 2.3), s)
        else:  # growing on the shop signs and ledges
            sd = rng.choice([-1, 1])
            put(rng.choice(REEF + ["weed0"]), (xx, y + sd * (w / 2 + 0.15), z + rng.uniform(3.4, 6.8)), rng.uniform(0, 6.28), rng.uniform(0.6, 1.3), s, (sd * rng.uniform(0.5, 1.1), 0))
    # three racers and a shoal
    for i, (dx, dy, dz) in enumerate(((0, 0, 0), (-3.0, 2.6, 0.9), (-5.0, 0.6, -0.4))):
        o = put(f"folk_swim_{i}", (x1 - 8.5 + dx, y - 0.6 + dy, z + 4.7 + dz), 0, 1.0, s)
        o.rotation_euler = (math.radians(80), 0, math.radians((-150, -158, -146)[i]))
    v = np.array([[0.13, 0, 0], [0.02, 0.018, 0.035], [0.02, -0.018, 0.035], [0.02, 0, -0.04], [-0.10, 0, 0], [-0.17, 0, 0.045], [-0.17, 0, -0.045]])
    fm = fh.mat("JAL_Fish", (0.55, 0.60, 0.58), 0.25, metal=0.6)
    keep("fish", K.mesh_object("fish", v, [[0, 1, 2, 2], [0, 3, 1, 1], [0, 2, 3, 3], [1, 4, 2, 2], [1, 3, 4, 4], [2, 4, 3, 3], [4, 5, 6, 6]], fm, smooth=False))
    for _ in range(420):
        t = rng.gauss(0, 1)
        put("fish", (x0 + 24 + 6 * t, y + 1.5 + 1.3 * math.sin(t * 1.4) + rng.gauss(0, 0.5), z + 6.8 + 0.9 * math.sin(t) + rng.gauss(0, 0.35)), math.radians(14) + rng.gauss(0, 0.12), rng.uniform(1.3, 2.4), s, (0, rng.gauss(0, 0.1)))
    # shafts of light, leaning with the refracted sun
    b, at = K.Bag(), []
    for _ in range(46):
        xx, yy = rng.uniform(x0 - 20, x1 - 6), y + rng.uniform(-7, 7)
        wd, k = rng.uniform(0.8, 4.0), rng.uniform(0.25, 1.0)
        nu, nv = 9, 6
        g = np.array([[[xx, yy + wd * (i / (nu - 1) - 0.5) * (1 + 0.6 * (1 - j / (nv - 1))) + 5.5 * (1 - j / (nv - 1)), -0.15 + (z + 0.8) * (1 - j / (nv - 1))] for i in range(nu)] for j in range(nv)])
        b.grid(g)
        at += [[i / (nu - 1), j / (nv - 1), k] for j in range(nv) for i in range(nu)]
    o = b.build("sun_shafts", L.rays(), coll("shafts"))
    o.data.attributes.new("shaft", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(at, np.float32).ravel())
    o.visible_shadow = False
    log("race street")


def neela_house(log):
    """The house exactly as the town kit lays it out: its own placement list, and its own recipe for each piece."""
    import json
    import os
    import subprocess
    kit = os.path.join(os.path.dirname(os.path.abspath(P.__file__)), "town_kit.py")
    p = os.path.join(fh.OUT, "kits", "town", "town_kit_vignettes.json")
    if not os.path.exists(p):
        subprocess.run([sys.executable, kit, "--only", "none"], stdout=subprocess.DEVNULL)
    src = open(kit).read()
    table = {}
    exec(src[src.index("KIT = ["):src.index("\n]\n", src.index("KIT = [")) + 3], {"P": P}, table)
    make = {f"KIT_TOWN_{r[0]}_{r[1]}": r[3] for r in table["KIT"]}
    data = json.load(open(p))
    rows = [r for r in (data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))) if r["scene"] == "NeelaHouse"]
    import zlib
    for r in rows:
        nm = r["piece"]
        if nm not in LIB:
            mb = MB()
            make[nm](mb, random.Random(zlib.crc32(nm.encode())))
            keep(nm, mb.build(nm))
        o = put(nm, r["location_m"], 0, tuple(r["scale"]), "neela")
        o.rotation_euler = [math.radians(q) for q in r["rotation_deg"]]
    log("Neela's house", len(rows), "pieces")


def zl(s):
    import zlib
    return zlib.crc32(s.encode()) % 10000

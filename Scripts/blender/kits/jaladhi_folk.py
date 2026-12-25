"""Jaladhi's people for its Blender views: Neela, Varun, the young racers and the town, on the CC0 bodies in data/folk_base.npz.

These are stand-ins for judging the world's scale and mood, not the game's characters. Looks follow Docs/bible/character-look.md:
Neela is 34, lean, dark wet curls cut at the jaw, in a patched dive skin; Varun is 9, all elbows, in a suit already too short.

A pose is {name: (axis, degrees)}: "hips", "trunk", "head", or (joint, "L" or "R") for upperarm01, lowerarm01, wrist, upperleg01, lowerleg01, foot.
Everything is in metres, facing -Y, feet at 0 before posing.
"""
import math
import os

import bpy
import numpy as np

import jaladhi_look as L
import king_kit as K

HERE = os.path.dirname(os.path.abspath(__file__))
D = np.load(os.path.join(HERE, "data", "folk_base.npz"))
BONES = [str(b) for b in D["bones"]]
BI = {b: i for i, b in enumerate(BONES)}
QUADS, WI, WV = D["quads"], D["w_idx"], D["w_val"]
EYES = np.arange(len(WI)) >= 13380
HEADISH = ("head", "eye", "jaw", "levator", "oculi", "orbicularis", "oris", "risorius", "special", "temporalis", "tongue")
CHAIN = {"upperarm01": ("upperarm", "lowerarm", "wrist", "metacarpal", "finger"), "lowerarm01": ("lowerarm", "wrist", "metacarpal", "finger"), "wrist": ("wrist", "metacarpal", "finger"),
         "upperleg01": ("upperleg", "lowerleg", "foot", "toe"), "lowerleg01": ("lowerleg", "foot", "toe"), "foot": ("foot", "toe")}
SKIN = [(0.30, 0.155, 0.088), (0.38, 0.21, 0.125), (0.21, 0.105, 0.062)]


def weight_of(*pre):
    ids = [i for i, b in enumerate(BONES) if b.startswith(pre)]
    return np.where(np.isin(WI, ids), WV, 0).sum(1)


PART = {k: weight_of(*v) for k, v in dict(head=HEADISH, neck=("neck",), hands=("wrist", "metacarpal", "finger"), fore=("lowerarm",), upper=("upperarm",), feet=("foot", "toe"),
                                          shin=("lowerleg",), thigh=("upperleg",), arm=("upperarm", "lowerarm", "wrist", "metacarpal", "finger")).items()}


def solve(body, h, pose):
    """Forward kinematics: each named joint turns everything below it, in world axes, hips first."""
    hd, tl = D[body + "_head"] * float(h), D[body + "_tail"] * float(h)
    M, T = np.repeat(np.eye(3)[None], len(BONES), 0), np.zeros((len(BONES), 3))

    def turn(ids, pivot, R):
        p = M[pivot] @ hd[pivot] + T[pivot]
        for i in ids:
            M[i], T[i] = R @ M[i], R @ (T[i] - p) + p
    below = lambda *pre: [i for i, b in enumerate(BONES) if b.startswith(pre)]  # noqa: E731
    legs = below("upperleg", "lowerleg", "foot", "toe")
    if "hips" in pose:
        turn(range(len(BONES)), BI["root"], K.rot(*pose["hips"]))
    for nm, piv in (("trunk", "spine04"), ("chest", "spine02")):
        if nm in pose:
            up = [i for i in range(len(BONES)) if i not in legs and not BONES[i].startswith(("pelvis", "root", "spine05") + (("spine04", "spine03") if nm == "chest" else ()))]
            turn(up, BI[piv], K.rot(*pose[nm]))
    if "head" in pose:
        turn(below(*HEADISH, "neck03"), BI["neck03"], K.rot(*pose["head"]))
    for j in ("upperarm01", "lowerarm01", "wrist", "upperleg01", "lowerleg01", "foot"):
        for s in "LR":
            if (j, s) in pose:
                turn([i for i, b in enumerate(BONES) if b.endswith("." + s) and b.startswith(CHAIN[j])], BI[f"{j}.{s}"], K.rot(*pose[(j, s)]))
    grip = pose.get("grip", 18)
    for s in "LR":  # hands are never flat boards
        for f in range(2, 6):
            for k in (1, 2, 3):
                i = BI[f"finger{f}-{k}.{s}"]
                a, b = BI[f"finger2-1.{s}"], BI[f"finger5-1.{s}"]
                hinge = (M[a] @ hd[a] + T[a]) - (M[b] @ hd[b] + T[b])
                turn([BI[f"finger{f}-{q}.{s}"] for q in range(k, 4)], i, K.rot(hinge, (grip + 3 * f) * (1 if s == "L" else -1)))
    return M, T, hd, tl


def material():
    m = bpy.data.materials.get("JAL_People")
    if m:
        return m
    m = bpy.data.materials.new("JAL_People")
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    vc = n("ShaderNodeVertexColor", layer_name="Col")
    kind = vc.outputs["Alpha"]  # 0 skin, 0.5 cloth, 1 patched suit
    rest = n("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]
    r = n("ShaderNodeObjectInfo").outputs["Random"]
    suit, cloth = n.math("GREATER_THAN", kind, 0.75), n.math("GREATER_THAN", kind, 0.25)
    warp = n("ShaderNodeVectorMath", {0: rest, 1: n("ShaderNodeVectorMath", {0: n("ShaderNodeTexNoise", {"Vector": rest, "Scale": 5.0}).outputs["Color"], 3: 0.06}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0]
    cell = n("ShaderNodeTexVoronoi", {"Vector": warp, "Scale": 7.5})
    edge = n("ShaderNodeTexVoronoi", {"Vector": warp, "Scale": 7.5}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    v = n("ShaderNodeSeparateXYZ", {0: cell.outputs["Color"]}).outputs["X"]
    col = vc.outputs["Color"]
    hs = n("ShaderNodeHueSaturation", {"Hue": 0.5, "Saturation": 1.0, "Value": n.math("MULTIPLY_ADD", r, 0.6, 0.72), "Color": col}).outputs[0]
    col = n.mix(n.math("SUBTRACT", cloth, suit), col, hs)
    patch = n("ShaderNodeHueSaturation", {"Hue": n.math("MULTIPLY_ADD", v, 0.05, 0.475), "Saturation": 0.95, "Value": n.math("MULTIPLY_ADD", v, 1.0, 0.55), "Color": col}).outputs[0]
    col = n.mix(suit, col, patch)
    dash = n.math("GREATER_THAN", n("ShaderNodeTexNoise", {"Vector": rest, "Scale": 130.0, "Detail": 0.0}).outputs["Fac"], 0.47)
    stitch = n.math("MULTIPLY", n.math("MULTIPLY", n.math("LESS_THAN", edge, 0.013), suit), dash)
    col = n.mix(stitch, col, (0.27, 0.155, 0.055))
    col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(rest, 14, 6, 0.65), (0.50, 0.0), (0.66, 0.5)), cloth), col, (0.20, 0.19, 0.17))  # salt and wear
    t.links.new(col, b.inputs["Base Color"])
    t.links.new(n.math("MULTIPLY_ADD", suit, -0.22, n.math("MULTIPLY_ADD", cloth, 0.28, 0.46)), b.inputs["Roughness"])
    t.links.new(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, cloth), 0.12), b.inputs["Subsurface Weight"])
    b.inputs["Subsurface Radius"].default_value = (0.02, 0.008, 0.004)
    h = n.math("ADD", n.math("MULTIPLY", n.ramp(edge, (0.0, 0.0), (0.05, 1.0)), suit), n.math("MULTIPLY", n.noise(rest, 38, 5, 0.6), 0.6))
    t.links.new(n("ShaderNodeBump", {"Height": h, "Strength": 0.35, "Distance": 0.006}).outputs[0], b.inputs["Normal"])
    h = bpy.data.materials.new("JAL_Hair")
    h.use_nodes = True
    q = h.node_tree.nodes["Principled BSDF"]
    q.inputs["Base Color"].default_value = (0.013, 0.010, 0.009, 1)
    q.inputs["Roughness"].default_value = 0.34
    return m


SUITS = {  # base, second tone on the limbs' ends, strap
    "neela": ((0.034, 0.040, 0.060), (0.028, 0.032, 0.048), (0.17, 0.095, 0.035)), "varun": ((0.055, 0.075, 0.045), (0.045, 0.062, 0.040), (0.14, 0.10, 0.045)),
    "navy": ((0.016, 0.034, 0.090), (0.012, 0.024, 0.060), (0.46, 0.30, 0.09)), "teal": ((0.020, 0.080, 0.075), (0.015, 0.055, 0.060), (0.46, 0.30, 0.09)),
    "plum": ((0.085, 0.030, 0.060), (0.055, 0.022, 0.045), (0.46, 0.30, 0.09))}
# nothing red, tan or cream: on a close-fitting body those read as bare skin in low sun
WEAR = [((0.045, 0.060, 0.105), (0.030, 0.036, 0.055)), ((0.10, 0.12, 0.17), (0.05, 0.05, 0.06)), ((0.050, 0.085, 0.060), (0.03, 0.035, 0.045)),
        ((0.13, 0.15, 0.16), (0.05, 0.045, 0.04)), ((0.065, 0.050, 0.095), (0.05, 0.045, 0.05)), ((0.09, 0.17, 0.17), (0.04, 0.05, 0.06))]


def person(name, body="man", h=1.72, pose=None, suit=None, wear=0, skin=0, curls=70, curl_len=0.10, flow=(0, 0, -1), fins=False, coat=None, detail=1, seed=0):
    """Returns one object (skin, suit or clothes, hair, belt and knife). `flow` is where hair and loose cloth trail."""
    pose = pose or {}
    rng = np.random.default_rng(seed)
    v = D[body + "_v"].astype(float) * h
    M, T, hd, tl = solve(body, h, pose)
    me = K.mesh_object("tmp", v, QUADS)
    _, nrm = K.arrays(me)
    nrm = nrm.astype(float)
    bpy.data.meshes.remove(me.data)
    z = v[:, 2] / h
    P = PART
    col = np.tile(np.array(SKIN[skin]), (len(v), 1))
    kind = np.zeros(len(v))
    out = np.zeros(len(v))
    ez, ey = v[EYES, 2].mean(), v[EYES, 1].min()
    top = v[:, 2].max()
    headv = (P["head"] > 0.5) & ~EYES
    depth = v[headv, 1].max() - v[headv, 1].min()
    rel = (v[:, 2] - ez) / (top - ez)
    scalp = headv & ((v[:, 1] - ey) / depth > np.where(rel > 0, 0.60 - 1.12 * rel, 0.60)) & (rel > -0.72)
    lips = headv & (rel < -0.52) & (rel > -0.75) & (np.abs(v[:, 0]) < 0.014 * h) & (v[:, 1] < ey + 0.012 * h)
    col[lips] *= [0.95, 0.70, 0.72]
    if suit:
        a, b_, strap = SUITS[suit]
        short = suit == "varun"
        bod = (P["head"] < 0.35) & (P["neck"] < 0.75) & (P["hands"] < (0.02 if short else 0.45)) & (P["feet"] < 0.45)
        if short:  # already too short at wrist and ankle
            fore_t = np.einsum("ij,ij->i", v - hd[BI["lowerarm01.L"]], np.tile(K.unit(hd[BI["wrist.L"]] - hd[BI["lowerarm01.L"]]), (len(v), 1))) / np.linalg.norm(hd[BI["wrist.L"]] - hd[BI["lowerarm01.L"]])
            bod &= ~((P["shin"] > 0.5) & (z < 0.115)) & ~((P["fore"] > 0.5) & (v[:, 0] > 0) & (fore_t > 0.72)) & ~((P["fore"] > 0.5) & (v[:, 0] < 0) & (np.abs(v[:, 0]) > np.abs(v[P["fore"] > 0.5, 0]).max() * 0.88))
        col[bod], kind[bod], out[bod] = a, 1.0, 0.005
        ends = bod & ((P["fore"] > 0.5) | (P["shin"] > 0.5))
        col[ends] = b_
        torso = bod & (P["arm"] < 0.35) & (P["thigh"] < 0.5)
        waist = 0.585 if body != "varun" else 0.575
        belt = torso & (np.abs(z - waist) < 0.013)
        xs = v[:, 0] / h
        straps = torso & (z > waist) & (np.abs(np.abs(xs) - (0.035 + 0.12 * (z - waist))) < 0.011) if suit not in ("neela", "varun") else np.zeros(len(v), bool)
        cuff = bod & (((P["fore"] > 0.2) & (P["hands"] > 0.28)) | ((P["shin"] > 0.2) & (P["feet"] > 0.25)) | (P["neck"] > 0.55))
        for m_ in (belt, straps, cuff if suit != "varun" else belt):
            col[m_], kind[m_], out[m_] = strap, 0.5, 0.011
        if suit == "neela":  # the rust patch on her thigh
            q = hd[BI["upperleg02.L"]] + [0.02 * h, -0.05 * h, -0.03 * h]
            pt = bod & (np.linalg.norm((v - q) * [1, 0.7, 1], axis=1) < 0.040 * h)
            col[pt], out[pt] = (0.24, 0.075, 0.030), 0.009
        if suit == "varun":  # knees patched with his mother's offcuts
            for s in "LR":
                q = hd[BI[f"lowerleg01.{s}"]] + [0, -0.03 * h, 0]
                pt = np.linalg.norm(v - q, axis=1) < 0.045 * h
                col[pt], out[pt] = (0.095, 0.050, 0.150), 0.009
    else:
        cl, tr = WEAR[wear]
        tunic = (z > 0.455) & (P["head"] < 0.4) & (P["hands"] < 0.5) & (P["neck"] < 0.6) & (P["feet"] < 0.5)
        trousers = (z <= 0.455) & (P["feet"] < 0.4)
        col[tunic & (P["fore"] < 0.55)], kind[tunic & (P["fore"] < 0.55)] = cl, 0.5
        col[trousers], kind[trousers] = tr, 0.5
        belt = tunic & (np.abs(z - 0.58) < 0.014) & (P["arm"] < 0.1)
        col[belt] = (0.20, 0.13, 0.06)
        fold = 0.007 * K.vnoise(v * [18, 18, 5], 3)
        out += (0.022 + fold) * (kind > 0.2)
        fl = tunic * K.smoothstep(0.57, 0.45, z) * (P["arm"] < 0.1)
        v[:, :2] *= 1 + 0.16 * fl[:, None]
    irisy = EYES & (v[:, 1] < ey + 0.0035 * h)
    col[EYES] = (0.62, 0.58, 0.54)
    col[irisy] = (0.02, 0.012, 0.008)
    col[scalp], kind[scalp] = (0.013, 0.010, 0.009), 0.26
    out[scalp] = 0.010 + 0.004 * K.vnoise(v[scalp] * 60, 5)
    vv = v + nrm * out[:, None]
    pv = np.einsum("nk,nkij,nj->ni", WV, M[WI], vv) + np.einsum("nk,nki->ni", WV, T[WI])
    pn = np.einsum("nk,nkij,nj->ni", WV, M[WI], nrm)
    f = QUADS
    att = [pv, np.column_stack([col, kind]), v]
    if detail > 1:
        joined = np.column_stack([pv, col, kind, v])
        ob = K.mesh_object("tmp", pv, f)
        for nm, a_ in (("c", np.column_stack([col, kind])), ("r", v)):
            ob.data.attributes.new(nm, "FLOAT_COLOR" if nm == "c" else "FLOAT_VECTOR", "POINT").data.foreach_set("color" if nm == "c" else "vector", a_.astype(np.float32).ravel())
        K.bake(ob, ("SUBSURF", dict(levels=1)))
        n2 = len(ob.data.vertices)
        p2, _ = K.arrays(ob)
        c2, r2 = np.empty(n2 * 4, np.float32), np.empty(n2 * 3, np.float32)
        ob.data.attributes["c"].data.foreach_get("color", c2)
        ob.data.attributes["r"].data.foreach_get("vector", r2)
        li = np.empty(len(ob.data.loops), np.int32)
        ob.data.loops.foreach_get("vertex_index", li)
        f = li.reshape(-1, 4) if len(li) == 4 * len(ob.data.polygons) else np.array([[*p.vertices, p.vertices[-1]][:4] for p in ob.data.polygons])
        att = [p2, c2.reshape(-1, 4), r2.reshape(-1, 3)]
        bpy.data.objects.remove(ob)
        del joined
    b, cols, rests = K.Bag(), [att[1]], [att[2]]
    b.add(att[0], f)

    def extra(c, k):
        n = b.n - sum(len(q) for q in cols)
        cols.append(np.tile([*c, k], (n, 1)))
        rests.append(np.zeros((n, 3)))
    at = lambda bone, off=(0, 0, 0): M[BI[bone]] @ (hd[BI[bone]] + np.asarray(off, float) * h) + T[BI[bone]]  # noqa: E731
    if suit in ("neela", "navy", "teal", "plum"):  # a hook-knife in its sheath on the right thigh, a pouch at the back
        Mt = M[BI["upperleg02.R"]]
        p = at("upperleg02.R", (-0.050, -0.004, 0.02))
        ax = Mt @ np.array([0.05, 0, -1.0])
        K.tube(b, [p, p + ax * 0.06, p + ax * 0.13, p + ax * 0.17], [0.018, 0.021, 0.017, 0.005], up=Mt @ [0, 1.0, 0], flat=0.45, n=8)
        extra((0.10, 0.055, 0.025), 0.5)
        K.tube(b, [p - ax * 0.07, p - ax * 0.03, p], [0.012, 0.010, 0.013], up=Mt @ [0, 1.0, 0], flat=0.7, n=8)
        extra((0.34, 0.27, 0.17), 0.5)
        Ms = M[BI["spine05"]]
        s = np.array([[math.cos(a) * math.sin(q), math.sin(a) * math.sin(q), math.cos(q)] for q in np.linspace(0, math.pi, 7) for a in np.linspace(0, 2 * math.pi, 11)]).reshape(7, 11, 3)
        b.grid(at("spine05", (0.055, 0.075, 0.02)) + (np.sign(s) * np.abs(s) ** 0.7 * [0.055, 0.030, 0.045]) @ Ms.T)
        extra((0.20, 0.13, 0.06), 0.5)
    if fins:
        for s in "LR":
            Mf = M[BI[f"foot.{s}"]]
            heel, toe = hd[BI[f"foot.{s}"]], tl[BI[f"foot.{s}"]]
            d = K.unit(np.array([toe[0] - heel[0], toe[1] - heel[1], 0]))
            sd = np.array([-d[1], d[0], 0])
            q0 = np.array([toe[0], toe[1], 0.018 * h]) + T[BI[f"foot.{s}"]] * 0
            g = []
            for t in np.linspace(0, 1, 9):
                w = 0.045 + 0.062 * t ** 0.8
                row = []
                for u in np.linspace(-1, 1, 11):
                    rib = 0.006 * (abs(abs(u) - 0.95) < 0.12) + 0.003 * math.cos(u * 12)
                    row.append(q0 + d * (0.34 * t - 0.03 - 0.035 * u * u * t) + sd * w * u + np.array([0, 0, rib - 0.05 * t * t]))
                g.append(row)
            g = np.array(g)
            b.grid(np.concatenate([g, g[::-1] - [0, 0, 0.006]]) @ Mf.T + T[BI[f"foot.{s}"]])
            extra(SUITS[suit][2] if suit else (0.1, 0.1, 0.1), 0.5)
    if coat:  # a short sealed deck coat, open at the front
        cz = (z > 0.44) & (P["head"] < 0.2) & (P["neck"] < 0.55) & (P["hands"] < 0.1)
        fs = QUADS[cz[QUADS].all(1)]
        front = (np.abs(v[:, 0]) < 0.022 * h) & (nrm[:, 1] < -0.4) & (P["arm"] < 0.1)
        fs = fs[~front[fs].any(1)]
        cv, cf = K.compact(np.arange(len(v)), fs)
        w = v[cv] + nrm[cv] * (0.020 + 0.006 * K.vnoise(v[cv] * [15, 15, 6], 9))[:, None]
        w[:, :2] *= (1 + 0.22 * K.smoothstep(0.60, 0.44, z[cv]) * (P["arm"][cv] < 0.1))[:, None]
        wp = np.einsum("nk,nkij,nj->ni", WV[cv], M[WI[cv]], w) + np.einsum("nk,nki->ni", WV[cv], T[WI[cv]])
        b.add(wp, cf)
        cols.append(np.tile([*coat, 1.0], (len(wp), 1)))
        rests.append(v[cv] * 0.8 + 3)
    n_body = b.n
    # curls: tapering corkscrews from the scalp, trailing with `flow`
    if curls:
        root = np.nonzero(scalp & (rel < 0.93))[0]
        Mh, Th = M[BI["head"]], T[BI["head"]]
        cen = Mh @ np.array([0, (v[headv, 1].max() + v[headv, 1].min()) / 2 + 0.01 * h, ez + 0.02 * h]) + Th
        fl = K.unit(flow)
        face = K.unit(Mh @ np.array([0, -1.0, 0]))
        side = Mh @ np.array([1.0, 0, 0])
        for i in rng.choice(root, curls, replace=curls > len(root)):
            p, nn = pv[i], K.unit(pv[i] - cen)
            ln = curl_len * h / 1.7 * rng.uniform(0.65, 1.2)
            m_ = 14
            t = np.linspace(0, 1, m_)
            path = [p - nn * 0.004]
            dd = nn
            for k in range(1, m_):
                dd = K.unit(dd * 0.72 + fl * 0.34 + rng.normal(0, 0.10, 3))
                q = path[-1] + dd * ln / (m_ - 1) * 1.25
                fr = np.dot(q - cen, face)  # curls frame the face, they don't fall over it
                if fr > 0.030 * h / 1.7:
                    q = q - face * (fr - 0.030 * h / 1.7) * 0.55 + side * np.sign(np.dot(q - cen, side) or 1) * 0.0035
                r = np.linalg.norm(q - cen)
                rmin = 0.088 * h / 1.7
                if r < rmin:
                    q = cen + (q - cen) / r * rmin
                path.append(q)
            path = np.array(path)
            tg = K.unit(path[-1] - path[0])
            e1 = K.unit(np.cross(tg, (0.3, 0.8, 0.5)))
            e2 = np.cross(tg, e1)
            ph, turns, amp = rng.uniform(0, 6.28), rng.uniform(1.6, 2.8), 0.0085 * h / 1.7
            path = path + (np.cos(ph + t * turns * 6.28)[:, None] * e1 + np.sin(ph + t * turns * 6.28)[:, None] * e2) * (amp * np.minimum(1, t * 3))[:, None]
            K.tube(b, path, (0.0068 * (1 - 0.75 * t ** 2)) * h / 1.7 * rng.uniform(0.8, 1.3), up=nn, flat=0.7, n=5)
    mat = material()
    ob = K.mesh_object(name, np.concatenate(b.v), np.concatenate(b.f), mat)
    ob.data.materials.append(bpy.data.materials["JAL_Hair"])
    c = np.concatenate(cols)
    c = np.concatenate([c, np.tile([0.013, 0.010, 0.009, 0.26], (b.n - len(c), 1))]).astype(np.float32)
    r = np.concatenate(rests)
    r = np.concatenate([r, np.zeros((b.n - len(r), 3))]).astype(np.float32)
    ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
    ob.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", r.ravel())
    mi = np.empty(len(ob.data.loops), np.int32)
    ob.data.loops.foreach_get("vertex_index", mi)
    st = np.empty(len(ob.data.polygons), np.int32)
    ob.data.polygons.foreach_get("loop_start", st)
    hairy = (mi[st] >= n_body) | (np.abs(c[mi[st], 3] - 0.26) < 0.01)
    ob.data.polygons.foreach_set("material_index", hairy.astype(np.int32))
    ob["hands"] = [float(q) for q in np.concatenate([at("finger3-1.L"), at("finger3-1.R")])]
    return ob


X, Y_, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SWIM = [  # bodies streaming forward: arms back along the thighs in a dolphin kick, one arm reaching, both arms ahead
    {("upperarm01", "L"): (Y_, 40), ("upperarm01", "R"): (Y_, -40), ("lowerarm01", "L"): (X, -14), ("lowerarm01", "R"): (X, -12), ("upperleg01", "L"): (X, -10), ("upperleg01", "R"): (X, 9),
     ("lowerleg01", "L"): (X, 26), ("lowerleg01", "R"): (X, 10), ("foot", "L"): (X, 62), ("foot", "R"): (X, 58), "head": (X, -34), "trunk": (X, -8), "grip": 8},
    {("upperarm01", "L"): (X, -150), ("upperarm01", "R"): (Y_, -38), ("lowerarm01", "L"): (X, -12), ("lowerarm01", "R"): (X, -24), ("upperleg01", "L"): (X, 12), ("upperleg01", "R"): (X, -20),
     ("lowerleg01", "L"): (X, 12), ("lowerleg01", "R"): (X, 40), ("foot", "L"): (X, 60), ("foot", "R"): (X, 56), "head": (X, -30), "trunk": (X, -10), "grip": 6},
    {("upperarm01", "L"): (X, -120), ("upperarm01", "R"): (X, -152), ("lowerarm01", "L"): (X, -20), ("lowerarm01", "R"): (X, -10), ("upperleg01", "L"): (X, -26), ("upperleg01", "R"): (X, 6),
     ("lowerleg01", "L"): (X, 46), ("lowerleg01", "R"): (X, 18), ("foot", "L"): (X, 55), ("foot", "R"): (X, 60), "head": (X, -30), "trunk": (X, -6), "grip": 6}]
SIT_NEELA = {("upperleg01", "L"): (X, -84), ("upperleg01", "R"): (X, -80), ("lowerleg01", "L"): (X, 74), ("lowerleg01", "R"): (X, 62), ("foot", "L"): (X, 24), ("foot", "R"): (X, 30),
             ("upperarm01", "L"): (Y_, 36), ("upperarm01", "R"): (Y_, -30), ("lowerarm01", "L"): (X, -48), ("lowerarm01", "R"): (X, -62), "trunk": (X, 12), "head": (Z, 32)}
SIT_VARUN = {("upperleg01", "L"): (X, -80), ("upperleg01", "R"): (X, -88), ("lowerleg01", "L"): (X, 44), ("lowerleg01", "R"): (X, 78), ("foot", "L"): (X, 20), ("foot", "R"): (X, 34),
             ("upperarm01", "L"): (X, -62), ("upperarm01", "R"): (Y_, -34), ("lowerarm01", "L"): (X, -70), ("lowerarm01", "R"): (X, -30), "trunk": (X, 6), "head": (Z, -34)}

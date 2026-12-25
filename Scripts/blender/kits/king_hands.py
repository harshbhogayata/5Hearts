"""The bigger kings (jaladhi_big.py): the same carved bodies, three times the size, and the middle king's two hands as real hands.

The Palm lies open on the water; the market is a cupped hand with its floor and terraces set into the hollow. Both are the king's own
anatomy: pads, knuckles, creases, nails, a wrist with carved bracelets.
"""
import math

import bpy
import numpy as np

import jaladhi_big as B
import jaladhi_constants as J
import king_kit as K


def ease(x, a, b):
    return K.smoothstep(a, b, x)


def crease(v, hw, world, k, side_n, amp):
    """Cut the folds: across the inside of every finger joint, wrinkles across the back of the middle ones, and the lines of the palm."""
    out = np.zeros(len(v))
    for fi in range(1, 6):
        ch = [K.BI[f"finger{fi}-{j}.L"] for j in (1, 2, 3)]
        for j, bi in enumerate(ch):
            p, q = hw[0][bi], hw[1][bi]
            ax = K.unit(q - p)
            d = v - p
            s = d @ ax
            r = np.linalg.norm(d - s[:, None] * ax, axis=1)
            near = r < 3.6 * k * (1.15 if fi == 1 else 1.0)
            inside = d @ side_n > 0
            for o in (0.0, 0.42 * k) if j else (0.0,):
                w = 0.16 * k
                out -= near * inside * amp * np.exp(-((s - o) / w) ** 2)
            if j:
                for o in (-0.35, 0.15):
                    out -= near * ~inside * 0.16 * amp * np.exp(-((s - o * k) / (0.10 * k)) ** 2)
    del world
    return out


def great_hand(name, k, curls, spreads, W, aim, up, mat, coll, amp, seed):
    v, f, hd = K.pose_hand(1.0, curls, spreads)
    _, hd0, tl0 = K.hand_rest()
    v, f = K.compact(v, f)
    v = even(v, f, 10)
    v, f = K.subdiv(v, f, 3)
    # posed joint ends, for the creases
    hd_w = K.to_world(posed_joints(curls, spreads)[0] * k, W, aim, up)
    tl_w = K.to_world(posed_joints(curls, spreads)[1] * k, W, aim, up)
    vw = K.to_world(v * k, W, aim, up)
    ob = K.mesh_object(name, vw, f, mat, coll)
    _, n = K.arrays(ob)
    u = K.unit(np.asarray(up, float))
    d = crease(vw, (hd_w, tl_w), None, k, u, amp)
    d += 0.10 * k * K.fbm(vw / (2.4 * k), 3, seed)
    vw = vw + n * d[:, None]
    ob.data.vertices.foreach_set("co", vw.astype(np.float32).ravel())
    ob.data.update()
    del hd, hd0, tl0
    return ob


def even(v, f, n):
    """Ease the kinks a bent joint leaves: shrink a little, swell back, so the hand keeps its size (after Taubin)."""
    e = np.unique(np.sort(np.concatenate([np.stack([f[:, i], f[:, (i + 1) % f.shape[1]]], 1) for i in range(f.shape[1])]), 1), axis=0)
    cnt = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(n):
        for lam in (0.55, -0.57):
            s = np.zeros_like(v)
            np.add.at(s, e[:, 0], v[e[:, 1]])
            np.add.at(s, e[:, 1], v[e[:, 0]])
            v = v + lam * (s / np.maximum(cnt, 1) - v)
    return v


def posed_joints(curls, spreads):
    """Where each finger bone starts and ends after posing, in hand space: the same turns pose_hand makes."""
    v, hd, tl = K.hand_rest()
    H_, T_ = hd.copy(), tl.copy()
    for fi in range(1, 6):
        M, T = np.eye(3), np.zeros(3)
        for j, bi in enumerate(K.finger_chain("L", fi)):
            p0 = hd[bi]
            p1 = M @ p0 + T
            d = K.unit(M @ (tl[bi] - hd[bi]))
            n = np.array([0, 0, 1.0])
            hinge = K.unit(np.cross(d, n)) if fi > 1 else K.unit(np.cross(d, (0.25, -0.75, 0.6)))
            R = K.rot(hinge, curls[fi][j])
            if j == 0:
                R = K.rot(n, spreads[fi]) @ R
            M = R @ M
            T = p1 - M @ p0
            H_[bi], T_[bi] = p1, M @ tl[bi] + T
    return H_, T_


def bracelets(name, W, ax, r, mat, coll, n=3, h=6.0):
    """Carved rings round the wrist: rolling waves between raised rims."""
    ax = K.unit(ax)
    e1 = K.unit(np.cross(ax, (0.3, 1, 0.2)))
    e2 = np.cross(ax, e1)
    a = np.linspace(0, 2 * math.pi, 129)
    d = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2
    b = K.Bag()
    for i in range(n):
        rr = r * (1 + 0.05 * i)
        path = np.asarray(W) + d * rr + ax * (i * h * 1.35)
        K.band(b, path, np.repeat([ax], 129, 0), d, h, 16, 1.0, nv=30, thick=3.0, per=24, prof=lambda t: 0.9 * np.sin(np.pi * t))
    return b.build(name, mat, coll)


def sleeve(name, W, aim, E, r, mat, coll):
    """The forearm behind a hand: it leaves the wrist, bends and goes down into the sea, ringed with overlapping carved plates."""
    a = K.unit(np.asarray(aim, float))
    P0, P1, P2 = W + a * 4, W - a * 62 + [0, 0, 4], np.asarray(E, float)
    t = np.linspace(0, 1, 90)[:, None]
    pts = (1 - t) ** 2 * P0 + 2 * t * (1 - t) * P1 + t ** 2 * P2
    b = K.Bag()
    K.tube(b, pts, np.linspace(r, r * 1.35, 90), up=(0.1, 0.2, 1), flat=0.86, n=72)
    d = np.gradient(pts, axis=0)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    th = np.linspace(0, 2 * math.pi, 129)
    x = 1.0
    i = 0
    while x < s[-1] - 12 and i < 16:
        c = np.array([np.interp(x, s, pts[:, q]) for q in range(3)])
        ax = K.unit([np.interp(x, s, d[:, q]) for q in range(3)])
        e1 = K.unit(np.cross(ax, (0.1, 0.2, 1)))
        e2 = np.cross(e1, ax)
        o = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2 * 0.88
        rr = r * (1 + 0.35 * x / s[-1])
        K.band(b, c + o * (rr + (2.4 if i else 3.6)), np.repeat([ax], 129, 0) - o * 0.10, o, 11.0 if i else 7.5, 18, 1.0, nv=30, thick=3.4, per=26, prof=lambda q: 1.3 * np.sin(np.pi * q) ** 0.6)
        x += 9.6 if i else 7.0
        i += 1
    return K.wear(b.build(name, mat, coll), 0.35, 8, 4, chips=0.4)


def palm(mat, coll):
    k = 2.12 * B.HANDS
    W = np.array(B.KING_ARMS["king2_middle"]["right"][2], float)
    c = {1: (4, 10, 10), 2: (5, 9, 8), 3: (7, 9, 8), 4: (8, 10, 9), 5: (6, 12, 10)}
    ob = great_hand("king2_palm", k, c, {1: 4, 2: -5, 3: -1, 4: 4, 5: 10}, W, (0, -1, 0.0), (0, 0, 1), mat, coll, 0.55, 3)
    v, n = K.arrays(ob)
    v = v.astype(float)
    cx, cy = B.PALM_CENTER
    # the hollow of the hand is the quay: brought level, the pads round it left standing
    q = np.sqrt(((v[:, 0] - cx - 1) / 27.0) ** 2 + ((v[:, 1] - cy - 14) / 38.0) ** 2)
    hollow = v[(q < 0.5) & (n[:, 2] > 0.5), 2]
    v[:, 2] += B.PALM_TOP_Z + 0.6 - np.median(hollow)
    t = ease(q, 1.25, 0.75) * (n[:, 2] > 0.2)
    v[:, 2] = v[:, 2] * (1 - t) + t * (B.PALM_TOP_Z + 0.12 * (v[:, 2] - B.PALM_TOP_Z))
    ob.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    ob.data.update()
    return K.wear(ob, 0.35, 9, 3, chips=0.35)


def market(mat, coll):
    k = 2.2 * B.HANDS
    W = np.array(B.MARKET_WRIST, float) + [0, 0, -12]
    c = {1: (16, 14, 14), 2: (26, 34, 26), 3: (28, 34, 26), 4: (30, 34, 26), 5: (32, 32, 24)}
    ob = great_hand("king2_market", k, c, {1: 20, 2: -9, 3: -3, 4: 4, 5: 12}, W, (*B.MARKET_AIM, 0.02), (0, 0, 1), mat, coll, 0.45, 5)
    ob = K.wear(ob, 0.45, 9, 5, chips=0.4)
    # the floor, and terraces climbing to the rim, cut stone
    mx, my = B.MARKET_CENTER
    F = B.MARKET_FLOOR_Z
    a = np.linspace(0, 2 * math.pi, 181)
    prof = [(0.4, F), (10, F)] + [(10 + 2.5 * i + e, F + 1.2 * (i + h)) for i in range(4) for e, h in ((0.0, 1), (2.4, 1))] + [(20.2, F - 6)]
    b = K.Bag()
    b.grid(np.array([[(mx + r * math.cos(q) * (1 + 0.03 * math.sin(3 * q)), my + r * math.sin(q) * 0.96, z) for q in a] for r, z in prof]))
    t = b.build("king2_terraces", mat, coll)
    return ob, K.wear(t, 0.10, 5, 8)


def build(coll, mat, kings=("king1_east", "king2_middle", "king3_west"), levels=3):
    """The three kings at their new size, in world space. Returns their stone, and where the crown towns stand."""
    keep = J.KINGS, J.KING_ARMS
    # the middle king looks toward the market and the sunrise; hair swept behind the ears, so jaw, ear and neck show
    K.HEADS = dict(K.HEADS, king2_middle=(8, 24, 2), king1_east=(15, 10, 4))
    K.HAIR, K.MOUSTACHE, K.EARRINGS = (24.0, 156.0), ("king1_east", "king2_middle"), ("king1_east", "king2_middle", "king3_west")
    J.KINGS = {k: (x / B.BODY, y / B.BODY) for k, (x, y) in B.KINGS.items()}
    J.KING_ARMS = {k: {s: [B.model(p) for p in ch] for s, ch in a.items()} for k, a in B.KING_ARMS.items()}
    hands = K.palm_hand, K.market_hand
    try:
        K.palm_hand = K.market_hand = lambda *a: None
        order = dict(J.KINGS)
        J.KINGS = {k: v for k, v in order.items() if k in kings}
        obs, info = K.build(coll, mat, levels)
        obs = [o for o in obs if o]
    finally:
        (K.palm_hand, K.market_hand), (J.KINGS, J.KING_ARMS) = hands, keep
    for o in obs:
        v, _ = K.arrays(o)
        o.data.vertices.foreach_set("co", (v * B.BODY + np.array([0, 0, B.DROP], np.float32)).ravel())
        o.data.update()
    W = lambda p: np.asarray(p, float) * B.BODY + [0, 0, B.DROP]  # noqa: E731
    for i in info.values():
        i["crown_c"], i["crown_r"], i["c"] = W(i["crown_c"]), tuple(B.BODY * r for r in i["crown_r"]), np.array([*(B.BODY * i["c"][:2]), 0.0])
        for a in i["arms"].values():
            a["S"], a["E"], a["W"] = W(a["S"]), W(a["E"]), W(a["W"])
    if "king2_middle" in kings:
        p = palm(mat, coll)
        m, t = market(mat, coll)
        A = info["king2_middle"]["arms"]
        br = [sleeve("king2_sleeve_palm", A["R"]["W"] + np.array([0, 0, -6]), (0, -1, 0), A["R"]["E"], 24, mat, coll),
              sleeve("king2_sleeve_market", A["L"]["W"] + np.array([0, 0, -12]), (*B.MARKET_AIM, 0.02), A["L"]["E"], 24, mat, coll)]
        obs += [p, m, t] + br
    return obs, info

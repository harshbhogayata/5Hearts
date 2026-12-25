"""The skiff nearest the lens in the water shot: lapped planks, chipped red paint, a watching eye, a paper fish for the festival."""
import math

import bpy
import numpy as np

import jaladhi_look as L
import jaladhi_street as S
import king_kit as K

LEN, STRAKES = 5.4, 7
RED, CREAM, WOOD = (0.235, 0.040, 0.022), (0.62, 0.52, 0.34), (0.23, 0.15, 0.085)


def hull(t, q, out=0.0, side=1):
    """A point on the planking: t from stern to bow, q from keel to rail."""
    t, q = np.asarray(t, float), np.asarray(q, float)
    f = np.clip((t - 0.42) / 0.58, 0, 1)
    b = 0.90 * (1 - f ** 2.7) * (0.70 + 0.30 * np.minimum(1, t / 0.38)) + 0.012
    zs = 0.46 + 0.50 * f ** 2.0 + 0.12 * np.clip((0.3 - t) / 0.3, 0, 1) ** 2
    zk = -0.34 + 0.44 * np.clip((t - 0.70) / 0.30, 0, 1) ** 2.0 + 0.10 * np.clip((0.2 - t) / 0.2, 0, 1)
    x = LEN * (t - 0.5) + 0.62 * np.clip((t - 0.74) / 0.26, 0, 1) ** 1.6 * q
    return np.stack(np.broadcast_arrays(x, side * (b * q ** 0.52 + out), zk + (zs - zk) * q ** 1.30), -1)


def paint():
    m = bpy.data.materials.new("JAL_BoatPaint")
    m.use_nodes = True
    t = m.node_tree
    n = L.N(t)
    b = t.nodes["Principled BSDF"]
    co = n("ShaderNodeTexCoord").outputs["Object"]
    wz = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeNewGeometry").outputs["Position"]}).outputs["Z"]
    vc = n("ShaderNodeVertexColor", layer_name="Col")
    painted = vc.outputs["Alpha"]
    grain = n.noise(n("ShaderNodeVectorMath", {0: co, 1: (1.6, 14, 22)}, operation="MULTIPLY").outputs[0], 2.0, 7, 0.65)
    wood = n.mix(grain, (0.085, 0.052, 0.030), (0.31, 0.22, 0.135))
    chip = n.ramp(n.math("ADD", n.math("MULTIPLY", n.noise(co, 5.5, 9, 0.72), 0.75), n.math("MULTIPLY", grain, 0.25)), (0.492, 0.0), (0.515, 1.0))
    old = n.mix(n.noise(co, 1.3, 5), (0.7, 0.7, 0.7), (1.25, 1.2, 1.15))
    c = n.mix(1.0, vc.outputs["Color"], old, "MULTIPLY")
    c = n.mix(n.math("SUBTRACT", 1.0, n.math("MULTIPLY", painted, n.math("SUBTRACT", 1.0, chip))), c, n.mix(0.55, wood, vc.outputs["Color"]))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(n("ShaderNodeVectorMath", {0: co, 1: (5, 5, 0.6)}, operation="MULTIPLY").outputs[0], 1.8, 5), (0.5, 0.0), (0.68, 0.7)), 0.8), c, (0.045, 0.032, 0.024))
    salt = n.math("MULTIPLY", n.ramp(n.math("DIVIDE", wz, 0.5), (0.10, 0.0), (0.24, 0.8), (0.42, 0.0)), n.ramp(n.noise(co, 9, 7, 0.7), (0.48, 0.0), (0.6, 0.8)))
    c = n.mix(salt, c, (0.52, 0.49, 0.43))
    wet = n.ramp(n.math("ADD", wz, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(co, 2.2, 4), 0.5), 0.16)), (0.0, 1.0), (0.13, 0.0))
    c = n.mix(n.math("MULTIPLY", wet, 0.55), c, (0.02, 0.016, 0.012))
    weed = n.math("MULTIPLY", n.math("LESS_THAN", wz, -0.03), n.ramp(n.noise(co, 3.6, 8, 0.7), (0.36, 0.2), (0.6, 0.95)))
    c = n.mix(weed, c, n.mix(n.noise(co, 12, 4), (0.055, 0.075, 0.012), (0.26, 0.25, 0.07)))
    t.links.new(c, b.inputs["Base Color"])
    t.links.new(n.math("SUBTRACT", 0.62, n.math("MULTIPLY", wet, 0.42)), b.inputs["Roughness"])
    h = n.math("ADD", n.math("MULTIPLY", grain, 0.5), n.math("ADD", n.math("MULTIPLY", chip, -0.5), n.math("MULTIPLY", weed, n.noise(co, 26, 5, 0.7))))
    t.links.new(n("ShaderNodeBump", {"Height": h, "Strength": 0.6, "Distance": 0.008}).outputs[0], b.inputs["Normal"])
    return m


def build(coll=None):
    """Bow toward +X, floating at z = 0."""
    k = S.Kit()
    tt = np.linspace(0, 1, 70)
    for side in (-1, 1):
        for i in range(STRAKES):
            q = np.linspace(i / STRAKES, min(1, (i + 1.08) / STRAKES), 5)
            g = np.array([hull(tt, np.maximum(qq, 1e-3), 0.026 * (1 - v) + 0.004, side) for qq, v in zip(q, np.linspace(0, 1, 5))])
            k.sheet(g if side < 0 else g[:, ::-1], CREAM if i == STRAKES - 1 else RED, 1.0, thick=0.022, vary=0.12)
        k.pipe(hull(tt, 1.0, 0.022, side) + [0, 0, 0.012], 0.034, WOOD, 0.0, 8, flat=0.8)
        k.pipe(hull(np.linspace(0.02, 0.97, 60), 1 - 1 / STRAKES, 0.036, side), 0.016, WOOD, 0.0, 6)
        for t in np.linspace(0.06, 0.92, 15):  # ribs
            k.pipe(hull(np.full(9, t), np.linspace(0.02, 0.98, 9), -0.045, side), 0.021, WOOD, 0.0, 6)
        S.eye(k, lambda x, z, o, side=side: hull(np.clip(0.845 - 0.074 * x, 0.6, 0.985), np.clip(0.70 + 0.55 * z, 0.1, 0.98), 0.052 + o * 0.35, side), 1.0, 0.24)
    c = hull(tt, 0.001)
    c[:, 1] = 0
    k.pipe(c - [0, 0, 0.03], 0.045, WOOD, 0.0, 8)
    k.pipe(np.array([hull(1.0, q) * [1, 0, 1] for q in np.linspace(0.0, 1.0, 14)] + [hull(1.0, 1.0) * [1, 0, 1] + [0.06, 0, 0.16]]) + [0.02, 0, 0], 0.055, WOOD, 0.0, 8, up=(0, 1, 0))
    q = np.linspace(0.02, 1, 7)
    k.sheet(np.array([[hull(0.0, v, 0, s) * [1, abs(s), 1] * [1, 1, 1] for s in (-1, 1)] for v in q]), RED, 1.0, thick=0.04)
    for t, w in ((0.16, 0.30), (0.42, 0.24), (0.66, 0.24)):  # thwarts
        a, b = hull(t, 0.74, -0.03, -1), hull(t, 0.74, -0.03, 1)
        k.block((a + b) / 2, (w, b[1] - a[1], 0.035), WOOD, 0.0, bev=0.008)
    for y in np.linspace(-0.42, 0.42, 8):
        k.block((-0.25, y, -0.12), (3.6, 0.095, 0.022), tuple(np.array(WOOD) * (0.8 + 0.5 * abs(y))), 0.0, bev=0.005)
    rope = (0.44, 0.35, 0.21)
    a = np.linspace(0, 2 * math.pi * 5.5, 150)
    r = 0.13 + 0.010 * a / 2
    k.pipe(np.stack([1.62 + r * np.cos(a), r * np.sin(a), 0.62 + 0.012 * np.sin(a * 0.5) + 0.004 * a], -1), 0.017, rope, 0.0, 6)
    for i in range(3):  # turns of line over the rail
        t = 0.60 + 0.012 * i
        k.pipe([hull(t, 0.80, -0.05, -1), hull(t, 1.0, -0.03, -1) + [0, 0, 0.05], hull(t, 1.0, 0.05, -1) + [0, 0, 0.03], hull(t, 0.80, 0.07, -1), hull(t, 0.52, 0.06, -1)], 0.016, rope, 0.0, 6, up=(1, 0, 0))
    for y, x0 in ((-0.30, -1.9), (0.26, -1.7)):  # oars, shipped
        k.pipe([(x0, y, 0.30), (x0 + 3.1, y * 0.8, 0.46)], 0.022, (0.36, 0.26, 0.16), 0.0, 8)
        k.block((x0 - 0.30, y * 1.03, 0.285), (0.62, 0.15, 0.025), (0.14, 0.24, 0.30), 1.0, bev=0.01)
    # the lantern pole at the bow, its arm and stay
    p = np.array([1.72, 0.0, 0.10])
    top = p + [0.05, 0, 2.05]
    k.pipe([p, top], 0.030, WOOD, 0.0, 8)
    k.pipe([top + [-0.10, 0, -0.08], top + [0.80, 0, 0.04]], 0.022, WOOD, 0.0, 8)
    k.pipe([top + [0.05, 0, -0.42], top + [0.40, 0, -0.02]], 0.015, WOOD, 0.0, 6)
    k.pipe([top + [0.70, 0, 0.0], top + [0.70, 0, -0.22]], 0.006, rope, 0.0, 5, up=(1, 0, 0))
    o = k.ob("hero_boat", paint(), coll)
    f = S.Kit()  # a folded paper fish with a light in it
    c0 = top + [0.70, 0, -0.44]
    x = np.linspace(0, 1, 27)
    r = 0.155 * np.sin(np.pi * np.clip(x * 0.86 + 0.08, 0, 1)) ** 0.75
    a = np.linspace(0, 2 * math.pi, 33)
    f.sheet(np.array([[c0 + [0.34 - 0.62 * xx, 0.72 * rr * math.cos(b), rr * math.sin(b) * (1 + 0.05 * (i % 2)) * 1.12] for b in a] for i, (xx, rr) in enumerate(zip(x, r))]), (0.9, 0.5, 0.2))
    for s in (1, -1):
        f.sheet(np.array([[c0 + [-0.27, 0, 0], c0 + [-0.27, 0, 0.01 * s]], [c0 + [-0.47, 0.02, 0.17 * s], c0 + [-0.40, 0, 0.03 * s]]]), (0.9, 0.35, 0.12))
    m = S.glow("JAL_PaperFish", (1.0, 0.38, 0.09), 1.0)
    f2 = f.ob("hero_lantern", m, coll)
    # lit from inside: brightest where the flame sits, cane ribs dark against it, the paper's edge deep orange
    import jaladhi_look as L
    t = m.node_tree
    n = L.N(t)
    ob = n("ShaderNodeTexCoord").outputs["Object"]
    q = n("ShaderNodeSeparateXYZ", {0: ob}).outputs
    ux = n.math("SUBTRACT", c0[0] + 0.34, q["X"])
    rib = n.ramp(n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", ux, math.pi / 0.0775))), (0.0, 0.18), (0.22, 1.0))
    flame = n("ShaderNodeVectorMath", {0: ob, 1: tuple(c0 + [0.02, 0, -0.05])}, operation="DISTANCE").outputs["Value"]
    hot = n.ramp(n.math("DIVIDE", flame, 0.36), (0.25, 1.0), (1.0, 0.0))
    paper = n.math("ADD", 0.80, n.math("MULTIPLY", n.noise(ob, 24.0, 5), 0.4))
    col = n.mix(hot, (0.62, 0.085, 0.012), (1.0, 0.50, 0.15))
    for e in [x for x in t.nodes if x.type in ("BSDF_PRINCIPLED", "EMISSION")]:
        k = "Emission Color" if e.type == "BSDF_PRINCIPLED" else "Color"
        s_ = "Emission Strength" if e.type == "BSDF_PRINCIPLED" else "Strength"
        t.links.new(col, e.inputs[k])
        t.links.new(n.math("MULTIPLY", n.math("MULTIPLY", rib, paper), n.math("ADD", 0.45, n.math("MULTIPLY", hot, 1.6))), e.inputs[s_])
    f2.data.polygons.foreach_set("use_smooth", np.zeros(len(f2.data.polygons), bool))
    li = bpy.data.lights.new("hero_lantern", "POINT")
    li.energy, li.color, li.shadow_soft_size = 22, (1.0, 0.55, 0.22), 0.12
    lo = bpy.data.objects.new("hero_lantern_light", li)
    lo.location = c0 - np.array([0, 0, 0.25])
    (coll or bpy.context.scene.collection).objects.link(lo)
    return [o, f2, lo]

"""Jaladhi's look: wet carved stone, the clear turquoise sea with the drowned city showing through it, and a golden morning sky.

Water here is cheap and clean enough for a CPU: the surface only reflects and bends light, and everything under it fades to the
sea's own blue-green with depth (the "depth" group), so nothing needs a slow volume. In Unreal the same three jobs go to its
water, fog and material systems; the colours and distances below are the ones to copy.
"""
import math

import bpy

SEA_NEAR = (0.004, 0.125, 0.125)   # the colour water adds in the shallows (linear)
SEA_DEEP = (0.0012, 0.034, 0.052)   # and in the deep
CLEAR = 14.0                       # metres of water that hide about two thirds of what is behind them


class N:
    """A small helper to wire shader nodes."""

    def __init__(self, tree):
        self.t = tree

    def __call__(self, kind, _in=None, **kw):
        n = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        for k, v in (_in or {}).items():
            s = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v
        return n

    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.t.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def ramp(self, x, *stops):
        """Map x through (position, value) stops, smoothly. Values are floats or colours."""
        n = self.t.nodes.new("ShaderNodeValToRGB")
        n.color_ramp.interpolation = "EASE"
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for el, (p, v) in zip(e, stops):
            el.position = p
            el.color = (v, v, v, 1) if isinstance(v, (int, float)) else (*v, 1)
        self.t.links.new(x, n.inputs[0])
        return n.outputs[0]

    def mix(self, f, a, b, blend="MIX"):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type, n.blend_type, n.clamp_factor = "RGBA", blend, True
        for s, v in ((n.inputs["Factor"], f), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            elif isinstance(v, (int, float)):
                s.default_value = v
            else:
                s.default_value = (*v, 1) if len(v) == 3 else v
        return n.outputs[2]

    def noise(self, vec, scale, detail=5, rough=0.55, dist=0.0):
        return self("ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}).outputs["Fac"]


def depth_group():
    """Shader in, shader out: under water it fades to sea colour along the light's path down and back to the eye."""
    g = bpy.data.node_groups.get("FH_Depth")
    if g:
        return g
    g = bpy.data.node_groups.new("FH_Depth", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n = N(g)
    gi, go = n("NodeGroupInput"), n("NodeGroupOutput")
    geo = n("ShaderNodeNewGeometry")
    sep = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]})
    inc = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Incoming"]})
    d = n.math("MAXIMUM", n.math("MULTIPLY", sep.outputs["Z"], -1.0), 0.0)
    cam = n("ShaderNodeCameraData")
    # looking through the surface: water path = depth / slope; from a camera under water: the view distance itself
    path = n.math("DIVIDE", d, n.math("MAXIMUM", n.math("ABSOLUTE", inc.outputs["Z"]), 0.45))
    under = n("ShaderNodeValue")
    under.name = under.label = "camera_under"
    under.outputs[0].default_value = 0.0
    path = n("ShaderNodeMix", {"Factor": under.outputs[0], 2: path, 3: n.math("MULTIPLY", cam.outputs["View Distance"], 0.42)}).outputs[0]
    f = n.math("SUBTRACT", 1.0, n.math("EXPONENT", n.math("DIVIDE", path, -CLEAR)))
    f = n.math("MULTIPLY", f, n.math("GREATER_THAN", d, 0.001))
    deep = n.math("SUBTRACT", 1.0, n.math("EXPONENT", n.math("DIVIDE", d, -38.0)))
    col = n.mix(under.outputs[0], n.mix(deep, SEA_NEAR, SEA_DEEP), under_colour(n, geo.outputs["Incoming"]))
    em = n("ShaderNodeEmission", {"Color": col, "Strength": 1.0})
    em.name = "sea_glow"
    mx = n("ShaderNodeMixShader", {0: f, 1: gi.outputs[0], 2: em.outputs[0]})
    g.links.new(haze(n, mx.outputs[0]), go.inputs[0])
    return g


def under_colour(n, incoming):
    """From below the surface: green gold toward the light, falling away to a dark teal beneath and behind."""
    d = n("ShaderNodeVectorMath", {0: incoming, 3: -1.0}, operation="SCALE").outputs[0]
    up = n("ShaderNodeSeparateXYZ", {0: d}).outputs["Z"]
    k = n.ramp(n.math("MULTIPLY_ADD", up, 0.62, 0.42), (0.0, 0.0), (0.45, 0.36), (0.85, 1.0))
    return n.ramp(k, (0.0, (0.002, 0.040, 0.050)), (0.4, (0.006, 0.135, 0.115)), (1.0, (0.060, 0.46, 0.27)))


def haze(n, shader):
    """Warm morning air: things pale with distance, more toward the sun and near the water. Tuned per shot by set_air()."""
    gv = lambda nm, v: _named(n, nm, v)  # noqa: E731
    geo = n("ShaderNodeNewGeometry")
    z = n.math("MAXIMUM", n("ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs["Z"], 0.0)
    dist = n("ShaderNodeCameraData").outputs["View Distance"]
    low = n.math("ADD", 0.35, n.math("MULTIPLY", 0.65, n.math("EXPONENT", n.math("DIVIDE", z, -45.0))))
    f = n.math("SUBTRACT", 1.0, n.math("EXPONENT", n.math("MULTIPLY", n.math("DIVIDE", dist, gv("air_length", 2600.0)), n.math("MULTIPLY", low, -1.0))))
    lp = n("ShaderNodeLightPath")
    f = n.math("MULTIPLY", f, lp.outputs["Is Camera Ray"])
    view = n("ShaderNodeVectorMath", {0: geo.outputs["Incoming"], 3: -1.0}, operation="SCALE").outputs[0]
    sx, sy, sz = (gv("sun_" + a, v) for a, v in zip("xyz", (0.8, -0.5, 0.27)))
    sdir = n("ShaderNodeCombineXYZ", {0: sx, 1: sy, 2: sz}).outputs[0]
    tw = n.math("POWER", n.math("MAXIMUM", n.math("MULTIPLY_ADD", n("ShaderNodeVectorMath", {0: view, 1: sdir}, operation="DOT_PRODUCT").outputs["Value"], 0.5, 0.5), 0.0), 4.0)
    em = n("ShaderNodeEmission", {"Color": n.mix(tw, (0.42, 0.55, 0.62), (1.15, 0.80, 0.50)), "Strength": gv("air_light", 0.85)})
    return n("ShaderNodeMixShader", {0: f, 1: shader, 2: em.outputs[0]}).outputs[0]


def _named(n, name, v):
    x = n("ShaderNodeValue")
    x.name = x.label = name
    x.outputs[0].default_value = v
    return x.outputs[0]


def set_air(length=2600.0, light=0.85, sun=None, under=False):
    """Per shot: how far the air is clear, how bright it is, where the sun is, and whether the camera is under water."""
    trees = [bpy.data.node_groups.get("FH_Depth")] + [m.node_tree for m in bpy.data.materials if m.node_tree and m.name.startswith("JAL_Sea")]
    for t in trees:
        if not t:
            continue
        for nd in t.nodes:
            if nd.name.startswith("air_length"):
                nd.outputs[0].default_value = length
            elif nd.name.startswith("air_light"):
                nd.outputs[0].default_value = light
            elif sun and nd.name[:4] == "sun_":
                nd.outputs[0].default_value = sun["xyz".index(nd.name[4])]
            elif nd.name.startswith("camera_under"):
                nd.outputs[0].default_value = 1.0 if under else 0.0


def submerge(m):
    """Give any material the depth fade, and dancing sunlight in the shallows."""
    t = m.node_tree
    out = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL")
    if not out.inputs[0].links or any(x.type == "GROUP" and x.node_tree and x.node_tree.name == "FH_Depth" for x in t.nodes):
        return m
    src = out.inputs[0].links[0].from_socket
    n = N(t)
    g = n("ShaderNodeGroup")
    g.node_tree = depth_group()
    t.links.new(src, g.inputs[0])
    t.links.new(g.outputs[0], out.inputs[0])
    return m


def caustics(n, pos):
    """The bright net that sunlight draws on things under a rippled surface: 0 to 1."""
    w = n("ShaderNodeTexNoise", {"Vector": pos, "Scale": 0.16, "Detail": 2.0})
    p = n("ShaderNodeVectorMath", {0: pos, 1: n("ShaderNodeVectorMath", {0: w.outputs["Color"], 3: 4.0}, operation="SCALE").outputs[0]}, operation="ADD")
    flat = n("ShaderNodeVectorMath", {0: p.outputs[0], 1: (1, 1, 0.25)}, operation="MULTIPLY").outputs[0]
    v = n("ShaderNodeTexVoronoi", {"Vector": flat, "Scale": 0.42}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    v2 = n("ShaderNodeTexVoronoi", {"Vector": flat, "Scale": 0.85}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    return n.math("ADD", n.ramp(v, (0.0, 1.0), (0.10, 0.12), (0.35, 0.0)), n.math("MULTIPLY", n.ramp(v2, (0.0, 1.0), (0.09, 0.1), (0.3, 0.0)), 0.5))


def stone(name="JAL_KingStone", tone=1.0, grain=1.0):
    """The kings: dark grey-brown rock, a thousand years wet. Rain streaks, pale worn edges, soot-dark hollows, moss where water
    sits, gold and orange lichen, a white salt and barnacle line at the tide and green weed below it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = N(t)
    b = t.nodes["Principled BSDF"]
    geo = n("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    sp = n("ShaderNodeSeparateXYZ", {0: pos})
    z = sp.outputs["Z"]
    nz = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Normal"]}).outputs["Z"]
    big = n.noise(pos, 0.035, 4)
    mid = n.noise(pos, 0.16, 6, 0.6)
    fine = n.noise(pos, 1.1, 8, 0.65)
    k = tone
    col = n.mix(n.ramp(big, (0.36, 0.0), (0.64, 1.0)), (0.150 * k, 0.134 * k, 0.114 * k), (0.270 * k, 0.236 * k, 0.190 * k))
    col = n.mix(n.ramp(mid, (0.40, 0.0), (0.68, 0.75)), col, (0.36 * k, 0.315 * k, 0.255 * k))
    col = n.mix(n.math("MULTIPLY", n.ramp(fine, (0.35, 1.0), (0.55, 0.0)), 0.55), col, (0.055 * k, 0.052 * k, 0.048 * k))
    # rain streaks, long and thin, running straight down
    st = n("ShaderNodeVectorMath", {0: pos, 1: (0.42, 0.42, 0.022)}, operation="MULTIPLY").outputs[0]
    s1 = n.noise(st, 1.0, 5, 0.6)
    steep = n.ramp(n.math("ABSOLUTE", nz), (0.35, 1.0), (0.8, 0.0))
    col = n.mix(n.math("MULTIPLY", n.ramp(s1, (0.50, 0.0), (0.62, 0.8)), steep), col, (0.040, 0.041, 0.040))
    s2 = n.noise(n("ShaderNodeVectorMath", {0: st, 1: (31, 7, 3)}, operation="ADD").outputs[0], 1.6, 4, 0.55)
    col = n.mix(n.math("MULTIPLY", n.ramp(s2, (0.60, 0.0), (0.70, 0.45)), steep), col, (0.36, 0.34, 0.30))
    # hollows gather dirt; worn edges are pale
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": 3.2}, samples=4).outputs["AO"]
    col = n.mix(n.ramp(ao, (0.25, 0.85), (0.85, 0.0)), col, (0.030, 0.030, 0.026))
    pt = geo.outputs["Pointiness"]
    col = n.mix(n.ramp(pt, (0.505, 0.0), (0.56, 0.55)), col, (0.40, 0.36, 0.30))
    # moss on ledges and near the sea, lichen in blots
    damp = n.ramp(n.math("DIVIDE", z, 60.0), (0.0, 1.0), (0.5, 0.45), (1.0, 0.25))
    moss = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(nz, (0.25, 0.0), (0.75, 1.0)), n.ramp(n.noise(pos, 0.3, 6, 0.65), (0.46, 0.0), (0.60, 1.0))), damp)
    col = n.mix(n.math("MULTIPLY", moss, 0.6), col, (0.045, 0.062, 0.022))
    li = n.noise(pos, 0.75, 9, 0.72)
    lm = n.ramp(n.noise(n("ShaderNodeVectorMath", {0: pos, 1: (50, 20, 9)}, operation="ADD").outputs[0], 0.09, 3), (0.5, 0.0), (0.62, 1.0))
    col = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(li, (0.58, 0.0), (0.63, 0.75)), lm), n.ramp(n.math("DIVIDE", z, 20), (0.1, 0.0), (0.5, 1.0))), col, (0.42, 0.235, 0.050))
    # the tide line: weed and wet black below, a ragged band of salt and barnacles
    wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(pos, 0.25, 5), 0.5), 4.0)
    zt = n.math("ADD", z, wob)
    f01 = lambda lo, hi: n.math("DIVIDE", n.math("SUBTRACT", zt, lo), hi - lo, clamp=True)  # noqa: E731
    wet = n.math("SUBTRACT", 1.0, n.ramp(f01(1.5, 6.5), (0.0, 0.0), (1.0, 1.0)))
    col = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", wet, 0.72), n.ramp(nz, (0.45, 1.0), (0.85, 0.10))), col, (0.030, 0.034, 0.030))
    upright = n.ramp(nz, (0.45, 1.0), (0.85, 0.12))
    salt = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(f01(0.3, 3.2), (0.0, 0.0), (0.45, 1.0), (1.0, 0.0)), n.ramp(n.noise(pos, 1.6, 7, 0.7), (0.47, 0.0), (0.58, 0.8))), upright)
    col = n.mix(salt, col, (0.44, 0.42, 0.37))
    weed = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, f01(-1.5, 0.9)), n.ramp(n.noise(pos, 0.5, 6), (0.35, 0.3), (0.6, 0.95)))
    col = n.mix(weed, col, (0.040, 0.085, 0.030))
    lit = n.math("MULTIPLY", caustics(n, pos), n.math("MULTIPLY", n.ramp(n.math("DIVIDE", z, -26.0), (0.0, 0.0), (0.02, 1.0), (1.0, 0.1)), n.math("MAXIMUM", nz, 0.15)))
    t.links.new(col, b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (0.35, 0.75, 0.62, 1)
    t.links.new(n.math("MULTIPLY", lit, 0.30), b.inputs["Emission Strength"])
    r = n.math("ADD", n.math("MULTIPLY", fine, 0.35), 0.52)
    r = n.math("SUBTRACT", r, n.math("MULTIPLY", wet, 0.42))
    t.links.new(n.math("MAXIMUM", r, 0.16), b.inputs["Roughness"])
    # the surface itself: swells, pits, tool grain and cracks
    cr = n("ShaderNodeTexVoronoi", {"Vector": n("ShaderNodeVectorMath", {0: pos, 1: n("ShaderNodeVectorMath", {0: n("ShaderNodeTexNoise", {"Vector": pos, "Scale": 0.2, "Detail": 4.0}).outputs["Color"], 3: 7.0}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0], "Scale": 0.075}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    crack = n.ramp(cr, (0.0, 0.0), (0.012, 1.0))
    h = n.math("ADD", n.math("MULTIPLY", mid, 2.2 * grain), n.math("MULTIPLY", fine, 0.62 * grain))
    h = n.math("ADD", h, n.math("MULTIPLY", crack, 0.35))
    h = n.math("ADD", h, n.math("MULTIPLY", n.noise(pos, 4.5, 6, 0.7), 0.16 * grain))
    bp = n("ShaderNodeBump", {"Height": h, "Strength": 0.85, "Distance": 0.75})
    t.links.new(bp.outputs[0], b.inputs["Normal"])
    return submerge(m)


def sea_stone(name="JAL_SeaStone", tone=1.0):
    """The big kings' rock: dark, wet, eaten by a thousand years of salt. Pits of every size, broken cracks, pale salt bloom, algae
    where water lingers, a black tide band. No long streaks: rain marks are short, broken and only under ledges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = N(t)
    b = t.nodes["Principled BSDF"]
    geo = n("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    z = n("ShaderNodeSeparateXYZ", {0: pos}).outputs["Z"]
    nz = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Normal"]}).outputs["Z"]
    off = lambda v: n("ShaderNodeVectorMath", {0: pos, 1: v}, operation="ADD").outputs[0]  # noqa: E731
    warp = n("ShaderNodeVectorMath", {0: pos, 1: n("ShaderNodeVectorMath", {0: n("ShaderNodeTexNoise", {"Vector": pos, "Scale": 0.35, "Detail": 5.0}).outputs["Color"], 3: 3.0}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0]
    big, mid, fine = n.noise(pos, 0.022, 4), n.noise(off((9, 4, 2)), 0.11, 7, 0.62), n.noise(pos, 0.9, 9, 0.68)
    k = tone
    c3 = lambda a, q, d: (a * k, q * k, d * k)  # noqa: E731
    col = n.mix(n.ramp(big, (0.38, 0.0), (0.62, 1.0)), c3(0.105, 0.098, 0.092), c3(0.205, 0.178, 0.148))
    col = n.mix(n.ramp(mid, (0.42, 0.0), (0.66, 0.8)), col, c3(0.275, 0.240, 0.198))
    col = n.mix(n.ramp(fine, (0.34, 0.65), (0.55, 0.0)), col, c3(0.050, 0.048, 0.046))
    # pits: three sizes, in patches, so some faces are smooth and others are eaten away
    pits = 0.0
    for i, (sc, lo, hi, deep) in enumerate(((0.16, 0.20, 0.36, 1.0), (0.42, 0.18, 0.34, 0.55), (1.15, 0.16, 0.34, 0.25))):
        v = n("ShaderNodeTexVoronoi", {"Vector": warp, "Scale": sc, "Randomness": 1.0}).outputs["Distance"]
        patch = n.ramp(n.noise(off((31 * i + 7, 5, 11)), 0.05 * (1.7 ** i), 4), (0.47, 0.0), (0.60, 1.0))
        p = n.math("MULTIPLY", n.ramp(v, (lo, 1.0), (hi, 0.0)), patch)
        pits = n.math("ADD", pits, n.math("MULTIPLY", p, deep))
        col = n.mix(n.math("MULTIPLY", p, 0.62), col, c3(0.026, 0.024, 0.024))
    # cracks: broken, not a net
    cr = 0.0
    for sc, w, seed in ((0.045, 0.010, 3), (0.13, 0.014, 17)):
        v = n("ShaderNodeTexVoronoi", {"Vector": n("ShaderNodeVectorMath", {0: warp, 1: (seed, seed * 3, 0)}, operation="ADD").outputs[0], "Scale": sc}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
        c = n.math("MULTIPLY", n.ramp(v, (0.0, 1.0), (w, 0.0)), n.ramp(n.noise(off((seed, 60, 5)), 0.045, 4), (0.50, 0.0), (0.58, 1.0)))
        cr = n.math("MAXIMUM", cr, c)
    col = n.mix(n.math("MULTIPLY", cr, 0.8), col, c3(0.020, 0.019, 0.018))
    ao = n("ShaderNodeAmbientOcclusion", {"Distance": 5.0}, samples=4).outputs["AO"]
    col = n.mix(n.ramp(ao, (0.25, 0.80), (0.85, 0.0)), col, c3(0.030, 0.031, 0.028))
    # salt bloom in soft clouds, on what the spray reaches
    reach = n.ramp(n.math("DIVIDE", z, 130.0), (0.0, 1.0), (0.35, 0.8), (1.0, 0.35))
    sa = n.math("MULTIPLY", n.ramp(n.noise(off((80, 1, 40)), 0.075, 8, 0.70), (0.53, 0.0), (0.68, 0.62)), reach)
    col = n.mix(sa, col, c3(0.46, 0.43, 0.39))
    # short rain marks under ledges
    st = n("ShaderNodeVectorMath", {0: warp, 1: (0.30, 0.30, 0.075)}, operation="MULTIPLY").outputs[0]
    dr = n.math("MULTIPLY", n.ramp(n.noise(st, 1.0, 5, 0.6), (0.56, 0.0), (0.68, 0.55)), n.ramp(n.noise(off((3, 90, 20)), 0.03, 3), (0.50, 0.0), (0.62, 1.0)))
    col = n.mix(dr, col, c3(0.034, 0.036, 0.034))
    # green where water sits, and rust-gold lichen high in the sun
    al = n.math("MULTIPLY", n.ramp(n.noise(off((12, 44, 8)), 0.16, 8, 0.68), (0.50, 0.0), (0.62, 0.75)), n.math("MAXIMUM", n.ramp(nz, (0.2, 0.10), (0.75, 1.0)), n.ramp(n.math("DIVIDE", z, 26.0), (0.05, 1.0), (1.0, 0.0))))
    col = n.mix(al, col, (0.040, 0.062, 0.026))
    li = n.math("MULTIPLY", n.ramp(n.noise(pos, 0.6, 9, 0.72), (0.59, 0.0), (0.64, 0.6)), n.ramp(n.noise(off((50, 20, 9)), 0.05, 3), (0.54, 0.0), (0.64, 1.0)))
    col = n.mix(li, col, (0.26, 0.135, 0.040))
    # the tide band: black and shining, then barnacles, then weed
    zt = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(pos, 0.22, 6), 0.5), 7.0))
    f01 = lambda lo, hi: n.math("DIVIDE", n.math("SUBTRACT", zt, lo), hi - lo, clamp=True)  # noqa: E731
    wet = n.math("SUBTRACT", 1.0, n.ramp(f01(2.0, 11.0), (0.0, 0.0), (1.0, 1.0)))
    col = n.mix(n.math("MULTIPLY", wet, n.ramp(nz, (0.45, 0.8), (0.85, 0.15))), col, (0.022, 0.024, 0.022))
    salt = n.math("MULTIPLY", n.ramp(f01(0.2, 3.4), (0.0, 0.0), (0.4, 1.0), (1.0, 0.0)), n.ramp(n.noise(pos, 1.6, 7, 0.7), (0.49, 0.0), (0.58, 0.8)))
    col = n.mix(n.math("MULTIPLY", salt, n.ramp(nz, (0.45, 1.0), (0.85, 0.1))), col, (0.42, 0.40, 0.35))
    weed = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, f01(-1.5, 0.9)), n.ramp(n.noise(pos, 0.5, 6), (0.40, 0.1), (0.62, 0.85)))
    weed = n.math("MULTIPLY", weed, n.ramp(n.math("DIVIDE", z, -9.0), (0.0, 1.0), (1.0, 0.35)))
    col = n.mix(weed, col, (0.060, 0.070, 0.026))
    below = n.math("SUBTRACT", 1.0, f01(-2.5, -0.5))   # crusts under water: rose, ochre, bone
    crust = n.mix(n.ramp(n.noise(off((7, 70, 30)), 0.45, 4), (0.42, 0.0), (0.58, 1.0)), (0.20, 0.075, 0.075), n.mix(n.noise(pos, 0.9, 3), (0.24, 0.15, 0.055), (0.34, 0.30, 0.22)))
    col = n.mix(n.math("MULTIPLY", below, n.ramp(n.noise(off((70, 7, 3)), 0.8, 9, 0.74), (0.52, 0.0), (0.58, 0.85))), col, crust)
    t.links.new(col, b.inputs["Base Color"])
    damp = n.math("MAXIMUM", wet, n.math("MULTIPLY", n.ramp(mid, (0.40, 1.0), (0.55, 0.0)), n.ramp(n.math("DIVIDE", z, 70.0), (0.2, 0.75), (1.0, 0.0))))
    r = n.math("SUBTRACT", n.math("ADD", n.math("MULTIPLY", fine, 0.35), 0.55), n.math("MULTIPLY", damp, 0.45))
    t.links.new(n.math("MAXIMUM", r, 0.18), b.inputs["Roughness"])
    h = n.math("ADD", n.math("MULTIPLY", mid, 2.6), n.math("MULTIPLY", fine, 0.75))
    h = n.math("SUBTRACT", h, n.math("ADD", n.math("MULTIPLY", pits, 1.15), n.math("MULTIPLY", cr, 0.8)))
    h = n.math("ADD", h, n.math("MULTIPLY", n.noise(pos, 4.0, 6, 0.7), 0.14))
    bp = n("ShaderNodeBump", {"Height": h, "Strength": 1.0, "Distance": 1.0})
    t.links.new(bp.outputs[0], b.inputs["Normal"])
    return submerge(m)


def sea(name="JAL_Sea", wave=1.0):
    """The surface: reflects by angle, bends what is below, lets sunlight through to the drowned city, and foams where the
    'shore' attribute says stone or hulls are near."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = N(t)
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    cd = n("ShaderNodeCameraData").outputs["View Distance"]
    far = n.ramp(n.math("DIVIDE", cd, 2500.0), (0.0, 1.0), (0.12, 0.85), (0.5, 0.6), (1.0, 0.4))
    st = n("ShaderNodeVectorMath", {0: pos, 1: (1.0, 0.62, 1.0)}, operation="MULTIPLY").outputs[0]
    h = n.math("MULTIPLY", n.noise(st, 0.045, 3, 0.5, 0.6), 3.4)
    h = n.math("ADD", h, n.math("MULTIPLY", n.noise(st, 0.19, 4, 0.55, 0.8), 1.25))
    h = n.math("ADD", h, n.math("MULTIPLY", n.noise(st, 0.9, 4, 0.6, 0.4), 0.20))
    h = n.math("ADD", h, n.math("MULTIPLY", n.noise(st, 3.6, 3, 0.6), 0.035))
    bp = n("ShaderNodeBump", {"Height": h, "Strength": n.math("MULTIPLY", far, 0.62 * wave), "Distance": 1.0}).outputs[0]
    fr = n("ShaderNodeFresnel", {"IOR": 1.33, "Normal": bp}).outputs[0]
    gl = n("ShaderNodeBsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": 0.045, "Normal": bp})
    rf = n("ShaderNodeBsdfRefraction", {"Color": (0.93, 1.0, 0.98, 1), "Roughness": 0.0, "IOR": 1.18, "Normal": bp})
    water = n("ShaderNodeMixShader", {0: fr, 1: rf.outputs[0], 2: gl.outputs[0]})
    shore = n("ShaderNodeAttribute", attribute_name="shore").outputs["Fac"]
    fn = n.math("ADD", n.math("MULTIPLY", n.noise(pos, 0.55, 8, 0.72, 0.5), 0.62), n.math("MULTIPLY", n.noise(pos, 0.12, 3), 0.38))
    fo = n.ramp(n.math("ADD", n.math("MULTIPLY", shore, 0.62), n.math("SUBTRACT", fn, 0.52)), (0.42, 0.0), (0.60, 0.9))
    foam = n("ShaderNodeBsdfDiffuse", {"Color": (0.80, 0.86, 0.84, 1)})
    surf = n("ShaderNodeMixShader", {0: fo, 1: water.outputs[0], 2: foam.outputs[0]})
    lp = n("ShaderNodeLightPath")
    tr = n("ShaderNodeBsdfTransparent", {"Color": (0.80, 0.97, 0.94, 1)})
    fin = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: surf.outputs[0], 2: tr.outputs[0]})
    out = n("ShaderNodeOutputMaterial")
    # seen from below, the surface itself fades into the blue with distance
    under = n("ShaderNodeValue")
    under.name = under.label = "camera_under"
    under.outputs[0].default_value = 0.0
    uf = n.math("MULTIPLY", under.outputs[0], n.math("SUBTRACT", 1.0, n.math("EXPONENT", n.math("DIVIDE", cd, -CLEAR / 0.42))))
    em = n("ShaderNodeEmission", {"Color": under_colour(n, n("ShaderNodeNewGeometry").outputs["Incoming"]), "Strength": 1.0})
    deep = n("ShaderNodeMixShader", {0: uf, 1: fin.outputs[0], 2: em.outputs[0]})
    t.links.new(haze(n, deep.outputs[0]), out.inputs[0])
    return m


def rays(name="JAL_SunShafts"):
    """Shafts of sunlight under water: thin sheets that only add light, soft at their edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = N(t)
    uv = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeAttribute", attribute_name="shaft").outputs["Vector"]})
    side = n.math("POWER", n.math("SINE", n.math("MULTIPLY", uv.outputs["X"], math.pi)), 3.0)
    f = n.math("MULTIPLY", side, n.math("MULTIPLY", n.math("POWER", uv.outputs["Y"], 1.6), n.ramp(uv.outputs["Y"], (0.55, 1.0), (0.97, 0.0))))
    f = n.math("MULTIPLY", f, n.math("MULTIPLY", uv.outputs["Z"], 0.16))
    lp = n("ShaderNodeLightPath")
    f = n.math("MULTIPLY", f, lp.outputs["Is Camera Ray"])
    em = n("ShaderNodeEmission", {"Color": (0.45, 1.0, 0.80, 1), "Strength": f})
    ad = n("ShaderNodeAddShader", {0: em.outputs[0], 1: n("ShaderNodeBsdfTransparent").outputs[0]})
    out = n("ShaderNodeOutputMaterial")
    t.links.new(ad.outputs[0], out.inputs[0])
    return m


def smoke(name="JAL_Smoke"):
    """Cooking smoke on thin sheets: torn at the edges, gone by the top."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = N(t)
    uv = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeAttribute", attribute_name="shaft").outputs["Vector"]})
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    side = n.math("POWER", n.math("SINE", n.math("MULTIPLY", uv.outputs["X"], math.pi)), 1.5)
    h = uv.outputs["Y"]
    f = n.math("MULTIPLY", side, n.ramp(h, (0.0, 0.0), (0.06, 1.0), (0.45, 0.55), (1.0, 0.0)))
    f = n.math("MULTIPLY", f, n.ramp(n.noise(n("ShaderNodeVectorMath", {0: pos, 1: (1, 1, 0.55)}, operation="MULTIPLY").outputs[0], 0.42, 6, 0.62, 0.8), (0.34, 0.0), (0.64, 1.0)))
    d = n("ShaderNodeBsdfDiffuse", {"Color": (0.62, 0.60, 0.58, 1)})
    e = n("ShaderNodeEmission", {"Color": (0.60, 0.52, 0.44, 1), "Strength": 0.45})
    a = n("ShaderNodeAddShader", {0: d.outputs[0], 1: e.outputs[0]})
    x = n("ShaderNodeMixShader", {0: n.math("MULTIPLY", f, 0.45), 1: n("ShaderNodeBsdfTransparent").outputs[0], 2: a.outputs[0]})
    out = n("ShaderNodeOutputMaterial")
    t.links.new(x.outputs[0], out.inputs[0])
    return m


def living(name, col, col2):
    """Coral and weed: two tones, soft, a little light coming through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = N(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    r = n("ShaderNodeObjectInfo").outputs["Random"]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    c = n.mix(n.math("MULTIPLY_ADD", n.noise(pos, 5.0, 3), 0.7, n.math("MULTIPLY", r, 0.4)), col, col2)
    m.node_tree.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Subsurface Weight"].default_value = 0.15
    return m


def weather(m, dirt=0.6, rust=False, scale=1.0, bump=0.3):
    """Age a plain kit material: blotched colour, grime in corners, run-down stains, and a little surface."""
    t = m.node_tree
    b = next((x for x in t.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b is None or m.get("fh_aged"):
        return m
    m["fh_aged"] = 1
    n = N(t)
    s = b.inputs["Base Color"]
    src = s.links[0].from_socket if s.links else tuple(s.default_value)[:3]
    pos = n("ShaderNodeNewGeometry").outputs["Position"]
    a = n.noise(pos, 0.9 * scale, 7, 0.68)
    c = n.noise(n("ShaderNodeVectorMath", {0: pos, 1: (6.0, 6.0, 0.5)}, operation="MULTIPLY").outputs[0], 0.8 * scale, 5, 0.6)
    col = n.mix(n.math("MULTIPLY", n.ramp(a, (0.38, 1.0), (0.62, 0.0)), dirt), src, (0.045, 0.036, 0.028))
    col = n.mix(n.math("MULTIPLY", n.ramp(c, (0.50, 0.0), (0.66, 1.0)), dirt * 0.8), col, (0.17, 0.070, 0.028) if rust else (0.075, 0.060, 0.046))
    col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(pos, 3.1 * scale, 6, 0.7), (0.56, 0.0), (0.66, 1.0)), 0.35), col, (0.42, 0.38, 0.31))
    z = n("ShaderNodeSeparateXYZ", {0: pos}).outputs["Z"]
    grown = n.math("MULTIPLY", n.math("LESS_THAN", z, -0.4), n.ramp(n.noise(pos, 0.7, 7, 0.66), (0.42, 0.0), (0.58, 0.85)))  # weed and crust under water
    col = n.mix(grown, col, n.mix(n.ramp(n.noise(pos, 0.31, 4), (0.48, 0.0), (0.6, 1.0)), (0.060, 0.105, 0.035), (0.24, 0.10, 0.09)))
    t.links.new(col, s)
    r = b.inputs["Roughness"]
    if not r.links:
        t.links.new(n.math("MULTIPLY_ADD", a, 0.45, max(0.12, r.default_value - 0.2)), r)
    bp = n("ShaderNodeBump", {"Height": n.math("ADD", a, n.math("MULTIPLY", n.noise(pos, 14 * scale, 4, 0.6), 0.25)), "Strength": bump, "Distance": 0.06 / scale})
    if not b.inputs["Normal"].links:
        t.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def golden_sky(elevation=15, azimuth=122, sun=4.2, sky=0.30, clouds=0.55, seed=0.0, haze=(1.0, 0.72, 0.46)):
    """A clear golden morning with lit cloud banks. azimuth is a compass bearing: 90 east, 180 south."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("jaladhi_sky")
    sc.world = w
    w.use_nodes = True
    t = w.node_tree
    n = N(t)
    bg = t.nodes["Background"]
    a, e = math.radians(azimuth), math.radians(elevation)
    sdir = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
    d = n("ShaderNodeVectorMath", {0: n("ShaderNodeTexCoord").outputs["Generated"]}, operation="NORMALIZE").outputs[0]
    dz = n("ShaderNodeSeparateXYZ", {0: d}).outputs["Z"]
    up = n.math("MAXIMUM", dz, 0.0)
    dot = n("ShaderNodeVectorMath", {0: d, 1: sdir}, operation="DOT_PRODUCT").outputs["Value"]
    toward = n.math("MULTIPLY_ADD", dot, 0.5, 0.5)
    base = n.ramp(up, (0.0, (0.55, 0.60, 0.62)), (0.10, (0.30, 0.47, 0.64)), (0.35, (0.10, 0.26, 0.50)), (1.0, (0.035, 0.11, 0.30)))
    glow = n.math("MULTIPLY", n.math("POWER", toward, 5.0), n.ramp(up, (0.0, 1.0), (0.22, 0.45), (0.6, 0.0)))
    base = n.mix(glow, base, tuple(1.25 * c for c in haze))
    halo = n.math("POWER", toward, 90.0)
    # clouds on a flat ceiling, so they thin and stack toward the horizon
    pz = n.math("ADD", up, 0.09)
    sx = n("ShaderNodeSeparateXYZ", {0: d})
    p = n("ShaderNodeCombineXYZ", {0: n.math("DIVIDE", sx.outputs["X"], pz), 1: n.math("DIVIDE", sx.outputs["Y"], pz), 2: seed}).outputs[0]
    c1 = n.noise(p, 0.55, 9, 0.60, 0.35)
    c2 = n.noise(n("ShaderNodeVectorMath", {0: p, 1: tuple(0.10 * s for s in sdir)}, operation="ADD").outputs[0], 0.55, 9, 0.60, 0.35)
    edge = 0.70 - 0.32 * clouds
    cov = n.math("MULTIPLY", n.ramp(c1, (edge, 0.0), (edge + 0.16, 1.0)), n.ramp(up, (0.01, 0.0), (0.06, 1.0), (0.8, 0.6)))
    lit = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", c1, c2), 5.0), 0.5, clamp=True)
    ccol = n.mix(lit, (0.36, 0.40, 0.50), (1.55, 1.18, 0.86))
    ccol = n.mix(n.math("POWER", toward, 6.0), ccol, (2.2, 1.45, 0.85))
    col = n.mix(n.math("MULTIPLY", cov, 0.88), base, ccol)
    col = n.mix(halo, col, (9.0, 6.0, 3.2))
    t.links.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = sky / 0.30
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle = sun, math.radians(0.8)
    ld.color = (1.0, 0.74, 0.45)
    o = bpy.data.objects.new("sun", ld)
    sc.collection.objects.link(o)
    from mathutils import Vector
    o.rotation_euler = Vector(sdir).to_track_quat("Z", "Y").to_euler()
    return o

"""Shared parts for the boats kit: oars and oarlocks, deck props, and the scale figures.

Every function adds shapes to a mesh builder (MB) or returns finished objects with their
origin on their pivot. Positions are in the boat's space (bow +X, port +Y, waterline z = 0).
"""
import math

from mathutils import Matrix, Vector

import boats_hull as H


# ---------------------------------------------------------------------------- figures
def figure(name, coll, height=1.8, pose="stand", loc=(0, 0, 0), face_deg=0.0, mat="ref_adult"):
    """A plain scale figure (not part of the kit). Faces +X before face_deg turns it.
    pose: 'stand', or 'sit' (sitting on the floor with knees drawn up, back upright)."""
    s = height / 1.8
    hs = s ** 0.75 if height < 1.6 else s           # children have relatively bigger heads
    mb = H.MB()
    R = Matrix.Rotation(math.radians(face_deg), 4, "Z")
    o = Vector(loc)

    def P(x, y, z):
        return o + R @ Vector((x, y, z))

    head = Vector((0.20, 0.17, 0.23)) * hs
    if pose == "stand":
        hip_z = 0.93 * s
        sh_z = 1.45 * s
        for side in (1, -1):
            hip = P(0, side * 0.1 * s, hip_z)
            knee = P(0.02 * s, side * 0.1 * s, 0.5 * s)
            ank = P(0, side * 0.1 * s, 0.08 * s)
            toe = P(0.16 * s, side * 0.11 * s, 0.03 * s)
            mb.frustum(hip, knee, 0.075 * s, 0.055 * s, mat, 10)
            mb.frustum(knee, ank, 0.055 * s, 0.04 * s, mat, 10)
            mb.frustum(ank, toe, 0.04 * s, 0.035 * s, mat, 8)
            sh = P(0, side * 0.2 * s, sh_z)
            el = P(0.02 * s, side * 0.24 * s, 1.15 * s)
            wr = P(0.06 * s, side * 0.25 * s, 0.88 * s)
            mb.frustum(sh, el, 0.05 * s, 0.04 * s, mat, 10)
            mb.frustum(el, wr, 0.04 * s, 0.032 * s, mat, 10)
            mb.ellipsoid(wr + R @ Vector((0.01, 0, -0.07 * s)), (0.07 * s, 0.05 * s, 0.14 * s), mat, 8, 4)
        mb.frustum(P(0, 0, hip_z - 0.05 * s), P(0, 0, sh_z), 0.16 * s, 0.2 * s, mat, 12)
        mb.ellipsoid(P(0, 0, sh_z), (0.24 * s, 0.44 * s, 0.14 * s), mat, 12, 6)
        mb.frustum(P(0, 0, sh_z), P(0, 0, sh_z + 0.11 * s), 0.05 * s, 0.05 * s, mat, 8)
        mb.ellipsoid(P(0.01, 0, height - head.z / 2), head, mat, 14, 8)
    else:
        # sitting on the floor (z = loc.z), knees up, back against a wall behind it
        hip = 0.12 * s
        sh_z = hip + 0.52 * s
        for side in (1, -1):
            h = P(0.02 * s, side * 0.1 * s, hip)
            knee = P(0.36 * s, side * 0.12 * s, 0.42 * s)
            ank = P(0.52 * s, side * 0.1 * s, 0.08 * s)
            toe = P(0.66 * s, side * 0.1 * s, 0.04 * s)
            mb.frustum(h, knee, 0.075 * s, 0.055 * s, mat, 10)
            mb.frustum(knee, ank, 0.055 * s, 0.04 * s, mat, 10)
            mb.frustum(ank, toe, 0.04 * s, 0.035 * s, mat, 8)
            sh = P(-0.02 * s, side * 0.19 * s, sh_z)
            el = P(0.12 * s, side * 0.22 * s, sh_z - 0.24 * s)
            wr = P(0.34 * s, side * 0.14 * s, 0.38 * s)   # hands round the knees
            mb.frustum(sh, el, 0.05 * s, 0.04 * s, mat, 10)
            mb.frustum(el, wr, 0.04 * s, 0.032 * s, mat, 10)
        mb.frustum(P(0, 0, hip - 0.04 * s), P(-0.02 * s, 0, sh_z), 0.15 * s, 0.19 * s, mat, 12)
        mb.ellipsoid(P(-0.02 * s, 0, sh_z), (0.22 * s, 0.42 * s, 0.13 * s), mat, 12, 6)
        mb.frustum(P(-0.02 * s, 0, sh_z), P(-0.01 * s, 0, sh_z + 0.1 * s), 0.05 * s, 0.05 * s, mat, 8)
        mb.ellipsoid(P(0.0, 0, sh_z + 0.1 * s + head.z / 2), head, mat, 14, 8)
    return mb.build(name, coll, smooth=60)


# ---------------------------------------------------------------------------- oars
def oarlock(name, coll, pin, side=1, mat="steel_dark"):
    """A U-shaped rowlock on a vertical pin. Origin on the pin axis at the gunwale top;
    it turns about Z as the oar sweeps."""
    mb = H.MB()
    p = Vector(pin)
    mb.cyl(p + Vector((0, 0, -0.06)), 0.011, 0.12, mat, n=8)
    # the fork: a U opening upward, across the boat so the oar lies in it
    arc = []
    for i in range(9):
        a = math.pi * i / 8
        arc.append(p + Vector((0.045 * math.cos(a), 0, 0.055 - 0.045 * math.sin(a))))
    mb.tube(arc, 0.009, mat, n=6)
    o = mb.build(name, coll, origin=p, smooth=50)
    return H.moving(o, "hinge", "Z", -50, 50, 30, "turns with the oar's sweep")


def oar(name, coll, pin, side=1, length=2.4, inboard=0.68, mat="wood_old", blade_mat=None):
    """An oar resting in its rowlock, pointing outboard. Origin at the leather collar (the
    point that sits in the rowlock). Rotate about local X to lift or dip the blade;
    the rowlock carries the sweep."""
    mb = H.MB()
    p = Vector(pin) + Vector((0, 0, 0.03))
    d = Vector((0, side, 0))
    hnd = p - d * inboard
    tip = p + d * (length - inboard)
    blade0 = tip - d * 0.58
    mb.frustum(hnd - d * 0.14, hnd, 0.017, 0.019, mat, 8)           # grip
    mb.frustum(hnd, p - d * 0.08, 0.026, 0.028, mat, 8)             # loom
    mb.frustum(p - d * 0.08, p + d * 0.1, 0.031, 0.031, "rope", 8)  # leather collar
    mb.frustum(p + d * 0.1, blade0, 0.026, 0.02, mat, 8)            # shaft
    # blade: flat, widening toward the tip
    w0, w1, t = 0.05, 0.075, 0.011
    pts = [blade0, blade0.lerp(tip, 0.4), tip]
    widths = [w0, w1 * 0.95, w1]
    quads = []
    for q, w in zip(pts, widths):
        quads.append([q + Vector((x * w, 0, z * t)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    vs = [[mb.v(v) for v in qd] for qd in quads]
    bm = blade_mat or mat
    for i in range(len(vs) - 1):
        for k in range(4):
            mb.face([vs[i][k], vs[i][(k + 1) % 4], vs[i + 1][(k + 1) % 4], vs[i + 1][k]], bm)
    mb.face(vs[0][::-1], bm)
    mb.face(vs[-1], bm)
    o = mb.build(name, coll, origin=p, smooth=50)
    return H.moving(o, "hinge", "X", -15, 25, 0, "lift and dip; the rowlock carries the sweep")


def row_pair(prefix, coll, parent, x, y_port, z, length, side_mat="steel_dark", oar_mat="wood_old",
             blade_mat=None):
    """Two rowlocks and two oars, parented rowlock <- oar, rowlocks to the parent."""
    parts = []
    for side, tag in ((1, "port"), (-1, "stbd")):
        pin = (x, side * y_port, z)
        # both sides are built pointing outboard to port, and the starboard pair is turned
        # 180 degrees, so the same angle lifts either blade
        ol = oarlock(f"{prefix}_oarlock_{tag}", coll, pin, 1, side_mat)
        oa = oar(f"{prefix}_oar_{tag}", coll, pin, 1, length, mat=oar_mat, blade_mat=blade_mat)
        if side < 0:
            for o in (ol, oa):
                o.rotation_euler = (0, 0, math.pi)
                o["fh_base_rot"] = tuple(o.rotation_euler)
        ol["fh_note"] = ("turns with the oar's sweep: + swings the blade aft on the port side, forward on starboard"
                         if side > 0 else "turns with the oar's sweep: + swings the blade forward on starboard (mirror of port)")
        H.parent_keep(oa, ol)
        H.parent_keep(ol, parent)
        parts += [ol, oa]
    return parts


# ---------------------------------------------------------------------------- deck props
def cleat(mb, c, along="X", mat="steel_dark", s=1.0):
    c = Vector(c)
    d = Vector((1, 0, 0)) if along == "X" else Vector((0, 1, 0))
    mb.box(c + Vector((0, 0, 0.02 * s)), (0.06 * s, 0.06 * s, 0.04 * s), mat)
    mb.frustum(c - d * 0.11 * s + Vector((0, 0, 0.045 * s)), c + d * 0.11 * s + Vector((0, 0, 0.045 * s)),
               0.016 * s, 0.016 * s, mat, 8)


def bollard(mb, c, r=0.12, h=0.35, mat="steel_dark", double=True):
    c = Vector(c)
    offs = (-r * 1.6, r * 1.6) if double else (0,)
    mb.box(c + Vector((0, 0, 0.02)), (r * 2.4 + (r * 3.2 if double else 0), r * 2.4, 0.04), mat)
    for dx in offs:
        mb.lathe([(0, 0), (r, 0), (r * 0.9, h * 0.8), (r * 1.25, h * 0.85), (r * 1.25, h), (0, h)], mat, 12,
                 Matrix.Translation(c + Vector((dx, 0, 0))))


def coil(mb, c, r=0.28, rope=0.018, turns=4, mat="rope"):
    c = Vector(c)
    for k in range(turns):
        mb.torus(c + Vector((0, 0, rope + k * rope * 1.8)), r - k * 0.006, rope, mat, n=16, m=5)


def crate(mb, c, s=(0.6, 0.45, 0.4), mat="wood_old", band="wood_dark", rot=0):
    c = Vector(c)
    mb.box(c + Vector((0, 0, s[2] / 2)), s, mat, rot=(0, 0, rot))
    for f in (0.12, 0.88):
        mb.box(c + Vector((0, 0, s[2] * f)), (s[0] + 0.02, s[1] + 0.02, 0.05), band, rot=(0, 0, rot))


def bucket(mb, c, r=0.15, h=0.28, mat="steel_galv"):
    mb.lathe([(0, 0.01), (r * 0.82, 0), (r, h), (r * 0.95, h), (r * 0.78, 0.03), (0, 0.03)], mat, 14,
             Matrix.Translation(Vector(c)), close=False)


def basket(mb, c, r=0.22, h=0.3, mat="canvas"):
    mb.lathe([(0, 0), (r * 0.8, 0), (r, h * 0.7), (r * 0.9, h), (r * 0.85, h), (r * 0.9, h * 0.7),
              (r * 0.75, 0.03), (0, 0.03)], mat, 14, Matrix.Translation(Vector(c)), close=False)


def tire(mb, c, side=1, r=0.26, t=0.09, mat="rubber_black"):
    """An old tyre hung as a fender against the hull side."""
    mb.torus(Vector(c), r, t, mat, axis=(0, 1, 0), n=16, m=6)


def net_pile(mb, c, size=(1.2, 0.9, 0.35), seed=1, mat="net", floats=4):
    """A heap of net: a lumpy low mound, with a few cork floats."""
    rnd = H.rng(seed)
    c = Vector(c)
    rings, seg = 6, 14
    prof_rings = []
    for k in range(rings + 1):
        a = (math.pi / 2) * k / rings
        prof_rings.append((math.cos(a), math.sin(a)))
    verts = []
    for k, (rr, zz) in enumerate(prof_rings):
        row = []
        for i in range(seg if k < rings else 1):
            ang = 2 * math.pi * i / seg
            j = 1 + rnd.uniform(-0.18, 0.18) * (1 if k < rings else 0)
            x = math.cos(ang) * rr * size[0] / 2 * j
            y = math.sin(ang) * rr * size[1] / 2 * j
            z = zz * size[2] * (1 + rnd.uniform(-0.25, 0.25))
            row.append(mb.v(c + Vector((x, y, z))))
        verts.append(row)
    for k in range(rings):
        A, B = verts[k], verts[k + 1]
        for i in range(seg):
            j = (i + 1) % seg
            if len(B) == 1:
                mb.face([A[i], A[j], B[0]], mat)
            else:
                mb.face([A[i], A[j], B[j], B[i]], mat)
    mb.face(list(reversed(verts[0])), mat)
    for f in range(floats):
        ang = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.3, 0.8)
        p = c + Vector((math.cos(ang) * rr * size[0] / 2, math.sin(ang) * rr * size[1] / 2,
                        size[2] * (1 - rr * rr) ** 0.5 * 0.9))
        mb.ellipsoid(p, (0.1, 0.1, 0.07), "float_orange", 8, 4)


def lantern(mb, c, mat="steel_dark", glass="light_amber_s"):
    c = Vector(c)
    mb.cyl(c + Vector((0, 0, 0.015)), 0.07, 0.03, mat, n=10)
    mb.cyl(c + Vector((0, 0, 0.11)), 0.05, 0.16, glass, n=10)
    mb.lathe([(0.075, 0.19), (0.02, 0.26), (0, 0.27)], mat, 10, Matrix.Translation(c))
    mb.torus(c + Vector((0, 0, 0.3)), 0.03, 0.005, mat, axis="Y", n=10, m=4)


def air_bottle(mb, c, r=0.09, h=0.62, mat="steel_galv", valve="brass"):
    c = Vector(c)
    mb.lathe([(0, 0), (r * 0.9, 0), (r, 0.03), (r, h - r), (r * 0.6, h - r * 0.25), (0.02, h), (0, h)],
             mat, 12, Matrix.Translation(c))
    mb.cyl(c + Vector((0, 0, h + 0.03)), 0.018, 0.06, valve, n=8)


def pennant_line(mb, pts, size=0.35, every=0.9, mats=("flag_a", "flag_b", "flag_c"), rope="rope"):
    """Festival pennants on a line through pts (it sags between them)."""
    line = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        n = max(2, int(L / 1.0))
        for i in range(n):
            t = i / n
            line.append(a.lerp(b, t) - Vector((0, 0, 0.12 * L * 4 * t * (1 - t) * 0.25)))
    line.append(Vector(pts[-1]))
    mb.tube(line, 0.008, rope, n=4)
    # flags along the line
    total = sum((line[i + 1] - line[i]).length for i in range(len(line) - 1))
    k = 0
    dist = 0.0
    nxt = every / 2
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        seg = (b - a).length
        while nxt <= dist + seg:
            t = (nxt - dist) / seg
            p = a.lerp(b, t)
            d = (b - a).normalized()
            w = size * 0.6
            f = mb.poly([p - d * w / 2, p + d * w / 2, p + Vector((0, 0, -size))], mats[k % len(mats)])
            k += 1
            nxt += every
        dist += seg
    return total


def rope_between(mb, a, b, sag=0.15, r=0.012, mat="rope", n=10):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    mb.tube(pts, r, mat, n=5)


def hatch(mb, c, s, mat="wood_deck", frame="wood_dark"):
    c = Vector(c)
    mb.box(c + Vector((0, 0, 0.04)), (s[0] + 0.08, s[1] + 0.08, 0.08), frame)
    mb.box(c + Vector((0, 0, 0.09)), (s[0], s[1], 0.04), mat)

"""Underwater kit, family 2: the old palace (the second layer of drowned history).

Older and deeper than the towers: carved domes on drums with lotus-petal bands and pot finials,
cusped arcades, bracketed columns, carved wall panels with deep eaves, mosaic floors of sea
creatures, wide steps and balconies. All in one pale carved stone, with mosaic inlays.
"""
import math

from mathutils import Vector

from uw_geom import (MB, arch_curve, box, box_between, box_mm, broken_slab, chamfer_block, cyl, frames_planar, grid_slab,
                     lathe, loft, moulding, prism, ring_moulding, rng_for, rot, shell_lathe, sweep, M4)
from uw_modern import wall_profile

S = "PalaceStone"


# ---------------------------------------------------------------------------- domes
def dome_profiles(R, H, t, kind="bulb", K=18):
    """Outer and inner (r, z) profiles of a dome springing at z = 0 with radius R and height H."""
    outer, inner = [], []
    for i in range(K):
        phi = (math.pi / 2) * (i / (K - 1)) * 0.94   # stop short of the top: the finial covers it
        if kind == "bulb":     # a slight Indo-Islamic swell above the springing, then a point
            r = R * math.cos(phi) * (1 + 0.10 * math.sin(2 * phi))
            z = H * math.sin(phi) ** 0.9
        else:                  # a plain, slightly pointed dome
            r = R * math.cos(phi)
            z = H * math.sin(phi)
        outer.append((r, z))
        s = max(0.0, 1 - t / max(R, 1e-3))
        inner.append((max(r * s - t * 0.2, 0.05), z * (1 - t / H) - 0.0))
    return outer, inner


def finial(mb, z0, scale=1.0, m=S):
    """A pot finial (kalasha): stacked bulbs on a lotus cushion."""
    k = scale
    prof = [(0.0, 0.0), (0.9, 0.0), (1.0, 0.25), (0.6, 0.55), (0.45, 0.7), (0.75, 1.1), (0.85, 1.5), (0.6, 1.95),
            (0.3, 2.1), (0.45, 2.35), (0.5, 2.7), (0.3, 3.0), (0.12, 3.2), (0.16, 3.7), (0.0, 4.0)]
    lathe(mb, [(r * k, z0 + z * k) for r, z in prof], 12, m)


def petal_band(mb, R, z, n, size, m=S, tilt=55):
    """A ring of carved lotus petals round the foot of a dome."""
    for i in range(n):
        a = i * math.tau / n
        s = mb.mark()
        w, h = size, size * 1.6
        prism(mb, [(-w / 2, 0), (w / 2, 0), (w * 0.45, h * 0.55), (0, h), (-w * 0.45, h * 0.55)], 0, 0.18, m)
        # petal stands in the XY plane: turn it up to lie against the dome, then round
        mb.transform(M4((R * math.cos(a), R * math.sin(a), z), rz=math.degrees(a) - 90) @ M4(rx=tilt), s)


def dome(name, coll, D=16.0, drum_h=4.5, broken=False, seed=51, ribs=16, kind="bulb"):
    """A palace dome: an octagonal ring base that sits on walls or arches, a drum with pilasters and
    cornices, the dome shell with ribs and a lotus-petal band, and a pot finial. Hollow, so the hall
    below shows through a broken one. broken: torn open on one side like an egg."""
    rng = rng_for(seed)
    mb = MB()
    R = D / 2
    t_drum, t_dome = 0.8, 0.55
    base_h = 1.6
    n = 48
    # octagonal ring base: eight trapezoid blocks
    Ro = (R + 1.0) / math.cos(math.pi / 8)
    Ri = (R - t_drum) / math.cos(math.pi / 8)
    for i in range(8):
        a0, a1 = (i - 0.5) * math.tau / 8, (i + 0.5) * math.tau / 8
        poly = [(Ri * math.cos(a0), Ri * math.sin(a0)), (Ro * math.cos(a0), Ro * math.sin(a0)),
                (Ro * math.cos(a1), Ro * math.sin(a1)), (Ri * math.cos(a1), Ri * math.sin(a1))]
        prism(mb, poly, 0, base_h, S)
        Rc = Ro + 0.35
        poly2 = [(Ro * 0.98 * math.cos(a0), Ro * 0.98 * math.sin(a0)), (Rc * math.cos(a0), Rc * math.sin(a0)),
                 (Rc * math.cos(a1), Rc * math.sin(a1)), (Ro * 0.98 * math.cos(a1), Ro * 0.98 * math.sin(a1))]
        prism(mb, poly2, base_h - 0.35, base_h, S)
    # the break: a direction on the dome, and a ragged radius round it
    bdir = Vector((math.cos(math.radians(-60)), math.sin(math.radians(-60)), 0.55)).normalized()
    noise = {}

    def broken_at(a, zf_, rad):
        key = (round(a, 3), round(zf_, 3))
        if key not in noise:
            noise[key] = rng.uniform(-0.12, 0.12)
        v = Vector((math.cos(a) * math.sqrt(max(0, 1 - zf_ * zf_)), math.sin(a) * math.sqrt(max(0, 1 - zf_ * zf_)), zf_))
        return v.angle(bdir) < rad + noise[key]

    # drum
    z_d0, z_d1 = base_h, base_h + drum_h
    K = 5
    outer = [(R, z_d0 + drum_h * i / (K - 1)) for i in range(K)]
    inner = [(R - t_drum, z_d0 + drum_h * i / (K - 1)) for i in range(K)]

    def keep_drum(i, j):
        if not broken:
            return True
        a = (j + 0.5) * math.tau / n
        zf_ = 0.05 + 0.18 * (i + 0.5) / (K - 1)
        return not broken_at(a, zf_, 0.42)

    shell_lathe(mb, outer, inner, n, keep_drum, S, smooth=False, rng=rng, rough=1.0 if broken else 0)
    # drum pilasters and cornices
    for i in range(16):
        a = (i + 0.5) * math.tau / 16
        if broken and broken_at(a, 0.18, 0.5):
            continue
        c = (R * math.cos(a), R * math.sin(a), (z_d0 + z_d1) / 2)
        box(mb, c, (0.5, 0.35, drum_h), S, rot(0, 0, math.degrees(a) + 90))
    prof = [(R - 0.1, 0), (R + 0.25, 0), (R + 0.25, 0.25), (R + 0.55, 0.45), (R + 0.55, 0.65), (R - 0.1, 0.65)]
    if not broken:
        lathe(mb, [(r, z_d1 - 0.1 + z) for r, z in prof], n, S, smooth=False, closed_profile=True)
    else:
        # the cornice survives only away from the break
        segs = []
        for j in range(n):
            a = (j + 0.5) * math.tau / n
            segs.append(not broken_at(a, 0.2, 0.55))
        j = 0
        while j < n:
            if segs[j]:
                k = j
                while k < n and segs[k]:
                    k += 1
                lathe(mb, [(r, z_d1 - 0.1 + z) for r, z in prof], k - j, S, smooth=False, closed_profile=True,
                      a0=j * math.tau / n, a1=k * math.tau / n)
                j = k
            else:
                j += 1
    # dome shell
    H = R * (1.05 if kind == "bulb" else 0.95)
    outer, inner = dome_profiles(R - 0.05, H, t_dome, kind)
    outer = [(r, z + z_d1 + 0.4) for r, z in outer]
    inner = [(r, z + z_d1 + 0.4) for r, z in inner]
    Kd = len(outer)

    def keep_dome(i, j):
        if not broken:
            return True
        a = (j + 0.5) * math.tau / n
        zf_ = 0.2 + 0.8 * (i + 0.5) / (Kd - 1)
        return not broken_at(a, zf_, 0.62)

    shell_lathe(mb, outer, inner, n, keep_dome, S, smooth=True, rng=rng, rough=1.0 if broken else 0)
    # ribs, on surviving cells only
    if ribs:
        for r_i in range(ribs):
            j = int(r_i * n / ribs)
            a = j * math.tau / n
            for i in range(Kd - 2):
                if keep_dome(i, j) and keep_dome(i, (j - 1) % n):
                    (r0, z0), (r1, z1) = outer[i], outer[i + 1]
                    p0 = Vector((r0 * math.cos(a), r0 * math.sin(a), z0))
                    p1 = Vector((r1 * math.cos(a), r1 * math.sin(a), z1))
                    cyl(mb, p0, p1, 0.16, 0.16, 5, S, caps=False)
    # lotus petals round the springing
    zs = z_d1 + 0.45
    for i in range(28):
        a = i * math.tau / 28
        if broken and broken_at(a, 0.22, 0.6):
            continue
        s = mb.mark()
        w, h = 1.05 * D / 16, 1.15 * D / 16
        prism(mb, [(-w / 2, 0), (w / 2, 0), (w * 0.5, h * 0.45), (w * 0.3, h * 0.8), (0, h), (-w * 0.3, h * 0.8),
                   (-w * 0.5, h * 0.45)], 0, 0.16, S)
        mb.transform(M4(((R + 0.12) * math.cos(a), (R + 0.12) * math.sin(a), zs), rz=math.degrees(a) - 90) @ M4(rx=84), s)
    if not broken:  # a crest of lotus petals turned down round the foot of the finial
        rt, zt_ = outer[-3]
        for i in range(14):
            a = i * math.tau / 14
            s = mb.mark()
            w, h = 0.9 * D / 16, 1.0 * D / 16
            prism(mb, [(-w / 2, 0), (w / 2, 0), (w * 0.3, h * 0.7), (0, h), (-w * 0.3, h * 0.7)], 0, 0.12, S)
            mb.transform(M4((rt * math.cos(a), rt * math.sin(a), zt_ + 0.35), rz=math.degrees(a) - 90) @ M4(rx=-150), s)
    # finial
    if not broken:
        finial(mb, outer[-1][1] - 0.3, D / 16)
    return mb.finish(name, coll)


def dome_shards(name, coll, seed=55, D=16.0):
    """Curved pieces of a fallen dome shell and a few drum blocks, to scatter on a floor."""
    rng = rng_for(seed)
    mb = MB()
    R = D / 2
    outer, inner = dome_profiles(R - 0.05, R * 1.05, 0.55, "bulb")
    n = 48
    for k in range(7):
        s = mb.mark()
        j0, i0 = rng.randrange(n), rng.randrange(2, 12)
        wj, hi = rng.randint(2, 4), rng.randint(2, 4)
        shell_lathe(mb, outer, inner, n, lambda i, j: i0 <= i < i0 + hi and j0 <= j < j0 + wj, S, smooth=True,
                    rng=rng, rough=1.0)
        a = (j0 + wj / 2) * math.tau / n
        r, z = outer[i0 + hi // 2]
        c = Vector((r * math.cos(a), r * math.sin(a), z))
        mb.transform(M4((rng.uniform(-6, 6), rng.uniform(-6, 6), 0.4)) @
                     M4(rx=rng.uniform(-60, 60), ry=rng.uniform(-40, 40), rz=rng.uniform(0, 360)) @ M4((-c.x, -c.y, -c.z)), s)
    for k in range(6):
        chamfer_block(mb, (rng.uniform(-7, 7), rng.uniform(-7, 7), 0.35), (rng.uniform(0.8, 1.6), rng.uniform(0.6, 1.0), 0.7),
                      S, rng, 0.08, 0.06, rot(rng.uniform(-15, 15), rng.uniform(-15, 15), rng.uniform(0, 180)))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def chhatri(name, coll, seed=56, w=4.2):
    """A small domed pavilion: platform, four bracketed pillars, a deep eave and a little dome."""
    mb = MB()
    hw = w / 2
    chamfer_block(mb, (0, 0, 0.4), (w + 0.6, w + 0.6, 0.8), S, None, 0.08)
    ring_moulding(mb, -hw - 0.3, -hw - 0.3, hw + 0.3, hw + 0.3, 0.8, [(0, 0), (0.1, 0), (0.1, 0.12), (0, 0.18)], S)
    ph = 3.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - 0.3), sy * (hw - 0.3)
            chamfer_block(mb, (x, y, 0.95), (0.55, 0.55, 0.3), S, None, 0.05)
            loft(mb, [[(x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), 1.1) for a in [k * math.tau / 8 for k in range(8)]],
                      [(x + 0.14 * math.cos(a), y + 0.14 * math.sin(a), 1.1 + ph) for a in [k * math.tau / 8 for k in range(8)]]], S)
            chamfer_block(mb, (x, y, 1.1 + ph + 0.15), (0.6, 0.6, 0.3), S, None, 0.05)
    zt = 1.1 + ph + 0.3
    box_mm(mb, (-hw, -hw, zt), (hw, hw, zt + 0.35), S)
    # the eave: a sloping ring of thin stone
    loft(mb, [[(-hw - 0.05, -hw - 0.05, zt + 0.3), (hw + 0.05, -hw - 0.05, zt + 0.3), (hw + 0.05, hw + 0.05, zt + 0.3),
               (-hw - 0.05, hw + 0.05, zt + 0.3)],
              [(-hw - 0.8, -hw - 0.8, zt - 0.15), (hw + 0.8, -hw - 0.8, zt - 0.15), (hw + 0.8, hw + 0.8, zt - 0.15),
               (-hw - 0.8, hw + 0.8, zt - 0.15)],
              [(-hw - 0.8, -hw - 0.8, zt - 0.25), (hw + 0.8, -hw - 0.8, zt - 0.25), (hw + 0.8, hw + 0.8, zt - 0.25),
               (-hw - 0.8, hw + 0.8, zt - 0.25)]], S, cap0=True, cap1=True)
    zd = zt + 0.35
    box_mm(mb, (-hw + 0.2, -hw + 0.2, zd), (hw - 0.2, hw - 0.2, zd + 0.5), S)
    o, _ = dome_profiles(hw - 0.3, (hw - 0.3) * 1.05, 0.2, "bulb", 12)
    lathe(mb, [(0.0, zd + 0.5)] + [(r, z + zd + 0.5) for r, z in o], 24, S)
    finial(mb, zd + 0.5 + o[-1][1] - 0.1, 0.25)
    for i in range(16):
        a = i * math.tau / 16
        s = mb.mark()
        prism(mb, [(-0.2, 0), (0.2, 0), (0.18, 0.18), (0, 0.38), (-0.18, 0.18)], 0, 0.06, S)
        mb.transform(M4(((hw - 0.27) * math.cos(a), (hw - 0.27) * math.sin(a), zd + 0.5), rz=math.degrees(a) - 90) @ M4(rx=75), s)
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- arches, columns, walls
def arch_bay(name, coll, W=4.5, H=8.0, T=1.2, spring=4.4, broken=False, seed=61):
    """One bay of a cusped arcade: half-piers each side (so bays tile edge to edge), a pointed
    multifoil arch, an arch band, base and impost mouldings, and a cornice at the top."""
    rng = rng_for(seed)
    mb = MB()
    hw = W / 2
    pw = 0.5          # half-pier width
    w = W - 2 * pw    # opening
    curve = arch_curve(w, rise=w * 0.62, pointed=0.14, cusps=5, cusp_depth=0.06, n=40)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * hw, sx * (hw - pw)))
        box_mm(mb, (x0, 0, 0), (x1, T, spring), S)
        # base and impost mouldings round the pier face
        moulding(mb, (x0, -0.0, 0), (x1, 0, 0), [(0, 0), (0.18, 0), (0.18, 0.35), (0.08, 0.45), (0, 0.5)], S)
        moulding(mb, (x0, 0, spring - 0.3), (x1, 0, spring - 0.3), [(0, 0), (0.12, 0.05), (0.18, 0.25), (0, 0.3)], S)
        # engaged colonnette on the pier face
        xc = (x0 + x1) / 2
        cyl(mb, (xc, -0.08, 0.5), (xc, -0.08, spring - 0.3), 0.16, 0.14, 8, S)
    # spandrel above the springing: a polygon with the arch cut out, extruded through the wall
    if broken:
        top = []
        n_top = 8
        for k in range(n_top + 1):
            x = hw - k * W / n_top
            base = spring + w * 0.62 + 0.35
            top.append((x, rng.uniform(base, H - 0.4) if 0 < k < n_top else rng.uniform(base + 0.5, H)))
    else:
        top = [(hw, H - 0.7), (-hw, H - 0.7)]
    poly = [(-hw, spring), (-hw + pw, spring)] + [(x, spring + z) for x, z in curve[1:-1]] + \
           [(hw - pw, spring), (hw, spring)] + top
    loft(mb, [[(x, 0, z) for x, z in poly], [(x, T, z) for x, z in poly]], S)
    # arch band following the arch on the front face
    band = [(x, 0.0, spring + z) for x, z in arch_curve(w + 0.35, rise=w * 0.62 + 0.2, pointed=0.14, n=24)]
    if broken:
        band = band[:16]
    fr = frames_planar(band, (0, 1, 0))
    sweep(mb, band, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.12, 0), (0.12, 0), (0.12, 0.12), (-0.12, 0.12)], S)
    if not broken:
        # cornice and a frieze of small rosettes
        moulding(mb, (-hw, 0, H - 0.7), (hw, 0, H - 0.7), [(0, 0), (0.15, 0), (0.15, 0.2), (0.35, 0.35), (0.45, 0.6),
                                                            (0.45, 0.7), (0, 0.7)], S)
        box_mm(mb, (-hw, 0, H - 0.7), (hw, T, H), S)
        for k in range(3):
            x = -hw + W * (k + 0.5) / 3
            if abs(x) < 0.3:
                cyl(mb, (x, 0.0, H - 1.25), (x, -0.1, H - 1.25), 0.22, 0.2, 8, S)
    else:
        for k in range(4):  # fallen pieces at its foot
            chamfer_block(mb, (rng.uniform(-hw, hw), rng.uniform(-2.5, -0.6), 0.3), (rng.uniform(0.5, 1.1), 0.6, 0.55), S,
                          rng, 0.06, 0.05, rot(rng.uniform(-20, 20), rng.uniform(-10, 10), rng.uniform(0, 180)))
    return mb.finish(name, coll)


def fallen_arch(name, coll, seed=63, span=6.0):
    """A big arch ring that has fallen and leans on a broken pier, leaving a hollow under it
    (the crate of copper in the east hall lies under one, PROP-47), with loose voussoirs about."""
    rng = rng_for(seed)
    mb = MB()
    Rr = span / 2
    s = mb.mark()
    n = 13
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        if i in (5,):
            continue  # the keystone fell out
        r_mid = Rr + 0.45
        c = (r_mid * math.cos(am), 0, r_mid * math.sin(am))
        L = Rr * (a1 - a0) * 1.08
        chamfer_block(mb, c, (0.9, 0.8, L), S, rng, 0.06, 0.03, rot(0, -math.degrees(am), 0) @ rot(0, 0, 0))
    # lean the ring back 52 degrees onto a pier stump
    mb.transform(M4((0, 0, 0)) @ M4(rx=52), s)
    chamfer_block(mb, (0, -3.4, 1.15), (1.8, 1.4, 2.3), S, rng, 0.1, 0.12)
    for k in range(4):
        chamfer_block(mb, (rng.uniform(-3, 3), rng.uniform(1, 3), 0.35), (0.9, 0.8, 1.2), S, rng, 0.06, 0.05,
                      rot(rng.uniform(-10, 10), 90, rng.uniform(0, 180)))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def _fluted(mb, z0, z1, r0, r1, flutes=16, m=S, top_jag=None, rng=None):
    rings = []
    for z, r in ((z0, r0), (z1, r1)):
        ring = []
        for k in range(flutes * 2):
            a = k * math.pi / flutes
            rr = r if k % 2 == 0 else r * 0.9
            zz = z
            if top_jag and z == z1:
                zz = z1 - rng.uniform(0, top_jag)
            ring.append((rr * math.cos(a), rr * math.sin(a), zz))
        rings.append(ring)
    loft(mb, rings, m)


def palace_column(name, coll, h=6.5, broken=False, fallen=False, seed=71):
    """A carved palace column: square plinth, moulded base, fluted shaft with a carved band, a lotus
    capital and cross brackets that carry the beams. broken: snapped half way. fallen: lying in pieces."""
    rng = rng_for(seed)
    mb = MB()

    def capital(z):
        lathe(mb, [(0.0, z), (0.38, z), (0.5, z + 0.2), (0.6, z + 0.45), (0.52, z + 0.6), (0.0, z + 0.6)], 16, S)
        chamfer_block(mb, (0, 0, z + 0.72), (1.1, 1.1, 0.25), S, None, 0.04)
        for a in (0, 90, 180, 270):
            s = mb.mark()
            prof = [(0.0, -0.3), (0.45, -0.3), (0.45, -0.15), (0.62, -0.15), (0.62, 0.0), (0.78, 0.0), (0.78, 0.15), (0.0, 0.15)]
            loft(mb, [[(x, -0.2, zz) for x, zz in prof], [(x, 0.2, zz) for x, zz in prof]], S)
            mb.transform(M4((0, 0, z + 1.07), rz=a), s)

    zs0, zs1 = 0.95, h - 1.45
    chamfer_block(mb, (0, 0, 0.2), (1.2, 1.2, 0.4), S, None, 0.05)
    lathe(mb, [(0.0, 0.4), (0.55, 0.4), (0.58, 0.5), (0.5, 0.62), (0.47, 0.7), (0.52, 0.8), (0.44, 0.95), (0.0, 0.95)], 16, S)
    if fallen:
        # the base stays; the shaft lies beside it in three drums, the capital further off
        L = (zs1 - zs0) / 3
        for k in range(3):
            s = mb.mark()
            _fluted(mb, 0, L * 0.97, 0.43 - 0.02 * k, 0.41 - 0.02 * k, 16)
            mb.transform(M4((1.2 + k * (L + 0.15), rng.uniform(-0.3, 0.3), 0.43), ry=90, rz=rng.uniform(-8, 8)), s)
        s = mb.mark()
        capital(0)
        mb.transform(M4((1.4 + 3 * L, 1.4, 0.9), rx=95, rz=30), s)
    else:
        if broken:
            hb = zs0 + (zs1 - zs0) * 0.55
            _fluted(mb, zs0, hb, 0.43, 0.41, 16, top_jag=0.5, rng=rng)
        else:
            mid = zs0 + (zs1 - zs0) * 0.45
            _fluted(mb, zs0, mid - 0.2, 0.43, 0.41, 16)
            lathe(mb, [(0.0, mid - 0.2), (0.46, mid - 0.2), (0.5, mid), (0.46, mid + 0.2), (0.0, mid + 0.2)], 16, S)
            _fluted(mb, mid + 0.2, zs1, 0.41, 0.37, 16)
            capital(zs1)
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def _chhajja(mb, x0, x1, z, depth=0.9, m=S):
    """A deep sloping stone eave on brackets (front face at y = 0)."""
    loft(mb, [[(x0, 0.05, z + 0.3), (x0, -depth, z - 0.15), (x0, -depth, z - 0.28), (x0, 0.05, z)],
              [(x1, 0.05, z + 0.3), (x1, -depth, z - 0.15), (x1, -depth, z - 0.28), (x1, 0.05, z)]], m)
    n = max(2, int((x1 - x0) / 1.1))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        prof = [(0, 0), (0, -0.7), (0.15, -0.7), (0.3, -0.45), (0.55, -0.3), (0.7, -0.05), (0.7, 0)]
        loft(mb, [[(x - 0.1, -yy, z + zz - 0.02) for yy, zz in prof], [(x + 0.1, -yy, z + zz - 0.02) for yy, zz in prof]], m)


def _merlons(mb, x0, x1, z, m=S):
    """Stepped battlement merlons along a wall top."""
    n = max(2, int((x1 - x0) / 0.9))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        box_mm(mb, (x - 0.32, 0.1, z), (x + 0.32, 0.6, z + 0.35), m)
        box_mm(mb, (x - 0.2, 0.15, z + 0.35), (x + 0.2, 0.55, z + 0.65), m)
        box_mm(mb, (x - 0.08, 0.2, z + 0.65), (x + 0.08, 0.5, z + 0.85), m)


def wall_panel(name, coll, W=4.5, H=8.0, T=1.0, kind="carved", seed=81):
    """A carved palace wall panel (front face at y = 0, facing south): plinth mouldings, a framed
    cusped niche, a frieze of rosettes, a deep eave on brackets and stepped merlons.
    kind: 'carved', 'jaali' (a stone lattice window) or 'broken' (top torn away, blocks fallen)."""
    rng = rng_for(seed)
    mb = MB()
    hw = W / 2
    plinth = [(0, 0), (0.35, 0), (0.35, 0.22), (0.25, 0.3), (0.25, 0.5), (0.15, 0.58), (0.15, 0.78), (0, 0.85)]
    if kind == "jaali":
        ox0, ox1, oz0, oz1 = -1.1, 1.1, 1.6, 4.6
        box_mm(mb, (-hw, 0, 0), (ox0, T, H - 0.6), S)
        box_mm(mb, (ox1, 0, 0), (hw, T, H - 0.6), S)
        box_mm(mb, (ox0, 0, 0), (ox1, T, oz0), S)
        box_mm(mb, (ox0, 0, oz1), (ox1, T, H - 0.6), S)
        # lattice: diagonal stone bars in the opening
        for k in range(-12, 13):
            c = k * 0.42
            for sgn in (1, -1):
                # lines x - sgn*(z - zc) = c clipped to the opening
                zc = (oz0 + oz1) / 2
                p0 = Vector((c + sgn * (oz0 - zc), T / 2, oz0))
                p1 = Vector((c + sgn * (oz1 - zc), T / 2, oz1))
                # clip in x
                for _ in range(2):
                    if p0.x < ox0:
                        t = (ox0 - p0.x) / (p1.x - p0.x)
                        p0 = p0.lerp(p1, t)
                    if p0.x > ox1:
                        t = (ox1 - p0.x) / (p1.x - p0.x)
                        p0 = p0.lerp(p1, t)
                    p0, p1 = p1, p0
                if ox0 - 1e-3 <= p0.x <= ox1 + 1e-3 and ox0 - 1e-3 <= p1.x <= ox1 + 1e-3 and (p1 - p0).length > 0.2:
                    box_between(mb, p0, p1, 0.12, 0.1, S, up=(0, 1, 0))
        frame = [(ox0 - 0.2, 0, oz0 - 0.2), (ox1 + 0.2, 0, oz0 - 0.2), (ox1 + 0.2, 0, oz1 + 0.2), (ox0 - 0.2, 0, oz1 + 0.2)]
        for a, b in zip(frame, frame[1:] + frame[:1]):
            box_between(mb, (a[0], -0.08, a[2]), (b[0], -0.08, b[2]), 0.18, 0.2, S, up=(0, -1, 0))
    elif kind == "broken":
        n = 10
        tops = []
        for k in range(n + 1):
            x = k / n
            tops.append(max(1.4, H * (0.85 - 0.55 * x) - rng.uniform(0, 1.6)))
        wall_profile(mb, (-hw, T / 2), (hw, T / 2), T, 0, tops, S)
    else:
        box_mm(mb, (-hw, 0, 0), (hw, T, H - 0.6), S)
    moulding(mb, (-hw, 0, 0), (hw, 0, 0), plinth, S)
    if kind == "carved" or kind == "broken":
        # framed cusped niche
        nw, nz0, nz1 = 1.8, 1.4, 4.4
        curve = arch_curve(nw, rise=0.9, pointed=0.12, cusps=3, cusp_depth=0.06, n=20)
        path = [(-nw / 2, 0, nz0), (-nw / 2, 0, nz1)] + [(x, 0, nz1 + z) for x, z in curve[1:-1]] + \
               [(nw / 2, 0, nz1), (nw / 2, 0, nz0)]
        if kind == "broken":
            def top_at(x):
                f = (x + hw) / W * 10
                k = min(9, max(0, int(f)))
                return tops[k] + (tops[k + 1] - tops[k]) * (f - k)
            keep = []
            for p in path:
                if p[2] > top_at(p[0]) - 0.25:
                    break
                keep.append(p)
            path = keep
        if len(path) >= 2:
            fr = frames_planar(path, (0, 1, 0))
            sweep(mb, path, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.14, 0), (0.14, 0), (0.14, 0.16), (-0.14, 0.16)], S)
        if kind == "carved":
            # a carved pot of lotus in the niche, a relief on the back
            lathe(mb, [(0.0, nz0 + 0.0), (0.3, nz0), (0.42, nz0 + 0.35), (0.3, nz0 + 0.7), (0.15, nz0 + 0.8), (0.0, nz0 + 0.8)],
                  12, S, a0=math.pi, a1=math.tau, center=(0, 0.0, 0))
            box_mm(mb, (-nw / 2 + 0.1, 0.0, nz0 - 0.4), (nw / 2 - 0.1, 0.05, nz0 - 0.1), S)
    if kind != "broken":
        # frieze of rosettes, eave and merlons
        zf = H - 2.1
        box_mm(mb, (-hw, -0.12, zf - 0.35), (hw, 0, zf + 0.35), S)
        for k in range(int(W / 0.75)):
            x = -hw + (k + 0.5) * W / int(W / 0.75)
            cyl(mb, (x, -0.12, zf), (x, -0.24, zf), 0.24, 0.2, 8, S)
            cyl(mb, (x, -0.24, zf), (x, -0.3, zf), 0.1, 0.08, 6, S)
        _chhajja(mb, -hw, hw, H - 1.3)
        box_mm(mb, (-hw, 0, H - 1.0), (hw, T, H - 0.6), S)
        _merlons(mb, -hw, hw, H - 0.6)
    else:
        for k in range(6):
            chamfer_block(mb, (rng.uniform(-hw, hw), rng.uniform(-2.8, -0.6), 0.3), (rng.uniform(0.6, 1.2), 0.6, 0.55), S,
                          rng, 0.06, 0.06, rot(rng.uniform(-15, 15), rng.uniform(-10, 10), rng.uniform(0, 180)))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def portal(name, coll, W=10.0, H=12.0, T=1.6, seed=85):
    """A grand doorway: a cusped arch 4.4 m wide and 7.6 m high in a carved wall, with stepped jamb
    mouldings, flanking pilasters, an eave and merlons. The dark east hall doorway (Chapter 2)."""
    mb = MB()
    hw = W / 2
    ow, spring = 4.4, 4.8
    rise = ow * 0.64
    curve = arch_curve(ow, rise=rise, pointed=0.14, cusps=5, cusp_depth=0.05, n=40)
    box_mm(mb, (-hw, 0, 0), (-ow / 2, T, spring), S)
    box_mm(mb, (ow / 2, 0, 0), (hw, T, spring), S)
    poly = [(-hw, spring), (-ow / 2, spring)] + [(x, spring + z) for x, z in curve[1:-1]] + \
           [(ow / 2, spring), (hw, spring), (hw, H - 1.0), (-hw, H - 1.0)]
    loft(mb, [[(x, 0, z) for x, z in poly], [(x, T, z) for x, z in poly]], S)
    # three stepped frames round the opening
    for k, off in enumerate((0.25, 0.6, 0.95)):
        c = arch_curve(ow + 2 * off, rise=rise + off, pointed=0.14, n=28)
        path = [(-(ow / 2 + off), 0, 0), (-(ow / 2 + off), 0, spring)] + [(x, 0, spring + z) for x, z in c[1:-1]] + \
               [(ow / 2 + off, 0, spring), (ow / 2 + off, 0, 0)]
        fr = frames_planar(path, (0, 1, 0))
        d = 0.35 - k * 0.1
        sweep(mb, path, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.17, 0), (0.17, 0), (0.17, d), (-0.17, d)], S)
    for sx in (-1, 1):
        x = sx * (hw - 0.6)
        box_mm(mb, (x - 0.45, -0.3, 0), (x + 0.45, 0, H - 1.3), S)
        moulding(mb, (x - 0.45, -0.3, 0), (x + 0.45, -0.3, 0), [(0, 0), (0.2, 0), (0.2, 0.4), (0, 0.6)], S)
    moulding(mb, (-hw, 0, 0), (hw, 0, 0), [(0, 0), (0.35, 0), (0.35, 0.22), (0.25, 0.3), (0.25, 0.5), (0, 0.6)], S)
    _chhajja(mb, -hw, hw, H - 1.3, 1.1)
    box_mm(mb, (-hw, 0, H - 1.0), (hw, T, H - 0.6), S)
    _merlons(mb, -hw, hw, H - 0.6)
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- floors, steps, balcony
def _fish(cx, cy, L, ang, n=10):
    """A stylised fish outline for the mosaic: body and tail, length L, heading ang (radians)."""
    upper = [(L * 0.5 * math.cos(math.pi * k / n), L * 0.2 * math.sin(math.pi * k / n)) for k in range(n)]
    tail = [(-L * 0.45, L * 0.05), (-L * 0.65, L * 0.22), (-L * 0.58, 0.0), (-L * 0.65, -L * 0.22), (-L * 0.45, -L * 0.05)]
    lower = [(L * 0.5 * math.cos(math.pi + math.pi * k / n), L * 0.2 * math.sin(math.pi + math.pi * k / n)) for k in range(1, n)]
    pts = upper + tail + lower
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def hall_floor(name, coll, Sz=8.0, T=0.5, broken=False, seed=91):
    """An 8 x 8 m hall floor slab with a mosaic of sea creatures: a blue border, a gold roundel
    with a wave ring, and fish swimming round it. broken: a corner has fallen through, ragged."""
    rng = rng_for(seed)
    mb = MB()
    h = Sz / 2
    cs = 1.0
    n = int(Sz / cs)
    hole = set()
    if broken:
        for i in range(n):
            for j in range(n):
                cx, cy = -h + (i + 0.5) * cs, -h + (j + 0.5) * cs
                if (cx - 2.6) ** 2 + (cy - 2.2) ** 2 < 5.0 + rng.uniform(-1.5, 1.5):
                    hole.add((i, j))
    grid_slab(mb, -h, -h, cs, n, n, T, T, lambda i, j: (i, j) not in hole, rng, S, depth=0.35)

    def alive(x, y):
        i, j = int((x + h) / cs), int((y + h) / cs)
        return (i, j) not in hole

    def inlay(poly, m, z=T + 0.012):
        if all(alive(x, y) for x, y in poly):
            prism(mb, poly, T, z, m)

    # border strips, broken into tiles so holes can take them out
    for k in range(int(Sz)):
        a = -h + 0.3 + k * (Sz - 0.6) / int(Sz)
        b = a + (Sz - 0.6) / int(Sz) - 0.04
        for side in (-1, 1):
            inlay([(a, side * (h - 0.3)), (b, side * (h - 0.3)), (b, side * (h - 0.7)), (a, side * (h - 0.7))][::side], "MosaicBlue")
            inlay([(side * (h - 0.3), a), (side * (h - 0.7), a), (side * (h - 0.7), b), (side * (h - 0.3), b)][::side], "MosaicBlue")
    # roundel and wave ring
    ring = 28
    for k in range(ring):
        a0, a1 = k * math.tau / ring, (k + 0.9) * math.tau / ring
        for r0, r1, m in ((1.2, 1.5, "MosaicGold"), (2.6, 2.75, "MosaicGold")):
            inlay([(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
                   (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))], m)
    inlay([(0.9 * math.cos(k * math.tau / 16), 0.9 * math.sin(k * math.tau / 16)) for k in range(16)], "MosaicBlue")
    for k in range(6):  # fish swimming round
        a = k * math.tau / 6
        inlay(_fish(2.05 * math.cos(a), 2.05 * math.sin(a), 1.0, a + math.pi / 2), "MosaicBlue" if k % 2 else "MosaicGold")
    for k in range(4):  # bigger creatures in the corners
        a = math.pi / 4 + k * math.pi / 2
        inlay(_fish(3.0 * math.cos(a) * 0.95, 3.0 * math.sin(a) * 0.95, 1.4, a + math.pi * 0.75), "MosaicGold")
    if broken:  # a piece of the floor tipped into the hole
        s = mb.mark()
        broken_slab(mb, 2.2, 1.6, T, "NSEW", rng, 0, m=S, depth=0.3, bars=False)
        mb.transform(M4((2.6, 2.0, -0.6)) @ M4(rx=-35, ry=20), s)
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -min(0.0, zmin) if broken else 0)))
    return mb.finish(name, coll)


def steps(name, coll, W=8.0, n=6, rise=0.2, going=0.45, broken=False, seed=95):
    """A flight of wide palace steps between carved cheek walls with newel posts.
    Rising to the north; pivot at the foot of the first step."""
    rng = rng_for(seed)
    mb = MB()
    hw = W / 2
    for i in range(n):
        if broken and i in (2,) :
            continue
        c = (0, i * going + going / 2, (i + 1) * rise / 2)
        sz = (W, going + 0.04, (i + 1) * rise)
        R = None
        if broken and rng.random() < 0.5:
            R = rot(rng.uniform(-3, 3), rng.uniform(-2, 2), rng.uniform(-2, 2))
        chamfer_block(mb, c, sz, S, rng if broken else None, 0.03, 0.02 if broken else 0, R)
    chamfer_block(mb, (0, n * going + 1.0, n * rise / 2), (W, 2.0, n * rise), S, None, 0.03)
    if broken:  # the missing step in pieces at the foot
        for k in range(3):
            chamfer_block(mb, (rng.uniform(-3, 3), rng.uniform(-1.6, -0.4), 0.15), (rng.uniform(0.8, 2.0), 0.45, 0.3), S, rng,
                          0.03, 0.03, rot(rng.uniform(-10, 10), rng.uniform(-10, 10), rng.uniform(-30, 30)))
    for sx in (-1, 1):
        x = sx * (hw + 0.35)
        top = n * rise + 0.75
        prof = [(-0.2, 0), (n * going + 2.0, 0), (n * going + 2.0, top), (n * going, top), (0, 0.75), (-0.2, 0.75)]
        if broken and sx > 0:
            prof = [(-0.2, 0), (n * going * 0.6, 0), (n * going * 0.5, 0.6), (n * going * 0.3, 0.9), (0, 0.6), (-0.2, 0.6)]
        loft(mb, [[(x - 0.35, y, z) for y, z in prof], [(x + 0.35, y, z) for y, z in prof]], S)
        if not (broken and sx > 0):
            chamfer_block(mb, (x, -0.1, 0.6), (0.9, 0.9, 1.2), S, None, 0.06)
            lathe(mb, [(0.0, 1.2), (0.3, 1.2), (0.38, 1.4), (0.22, 1.6), (0.28, 1.75), (0.0, 1.95)], 12, S, center=(x, -0.1, 0))
    return mb.finish(name, coll)


def balcony(name, coll, seed=97):
    """A projecting carved balcony (jharokha): corbels under a three-sided floor, a pierced parapet,
    two slim pillars, a deep eave and a little half-dome. Back face at y = 0 against the wall."""
    mb = MB()
    w, d = 3.0, 1.3
    hw = w / 2
    zf = 1.4
    floor = [(-hw, 0), (hw, 0), (hw, -d * 0.6), (hw * 0.55, -d), (-hw * 0.55, -d), (-hw, -d * 0.6)]
    prism(mb, floor, zf - 0.25, zf, S)
    for k, x in enumerate((-hw + 0.3, 0, hw - 0.3)):
        prof = [(0, 0), (0, -0.25), (0.25, -0.25), (0.45, -0.55), (0.75, -0.75), (0.85, -1.2), (0.0, -1.4)]
        loft(mb, [[(x - 0.18, -yy, zf + zz) for yy, zz in prof], [(x + 0.18, -yy, zf + zz) for yy, zz in prof]], S)
    # parapet: a low pierced band of little posts between two rails
    edges = list(zip(floor[1:], floor[2:] + floor[:1]))[:-1]
    for (ax, ay), (bx, by) in edges:
        L = math.hypot(bx - ax, by - ay)
        box_between(mb, (ax, ay, zf + 0.1), (bx, by, zf + 0.1), 0.18, 0.2, S)
        box_between(mb, (ax, ay, zf + 0.85), (bx, by, zf + 0.85), 0.2, 0.12, S)
        for k in range(max(2, int(L / 0.25))):
            t = (k + 0.5) / max(2, int(L / 0.25))
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            cyl(mb, (x, y, zf + 0.2), (x, y, zf + 0.8), 0.04, 0.04, 6, S)
    for x in (-hw * 0.55 + 0.12, hw * 0.55 - 0.12):
        cyl(mb, (x, -d + 0.12, zf + 0.9), (x, -d + 0.12, zf + 2.6), 0.09, 0.08, 8, S)
    zt = zf + 2.6
    prism(mb, [(x * 1.25, y * 1.4 if y < 0 else 0) for x, y in floor], zt, zt + 0.15, S)
    loft(mb, [[(x * 1.25, y * 1.4, zt + 0.15) for x, y in floor], [(x * 1.45, (y * 1.7 - 0.05) if y < 0 else 0, zt - 0.2) for x, y in floor]], S)
    o, _ = dome_profiles(hw * 0.85, hw * 0.95, 0.15, "bulb", 10)
    lathe(mb, [(0.0, zt + 0.15)] + [(r, z + zt + 0.15) for r, z in o], 16, S, a0=math.pi, a1=math.tau)
    finial(mb, zt + 0.15 + o[-1][1] - 0.05, 0.18)
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- the family
def build(coll):
    P = "KIT_UW_Palace_"
    out = []

    def add(o, sheet, note):
        out.append((o, sheet, note))

    add(dome(P + "Dome_A_Whole", coll), "palace", "Ribbed dome on its drum, 16 m across")
    add(dome(P + "Dome_B_Broken", coll, broken=True, seed=52), "palace", "Broken open like an egg")
    add(dome(P + "Dome_C_Great", coll, D=24.0, drum_h=6.0, ribs=0, kind="plain", seed=53), "palace", "Plain great dome, 24 m")
    add(chhatri(P + "Chhatri_A", coll), "palace", "Small domed pavilion")
    add(dome_shards(P + "Rubble_DomeShards_A", coll), "palace", "Fallen dome shell pieces")
    add(arch_bay(P + "Arch_A", coll), "palace", "Cusped arcade bay, tiles at 4.5 m")
    add(arch_bay(P + "Arch_B_Broken", coll, broken=True, seed=62), "palace", "Top torn away")
    add(fallen_arch(P + "Arch_C_Fallen", coll), "palace", "Fallen arch ring (the crate's hollow)")
    add(palace_column(P + "Column_A", coll), "palace", "Carved column, 6.5 m")
    add(palace_column(P + "Column_B_Snapped", coll, broken=True, seed=72), "palace", "Snapped shaft")
    add(palace_column(P + "Column_C_Fallen", coll, fallen=True, seed=73), "palace", "Lying in pieces")
    add(wall_panel(P + "WallPanel_A_Carved", coll), "palace", "Carved panel with niche, 4.5 m")
    add(wall_panel(P + "WallPanel_B_Jaali", coll, kind="jaali", seed=82), "palace", "Stone lattice window")
    add(wall_panel(P + "WallPanel_C_Broken", coll, kind="broken", seed=83), "palace", "Top torn away")
    add(portal(P + "Portal_A", coll), "palace", "The east hall doorway")
    add(hall_floor(P + "HallFloor_A_Mosaic", coll), "palace", "8 m floor with sea-creature mosaic")
    add(hall_floor(P + "HallFloor_B_Broken", coll, broken=True, seed=92), "palace", "Corner fallen through")
    add(steps(P + "Steps_A", coll), "palace", "Wide palace steps, 8 m")
    add(steps(P + "Steps_B_Broken", coll, broken=True, seed=96), "palace", "Steps shifted, cheek wall broken")
    add(balcony(P + "Balcony_A", coll), "palace", "Carved balcony (jharokha)")
    return out

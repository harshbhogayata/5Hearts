"""Underwater kit, family 2: the old palace (the second layer of drowned history).

Older and deeper than the towers, in Jaladhi's own style, shaped by water (rulebook, "Each world's
giant", decided 20 December 2026; never Mughal): low domes ribbed like scallop and nautilus shells
with an open eye at the top, smooth rounded arches, ribbed columns that flare at the top, screens
carved as rolling waves, wave-carved friezes and parapets, curved balconies, and mosaic floors of
sea creatures. All in one pale carved stone, with mosaic inlays.
"""
import math

from mathutils import Vector

from uw_geom import (MB, arch_curve, box_mm, broken_slab, chamfer_block, frames_planar, grid_slab, lathe, loft,
                     moulding, prism, reed, rng_for, rot, shell_lathe, sweep, tube, wave_band, wave_crest, wave_line, M4)
from uw_modern import wall_profile

S = "PalaceStone"


# ---------------------------------------------------------------------------- shared carving
def _runs(n, ok):
    """Runs (j0, j1) of consecutive segments j in 0..n-1 where ok(j) holds."""
    out, j = [], 0
    while j < n:
        if ok(j):
            k = j
            while k < n and ok(k):
                k += 1
            out.append((j, k))
            j = k
        else:
            j += 1
    return out


def _turned(mb, prof, n, runs, m=S, smooth=False):
    """A closed-profile moulding turned round Z, over the given runs of segments only."""
    for j0, j1 in runs:
        if j0 == 0 and j1 == n:
            lathe(mb, prof, n, m, smooth=smooth, closed_profile=True)
        else:
            lathe(mb, prof, j1 - j0, m, smooth=smooth, closed_profile=True, a0=j0 * math.tau / n, a1=j1 * math.tau / n)


def wave_ring(mb, R, z, amp, waves, r, runs=None, n=48, per=8, m=S):
    """A round moulding of rolling waves round a drum or beam of radius R at height z: a stone rope
    that rises and falls `waves` times in a turn. runs: only over these runs of n segments."""
    runs = runs or [(0, n)]
    for j0, j1 in runs:
        a0, a1 = j0 * math.tau / n, j1 * math.tau / n
        steps = max(2, int(waves * per * (a1 - a0) / math.tau))
        pts = []
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((R * math.cos(a), R * math.sin(a), z + amp * math.sin(waves * a)))
        tube(mb, pts, r, 6, m)


def scallop(mb, cx, z, r, ribs=9, y=0.0, depth=0.12, m=S):
    """A carved scallop shell on a wall face (front at y, facing -Y), its hinge at (cx, z) and its
    ribs fanning upward to a round rim of radius r: for niche heads and over doorways."""
    n = 24
    half = [(cx + r * math.cos(math.pi * k / n), z + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    loft(mb, [[(x, y + 0.02, zz) for x, zz in half + [(cx, z)]], [(x, y - depth * 0.4, zz) for x, zz in half + [(cx, z)]]], m)
    for k in range(ribs):
        a = math.pi * (k + 0.5) / ribs
        p1 = (cx + r * 0.97 * math.cos(a), y - depth * 0.4, z + r * 0.97 * math.sin(a))
        tube(mb, [(cx, y - depth * 0.4, z), p1], lambda i: (0.02, r * 0.09)[i], 6, m)
    box_mm(mb, (cx - r * 0.28, y - depth * 0.6, z - r * 0.08), (cx + r * 0.28, y, z + r * 0.06), m)   # the hinge


def _ribbed_loft(mb, x, y, secs, ribs, m=S, jag=0.0, rng=None):
    """A ribbed round shaft through (z, radius) sections at (x, y): rounded ribs, narrow grooves.
    jag drops the top ring's points by random amounts up to jag (a snapped top)."""
    N = ribs * 4
    if jag and rng:   # a ragged break: a slanting, uneven line with a little chipping
        p1, p2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
        drops = [jag * (0.5 + 0.35 * math.sin(k * math.tau / N + p1) + 0.15 * math.sin(2 * k * math.tau / N + p2))
                 + rng.uniform(0, jag * 0.12) for k in range(N)]
    rings = []
    for si, (z, rr) in enumerate(secs):
        ring = []
        for k in range(N):
            a = k * math.tau / N
            rad = rr * (1 + 0.12 * (reed(a, ribs) - 0.5))
            zz = z - (drops[k] if jag and rng and si == len(secs) - 1 else 0.0)
            ring.append((x + rad * math.cos(a), y + rad * math.sin(a), zz))
        rings.append(ring)
    loft(mb, rings, m, smooth=True)


def ribbed_column(mb, x, y, z0, h, r, ribs=12, flare=0.55, cap=True, snap=None, rng=None, top_only=False, m=S):
    """A round ribbed shaft at (x, y) standing from z0, h tall (cap included) and r in radius: rounded
    ribs with narrow grooves, a slight taper, then a gentle flare at the top like a shell opening,
    under a round rolled cap. snap: break it off at that fraction of the shaft, ragged, with no flare
    and no cap. top_only: only the flared top and its cap (a piece that has fallen off). Returns the
    top of the shaft."""
    cap_h = 0.12 + r * 0.35 if cap else 0.0
    top = z0 + h - cap_h
    zf = z0 + (top - z0) * 0.78                 # where the flare begins
    rf = r * 0.94
    flare_secs = [(zf + (top - zf) * k / 6, rf * (1 + flare * (k / 6) ** 2)) for k in range(7)]
    if snap is not None:
        zb = z0 + (zf - z0) * snap
        _ribbed_loft(mb, x, y, [(z0, r), (zb, r - (r - rf) * snap)], ribs, m, jag=r * 1.2, rng=rng)
        return zb
    _ribbed_loft(mb, x, y, flare_secs if top_only else [(z0, r)] + flare_secs, ribs, m)
    if cap:
        rt = rf * (1 + flare)
        lathe(mb, [(0.0, top), (rt + 0.04, top), (rt + 0.1, top + cap_h * 0.3), (rt + 0.08, top + cap_h * 0.75),
                   (rt - 0.02, top + cap_h), (0.0, top + cap_h)], 24, m, smooth=False, center=(x, y, 0))
    return top


# ---------------------------------------------------------------------------- domes
def shell_profiles(R, H, t, eye, K=16):
    """Outer and inner (r, z) profiles of a low shell dome springing at z = 0: radius R, height H
    (about half of R), thickness t, and an open eye of radius `eye` at the top. One smooth curve,
    with no swell and no point."""
    top = math.acos(min(0.95, eye / R))
    outer, inner = [], []
    for i in range(K):
        phi = top * i / (K - 1)
        outer.append((R * math.cos(phi), H * math.sin(phi)))
        inner.append(((R - t) * math.cos(phi), max(0.05, H - t) * math.sin(phi)))
    return outer, inner


def shell_ribs(outer, R, H, ribs, amp, twist=0.0):
    """A bump function for shell_lathe that carves a dome into ribs like a scallop shell: rounded
    ridges and narrow grooves fanning out from the eye, deepest at the foot and fading towards the
    eye. twist (radians) turns the ribs as they rise, into a slow nautilus spiral."""
    K = len(outer)

    def bump(i, a):
        r, z = outer[i]
        phi = math.atan2(z / H, r / R)
        nx, nz = H * math.cos(phi), R * math.sin(phi)      # the surface normal of the profile
        L = math.hypot(nx, nz)
        d = amp * (r / R) ** 0.8 * reed(a - twist * i / (K - 1), ribs)
        return d * nx / L, d * nz / L
    return bump


def dome(name, coll, D=16.0, drum_h=2.6, broken=False, seed=51, ribs=26, twist=0.0, rib_amp=0.024, rise=0.5):
    """A palace dome, low and wide like a shell: an octagonal ring base that sits on walls or arches,
    a short drum with round ribs, a band of rolling waves and a rolled cornice, then the shell, its
    height `rise` times its radius, carved into ribs like a scallop shell (twist turns them into a
    nautilus spiral), with an open eye at the top ringed by a plain moulding. No finial. Hollow, so
    the hall below shows through a broken one. broken: torn open on one side like an egg."""
    rng = rng_for(seed)
    mb = MB()
    R = D / 2
    k = D / 16
    t_drum, t_dome = 0.8, 0.55
    base_h = 1.6
    n = max(48, ribs * 4)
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

    def seg_ok(zf_, rad):
        return lambda j: not (broken and broken_at((j + 0.5) * math.tau / n, zf_, rad))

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
    # round ribs up the drum, a band of rolling waves and a rolled cornice
    zw = z_d1 - 0.75
    for i in range(16):
        a = (i + 0.5) * math.tau / 16
        if broken and broken_at(a, 0.15, 0.5):
            continue
        lathe(mb, [(0.0, z_d0), (0.22, z_d0), (0.22, zw - 0.1), (0.0, zw - 0.1)], 8, S,
              center=(R * math.cos(a), R * math.sin(a), 0))
    wave_ring(mb, R + 0.1, zw, 0.16 * k, 12, 0.13 * k, _runs(n, seg_ok(0.2, 0.55)), n)
    prof = [(R - 0.1, 0), (R + 0.2, 0), (R + 0.42, 0.12), (R + 0.56, 0.32), (R + 0.56, 0.5), (R + 0.4, 0.65), (R - 0.1, 0.65)]
    _turned(mb, [(r, z_d1 - 0.1 + z) for r, z in prof], n, _runs(n, seg_ok(0.2, 0.55)))
    # the shell
    H = R * rise
    eye = 0.15 * R
    z_s = z_d1 + 0.4
    outer, inner = shell_profiles(R - 0.05, H, t_dome, eye)
    bump = shell_ribs(outer, R - 0.05, H, ribs, rib_amp * D, twist) if ribs else None
    outer = [(r, z + z_s) for r, z in outer]
    inner = [(r, z + z_s) for r, z in inner]
    Kd = len(outer)

    def keep_dome(i, j):
        if not broken:
            return True
        a = (j + 0.5) * math.tau / n
        zf_ = 0.2 + 0.8 * (i + 0.5) / (Kd - 1)
        return not broken_at(a, zf_, 0.62)

    shell_lathe(mb, outer, inner, n, keep_dome, S, smooth=True, rng=rng, rough=1.0 if broken else 0, bump=bump)
    # the open eye, ringed by a plain rolled moulding
    re_, ze = outer[-1]
    ring = [(re_ - 0.3 * k, ze - 0.3 * k), (re_ + 0.3 * k, ze - 0.4 * k), (re_ + 0.55 * k, ze - 0.12 * k),
            (re_ + 0.5 * k, ze + 0.18 * k), (re_ + 0.2 * k, ze + 0.3 * k), (re_ - 0.3 * k, ze + 0.22 * k)]
    _turned(mb, ring, n, _runs(n, lambda j: keep_dome(Kd - 2, j)))
    return mb.finish(name, coll)


def dome_shards(name, coll, seed=55, D=16.0):
    """Curved, ribbed pieces of a fallen shell dome and a few drum blocks, to scatter on a floor."""
    rng = rng_for(seed)
    mb = MB()
    R = D / 2
    outer, inner = shell_profiles(R - 0.05, R * 0.5, 0.55, 0.15 * R)
    bump = shell_ribs(outer, R - 0.05, R * 0.5, 16, 0.035 * D)
    n = 64
    for k in range(7):
        s = mb.mark()
        j0, i0 = rng.randrange(n), rng.randrange(1, 10)
        wj, hi = rng.randint(3, 6), rng.randint(2, 4)
        shell_lathe(mb, outer, inner, n, lambda i, j: i0 <= i < i0 + hi and j0 <= j < j0 + wj, S, smooth=True,
                    rng=rng, rough=1.0, bump=bump)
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


def pavilion(name, coll, seed=56, D=5.0):
    """A small open pavilion: a round stepped platform, four ribbed columns that flare at the top, a
    round beam carved with rolling waves, and a low scallop-shell dome with an open eye. No finial."""
    mb = MB()
    R = D / 2
    lathe(mb, [(0.0, 0.0), (R + 0.6, 0.0), (R + 0.6, 0.35), (R + 0.25, 0.35), (R + 0.25, 0.7), (0.0, 0.7)], 48, S, smooth=False)
    Rc = R - 0.35
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        ribbed_column(mb, Rc * math.cos(a), Rc * math.sin(a), 0.7, 3.0, 0.2, ribs=10, flare=0.6)
    zt = 3.7
    _turned(mb, [(Rc - 0.45, zt), (Rc + 0.45, zt), (Rc + 0.55, zt + 0.15), (Rc + 0.55, zt + 0.4), (Rc + 0.42, zt + 0.55),
                 (Rc - 0.45, zt + 0.55)], 48, [(0, 48)])
    wave_ring(mb, Rc + 0.56, zt + 0.27, 0.08, 8, 0.07)
    Rd = Rc + 0.4
    Hd = Rd * 0.5
    outer, inner = shell_profiles(Rd, Hd, 0.18, 0.2 * Rd, K=12)
    bump = shell_ribs(outer, Rd, Hd, 12, 0.11)
    z_s = zt + 0.5
    shell_lathe(mb, [(r, z + z_s) for r, z in outer], [(r, z + z_s) for r, z in inner], 48, lambda i, j: True, S,
                smooth=True, bump=bump)
    re_, ze = outer[-1]
    ze += z_s
    _turned(mb, [(re_ - 0.08, ze - 0.08), (re_ + 0.1, ze - 0.12), (re_ + 0.18, ze), (re_ + 0.12, ze + 0.1),
                 (re_ - 0.08, ze + 0.08)], 48, [(0, 48)])
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- arches, columns, walls
def _rolled_cornice(mb, x0, x1, z, proj=0.5, h=0.6, m=S):
    """A rolled cornice along the front face (y = 0): a smooth stone roll, like the lip of a wave,
    projecting proj and h tall."""
    s, t = proj / 0.5, h / 0.6
    moulding(mb, (x0, 0, z), (x1, 0, z), [(0, 0), (0.1 * s, 0), (0.3 * s, 0.1 * t), (0.45 * s, 0.25 * t), (0.5 * s, 0.4 * t),
                                          (0.42 * s, 0.53 * t), (0.25 * s, 0.6 * t), (0, 0.6 * t)], m)


def _wave_frieze(mb, x0, x1, z, m=S, h=0.6):
    """A frieze strip on the front face (y = 0) carrying a ribbon of rolling waves, h tall."""
    box_mm(mb, (x0, -0.1, z - h / 2), (x1, 0, z + h / 2), m)
    wave_band(mb, (x0, 0), (x1, 0), z, h * 0.22, 1.1, h * 0.28, 0.12, m, off=-0.1, fade=0.15)


def arch_bay(name, coll, W=4.5, H=8.0, T=1.2, spring=4.4, broken=False, seed=61):
    """One bay of an arcade: half-piers each side (so bays tile edge to edge), a smooth rounded arch
    whose shoulders narrow slightly towards a parabola, an arch band, ribbed colonnettes on the pier
    faces, base and impost mouldings, and at the top a ribbon of rolling waves under a rolled cornice."""
    rng = rng_for(seed)
    mb = MB()
    hw = W / 2
    pw = 0.5          # half-pier width
    w = W - 2 * pw    # opening
    rise = w * 0.66
    curve = arch_curve(w, rise=rise, parabolic=0.35, n=32)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * hw, sx * (hw - pw)))
        box_mm(mb, (x0, 0, 0), (x1, T, spring), S)
        # base and impost mouldings round the pier face
        moulding(mb, (x0, -0.0, 0), (x1, 0, 0), [(0, 0), (0.18, 0), (0.18, 0.35), (0.08, 0.45), (0, 0.5)], S)
        moulding(mb, (x0, 0, spring - 0.3), (x1, 0, spring - 0.3), [(0, 0), (0.12, 0.05), (0.18, 0.25), (0, 0.3)], S)
        # ribbed colonnette on the pier face
        ribbed_column(mb, (x0 + x1) / 2, -0.06, 0.5, spring - 0.8, 0.14, ribs=8, flare=0.5, cap=False)
    # spandrel above the springing: a polygon with the arch cut out, extruded through the wall
    if broken:
        top = []
        n_top = 8
        for k in range(n_top + 1):
            x = hw - k * W / n_top
            base = spring + rise + 0.35
            top.append((x, rng.uniform(base, H - 0.4) if 0 < k < n_top else rng.uniform(base + 0.5, H)))
    else:
        top = [(hw, H - 0.7), (-hw, H - 0.7)]
    poly = [(-hw, spring), (-hw + pw, spring)] + [(x, spring + z) for x, z in curve[1:-1]] + \
           [(hw - pw, spring), (hw, spring)] + top
    loft(mb, [[(x, 0, z) for x, z in poly], [(x, T, z) for x, z in poly]], S)
    # arch band following the arch on the front face
    band = [(x, 0.0, spring + z) for x, z in arch_curve(w + 0.35, rise=rise + 0.18, parabolic=0.35, n=24)]
    if broken:
        band = band[:16]
    fr = frames_planar(band, (0, 1, 0))
    sweep(mb, band, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.12, 0), (0.12, 0), (0.12, 0.12), (-0.12, 0.12)], S)
    if not broken:
        box_mm(mb, (-hw, 0, H - 0.7), (hw, T, H), S)
        wave_band(mb, (-hw, 0), (hw, 0), H - 0.53, 0.05, 1.1, 0.13, 0.1, S, fade=0.12)
        _rolled_cornice(mb, -hw, hw, H - 0.36, 0.3, 0.36)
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


def palace_column(name, coll, h=6.5, broken=False, fallen=False, seed=71):
    """A carved palace column: a round moulded base, a ribbed shaft with a band of rolling waves half
    way up, flaring gently at the top under a round rolled cap (no brackets). broken: snapped half
    way. fallen: lying in pieces."""
    rng = rng_for(seed)
    mb = MB()
    r = 0.42
    zb = 0.7
    lathe(mb, [(0.0, 0.0), (0.62, 0.0), (0.62, 0.28), (0.56, 0.34), (0.5, 0.42), (0.55, 0.52), (0.47, 0.62), (0.44, zb),
               (0.0, zb)], 24, S, smooth=False)
    if fallen:
        # the base stays; the shaft lies beside it in three drums, the flared top further off
        L = (h - zb) * 0.7 / 3
        for k in range(3):
            s = mb.mark()
            rr = r - 0.008 * k
            _ribbed_loft(mb, 0, 0, [(0, rr), (L * 0.97, rr - 0.008)], 12)
            mb.transform(M4((1.2 + k * (L + 0.15), rng.uniform(-0.3, 0.3), rr), ry=90, rz=rng.uniform(-8, 8)), s)
        s = mb.mark()
        ribbed_column(mb, 0, 0, 0, h - zb, r, top_only=True)
        zf = (h - zb - (0.12 + r * 0.35)) * 0.78
        mb.transform(M4((1.8 + 3 * L, 1.6, 0.68), rx=96, rz=30) @ M4((0, 0, -zf)), s)
    else:
        if broken:
            ribbed_column(mb, 0, 0, zb, h - zb, r, snap=0.55, rng=rng)
        else:
            ribbed_column(mb, 0, 0, zb, h - zb, r)
            wave_ring(mb, r * 1.06 + 0.02, zb + (h - zb) * 0.38, 0.06, 6, 0.05, n=24)
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def _top_of_wall(mb, x0, x1, H, T, m=S):
    """The top of a palace wall (front face at y = 0): a frieze of rolling waves, a rolled cornice and
    a parapet of breaking waves rolling out from the middle. The parapet stands from H - 0.6 to H + 0.2."""
    _wave_frieze(mb, x0, x1, H - 2.1)
    _rolled_cornice(mb, x0, x1, H - 1.3)
    xm = (x0 + x1) / 2
    for xe in (x0, x1):
        wave_crest(mb, (xm, 0.35), (xe, 0.35), H - 0.6, 0.75, 2.4, 0.5, m)


def wall_panel(name, coll, W=4.5, H=8.0, T=1.0, kind="carved", seed=81):
    """A carved palace wall panel (front face at y = 0, facing south): plinth mouldings, a frieze of
    rolling waves, a rolled cornice and a parapet of breaking waves.
    kind: 'carved' (a niche with a smooth rounded head and a carved scallop shell in it),
    'wavescreen' (a round-headed window filled with a stone screen carved as rolling waves, pierced
    so light comes through) or 'broken' (top torn away, blocks fallen)."""
    rng = rng_for(seed)
    mb = MB()
    hw = W / 2
    plinth = [(0, 0), (0.35, 0), (0.35, 0.22), (0.25, 0.3), (0.25, 0.5), (0.15, 0.58), (0.15, 0.78), (0, 0.85)]
    if kind == "wavescreen":
        ox0, ox1, oz0, osp = -1.1, 1.1, 1.6, 4.0
        orise = 1.0
        curve = arch_curve(ox1 - ox0, rise=orise, parabolic=0.3, n=24)
        box_mm(mb, (-hw, 0, 0), (ox0, T, H - 0.6), S)
        box_mm(mb, (ox1, 0, 0), (hw, T, H - 0.6), S)
        box_mm(mb, (ox0, 0, 0), (ox1, T, oz0), S)
        poly = [(ox0, osp)] + [(x, osp + z) for x, z in curve[1:-1]] + [(ox1, osp), (ox1, H - 0.6), (ox0, H - 0.6)]
        loft(mb, [[(x, 0, z) for x, z in poly], [(x, T, z) for x, z in poly]], S)

        def half_width(z):
            if z <= osp:
                return ox1
            dz = z - osp
            right = curve[len(curve) // 2:]
            for (xa, za), (xb, zb) in zip(right, right[1:]):
                if za >= dz >= zb:
                    return xa + (xb - xa) * (za - dz) / max(za - zb, 1e-6)
            return 0.0

        # the screen: rows of stone ribbons rolling like waves, with gaps between them for the light
        row = 0
        z = oz0 + 0.28
        while z < osp + orise - 0.25:
            hwz = half_width(z + 0.15) - 0.02
            if hwz > 0.3:
                wave_band(mb, (-hwz, T / 2), (hwz, T / 2), z, 0.1, 1.1, 0.13, 0.18, S, out=(0, -1, 0), off=-0.09,
                          phase=row * 0.35, sharp=0.6, per=12, fade=0.15)
            z += 0.42
            row += 1
        frame = [(ox0 - 0.2, 0, oz0 - 0.2), (ox0 - 0.2, 0, osp)] + \
                [(x * (1 + 0.4 / (ox1 - ox0)), 0, osp + z * (orise + 0.2) / orise) for x, z in curve[1:-1]] + \
                [(ox1 + 0.2, 0, osp), (ox1 + 0.2, 0, oz0 - 0.2)]
        fr = frames_planar(frame, (0, 1, 0))
        sweep(mb, frame, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.14, 0), (0.14, 0), (0.14, 0.16), (-0.14, 0.16)], S)
        box_mm(mb, (ox0 - 0.35, -0.22, oz0 - 0.32), (ox1 + 0.35, 0, oz0 - 0.08), S)     # the sill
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
        # a niche with a smooth rounded head, framed
        nw, nz0, nz1 = 1.8, 1.4, 4.4
        curve = arch_curve(nw, rise=0.95, parabolic=0.3, n=20)
        path = [(-nw / 2, 0, nz0), (-nw / 2, 0, nz1)] + [(x, 0, nz1 + z) for x, z in curve[1:-1]] + \
               [(nw / 2, 0, nz1), (nw / 2, 0, nz0)]
        whole = True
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
            whole = len(keep) == len(path)
            path = keep
        if len(path) >= 2:
            fr = frames_planar(path, (0, 1, 0))
            sweep(mb, path, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.14, 0), (0.14, 0), (0.14, 0.16), (-0.14, 0.16)], S)
        if whole:
            scallop(mb, 0.0, nz1, nw / 2 - 0.14, 9)                                         # the shell in the niche head
            box_mm(mb, (-nw / 2 - 0.1, -0.2, nz0 - 0.25), (nw / 2 + 0.1, 0, nz0), S)          # the sill
    if kind != "broken":
        _top_of_wall(mb, -hw, hw, H, T)
    else:
        for k in range(6):
            chamfer_block(mb, (rng.uniform(-hw, hw), rng.uniform(-2.8, -0.6), 0.3), (rng.uniform(0.6, 1.2), 0.6, 0.55), S,
                          rng, 0.06, 0.06, rot(rng.uniform(-15, 15), rng.uniform(-10, 10), rng.uniform(0, 180)))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def portal(name, coll, W=10.0, H=12.0, T=1.6, seed=85):
    """A grand doorway: a smooth rounded arch 4.4 m wide and 7.6 m high in a carved wall, with three
    stepped frames that follow it, a carved scallop shell over the crown, ribbed half-columns either
    side, a frieze of rolling waves, a rolled cornice and a parapet of breaking waves. The dark east
    hall doorway (Chapter 2)."""
    mb = MB()
    hw = W / 2
    ow, spring = 4.4, 4.8
    rise = ow * 0.64
    curve = arch_curve(ow, rise=rise, parabolic=0.3, n=40)
    box_mm(mb, (-hw, 0, 0), (-ow / 2, T, spring), S)
    box_mm(mb, (ow / 2, 0, 0), (hw, T, spring), S)
    poly = [(-hw, spring), (-ow / 2, spring)] + [(x, spring + z) for x, z in curve[1:-1]] + \
           [(ow / 2, spring), (hw, spring), (hw, H - 0.6), (-hw, H - 0.6)]
    loft(mb, [[(x, 0, z) for x, z in poly], [(x, T, z) for x, z in poly]], S)
    # three stepped frames round the opening
    for k, off in enumerate((0.25, 0.6, 0.95)):
        c = arch_curve(ow + 2 * off, rise=rise + off, parabolic=0.3, n=28)
        path = [(-(ow / 2 + off), 0, 0), (-(ow / 2 + off), 0, spring)] + [(x, 0, spring + z) for x, z in c[1:-1]] + \
               [(ow / 2 + off, 0, spring), (ow / 2 + off, 0, 0)]
        fr = frames_planar(path, (0, 1, 0))
        d = 0.35 - k * 0.1
        sweep(mb, path, [(A, Vector((0, -1, 0))) for A, _ in fr], [(-0.17, 0), (0.17, 0), (0.17, d), (-0.17, d)], S)
    scallop(mb, 0.0, spring + rise + 1.2, 0.7, 11, depth=0.16)
    for sx in (-1, 1):
        x = sx * (hw - 0.6)
        chamfer_block(mb, (x, -0.1, 0.35), (1.3, 1.0, 0.7), S, None, 0.06)
        ribbed_column(mb, x, -0.05, 0.7, H - 2.4 - 0.7, 0.42, ribs=12, flare=0.45)
    moulding(mb, (-hw, 0, 0), (hw, 0, 0), [(0, 0), (0.35, 0), (0.35, 0.22), (0.25, 0.3), (0.25, 0.5), (0, 0.6)], S)
    _top_of_wall(mb, -hw, hw, H, T)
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
    """A flight of wide palace steps between carved cheek walls, each ending at the foot in a block
    carved as a breaking wave rolling down the stair. Rising to the north; pivot at the foot of the
    first step."""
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
            wave_crest(mb, (x, 0.35), (x, -0.55), 1.2, 0.75, 0.9, 0.6, S)
    return mb.finish(name, coll)


def balcony(name, coll, seed=97):
    """A curved balcony: a half-round floor on a corbel carved like the underside of a scallop shell,
    with a parapet of rolling waves (two stone ribbons, pierced so light comes through) between a
    plinth rail and a rounded top rail. No pillars, no canopy, no finial. Back face at y = 0
    against the wall."""
    mb = MB()
    a, d = 1.6, 1.25          # half width and depth of the floor's curve
    zf = 1.4
    N = 40

    def curve(sc=1.0, inset=0.0):
        return [((a - inset) * sc * math.cos(math.pi * k / N), -(d - inset) * sc * math.sin(math.pi * k / N)) for k in range(N + 1)]

    def normal(k):
        th = math.pi * k / N
        nx, ny = d * math.cos(th), -a * math.sin(th)
        L = math.hypot(nx, ny)
        return Vector((nx / L, ny / L, 0))

    prism(mb, curve(), zf - 0.25, zf, S)
    # the corbel: a ribbed half-cone narrowing downwards, like a shell seen from below
    ribs, per = 9, 4
    rings = []
    for zz, sc in ((zf - 0.25, 1.0), (zf - 0.55, 0.82), (zf - 0.85, 0.6), (zf - 1.1, 0.36), (zf - 1.3, 0.12)):
        ring = []
        for k in range(ribs * per + 1):
            th = math.pi * k / (ribs * per)
            bump = 1 + 0.08 * (reed(th * 2, ribs) - 0.5) * (0.2 < sc < 0.95)
            ring.append((a * sc * bump * math.cos(th), -d * sc * bump * math.sin(th), zz))
        rings.append(ring)
    loft(mb, rings, S, closed=False, cap0=False, cap1=False, smooth=True)
    back = [rings[i][0] for i in range(5)] + [rings[i][-1] for i in range(4, -1, -1)]
    loft(mb, [[(x, -0.05, z) for x, _, z in back], [(x, 0.0, z) for x, _, z in back]], S)   # closes it against the wall

    # parapet rails and wave ribbons following the curve (a little inside the floor's edge)
    inset = 0.12
    path0 = curve(1.0, inset)

    def follow(z_fn, thick, depth):
        pts = [Vector((x, y, z_fn(k))) for k, (x, y) in enumerate(path0)]
        frames = [(Vector((0, 0, 1)), normal(k)) for k in range(len(pts))]
        sweep(mb, pts, frames, [(-thick / 2, -depth / 2), (thick / 2, -depth / 2), (thick / 2, depth / 2), (-thick / 2, depth / 2)], S)

    follow(lambda k: zf + 0.1, 0.2, 0.22)                   # plinth rail, zf .. zf + 0.2
    follow(lambda k: zf + 0.92, 0.16, 0.26)                 # top rail, zf + 0.84 .. zf + 1.0
    # one stone ribbon rolling like a wave between them: its crests carry the top rail and its
    # troughs sit on the plinth rail, and the gaps between let the light through
    cum = [0.0]
    for p, q in zip(path0, path0[1:]):
        cum.append(cum[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    L = cum[-1]
    zr, th = zf + 0.52, 0.12
    pts, frames = [], []
    for s, hh in wave_line(L, 0.32 - th / 2 + 0.02, 1.05, sharp=0.35, per=16, phase=math.pi / 2):
        s = min(max(s, 0.0), L)
        k = next((i for i in range(N) if cum[i + 1] >= s), N - 1)
        f = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-6)
        x = path0[k][0] + (path0[k + 1][0] - path0[k][0]) * f
        y = path0[k][1] + (path0[k + 1][1] - path0[k][1]) * f
        pts.append(Vector((x, y, zr + hh)))
        frames.append((Vector((0, 0, 1)), normal(k).lerp(normal(k + 1), f).normalized()))
    sweep(mb, pts, frames, [(-th / 2, -0.08), (th / 2, -0.08), (th / 2, 0.08), (-th / 2, 0.08)], S)
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- the family
def build(coll):
    P = "KIT_UW_Palace_"
    out = []

    def add(o, sheet, note):
        out.append((o, sheet, note))

    add(dome(P + "Dome_A_Whole", coll), "palace", "Low scallop-shell dome on its drum, 16 m across")
    add(dome(P + "Dome_B_Broken", coll, broken=True, seed=52), "palace", "Broken open like an egg")
    add(dome(P + "Dome_C_Great", coll, D=24.0, drum_h=3.4, ribs=28, twist=0.9, rib_amp=0.02, seed=53), "palace",
        "Great dome, 24 m, ribbed in a nautilus spiral")
    add(pavilion(P + "Pavilion_A", coll), "palace", "Small open pavilion with a shell dome")
    add(dome_shards(P + "Rubble_DomeShards_A", coll), "palace", "Fallen dome shell pieces")
    add(arch_bay(P + "Arch_A", coll), "palace", "Round-arched arcade bay, tiles at 4.5 m")
    add(arch_bay(P + "Arch_B_Broken", coll, broken=True, seed=62), "palace", "Top torn away")
    add(fallen_arch(P + "Arch_C_Fallen", coll), "palace", "Fallen arch ring (the crate's hollow)")
    add(palace_column(P + "Column_A", coll), "palace", "Ribbed column, 6.5 m")
    add(palace_column(P + "Column_B_Snapped", coll, broken=True, seed=72), "palace", "Snapped shaft")
    add(palace_column(P + "Column_C_Fallen", coll, fallen=True, seed=73), "palace", "Lying in pieces")
    add(wall_panel(P + "WallPanel_A_Carved", coll), "palace", "Carved panel with shell niche, 4.5 m")
    add(wall_panel(P + "WallPanel_B_WaveScreen", coll, kind="wavescreen", seed=82), "palace", "Window with a wave-carved screen")
    add(wall_panel(P + "WallPanel_C_Broken", coll, kind="broken", seed=83), "palace", "Top torn away")
    add(portal(P + "Portal_A", coll), "palace", "The east hall doorway")
    add(hall_floor(P + "HallFloor_A_Mosaic", coll), "palace", "8 m floor with sea-creature mosaic")
    add(hall_floor(P + "HallFloor_B_Broken", coll, broken=True, seed=92), "palace", "Corner fallen through")
    add(steps(P + "Steps_A", coll), "palace", "Wide palace steps, 8 m")
    add(steps(P + "Steps_B_Broken", coll, broken=True, seed=96), "palace", "Steps shifted, cheek wall broken")
    add(balcony(P + "Balcony_A", coll), "palace", "Curved balcony with a wave parapet")
    return out

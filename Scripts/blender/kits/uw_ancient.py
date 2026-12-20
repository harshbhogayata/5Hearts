"""Underwater kit, family 3: the first kings' city and the Gate (the deepest layer).

Massive dark stone: huge chamfered blocks, the wall that runs away for miles, the Gate (a temple
gateway 200 m tall over one door, in Jaladhi's own water-shaped style: stepped storeys whose ledges
are carved as breaking waves, sea kings and sea creatures on its face, a smooth crest on top, and no
finials; rulebook decision of 20 December 2026), the carved halls inside it, and the altar with the
copper spool held down by bronze clamps (PROP-40).
The carvings here (sea kings, faces, fins, the starred creature) are blockouts for sculpting.
"""
import math

from mathutils import Vector

from uw_geom import (MB, arch_curve, box, box_between, box_mm, chamfer_block, cyl, frames_planar, grid_slab,
                     lathe, loft, ring_moulding, rng_for, rot, sweep, tube, wall_between, wave_crest, M4)

A = "AncientStone"

# The Gate's numbers, shared with the vignette so the halls line up with the shell.
GATE_H = 200.0
BASE_W, BASE_D, BASE_H = 150.0, 44.0, 62.0
DOOR_W, DOOR_H, DOOR_SPRING = 16.0, 30.0, 21.0
WALL_H, WALL_T, WALL_Y = 48.0, 24.0, 22.0       # the wall it stands in: height, thickness, centre line
HALL_W, HALL_L, HALL_H = 24.0, 24.0, 34.0       # one hall's inside: width, length, clear height
HALL_OUTER_W = HALL_W + 4.0                    # with its 2 m side walls
HALL_TOTAL_H = 1.0 + HALL_H + 3.0              # floor, clear height, ceiling slab
VOID_W = HALL_OUTER_W + 1.0                    # the Gate's hollow is a little wider than a hall
FRONT_T = 6.0                                  # thickness of the Gate's front wall
DOORWALL_T = 2.0
HALL_Y = [FRONT_T, FRONT_T + HALL_L + DOORWALL_T, FRONT_T + 2 * (HALL_L + DOORWALL_T)]   # where each hall starts
REAR_Y1 = HALL_Y[2] + HALL_L + 2.0             # back face of the last hall's broken wall
REAR_W = VOID_W + 16.0
ROOF_HOLE = (-4.0, 8.0, HALL_Y[2] + 9.0, HALL_Y[2] + 19.0)   # where the Gate's roof fell in (x0, x1, y0, y1)


# ---------------------------------------------------------------------------- blocks and walls
def wall_block(name, coll, size=(4.0, 2.0, 2.0), broken=False, carved=False, seed=201):
    """A massive dressed block of the first kings' masonry, worn by the sea."""
    rng = rng_for(seed)
    mb = MB()
    sx, sy, sz = size
    if broken:  # split across, the two halves pulled apart and settled
        chamfer_block(mb, (-sx * 0.27, 0, sz / 2), (sx * 0.46, sy, sz), A, rng, 0.14, 0.05)
        chamfer_block(mb, (sx * 0.3, 0.15, sz * 0.42), (sx * 0.42, sy, sz * 0.84), A, rng, 0.14, 0.05, rot(0, 9, 7))
        for k in range(4):
            chamfer_block(mb, (rng.uniform(-0.4, 0.4), rng.uniform(-sy, sy) * 0.7, 0.2), (0.4, 0.35, 0.35), A, rng, 0.05, 0.04,
                          rot(rng.uniform(0, 40), rng.uniform(0, 40), rng.uniform(0, 90)))
    else:
        chamfer_block(mb, (0, 0, sz / 2), size, A, rng, 0.16, 0.05)
        if carved:  # a band of carved waves on the south face
            for k in range(int(sx / 0.8)):
                x = -sx / 2 + 0.4 + k * 0.8
                tube(mb, [(x - 0.3, -sy / 2 - 0.02, sz * 0.45), (x - 0.1, -sy / 2 - 0.08, sz * 0.62),
                          (x + 0.2, -sy / 2 - 0.08, sz * 0.6), (x + 0.25, -sy / 2 - 0.05, sz * 0.48),
                          (x + 0.1, -sy / 2 - 0.04, sz * 0.45)], 0.06, 5, A)
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def _coursed_face(mb, x0, x1, y_face, out, z0, z1, rng, course=4.0, lmin=5.0, lmax=10.0, depth=0.8, top_fn=None):
    """Facing blocks in courses on one face of a wall (out = +1 or -1 in y)."""
    z = z0
    row = 0
    while z < z1 - 0.1:
        h = min(course, z1 - z)
        x = x0 - (rng.uniform(0, lmax * 0.6) if row % 2 else 0)
        while x < x1 - 0.1:
            L = rng.uniform(lmin, lmax)
            a, b = max(x, x0), min(x + L, x1)
            if b - a > 0.6:
                top_here = top_fn((a + b) / 2) if top_fn else 1e9
                if z + h <= top_here + 0.01:
                    c = ((a + b) / 2, y_face + out * (depth / 2 - 0.05) + out * rng.uniform(-0.06, 0.06), z + h / 2)
                    chamfer_block(mb, c, (b - a - 0.04, depth, h - 0.04), A, rng, 0.18, 0.04)
            x += L
        z += h
        row += 1


def wall_segment(name, coll, L=40.0, breach=False, seed=211):
    """40 m of the wall the Gate stands in, 48 m high and 24 m thick, faced with coursed blocks on
    both sides, with a stepped plinth and coping. Pivot at the base centre; segments tile along X.
    breach: a ragged V torn out of the top, its blocks fallen at the foot on both sides."""
    rng = rng_for(seed)
    mb = MB()
    hl, ht = L / 2, WALL_T / 2
    if breach:
        n = 20
        tops = []
        for k in range(n + 1):
            x = -hl + L * k / n
            v = WALL_H - (WALL_H * 0.62) * max(0.0, 1 - abs(x) / (hl * 0.8)) - rng.uniform(0, 3.0)
            tops.append(min(WALL_H, v))

        def top_fn(x):
            f = (x + hl) / L * n
            k = min(n - 1, max(0, int(f)))
            return tops[k] + (tops[k + 1] - tops[k]) * (f - k)
        from uw_modern import wall_profile
        wall_profile(mb, (-hl, 0), (hl, 0), WALL_T - 1.4, 0, [t - 0.6 for t in tops], A)
    else:
        top_fn = None
        box_mm(mb, (-hl, -ht + 0.7, 0), (hl, ht - 0.7, WALL_H - 0.6), A)
    for out in (-1, 1):
        y_face = out * (ht - 0.75)
        _coursed_face(mb, -hl, hl, y_face, out, 3.0, WALL_H - 2.0, rng, top_fn=top_fn)
        # stepped plinth: two big courses
        y0, y1 = sorted((out * (ht - 0.8), out * (ht + 1.5)))
        box_mm(mb, (-hl, y0, 0), (hl, y1, 1.5), A)
        y0, y1 = sorted((out * (ht - 0.8), out * (ht + 0.7)))
        box_mm(mb, (-hl, y0, 1.5), (hl, y1, 3.0), A)
    if not breach:  # coping: a projecting course and a rounded cap
        box_mm(mb, (-hl, -ht - 0.4, WALL_H - 2.0), (hl, ht + 0.4, WALL_H - 0.6), A)
        loft(mb, [[(-hl, -ht + 0.5, WALL_H - 0.6), (-hl, ht - 0.5, WALL_H - 0.6), (-hl, ht - 2.5, WALL_H), (-hl, -ht + 2.5, WALL_H)],
                  [(hl, -ht + 0.5, WALL_H - 0.6), (hl, ht - 0.5, WALL_H - 0.6), (hl, ht - 2.5, WALL_H), (hl, -ht + 2.5, WALL_H)]], A)
    else:
        for k in range(26):  # fallen blocks spilling from the breach
            side = rng.choice((-1, 1))
            x = rng.uniform(-hl * 0.7, hl * 0.7)
            y = side * (ht + rng.uniform(1, 14))
            s = (rng.uniform(3, 7), rng.uniform(2, 3), rng.uniform(2, 4))
            chamfer_block(mb, (x, y, s[2] / 2 + rng.uniform(0, 3)), s, A, rng, 0.18, 0.06,
                          rot(rng.uniform(-25, 25), rng.uniform(-25, 25), rng.uniform(0, 180)))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- carvings (blockouts)
def face_relief(mb, W, H, D, res=(36, 48), center=(0, 0, 0), m=A, plate=True):
    """A carved stone face with closed eyes, like a sleeper, in relief on a plate (facing -Y).
    A mathematical blockout for the sculptor: brow, closed lids, nose, lips, cheeks, chin."""
    nu, nv = res
    cx, cy, cz = center

    def g(x, s):
        return math.exp(-(x / s) ** 2)

    def depth(u, v):
        e = 1 - u * u - (v * 0.95) ** 2
        if e <= 0:
            return 0.0
        d = 0.55 * e ** 0.6
        d += 0.06 * g(v - 0.3, 0.09) * g(u, 0.55)                       # brow
        for sx in (-1, 1):
            ux = sx * 0.32
            r = math.hypot(u - ux, v - 0.12)
            d -= 0.09 * g(r, 0.17)                                       # socket
            d += 0.065 * g(math.hypot(u - ux, v - 0.1), 0.12)            # the closed lid
            line = 0.07 + 1.8 * (u - ux) ** 2
            d -= 0.04 * g(v - line, 0.03) * g(u - ux, 0.14)              # the line of the closed eye
            d += 0.05 * g(math.hypot(u - sx * 0.42, v + 0.2), 0.2)       # cheek
            d += 0.08 * g(math.hypot(u - sx * 0.1, v + 0.24), 0.07)      # nostril wing
        t = min(1.0, max(0.0, (0.2 - v) / 0.44))
        if -0.3 < v < 0.25:
            d += (0.14 + 0.2 * t) * g(u, 0.06 + 0.07 * t) * min(1, (0.25 - v) / 0.08) * min(1, (v + 0.3) / 0.06)  # nose
        d += 0.05 * g(v + 0.4, 0.04) * g(u, 0.22)                        # upper lip
        d -= 0.04 * g(v + 0.45 - 0.5 * u * u, 0.025) * g(u, 0.22)        # mouth line, a faint smile
        d += 0.06 * g(v + 0.51, 0.045) * g(u, 0.17)                      # lower lip
        d += 0.06 * g(math.hypot(u, v + 0.74), 0.14)                     # chin
        d += 0.05 * g(v - 0.72, 0.05) * g(u, 0.7)                        # headband
        return d * min(1.0, e * 6)

    grid = []
    for j in range(nv + 1):
        v = -1 + 2 * j / nv
        row = []
        for i in range(nu + 1):
            u = -1 + 2 * i / nu
            row.append(mb.v((cx + u * W / 2, cy - depth(u, v) * D, cz + v * H / 2)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            mb.face((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]), m, True)
    if plate:
        box_mm(mb, (cx - W / 2, cy, cz - H / 2), (cx + W / 2, cy + 0.3 * D + 0.2, cz + H / 2), m)


def sleeping_face(name, coll, seed=221):
    """One of the stone faces with closed eyes in the Gate halls, 4.5 m tall, on its plate."""
    mb = MB()
    face_relief(mb, 3.4, 4.5, 1.6, (40, 56), (0, 0, 2.25))
    return mb.finish(name, coll)


def fin(mb, base, height, facing=0.0, m=A, flip=1):
    """A curled carved fin rising from base, like a wave breaking (facing: degrees about Z)."""
    s = mb.mark()
    n = 16
    rings = []
    for k in range(n + 1):
        t = k / n
        ang = t * math.radians(200)
        r = height * (0.55 - 0.32 * t)
        x = flip * r * math.sin(ang) * 0.9
        z = height * 0.45 * (1 - math.cos(ang)) + t * height * 0.15
        w = height * 0.16 * (1 - 0.8 * t) + 0.05
        th = height * 0.05 * (1 - 0.7 * t) + 0.04
        # lens cross-section, normal to the curve's tangent in the XZ plane
        tx, tz = flip * math.cos(ang), math.sin(ang)
        nx, nz = -tz, tx
        ring = []
        for q in range(8):
            a = q * math.tau / 8
            ring.append((x + nx * math.cos(a) * w, th * math.sin(a) * 2.2, z + nz * math.cos(a) * w))
        rings.append(ring)
    loft(mb, rings, m, smooth=True)
    mb.transform(M4(base, rz=facing), s)


def fin_piece(name, coll):
    """The curl of a carved stone fin, 3 m tall; one stands at the Gate's threshold, where Kiran's
    guide rope is tied (PROP-42)."""
    mb = MB()
    chamfer_block(mb, (0, 0, 0.3), (1.6, 1.0, 0.6), A, None, 0.08)
    fin(mb, (0, 0, 0.5), 3.0)
    return mb.finish(name, coll)


def sea_king(mb, base, height, facing=0.0, m=A):
    """A standing sea king in relief, a blockout for the sculptor: robe, broad shoulders, one hand
    held out palm up (big enough to stand in at Gate scale), a crowned head with closed eyes."""
    s = mb.mark()
    Hh = height
    # robe and body as lofted ellipses, flattened against the wall (y depth smaller)
    secs = [(0.0, 0.30, 0.16), (0.08, 0.27, 0.15), (0.45, 0.17, 0.11), (0.6, 0.16, 0.10), (0.72, 0.2, 0.11),
            (0.78, 0.21, 0.11), (0.82, 0.08, 0.07)]
    rings = []
    for z, rx, ry in secs:
        rings.append([(rx * Hh * math.cos(a), -ry * Hh * math.sin(a) * 0.9 - 0.02 * Hh, z * Hh)
                      for a in [k * math.tau / 16 for k in range(16)]])
    loft(mb, rings, m, smooth=True)
    # head
    lathe(mb, [(0.0, 0.0), (0.05, 0.005), (0.075, 0.03), (0.085, 0.07), (0.08, 0.11), (0.06, 0.14), (0.0, 0.155)],
          16, m, center=(0, -0.06 * Hh, 0))
    face_relief(mb, 0.15 * Hh, 0.15 * Hh, 0.06 * Hh, (16, 22), (0, -0.13 * Hh, 0.885 * Hh), m, plate=False)
    # crown
    cyl(mb, (0, -0.06 * Hh, 0.95 * Hh), (0, -0.06 * Hh, 1.0 * Hh), 0.085 * Hh, 0.095 * Hh, 16, m)
    for k in range(7):
        a = math.pi + k * math.pi / 6
        p = Vector((0.09 * Hh * math.cos(a), -0.06 * Hh + 0.09 * Hh * math.sin(a) * 0.6, 1.0 * Hh))
        cyl(mb, p, p + Vector((0, 0, 0.05 * Hh)), 0.015 * Hh, 0.003 * Hh, 5, m)
    # the arm at his side, and the arm held out with an open palm
    tube(mb, [(-0.2 * Hh, -0.08 * Hh, 0.76 * Hh), (-0.23 * Hh, -0.1 * Hh, 0.6 * Hh), (-0.2 * Hh, -0.12 * Hh, 0.46 * Hh)],
         0.04 * Hh, 8, m)
    tube(mb, [(0.2 * Hh, -0.08 * Hh, 0.76 * Hh), (0.25 * Hh, -0.15 * Hh, 0.62 * Hh), (0.22 * Hh, -0.3 * Hh, 0.55 * Hh)],
         lambda i: 0.04 * Hh, 8, m)
    # palm up, fingers together: a shallow dish
    px, py, pz = 0.22 * Hh, -0.36 * Hh, 0.55 * Hh
    box(mb, (px, py, pz), (0.11 * Hh, 0.13 * Hh, 0.025 * Hh), m)
    box(mb, (px, py - 0.08 * Hh, pz + 0.006 * Hh), (0.1 * Hh, 0.05 * Hh, 0.02 * Hh), m, rot(-12, 0, 0))
    box(mb, (px + 0.06 * Hh, py + 0.01 * Hh, pz + 0.02 * Hh), (0.025 * Hh, 0.07 * Hh, 0.03 * Hh), m, rot(0, 0, -20))
    mb.transform(M4(base, rz=facing), s)


def starred_creature(mb, x0, x1, y, zc, r, rng, m=A):
    """The long shape on the Gate's lintel: a sinuous body the whole width, covered in rows of
    small carved dots like stars, with children riding on its back (blockout)."""
    n = 90
    path = []
    for k in range(n + 1):
        t = k / n
        x = x0 + (x1 - x0) * t
        z = zc + math.sin(t * math.tau * 1.5) * r * 0.5
        path.append((x, y, z))

    def rad(i):
        t = i / n
        return r * (0.35 + 0.65 * math.sin(math.pi * min(1, t * 1.15)) ** 0.5) if t < 0.98 else r * 0.2

    tube(mb, path, rad, 10, m)
    for k in range(2, n - 2, 2):  # stars on its flank, in three rows
        x, yy, z = path[k]
        rr = rad(k)
        for row in (-0.45, 0.0, 0.45):
            if rng.random() < 0.8:
                p = Vector((x + rng.uniform(-0.4, 0.4), yy - rr * math.cos(row), z + rr * math.sin(row)))
                cyl(mb, p, p + Vector((0, -0.35, 0)), 0.28, 0.05, 4, m, smooth=False)
    for k in range(5):  # children riding on its back
        i = 16 + k * 14
        x, yy, z = path[i]
        top = z + rad(i)
        cyl(mb, (x, yy, top - 0.2), (x, yy, top + 1.6), 0.55, 0.35, 8, m)
        lathe(mb, [(0.0, 0.0), (0.4, 0.1), (0.45, 0.45), (0.3, 0.8), (0.0, 0.9)], 8, m, center=(x, yy, top + 1.55))
        tube(mb, [(x - 0.4, yy, top + 1.2), (x - 0.9, yy - 0.2, top + 1.8)], 0.15, 5, m)


# The crown's cross-section, back (u = 0, north) to front (u = 1, south): one great wave with a long
# smooth back, a rounded crest, and a lip curling forward over the door with a hollow under it.
_CROWN_WAVE = ((0.0, 0.0), (0.0, 0.08), (0.10, 0.22), (0.22, 0.42), (0.34, 0.62), (0.46, 0.80), (0.58, 0.93),
               (0.70, 1.00), (0.80, 0.99), (0.89, 0.93), (0.95, 0.83), (0.97, 0.72), (0.94, 0.63), (0.88, 0.58),
               (0.83, 0.61), (0.81, 0.66), (0.78, 0.60), (0.77, 0.48), (0.80, 0.34), (0.86, 0.20), (0.93, 0.10),
               (1.0, 0.04), (1.0, 0.0))


def crest_crown(mb, x0, x1, y0, y1, z0, z1, m=A, n=26, spread=2.2):
    """The Gate's crown: one smooth crest across the top storey (x0..x1), like a great wave peaking.
    In section it is a wave whose lip curls south over the door (y0 is the front); along its length it
    swells to its full height z1 in the middle and falls away to both ends along concave flanks, the
    lip peeling off as it goes (spread sets how fast). No point, and nothing stands on it."""
    D, H = y1 - y0, z1 - z0
    a = (x1 - x0) / 2
    cx = (x0 + x1) / 2
    rings = []
    for k in range(n + 1):
        x = -a + 2 * a * k / n
        s = max(0.06, math.exp(-spread * (x / a) ** 2))
        sy = 0.8 + 0.2 * s
        rings.append([(cx + x, y1 - (1 - sy) * D / 2 - u * D * sy, z0 + v * H * s) for u, v in _CROWN_WAVE])
    loft(mb, rings, m, smooth=True)


# ---------------------------------------------------------------------------- the Gate
def gate(name, coll, seed=231, tiers=9):
    """The Gate: a temple gateway 200 m tall on the abyss floor, one door in the wall that runs away
    for miles. A carved base storey 150 m wide holds the door (16 m wide, 30 m high, a smooth rounded
    arch) between two colossal sea kings, under the lintel with the long starred creature. Nine
    stepped storeys of pilasters and cornices rise above it, each ledge carrying a parapet of breaking
    waves that roll out from the middle of each face, to a smooth crest at the top (no finials).
    Behind it, a lower hall block runs north over the halls, its roof fallen in over the last hall and
    its back wall broken open onto the abyss floor. Hollow where the halls go.
    Front faces south (-Y); pivot at the centre of the front of the base."""
    rng = rng_for(seed)
    mb = MB()
    hw = BASE_W / 2
    vw = VOID_W / 2
    vh = HALL_TOTAL_H + 0.5
    # --- base storey, hollow down the middle for the halls
    box_mm(mb, (-hw, 0, 0), (-vw, BASE_D, BASE_H), A)
    box_mm(mb, (vw, 0, 0), (hw, BASE_D, BASE_H), A)
    box_mm(mb, (-vw, FRONT_T, vh), (vw, BASE_D, BASE_H), A)
    # front wall with the door
    dw = DOOR_W / 2
    box_mm(mb, (-vw, 0, 0), (-dw, FRONT_T, vh), A)
    box_mm(mb, (dw, 0, 0), (vw, FRONT_T, vh), A)
    curve = arch_curve(DOOR_W, rise=DOOR_H - DOOR_SPRING, parabolic=0.12, n=30)
    poly = [(-vw, DOOR_SPRING), (-dw, DOOR_SPRING)] + [(x, DOOR_SPRING + z) for x, z in curve[1:-1]] + \
           [(dw, DOOR_SPRING), (vw, DOOR_SPRING), (vw, vh), (-vw, vh)]
    loft(mb, [[(x, 0, z) for x, z in poly], [(x, FRONT_T, z) for x, z in poly]], A)
    # stepped door frames
    for k, off in enumerate((1.0, 2.4, 3.8)):
        c = arch_curve(DOOR_W + 2 * off, rise=DOOR_H - DOOR_SPRING + off * 0.8, parabolic=0.12, n=24)
        path = [(-(dw + off), 0, 0.5), (-(dw + off), 0, DOOR_SPRING)] + [(x, 0, DOOR_SPRING + z) for x, z in c[1:-1]] + \
               [(dw + off, 0, DOOR_SPRING), (dw + off, 0, 0.5)]
        fr = frames_planar(path, (0, 1, 0))
        sweep(mb, path, [(Af, Vector((0, -1, 0))) for Af, _ in fr], [(-0.7, 0), (0.7, 0), (0.7, 1.6 - 0.4 * k), (-0.7, 1.6 - 0.4 * k)], A)
    # threshold steps and the carved fins either side of it
    for k in range(3):
        box_mm(mb, (-dw - 2 - k, -1.2 - k * 1.2, 0), (dw + 2 + k, -k * 1.2, 0.5 - k * 0.15 + 0.3), A)
    fin(mb, (-dw - 4.5, -2.5, 1.05), 6.0, facing=0, flip=-1)
    fin(mb, (dw + 4.5, -2.5, 1.05), 6.0, facing=0, flip=1)
    # big plinth and cornice round the base storey
    ring_moulding(mb, -hw, 0, hw, BASE_D, 0, [(0, 0), (3.0, 0), (3.0, 2.0), (2.2, 2.6), (2.2, 4.6), (1.2, 5.2), (1.2, 7.0), (0, 7.6)], A)
    ring_moulding(mb, -hw, 0, hw, BASE_D, BASE_H - 4.0, [(0, 0), (0.8, 0.4), (1.2, 1.4), (2.6, 2.4), (2.8, 3.4), (2.8, 4.0), (0, 4.0)], A)
    # pilasters on the front, and the two niches with the sea kings
    for x in (-72, -58, -44, 44, 58, 72, -14.5, 14.5):
        box_mm(mb, (x - 1.6, -1.4, 7.6), (x + 1.6, 0, BASE_H - 16.0), A)
    for sx in (-1, 1):
        xc = sx * 29.0
        # niche frame
        box_mm(mb, (xc - 11.5, -1.0, 8.0), (xc - 10.0, 0, 47.0), A)
        box_mm(mb, (xc + 10.0, -1.0, 8.0), (xc + 11.5, 0, 47.0), A)
        box_mm(mb, (xc - 11.5, -1.0, 45.5), (xc + 11.5, 0, 47.0), A)
        box_mm(mb, (xc - 10.0, -0.5, 8.0), (xc + 10.0, 0, 9.5), A)
        sea_king(mb, (xc, -0.6, 9.5), 36.0)
    # the lintel band across the whole width, and the starred creature on it
    box_mm(mb, (-hw, -2.2, BASE_H - 15.5), (hw, 0, BASE_H - 5.0), A)
    starred_creature(mb, -hw + 6, hw - 6, -3.4, BASE_H - 10.2, 3.0, rng)
    # --- the storeys
    z = BASE_H
    for k in range(tiers):
        w = BASE_W - 8.0 - k * 9.2
        d = BASE_D - 3.0 - k * 2.6
        h = 13.0
        x0, x1 = -w / 2, w / 2
        y0, y1 = BASE_D / 2 - d / 2, BASE_D / 2 + d / 2
        box_mm(mb, (x0, y0, z), (x1, y1, z + h), A)
        ring_moulding(mb, x0, y0, x1, y1, z + h - 2.2, [(0, 0), (0.6, 0.3), (1.3, 1.2), (1.6, 2.2), (0, 2.2)], A)
        ring_moulding(mb, x0, y0, x1, y1, z, [(0, 0), (0.9, 0), (0.9, 1.0), (0, 1.5)], A)
        npil = max(4, int(w / 8.0))
        for i in range(npil + 1):
            x = x0 + 1.0 + (w - 2.0) * i / npil
            for yf, sgn in ((y0, -1), (y1, 1)):
                ya, yb = sorted((yf, yf + sgn * 0.8))
                box_mm(mb, (x - 0.9, ya, z + 1.5), (x + 0.9, yb, z + h - 2.2), A)
        # a parapet of breaking waves along the ledge at the top of the storey, rolling out from the
        # middle of each face towards the corners
        ch, per, dep = 6.0, 15.0, 1.4
        yf, yb = y0 + 0.5, y1 - 0.5
        xl, xr = x0 + 0.5, x1 - 0.5
        for yy in (yf, yb):
            for xe in (x0, x1):
                wave_crest(mb, (0.0, yy), (xe, yy), z + h, ch, per, dep, A)
        for xx in (xl, xr):
            for ye in (y0, y1):
                wave_crest(mb, (xx, BASE_D / 2), (xx, ye), z + h, ch, per, dep, A)
        z += h
    # crown: a smooth crest on a moulded base, its top at the full 200 m
    w = BASE_W - 8.0 - tiers * 9.2
    d = BASE_D - 3.0 - tiers * 2.6
    y0, y1 = BASE_D / 2 - d / 2, BASE_D / 2 + d / 2
    box_mm(mb, (-w / 2, y0, z), (w / 2, y1, z + 4.0), A)
    ring_moulding(mb, -w / 2, y0, w / 2, y1, z + 2.4, [(0, 0), (0.5, 0.2), (1.0, 0.8), (1.2, 1.6), (0, 1.6)], A)
    crest_crown(mb, -w / 2 + 0.6, w / 2 - 0.6, y0 + 0.4, y1 - 0.4, z + 3.9, GATE_H)
    # --- the hall block behind, over the halls, north of the wall
    rw = REAR_W / 2
    rh = HALL_TOTAL_H + 4.0
    box_mm(mb, (-rw, BASE_D, 0), (-vw, REAR_Y1, rh), A)
    box_mm(mb, (vw, BASE_D, 0), (rw, REAR_Y1, rh), A)
    # roof slab with the fallen-in hole over the last hall
    cs = 2.0
    nx_, ny_ = int(VOID_W / cs) + 1, int((REAR_Y1 - BASE_D) / cs)
    rx0 = -nx_ * cs / 2
    hx0, hx1, hy0, hy1 = ROOF_HOLE

    def roof_present(i, j):
        cx, cy = rx0 + (i + 0.5) * cs, BASE_D + (j + 0.5) * cs
        dx = (cx - (hx0 + hx1) / 2) / ((hx1 - hx0) / 2)
        dy = (cy - (hy0 + hy1) / 2) / ((hy1 - hy0) / 2)
        return dx * dx + dy * dy > 1.0 + rng.uniform(-0.35, 0.25)

    grid_slab(mb, rx0, BASE_D, cs, nx_, ny_, rh, rh - vh, roof_present, rng, A, depth=1.2)
    ring_moulding(mb, -rw, BASE_D, rw, REAR_Y1, rh - 3.0, [(0, 0), (0.8, 0.4), (1.4, 1.6), (1.6, 3.0), (0, 3.0)], A)
    ring_moulding(mb, -rw, BASE_D, rw, REAR_Y1, 0, [(0, 0), (2.0, 0), (2.0, 2.5), (1.2, 3.2), (0, 4.0)], A)
    # back wall, broken open onto the abyss floor
    n = 16
    xs = [-vw + VOID_W * k / n for k in range(n + 1)]
    bottoms = []
    for x in xs:
        if -9.0 < x < 10.0:
            bottoms.append(min(vh - 2, 18.0 + 6.0 * abs(x) / 10 + rng.uniform(-2.5, 2.5)))
        else:
            bottoms.append(0.0)
    wall_between(mb, (-vw, REAR_Y1 - 1.5), (vw, REAR_Y1 - 1.5), 3.0, bottoms, [vh] * (n + 1), A)
    for k in range(14):  # blocks fallen out onto the abyss floor
        x = rng.uniform(-14, 14)
        y = REAR_Y1 + rng.uniform(1, 22)
        s = (rng.uniform(2, 5), rng.uniform(1.5, 3), rng.uniform(1.5, 3))
        chamfer_block(mb, (x, y, s[2] / 2), s, A, rng, 0.15, 0.06, rot(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 180)))
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- the halls
def carved_beam(mb, a, b, w=1.2, h=1.4, m=A):
    """A carved stone ceiling beam: chamfered, with incised bands and rosettes on its sides."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    t = d / L
    s = mb.mark()
    chamfer_block(mb, (L / 2, 0, 0), (L, w, h), m, None, 0.12)
    nb = max(2, int(L / 2.2))
    for k in range(nb):
        x = (k + 0.5) * L / nb
        for sy in (-1, 1):
            cyl(mb, (x, sy * w / 2, 0), (x, sy * (w / 2 + 0.08), 0), h * 0.28, h * 0.24, 8, m)
        box_mm(mb, (x + L / nb / 2 - 0.08, -w / 2 - 0.03, -h / 2 + 0.1), (x + L / nb / 2 + 0.08, w / 2 + 0.03, h / 2 - 0.1), m)
    ang = math.degrees(math.atan2(t.y, t.x))
    pitch = math.degrees(math.asin(max(-1, min(1, t.z))))
    mb.transform(M4(a, ry=-pitch, rz=ang), s)


def beam_piece(name, coll):
    """A carved ceiling beam, 9 m long: the beams that come down slowly from the Gate's ceiling, one
    pinning Varun's leg (PROP-41)."""
    mb = MB()
    carved_beam(mb, (-4.5, 0, 0.7), (4.5, 0, 0.7))
    return mb.finish(name, coll)


def hall(name, coll, kind="plain", seed=241):
    """One of the Gate's carved halls: 24 m wide, 24 m long, 34 m to a corbelled ceiling on carved
    beams, with pilasters and sleeping stone faces down both walls. Open at both ends, so halls
    chain with a door wall between them. Pivot at the centre of its front edge, at the base.
    kind: 'plain'; 'collapsed' (the floor fallen into a pit of tilted slabs with narrow gaps);
    'last' (the back wall broken open onto the abyss floor, the roof fallen in, the altar dais)."""
    rng = rng_for(seed)
    mb = MB()
    hw = HALL_W / 2
    ow = HALL_OUTER_W / 2
    L = HALL_L
    zf = 1.0
    zc = zf + HALL_H
    # floor
    cs = 2.0
    nx_, ny_ = int(HALL_OUTER_W / cs), int(L / cs)
    pit = set()
    if kind == "collapsed":
        for i in range(nx_):
            for j in range(ny_):
                cx, cy = -ow + (i + 0.5) * cs, (j + 0.5) * cs
                if (cx / 8.5) ** 2 + ((cy - 12) / 8.0) ** 2 < 1.0 + rng.uniform(-0.3, 0.2):
                    pit.add((i, j))
    grid_slab(mb, -ow, 0, cs, nx_, ny_, zf, 1.0, lambda i, j: (i, j) not in pit, rng, A, depth=0.8)
    if kind == "collapsed":
        box_mm(mb, (-10, 2, -10.0), (10, 22, -9.0), A)
        # tilted slabs fallen into the pit, leaning on each other with narrow gaps between
        for k, (x, y, rx, ry, rz) in enumerate(((-5.5, 7, 0, 38, 10), (-0.8, 8, 0, -42, 5), (4.6, 9, 0, 35, -8),
                                                 (-3.5, 15, 0, -30, 80), (2.5, 16, 0, 44, 95), (6.5, 17, 0, -25, 70))):
            chamfer_block(mb, (x, y, -5.0), (7.0, 3.2, 1.1), A, rng, 0.15, 0.08, rot(rx, ry, rz))
        carved_beam(mb, (-8.0, 4.0, -6.0), (7.0, 19.0, -1.5))
    # side walls with pilasters, faces and bands on their inner faces
    for sx in (-1, 1):
        x0, x1 = sorted((sx * hw, sx * ow))
        box_mm(mb, (x0, 0, zf), (x1, L, zc), A)
        xi = sx * hw
        for y in (3.0, 9.0, 15.0, 21.0):
            xa, xb = sorted((xi, xi - sx * 1.0))
            box_mm(mb, (xa, y - 0.8, zf), (xb, y + 0.8, zc - 4.5), A)
            xa, xb = sorted((xi, xi - sx * 1.8))
            box_mm(mb, (xa, y - 1.1, zc - 4.5), (xb, y + 1.1, zc - 3.6), A)     # bracket capital
            xa, xb = sorted((xi, xi - sx * 1.5))
            box_mm(mb, (xa, y - 1.0, zf), (xb, y + 1.0, zf + 1.6), A)            # base
        for y in (6.0, 12.0, 18.0):
            s = mb.mark()
            face_relief(mb, 3.6, 5.0, 1.4, (20, 28), (0, 0, 0), A)
            mb.transform(M4((xi, y, zf + 9.0), rz=-90 * sx), s)
        xa, xb = sorted((xi, xi - sx * 0.6))
        box_mm(mb, (xa, 0, zf + 20.0), (xb, L, zf + 21.2), A)                    # frieze band
        box_mm(mb, (xa, 0, zf), (xb, L, zf + 0.8), A)
        # corbelled steps up to the ceiling
        xa, xb = sorted((xi, xi - sx * 1.8))
        box_mm(mb, (xa, 0, zc - 3.6), (xb, L, zc - 1.8), A)
        xa, xb = sorted((xi - sx * 1.8, xi - sx * 3.4))
        box_mm(mb, (xa, 0, zc - 1.8), (xb, L, zc), A)
    # ceiling slab (holed in the last hall) and carved beams across
    hole = set()
    if kind == "last":
        hx0, hx1, hy0, hy1 = ROOF_HOLE
        hy0, hy1 = hy0 - HALL_Y[2], hy1 - HALL_Y[2]
        for i in range(nx_):
            for j in range(ny_):
                cx, cy = -ow + (i + 0.5) * cs, (j + 0.5) * cs
                dx = (cx - (hx0 + hx1) / 2) / ((hx1 - hx0) / 2)
                dy = (cy - (hy0 + hy1) / 2) / ((hy1 - hy0) / 2)
                if dx * dx + dy * dy < 0.8 + rng.uniform(-0.2, 0.2):
                    hole.add((i, j))
    grid_slab(mb, -ow, 0, cs, nx_, ny_, zc + 3.0, 3.0, lambda i, j: (i, j) not in hole, rng, A, depth=0.9)
    for y in (3.0, 9.0, 15.0, 21.0):
        if kind == "last" and y == 15.0:
            continue   # this one fell: it lies across the floor
        carved_beam(mb, (-hw + 3.4, y, zc - 0.7), (hw - 3.4, y, zc - 0.7))
    if kind == "last":
        carved_beam(mb, (-6.0, 13.0, zf + 0.7), (3.0, 17.5, zf + 1.4))
        # the broken back wall, open onto the abyss floor
        n = 14
        xs = [-ow + HALL_OUTER_W * k / n for k in range(n + 1)]
        bottoms = []
        for x in xs:
            if -7.0 < x < 8.0:
                bottoms.append(min(zc - 3, 15.0 + 5.0 * abs(x - 0.5) / 7.5 + rng.uniform(-2.0, 2.0)))
            else:
                bottoms.append(0.0)
        wall_between(mb, (-ow, L + 1.0), (ow, L + 1.0), 2.0, bottoms, [zc + 3.0] * (n + 1), A)
        # the altar dais
        chamfer_block(mb, (0, 15.0, zf + 0.4), (8.0, 6.0, 0.8), A, None, 0.1)
        for k in range(2):
            chamfer_block(mb, (0, 11.6 - k * 0.6, zf + 0.15 + 0.0), (5.0, 0.7, 0.3 + 0.25 * (1 - k)), A, None, 0.05)
        for k in range(8):  # rubble round the breach
            chamfer_block(mb, (rng.uniform(-7, 8), rng.uniform(L - 4, L - 0.5), zf + 0.6), (rng.uniform(1, 2.5), rng.uniform(1, 2), 1.2),
                          A, rng, 0.12, 0.08, rot(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 180)))
    return mb.finish(name, coll)


def door_wall(name, coll, seed=251):
    """The wall between two halls, 2 m thick, with a doorway 10 m wide and 20 m high under a
    corbelled top, framed on both faces. Pivot at the centre of its base."""
    mb = MB()
    ow = HALL_OUTER_W / 2
    H = HALL_TOTAL_H
    t = DOORWALL_T
    dw, dh = 5.0, 20.0
    box_mm(mb, (-ow, 0, 0), (-dw, t, H), A)
    box_mm(mb, (dw, 0, 0), (ow, t, H), A)
    box_mm(mb, (-dw, 0, dh + 1.0 + 3.0), (dw, t, H), A)
    for k in range(3):  # corbelled steps closing the top of the doorway
        inset = (k + 1) * 1.0
        box_mm(mb, (-dw, 0, dh + 1.0 + k), (-dw + inset, t, dh + 2.0 + k), A)
        box_mm(mb, (dw - inset, 0, dh + 1.0 + k), (dw, t, dh + 2.0 + k), A)
    box_mm(mb, (-dw, 0, 0), (dw, t, 1.0), A)
    for yf, sg in ((0, -1), (t, 1)):
        for off, dep in ((0.6, 0.5), (1.6, 0.3)):
            path = [(-dw - off, yf, 1.0), (-dw - off, yf, dh + 4.0 + off * 0.5), (dw + off, yf, dh + 4.0 + off * 0.5), (dw + off, yf, 1.0)]
            for a, b in zip(path, path[1:]):
                box_between(mb, (a[0], yf + sg * dep / 2, a[2]), (b[0], yf + sg * dep / 2, b[2]), 0.9, dep, A, up=(0, 1, 0))
    return mb.finish(name, coll)


def fallen_slabs(name, coll, seed=261):
    """Great slabs fallen against each other, leaving gaps a diver can just squeeze through."""
    rng = rng_for(seed)
    mb = MB()
    for (x, y, rx, ry, rz, L) in ((-3.0, 0, 0, 55, 0, 7.0), (2.2, 0.6, 0, -58, 4, 7.5), (0.0, 4.5, 0, 50, 88, 6.5),
                                  (6.5, 3.0, 12, -20, 60, 5.0)):
        chamfer_block(mb, (x, y, 2.6), (L, 3.0, 1.0), A, rng, 0.15, 0.08, rot(rx, ry, rz))
    for k in range(6):
        chamfer_block(mb, (rng.uniform(-5, 7), rng.uniform(-3, 6), 0.4), (rng.uniform(0.6, 1.6),) * 2 + (0.8,), A, rng, 0.08,
                      0.08, rot(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 180)))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- PROP-40: altar, spool, clamps
ALTAR_TOP = 1.15
SPOOL_R, SPOOL_L, AXLE_R = 0.5, 0.9, 0.09
CLAMP_X = 0.66      # the cradles; the axle clamps sit 0.2 m further out on the axle
CLAMP_OUT = CLAMP_X + 0.2


def altar(name, coll):
    """The ancient altar the copper spool is clamped to: a moulded block 3.2 x 1.8 m, 1.15 m high,
    with two carved cradles for the spool's axle and sockets for the clamps' bolts."""
    mb = MB()
    chamfer_block(mb, (0, 0, 0.15), (3.6, 2.2, 0.3), A, None, 0.05)
    chamfer_block(mb, (0, 0, 0.6), (3.0, 1.6, 0.6), A, None, 0.04)
    chamfer_block(mb, (0, 0, 1.0), (3.2, 1.8, 0.3), A, None, 0.06)
    for sx in (-1, 1):
        for y in (-0.55, 0.55):
            cyl(mb, (sx * 1.25, y - 0.0, 0.3), (sx * 1.25, y, 0.9), 0.12, 0.1, 8, A)
    # cradles: blocks with a notch the axle sits in
    for sx in (-1, 1):
        x = sx * CLAMP_X
        box_mm(mb, (x - 0.12, -0.3, ALTAR_TOP), (x + 0.12, -AXLE_R, ALTAR_TOP + SPOOL_R + 0.02), A)
        box_mm(mb, (x - 0.12, AXLE_R, ALTAR_TOP), (x + 0.12, 0.3, ALTAR_TOP + SPOOL_R + 0.02), A)
        box_mm(mb, (x - 0.12, -AXLE_R, ALTAR_TOP), (x + 0.12, AXLE_R, ALTAR_TOP + SPOOL_R - AXLE_R + 0.02), A)
    # a carved wave band round the top block
    for k in range(10):
        x = -1.5 + k * 0.333
        tube(mb, [(x - 0.1, -0.92, 0.95), (x, -0.95, 1.05), (x + 0.12, -0.94, 1.02), (x + 0.1, -0.92, 0.93)], 0.03, 4, A)
    return mb.finish(name, coll)


def copper_spool(name, coll):
    """The heavy copper spool: a fat drum of old copper winding between two flanges, on a bronze
    axle. The flanges are 1 m across, the drum 0.9 m long, the axle 2 m end to end so it can rest in
    the altar's cradles with the clamps over its ends. Pivot at the bottom of the flanges."""
    mb = MB()
    zc = SPOOL_R
    hl = SPOOL_L / 2
    for sx in (-1, 1):
        cyl(mb, (sx * hl, 0, zc), (sx * (hl + 0.06), 0, zc), SPOOL_R, SPOOL_R, 24, "Copper")
        cyl(mb, (sx * (hl + 0.06), 0, zc), (sx * (hl + 0.1), 0, zc), 0.16, 0.14, 12, "Copper")
        cyl(mb, (sx * (hl + 0.1), 0, zc), (sx * (CLAMP_X + 0.32), 0, zc), AXLE_R, AXLE_R, 10, "Bronze")
    # the winding: bands of copper wire with a slight swell
    nb = 9
    for k in range(nb):
        x0 = -hl + k * SPOOL_L / nb
        x1 = x0 + SPOOL_L / nb
        r = SPOOL_R * 0.86 + 0.012 * (1 if k % 2 else -1)
        cyl(mb, (x0, 0, zc), (x1, 0, zc), r, r, 24, "Copper")
    return mb.finish(name, coll)


def bronze_clamp(name, coll, strap=False):
    """An old bronze clamp: a curved strap over the spool's axle (or, strap=True, a wide band over
    the drum) with two feet bolted into the altar. A separate object so it can be pried free."""
    mb = MB()
    if not strap:
        r = AXLE_R + 0.03
        pts = [(0, -0.22, 0.0), (0, -0.2, 0.03)] + [(0, -r * math.cos(a), SPOOL_R - AXLE_R + 0.03 + r * math.sin(a) + AXLE_R - 0.0)
                                                    for a in [math.pi * k / 8 for k in range(9)]] + [(0, 0.2, 0.03), (0, 0.22, 0.0)]
        pts = [(x, y, z) for x, y, z in pts]
        fr = frames_planar(pts, (1, 0, 0))
        sweep(mb, pts, [(Af, Vector((1, 0, 0))) for Af, _ in fr], [(0, -0.07), (0.035, -0.07), (0.035, 0.07), (0, 0.07)], "Bronze")
        for y in (-0.26, 0.26):
            box_mm(mb, (-0.09, y - 0.07, 0), (0.09, y + 0.07, 0.03), "Bronze")
            cyl(mb, (0, y, 0.03), (0, y, 0.07), 0.035, 0.035, 6, "Bronze")
    else:
        r = SPOOL_R * 0.86 + 0.03
        pts = [(0, -r - 0.08, 0.0), (0, -r - 0.02, SPOOL_R * 0.5)] + [(0, -r * math.cos(a), SPOOL_R + r * math.sin(a)) for a in
                                         [math.pi * k / 12 for k in range(13)]] + [(0, r + 0.02, SPOOL_R * 0.5), (0, r + 0.08, 0.0)]
        fr = frames_planar(pts, (1, 0, 0))
        sweep(mb, pts, [(Af, Vector((1, 0, 0))) for Af, _ in fr], [(0, -0.12), (0.03, -0.12), (0.03, 0.12), (0, 0.12)], "Bronze")
        for y in (-(r + 0.16), r + 0.16):
            box_mm(mb, (-0.14, y - 0.1, 0), (0.14, y + 0.1, 0.04), "Bronze")
            for x in (-0.07, 0.07):
                cyl(mb, (x, y, 0.04), (x, y, 0.08), 0.03, 0.03, 6, "Bronze")
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- the family
def build(coll):
    P = "KIT_UW_Ancient_"
    out = []

    def add(o, sheet, note):
        out.append((o, sheet, note))

    add(gate(P + "Gate_A", coll), "gate", "The Gate: 200 m, one door, halls behind")
    add(wall_segment(P + "Wall_A", coll), "gate", "40 m of the wall that runs away for miles")
    add(wall_segment(P + "Wall_B_Breach", coll, breach=True, seed=212), "gate", "Breached, blocks fallen")
    add(hall(P + "Hall_A", coll), "halls", "Carved hall, 24 x 24 x 34 m inside")
    add(hall(P + "Hall_B_Collapsed", coll, kind="collapsed", seed=242), "halls", "Floor fallen into a pit of slabs")
    add(hall(P + "Hall_C_Last", coll, kind="last", seed=243), "halls", "Last hall: broken back wall, roof hole, dais")
    add(door_wall(P + "Hall_DoorWall_A", coll), "halls", "Wall between halls, 10 x 20 m door")
    add(wall_block(P + "WallBlock_A", coll), "blocks", "Block 4 x 2 x 2 m")
    add(wall_block(P + "WallBlock_B_Carved", coll, size=(6.0, 2.5, 3.0), carved=True, seed=202), "blocks", "Block 6 x 2.5 x 3 m, carved waves")
    add(wall_block(P + "WallBlock_C_Split", coll, size=(5.0, 2.2, 2.4), broken=True, seed=203), "blocks", "Split block")
    add(fallen_slabs(P + "Rubble_FallenSlabs_A", coll), "blocks", "Fallen slabs with squeeze gaps")
    add(beam_piece(P + "Beam_Carved_A", coll), "blocks", "Carved ceiling beam (PROP-41)")
    add(sleeping_face(P + "Face_Sleeping_A", coll), "blocks", "Stone face with closed eyes")
    add(fin_piece(P + "Fin_Carved_A", coll), "blocks", "Carved fin (PROP-42's knot)")
    add(altar(P + "Altar_A", coll), "altar", "The altar (PROP-40)")
    add(copper_spool(P + "CopperSpool_A", coll), "altar", "The copper spool, separate")
    add(bronze_clamp(P + "BronzeClamp_A", coll), "altar", "Bronze axle clamp, separate")
    add(bronze_clamp(P + "BronzeClamp_B_Strap", coll, strap=True), "altar", "Bronze strap over the drum, separate")
    return out

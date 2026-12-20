"""Underwater kit, family 1: the modern drowned city (glass-and-steel towers, their floors, the street).

Sizes follow a real office grid: 7.5 m structural bays, 3.75 m floor to floor, a 5 m lobby,
0.3 m slabs and a 1.5 m curtain-wall module (five panes per bay).
"""
import math

from mathutils import Vector

from uw_geom import (MB, box, box_between, box_mm, broken_lip, broken_slab, chamfer_block, cyl, ibeam, loft,
                     lathe, rebar, rng_for, rot, tube, M4)

BAY = 7.5
FLOOR_H = 3.75
LOBBY_H = 5.0
SLAB_T = 0.3
CELL = BAY / 2      # slabs are built from half-bay cells, so holes and breaks can be finer than a bay
PANE = BAY / 5      # curtain-wall module
FACADE_OFF = 0.25   # the curtain wall stands this far outside the slab edge


# ---------------------------------------------------------------------------- shared pieces
def wall_profile(mb, a, b, thick, z0, tops, m="Concrete"):
    """A straight wall from a to b (2D centreline) whose top follows the heights in tops."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    d = (b - a)
    if d.length < 1e-4:
        return
    nrm = Vector((-d.y, d.x, 0)).normalized() * thick / 2
    n = len(tops) - 1
    fb, ft, kb, kt = [], [], [], []
    for i, zt in enumerate(tops):
        p = a + d * (i / n)
        zt = max(zt, z0 + 0.05)
        fb.append(mb.v((p + nrm).to_tuple()[:2] + (z0,)))
        ft.append(mb.v((p + nrm).to_tuple()[:2] + (zt,)))
        kb.append(mb.v((p - nrm).to_tuple()[:2] + (z0,)))
        kt.append(mb.v((p - nrm).to_tuple()[:2] + (zt,)))
    for i in range(n):
        mb.face((fb[i], fb[i + 1], ft[i + 1], ft[i]), m)
        mb.face((kb[i + 1], kb[i], kt[i], kt[i + 1]), m)
        mb.face((ft[i], ft[i + 1], kt[i + 1], kt[i]), m)
        mb.face((fb[i + 1], fb[i], kb[i], kb[i + 1]), m)
    mb.face((kb[0], fb[0], ft[0], kt[0]), m)
    mb.face((fb[n], kb[n], kt[n], ft[n]), m)


def jagged_tops(n, base, amp, rng, lo=None):
    vals = [base - rng.uniform(0, amp) for _ in range(n + 1)]
    if lo is not None:
        vals = [max(lo, v) for v in vals]
    return vals


def stair_core(mb, ox, oy, oz, h, rng, cut=None, broken=False):
    """A concrete stair core 7.5 m x 3.75 m, one storey (h) tall: four walls with a door at the
    south-west, a floor landing at the west end, two flights and a mid landing at the east end.
    cut: break everything above this height (local), as where a tower has snapped off."""
    L, Wd, t = 7.5, 3.75, 0.25
    hx, hy = L / 2, Wd / 2
    top = h if cut is None else min(h, cut)

    def W(a, b, z_top, n=6, amp=0.0, lo=0.4):
        a = (ox + a[0], oy + a[1])
        b = (ox + b[0], oy + b[1])
        if amp > 0:
            tops = jagged_tops(n, oz + z_top, amp, rng, oz + lo)
        else:
            tops = [oz + z_top] * (n + 1)
        wall_profile(mb, a, b, t, oz, tops)

    amp = 0.0 if cut is None else 1.2
    # south wall with the door near the west end
    dx0, dx1, dh = -hx + 0.35, -hx + 1.55, 2.25
    W((-hx, -hy + t / 2), (dx0, -hy + t / 2), top, 1, amp)
    if top > dh + 0.2:
        box(mb, (ox + (dx0 + dx1) / 2, oy - hy + t / 2, oz + (dh + top) / 2), (dx1 - dx0, t, top - dh), "Concrete")
    if broken:
        W((dx1, -hy + t / 2), (hx, -hy + t / 2), top, 8, 1.6)
        W((hx - t / 2, -hy + t), (hx - t / 2, hy - t), top, 5, 2.4, 0.6)
        W((hx, hy - t / 2), (-hx, hy - t / 2), top, 10, 1.4)
    else:
        W((dx1, -hy + t / 2), (hx, -hy + t / 2), top, 6, amp)
        W((hx - t / 2, -hy + t), (hx - t / 2, hy - t), top, 3, amp)
        W((hx, hy - t / 2), (-hx, hy - t / 2), top, 6, amp)
    W((-hx + t / 2, hy - t), (-hx + t / 2, -hy + t), top, 3, amp)
    # spine wall between the flights
    W((-2.0, 0), (1.9, 0), top, 5, amp)
    # landings
    box_mm(mb, (ox - hx + t, oy - hy + t, oz - 0.22), (ox - 2.0, oy + hy - t, oz), "Concrete")
    if top > h / 2:
        box_mm(mb, (ox + 1.9, oy - hy + t, oz + h / 2 - 0.22), (ox + hx - t, oy + hy - t, oz + h / 2), "Concrete")
    # flights
    n = max(8, round((h / 2) / 0.17))
    rise, going = (h / 2) / n, 3.9 / n
    for i in range(n):
        zt = (i + 1) * rise
        if zt <= top:
            box_mm(mb, (ox - 2.0 + i * going, oy - hy + t, oz + max(0, zt - rise - 0.25)),
                   (ox - 2.0 + (i + 1) * going, oy - 0.1, oz + zt), "Concrete")
        zt2 = h / 2 + (i + 1) * rise
        if zt2 <= top and not (broken and i > n * 0.45):
            box_mm(mb, (ox + 1.9 - (i + 1) * going, oy + 0.1, oz + zt2 - rise - 0.25),
                   (ox + 1.9 - i * going, oy + hy - t, oz + zt2), "Concrete")
    if broken:
        for k in range(4):  # chunks of the fallen upper flight on the mid landing
            chamfer_block(mb, (ox + 2.3 + rng.uniform(0, 0.9), oy + rng.uniform(-1.2, 1.2), oz + h / 2 + 0.2),
                          (rng.uniform(0.4, 0.9), rng.uniform(0.3, 0.7), rng.uniform(0.2, 0.4)), "Concrete",
                          rng, 0.05, 0.04, rot(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 90)))


# ---------------------------------------------------------------------------- the office tower
def office_tower(name, coll, bays=(4, 4), floors=20, seed=1, pane_broken=0.35, fracture=None, holes=(),
                 roof=True, roof_holes=(), lean=0.0, force_broken=(), core=(2, 3), atrium=None):
    """A modern office tower, built floor by floor like the real thing.

    bays: structural bays (x, y) of 7.5 m. floors: floors above the 5 m lobby.
    fracture: None for a whole tower, or (top, gx, gy): everything above the plane
        z = top + gx*x + gy*y has snapped off, leaving broken slabs, snapped columns, bent mullions,
        rebar and hanging beams along the break.
    holes: (floor, i, j) half-bay cells missing from a floor (a collapsed section, broken edges).
    roof_holes: (i, j) half-bay cells missing from the roof.
    lean: degrees the whole tower leans to the east, baked in, pivoting on its east base edge.
    core: the half-bay cell (i, j) at the south-west of the 2 x 1 cell stair core.
    atrium: (first_floor, last_floor, [(i, j), ...]) cells left open as a multi-floor void.
    """
    rng = rng_for(seed)
    mb = MB()
    bx, by = bays
    W, D = bx * BAY, by * BAY
    x0, y0 = -W / 2, -D / 2
    nx, ny = 2 * bx, 2 * by

    def zf(k):  # top of the floor slab of storey k (0 = lobby); k = floors + 1 is the roof
        return SLAB_T if k == 0 else SLAB_T + LOBBY_H + (k - 1) * FLOOR_H

    z_roof = zf(floors + 1)

    ph = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))

    def hcut(x, y):
        if fracture is None:
            return 1e9
        top, gx, gy = fracture[:3]
        rough = fracture[3] if len(fracture) > 3 else 3.5
        return (top + gx * x + gy * y + rough * (0.6 * math.sin(0.33 * x + ph[0]) + 0.4 * math.sin(0.27 * y + ph[1])
                                                 + 0.5 * math.sin(0.9 * (x - y) + ph[2])))

    core_cells = set()
    if core is not None:
        core_cells = {(core[0], core[1]), (core[0] + 1, core[1])}
    core_c = (x0 + (core[0] + 1) * CELL, y0 + (core[1] + 0.5) * CELL) if core is not None else None
    hole_set = set(holes)
    roof_hole_set = set(roof_holes)

    def present(k, i, j):
        if not (0 <= i < nx and 0 <= j < ny):
            return False
        cx, cy = x0 + (i + 0.5) * CELL, y0 + (j + 0.5) * CELL
        if hcut(cx, cy) < zf(k) + 0.6:
            return False
        if k == floors + 1:
            return roof and (i, j) not in roof_hole_set
        if (k, i, j) in hole_set:
            return False
        if 1 <= k <= floors and (i, j) in core_cells:
            return False
        if atrium and atrium[0] <= k <= atrium[1] and (i, j) in atrium[2]:
            return False
        return True

    def missing_kind(k, i, j):
        if not (0 <= i < nx and 0 <= j < ny):
            return "outside"
        if 1 <= k <= floors and (i, j) in core_cells:
            return "core"
        if atrium and atrium[0] <= k <= atrium[1] and (i, j) in atrium[2]:
            return "atrium"
        return "broken"

    # ---- ground slab and plinth
    m = FACADE_OFF + 0.15
    box_mm(mb, (x0 - m, y0 - m, 0), (-x0 + m, -y0 + m, SLAB_T), "Concrete")

    # ---- floor slabs from half-bay cells, with broken lips where cells are missing
    for k in range(1, floors + 2):
        z = zf(k)
        for i in range(nx):
            for j in range(ny):
                if not present(k, i, j):
                    continue
                ax, ay = x0 + i * CELL, y0 + j * CELL
                bx_, by_ = ax + CELL, ay + CELL
                q = [mb.v((ax, ay, z)), mb.v((bx_, ay, z)), mb.v((bx_, by_, z)), mb.v((ax, by_, z))]
                mb.face(q, "Concrete")
                q = [mb.v((ax, ay, z - SLAB_T)), mb.v((ax, by_, z - SLAB_T)), mb.v((bx_, by_, z - SLAB_T)),
                     mb.v((bx_, ay, z - SLAB_T))]
                mb.face(q, "Concrete")
                for di, dj, a, b in ((0, -1, (ax, ay), (bx_, ay)), (1, 0, (bx_, ay), (bx_, by_)),
                                     (0, 1, (bx_, by_), (ax, by_)), (-1, 0, (ax, by_), (ax, ay))):
                    if present(k, i + di, j + dj):
                        continue
                    kind = missing_kind(k, i + di, j + dj)
                    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    near_break = hcut(*mid) < z + FLOOR_H * 1.3
                    if kind == "broken" or (kind == "outside" and near_break):
                        broken_lip(mb, a, b, (di, dj), z, SLAB_T, rng, depth=0.7 if kind == "broken" else 0.45)
                    else:
                        q = [mb.v((a[0], a[1], z - SLAB_T)), mb.v((b[0], b[1], z - SLAB_T)),
                             mb.v((b[0], b[1], z)), mb.v((a[0], a[1], z))]
                        mb.face(q, "Concrete")

    # ---- columns and primary beams
    xs = [x0 + i * BAY for i in range(bx + 1)]
    ys = [y0 + j * BAY for j in range(by + 1)]
    xs[0] += 0.6
    xs[-1] -= 0.6
    ys[0] += 0.6
    ys[-1] -= 0.6

    def in_core(x, y):
        return core_c is not None and abs(x - core_c[0]) < 3.9 and abs(y - core_c[1]) < 2.0

    for k in range(0, floors + 1):
        zb, zt = zf(k), zf(k + 1) - SLAB_T
        cs = 0.8 if k == 0 else 0.7
        for x in xs:
            for y in ys:
                if in_core(x, y):
                    continue
                hc = hcut(x, y) + rng.uniform(-1.0, 0.6)
                if hc < zb + 0.5:
                    continue
                if hc >= zt:
                    box_mm(mb, (x - cs / 2, y - cs / 2, zb), (x + cs / 2, y + cs / 2, zt), "Concrete")
                else:  # snapped column: a ragged top and the rebar cage sticking out
                    ring0 = [(x - cs / 2, y - cs / 2, zb), (x + cs / 2, y - cs / 2, zb),
                             (x + cs / 2, y + cs / 2, zb), (x - cs / 2, y + cs / 2, zb)]
                    ring1 = [(p[0], p[1], hc - rng.uniform(0, 0.5)) for p in ring0]
                    loft(mb, [ring0, ring1], "Concrete")
                    for sx in (-1, 1):
                        for sy in (-1, 1):
                            rebar(mb, (x + sx * cs * 0.35, y + sy * cs * 0.35, hc - 0.6),
                                  (sx * 0.15, sy * 0.15, 1), rng.uniform(0.6, 1.6), rng, droop=0.6)
        if k >= 1:  # beams along x under each slab
            z = zf(k) - SLAB_T
            for y in ys:
                for xa, xb in zip(xs, xs[1:]):
                    if in_core((xa + xb) / 2, y):
                        continue
                    oka, okb = hcut(xa, y) > z + 0.3, hcut(xb, y) > z + 0.3
                    if oka and okb:
                        box_mm(mb, (xa, y - 0.2, z - 0.55), (xb, y + 0.2, z), "Steel")
                    elif oka or okb:  # a steel beam torn at one end, hanging
                        s = Vector((xa, y, z - 0.28)) if oka else Vector((xb, y, z - 0.28))
                        d = Vector(((xb - xa) if oka else (xa - xb), 0, 0)).normalized()
                        L = rng.uniform(2.0, 5.5)
                        ang = math.radians(rng.uniform(15, 55))
                        e = s + (d * math.cos(ang) + Vector((0, rng.uniform(-0.3, 0.3), -math.sin(ang)))) * L
                        ibeam(mb, s, e, 0.5, 0.22)

    # ---- stair core, storey by storey
    if core_c is not None:
        for k in range(0, floors + 1):
            zb = zf(k)
            h = zf(k + 1) - zb
            hc = hcut(*core_c) + rng.uniform(-0.8, 0.4)
            if hc < zb + 0.6:
                continue
            stair_core(mb, core_c[0], core_c[1], zb, h, rng, cut=None if hc >= zb + h else hc - zb)

    # ---- curtain wall
    faces = (((x0, y0 - FACADE_OFF), (1, 0), (0, -1), W, "S"), ((-x0 + FACADE_OFF, y0), (0, 1), (1, 0), D, "E"),
             ((-x0, -y0 + FACADE_OFF), (-1, 0), (0, 1), W, "N"), ((x0 - FACADE_OFF, -y0), (0, -1), (-1, 0), D, "W"))
    top_all = z_roof + 1.2 if roof else z_roof
    fb = set(force_broken)
    for sx in (-1, 1):  # corner posts close the gap where two faces meet
        for sy in (-1, 1):
            cx_, cy_ = sx * (W / 2 + FACADE_OFF / 2), sy * (D / 2 + FACADE_OFF / 2)
            top = min(top_all, hcut(cx_, cy_) - rng.uniform(0, 1.0))
            if top > 1.0:
                box_mm(mb, (cx_ - 0.25, cy_ - 0.25, SLAB_T), (cx_ + 0.25, cy_ + 0.25, top), "Steel")
    for org, al, out, length, fname in faces:
        org, al, out = Vector(org + (0,)), Vector(al + (0,)), Vector(out + (0,))
        M = round(length / PANE)

        def P(s, z=0.0):
            return org + al * s + Vector((0, 0, z))

        # vertical mullions, full height unless the tower snapped
        for jm in range(M + 1):
            s = jm * PANE
            p = P(s)
            top = min(top_all, hcut(p.x, p.y) - rng.uniform(0, 1.5))
            if top < 0.8:
                continue
            c = p + Vector((0, 0, (SLAB_T + top) / 2))
            size = (0.09, 0.24, top - SLAB_T) if abs(al.x) > 0.5 else (0.24, 0.09, top - SLAB_T)
            box(mb, c, size, "Steel")
            if fracture is not None and top < top_all - 0.5 and rng.random() < 0.35:
                tip = p + Vector((0, 0, top)) + out * rng.uniform(0.3, 1.6) + al * rng.uniform(-0.6, 0.6) \
                    + Vector((0, 0, rng.uniform(0.8, 2.6)))
                box_between(mb, p + Vector((0, 0, top - 0.05)), tip, 0.09, 0.2, "Steel")
        # storey by storey: spandrel band, sill and head transoms, glass
        for k in range(0, floors + 1):
            zb, zn = zf(k), zf(k + 1)
            ga = SLAB_T if k == 0 else zb + 0.75
            gb = zn - SLAB_T - 0.45
            sp_top = (zn + 1.2 if roof else zn) if k == floors else zn + 0.75
            alive_g = [hcut(*P((jm + 0.5) * PANE).to_tuple()[:2]) > gb for jm in range(M)]
            alive_s = [hcut(*P((jm + 0.5) * PANE).to_tuple()[:2]) > sp_top for jm in range(M)]

            def runs(flags):
                out_r, start = [], None
                for jj, f in enumerate(flags + [False]):
                    if f and start is None:
                        start = jj
                    elif not f and start is not None:
                        out_r.append((start, jj))
                        start = None
                return out_r

            for a_, b_ in runs(alive_s):
                s0, s1 = a_ * PANE, b_ * PANE
                pa, pb = P(s0), P(s1)
                c = (pa + pb) / 2 + out * 0.03 + Vector((0, 0, (gb + sp_top) / 2))
                size = (s1 - s0, 0.08, sp_top - gb) if abs(al.x) > 0.5 else (0.08, s1 - s0, sp_top - gb)
                box(mb, c, size, "Steel")
            for a_, b_ in runs(alive_g):
                s0, s1 = a_ * PANE, b_ * PANE
                pa, pb = P(s0), P(s1)
                for zz in (ga, gb):
                    c = (pa + pb) / 2 + Vector((0, 0, zz))
                    size = (s1 - s0, 0.2, 0.12) if abs(al.x) > 0.5 else (0.2, s1 - s0, 0.12)
                    box(mb, c, size, "Steel")
            near_top = fracture is not None
            for jm in range(M):
                if not alive_g[jm]:
                    continue
                s0, s1 = jm * PANE + 0.05, (jm + 1) * PANE - 0.05
                p_mid = P((s0 + s1) / 2)
                pb_ = pane_broken
                if near_top and hcut(p_mid.x, p_mid.y) < zn + FLOOR_H * 2:
                    pb_ = 0.95
                forced = (fname, k, jm) in fb
                r = rng.random()
                if not forced and r > pb_:
                    q = [P(s0, ga + 0.06), P(s1, ga + 0.06), P(s1, gb - 0.06), P(s0, gb - 0.06)]
                    mb.face([mb.v(v) for v in q], "Glass")
                elif not forced and r > pb_ * 0.6:  # a shard left in the frame
                    hgt = gb - ga
                    if rng.random() < 0.5:
                        q = [P(s0, ga + 0.06), P(s1, ga + 0.06), P(s1, ga + hgt * rng.uniform(0.1, 0.5)),
                             P((s0 + s1) / 2, ga + hgt * rng.uniform(0.05, 0.3)), P(s0, ga + hgt * rng.uniform(0.15, 0.6))]
                    else:
                        cz = gb - 0.06 if rng.random() < 0.5 else ga + 0.06
                        sgn = -1 if cz > ga + 0.1 else 1
                        cs_ = s0 if rng.random() < 0.5 else s1
                        sd = 1 if cs_ == s0 else -1
                        q = [P(cs_, cz), P(cs_ + sd * (s1 - s0) * rng.uniform(0.4, 0.9), cz),
                             P(cs_, cz + sgn * hgt * rng.uniform(0.3, 0.8))]
                    mb.face([mb.v(v) for v in q], "Glass")

    # ---- the roof: plant room over the core, a few units
    if roof and fracture is None:
        if core_c is not None:
            box_mm(mb, (core_c[0] - 4.2, core_c[1] - 2.3, z_roof), (core_c[0] + 4.2, core_c[1] + 2.3, z_roof + 3.8),
                   "Concrete")
        for _ in range(3):
            ux, uy = rng.uniform(x0 + 3, -x0 - 5), rng.uniform(y0 + 3, -y0 - 4)
            if core_c is not None and abs(ux - core_c[0]) < 6 and abs(uy - core_c[1]) < 4:
                continue
            box_mm(mb, (ux, uy, z_roof), (ux + 2.4, uy + 1.6, z_roof + 1.4), "Steel")

    if lean:  # tip the whole tower east about its east base edge
        ex = -x0 + FACADE_OFF
        mb.transform(M4((ex, 0, 0)) @ M4(ry=lean) @ M4((-ex, 0, 0)))
    o = mb.finish(name, coll)
    o["levels"] = [round(zf(k), 3) for k in range(floors + 2)]
    return o


# ---------------------------------------------------------------------------- slabs and structure
def floor_slab(name, coll, broken="", seed=3, collapsed=False):
    """One structural bay of floor slab, 7.5 x 7.5 x 0.3 m. broken: sides that are torn ('NSEW').
    collapsed: the slab has dropped on its east side and hangs from its west edge by its rebar."""
    rng = rng_for(seed)
    mb = MB()
    broken_slab(mb, BAY, BAY, SLAB_T, broken, rng, 0.0, depth=1.1)
    # a strip of the suspended ceiling's hangers and an I-beam under the slab
    ibeam(mb, (-BAY / 2, 0, -0.25), (BAY / 2 - (1.2 if "E" in broken else 0), 0, -0.25), 0.5, 0.22)
    if collapsed:
        mb.transform(M4((-BAY / 2, 0, SLAB_T)) @ M4(ry=32) @ M4((BAY / 2, 0, -SLAB_T)))
        # the rebar it hangs from, at the hinge, reaching back to where the next slab was
        for i in range(9):
            y = -BAY / 2 + 0.4 + i * (BAY - 0.8) / 8
            tube(mb, [(-BAY / 2 + 0.05, y, SLAB_T * 0.5), (-BAY / 2 - 0.25, y, SLAB_T * 0.4 + 0.12),
                      (-BAY / 2 - 0.55, y, SLAB_T * 0.5)], 0.02, 4, "Steel", smooth=False)
        # lift so the piece sits on z = 0
        zmin = min(v.z for v in mb.verts)
        mb.transform(M4((0, 0, -zmin)))
    else:
        zmin = min(v.z for v in mb.verts)
        mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def column(name, coll, h=FLOOR_H - SLAB_T, broken=False, seed=5):
    """A concrete column 0.7 m square, one storey tall; broken: snapped with its rebar cage showing."""
    rng = rng_for(seed)
    mb = MB()
    cs = 0.7
    if not broken:
        box_mm(mb, (-cs / 2, -cs / 2, 0), (cs / 2, cs / 2, h), "Concrete")
        box_mm(mb, (-0.55, -0.55, h - 0.12), (0.55, 0.55, h), "Concrete")
    else:
        hb = h * 0.55
        ring0 = [(-cs / 2, -cs / 2, 0), (cs / 2, -cs / 2, 0), (cs / 2, cs / 2, 0), (-cs / 2, cs / 2, 0)]
        ring1 = [(p[0], p[1], hb + rng.uniform(-0.35, 0.25)) for p in ring0]
        loft(mb, [ring0, ring1], "Concrete")
        for sx in (-1, 1):
            for sy in (-1, 1):
                tube(mb, [(sx * 0.25, sy * 0.25, hb - 0.4), (sx * 0.26, sy * 0.26, hb + 0.5),
                          (sx * (0.3 + rng.uniform(0, 0.4)), sy * (0.3 + rng.uniform(0, 0.4)), hb + 1.1 + rng.uniform(0, 0.5))],
                     0.02, 4, "Steel", smooth=False)
        for i in range(3):  # ties
            zz = hb - 0.1 + i * 0.3
            if zz < hb + 0.4:
                ring = [(-0.26, -0.26, zz), (0.26, -0.26, zz), (0.26, 0.26, zz), (-0.26, 0.26, zz), (-0.26, -0.26, zz)]
                tube(mb, ring, 0.012, 4, "Steel", caps=False, smooth=False)
        # the upper half, fallen beside it
        chamfer_block(mb, (0.9, 0.2, 0.35), (h * 0.4, 0.7, 0.7), "Concrete", rng, 0.04, 0.05, rot(0, 0, 25))
    return mb.finish(name, coll)


def column_grid(name, coll, broken=False, seed=7):
    """A 2 x 2 bay structural frame, one storey: nine columns and the steel beams on top, no slab."""
    rng = rng_for(seed)
    mb = MB()
    h = FLOOR_H - SLAB_T
    pts = [(-BAY + i * BAY, -BAY + j * BAY) for i in range(3) for j in range(3)]
    snapped = {(BAY, BAY), (0, BAY)} if broken else set()
    for x, y in pts:
        if (x, y) in snapped:
            hb = h * rng.uniform(0.3, 0.6)
            ring0 = [(x - 0.35, y - 0.35, 0), (x + 0.35, y - 0.35, 0), (x + 0.35, y + 0.35, 0), (x - 0.35, y + 0.35, 0)]
            loft(mb, [ring0, [(p[0], p[1], hb + rng.uniform(-0.3, 0.3)) for p in ring0]], "Concrete")
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rebar(mb, (x + sx * 0.25, y + sy * 0.25, hb - 0.3), (sx * 0.2, sy * 0.2, 1), 1.2, rng, droop=0.5)
        else:
            box_mm(mb, (x - 0.35, y - 0.35, 0), (x + 0.35, y + 0.35, h), "Concrete")
    for j in range(3):
        for i in range(2):
            a, b = (-BAY + i * BAY, -BAY + j * BAY), (-BAY + (i + 1) * BAY, -BAY + j * BAY)
            if broken and (a in snapped or b in snapped):
                s = a if a not in snapped else b
                e = b if s == a else a
                d = Vector((e[0] - s[0], e[1] - s[1], 0)).normalized()
                p0 = Vector((s[0], s[1], h - 0.28))
                ibeam(mb, p0, p0 + (d * 0.8 + Vector((0, 0, -0.55))).normalized() * rng.uniform(3, 6), 0.5, 0.22)
            else:
                ibeam(mb, (a[0], a[1], h - 0.28), (b[0], b[1], h - 0.28), 0.5, 0.22)
    for i in range(3):
        for j in range(2):
            a, b = (-BAY + i * BAY, -BAY + j * BAY), (-BAY + i * BAY, -BAY + (j + 1) * BAY)
            if broken and (a in snapped or b in snapped):
                continue
            ibeam(mb, (a[0], a[1], h - 0.2), (b[0], b[1], h - 0.2), 0.35, 0.17)
    if broken:  # a beam that came down, lying across the floor
        ibeam(mb, (BAY * 0.2, BAY * 0.8, 0.3), (BAY * 0.95, BAY * 0.1, 1.7), 0.5, 0.22)
    return mb.finish(name, coll)


def stair_core_piece(name, coll, broken=False, seed=9):
    rng = rng_for(seed)
    mb = MB()
    stair_core(mb, 0, 0, 0.22, FLOOR_H, rng, broken=broken)
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- office dressing
def _desk(mb, x, y, z=0.0, rz=0.0, w=1.6, d=0.8):
    s = mb.mark()
    box_mm(mb, (-w / 2, -d / 2, 0.70), (w / 2, d / 2, 0.735), "Paint")
    for sx in (-1, 1):
        box_mm(mb, (sx * (w / 2 - 0.04) - 0.025, -d / 2 + 0.05, 0), (sx * (w / 2 - 0.04) + 0.025, d / 2 - 0.05, 0.70), "Steel")
    box_mm(mb, (-w / 2 + 0.06, d / 2 - 0.08, 0.3), (w / 2 - 0.06, d / 2 - 0.06, 0.68), "Steel")  # modesty panel
    box_mm(mb, (w / 2 - 0.5, -d / 2 + 0.06, 0.12), (w / 2 - 0.07, d / 2 - 0.12, 0.68), "Steel")   # drawer pedestal
    mb.transform(M4((x, y, z), rz=rz), s)


def desk(name, coll, overturned=False, seed=11):
    rng = rng_for(seed)
    mb = MB()
    _desk(mb, 0, 0)
    if overturned:  # on its back, the pedestal drawers spilled
        mb.transform(M4((0, 0.4, 0.4)) @ M4(rx=-90) @ M4((0, 0, -0.4)))
        zmin = min(v.z for v in mb.verts)
        mb.transform(M4((0, 0, -zmin)))
        for i in range(2):
            box(mb, (0.9 + i * 0.35, -0.6 + rng.uniform(-0.2, 0.2), 0.08), (0.42, 0.55, 0.16), "Steel",
                rot(0, 0, rng.uniform(-30, 30)))
    return mb.finish(name, coll)


def desk_bank(name, coll, seed=12):
    """Desks in rows: a bank of six, back to back, with a low screen down the middle."""
    mb = MB()
    for i in range(3):
        for side in (-1, 1):
            _desk(mb, (i - 1) * 1.62, side * 0.42, 0, 0 if side < 0 else 180)
    box_mm(mb, (-2.45, -0.02, 0.73), (2.45, 0.02, 1.15), "Steel")
    return mb.finish(name, coll)


def chair(name, coll, seed=13):
    """An office chair: five-star base, gas post, seat and back. Placed upside down it is the
    chair stuck to the ceiling."""
    mb = MB()
    for i in range(5):
        a = i * math.tau / 5
        box_between(mb, (0, 0, 0.1), (0.32 * math.cos(a), 0.32 * math.sin(a), 0.06), 0.05, 0.04, "Steel")
        cyl(mb, (0.32 * math.cos(a), 0.32 * math.sin(a), 0.0), (0.32 * math.cos(a), 0.32 * math.sin(a), 0.06),
            0.03, n=6, m="Steel")
    cyl(mb, (0, 0, 0.08), (0, 0, 0.44), 0.03, n=8, m="Steel")
    box_mm(mb, (-0.25, -0.24, 0.44), (0.25, 0.24, 0.52), "Paint")
    box_mm(mb, (-0.23, 0.2, 0.58), (0.23, 0.26, 1.0), "Paint")
    box_mm(mb, (-0.03, 0.2, 0.46), (0.03, 0.24, 0.6), "Steel")
    return mb.finish(name, coll)


def glass_partition(name, coll, broken=False, seed=14, length=3.0, h=2.85):
    """A full-height glass office partition with a steel head and floor track and posts. The glass
    is where the coil-winding etchings go (a decal in Unreal)."""
    rng = rng_for(seed)
    mb = MB()
    L = length
    box_mm(mb, (-L / 2, -0.04, 0), (L / 2, 0.04, 0.08), "Steel")
    box_mm(mb, (-L / 2, -0.04, h - 0.08), (L / 2, 0.04, h), "Steel")
    for x in (-L / 2, 0, L / 2):
        box_mm(mb, (x - 0.03, -0.04, 0), (x + 0.03, 0.04, h), "Steel")
    for side in (-1, 1):
        xa, xb = (-L / 2 + 0.03, -0.03) if side < 0 else (0.03, L / 2 - 0.03)
        if broken and side > 0:  # this pane shattered: a ragged edge of glass left in the frame
            pts = [(xa, 0.08), (xb, 0.08)]
            for k in range(6):
                t = k / 5
                pts.append((xb - (xb - xa) * t, 0.08 + rng.uniform(0.2, 0.9) * (1 - 0.6 * abs(t - 0.5))))
            q = [mb.v((x, 0, z)) for x, z in pts]
            mb.face(q, "Glass")
            q = [mb.v((xa, 0, h - 0.08)), mb.v((xa + 0.5, 0, h - 0.08)), mb.v((xa, 0, h - 0.6))]
            mb.face(q, "Glass")
            for k in range(5):  # shards on the floor
                cx, cy = rng.uniform(xa, xb), rng.uniform(-0.8, 0.8)
                q = [mb.v((cx + rng.uniform(-0.2, 0.2), cy + rng.uniform(-0.2, 0.2), 0.01)) for _ in range(3)]
                mb.face(q, "Glass")
        else:
            q = [mb.v((xa, 0, 0.08)), mb.v((xb, 0, 0.08)), mb.v((xb, 0, h - 0.08)), mb.v((xa, 0, h - 0.08))]
            mb.face(q, "Glass")
    return mb.finish(name, coll)


def filing_cabinet(name, coll, open_=False, seed=15):
    """A four-drawer steel filing cabinet; open_: drawers pulled out and the cabinet tipped."""
    rng = rng_for(seed)
    mb = MB()
    w, d, h = 0.47, 0.62, 1.32
    t = 0.02
    box_mm(mb, (-w / 2, -d / 2 + t, 0), (w / 2, d / 2, t), "Steel")
    box_mm(mb, (-w / 2, -d / 2 + t, h - t), (w / 2, d / 2, h), "Steel")
    box_mm(mb, (-w / 2, -d / 2 + t, 0), (-w / 2 + t, d / 2, h), "Steel")
    box_mm(mb, (w / 2 - t, -d / 2 + t, 0), (w / 2, d / 2, h), "Steel")
    box_mm(mb, (-w / 2, d / 2 - t, 0), (w / 2, d / 2, h), "Steel")
    for i in range(4):
        z0 = 0.04 + i * 0.32
        pull = 0.0
        if open_:
            pull = rng.choice((0.0, 0.15, 0.45, 0.5))
        y = -d / 2 - pull
        box_mm(mb, (-w / 2 + 0.01, y, z0), (w / 2 - 0.01, y + 0.03, z0 + 0.3), "Paint")
        box_mm(mb, (-0.08, y - 0.03, z0 + 0.2), (0.08, y, z0 + 0.23), "Steel")
        if pull > 0.1:
            box_mm(mb, (-w / 2 + 0.03, y + 0.03, z0 + 0.02), (w / 2 - 0.03, y + pull + 0.02, z0 + 0.025), "Steel")
            box_mm(mb, (-w / 2 + 0.03, y + 0.03, z0), (-w / 2 + 0.05, y + pull, z0 + 0.25), "Steel")
            box_mm(mb, (w / 2 - 0.05, y + 0.03, z0), (w / 2 - 0.03, y + pull, z0 + 0.25), "Steel")
    if open_:
        mb.transform(M4((0, d / 2, 0)) @ M4(rx=8) @ M4((0, -d / 2, 0)))
        zmin = min(v.z for v in mb.verts)
        mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def ceiling_suspended(name, coll, seed=16):
    """One bay of suspended ceiling (0.6 m tiles on a T-grid, 7.5 x 7.5 m), two hundred years on:
    tiles gone or hanging, a light fitting down on its wires. Pivot at its top (the hanger line)."""
    rng = rng_for(seed)
    mb = MB()
    n = 12
    s = 0.6
    half = n * s / 2
    for i in range(n + 1):
        x = -half + i * s
        if rng.random() < 0.85:
            box_mm(mb, (x - 0.012, -half, -0.04), (x + 0.012, half, 0), "Steel")
        if rng.random() < 0.85:
            box_mm(mb, (-half, x - 0.012, -0.04), (half, x + 0.012, 0), "Steel")
    for i in range(n):
        for j in range(n):
            r = rng.random()
            cx, cy = -half + (i + 0.5) * s, -half + (j + 0.5) * s
            if (i % 4 == 1 and j % 3 == 1):
                if r < 0.5:
                    box(mb, (cx, cy, -0.06), (0.58, 1.18, 0.08), "Steel")
                elif r < 0.7:  # fitting down on its wires
                    zt = -rng.uniform(0.6, 1.5)
                    box(mb, (cx, cy, zt), (0.58, 1.18, 0.08), "Steel", rot(rng.uniform(-40, 40), rng.uniform(-30, 30), 0))
                    tube(mb, [(cx - 0.2, cy, 0), (cx - 0.2, cy, zt)], 0.005, 3, "Steel", caps=False, smooth=False)
                continue
            if r < 0.5:
                box(mb, (cx, cy, -0.02), (0.58, 0.58, 0.015), "Concrete")
            elif r < 0.62:
                ang = rng.uniform(25, 80)
                c = (cx, cy - 0.29 + 0.29 * math.cos(math.radians(ang)), -0.29 * math.sin(math.radians(ang)))
                box(mb, c, (0.58, 0.58, 0.015), "Concrete", rot(ang, 0, 0))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))  # pivot at the base: the lowest thing hanging from it
    o = mb.finish(name, coll)
    o["grid_top"] = round(-zmin, 3)   # height of the T-grid above the pivot: hang it this far below the slab
    return o


def ceiling_fallen(name, coll, seed=17):
    """A slab of fallen ceiling (3.4 x 2.6 m, 0.25 m thick) lying on the floor with one edge
    propped on debris, rebar mesh on its underside: the slab Neela lifts off the coil (PROP-05)."""
    rng = rng_for(seed)
    mb = MB()
    broken_slab(mb, 3.4, 2.6, 0.25, "NSEW", rng, 0.0, depth=0.35)
    for i in range(6):  # the bottom mesh, torn
        x = -1.5 + i * 0.6
        tube(mb, [(x, -1.25, -0.01), (x, 1.25, -0.01)], 0.012, 4, "Steel", caps=False, smooth=False)
    for i in range(5):
        y = -1.1 + i * 0.55
        tube(mb, [(-1.6, y, -0.02), (1.7 + rng.uniform(0, 0.4), y, -0.06 - rng.uniform(0, 0.2))], 0.012, 4, "Steel",
             caps=False, smooth=False)
    mb.transform(M4((0, 0, 0)) @ M4(rx=0, ry=6))
    chamfer_block(mb, (1.45, 0.4, 0.12), (0.5, 0.6, 0.26), "Concrete", rng, 0.05, 0.04, rot(0, 0, 20))
    zmin = min(v.z for v in mb.verts)
    mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def notice_board(name, coll):
    """The drowned notice board by the stairwell (ALL STAFF TO UPPER FLOORS is a decal)."""
    mb = MB()
    box_mm(mb, (-0.6, -0.03, 0.9), (0.6, 0.0, 1.8), "Paint")
    for x0, x1, z0, z1 in ((-0.63, 0.63, 0.87, 0.9), (-0.63, 0.63, 1.8, 1.83), (-0.63, -0.6, 0.87, 1.83), (0.6, 0.63, 0.87, 1.83)):
        box_mm(mb, (x0, -0.05, z0), (x1, 0.0, z1), "Steel")
    for x in (-0.5, 0.5):
        box_mm(mb, (x - 0.025, -0.02, 0), (x + 0.025, 0.02, 0.9), "Steel")
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- the street
ROAD_W, ROAD_L, CARRIAGE = 12.0, 15.0, 8.0
DECK = 1.0   # deck depth: the carriageway is 1 m above the piece's base (the underside of its beams)


def road(name, coll, broken=None, seed=21):
    """A 15 m length of the drowned street's roadway, 12 m wide: an 8 m carriageway, kerbs and
    2 m pavements, on a concrete deck with downstand beams, because the avenue runs underneath.
    broken: None, 'hole' (a broken section opening to the avenue below) or 'end' (the deck has
    collapsed, leaving a ragged end with a slab hanging into the avenue)."""
    rng = rng_for(seed)
    mb = MB()
    hw, hl = ROAD_W / 2, ROAD_L / 2
    zt = DECK
    slab_t = 0.4
    hole = None
    if broken == "hole":
        hole = (-3.2, 2.6, -2.8, 3.4)   # x0, x1, y0, y1 of the gap in the deck
    if broken == "end":
        y_end = 1.5
    else:
        y_end = hl

    def deck_cells():
        # the deck as a grid of 1.5 m cells, so a hole can have a ragged outline
        cs = 1.0
        nxc, nyc = int(ROAD_W / cs), int(ROAD_L / cs)
        cells = set()
        for i in range(nxc):
            for j in range(nyc):
                cx, cy = -hw + (i + 0.5) * cs, -hl + (j + 0.5) * cs
                if hole and hole[0] < cx < hole[1] and hole[2] < cy < hole[3]:
                    continue
                if hole and hole[0] - 1.2 < cx < hole[1] + 1.2 and hole[2] - 1.2 < cy < hole[3] + 1.2 and rng.random() < 0.35:
                    continue
                if cy > y_end + (rng.uniform(-1.6, 1.0) if broken == "end" else 0):
                    continue
                cells.add((i, j))
        return cells, cs, nxc, nyc

    cells, cs, nxc, nyc = deck_cells()
    for (i, j) in cells:
        ax, ay = -hw + i * cs, -hl + j * cs
        bx_, by_ = ax + cs, ay + cs
        cx = (ax + bx_) / 2
        on_pave = abs(cx) > CARRIAGE / 2
        top = zt + (0.15 if on_pave else 0.0)
        mtop = "Concrete" if on_pave else "Asphalt"
        mb.face([mb.v((ax, ay, top)), mb.v((bx_, ay, top)), mb.v((bx_, by_, top)), mb.v((ax, by_, top))], mtop)
        mb.face([mb.v((ax, ay, zt - slab_t)), mb.v((ax, by_, zt - slab_t)), mb.v((bx_, by_, zt - slab_t)),
                 mb.v((bx_, ay, zt - slab_t))], "Concrete")
        for di, dj, a, b in ((0, -1, (ax, ay), (bx_, ay)), (1, 0, (bx_, ay), (bx_, by_)),
                             (0, 1, (bx_, by_), (ax, by_)), (-1, 0, (ax, by_), (ax, ay))):
            ni, nj = i + di, j + dj
            if (ni, nj) in cells:
                if di != 0 and (abs(-hw + (ni + 0.5) * cs) > CARRIAGE / 2) != on_pave:
                    # the kerb face between carriageway and pavement
                    if not on_pave:
                        mb.face([mb.v((a[0], a[1], zt)), mb.v((b[0], b[1], zt)), mb.v((b[0], b[1], zt + 0.15)),
                                 mb.v((a[0], a[1], zt + 0.15))], "Concrete")
                continue
            outside = not (0 <= ni < nxc and 0 <= nj < nyc)
            straight_end = outside and (broken != "end" or dj < 0)
            if straight_end or (outside and dj == 0):
                mb.face([mb.v((a[0], a[1], zt - slab_t)), mb.v((b[0], b[1], zt - slab_t)), mb.v((b[0], b[1], top)),
                         mb.v((a[0], a[1], top))], "Concrete")
            else:
                broken_lip(mb, a, b, (di, dj), top, slab_t + (0.15 if on_pave else 0), rng, depth=0.6, seg=0.5)
    # kerb stones along the carriageway edges, where the deck survives
    for side in (-1, 1):
        x = side * CARRIAGE / 2
        y = -hl
        while y < hl - 0.01:
            i = int((x - side * 0.1 + hw) / cs)
            j = int((y + 0.5 + hl) / cs)
            if (i, j) in cells and rng.random() > 0.04:
                chamfer_block(mb, (x + side * 0.08, y + 0.5, zt + 0.1), (0.16, 0.98, 0.22), "Concrete", rng, 0.02, 0.01)
            y += 1.0
    # downstand beams under the deck (the avenue's ceiling)
    for bxp in (-4.5, -1.5, 1.5, 4.5):
        segs = []
        y = -hl
        cur = None
        while y < hl:
            j = int((y + hl) / cs)
            i = int((bxp + hw) / cs)
            ok = (i, j) in cells
            if ok and cur is None:
                cur = y
            if not ok and cur is not None:
                segs.append((cur, y))
                cur = None
            y += cs
        if cur is not None:
            segs.append((cur, hl))
        for a_, b_ in segs:
            box_mm(mb, (bxp - 0.25, a_, 0), (bxp + 0.25, b_, zt - slab_t), "Concrete")
            if b_ < hl - 0.1:
                for k in range(3):
                    rebar(mb, (bxp + rng.uniform(-0.15, 0.15), b_ - 0.1, rng.uniform(0.1, 0.5)), (0, 1, 0), 1.0, rng)
            if a_ > -hl + 0.1:
                for k in range(3):
                    rebar(mb, (bxp + rng.uniform(-0.15, 0.15), a_ + 0.1, rng.uniform(0.1, 0.5)), (0, -1, 0), 1.0, rng)
    if broken == "hole":  # a piece of the deck hanging into the hole by its rebar
        s = mb.mark()
        broken_slab(mb, 3.2, 2.6, slab_t, "NEW", rng, 0, depth=0.4)
        mb.transform(M4((-0.3, hole[2], zt - slab_t)) @ M4(rx=-48) @ M4((0, 1.3, 0)), s)
    if broken == "end":
        s = mb.mark()
        broken_slab(mb, 7.0, 4.0, slab_t, "NEW", rng, 0, depth=0.6)
        box_mm(mb, (-3.3, -2, slab_t), (3.3, 2, slab_t + 0.02), "Asphalt")
        mb.transform(M4((0.5, y_end - 0.6, zt - slab_t)) @ M4(rx=-38, ry=6) @ M4((0, 2.0, 0)), s)
    # the pivot stays at the underside of the deck beams for every variant, so they line up;
    # slabs hanging into the avenue reach below it
    o = mb.finish(name, coll)
    o["deck_top_above_base"] = DECK
    return o


def kerb(name, coll, broken=False, seed=22):
    """A loose kerb stone, 1 m long (for dressing broken edges)."""
    rng = rng_for(seed)
    mb = MB()
    if broken:
        chamfer_block(mb, (0, 0, 0.11), (0.62, 0.16, 0.22), "Concrete", rng, 0.02, 0.02, rot(0, 0, 0))
        chamfer_block(mb, (0.42, 0.12, 0.09), (0.3, 0.16, 0.18), "Concrete", rng, 0.02, 0.02, rot(0, 12, 40))
    else:
        chamfer_block(mb, (0, 0, 0.11), (0.98, 0.16, 0.22), "Concrete", rng, 0.02, 0.005)
    return mb.finish(name, coll)


def lamp_post(name, coll, bent=False, seed=23):
    """An 8 m street lamp with an arm and a head; bent: folded over at about 2.5 m."""
    mb = MB()
    cyl(mb, (0, 0, 0), (0, 0, 0.6), 0.2, 0.17, 8, "Steel")
    upper = mb.mark()
    cyl(mb, (0, 0, 0.6), (0, 0, 8.0), 0.11, 0.06, 8, "Steel")
    tube(mb, [(0, 0, 7.6), (0, -0.4, 8.15), (0, -1.0, 8.35), (0, -1.6, 8.3)], 0.045, 6, "Steel")
    box(mb, (0, -1.75, 8.22), (0.32, 0.7, 0.14), "Steel")
    q = [mb.v((-0.12, -2.05, 8.14)), mb.v((0.12, -2.05, 8.14)), mb.v((0.12, -1.45, 8.14)), mb.v((-0.12, -1.45, 8.14))]
    mb.face(q, "Glass")
    if bent:
        mb.transform(M4((0, 0, 2.5)) @ M4(rx=-62, rz=0) @ M4((0, 0, -2.5)), upper)
        zmin = min(v.z for v in mb.verts)
        if zmin < 0:
            mb.transform(M4((0, 0, -zmin)))
    return mb.finish(name, coll)


def shopfront(name, coll, broken=False, seed=24):
    """One 7.5 m shop bay on the avenue under the street: piers, a sign fascia, a glazed front with
    a door, and a roller-shutter box. 7 m tall, so the deck above meets its top."""
    rng = rng_for(seed)
    mb = MB()
    w, h, dep = BAY, 7.0, 0.6
    hw = w / 2
    for x in (-hw, hw - 0.6):
        box_mm(mb, (x, 0, 0), (x + 0.6, dep, h), "Concrete")
    box_mm(mb, (-hw, 0, 0), (hw, dep + 2.0, 0.15), "Concrete")             # floor of the shop
    box_mm(mb, (-hw + 0.6, -0.05, 4.3), (hw - 0.6, dep, 5.4), "Paint")      # sign fascia
    box_mm(mb, (-hw + 0.6, 0.1, 5.4), (hw - 0.6, dep, h), "Concrete")
    box_mm(mb, (-hw + 0.6, -0.2, 3.85), (hw - 0.6, 0.25, 4.3), "Steel")     # shutter box
    xs = [-hw + 0.6 + i * (w - 1.2) / 4 for i in range(5)]
    for x in xs:
        box_mm(mb, (x - 0.04, 0.25, 0.15), (x + 0.04, 0.35, 3.85), "Steel")
    box_mm(mb, (-hw + 0.6, 0.25, 0.15), (hw - 0.6, 0.35, 0.6), "Steel")
    box_mm(mb, (-hw + 0.6, 0.25, 3.0), (hw - 0.6, 0.35, 3.1), "Steel")
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        door = i == 1
        if broken and rng.random() < 0.6:
            continue
        za = 0.15 if door else 0.6
        mb.face([mb.v((xa + 0.04, 0.3, za)), mb.v((xb - 0.04, 0.3, za)), mb.v((xb - 0.04, 0.3, 3.0)),
                 mb.v((xa + 0.04, 0.3, 3.0))], "Glass")
    # roller shutter, half down; broken: torn and hanging off one side
    zs = 3.85 - (1.4 if not broken else 0.9)
    if broken:
        s = mb.mark()
        box_mm(mb, (-hw + 0.7, 0.0, zs), (0.5, 0.06, 3.85), "Steel")
        mb.transform(M4((-hw + 0.7, 0, 3.85)) @ M4(ry=-24) @ M4((hw - 0.7, 0, -3.85)), s)
        s = mb.mark()  # the fascia, hanging by one end
        box_mm(mb, (-1.0, -0.4, 4.2), (hw - 0.7, -0.3, 5.1), "Paint")
        mb.transform(M4((hw - 0.7, -0.35, 5.1)) @ M4(ry=18) @ M4((-(hw - 0.7), 0.35, -5.1)), s)
        for k in range(4):
            chamfer_block(mb, (rng.uniform(-3, 3), rng.uniform(-1.5, -0.3), 0.15), (rng.uniform(0.3, 0.8),) * 2 + (0.3,),
                          "Concrete", rng, 0.04, 0.05, rot(0, 0, rng.uniform(0, 90)))
    else:
        box_mm(mb, (-hw + 0.6, 0.0, zs), (hw - 0.6, 0.06, 3.85), "Steel")
    return mb.finish(name, coll)


def deck_column(name, coll, h=7.0):
    """A round column with a flared head, holding the street deck over the avenue."""
    mb = MB()
    lathe(mb, [(0.0, 0.0), (0.7, 0.0), (0.7, 0.35), (0.45, 0.45), (0.45, h - 1.3), (0.55, h - 0.9),
               (1.1, h - 0.25), (1.1, h), (0.0, h)], 16, "Concrete")
    return mb.finish(name, coll)


def bus_shell(name, coll, on_side=False, seed=25):
    """A 12 m city bus, stripped to its shell: floor, roof, window pillars, panels, wheels.
    on_side: lying on its left side, as in the avenue under the street (Chapter 2)."""
    rng = rng_for(seed)
    mb = MB()
    L, Wb, H = 12.0, 2.55, 3.1
    hl, hw = L / 2, Wb / 2
    zf_ = 0.55
    box_mm(mb, (-hl, -hw, zf_), (hl, hw, zf_ + 0.15), "Steel")                     # floor
    loft(mb, [[(-hl, -hw, H - 0.15), (-hl, hw, H - 0.15), (-hl, hw - 0.25, H), (-hl, -hw + 0.25, H)],
              [(hl, -hw, H - 0.15), (hl, hw, H - 0.15), (hl, hw - 0.25, H), (hl, -hw + 0.25, H)]], "Paint")  # roof
    for side in (-1, 1):
        y = side * hw
        box_mm(mb, (-hl, y - 0.03, zf_), (hl, y + 0.03, 1.45), "Paint")             # lower panels
        box_mm(mb, (-hl, y - 0.03, H - 0.45), (hl, y + 0.03, H - 0.15), "Paint")    # cant rail
        n = 7
        for i in range(n + 1):
            x = -hl + 0.3 + i * (L - 0.6) / n
            if side > 0 and -3.6 < x < -2.2:
                continue
            box_mm(mb, (x - 0.06, y - 0.04, 1.45), (x + 0.06, y + 0.04, H - 0.45), "Steel")
        for i in range(n):
            if rng.random() < 0.25:
                xa = -hl + 0.3 + i * (L - 0.6) / n + 0.07
                xb = xa + (L - 0.6) / n - 0.14
                mb.face([mb.v((xa, y, 1.5)), mb.v((xb, y, 1.5)), mb.v((xb, y, 1.5 + rng.uniform(0.3, 1.0))),
                         mb.v((xa, y, 1.5 + rng.uniform(0.2, 1.1)))], "Glass")
    for x in (-hl, hl):  # ends: panel up to the windscreen, windscreen frame
        sx = 1 if x > 0 else -1
        box_mm(mb, (x - 0.04 * sx - 0.02, -hw, zf_), (x - 0.04 * sx + 0.02, hw, 1.3), "Paint")
        for yy in (-hw + 0.1, 0, hw - 0.1):
            box_mm(mb, (x - 0.06, yy - 0.06, 1.3), (x + 0.06, yy + 0.06, H - 0.15), "Steel")
    for x in (-hl + 2.6, hl - 3.0):
        for side in (-1, 1):
            cyl(mb, (x, side * (hw - 0.15), 0.5), (x, side * (hw - 0.45), 0.5), 0.5, n=14, m="Steel")
    if on_side:
        mb.transform(M4(rx=90))
        zmin = min(v.z for v in mb.verts)
        mb.transform(M4((0, 0, -zmin)))
        ys = [v.y for v in mb.verts]
        mb.transform(M4((0, -(max(ys) + min(ys)) / 2, 0)))
    return mb.finish(name, coll)


def car_shell(name, coll, seed=26):
    """A small car, stripped and sunk: body tub, roof on thin pillars, no glass, wheels."""
    mb = MB()
    L, Wc = 4.4, 1.8
    hl, hw = L / 2, Wc / 2
    loft(mb, [[(-hl, -hw, 0.3), (hl, -hw, 0.3), (hl, hw, 0.3), (-hl, hw, 0.3)],
              [(-hl, -hw, 0.85), (hl - 0.1, -hw, 0.8), (hl - 0.1, hw, 0.8), (-hl, hw, 0.85)],
              [(-hl + 0.05, -hw + 0.05, 1.0), (hl - 0.3, -hw + 0.05, 0.95), (hl - 0.3, hw - 0.05, 0.95),
               (-hl + 0.05, hw - 0.05, 1.0)]], "Paint")
    roof = [(-1.1, -hw + 0.15, 1.45), (0.6, -hw + 0.15, 1.45), (0.6, hw - 0.15, 1.45), (-1.1, hw - 0.15, 1.45)]
    loft(mb, [roof, [(p[0], p[1], p[2] + 0.05) for p in roof]], "Paint")
    for side in (-1, 1):
        box_between(mb, (-1.9, side * (hw - 0.1), 0.98), (-1.1, side * (hw - 0.15), 1.45), 0.07, 0.07, "Steel")
        box_between(mb, (1.4, side * (hw - 0.1), 0.95), (0.6, side * (hw - 0.15), 1.45), 0.07, 0.07, "Steel")
        box_between(mb, (-0.25, side * (hw - 0.1), 0.98), (-0.25, side * (hw - 0.15), 1.45), 0.07, 0.07, "Steel")
    for x in (-1.35, 1.35):
        for side in (-1, 1):
            cyl(mb, (x, side * (hw - 0.05), 0.32), (x, side * (hw - 0.27), 0.32), 0.32, n=12, m="Steel")
    return mb.finish(name, coll)


# ---------------------------------------------------------------------------- the family
def build(coll):
    """Every modern piece. Returns [(object, sheet, note)]."""
    P = "KIT_UW_Modern_"
    out = []

    def add(o, sheet, note):
        out.append((o, sheet, note))

    add(office_tower(P + "Tower_StoneHand", coll, bays=(3, 4), floors=13, seed=101, pane_broken=0.45,
                     roof_holes=[(1, 5), (2, 5), (1, 6)], holes=[(13, 3, 5), (13, 3, 6), (12, 3, 5)],
                     force_broken=[("S", 13, 1), ("S", 13, 2)], core=(2, 1), atrium=(4, 10, [(0, 6), (0, 7), (1, 6), (1, 7)])),
        "towers", "The tower at the stone hand: ground floor + 13 floors; the top floor is Neela's office")
    add(office_tower(P + "Tower_A_Whole", coll, bays=(4, 4), floors=21, seed=102, pane_broken=0.35, core=(3, 3)),
        "towers", "A whole tower, 21 floors over the lobby, its roof intact")
    add(office_tower(P + "Tower_B_Broken", coll, bays=(4, 4), floors=28, seed=103, pane_broken=0.5,
                     fracture=(84.0, 0.55, -0.35), core=(3, 3), holes=[(9, 1, 5), (9, 2, 5), (15, 5, 1)]),
        "towers", "Snapped off at an angle like a broken tooth: torn slabs, snapped columns, hanging beams")
    add(office_tower(P + "Tower_C_Leaning", coll, bays=(3, 4), floors=22, seed=104, pane_broken=0.55,
                     fracture=(72.0, -0.6, 0.25), core=(2, 3), lean=7.0),
        "towers", "Broken and leaning 7 degrees east, baked in")
    add(office_tower(P + "Tower_D_Stump", coll, bays=(3, 3), floors=6, seed=105, pane_broken=0.7,
                     fracture=(22.0, 0.45, 0.3), core=(2, 2)),
        "towers", "A stump a few floors high, for the abyss rim and the spire platform's mooring")
    add(office_tower(P + "Block_Low", coll, bays=(2, 4), floors=2, seed=106, pane_broken=0.5,
                     fracture=(13.5, 0.15, -0.08), core=(1, 3)),
        "towers", "A low block for the street sides: lobby + 2 floors, top broken")

    add(floor_slab(P + "FloorSlab_A_Whole", coll, ""), "structure", "One bay of floor, 7.5 x 7.5 m")
    add(floor_slab(P + "FloorSlab_B_BrokenEdge", coll, "E", seed=31), "structure", "Torn along one side, rebar out")
    add(floor_slab(P + "FloorSlab_C_BrokenCorner", coll, "NE", seed=32), "structure", "Corner gone")
    add(floor_slab(P + "FloorSlab_D_Collapsed", coll, "E", seed=33, collapsed=True), "structure",
        "Dropped 32 degrees, hanging from its west edge")
    add(column(P + "Column_A", coll), "structure", "Concrete column, one storey")
    add(column(P + "Column_B_Snapped", coll, broken=True), "structure", "Snapped, rebar cage showing")
    add(column_grid(P + "ColumnGrid_A", coll), "structure", "2 x 2 bay frame, one storey")
    add(column_grid(P + "ColumnGrid_B_Broken", coll, broken=True), "structure", "Two columns gone, beams down")
    add(stair_core_piece(P + "StairCore_A", coll), "structure", "Stair core, one storey; stacks")
    add(stair_core_piece(P + "StairCore_B_Broken", coll, broken=True), "structure", "Walls broken, upper flight fallen")
    add(road(P + "Road_A", coll), "street", "15 m of the drowned street on its deck")
    add(road(P + "Road_B_BrokenHole", coll, broken="hole", seed=41), "street", "Broken roadway opening to the avenue")
    add(road(P + "Road_C_BrokenEnd", coll, broken="end", seed=42), "street", "Collapsed end, slab hanging")
    add(kerb(P + "Kerb_A", coll), "street", "Kerb stone, 1 m")
    add(kerb(P + "Kerb_B_Broken", coll, broken=True), "street", "Broken kerb stone")
    add(lamp_post(P + "LampPost_A", coll), "street", "8 m street lamp")
    add(lamp_post(P + "LampPost_B_Bent", coll, bent=True), "street", "Folded over")
    add(shopfront(P + "Shopfront_A", coll), "street", "Avenue shop bay, 7.5 m")
    add(shopfront(P + "Shopfront_B_Broken", coll, broken=True), "street", "Shutter torn, sign hanging")
    add(deck_column(P + "DeckColumn_A", coll), "street", "Holds the street deck over the avenue")
    add(bus_shell(P + "Bus_A", coll), "street", "12 m bus shell")
    add(bus_shell(P + "Bus_B_OnSide", coll, on_side=True), "street", "On its side, as in the avenue")
    add(car_shell(P + "Car_A", coll), "street", "Car shell")

    add(desk(P + "Desk_A", coll), "office", "Office desk 1.6 x 0.8 m")
    add(desk(P + "Desk_B_Overturned", coll, overturned=True), "office", "On its back")
    add(desk_bank(P + "DeskBank_A", coll), "office", "Six desks in rows")
    add(chair(P + "Chair_A", coll), "office", "Office chair (flip it for the ceiling)")
    add(glass_partition(P + "Partition_Glass_A", coll), "office", "Glass partition for the etchings")
    add(glass_partition(P + "Partition_Glass_B_Broken", coll, broken=True), "office", "One pane shattered")
    add(filing_cabinet(P + "FilingCabinet_A", coll), "office", "Four-drawer cabinet")
    add(filing_cabinet(P + "FilingCabinet_B_Open", coll, open_=True), "office", "Drawers out, tipped")
    add(ceiling_suspended(P + "Ceiling_A_Suspended", coll), "office", "One bay of failing ceiling")
    add(ceiling_fallen(P + "Ceiling_B_FallenSlab", coll), "office", "Fallen slab over the coil (PROP-05)")
    add(notice_board(P + "NoticeBoard_A", coll), "office", "By the stairwell")
    return out

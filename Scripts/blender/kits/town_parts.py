"""Five Hearts: Jaladhi town and market kit, the piece generators.

Every function here adds one kit piece (or a part of one) into a MeshBuilder, in the piece's
own local space. town_kit.py calls them with fixed numbers to make the exported variants, and
the same functions take other numbers to make any size the levels need.

The town is built from salvage on the stone kings by people who repair everything, so the
pieces are never clean: planks differ, sheets overlap and rust, joints are spliced, sleeved or
lashed, and drowned-age panels (smooth, rounded, sealed with dark sealant) sit next to boards.

Conventions (see Docs/build/kit-town.md):
- metres, Z up; a piece's front faces -Y;
- the pivot (local origin) is at the base centre, except: floors and bridges pivot on their
  walking surface (so they snap to the floor heights in jaladhi_constants), doors and shutters
  on the base of the hinge side (so they swing), wall-mounted pieces on the wall face, and hung
  pieces (lanterns, strings, rope ladders) at the point they hang from.
"""
import math

from mathutils import Vector

from town_mesh import (ALGAE, CLAY, CLOTH, CLOTH_COLS, CONCRETE, GALV, METAL_DARK, MB, NET_COLS,
                       PAINT, PANEL_COLS, PAPER_COLS, R, ROPE, ROPE_OLD, ROPE_SYN, RUST, RUST_DARK,
                       S, SEALANT, STONE, STONE_WET, T, WOOD, WOOD_DARK, WOOD_NEW, WOOD_OLD, beam,
                       box, box_at, catenary, cylinder, ellipsoid, hnoise, holed_panel, lathe, mix,
                       panel_slab, rod, rough_box, sheet, torus, tube, vary)

PT = 0.03            # deck plank thickness
JOIST_H = 0.12
BEARER_H = 0.15
DECK_DEPTH = PT + JOIST_H + BEARER_H   # 0.30: a deck's walking surface sits this far above its posts
WALL_H = 2.4
WALL_W = 2.0
BRASS = (0.72, 0.58, 0.32)
JUTE = (0.68, 0.58, 0.42)
WICKER = (0.66, 0.54, 0.36)
GLASS = (0.16, 0.30, 0.34)


def _lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [(a + b) / 2]


def _cut(spans, a, b):
    """Remove the interval (a, b) from a list of (lo, hi) spans."""
    out = []
    for lo, hi in spans:
        if b <= lo or a >= hi:
            out.append((lo, hi))
            continue
        if a > lo:
            out.append((lo, a))
        if b < hi:
            out.append((b, hi))
    return out


# =============================================================================== stilts

def stilt_post(mb, rng, L, kind="timber", r=0.12, footing=True, splice=True, lash=True, M=None):
    """A stilt: a salvaged pole or pipe from the drowned roofs up to a floor.
    timber: round pole on a broken-concrete footing, spliced from two lengths in a rusted
    sleeve, lashed near the top. pipe: drowned-age pipe in mismatched lengths, flanged."""
    s = MB()
    if kind == "timber":
        z0 = 0.0
        if footing:
            rough_box(s, "stone", vary(CONCRETE, rng), (0.56, 0.56, 0.12), T(0, 0, 0.06), div=(2, 2, 1),
                      amp=0.015, seed=rng.randint(0, 999))
            z0 = 0.1
        if splice and L > 4.5:
            zs = L * rng.uniform(0.35, 0.55)
            cylinder(s, "wood", vary(WOOD_OLD, rng), r, zs - z0, T(0, 0, z0), n=8, ch=0.012, r2=r * 0.96)
            cylinder(s, "wood", vary(WOOD, rng), r * 0.95, L - zs, T(0, 0, zs), n=8, ch=0.012, r2=r * 0.88)
            cylinder(s, "metal", vary(RUST, rng), r + 0.022, 0.5, T(0, 0, zs - 0.25), n=8, ch=0.008)
            for a, dz in ((0, 0.13), (180, -0.13)):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                box_at(s, "metal", METAL_DARK, (ca * (r + 0.035), sa * (r + 0.035), zs + dz), (0.035, 0.035, 0.035))
        else:
            cylinder(s, "wood", vary(WOOD, rng), r, L - z0, T(0, 0, z0), n=8, ch=0.012, r2=r * 0.9)
        if lash:
            for zz in (L - 0.24, L - 0.52):
                cylinder(s, "rope", vary(ROPE, rng), r * 0.9 + 0.014, 0.1, T(0, 0, zz), n=8)
    else:
        box_at(s, "metal", vary(RUST_DARK, rng), (0, 0, 0.0125), (0.46, 0.46, 0.025), ch=0.004)
        z = 0.025
        while z < L - 0.05:
            h = min(3.6 * rng.uniform(0.75, 1.1), L - z)
            if L - (z + h) < 0.6:
                h = L - z
            c = rng.choice([GALV, RUST, PAINT["teal"], RUST, GALV, PAINT["red"]])
            cylinder(s, "metal", vary(c, rng), r, h, T(0, 0, z), n=12)
            if z + h < L - 0.05:
                cylinder(s, "metal", vary(RUST_DARK, rng), r * 1.55, 0.06, T(0, 0, z + h - 0.03), n=12, ch=0.006)
            z += h
        box_at(s, "metal", vary(RUST_DARK, rng), (0, 0, L - 0.01), (0.3, 0.3, 0.02))
    mb.merge(s, M)


def stilt_frame(mb, rng, W, H, n_posts=3, kind="timber", brace="timber", ties=None, M=None):
    """A braced bent: a row of stilts tied by walers and X-braced, with knee braces under the
    deck bearer that sits on the post tops. The frame is H tall (post tops) and W wide."""
    s = MB()
    xs = _lin(-W / 2, W / 2, n_posts)
    r = 0.12
    cap = 0.15
    for x in xs:
        p = MB()
        stilt_post(p, rng, H - cap, kind=kind, r=r, lash=False)
        s.merge(p, T(x, 0, 0))
    # cap beam on the post tops; a deck's bearer sits on it
    box_at(s, "wood", vary(WOOD_DARK, rng), (0, 0, H - cap / 2), (W + 0.5, 0.14, cap), ch=0.01)
    if ties is None:
        ties = [0.8, round(H * 0.45, 2), H - 2.3]
    face = r + 0.028
    for k, z in enumerate(ties):
        y = -face if k % 2 == 0 else face
        beam(s, "wood", vary(WOOD_OLD, rng), (xs[0] - 0.25, y, z), (xs[-1] + 0.25, y, z), 0.05, 0.18, ch=0.008)
        for x in xs:
            cylinder(s, "rope", vary(ROPE, rng), r * 0.97 + 0.014, 0.24, T(x, 0, z - 0.12), n=8)
    for k in range(len(ties) - 1):
        za, zb = ties[k] + 0.14, ties[k + 1] - 0.14
        for i in range(len(xs) - 1):
            x0, x1 = xs[i] + 0.12, xs[i + 1] - 0.12
            if brace == "timber":
                beam(s, "wood", vary(WOOD, rng), (x0, -(face + 0.05), za), (x1, -(face + 0.05), zb), 0.04, 0.14, ch=0.006)
                beam(s, "wood", vary(WOOD, rng), (x1, face + 0.05, za), (x0, face + 0.05, zb), 0.04, 0.14, ch=0.006)
            else:
                for (a, b, y) in (((x0, za), (x1, zb), -face), ((x1, za), (x0, zb), face)):
                    pa, pb = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
                    rod(s, "metal", vary(METAL_DARK, rng), pa, pb, 0.011, n=4, caps=False)
                    mid, d = (pa + pb) / 2, (pb - pa).normalized()
                    rod(s, "metal", vary(RUST, rng), mid - d * 0.12, mid + d * 0.12, 0.026, n=6)
    for x in xs:
        for sg in (-1, 1):
            if (x == xs[0] and sg < 0) or (x == xs[-1] and sg > 0):
                continue
            beam(s, "wood", vary(WOOD, rng), (x + sg * 0.08, 0, H - 1.05), (x + sg * 0.75, 0, H - cap - 0.02), 0.05, 0.12, ch=0.006)
    mb.merge(s, M)


def anchor_bracket(mb, rng, M=None):
    """How the town bolts to the stone: a salvaged steel shoe bolted into the king's stone, with
    a short post stub clamped in it and lashed. Base centre on the stone."""
    s = MB()
    box_at(s, "metal", vary(RUST, rng), (0, 0, 0.01), (0.42, 0.42, 0.02), ch=0.004)
    for x, y in ((-0.16, -0.16), (0.16, -0.16), (-0.16, 0.16), (0.16, 0.16)):
        cylinder(s, "metal", METAL_DARK, 0.018, 0.035, T(x, y, 0.02), n=6)
    for sx in (-1, 1):
        box_at(s, "metal", vary(RUST, rng), (sx * 0.085, 0, 0.17), (0.012, 0.16, 0.3), ch=0.003)
        for z in (0.1, 0.25):
            rod(s, "metal", METAL_DARK, (sx * 0.1, 0, z), (sx * 0.075, 0, z), 0.015, n=6)
    box_at(s, "wood", vary(WOOD_OLD, rng), (0, 0, 0.42), (0.15, 0.15, 0.8), ch=0.01)
    cylinder(s, "rope", vary(ROPE, rng), 0.1, 0.12, T(0, 0, 0.36), n=8)
    mb.merge(s, M)


# =============================================================================== floors

def deck(mb, rng, W, D, bearers=True, hatch=None, patches=True, M=None):
    """A floor or deck module. Walking surface at z = 0 (the pivot); planks along X with gaps,
    some spliced or replaced; joists along Y; bearers along X that sit on posts or frames.
    hatch = (x0, x1, y0, y1) cuts a trap with a lid and a net box hung below it (Kiran's
    net hatch in Neela's deck). Returns {'bearers_y': [...]}: where frames go."""
    s = MB()
    n = max(2, int(round(W / 0.5)) + 1)
    xs = _lin(-W / 2 + 0.03, W / 2 - 0.03, n)
    y = -D / 2
    rows = []
    while y < D / 2 - 0.04:
        w = rng.uniform(0.15, 0.24)
        if D / 2 - (y + w) < 0.09:
            w = D / 2 - y
        rows.append((y, y + w))
        y += w + rng.uniform(0.008, 0.016)
    for (y0, y1) in rows:
        yc, pw = (y0 + y1) / 2, y1 - y0
        segs = [(-W / 2, W / 2)]
        if rng.random() < 0.4 and len(xs) > 3:
            xj = rng.choice(xs[1:-1])
            segs = [(-W / 2, xj - 0.004), (xj + 0.004, W / 2)]
        if hatch and y1 > hatch[2] - 0.004 and y0 < hatch[3] + 0.004:
            segs = _cut(segs, hatch[0] - 0.006, hatch[1] + 0.006)
        for (a, b) in segs:
            if b - a < 0.05:
                continue
            a2 = a + (rng.uniform(-0.03, 0.02) if a <= -W / 2 + 1e-6 else 0)
            b2 = b + (rng.uniform(-0.02, 0.03) if b >= W / 2 - 1e-6 else 0)
            t = rng.uniform(0.028, 0.034)
            c = vary(rng.choice([WOOD, WOOD, WOOD_OLD, WOOD_OLD, WOOD_NEW]), rng, 0.12)
            yaw = rng.uniform(-0.6, 0.6) / max(1.0, b2 - a2)
            box(s, "wood", c, (b2 - a2, pw, t),
                T((a2 + b2) / 2, yc, -t / 2 + rng.uniform(-0.002, 0.002)) @ R(rng.uniform(-0.7, 0.7), rng.uniform(-0.2, 0.2), yaw),
                ch=0.006)
    jz = -PT - JOIST_H / 2
    if hatch:
        hx0, hx1, hy0, hy1 = hatch
        xs = [x for x in xs if not (hx0 - 0.08 < x < hx1 + 0.08)] + [hx0 - 0.04, hx1 + 0.04]
        # lid: boards across the hole on two battens, with a rope pull
        lc = vary(WOOD_NEW, rng)
        nb = max(2, int(round((hy1 - hy0) / 0.17)))
        for i in range(nb):
            ya = hy0 + 0.006 + (hy1 - hy0 - 0.012) * i / nb
            yb = hy0 + 0.006 + (hy1 - hy0 - 0.012) * (i + 1) / nb - 0.008
            box_at(s, "wood", vary(lc, rng, 0.06), ((hx0 + hx1) / 2, (ya + yb) / 2, -PT / 2), (hx1 - hx0 - 0.014, yb - ya, PT), ch=0.005)
        for x in (hx0 + 0.1, hx1 - 0.1):
            box_at(s, "wood", vary(WOOD_OLD, rng), (x, (hy0 + hy1) / 2, -PT - 0.02), (0.05, hy1 - hy0 - 0.06, 0.04))
        cx, cy = (hx0 + hx1) / 2, (hy0 + hy1) / 2
        tube(s, "rope", vary(ROPE, rng), [(cx - 0.06, cy, -0.005), (cx - 0.05, cy, 0.04), (cx, cy, 0.06), (cx + 0.05, cy, 0.04),
                                          (cx + 0.06, cy, -0.005)], 0.011, n=5)
        # the net box hung below: a dark box over the water
        bz0, bz1 = -0.68, -PT - 0.02
        for yy in (hy0 - 0.03, hy1 + 0.03):
            box_at(s, "wood", vary(WOOD_DARK, rng), (cx, yy, (bz0 + bz1) / 2), (hx1 - hx0 + 0.08, 0.025, bz1 - bz0))
        for xx in (hx0 - 0.03, hx1 + 0.03):
            box_at(s, "wood", vary(WOOD_DARK, rng), (xx, cy, (bz0 + bz1) / 2), (0.025, hy1 - hy0 + 0.04, bz1 - bz0))
        for i in range(5):
            yy = hy0 + (hy1 - hy0) * (i + 0.5) / 5
            box_at(s, "wood", vary(WOOD_DARK, rng), (cx, yy, bz0 - 0.015), (hx1 - hx0 + 0.06, (hy1 - hy0) / 5 - 0.03, 0.025))
        for yy in (hy0 - 0.065, hy1 + 0.065):  # trimmers
            box_at(s, "wood", vary(WOOD, rng), (cx, yy, jz), (hx1 - hx0 + 0.13, 0.05, JOIST_H))
    for x in xs:
        spans = [(-D / 2, D / 2)]
        if hatch and hatch[0] - 0.08 < x < hatch[1] + 0.08 and x not in (hatch[0] - 0.04, hatch[1] + 0.04):
            spans = _cut(spans, hatch[2] - 0.04, hatch[3] + 0.04)
        for a, b in spans:
            box_at(s, "wood", vary(WOOD_OLD, rng, 0.08), (x, (a + b) / 2, jz), (0.05, b - a, JOIST_H))
    rz = -PT - 0.08
    for sy in (-1, 1):
        box_at(s, "wood", vary(WOOD_OLD, rng), (0, sy * (D / 2 + 0.016), rz), (W + 0.06, 0.03, 0.16), ch=0.006)
    for sx in (-1, 1):
        box_at(s, "wood", vary(WOOD_OLD, rng), (sx * (W / 2 + 0.016), 0, rz), (0.03, D + 0.002, 0.16), ch=0.006)
    bys = []
    if bearers:
        bys = [-D / 2 + 0.25, D / 2 - 0.25] + ([0.0] if D > 3.6 else [])
        for by in bys:
            box_at(s, "wood", vary(WOOD_DARK, rng), (0, by, -PT - JOIST_H - BEARER_H / 2), (W + 0.2, 0.1, BEARER_H), ch=0.01)
    if patches:
        for _ in range(int(W * D / 5) + 1):
            px, py = rng.uniform(-W / 2 + 0.3, W / 2 - 0.3), rng.uniform(-D / 2 + 0.3, D / 2 - 0.3)
            if hatch and hatch[0] - 0.4 < px < hatch[1] + 0.4 and hatch[2] - 0.4 < py < hatch[3] + 0.4:
                continue
            box_at(s, "metal", vary(rng.choice([RUST, GALV, RUST]), rng), (px, py, 0.003),
                   (rng.uniform(0.22, 0.4), rng.uniform(0.18, 0.3), 0.004), rot=(0, 0, rng.uniform(-15, 15)))
    mb.merge(s, M)
    return {"bearers_y": bys}


def sea_step(mb, rng, W=3.0, drop=0.55, M=None):
    """A boarded step hung off a deck's front edge, 'drop' below the walking surface, to sit on
    with your feet in the sea or to step down into a boat. Pivot: the deck edge, walking height."""
    s = MB()
    hx = _lin(-W / 2 + 0.2, W / 2 - 0.2, 3 if W > 2.4 else 2)
    for x in hx:
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, -0.03, -drop / 2 - 0.12), (0.05, 0.04, drop + 0.2), ch=0.005)
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, -0.22, -drop - 0.06), (0.05, 0.42, 0.08), ch=0.005)
        beam(s, "wood", vary(WOOD, rng), (x, -0.05, -0.28), (x, -0.38, -drop - 0.02), 0.04, 0.08, ch=0.004)
    for yy in (-0.13, -0.33):
        box_at(s, "wood", vary(rng.choice([WOOD, WOOD_NEW]), rng), (rng.uniform(-0.02, 0.02), yy, -drop + 0.0175),
               (W, 0.18, 0.035), ch=0.006)
    mb.merge(s, M)


def railing(mb, rng, L=2.0, kind="rope", h=0.95, M=None):
    """A deck edge rail, L long along X, outer face to -Y; base on the walking surface."""
    s = MB()
    npst = max(2, int(round(L / 1.2)) + 1)
    xs = _lin(-L / 2 + 0.04, L / 2 - 0.04, npst)
    for x in xs:
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, 0, (h - 0.2) / 2), (0.07, 0.07, h + 0.2), ch=0.008)
    if kind == "plank":
        box_at(s, "wood", vary(WOOD, rng), (0, 0, h + 0.02), (L + 0.06, 0.1, 0.04), ch=0.006)
        box_at(s, "wood", vary(WOOD_NEW, rng), (0, -0.05, 0.5), (L + 0.02, 0.025, 0.09), ch=0.005)
    else:
        for z, sag in ((h - 0.06, 0.06), (0.48, 0.05)):
            for i in range(len(xs) - 1):
                tube(s, "rope", vary(ROPE, rng), catenary((xs[i], 0, z), (xs[i + 1], 0, z), sag, 8), 0.012, n=5)
            for x in xs:
                cylinder(s, "rope", vary(ROPE, rng), 0.05, 0.06, T(x, 0, z - 0.03), n=8)
    mb.merge(s, M)


# =============================================================================== walls

def _corr_grid(w, h, pitch=0.1, amp=0.018, spp=4, wall=True):
    """Corrugated sheet points. wall: in XZ, ridges vertical, depth toward -Y.
    roof: in XY, ridges along +Y, height up +Z."""
    nu = max(2, int(round(w / pitch * spp)))
    rows = []
    for i in range(nu + 1):
        x = -w / 2 + w * i / nu
        d = amp * (0.5 + 0.5 * math.cos(2 * math.pi * x / pitch))
        rows.append([(x, -d, 0.0), (x, -d, h)] if wall else [(x, 0.0, d), (x, h, d)])
    return rows


def corr_sheet(mb, col, w, h, M, wall=True, pitch=0.1, amp=0.018):
    sheet(mb, "metal", col, _corr_grid(w, h, pitch, amp, 4, wall), thick=0.004,
          up=(0, -1, 0) if wall else (0, 0, 1), smooth=True, M=M)


def wall_frame(s, rng, W, H, openings=()):
    """Studs and plates between y = -0.03 and +0.05; cladding goes on the outside (-Y)."""
    yc, d = 0.01, 0.08
    for z in (0.025, H - 0.025):
        box_at(s, "wood", vary(WOOD_OLD, rng), (0, yc, z), (W, d, 0.05), ch=0.005)
    studs = [-W / 2 + 0.025, W / 2 - 0.025]
    for (x0, x1, z0, z1) in openings:
        studs += [x0 - 0.025, x1 + 0.025]
    if not openings:
        studs.append(rng.uniform(-0.12, 0.12))
    for x in studs:
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, yc, H / 2), (0.05, d, H - 0.1), ch=0.005)
    for (x0, x1, z0, z1) in openings:
        if z0 > 0.1:
            box_at(s, "wood", vary(WOOD_OLD, rng), ((x0 + x1) / 2, yc, z0 - 0.025), (x1 - x0, d, 0.05))
        box_at(s, "wood", vary(WOOD_OLD, rng), ((x0 + x1) / 2, yc, z1 + 0.06), (x1 - x0 + 0.1, d, 0.12))
    xs = sorted(studs)
    for a, b in zip(xs, xs[1:]):
        if b - a > 0.2 and not any(a >= o[0] - 0.06 and b <= o[1] + 0.06 for o in openings):
            box_at(s, "wood", vary(WOOD_OLD, rng), ((a + b) / 2, yc, H * 0.5 + rng.uniform(-0.1, 0.1)), (b - a - 0.05, d, 0.05))


def clad_vertical(s, rng, W, H, openings=(), zmin=0.0, battens=True, cols=None):
    x = -W / 2
    gaps = []
    while x < W / 2 - 0.03:
        bw = rng.uniform(0.14, 0.22)
        if W / 2 - (x + bw) < 0.07:
            bw = W / 2 - x
        xc = x + bw / 2
        c = vary(rng.choice(cols or [WOOD_OLD, WOOD_OLD, WOOD, WOOD_NEW]), rng, 0.1)
        spans = [(zmin + rng.uniform(-0.03, 0.0), H + rng.uniform(-0.03, 0.02))]
        for (ox0, ox1, oz0, oz1) in openings:
            if x + bw > ox0 and x < ox1:
                spans = _cut(spans, oz0, oz1)
        for (a, b) in spans:
            if b - a > 0.04:
                box(s, "wood", c, (bw, 0.02, b - a), T(xc, -0.04, (a + b) / 2) @ R(0, rng.uniform(-0.4, 0.4), 0), ch=0.004)
        x += bw
        g = rng.uniform(0.005, 0.012)
        gaps.append(x + g / 2)
        x += g
    if battens:
        for gx in gaps[:-1]:
            if rng.random() < 0.4:
                spans = [(zmin, H)]
                for (ox0, ox1, oz0, oz1) in openings:
                    if ox0 - 0.03 < gx < ox1 + 0.03:
                        spans = _cut(spans, oz0, oz1)
                for a, b in spans:
                    if b - a > 0.1:
                        box_at(s, "wood", vary(WOOD_OLD, rng), (gx, -0.0575, (a + b) / 2), (0.05, 0.015, b - a), ch=0.003)


def clad_horizontal(s, rng, W, H, openings=()):
    z = 0.0
    while z < H - 0.05:
        bh = min(0.2, H - z + 0.02)
        segs = [(-W / 2, W / 2)]
        if rng.random() < 0.35:
            xj = rng.uniform(-W / 3, W / 3)
            segs = [(-W / 2, xj - 0.003), (xj + 0.003, W / 2)]
        for (ox0, ox1, oz0, oz1) in openings:
            if z + bh > oz0 and z < oz1:
                segs = _cut(segs, ox0, ox1)
        for a, b in segs:
            if b - a > 0.05:
                box(s, "wood", vary(rng.choice([WOOD_OLD, WOOD, PAINT["white"], WOOD_OLD]), rng, 0.08), (b - a, 0.018, bh),
                    T((a + b) / 2, -0.05, z + bh / 2) @ R(-4, 0, 0), ch=0.003)
        z += 0.17


def clad_sheets(s, rng, W, H):
    sw = W / 2 + 0.07
    for i in range(2):
        xc = -W / 4 + i * W / 2 + rng.uniform(-0.02, 0.02)
        z0, z1 = rng.uniform(-0.03, 0.0), H + rng.uniform(-0.03, 0.03)
        col = vary(rng.choice([GALV, GALV, RUST, PAINT["teal"], PAINT["red"], PAINT["sky"]]), rng)
        corr_sheet(s, col, sw, z1 - z0, T(xc, -0.033 - i * 0.006, z0) @ R(0, rng.uniform(-0.5, 0.5), 0))
    pw, ph = rng.uniform(0.45, 0.7), rng.uniform(0.4, 0.6)
    corr_sheet(s, vary(rng.choice([RUST, GALV]), rng), pw, ph,
               T(rng.uniform(-0.2, 0.2), -0.05, rng.uniform(0.15, 0.4)) @ R(0, rng.uniform(-6, 6), 0))


def clad_salvage(s, rng, W, H):
    box_at(s, "wood", vary(WOOD_DARK, rng), (0, -0.032, H / 2), (W, 0.004, H))  # tarred backing
    sx = rng.uniform(-0.15, 0.15)
    for (x0, x1) in ((-W / 2, sx), (sx, W / 2)):
        nr = rng.choice([2, 3])
        cuts = sorted([0.0, H] + [rng.uniform(0.3, H - 0.3) for _ in range(nr - 1)])
        for z0, z1 in zip(cuts, cuts[1:]):
            if z1 - z0 < 0.25:
                continue
            pw, ph = x1 - x0 - 0.03, z1 - z0 - 0.03
            c = vary(rng.choice(PANEL_COLS), rng, 0.06)
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            panel_slab(s, "panel", c, pw, ph, 0.024, T(cx, -0.046, cz), n=rng.uniform(4.0, 7.0), k=24)
            for ox in (-1, 1):
                for oz in (-1, 1):
                    box_at(s, "metal", METAL_DARK, (cx + ox * (pw / 2 - 0.07), -0.062, cz + oz * (ph / 2 - 0.07)), (0.025, 0.012, 0.025))
    box_at(s, "panel", SEALANT, (sx, -0.06, H / 2), (0.035, 0.01, H - 0.05))
    if rng.random() < 0.8:
        box(s, "wood", vary(WOOD_NEW, rng), (0.6, 0.02, 0.14),
            T(rng.uniform(-0.4, 0.4), -0.068, rng.uniform(0.4, 1.8)) @ R(0, rng.uniform(-20, 20), 0), ch=0.004)


def wall_panel(mb, rng, kind="plank_v", W=WALL_W, H=WALL_H, M=None):
    """A wall panel, W wide and H tall, 0.1 thick, centred on x = 0 with its outside to -Y and
    its studs showing inside. Kinds: plank_v, plank_h, sheet, salvage, porthole, window, door."""
    s = MB()
    openings = []
    if kind == "window":
        openings = [(-0.42, 0.42, 0.95, 1.68)]
    elif kind == "door":
        openings = [(-0.46, 0.46, 0.0, 2.02)]
    wall_frame(s, rng, W, H, openings)
    if kind == "plank_v":
        clad_vertical(s, rng, W, H)
    elif kind == "plank_h":
        clad_horizontal(s, rng, W, H)
    elif kind == "sheet":
        clad_sheets(s, rng, W, H)
    elif kind == "salvage":
        clad_salvage(s, rng, W, H)
    elif kind == "porthole":
        ph = H * 0.62
        zc = H - ph / 2 - 0.02
        holed_panel(s, "panel", vary(rng.choice(PANEL_COLS[1:]), rng, 0.05), W - 0.04, ph, 0.026, 0.27, 0.06,
                    T(0, -0.047, zc), n=6.0, k=24)
        hz = zc + 0.06
        torus(s, "metal", vary(BRASS, rng), (0, -0.066, hz), 0.3, 0.03, axis="y", n1=20, n2=6)
        rod(s, "panel", GLASS, (0, -0.052, hz), (0, -0.04, hz), 0.285, n=20)
        for i in range(8):
            a = 2 * math.pi * i / 8
            box_at(s, "metal", METAL_DARK, (0.36 * math.cos(a), -0.064, hz + 0.36 * math.sin(a)), (0.03, 0.012, 0.03))
        box_at(s, "panel", SEALANT, (0, -0.062, zc - ph / 2 + 0.01), (W - 0.1, 0.012, 0.03))
        clad_vertical(s, rng, W, H - ph - 0.03, battens=False)
    else:
        clad_vertical(s, rng, W, H, openings)
        (x0, x1, z0, z1) = openings[0]
        cc = vary(rng.choice([WOOD_OLD, PAINT["white"], PAINT["teal"]]), rng)
        for sx in (x0 - 0.035, x1 + 0.035):
            box_at(s, "wood", vary(cc, rng, 0.04), (sx, -0.06, (z0 + z1 + 0.07) / 2), (0.07, 0.02, z1 - z0 + 0.07), ch=0.004)
        box_at(s, "wood", vary(cc, rng, 0.04), ((x0 + x1) / 2, -0.06, z1 + 0.035), (x1 - x0 + 0.14, 0.02, 0.07), ch=0.004)
        if kind == "window":
            box_at(s, "wood", vary(WOOD, rng), ((x0 + x1) / 2, -0.08, z0 - 0.015), (x1 - x0 + 0.16, 0.14, 0.03), ch=0.005)
            # a top-hinged shutter, propped open on a stick: shade and air, shut for storms
            sh = MB()
            shutter_plank(sh, rng, w=x1 - x0 + 0.02, h=z1 - z0 + 0.02, boards=4)
            ang = -62  # R(0,180,0) hangs the leaf down from its top edge, outside still to -Y
            s.merge(sh, T(x1 + 0.01, -0.075, z1 + 0.01) @ R(ang, 0, 0) @ R(0, 180, 0))
            tip = Vector((0, -0.075 - math.sin(math.radians(-ang)) * (z1 - z0), z1 + 0.01 - math.cos(math.radians(-ang)) * (z1 - z0)))
            rod(s, "wood", vary(WOOD_OLD, rng), (x1 - 0.06, -0.1, z0), (x1 - 0.06, tip.y + 0.02, tip.z + 0.03), 0.014, n=5)
        else:
            box_at(s, "wood", vary(WOOD_DARK, rng), (0, -0.02, 0.012), (x1 - x0, 0.1, 0.024), ch=0.004)
    mb.merge(s, M)


def corner_post(mb, rng, H=WALL_H, M=None):
    """Covers the joint where two wall panels meet at a corner."""
    s = MB()
    box_at(s, "wood", vary(WOOD_OLD, rng), (0, 0, H / 2), (0.15, 0.15, H), ch=0.012)
    for z in (0.3, H - 0.3):
        box_at(s, "metal", vary(RUST, rng), (0, 0, z), (0.16, 0.16, 0.05), ch=0.004)
    mb.merge(s, M)


# =============================================================================== doors

def door_plank(mb, rng, w=0.86, h=1.96, paint=None, worn=0.25, M=None):
    """A ledged and braced plank door. Pivot at the base of the hinge side (x = 0); the leaf
    runs to +x, outside face to -Y. paint gives a painted door (Neela's is blue)."""
    s = MB()
    nb = 5
    ws = [rng.uniform(0.8, 1.2) for _ in range(nb)]
    tot = sum(ws)
    x = 0.0
    for wi in ws:
        bw = w * wi / tot
        c = vary(mix(paint, WOOD_OLD, rng.uniform(0, worn)), rng, 0.05) if paint else vary(rng.choice([WOOD_OLD, WOOD]), rng)
        box_at(s, "wood", c, (x + bw / 2, 0, h / 2 + rng.uniform(-0.006, 0.006)), (bw - 0.004, 0.025, h), ch=0.004)
        x += bw
    lc = vary(paint if paint else WOOD_OLD, rng, 0.08)
    for z in (0.18, h / 2, h - 0.18):
        box_at(s, "wood", lc, (w / 2, 0.025, z), (w - 0.06, 0.025, 0.1), ch=0.004)
    beam(s, "wood", lc, (0.07, 0.025, 0.24), (w - 0.07, 0.025, h / 2 - 0.06), 0.025, 0.09, ch=0.003)
    beam(s, "wood", lc, (0.07, 0.025, h / 2 + 0.06), (w - 0.07, 0.025, h - 0.24), 0.025, 0.09, ch=0.003)
    for z in (0.18, h - 0.18):
        box_at(s, "metal", METAL_DARK, (0.22, -0.016, z), (0.44, 0.006, 0.035))
        cylinder(s, "metal", METAL_DARK, 0.013, 0.09, T(0.0, -0.01, z - 0.045), n=6)
    torus(s, "rope", vary(ROPE, rng), (w - 0.09, -0.05, 1.0), 0.035, 0.009, axis="x", n1=10, n2=4)
    box_at(s, "metal", METAL_DARK, (w - 0.09, -0.017, 1.0), (0.05, 0.008, 0.07))
    if paint:
        box_at(s, "metal", vary(RUST, rng), (w / 2, -0.0145, 0.09), (w - 0.04, 0.004, 0.16))
    mb.merge(s, M)


def door_hatch(mb, rng, w=0.8, h=1.9, M=None):
    """A drowned-age hatch reused as a door: smooth rounded composite, a small porthole, a
    lever handle and a sealant scar. Hinge-side base pivot like the plank door."""
    s = MB()
    c = vary(rng.choice(PANEL_COLS[1:4]), rng, 0.05)
    panel_slab(s, "panel", c, w, h, 0.05, T(w / 2, 0, h / 2), n=6.0, k=28)
    panel_slab(s, "panel", vary(c, rng, 0.1), w - 0.16, h * 0.55, 0.02, T(w / 2, -0.03, h * 0.38), n=5.0, k=24)
    hz = h * 0.78
    torus(s, "metal", vary(BRASS, rng), (w / 2, -0.033, hz), 0.12, 0.02, axis="y", n1=16, n2=5)
    rod(s, "panel", GLASS, (w / 2, -0.03, hz), (w / 2, -0.02, hz), 0.11, n=16)
    rod(s, "metal", METAL_DARK, (w - 0.11, -0.025, 1.0), (w - 0.11, -0.08, 1.0), 0.014, n=6)
    rod(s, "metal", METAL_DARK, (w - 0.11, -0.08, 1.0), (w - 0.25, -0.08, 0.98), 0.012, n=6)
    for z in (0.3, h - 0.3):
        box_at(s, "metal", METAL_DARK, (0.02, 0, z), (0.05, 0.07, 0.16), ch=0.006)
    box(s, "panel", SEALANT, (0.5, 0.008, 0.03), T(w * 0.45, -0.027, h * 0.18) @ R(0, 25, 0))
    mb.merge(s, M)


def shutter_plank(mb, rng, w=0.45, h=0.75, boards=3, M=None):
    """A plank shutter leaf; hinge-side base pivot (x = 0), outside to -Y."""
    s = MB()
    for i in range(boards):
        bw = w / boards
        box_at(s, "wood", vary(rng.choice([WOOD_OLD, WOOD, PAINT["teal"]]), rng), (bw * (i + 0.5), 0, h / 2), (bw - 0.005, 0.02, h), ch=0.003)
    for z in (0.1, h - 0.1):
        box_at(s, "wood", vary(WOOD_OLD, rng), (w / 2, 0.02, z), (w - 0.04, 0.02, 0.08))
    beam(s, "wood", vary(WOOD_OLD, rng), (0.05, 0.02, 0.15), (w - 0.05, 0.02, h - 0.15), 0.02, 0.07)
    for z in (0.1, h - 0.1):
        box_at(s, "metal", METAL_DARK, (w * 0.3, -0.013, z), (w * 0.6, 0.005, 0.03))
    mb.merge(s, M)


def shutter_sheet(mb, rng, w=0.45, h=0.75, M=None):
    """A shutter leaf of corrugated sheet in a thin timber frame; hinge-side base pivot."""
    s = MB()
    for (cx, cz, sx, sz) in ((0.02, h / 2, 0.04, h), (w - 0.02, h / 2, 0.04, h), (w / 2, 0.02, w, 0.04), (w / 2, h - 0.02, w, 0.04)):
        box_at(s, "wood", vary(WOOD_OLD, rng), (cx, 0.01, cz), (sx, 0.03, sz), ch=0.003)
    corr_sheet(s, vary(rng.choice([GALV, RUST]), rng), w - 0.02, h - 0.02, T(w / 2, -0.006, 0.01), pitch=0.08, amp=0.012)
    for z in (0.1, h - 0.1):
        cylinder(s, "metal", METAL_DARK, 0.012, 0.07, T(0, -0.005, z - 0.035), n=6)
    mb.merge(s, M)


# =============================================================================== roofs

def _roof_sheets(s, rng, x0, x1, y0, y1, zfun, pitch_deg, sheet_w=0.9, sheet_l=2.3, lift=0.0):
    """Lay overlapping corrugated sheets on a slope rising along +Y (local), from y0 to y1."""
    span = (y1 - y0) / math.cos(math.radians(pitch_deg))
    nrow = max(1, int(math.ceil((span - 0.15) / (sheet_l - 0.15))))
    lrow = (span + 0.15 * (nrow - 1)) / nrow
    ncol = max(1, int(math.ceil((x1 - x0 - 0.1) / (sheet_w - 0.1))))
    wcol = (x1 - x0 + 0.1 * (ncol - 1)) / ncol
    for r_ in range(nrow):
        for c_ in range(ncol):
            xc = x0 + wcol / 2 + c_ * (wcol - 0.1) + rng.uniform(-0.02, 0.02)
            d0 = r_ * (lrow - 0.15) + rng.uniform(-0.02, 0.02)
            yy = y0 + d0 * math.cos(math.radians(pitch_deg))
            zz = zfun(yy) + lift + 0.004 * r_ + 0.003 * (c_ % 2)
            c = rng.choice([GALV] * 6 + [RUST] * 3 + [mix(PAINT["red"], GALV, 0.35), mix(PAINT["teal"], GALV, 0.35)])
            corr_sheet(s, vary(c, rng), wcol, lrow,
                       T(xc, yy, zz) @ R(pitch_deg, 0, 0) @ R(0, 0, rng.uniform(-1.2, 1.2)), wall=False)
            if rng.random() < 0.12:
                corr_sheet(s, vary(RUST, rng), wcol * 0.5, 0.5,
                           T(xc + rng.uniform(-0.15, 0.15), yy + 0.4, zz + 0.03 + 0.4 * math.tan(math.radians(pitch_deg))) @ R(pitch_deg, 0, 0), wall=False)
    return nrow, ncol


def roof_shed(mb, rng, x_half, y0, y1, pitch=6.0, supports=(-2.0, 2.0), M=None):
    """A mono-pitch corrugated roof, low at the front (-Y), high at the back. Plan from y0 to y1
    and x = +-x_half. Pivot: the wall-top plane (z = 0) at the house centre. Each support y gets
    a plate under the rafters; plates above z = 0 stand on stub posts, leaving the open air gap
    under the eaves that keeps a tin house bearable at noon. Weighted with stones, tied down."""
    s = MB()
    tp = math.tan(math.radians(pitch))
    ylow = min(supports)

    def zr(y):  # rafter underside
        return 0.1 + (y - ylow) * tp
    for ys in supports:
        top = zr(ys)
        box_at(s, "wood", vary(WOOD_OLD, rng), (0, ys, top - 0.05), (2 * x_half - 0.5, 0.1, 0.1), ch=0.008)
        if top - 0.1 > 0.03:
            for x in _lin(-x_half + 0.5, x_half - 0.5, max(2, int(2 * x_half / 1.6) + 1)):
                box_at(s, "wood", vary(WOOD_OLD, rng), (x, ys, (top - 0.1) / 2), (0.08, 0.08, top - 0.1), ch=0.005)
    rx = _lin(-x_half + 0.15, x_half - 0.15, max(2, int(round(2 * x_half / 0.9)) + 1))
    for x in rx:
        beam(s, "wood", vary(WOOD, rng), (x, y0, zr(y0) + 0.06), (x, y1, zr(y1) + 0.06), 0.05, 0.12, ch=0.006)
    span = (y1 - y0)
    npur = max(3, int(span / 0.75) + 1)
    for i in range(npur):
        yy = y0 + 0.08 + (span - 0.16) * i / (npur - 1)
        beam(s, "wood", vary(WOOD_OLD, rng), (-x_half, yy, zr(yy) + 0.145), (x_half, yy, zr(yy) + 0.145), 0.05, 0.05, ch=0.004)
    for yy in (y0, y1):
        box(s, "wood", vary(WOOD_OLD, rng), (2 * x_half + 0.04, 0.025, 0.16), T(0, yy - 0.01 * (1 if yy == y0 else -1), zr(yy) + 0.1) @ R(pitch, 0, 0), ch=0.005)

    def zs(y):
        return zr(y) + 0.172
    _roof_sheets(s, rng, -x_half, x_half, y0, y1, zs, pitch)
    for x in (-x_half * 0.45, x_half * 0.55):  # rope tie-downs over the sheets
        pts = [(x, y0 - 0.02, zs(y0) - 0.12)] + [(x + 0.02 * math.sin(i), y0 + (y1 - y0) * i / 10, zs(y0 + (y1 - y0) * i / 10) + 0.035) for i in range(11)] + [(x, y1 + 0.02, zs(y1) - 0.12)]
        tube(s, "rope", vary(ROPE_OLD, rng), pts, 0.012, n=5)
    for _ in range(4):  # stones holding the sheets down
        x, y = rng.uniform(-x_half + 0.4, x_half - 0.4), rng.choice([y0 + 0.3, y1 - 0.3]) + rng.uniform(-0.1, 0.1)
        st = len(s.v)
        ellipsoid(s, "stone", vary(STONE, rng), (x, y, zs(y) + 0.05), (rng.uniform(0.1, 0.14), rng.uniform(0.08, 0.11), 0.07), seg=7, rings=4)
        s.jitter(st, 0.025, rng.randint(0, 99))
    mb.merge(s, M)


def roof_gable(mb, rng, x_half, y_half, pitch=22.0, wall_y=None, M=None):
    """A gable corrugated roof, ridge along X. Pivot: wall-top plane at the centre. Plates sit
    on the walls at +-wall_y; tie beams and a king post carry the ridge."""
    s = MB()
    wall_y = wall_y if wall_y is not None else y_half - 0.4
    tp = math.tan(math.radians(pitch))

    def zr(y):
        return 0.1 + (wall_y - abs(y)) * tp
    for sy in (-1, 1):
        box_at(s, "wood", vary(WOOD_OLD, rng), (0, sy * wall_y, 0.05), (2 * x_half - 0.4, 0.1, 0.1), ch=0.008)
    rx = _lin(-x_half + 0.15, x_half - 0.15, max(2, int(round(2 * x_half / 0.9)) + 1))
    for i, x in enumerate(rx):
        for sy in (-1, 1):
            beam(s, "wood", vary(WOOD, rng), (x, sy * y_half, zr(y_half) + 0.06), (x, 0, zr(0) + 0.06), 0.05, 0.12, ch=0.006)
        if i % 2 == 0:
            box_at(s, "wood", vary(WOOD_OLD, rng), (x + 0.05, 0, 0.16), (0.05, 2 * wall_y + 0.1, 0.1), ch=0.005)
            box_at(s, "wood", vary(WOOD_OLD, rng), (x + 0.05, 0, (zr(0) + 0.2) / 2), (0.06, 0.06, zr(0) - 0.2), ch=0.005)
    box_at(s, "wood", vary(WOOD_OLD, rng), (0, 0, zr(0) + 0.02), (2 * x_half, 0.06, 0.12), ch=0.006)
    for sy in (-1, 1):
        for i in range(4):
            d = 0.1 + (y_half - 0.2) * i / 3
            beam(s, "wood", vary(WOOD_OLD, rng), (-x_half, sy * d, zr(d) + 0.145), (x_half, sy * d, zr(d) + 0.145), 0.05, 0.05, ch=0.004)
    for sy in (-1, 1):
        sub = MB()
        _roof_sheets(sub, rng, -x_half, x_half, -y_half, 0.04, lambda y: 0.1 + (wall_y + y) * tp + 0.172, pitch)
        s.merge(sub, R(0, 0, 0 if sy < 0 else 180))
    for sy in (-1, 1):  # ridge cap
        corr_sheet(s, vary(GALV, rng), 2 * x_half + 0.05, 0.22,
                   T(0, 0, zr(0) + 0.19) @ R(0, 0, 0 if sy > 0 else 180) @ R(-pitch, 0, 0), wall=False, pitch=0.2, amp=0.01)
    mb.merge(s, M)


def roof_vault(mb, rng, x_half, y_half, rise=1.1, wall_y=None, ribs=None, end_walls=True, M=None):
    """A patched sailcloth roof over bent salvaged-pipe hoops: light, cheap, re-sewn every
    season. The cloth sags between hoops and is roped down over each one. Pivot: wall-top
    plane at the centre."""
    s = MB()
    wall_y = wall_y if wall_y is not None else y_half - 0.1
    end_x = x_half - 0.3
    for sy in (-1, 1):
        box_at(s, "wood", vary(WOOD_OLD, rng), (0, sy * wall_y, 0.05), (2 * x_half - 0.1, 0.1, 0.1), ch=0.008)
    nr = ribs or max(2, int(round(2 * x_half / 1.1)) + 1)
    rxs = _lin(-x_half + 0.1, x_half - 0.1, nr)
    A = wall_y
    a0 = math.radians(100)
    skirt = (y_half - wall_y) + 0.15

    def arc(phi, ex=0.0):  # hoops stand on the plates (|phi| <= 90 deg); beyond, the cloth hangs as a skirt
        if abs(phi) <= math.pi / 2 + 1e-9:
            return (A + ex) * math.sin(phi), 0.1 + (rise + ex) * math.cos(phi)
        f = (abs(phi) - math.pi / 2) / (a0 - math.pi / 2)
        return math.copysign(A + ex + 0.02 * f, phi), 0.1 - skirt * f
    nphi = 16
    phis = [-a0 + 2 * a0 * j / nphi for j in range(nphi + 1)]
    hoop = [-math.pi / 2 + math.pi * j / 14 for j in range(15)]
    for x in rxs:
        tube(s, "metal", vary(rng.choice([RUST, GALV, PAINT["teal"]]), rng), [(x, *arc(p)) for p in hoop], 0.026, n=6)
    # cloth: 4 columns per bay, dipping between hoops
    xs = []
    for i in range(nr - 1):
        for k in range(4):
            xs.append(rxs[i] + (rxs[i + 1] - rxs[i]) * k / 4)
    xs.append(rxs[-1])
    xs = [-x_half] + xs[1:-1] + [x_half]
    base_c = vary(rng.choice([CLOTH, CLOTH, CLOTH_COLS[1], CLOTH_COLS[5]]), rng, 0.05)
    grid = []
    for x in xs:
        frac = min(abs(x - rx) for rx in rxs) / max(0.01, (rxs[1] - rxs[0]) / 2)
        sag = 0.09 * min(1.0, frac)
        grid.append([(x, *arc(p, 0.035 - sag * math.cos(p) ** 0.5 if abs(p) < math.pi / 2 else 0.035)) for p in phis])

    def ccol(k, c):
        return vary(base_c, rng, 0.04) if hnoise((c.x * 0.5, c.y * 0.5, 0), 3) < 0.6 else vary(mix(base_c, (0.6, 0.55, 0.45), 0.3), rng, 0.03)
    sheet(s, "sailcloth", ccol, grid, thick=0.004, up=(0, 0, 1), smooth=True)
    for _ in range(rng.randint(3, 5)):  # patches sewn over tears
        i0 = rng.randint(0, len(xs) - 3)
        j0 = rng.randint(1, nphi - 3)
        pc = vary(rng.choice(CLOTH_COLS), rng, 0.08)
        g2 = [[(xs[i], *arc(phis[j], 0.05)) for j in range(j0, j0 + 3)] for i in range(i0, i0 + 3)]
        sheet(s, "sailcloth", pc, g2, thick=0.003, up=(0, 0, 1))
    for x in rxs:  # rope over every hoop, down past the skirt to the plates
        pts = [(x, *arc(p, 0.065)) for p in phis]
        tube(s, "rope", vary(ROPE, rng), pts, 0.011, n=5)
    if end_walls:  # cloth closes the ends above the end walls
        for sx in (-1, 1):
            g = [[(sx * end_x, *arc(p, -0.02)) for p in hoop], [(sx * end_x, arc(p)[0] * 0.02, 0.1) for p in hoop]]
            sheet(s, "sailcloth", vary(base_c, rng, 0.06), g, thick=0.003, up=(sx, 0, 0))
    mb.merge(s, M)


# =============================================================================== ladders

def ladder_timber(mb, rng, L=2.4, w=0.42, step=0.28, M=None):
    """Two poles and lashed rungs, one rung replaced with a pipe. Vertical; base centre pivot,
    so it leans by rotating about X. Rails taper slightly toward the top."""
    s = MB()
    top_in = 0.02
    for sx in (-1, 1):
        rod(s, "wood", vary(WOOD_OLD, rng), (sx * w / 2, 0, 0), (sx * (w / 2 - top_in), 0, L), rng.uniform(0.032, 0.036), n=7, ch=0.008)
    z = 0.26
    k = 0
    pipe_k = rng.randint(1, max(1, int(L / step) - 2))
    while z < L - 0.12:
        f = z / L
        hw = w / 2 - top_in * f
        if k == pipe_k:
            rod(s, "metal", vary(RUST, rng), (-hw - 0.04, 0, z), (hw + 0.04, 0, z), 0.017, n=8)
        else:
            rod(s, "wood", vary(rng.choice([WOOD, WOOD_NEW, WOOD_OLD]), rng), (-hw - 0.04, 0, z), (hw + 0.04, 0, z), 0.019, n=6)
        for sx in (-1, 1):
            cylinder(s, "rope", vary(ROPE, rng), 0.046, 0.06, T(sx * hw, 0, z - 0.03), n=7)
        z += step
        k += 1
    mb.merge(s, M)


def ladder_bolted(mb, rng, L=6.0, w=0.4, M=None):
    """A salvaged steel ladder bolted to carved stone: flat-bar stringers in mismatched lengths,
    round rungs, stand-off brackets every 1.5 m (the wall face is at y = +0.2), and grab hoops
    over the top. Base centre pivot."""
    s = MB()
    for sx in (-1, 1):
        z = 0.0
        while z < L + 0.8:
            h = min(rng.uniform(1.6, 2.4), L + 0.8 - z)
            box_at(s, "metal", vary(rng.choice([RUST, GALV, RUST_DARK]), rng), (sx * w / 2, 0, z + h / 2), (0.012, 0.06, h - 0.004))
            z += h
    z = 0.3
    while z < L:
        rod(s, "metal", vary(rng.choice([RUST, METAL_DARK]), rng), (-w / 2, 0, z), (w / 2, 0, z), 0.014, n=6)
        z += 0.3
    z = 0.6
    while z < L + 0.2:
        for sx in (-1, 1):
            box_at(s, "metal", vary(RUST, rng), (sx * w / 2, 0.11, z), (0.012, 0.2, 0.05))
            box_at(s, "metal", vary(RUST_DARK, rng), (sx * w / 2, 0.206, z), (0.09, 0.012, 0.14))
            for dz in (-0.04, 0.04):
                rod(s, "metal", METAL_DARK, (sx * w / 2, 0.2, z + dz), (sx * w / 2, 0.18, z + dz), 0.012, n=6)
        z += 1.5
    for sx in (-1, 1):
        rod(s, "metal", vary(RUST, rng), (sx * w / 2, 0.0, L + 0.8), (sx * w / 2, 0.2, L + 0.95), 0.014, n=6)
    mb.merge(s, M)


def ladder_rope(mb, rng, L=4.0, w=0.4, M=None):
    """A rope ladder with wooden rungs, as hung off hulls and bridges. Pivot at the top, where
    it hangs from its two hooks; it hangs down to z = -L with a slight sway."""
    s = MB()
    n = int(L / 0.3)
    for sx in (-1, 1):
        pts = [(sx * w / 2 + 0.03 * math.sin(i * 0.7), 0.04 * math.sin(i * 0.45), -L * i / n) for i in range(n + 1)]
        tube(s, "rope", vary(rng.choice([ROPE, ROPE_SYN]), rng), pts, 0.014, n=5)
        tube(s, "metal", METAL_DARK, [(sx * w / 2, 0, 0), (sx * w / 2, 0, 0.08), (sx * w / 2, 0.06, 0.12), (sx * w / 2, 0.1, 0.06)], 0.01, n=4)
    for i in range(1, n):
        z = -L * i / n
        dx = 0.03 * math.sin(i * 0.7)
        dy = 0.04 * math.sin(i * 0.45)
        rod(s, "wood", vary(WOOD, rng), (-w / 2 - 0.03 + dx, dy, z), (w / 2 + 0.03 + dx, dy, z), 0.02, n=6)
    mb.merge(s, M)


# =============================================================================== bridges

def rope_bridge(mb, rng, span, sag, w=0.8, dz=0.0, washing=False, chamfer=0.004, M=None):
    """A rope bridge from x = 0 to x = span (end dz higher), sagging 'sag' at the middle.
    Planks ride two foot ropes; hand ropes sag less; hangers every 0.9 m; posts and backstays
    at both ends. Pivot: the start, at walking height. washing hangs clothes on one side."""
    s = MB()
    nseg = max(10, int(span / 0.4))

    def foot(t, y):
        return Vector((t * span, y, t * dz - 4 * sag * t * (1 - t)))

    def hand(t, y):
        return Vector((t * span, y, 1.0 + t * dz - 4 * sag * 0.85 * t * (1 - t)))
    fcol = [vary(ROPE, rng), vary(rng.choice([ROPE, ROPE_SYN]), rng)]
    for k, y in enumerate((-w / 2, w / 2)):
        tube(s, "rope", fcol[k], [foot(i / nseg, y) for i in range(nseg + 1)], 0.022, n=6)
        yh = y + (0.07 if y > 0 else -0.07)
        tube(s, "rope", vary(ROPE, rng), [hand(i / nseg, yh) for i in range(nseg + 1)], 0.018, n=5)
    x = 0.3
    k = 0
    while x < span - 0.25:
        t = x / span
        p = foot(t, 0)
        slope = (dz - 4 * sag * (1 - 2 * t))
        ang = math.degrees(math.atan2(slope, span))
        pwid = rng.uniform(0.14, 0.2)
        metal = k % 13 == 7
        col = vary(rng.choice([RUST, GALV]), rng) if metal else vary(rng.choice([WOOD, WOOD_OLD, WOOD_NEW]), rng, 0.12)
        box(s, "metal" if metal else "wood", col, (pwid, w + 0.12 + rng.uniform(-0.03, 0.03), 0.01 if metal else 0.03),
            T(p.x, rng.uniform(-0.02, 0.02), p.z + (0.027 if metal else 0.037)) @ R(0, -ang, rng.uniform(-2.5, 2.5)), ch=0 if metal else chamfer)
        x += rng.uniform(0.26, 0.31)
        k += 1
    nh = max(2, int(span / 0.9))
    for i in range(1, nh):
        t = i / nh
        for y in (-w / 2, w / 2):
            yh = y + (0.07 if y > 0 else -0.07)
            rod(s, "rope", vary(ROPE_OLD, rng), foot(t, y), hand(t, yh), 0.008, n=4, caps=False)
    for xe, ze in ((-0.15, 0.0), (span + 0.15, dz)):
        for y in (-w / 2 - 0.07, w / 2 + 0.07):
            cylinder(s, "wood", vary(WOOD_OLD, rng), 0.07, 1.75, T(xe, y, ze - 0.5), n=8, ch=0.01, r2=0.06)
            for zz in (ze + 0.0, ze + 0.95):
                cylinder(s, "rope", vary(ROPE, rng), 0.085, 0.1, T(xe, y, zz - 0.05), n=8)
            back = -1.0 if xe < 0 else 1.0
            tube(s, "rope", vary(ROPE, rng), [(xe, y, ze + 1.2), (xe + back * 1.1, y * 1.3, ze + 0.02)], 0.014, n=5)
    if washing:
        t = 0.08
        while t < 0.92:
            ww, hh = rng.uniform(0.3, 0.6), rng.uniform(0.35, 0.8)
            p0 = hand(t, w / 2 + 0.1)
            p1 = hand(t + ww / span, w / 2 + 0.1)
            col = vary(rng.choice(CLOTH_COLS + [CLOTH, CLOTH]), rng, 0.08)
            g = []
            for i in range(4):
                u = i / 3
                top = p0.lerp(p1, u)
                g.append([(top.x, top.y + 0.02 * math.sin(u * 3 + j), top.z - 0.02 - hh * j / 2 - 0.03 * math.sin(u * math.pi) * j) for j in range(3)])
            sheet(s, "sailcloth", col, g, thick=0.003, up=(0, 1, 0))
            t += (ww + rng.uniform(0.15, 0.5)) / span
    mb.merge(s, M)


def plank_bridge(mb, rng, L, w=1.6, bay=3.0, water=1.6, bottom=6.0, rails="both", first_bent=True, last_bent=True, M=None):
    """A plank bridge on pile bents, from x = 0 to x = L. Walking surface at z = 0 (pivot at the
    start); water 'water' below the deck; piles go 'bottom' further down to the drowned roofs.
    Repeat a 3 m bay with first_bent only to make any length (the Palm-to-market bridge is
    about 75 m, 25 bays)."""
    s = MB()
    x = 0.0
    while x < L - 0.05:
        pw = rng.uniform(0.18, 0.25)
        if L - (x + pw) < 0.1:
            pw = L - x
        replaced = rng.random() < 0.08
        col = vary(WOOD_NEW if replaced else rng.choice([WOOD, WOOD_OLD, WOOD_OLD]), rng, 0.12)
        ln = w + rng.uniform(-0.05, 0.05)
        box(s, "wood", col, (pw, ln, 0.04), T(x + pw / 2, rng.uniform(-0.03, 0.03), -0.02 + rng.uniform(-0.003, 0.003)) @ R(0, rng.uniform(-0.6, 0.6), rng.uniform(-1, 1)), ch=0.006)
        x += pw + rng.uniform(0.01, 0.02)
    nb = max(1, int(round(L / bay)))
    bxs = [L * i / nb for i in range(nb + 1)]
    for i in range(nb):
        for y in (-w / 2 + 0.15, 0.0, w / 2 - 0.15):
            box_at(s, "wood", vary(WOOD_DARK, rng), ((bxs[i] + bxs[i + 1]) / 2, y, -0.14), (bxs[i + 1] - bxs[i] - 0.02, 0.08, 0.2), ch=0.008)
    for sy in (-1, 1):
        box_at(s, "wood", vary(WOOD_OLD, rng), (L / 2, sy * (w / 2 - 0.03), 0.05), (L - 0.02, 0.06, 0.1), ch=0.008)
    for i, bx in enumerate(bxs):
        if (i == 0 and not first_bent) or (i == nb and not last_bent):
            continue
        yp = w / 2 + 0.12
        box_at(s, "wood", vary(WOOD_DARK, rng), (bx, 0, -0.33), (0.15, w + 0.5, 0.18), ch=0.01)
        ptop = -0.42
        for y in (-yp, yp):
            p = MB()
            stilt_post(p, rng, water + bottom + ptop, kind="timber", r=0.12, lash=True)
            s.merge(p, T(bx, y, -(water + bottom)))
        beam(s, "wood", vary(WOOD_OLD, rng), (bx - 0.15, -yp - 0.2, -water + 0.35), (bx - 0.15, yp + 0.2, -water + 0.35), 0.05, 0.18, ch=0.006)
        zb = -(water + bottom) + 0.8
        beam(s, "wood", vary(WOOD, rng), (bx + 0.16, -yp + 0.1, zb), (bx + 0.16, yp - 0.1, -water - 0.3), 0.04, 0.14, ch=0.006)
        beam(s, "wood", vary(WOOD, rng), (bx - 0.16, yp - 0.1, zb), (bx - 0.16, -yp + 0.1, -water - 0.3), 0.04, 0.14, ch=0.006)
    if rails:
        sides = (-1, 1) if rails == "both" else (1,)
        npst = max(2, int(round(L / 1.5)) + 1)
        pxs = _lin(0.1, L - 0.1, npst) if last_bent else [0.1 + 1.5 * i for i in range(int((L - 0.1) / 1.5) + 1)]
        for sy in sides:
            y = sy * (w / 2 + 0.05)
            for px in pxs:
                box_at(s, "wood", vary(WOOD_OLD, rng), (px, y, 0.38), (0.08, 0.08, 1.26), ch=0.008)
            ends = pxs + ([] if last_bent else [L + 0.1])
            for z, sag in ((0.95, 0.06), (0.5, 0.05)):
                for a, b in zip(ends, ends[1:]):
                    tube(s, "rope", vary(ROPE, rng), catenary((a, y, z), (b, y, z), sag, 6), 0.014, n=5)
    mb.merge(s, M)


# =============================================================================== market

def crate_slat(mb, rng, sx=0.6, sy=0.4, sz=0.35, M=None):
    """An open slatted crate: fish, fruit, salvage. Base centre pivot."""
    s = MB()
    c = vary(rng.choice([WOOD_NEW, WOOD, WOOD_OLD]), rng)
    for x in (-sx / 2 + 0.017, sx / 2 - 0.017):
        for y in (-sy / 2 + 0.017, sy / 2 - 0.017):
            box_at(s, "wood", vary(c, rng, 0.05), (x, y, sz / 2), (0.034, 0.034, sz), ch=0.004)
    n = 3
    for i in range(n):
        z = 0.02 + (sz - 0.04) * (i + 0.5) / n
        for sgn in (-1, 1):
            box_at(s, "wood", vary(c, rng, 0.08), (0, sgn * (sy / 2 + 0.006), z), (sx, 0.012, 0.075), ch=0.003)
            box_at(s, "wood", vary(c, rng, 0.08), (sgn * (sx / 2 + 0.006), 0, z), (0.012, sy - 0.01, 0.075), ch=0.003)
    for i in range(4):
        y = -sy / 2 + sy * (i + 0.5) / 4
        box_at(s, "wood", vary(c, rng, 0.08), (0, y, 0.006), (sx - 0.02, sy / 4 - 0.02, 0.012))
    mb.merge(s, M)


def crate_lidded(mb, rng, sx=0.8, sy=0.5, sz=0.45, band=True, M=None):
    """A closed crate with a lid, rope handles and a painted band where a mark goes (a diver's
    mark, or the station's white-and-gold one as a decal later). Base centre pivot."""
    s = MB()
    c = vary(rng.choice([WOOD, WOOD_OLD]), rng)
    for i in range(2):
        z = sz * (i + 0.5) / 2
        for sgn in (-1, 1):
            box_at(s, "wood", vary(c, rng, 0.06), (0, sgn * (sy / 2 - 0.01), z), (sx - 0.04, 0.02, sz / 2 - 0.006), ch=0.003)
            box_at(s, "wood", vary(c, rng, 0.06), (sgn * (sx / 2 - 0.01), 0, z), (0.02, sy - 0.04, sz / 2 - 0.006), ch=0.003)
    box_at(s, "wood", vary(c, rng, 0.06), (0, 0, 0.01), (sx - 0.02, sy - 0.02, 0.02))
    for i in range(3):
        y = -sy / 2 + sy * (i + 0.5) / 3
        box_at(s, "wood", vary(c, rng, 0.06), (0, y, sz + 0.012), (sx, sy / 3 - 0.008, 0.024), ch=0.003)
    for x in (-sx / 2 + 0.08, sx / 2 - 0.08):
        box_at(s, "wood", vary(c, rng, 0.06), (x, 0, sz + 0.035), (0.05, sy - 0.04, 0.022))
    for x in (-sx / 2, sx / 2):
        for y in (-sy / 2, sy / 2):
            box_at(s, "wood", vary(WOOD_DARK, rng), (x * 0.985, y * 0.97, sz / 2), (0.03, 0.03, sz), ch=0.004)
    for sgn in (-1, 1):
        x = sgn * (sx / 2 + 0.005)
        tube(s, "rope", vary(ROPE, rng), [(x, -0.08, sz * 0.7), (x + sgn * 0.04, -0.07, sz * 0.62), (x + sgn * 0.05, 0, sz * 0.58),
                                          (x + sgn * 0.04, 0.07, sz * 0.62), (x, 0.08, sz * 0.7)], 0.011, n=5)
    if band:
        box_at(s, "wood", vary(rng.choice([PAINT["white"], PAINT["ochre"], PAINT["teal"]]), rng, 0.04), (0, -sy / 2 - 0.004, sz * 0.5), (sx * 0.5, 0.004, sz * 0.3))
    mb.merge(s, M)


def barrel_wood(mb, rng, h=0.85, r=0.28, M=None):
    """A staved barrel with iron hoops; staves read through alternating tints."""
    s = MB()
    prof = [(0.0, 0.03), (r * 0.82, 0.03), (r * 0.86, 0.0), (r * 0.9, 0.0), (r * 0.97, h * 0.2), (r, h * 0.5), (r * 0.97, h * 0.8),
            (r * 0.9, h), (r * 0.86, h), (r * 0.82, h - 0.03), (0.0, h - 0.03)]
    c0 = vary(WOOD, rng)
    n = 16
    lathe(s, "wood", lambda k, cc: vary(c0, rng, 0.1) if (k % n) % 2 else vary(mix(c0, WOOD_DARK, 0.2), rng, 0.08), prof, n, smooth=True, split=False, caps=False)
    for z in (0.1, 0.27, h - 0.31, h - 0.14):
        f = z / h
        rr = r * (0.97 + 0.03 * math.sin(math.pi * f)) - (0.0 if 0.2 < f < 0.8 else r * 0.03) + 0.005
        cylinder(s, "metal", vary(RUST_DARK, rng), rr, 0.045, T(0, 0, z - 0.0225), n=n, caps=False)
    mb.merge(s, M)


def barrel_drum(mb, rng, M=None):
    """A drowned-age steel drum: rolled ribs, a bung, faded paint going to rust."""
    s = MB()
    prof = [(0.0, 0.012), (0.28, 0.012), (0.29, 0.0), (0.293, 0.02), (0.29, 0.29), (0.302, 0.3), (0.29, 0.31), (0.29, 0.58),
            (0.302, 0.59), (0.29, 0.6), (0.29, 0.86), (0.293, 0.88), (0.28, 0.885), (0.278, 0.87), (0.0, 0.87)]
    paint = vary(rng.choice([PAINT["sky"], PAINT["red"], PAINT["teal"], PAINT["ochre"]]), rng, 0.05)

    def col(k, c):
        return vary(RUST, rng, 0.1) if hnoise((c.x * 4, c.y * 4, c.z * 3), 11) > 0.25 else vary(paint, rng, 0.04)
    lathe(s, "metal", col, prof, 18, smooth=True, split=False, caps=False)
    cylinder(s, "metal", METAL_DARK, 0.03, 0.02, T(0.16, 0.05, 0.87), n=8)
    mb.merge(s, M)


def jar(mb, rng, h=0.35, r=0.12, M=None):
    s = MB()
    prof = [(0.0, 0.0), (r * 0.65, 0.0), (r, h * 0.38), (r * 0.9, h * 0.72), (r * 0.42, h * 0.88), (r * 0.5, h), (r * 0.36, h), (0.0, h * 0.97)]
    lathe(s, "stone", vary(rng.choice([CLAY, CLAY, (0.55, 0.50, 0.42), (0.30, 0.40, 0.38)]), rng), prof, 10, smooth=True, split=False, caps=False)
    mb.merge(s, M)


def basket(mb, rng, r=0.25, h=0.12, M=None):
    s = MB()
    prof = [(0.0, 0.0), (r * 0.78, 0.0), (r, h), (r - 0.015, h), (r * 0.78 - 0.012, 0.015), (0.0, 0.015)]
    lathe(s, "wood", vary(WICKER, rng), prof, 12, smooth=True, split=False, caps=False)
    mb.merge(s, M)


def sack(mb, rng, M=None):
    """A tied jute sack (rice, salt). Base centre pivot."""
    s = MB()
    st = len(s.v)
    ellipsoid(s, "sailcloth", vary(JUTE, rng), (0, 0, 0.24), (0.21, 0.165, 0.26), seg=10, rings=6)
    s.jitter(st, 0.025, rng.randint(0, 99), keep_floor=0.0)
    cylinder(s, "sailcloth", vary(JUTE, rng), 0.06, 0.1, T(0, 0, 0.46), n=8, r2=0.08)
    cylinder(s, "rope", vary(ROPE, rng), 0.065, 0.03, T(0, 0, 0.5), n=8)
    mb.merge(s, M)


def _cloth_canopy(s, rng, corners, sag, cols, patches=3, n=8):
    """A cloth stretched between four corner points (sw, se, ne, nw), sagging in the middle."""
    sw, se, ne, nw = [Vector(c) for c in corners]
    g = []
    for i in range(n + 1):
        u = i / n
        row = []
        for j in range(n + 1):
            v = j / n
            p = (sw.lerp(se, u)).lerp(nw.lerp(ne, u), v)
            p.z -= sag * 4 * u * (1 - u) * 4 * v * (1 - v) * 0.8 + 0.05 * (4 * u * (1 - u) + 4 * v * (1 - v)) * 0.5
            row.append(p)
        g.append(row)
    sheet(s, "sailcloth", cols, g, thick=0.004, up=(0, 0, 1))
    for _ in range(patches):
        i0, j0 = rng.randint(1, n - 3), rng.randint(1, n - 3)
        g2 = [[g[i][j] + Vector((0, 0, 0.012)) for j in range(j0, j0 + 2)] for i in range(i0, i0 + 2)]
        sheet(s, "sailcloth", vary(rng.choice(CLOTH_COLS), rng), g2, thick=0.003, up=(0, 0, 1))
    return g


def _guy(s, rng, top, foot):
    tube(s, "rope", vary(ROPE, rng), [top, foot], 0.009, n=4)
    st = len(s.v)
    ellipsoid(s, "stone", vary(STONE, rng), (foot[0], foot[1], 0.06), (0.13, 0.11, 0.09), seg=7, rings=4)
    s.jitter(st, 0.02, rng.randint(0, 99), keep_floor=0.0)


def stall_awning(mb, rng, W=2.4, D=1.6, stripes=None, M=None):
    """Market stall A: a counter under a striped awning that reaches out over the customers,
    held by struts and guyed to stones. Shelves at the back. Front faces -Y; base centre pivot."""
    s = MB()
    hf, hb = 2.25, 2.6
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, -D / 2, hf / 2), (0.07, 0.07, hf), ch=0.008)
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, D / 2, hb / 2), (0.07, 0.07, hb), ch=0.008)
        for z in (0.88, 1.95):
            box_at(s, "wood", vary(WOOD, rng), (x, 0, z), (0.05, D, 0.07), ch=0.005)
    for y, z in ((-D / 2, hf - 0.05), (D / 2, hb - 0.05)):
        box_at(s, "wood", vary(WOOD, rng), (0, y, z), (W, 0.06, 0.08), ch=0.006)
    yt = -D / 2 + 0.25
    for i in range(3):
        box_at(s, "wood", vary(rng.choice([WOOD, WOOD_NEW]), rng), (0, -D / 2 - 0.04 + i * 0.19, 0.9), (W - 0.02, 0.18, 0.035), ch=0.005)
    sub = MB()
    clad_vertical(sub, rng, W - 0.1, 0.84, battens=False)
    s.merge(sub, T(0, -D / 2 - 0.08, 0.02))
    for z in (0.4, 1.25):
        box_at(s, "wood", vary(WOOD, rng), (0, D / 2 - 0.15, z), (W - 0.14, 0.3, 0.03), ch=0.004)
        for i in range(rng.randint(3, 5)):
            jar(s, rng, h=rng.uniform(0.2, 0.34), r=rng.uniform(0.07, 0.11), M=T(rng.uniform(-W / 2 + 0.25, W / 2 - 0.25), D / 2 - 0.15, z + 0.015))
    for i in range(3):
        basket(s, rng, r=rng.uniform(0.18, 0.24), M=T(-W / 2 + 0.45 + i * (W - 0.9) / 2, yt - 0.1, 0.918))
    for i in range(2):
        crate_slat(s, rng, M=T(-0.55 + i * 1.1, 0.05, 0.0) @ R(0, 0, rng.uniform(-8, 8)))
    # awning: back top to beyond the front posts, sagging between, striped, scalloped valance
    stripes = stripes or [vary(rng.choice(CLOTH_COLS[:4]), rng, 0.04), vary(CLOTH, rng, 0.03)]
    yf, zf = -D / 2 - 0.65, 2.12
    nx, ny = 16, 6
    g = []
    for i in range(nx + 1):
        x = -W / 2 - 0.12 + (W + 0.24) * i / nx
        row = []
        for j in range(ny + 1):
            v = j / ny
            y = yf + (D / 2 + 0.05 - yf) * v
            z = zf + (hb + 0.03 - zf) * v - 0.06 * math.sin(math.pi * v) - 0.04 * math.sin(math.pi * i / nx * 2) ** 2
            row.append((x, y, z))
        g.append(row)
    sw = (W + 0.24) / nx

    def scol(k, c):
        return stripes[int((c.x + W / 2 + 0.12) / (2 * sw)) % 2]
    sheet(s, "sailcloth", scol, g, thick=0.004, up=(0, 0, 1))
    gv = []
    for i in range(nx + 1):
        x, y, z = g[i][0]
        gv.append([(x, y - 0.005, z), (x, y - 0.01, z - 0.18 - 0.07 * abs(math.sin(math.pi * i / 2)))])
    sheet(s, "sailcloth", scol, gv, thick=0.004, up=(0, -1, 0))
    rod(s, "wood", vary(WOOD_OLD, rng), (-W / 2 - 0.12, yf + 0.02, zf - 0.03), (W / 2 + 0.12, yf + 0.02, zf - 0.03), 0.022, n=6)
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        rod(s, "wood", vary(WOOD_OLD, rng), (x, -D / 2, 1.7), (x, yf + 0.03, zf - 0.05), 0.02, n=6)
        _guy(s, rng, (x * 1.05, yf, zf - 0.03), (x * 1.15, yf - 0.8, 0.12))
    mb.merge(s, M)


def stall_leanto(mb, rng, W=2.0, D=1.4, M=None):
    """Market stall B: a lean-to with a plank back wall, half-height sides, a corrugated roof
    and shelves of lamp oil jars. Stands alone or against the stone. Front -Y; base centre."""
    s = MB()
    sub = MB()
    wall_frame(sub, rng, W, 2.45)
    clad_vertical(sub, rng, W, 2.45)
    s.merge(sub, T(0, D / 2, 0) @ R(0, 0, 180))
    for sx in (-1, 1):
        sub = MB()
        clad_vertical(sub, rng, D, 1.0, battens=False)
        s.merge(sub, T(sx * W / 2, 0, 0) @ R(0, 0, 90 * sx))
        box_at(s, "wood", vary(WOOD_OLD, rng), (sx * (W / 2 - 0.04), -D / 2, 1.06), (0.07, 0.07, 2.12), ch=0.008)
        box_at(s, "wood", vary(WOOD, rng), (sx * (W / 2 - 0.04), 0, 1.0), (0.05, D, 0.05))
    box_at(s, "wood", vary(WOOD, rng), (0, -D / 2, 2.1), (W, 0.07, 0.08), ch=0.006)
    sub = MB()
    roof_shed(sub, rng, W / 2 + 0.15, -D / 2 - 0.45, D / 2 + 0.1, pitch=12, supports=(-D / 2, D / 2 - 0.05))
    s.merge(sub, T(0, 0, 2.06))
    for i in range(2):
        box_at(s, "wood", vary(rng.choice([WOOD, WOOD_NEW]), rng), (0, -D / 2 - 0.02 + i * 0.2, 0.95), (W + 0.06, 0.19, 0.035), ch=0.005)
    sub = MB()
    clad_horizontal(sub, rng, W - 0.1, 0.9)
    s.merge(sub, T(0, -D / 2 - 0.06, 0.02))
    for z in (0.5, 1.15, 1.75):
        box_at(s, "wood", vary(WOOD, rng), (0, D / 2 - 0.22, z), (W - 0.14, 0.28, 0.03), ch=0.004)
        x = -W / 2 + 0.2
        while x < W / 2 - 0.2:
            hh = rng.uniform(0.16, 0.3)
            if rng.random() < 0.3:
                cylinder(s, "metal", vary(rng.choice([GALV, PAINT["red"], PAINT["sky"]]), rng), 0.06, hh * 0.8, T(x, D / 2 - 0.22, z + 0.015), n=10)
            else:
                jar(s, rng, h=hh, r=rng.uniform(0.06, 0.09), M=T(x, D / 2 - 0.22, z + 0.015))
            x += rng.uniform(0.16, 0.24)
    for i in range(2):
        barrel_drum(s, rng, M=T(-W / 2 - 0.4, -0.2 + i * 0.62, 0) @ S(0.8, 0.8, 0.8))
    mb.merge(s, M)


def stall_canopy(mb, rng, W=2.6, D=2.2, M=None):
    """Market stall C: a patched sailcloth canopy on four leaning poles over a low table of
    rice sacks, with a chalk slate for prices. Front -Y; base centre pivot."""
    s = MB()
    tops = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot = (sx * W / 2, sy * D / 2, 0)
            top = (sx * (W / 2 + 0.08), sy * (D / 2 + 0.08), 2.5 + (0.12 if sy > 0 else 0))
            rod(s, "wood", vary(rng.choice([WOOD_OLD, WOOD]), rng), foot, top, 0.035, n=7, ch=0.008)
            tops.append(top)
            _guy(s, rng, top, (sx * (W / 2 + 0.9), sy * (D / 2 + 0.9), 0.1))
    sw, nw, se, ne = tops[0], tops[1], tops[2], tops[3]
    base = vary(rng.choice([CLOTH, CLOTH_COLS[1], CLOTH_COLS[2]]), rng, 0.04)
    _cloth_canopy(s, rng, [(sw[0], sw[1], sw[2] + 0.02), (se[0], se[1], se[2] + 0.02), (ne[0], ne[1], ne[2] + 0.02), (nw[0], nw[1], nw[2] + 0.02)], 0.28,
                  lambda k, c: vary(base, rng, 0.04), patches=4)
    for x in (-0.7, 0.7):
        crate_slat(s, rng, 0.6, 0.4, 0.3, M=T(x, -0.2, 0))
    for i in range(4):
        box_at(s, "wood", vary(rng.choice([WOOD, WOOD_OLD]), rng), (0, -0.48 + i * 0.19, 0.317), (2.0, 0.18, 0.034), ch=0.005)
    for i in range(6):
        sack(s, rng, M=T(-0.75 + (i % 3) * 0.75, -0.3 + (i // 3) * 0.45 + rng.uniform(-0.05, 0.05), 0.334) @ R(0, 0, rng.uniform(-30, 30)) @ S(0.85, 0.85, 0.75))
    for i in range(2):
        sack(s, rng, M=T(0.9 + i * 0.4, D / 2 - 0.3, 0) @ R(0, rng.uniform(-6, 6), rng.uniform(0, 90)))
    rod(s, "wood", vary(WOOD_OLD, rng), (-1.2, -D / 2 - 0.25, 0), (-1.2, -D / 2 - 0.1, 1.0), 0.02, n=5)
    rod(s, "wood", vary(WOOD_OLD, rng), (-0.8, -D / 2 - 0.25, 0), (-0.8, -D / 2 - 0.1, 1.0), 0.02, n=5)
    box(s, "stone", (0.16, 0.18, 0.18), (0.55, 0.02, 0.42), T(-1.0, -D / 2 - 0.19, 0.82) @ R(-12, 0, 0), ch=0.006)
    mb.merge(s, M)


def scale_balance(mb, rng, M=None):
    """A balance scale: post, beam and two pans on cords. Base centre pivot."""
    s = MB()
    c = vary(BRASS, rng, 0.06)
    box_at(s, "wood", vary(WOOD_DARK, rng), (0, 0, 0.02), (0.3, 0.16, 0.04), ch=0.006)
    rod(s, "metal", c, (0, 0, 0.04), (0, 0, 0.5), 0.014, n=8)
    box_at(s, "metal", c, (0, 0, 0.51), (0.52, 0.02, 0.022), ch=0.004)
    for sx in (-1, 1):
        lathe(s, "metal", c, [(0.0, 0.0), (0.06, 0.0), (0.1, 0.025), (0.095, 0.028), (0.055, 0.006), (0.0, 0.006)], 12,
              T(sx * 0.25, 0, 0.2), split=False, caps=False)
        for a in (0, 120, 240):
            rr = math.radians(a)
            rod(s, "rope", vary(ROPE_OLD, rng), (sx * 0.25, 0, 0.5), (sx * 0.25 + 0.09 * math.cos(rr), 0.09 * math.sin(rr), 0.225), 0.003, n=3, caps=False)
    mb.merge(s, M)


def ledger_stack(mb, rng, n=3, M=None):
    """Tithe ledgers: bound books in a stack. Base centre pivot."""
    s = MB()
    z = 0.0
    for i in range(n):
        th = rng.uniform(0.035, 0.055)
        rot = rng.uniform(-8, 8)
        cc = vary(rng.choice([(0.34, 0.16, 0.12), (0.22, 0.26, 0.34), (0.40, 0.32, 0.20)]), rng)
        box(s, "sailcloth", cc, (0.32, 0.23, th), T(rng.uniform(-0.01, 0.01), 0, z + th / 2) @ R(0, 0, rot), ch=0.004)
        box(s, "paper", (0.93, 0.89, 0.78), (0.31, 0.215, th - 0.008), T(0.008, 0, z + th / 2) @ R(0, 0, rot))
        z += th
    mb.merge(s, M)


def stall_salvage(mb, rng, W=2.2, D=1.8, M=None):
    """Market stall D, the salvage buyer: a heavy table, a balance scale, crates waiting to go
    up to the station, a stool and a strongbox, under a plain patched awning. Front -Y."""
    s = MB()
    for i in range(3):
        box_at(s, "wood", vary(WOOD_DARK, rng), (0, -D / 2 + 0.15 + i * 0.25, 0.85), (W - 0.2, 0.24, 0.06), ch=0.008)
    for x in (-W / 2 + 0.2, W / 2 - 0.2):
        for y in (-D / 2 + 0.12, -D / 2 + 0.6):
            box_at(s, "wood", vary(WOOD_DARK, rng), (x, y, 0.41), (0.08, 0.08, 0.82), ch=0.008)
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, -D / 2 + 0.36, 0.2), (0.05, 0.5, 0.07))
    box_at(s, "metal", vary(RUST, rng), (0, -D / 2 - 0.015, 0.85), (W - 0.2, 0.012, 0.06))
    scale_balance(s, rng, M=T(0.3, -D / 2 + 0.35, 0.88))
    ledger_stack(s, rng, 2, M=T(-0.5, -D / 2 + 0.3, 0.88) @ R(0, 0, 12))
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, D / 2, 1.3), (0.08, 0.08, 2.6), ch=0.008)
        rod(s, "wood", vary(WOOD_OLD, rng), (x, -D / 2 - 0.5, 0), (x, -D / 2 - 0.5, 2.05), 0.03, n=7, ch=0.006)
        _guy(s, rng, (x, -D / 2 - 0.5, 2.05), (x * 1.2, -D / 2 - 1.3, 0.1))
    box_at(s, "wood", vary(WOOD, rng), (0, D / 2, 2.55), (W, 0.07, 0.08), ch=0.006)
    base = vary(rng.choice([CLOTH, CLOTH_COLS[5]]), rng, 0.04)
    _cloth_canopy(s, rng, [(-W / 2 - 0.1, -D / 2 - 0.55, 2.08), (W / 2 + 0.1, -D / 2 - 0.55, 2.08), (W / 2 + 0.1, D / 2 + 0.05, 2.6),
                           (-W / 2 - 0.1, D / 2 + 0.05, 2.6)], 0.12, lambda k, c: vary(base, rng, 0.04), patches=3)
    for i, (x, y, z) in enumerate(((-0.6, D / 2 - 0.35, 0), (0.25, D / 2 - 0.35, 0), (-0.2, D / 2 - 0.35, 0.47))):
        crate_lidded(s, rng, M=T(x, y, z) @ R(0, 0, rng.uniform(-4, 4)))
    box_at(s, "metal", vary(METAL_DARK, rng), (0.85, 0.2, 0.18), (0.42, 0.3, 0.36), ch=0.015)
    stool(s, rng, M=T(-0.2, 0.1, 0))
    mb.merge(s, M)


def awning_ridge(mb, rng, L=3.0, W=2.6, M=None):
    """A free-standing ridge awning (the divers' table under the middle finger): a ridge pole
    on two tall poles, cloth down both sides to edge bars on short poles; open all round."""
    s = MB()
    hr, he = 2.7, 1.95
    for x in (-L / 2, L / 2):
        rod(s, "wood", vary(WOOD_OLD, rng), (x, 0, 0), (x, 0, hr), 0.04, n=7, ch=0.008)
        for y in (-W / 2, W / 2):
            rod(s, "wood", vary(WOOD, rng), (x, y, 0), (x, y, he), 0.03, n=6, ch=0.006)
            _guy(s, rng, (x, y, he), (x * 1.35, y * 1.45, 0.1))
    rod(s, "wood", vary(WOOD_OLD, rng), (-L / 2 - 0.1, 0, hr), (L / 2 + 0.1, 0, hr), 0.035, n=7)
    for y in (-W / 2, W / 2):
        rod(s, "wood", vary(WOOD_OLD, rng), (-L / 2 - 0.1, y, he), (L / 2 + 0.1, y, he), 0.025, n=6)
    base = vary(rng.choice(CLOTH_COLS[:3]), rng, 0.04)
    for sy in (-1, 1):
        g = []
        for i in range(9):
            x = -L / 2 - 0.15 + (L + 0.3) * i / 8
            row = []
            for j in range(5):
                v = j / 4
                y = sy * (W / 2 + 0.05) * v
                z = hr + 0.04 + (he + 0.03 - hr - 0.04) * v - 0.07 * math.sin(math.pi * v)
                row.append((x, y, z))
            g.append(row)
        sheet(s, "sailcloth", lambda k, c: vary(base, rng, 0.04), g, thick=0.004, up=(0, 0, 1))
    mb.merge(s, M)


def stool(mb, rng, M=None):
    s = MB()
    lathe(s, "wood", vary(WOOD, rng), [(0.0, 0.42), (0.16, 0.42), (0.165, 0.435), (0.16, 0.45), (0.0, 0.45)], 12, split=True, caps=False)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        rod(s, "wood", vary(WOOD_OLD, rng), (0.17 * math.cos(a), 0.17 * math.sin(a), 0), (0.09 * math.cos(a), 0.09 * math.sin(a), 0.43), 0.02, n=6)
    mb.merge(s, M)


def bench(mb, rng, L=1.4, M=None):
    s = MB()
    for y in (-0.075, 0.075):
        box_at(s, "wood", vary(rng.choice([WOOD, WOOD_OLD]), rng), (0, y, 0.43), (L, 0.14, 0.035), ch=0.005)
    for x in (-L / 2 + 0.15, L / 2 - 0.15):
        for y in (-0.1, 0.1):
            beam(s, "wood", vary(WOOD_OLD, rng), (x, y * 1.2, 0), (x, y * 0.6, 0.415), 0.05, 0.05)
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, 0, 0.395), (0.05, 0.3, 0.05))
    mb.merge(s, M)


def table_breakfast(mb, rng, M=None):
    """Neela's battered low table (SET-11): four mismatched planks, three timber legs and one
    salvaged pipe leg, a strap repair. Built as its own prop because the Crown ending carries
    it up to the Chancellery. Base centre pivot."""
    s = MB()
    L, D, H = 0.92, 0.6, 0.4
    y = -D / 2
    for i, w in enumerate((0.16, 0.13, 0.17, 0.14)):
        ln = L - (0.06 if i == 2 else 0) + rng.uniform(-0.01, 0.01)
        c = vary(WOOD_NEW if i == 2 else rng.choice([WOOD_OLD, WOOD]), rng, 0.08)
        box_at(s, "wood", c, ((0.03 if i == 2 else 0), y + w / 2, H - 0.014), (ln, w, 0.028), rot=(rng.uniform(-0.8, 0.8), 0, rng.uniform(-0.6, 0.6)), ch=0.005)
        y += w + 0.008
    for x in (-L / 2 + 0.08, L / 2 - 0.08):
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, 0, H - 0.05), (0.04, D - 0.1, 0.06))
    for (x, y_) in ((-L / 2 + 0.08, -D / 2 + 0.08), (L / 2 - 0.08, -D / 2 + 0.08), (-L / 2 + 0.08, D / 2 - 0.08)):
        box_at(s, "wood", vary(WOOD_OLD, rng), (x, y_, (H - 0.03) / 2), (0.05, 0.05, H - 0.03), rot=(0, rng.uniform(-2, 2), 0), ch=0.005)
    rod(s, "metal", vary(RUST, rng), (L / 2 - 0.08, D / 2 - 0.08, 0), (L / 2 - 0.08, D / 2 - 0.08, H - 0.03), 0.02, n=8)
    box_at(s, "metal", vary(RUST, rng), (0.1, 0.0, H + 0.002), (0.05, 0.36, 0.004))
    mb.merge(s, M)


def bucket(mb, rng, M=None):
    """A salvaged tin bucket with a wire handle (Varun's, on the roof). Base centre pivot."""
    s = MB()
    prof = [(0.0, 0.0), (0.12, 0.0), (0.155, 0.3), (0.162, 0.305), (0.16, 0.315), (0.148, 0.31), (0.112, 0.012), (0.0, 0.012)]
    c = vary(rng.choice([GALV, PAINT["sky"]]), rng)
    lathe(s, "metal", lambda k, cc: vary(RUST, rng) if hnoise((cc.x * 6, cc.y * 6, cc.z * 6), 5) > 0.5 else c, prof, 16, split=False, caps=False)
    pts = [(0.158 * math.cos(math.radians(a)), 0.0, 0.3 + 0.16 * math.sin(math.radians(a)) ) for a in range(0, 181, 15)]
    tube(s, "metal", METAL_DARK, pts, 0.004, n=4)
    mb.merge(s, M)


def rope_coil(mb, rng, M=None):
    """A flat coil of rope with its tail. Base centre pivot."""
    s = MB()
    pts = []
    turns, r0, r1 = 5.5, 0.1, 0.3
    n = int(turns * 16)
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append((r * math.cos(a), r * math.sin(a), 0.022 + 0.005 * math.sin(a * 3)))
    last = Vector(pts[-1])
    pts += [(last.x + 0.15, last.y - 0.2, 0.02), (last.x + 0.35, last.y - 0.25, 0.02)]
    tube(s, "rope", vary(rng.choice([ROPE, ROPE_SYN]), rng), pts, 0.02, n=5)
    pts2 = [((0.18 + 0.09 * i / 44) * math.cos(2 * math.pi * 2 * i / 44), (0.18 + 0.09 * i / 44) * math.sin(2 * math.pi * 2 * i / 44), 0.058) for i in range(45)]
    tube(s, "rope", vary(ROPE, rng), pts2, 0.02, n=5)
    mb.merge(s, M)


def net_rack(mb, rng, L=2.6, M=None):
    """Two A-frames and a pole with a net hung over it to dry, floats along its hems.
    The net is a sheet: in Unreal it wants a masked net material."""
    s = MB()
    H = 1.9
    for x in (-L / 2, L / 2):
        for y in (-0.55, 0.55):
            rod(s, "wood", vary(WOOD_OLD, rng), (x, y, 0), (x, y * 0.05, H + 0.05), 0.033, n=6)
        rod(s, "wood", vary(WOOD, rng), (x, -0.3, 0.7), (x, 0.3, 0.7), 0.02, n=5)
    rod(s, "wood", vary(WOOD_OLD, rng), (-L / 2 - 0.25, 0, H), (L / 2 + 0.25, 0, H), 0.035, n=7)
    nc = vary(rng.choice(NET_COLS), rng, 0.05)
    g = []
    for i in range(15):
        x = -L / 2 + 0.1 + (L - 0.2) * i / 14
        row = []
        for j in range(11):
            v = j / 10
            if v < 0.5:
                d = (0.5 - v) * 2
                y, z = -0.05 - 0.35 * d ** 1.4, H + 0.04 - 1.35 * d
            else:
                d = (v - 0.5) * 2
                y, z = 0.05 + 0.3 * d ** 1.4, H + 0.04 - 1.15 * d
            y += 0.05 * math.sin(x * 5 + j) * d
            z += 0.06 * math.sin(x * 3.1) * d
            row.append((x, y, z))
        g.append(row)
    sheet(s, "rope", lambda k, c: vary(nc, rng, 0.05), g, thick=0.004, up=(0, 0, 1))
    for i in range(15):
        for j in (0, 10):
            if i % 2 == 0:
                p = g[i][j]
                ellipsoid(s, "panel", vary(rng.choice([(0.92, 0.48, 0.18), (0.92, 0.90, 0.84)]), rng), (p[0], p[1], p[2] - 0.03), (0.06, 0.05, 0.05), seg=8, rings=4)
    mb.merge(s, M)


def net_pile(mb, rng, M=None):
    """Heaped nets waiting to be mended (Revati's boat, the divers' table): several slumped
    folds, a couple of tails trailing on the floor, floats caught in the mesh."""
    s = MB()
    nc = vary(rng.choice(NET_COLS), rng, 0.05)
    lumps = [((0, 0, 0.0), (0.62, 0.48, 0.3))] + [((rng.uniform(-0.45, 0.45), rng.uniform(-0.3, 0.3), 0.0),
                                                   (rng.uniform(0.25, 0.42), rng.uniform(0.2, 0.32), rng.uniform(0.16, 0.3))) for _ in range(5)]
    for k, (c, r) in enumerate(lumps):
        st = len(s.v)
        ellipsoid(s, "rope", lambda kk, cc: vary(nc, rng, 0.07), c, r, seg=10, rings=6)
        s.jitter(st, 0.035, rng.randint(0, 99), keep_floor=0.0)
    for _ in range(3):  # tails of net trailing off the heap onto the floor
        a = rng.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        g = []
        for i in range(6):
            t = i / 5
            p = d * (0.35 + 0.75 * t)
            z = 0.22 * (1 - t) ** 2 + 0.012
            w = 0.18 + 0.12 * t
            g.append([tuple(p + side * (w * (j - 1)) + Vector((0, 0, z + 0.02 * math.sin(i * 2 + j)))) for j in range(3)])
        sheet(s, "rope", vary(nc, rng, 0.06), g, thick=0.004, up=(0, 0, 1))
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.15, 0.5)
        z = 0.3 * max(0.0, 1 - (r / 0.62) ** 2) + 0.04
        ellipsoid(s, "panel", vary(rng.choice([(0.92, 0.48, 0.18), (0.92, 0.90, 0.84)]), rng), (r * math.cos(a), r * 0.72 * math.sin(a), z), (0.065, 0.05, 0.05), seg=8, rings=4)
    mb.merge(s, M)


def washing_line(mb, rng, span=6.0, sag=0.35, M=None):
    """A line of washing between two anchors (pivot at the start, the line runs along +X)."""
    s = MB()
    pts = catenary((0, 0, 0), (span, 0, 0), sag, 24)
    tube(s, "rope", vary(ROPE_SYN, rng), pts, 0.006, n=4)
    t = 0.06
    while t < 0.9:
        ww, hh = rng.uniform(0.3, 0.7), rng.uniform(0.3, 0.9)
        col = vary(rng.choice(CLOTH_COLS + [CLOTH]), rng, 0.08)
        g = []
        for i in range(4):
            u = t + ww / span * i / 3
            x = u * span
            z0 = -4 * sag * u * (1 - u)
            g.append([(x, 0.01 * math.sin(i + j), z0 - 0.01 - hh * j / 2) for j in range(3)])
        sheet(s, "sailcloth", col, g, thick=0.003, up=(0, -1, 0))
        for i in (0, 3):
            u = t + ww / span * i / 3
            box_at(s, "wood", vary(WOOD_NEW, rng), (u * span, 0, -4 * sag * u * (1 - u) + 0.0), (0.012, 0.02, 0.06))
        t += (ww + rng.uniform(0.1, 0.4)) / span
    mb.merge(s, M)


# =============================================================================== the water's edge

def water_steps(mb, rng, W=4.0, rise=3.6, step_h=0.2, tread=0.34, landing=1.2, cheek=0.5, water_z=0.6, rings=True, M=None):
    """Steps cut into the stone down to the water, with carved cheek walls, worn edges, a wet
    and weedy band at the waterline and mooring rings on the cheek ends. They descend toward
    -Y. Pivot: base centre of the stone (lowest tread top is step_h above it). water_z says
    where the sea will be, for the wet colouring (0.6 for the market: place it at z = -0.6)."""
    s = MB()
    n = int(round(rise / step_h))
    run = (n - 1) * tread + landing
    yf = -run / 2

    def scol(z):
        if z < water_z - 0.05:
            return vary(ALGAE, rng, 0.08)
        if z < water_z + 0.45:
            return vary(STONE_WET, rng, 0.08)
        return vary(STONE, rng, 0.06)
    for k in range(1, n + 1):
        zt = k * step_h + rng.uniform(-0.008, 0.008)
        y0 = yf + (k - 1) * tread + rng.uniform(-0.012, 0.012)
        y1 = yf + run if k == n else yf + k * tread
        box_at(s, "stone", scol(zt), (rng.uniform(-0.02, 0.02), (y0 + y1) / 2, zt / 2), (W - rng.uniform(0.0, 0.05), y1 - y0, zt), ch=0.035)
    top_off = 0.45
    for sx in (-1, 1):
        xi, xo = sx * W / 2, sx * (W / 2 + cheek)
        ys = [yf - 0.3] + [yf + run * i / 12 for i in range(13)]

        def ztop(y):
            if y < yf:
                return step_h + top_off
            if y > yf + (n - 1) * tread:
                return rise + top_off
            return step_h + top_off + (y - yf) / ((n - 1) * tread) * (rise - step_h)
        levels = 4
        P = {}
        for i, y in enumerate(ys):
            for j in range(levels + 1):
                for side, x in (("i", xi), ("o", xo)):
                    z = ztop(y) * j / levels
                    p = Vector((x, y, z))
                    if j > 0:
                        p += Vector((hnoise(p, 21) * 0.04, hnoise(p, 22) * 0.03, hnoise(p, 23) * 0.03))
                    P[(i, j, side)] = p
        verts = []

        def vid(key):
            verts.append(P[key])
            return len(verts) - 1
        groups = {"in": [], "out": [], "top": [], "front": [], "back": []}
        for i in range(len(ys) - 1):
            for j in range(levels):
                for side, g in (("i", "in"), ("o", "out")):
                    groups[g].append([vid((i, j, side)), vid((i + 1, j, side)), vid((i + 1, j + 1, side)), vid((i, j + 1, side))])
            groups["top"].append([vid((i, levels, "i")), vid((i + 1, levels, "i")), vid((i + 1, levels, "o")), vid((i, levels, "o"))])
        last = len(ys) - 1
        for j in range(levels):
            groups["front"].append([vid((0, j, "i")), vid((0, j, "o")), vid((0, j + 1, "o")), vid((0, j + 1, "i"))])
            groups["back"].append([vid((last, j, "i")), vid((last, j, "o")), vid((last, j + 1, "o")), vid((last, j + 1, "i"))])
        dirs = {"in": Vector((-sx, 0, 0)), "out": Vector((sx, 0, 0)), "top": Vector((0, 0, 1)), "front": Vector((0, -1, 0)), "back": Vector((0, 1, 0))}
        for g, fl in groups.items():
            s.add(verts, fl, "stone", lambda k, c: scol(c.z) if c.z < water_z + 0.5 else vary(STONE, rng, 0.05), orient=(lambda d: (lambda c: d))(dirs[g]))
        if rings:
            for z in (water_z + 0.35, water_z + 1.1):
                sub = MB()
                mooring_ring(sub, rng)
                s.merge(sub, T((xi + xo) / 2, yf - 0.3 - 0.0, z))
    mb.merge(s, M)


def bollard_stone(mb, rng, roped=False, M=None):
    """A carved stone bollard on a rough plinth; roped=True adds turns of mooring line and a
    tail running off toward the water (+X). Base centre pivot."""
    s = MB()
    rough_box(s, "stone", vary(STONE, rng), (0.56, 0.56, 0.18), T(0, 0, 0.09), div=(2, 2, 1), amp=0.02, seed=rng.randint(0, 99))
    c = vary(STONE, rng, 0.05)
    prof = [(0.2, 0.17), (0.2, 0.2), (0.17, 0.26), (0.16, 0.52), (0.15, 0.58), (0.24, 0.65), (0.25, 0.72), (0.21, 0.78), (0.0, 0.8)]
    lathe(s, "stone", lambda k, cc: vary(mix(c, STONE_WET, 0.35), rng, 0.03) if 0.5 < cc.z < 0.62 else c, prof, 14, smooth=True, split=False, caps=False)
    if roped:
        for i, z in enumerate((0.42, 0.48, 0.54)):
            torus(s, "rope", vary(ROPE, rng), (0, 0, z), 0.185, 0.02, n1=14, n2=5, M=R(rng.uniform(-6, 6), rng.uniform(-6, 6), 0))
        tube(s, "rope", vary(ROPE, rng), [(0.18, 0, 0.5), (0.5, 0.02, 0.38), (0.9, 0.04, 0.12), (1.4, 0.05, -0.2)], 0.02, n=5)
    mb.merge(s, M)


def bitt_metal(mb, rng, M=None):
    """A salvaged steel double bitt bolted to a deck or stone. Base centre pivot."""
    s = MB()
    box_at(s, "metal", vary(RUST_DARK, rng), (0, 0, 0.015), (0.82, 0.3, 0.03), ch=0.005)
    for x in (-0.25, 0.25):
        lathe(s, "metal", vary(rng.choice([RUST, METAL_DARK]), rng),
              [(0.09, 0.03), (0.09, 0.4), (0.13, 0.42), (0.13, 0.47), (0.0, 0.48)], 14, T(x, 0, 0), split=True, caps=True)
    rod(s, "metal", vary(RUST, rng), (-0.25, 0, 0.25), (0.25, 0, 0.25), 0.03, n=8)
    for x, y in ((-0.36, -0.1), (0.36, -0.1), (-0.36, 0.1), (0.36, 0.1)):
        cylinder(s, "metal", METAL_DARK, 0.018, 0.04, T(x, y, 0.02), n=6)
    mb.merge(s, M)


def mooring_ring(mb, rng, M=None):
    """An iron ring on a staple set in a stone block, for a wall or a step's cheek. Pivot: the
    wall face behind the block; the ring hangs on the -Y side."""
    s = MB()
    rough_box(s, "stone", vary(mix(STONE, STONE_WET, 0.4), rng), (0.28, 0.1, 0.28), T(0, -0.05, 0), div=(2, 1, 2), amp=0.012, seed=rng.randint(0, 99), floor=False)
    tube(s, "metal", vary(RUST_DARK, rng), [(-0.04, -0.1, 0.04), (-0.04, -0.15, 0.04), (0.04, -0.15, 0.04), (0.04, -0.1, 0.04)], 0.012, n=5)
    torus(s, "metal", vary(RUST, rng), (0, -0.155, -0.08), 0.12, 0.016, axis="y", n1=14, n2=5, M=R(18, 0, 0))
    mb.merge(s, M)


def mooring_post(mb, rng, M=None):
    """A timber mooring post with rope wear, for landings. Base centre pivot."""
    s = MB()
    cylinder(s, "wood", vary(WOOD_OLD, rng), 0.1, 1.15, None, n=8, ch=0.015, r2=0.09)
    lathe(s, "metal", vary(RUST, rng), [(0.0, 1.15), (0.1, 1.15), (0.1, 1.18), (0.0, 1.19)], 8, split=True, caps=False)
    for z in (0.75, 0.82):
        torus(s, "rope", vary(ROPE, rng), (0, 0, z), 0.105, 0.018, n1=10, n2=5, M=R(rng.uniform(-8, 8), 0, 0))
    mb.merge(s, M)


# =============================================================================== festival

def fish_lantern(mb, rng, L=0.5, col=None, drop=0.25, flat=1.0, pole=False, M=None):
    """A folded paper fish lantern: a faceted six-sided body (the folds), forked tail, dorsal
    and side fins, eyes, and a small burner hung in the open belly, so the same lantern can hang
    on a string or be lit and released to rise (Chapter 2). Pivot: the top of the string (or the
    middle of the carry pole for the big ones children carry)."""
    s = MB()
    col = col or vary(rng.choice(PAPER_COLS), rng, 0.04)
    dark = mix(col, (0.5, 0.2, 0.1), 0.18)
    prof = [(0.035 * L / 0.5, 0.0), (0.16 * L, 0.12 * L), (0.22 * L, 0.33 * L), (0.19 * L, 0.52 * L), (0.07 * L, 0.7 * L), (0.0, 0.72 * L)]
    rmax = 0.22 * L
    body = T(-0.36 * L, 0, 0) @ R(0, 90, 0) @ S(1.0, flat * 0.8, 1.0)
    # R(0,90,0) maps local Z to +X: the nose at -0.36L, the tail toward +X; S flattens the sides (Y)
    lathe(s, "paper", lambda k, c: col if k % 2 == 0 else dark, prof, 6, body, caps=True, smooth=False, split=True, phase=math.pi / 6)
    tx = 0.34 * L
    lobes = [[(tx, 0, 0.03 * L), (tx + 0.27 * L, 0, 0.19 * L * flat ** 0), (tx + 0.17 * L, 0, 0.0), (tx, 0, 0.0)],
             [(tx, 0, 0.0), (tx + 0.17 * L, 0, 0.0), (tx + 0.27 * L, 0, -0.17 * L), (tx, 0, -0.03 * L)]]
    for q in lobes:
        sheet(s, "paper", dark, [[q[0], q[3]], [q[1], q[2]]], thick=0.003, up=(0, 1, 0), smooth=False)
    df = [(-0.12 * L, 0, rmax * 0.85), (0.1 * L, 0, rmax * 0.8), (-0.06 * L, 0, rmax * 1.55), (-0.1 * L, 0, rmax * 1.5)]
    sheet(s, "paper", dark, [[df[0], df[3]], [df[1], df[2]]], thick=0.003, up=(0, 1, 0), smooth=False)
    for sy in (-1, 1):
        yy = sy * rmax * flat * 0.78
        fin = [(-0.12 * L, yy, -0.05 * L), (0.02 * L, yy, -0.06 * L), (0.0, yy + sy * 0.08 * L, -0.14 * L), (-0.1 * L, yy + sy * 0.06 * L, -0.12 * L)]
        sheet(s, "paper", dark, [[fin[0], fin[3]], [fin[1], fin[2]]], thick=0.003, up=(0, 0, -1), smooth=False)
        box_at(s, "paper", (0.08, 0.06, 0.05), (-0.25 * L, sy * (0.15 * L * flat * 0.8 + 0.003), 0.02 * L), (0.045 * L, 0.004, 0.045 * L))
    # the burner hangs in the open belly, so a lantern can hang on a string or be lit and let go to rise
    bz = -rmax * 0.82
    torus(s, "metal", METAL_DARK, (-0.04 * L, 0, bz), 0.07 * L, 0.004, n1=8, n2=3)
    for sx in (-1, 1):
        rod(s, "metal", METAL_DARK, (-0.04 * L + sx * 0.07 * L, 0, bz), (-0.04 * L, 0, bz - 0.04 * L), 0.003, n=3, caps=False)
    cylinder(s, "metal", METAL_DARK, 0.022 * L, 0.025 * L, T(-0.04 * L, 0, bz - 0.055 * L), n=6)
    cz = rmax
    if pole:
        span = 0.7 * L
        rod(s, "wood", vary(WOOD_NEW, rng), (-span, 0, cz + drop), (span, 0, cz + drop), 0.014, n=6)
        for x in (-0.2 * L, 0.15 * L):
            tube(s, "rope", (0.9, 0.9, 0.85), [(x, 0, cz * 0.7), (x, 0, cz + drop)], 0.003, n=3)
        off = T(0, 0, -(cz + drop))
    else:
        tube(s, "rope", (0.9, 0.9, 0.85), [(-0.04 * L, 0, cz * 0.7), (-0.04 * L, 0, cz + drop)], 0.003, n=3)
        off = T(0.04 * L, 0, -(cz + drop))
    mb.merge(s, (M @ off) if M is not None else off)


def lantern_string(mb, rng, span=8.0, sag=0.6, count=9, M=None):
    """A sagging line of paper fish lanterns between two anchors 'span' apart along +X.
    Pivot: the start anchor. For the day before the festival (strung, unlit) and festival
    nights (lit: give M_TOWN_Paper an emissive in Unreal)."""
    s = MB()
    pts = catenary((0, 0, 0), (span, 0, 0), sag, 32)
    tube(s, "rope", vary(ROPE_OLD, rng), pts, 0.006, n=4)
    for i in range(count):
        t = (i + 0.5) / count
        x = t * span
        z = -4 * sag * t * (1 - t)
        sub = MB()
        fish_lantern(sub, rng, L=rng.uniform(0.36, 0.5), drop=rng.uniform(0.12, 0.3))
        s.merge(sub, T(x, 0, z) @ R(0, 0, rng.uniform(-30, 30) + (180 if rng.random() < 0.3 else 0)))
    mb.merge(s, M)


def bunting_fish(mb, rng, span=10.0, sag=0.5, M=None):
    """Bunting of small flat folded-paper fish, strung between the kings' shoulders on festival
    day. Pivot: the start anchor."""
    s = MB()
    tube(s, "rope", vary(ROPE_SYN, rng), catenary((0, 0, 0), (span, 0, 0), sag, 30), 0.005, n=4)
    x = 0.2
    k = 0
    while x < span - 0.2:
        t = x / span
        z = -4 * sag * t * (1 - t)
        c = PAPER_COLS[k % len(PAPER_COLS)]
        fl = 0.2
        q1 = [(x - 0.03, 0, z - 0.01), (x + 0.03, 0, z - 0.01), (x + 0.05, 0, z - fl * 0.55), (x - 0.05, 0, z - fl * 0.55)]
        sheet(s, "paper", c, [[q1[0], q1[3]], [q1[1], q1[2]]], thick=0.002, up=(0, 1, 0), smooth=False)
        q2 = [(x - 0.05, 0, z - fl * 0.55), (x + 0.05, 0, z - fl * 0.55), (x + 0.06, 0, z - fl), (x - 0.06, 0, z - fl)]
        sheet(s, "paper", mix(c, (0.5, 0.2, 0.1), 0.15), [[q2[0], q2[3]], [q2[1], q2[2]]], thick=0.002, up=(0, 1, 0), smooth=False)
        x += 0.3
        k += 1
    mb.merge(s, M)


def lantern_stack(mb, rng, M=None):
    """Lanterns folded flat and stacked in a basket for tomorrow, a few spilling over.
    Base centre pivot."""
    s = MB()
    basket(s, rng, r=0.4, h=0.22)
    z = 0.03
    for i in range(12):
        sub = MB()
        fish_lantern(sub, rng, L=rng.uniform(0.4, 0.5), drop=0.0, flat=0.25)
        a = rng.uniform(0, 360)
        r = rng.uniform(0.0, 0.12) if i < 9 else 0.38
        p = Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z))
        tilt = 0 if i < 9 else rng.uniform(15, 30)
        s.merge(sub, T(p.x, p.y, p.z + 0.04) @ R(0, 0, a) @ R(90 + tilt, 0, 0) @ T(0, 0, 0.11))
        z += 0.022
    mb.merge(s, M)


# =============================================================================== the Palm

def tithe_table(mb, rng, L=6.0, D=0.9, H=0.82, M=None):
    """The king's long tithe table on the Palm (PROP-16): heavy planks with breadboard ends,
    three trestles, a stretcher, and a steel strip along the front edge where coils are slapped
    down all day. Base centre pivot; the counters sit on the +Y side."""
    s = MB()
    y = -D / 2
    k = 0
    while y < D / 2 - 0.05:
        w = min(rng.uniform(0.2, 0.24), D / 2 - y)
        box_at(s, "wood", vary(rng.choice([WOOD_DARK, WOOD]), rng, 0.08), (0, y + w / 2, H - 0.03), (L - 0.24, w - 0.006, 0.06), ch=0.008)
        y += w
        k += 1
    for sx in (-1, 1):
        box_at(s, "wood", vary(WOOD_DARK, rng), (sx * (L / 2 - 0.06), 0, H - 0.03), (0.12, D + 0.02, 0.065), ch=0.008)
    for x in (-L / 2 + 0.5, 0.0, L / 2 - 0.5):
        box_at(s, "wood", vary(WOOD_DARK, rng), (x, 0, H - 0.11), (0.1, D - 0.1, 0.1), ch=0.008)
        box_at(s, "wood", vary(WOOD_DARK, rng), (x, 0, 0.05), (0.12, D - 0.05, 0.1), ch=0.008)
        for sy in (-1, 1):
            beam(s, "wood", vary(WOOD_DARK, rng), (x, sy * (D / 2 - 0.12), 0.08), (x, sy * 0.12, H - 0.15), 0.08, 0.08, ch=0.008)
    box_at(s, "wood", vary(WOOD_DARK, rng), (0, 0, 0.32), (L - 1.0, 0.07, 0.14), ch=0.008)
    box_at(s, "metal", vary(GALV, rng), (0, -D / 2 - 0.004, H - 0.03), (L - 0.3, 0.008, 0.065))
    mb.merge(s, M)

"""Jaladhi's working boats: Dhruv's winch boat (BOAT-04), Gopal's skiff (BOAT-01),
Revati's boat (BOAT-03) and two generic town boats (BOAT-18).

Jaladhi lives on salvage, so these boats are old, patched and repainted, with Mohan's
painted eyes on every bow (rulebook; Chapter 1 scenes 2, 3, 11, 12, 13). Each boat's root is
its hull, at (0, 0, 0) on the waterline, bow toward +X.
"""
import math

from mathutils import Matrix, Vector

import boats_hull as H
import boats_parts as BP


# ---------------------------------------------------------------------------- shared fittings
def gunwales(mb, hull, mat="wood_dark", w=0.05, h=0.05, inset=-0.012, t0=0.0, t1=1.0, dz=0.0):
    for side in (1, -1):
        pts = hull.sheer_line(side, 40, t0, t1, dz=dz - h / 2 + 0.01, inset=inset)
        mb.sweep(pts, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], mat)


def rub_strake(mb, hull, dz, mat="wood_dark", w=0.05, h=0.06, t0=0.03, t1=0.97):
    for side in (1, -1):
        pts = []
        for p in hull.sheer_line(side, 40, t0, t1, dz=dz):
            q, nrm = hull.project(p.x, p.z, side, offset=w / 2)
            if q is not None:
                pts.append(q)
        if len(pts) > 2:
            mb.sweep(pts, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], mat)


def stem_band(mb, hull, r=0.02, mat="steel_dark"):
    pts = hull.stem_line()
    pts = [p + Vector((r * 0.6, 0, 0)) for p in pts]
    mb.tube(pts, r, mat, n=6)


def keel_strip(mb, hull, w=0.06, d=0.08, t0=0.04, t1=0.96, mat="wood_dark"):
    pts = hull.keel_line(30, t0, t1, dz=-d / 2 + 0.01)
    mb.sweep(pts, [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], mat)


def thwart(mb, hull, x, z, depth=0.24, th=0.035, mat="wood_old", skin=0.025):
    hw = hull.inner_half_width(x, z, skin)
    if hw:
        mb.box((x, 0, z), (depth, 2 * hw, th), mat)
    return hw


def floorboards(mb, hull, x0, x1, z, mat="wood_old", slat=0.09, gap=0.03, skip=None, seg=0.5):
    """Slatted floorboards between x0 and x1 at height z, following the hull's plan shape:
    each slat runs as far as the hull is wide enough for it. skip=(xa, xb) leaves a gap."""
    xs = [x0 + (x1 - x0) * i / max(1, int((x1 - x0) / seg)) for i in range(int((x1 - x0) / seg) + 1)]
    widths = [(hull.inner_half_width(x, z + 0.03) or 0.0) - 0.03 for x in xs]
    hw_max = max(widths)
    n = max(1, int((2 * hw_max + gap) / (slat + gap)))
    span = n * slat + (n - 1) * gap
    for i in range(n):
        y = -span / 2 + slat / 2 + i * (slat + gap)
        runs, start = [], None
        for k in range(len(xs) - 1):
            ok = min(widths[k], widths[k + 1]) >= abs(y) + slat / 2
            if ok and start is None:
                start = xs[k]
            if (not ok or k == len(xs) - 2) and start is not None:
                runs.append((start, xs[k + 1] if ok else xs[k]))
                start = None
        for a, b in runs:
            pieces = [(a, b)]
            if skip:
                pieces = [(a, min(b, skip[0])), (max(a, skip[1]), b)]
            for pa, pb in pieces:
                if pb - pa > 0.05:
                    mb.box(((pa + pb) / 2, y, z), (pb - pa, slat, 0.02), mat)
    for k, x in enumerate(xs[1:-1], 1):
        w = widths[k] * 2 - 0.04
        if w > 0.1:
            mb.box((x, 0, z - 0.022), (0.05, w, 0.025), mat)
    return hw_max, span


def patches(mb, hull, specs):
    for x0, x1, z0, z1, side, mat in specs:
        hull.patch(mb, x0, x1, z0, z1, side, mat, offset=0.012, nx=8, nz=4)


def eyes(hull, mb, x, z, w, style="classic", rim="eye_black", iris="eye_iris"):
    for side in (1, -1):
        H.paint_eye(hull, mb, x, z, w, side, style, rim, iris)


def finish(coll, hull_obj, objs):
    for o in objs:
        if o is not None and o.parent is None and o is not hull_obj:
            H.parent_keep(o, hull_obj)


# ============================================================================ BOAT-04
def winch_boat(coll=None):
    """Dhruv's winch boat: the biggest working boat in town. A winch arm (a king post and a
    luffing boom) over the starboard side that the carrier hangs from, a winch drum, a
    tiller, crew gear on deck and a towing post for the skiff astern."""
    ID, P = "BOAT-04", "B04"
    coll = coll or H.kit_collection(ID, "winch_boat")
    hull = H.Hull(14.0, n=9, stations=34, decked=True, bulwark=0.55, bulwark_t=0.08, camber=0.12,
                  rake_bow=1.1, rake_stern=0.3,
                  beam=[(0, 1.75), (0.35, 2.2), (0.6, 2.2), (0.85, 1.7), (1, 0.03)],
                  sheer=[(0, 1.35), (0.5, 1.15), (1, 1.95)],
                  keel=[(0, -0.75), (0.35, -1.1), (0.8, -1.0), (0.95, -0.3), (1, 0.5)],
                  deadrise=[(0, 8), (0.5, 14), (0.9, 30), (1, 40)],
                  flare=[(0, 6), (0.6, 8), (1, 26)], full=[(0, 0.75), (0.5, 0.8), (1, 0.35)])
    ho = hull.build(f"{P}_hull", coll, "paint_blue_worn", deck_mat="wood_deck", bevel=(0.02, 1))
    parts = {"hull": ho}

    # paint, patches, eyes, rails
    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, 0.03, 0.12, "paint_cream_worn", ref="abs", t0=0.01, t1=0.93)     # boot stripe
        hull.band(mb, side, 0.03, 0.5, "paint_cream_worn", t0=0.0, t1=0.96)                 # bulwark
    patches(mb, hull, [(-5.2, -4.0, 0.35, 0.95, 1, "salvage_patch"), (-1.0, 0.4, 0.25, 0.8, 1, "salvage_patch_b"),
                       (2.4, 3.3, 0.4, 0.9, 1, "salvage_patch"), (-3.6, -2.2, 0.3, 0.85, -1, "salvage_patch_b"),
                       (1.2, 2.1, 0.45, 1.0, -1, "salvage_patch"), (4.0, 4.8, 0.5, 1.1, -1, "salvage_patch_b")])
    eyes(hull, mb, 5.75, 1.25, 0.9)
    deco = mb.build(f"{P}_paint_and_eyes", coll, recalc=False, smooth=None)

    mb = H.MB()
    rub_strake(mb, hull, -0.05, "wood_dark", 0.1, 0.12)
    for side in (1, -1):
        pts = hull.rail_line(side, 40, 0.0, 1.0, dz=0.025, inset=0.03)
        mb.sweep(pts, [(-0.07, -0.025), (0.07, -0.025), (0.07, 0.025), (-0.07, 0.025)], "wood_dark")
    stem_band(mb, hull, 0.035)
    keel_strip(mb, hull, 0.14, 0.22, 0.03, 0.94, "paint_blue_worn")
    # rudder gudgeons on the transom
    xt = hull.x_at(0.0, 0.5)
    for z in (-0.3, 0.6):
        mb.box((xt - 0.12, 0, z), (0.24, 0.1, 0.06), "steel_dark")

    dz = lambda x, y=0.0: hull.deck_z(x, y)
    # cuddy forward: a small deckhouse (shelter, blankets, Dhruv's spares)
    cz = dz(4.2)
    cx0, cx1, cw, ch = 3.1, 5.2, 2.2, 1.55
    mb.box(((cx0 + cx1) / 2, 0, cz + ch / 2), (cx1 - cx0, cw, ch), "paint_cream_worn")
    mb.box(((cx0 + cx1) / 2, 0, cz + ch + 0.04), (cx1 - cx0 + 0.3, cw + 0.3, 0.08), "salvage_patch")
    for k in range(9):
        y = -cw / 2 - 0.1 + k * (cw + 0.2) / 8
        mb.box(((cx0 + cx1) / 2, y, cz + ch + 0.1), (cx1 - cx0 + 0.3, 0.05, 0.04), "salvage_patch")
    mb.box((cx0 - 0.01, 0.2, cz + 0.85), (0.04, 0.7, 1.5), "wood_dark")                     # door
    for side in (1, -1):
        for x in (3.6, 4.6):
            mb.cyl((x, side * (cw / 2 + 0.01), cz + 1.05), 0.13, 0.03, "steel_dark", axis="Y", n=14)
            mb.cyl((x, side * (cw / 2 + 0.025), cz + 1.05), 0.1, 0.02, "mn_glass", axis="Y", n=14)
    BP.lantern(mb, (4.9, 0.7, cz + ch + 0.12))
    # bollards, towing post, hatch
    for x, y in ((6.0, 0.45), (6.0, -0.45), (-6.1, 1.2), (-6.1, -1.2)):
        BP.bollard(mb, (x, y, dz(x, y)), 0.09, 0.3, double=False)
    mb.cyl((-6.4, 0, dz(-6.4) + 0.4), 0.12, 0.8, "wood_dark", n=12)                          # towing post
    mb.cyl((-6.4, 0, dz(-6.4) + 0.62), 0.05, 0.5, "wood_dark", axis="Y", n=8)
    BP.hatch(mb, (-3.6, 0, dz(-3.6)), (1.2, 1.0))
    # crane pedestal (the slewing part is a moving part)
    xc, yc = 0.6, -1.35
    zc = dz(xc, yc)
    mb.cyl((xc, yc, zc + 0.03), 0.38, 0.06, "steel_dark", n=16)
    mb.cyl((xc, yc, zc + 0.48), 0.2, 0.9, "paint_yellow", n=16)
    zt = zc + 0.96
    # winch frame (the drum turns)
    xw, yw = -1.1, -0.35
    zw = dz(xw, yw)
    for s in (1, -1):
        mb.box((xw, yw + s * 0.46, zw + 0.42), (0.75, 0.06, 0.84), "paint_yellow")
    mb.box((xw, yw, zw + 0.04), (0.9, 1.1, 0.08), "steel_dark")
    mb.box((xw, yw - 0.66, zw + 0.3), (0.5, 0.34, 0.5), "steel_dark")                        # motor
    mb.cyl((xw, yw - 0.52, zw + 0.5), 0.07, 0.14, "steel_dark", axis="Y", n=10)
    mb.box((xw + 0.45, yw + 0.55, zw + 0.55), (0.06, 0.06, 0.9), "safety_red", rot=(0, -15, 0))   # brake lever
    # dive ladder over the starboard side, aft of the crane
    xl = -0.6
    hwl = hull.half_beam_at(xl, 1.0) or 2.1
    for dy in (-0.2, 0.2):
        mb.beam((xl + dy, -hwl - 0.08, 1.95), (xl + dy, -hwl - 0.18, -0.9), 0.04, 0.04, "steel_galv")
    for k in range(8):
        z = 1.7 - k * 0.32
        f = (1.95 - z) / 2.85
        mb.cyl((xl, -hwl - 0.08 - 0.1 * f, z), 0.016, 0.4, "steel_galv", axis="X", n=6)
    # tyre fenders hung over the sides
    for x in (-4.2, -2.0, 2.0, 4.0):
        for side in (1, -1):
            hw = hull.half_beam_at(x, 0.6)
            rz = hull.sheer_at(x) + 0.55
            hr = hull.half_beam_at(x, rz - 0.05)
            if hw and hr:
                BP.tire(mb, (x, side * (hw + 0.1), 0.55), side, 0.24, 0.08)
                BP.rope_between(mb, (x, side * (hw + 0.1), 0.8), (x, side * (hr + 0.03), rz + 0.02), 0.02, 0.012)
    fit = mb.build(f"{P}_fittings", coll, bevel=(0.008, 1))

    # crew gear (props that can be moved around)
    mb = H.MB()
    xr = -3.0
    zr = dz(xr, 1.4)
    mb.box((xr, 1.45, zr + 0.35), (1.2, 0.08, 0.06), "steel_dark")
    mb.box((xr, 1.45, zr + 0.12), (1.2, 0.08, 0.06), "steel_dark")
    for k in range(5):
        BP.air_bottle(mb, (xr - 0.5 + k * 0.25, 1.32, zr), 0.09, 0.66)
    BP.crate(mb, (-4.8, -1.2, dz(-4.8, -1.2)), (0.7, 0.5, 0.45), rot=8)
    BP.crate(mb, (-4.75, -1.15, dz(-4.8, -1.2) + 0.45), (0.6, 0.45, 0.35), rot=-5)
    BP.coil(mb, (-2.0, 1.2, dz(-2.0, 1.2)), 0.3, 0.02, 4)
    BP.coil(mb, (1.9, 1.0, dz(1.9, 1.0)), 0.25, 0.018, 3)
    mb.box((0.8, 1.55, dz(0.8, 1.5) + 0.25), (1.6, 0.45, 0.5), "wood_old")                    # gear bench
    BP.bucket(mb, (0.4, 1.5, dz(0.8, 1.5) + 0.5))
    gear = mb.build(f"{P}_crew_gear", coll, bevel=(0.006, 1))

    # ---- crane: slewing king post (Z) and luffing boom (X)
    mb = H.MB()
    mb.cyl((xc, yc, zt + 0.06), 0.3, 0.12, "steel_dark", n=18)
    mb.frustum((xc, yc, zt + 0.12), (xc, yc, zt + 3.1), 0.13, 0.09, "paint_yellow", 14)
    mb.box((xc, yc, zt + 3.15), (0.24, 0.24, 0.18), "steel_dark")                            # masthead block
    mb.cyl((xc, yc - 0.14, zt + 3.15), 0.1, 0.05, "steel_dark", axis="Y", n=12)            # sheave
    heel = Vector((xc, yc - 0.22, zt + 0.55))
    for s in (1, -1):
        mb.box(heel + Vector((s * 0.13, 0.08, 0)), (0.03, 0.22, 0.22), "steel_dark")
    slew = mb.build(f"{P}_crane_slew", coll, origin=(xc, yc, zt), bevel=(0.006, 1))
    H.moving(slew, "hinge", "Z", -100, 100, 75,
             "winch arm slews about its post: 0 = over the starboard side (working), +75 = swung forward toward stowed")
    parts["crane_slew"] = slew

    luff = math.radians(52)
    Lb = 5.0
    d = Vector((0, -math.cos(luff), math.sin(luff)))
    tip = heel + d * Lb
    mb = H.MB()
    mb.cyl(heel, 0.07, 0.24, "steel_dark", axis="X", n=12)
    segs = 6
    for k in range(segs):
        a = heel + d * (Lb * k / segs)
        b = heel + d * (Lb * (k + 1) / segs)
        w = 0.24 - 0.08 * k / segs
        mb.beam(a, b, w, w * 1.1, "paint_yellow", up=(1, 0, 0))
    for s in (1, -1):
        mb.box(tip + Vector((s * 0.09, 0, -0.06)), (0.025, 0.36, 0.36), "steel_dark")
    mb.cyl(tip + Vector((0, 0, -0.06)), 0.15, 0.08, "steel_dark", axis="X", n=16)
    for k in range(1, segs):                                                                   # lattice braces
        a = heel + d * (Lb * k / segs)
        mb.box(a + Vector((0, 0, -0.14)), (0.04, 0.04, 0.12), "steel_dark")
    boom = mb.build(f"{P}_crane_boom", coll, origin=heel, bevel=(0.006, 1))
    H.parent_keep(boom, slew)
    H.moving(boom, "hinge", "X", -25, 40, -15,
             "boom luffs on its heel pin: 0 = 52 deg up (working), -25 raises it to 77 deg, +40 lowers to 12 deg")
    parts["crane_boom"] = boom
    cable_out = tip + Vector((0, -0.15, -0.06))
    H.socket("cable_out", cable_out, boom, coll)
    H.socket("topping_lift", tip + Vector((0, 0, 0.12)), boom, coll)
    H.socket("masthead", (xc, yc - 0.14, zt + 3.15), slew, coll)

    # ---- winch drum (spins)
    mb = H.MB()
    wc = Vector((xw, yw, zw + 0.5))
    mb.cyl(wc, 0.22, 0.84, "steel_dark", axis="Y", n=20)
    mb.cyl(wc, 0.28, 0.76, "steel_galv", axis="Y", n=20)                                   # wound cable
    for s in (1, -1):
        mb.cyl(wc + Vector((0, s * 0.4, 0)), 0.36, 0.04, "paint_yellow", axis="Y", n=20)
    drum = mb.build(f"{P}_winch_drum", coll, origin=wc, smooth=50)
    H.moving(drum, "spin", "Y", -3600, 3600, 0, "winch drum: turns as the cable pays out or winds in")
    parts["winch_drum"] = drum
    H.socket("cable_drum", wc + Vector((0, 0, 0.28)), drum, coll)

    # ---- rudder and tiller (one part on the rudder stock)
    mb = H.MB()
    xs = xt - 0.32
    mb.cyl((xs, 0, 0.6), 0.05, 2.9, "steel_dark", n=10)
    blade = [(xs, -0.85), (xs - 0.95, -0.7), (xs - 0.95, 0.35), (xs - 0.3, 0.9), (xs, 0.9)]
    vs_p = [mb.v((x, 0.035, z)) for x, z in blade]
    vs_n = [mb.v((x, -0.035, z)) for x, z in blade]
    mb.face(vs_p, "wood_dark")
    mb.face(list(reversed(vs_n)), "wood_dark")
    for i in range(len(blade)):
        j = (i + 1) % len(blade)
        mb.face([vs_p[i], vs_n[i], vs_n[j], vs_p[j]], "wood_dark")
    th = 2.05
    mb.beam((xs, 0, th), (xs + 1.0, 0, th + 0.05), 0.07, 0.09, "wood_dark")
    mb.beam((xs + 1.0, 0, th + 0.05), (xs + 1.85, 0, th + 0.2), 0.055, 0.07, "wood_dark")
    rud = mb.build(f"{P}_rudder_tiller", coll, origin=(xs, 0, 0), bevel=(0.006, 1))
    H.moving(rud, "hinge", "Z", -35, 35, 25, "rudder and tiller on the rudder stock")
    parts["rudder_tiller"] = rud

    finish(coll, ho, [deco, fit, gear, slew, drum, rud])
    parts.update(paint=deco, fittings=fit, crew_gear=gear)
    info = {"cable_out_world": cable_out, "hull": hull}
    return coll, parts, info


# ============================================================================ BOAT-01
def gopal_skiff(coll=None):
    """Gopal's borrowed skiff: a patched plank skiff with Mohan's smug eyes, an outboard older
    than Neela, oars, a bench with the bag under it, and a floorboard she can lift."""
    ID, P = "BOAT-01", "B01"
    coll = coll or H.kit_collection(ID, "gopal_skiff")
    hull = H.Hull(4.6, n=6, stations=26, chine=True, flat=True, transom=True, rake_bow=0.35, rake_stern=0.12,
                  beam=[(0, 0.6), (0.45, 0.77), (0.8, 0.6), (1, 0.02)], sheer=[(0, 0.44), (0.5, 0.42), (1, 0.8)],
                  keel=[(0, -0.12), (0.55, -0.2), (0.85, -0.1), (1, 0.25)],
                  bottom=[(0, 0.46), (0.5, 0.5), (1, 0.0)],
                  deadrise=[(0, 4), (0.6, 6), (1, 30)], flare=[(0, 18), (0.6, 20), (1, 28)])
    ho = hull.build(f"{P}_hull", coll, "paint_teal_worn", solidify=0.03, bevel=(0.008, 1))
    parts = {"hull": ho}

    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, -0.09, -0.03, "paint_cream_worn", t0=0.0, t1=0.97)
    patches(mb, hull, [(-1.3, -0.7, 0.0, 0.22, 1, "salvage_patch"), (0.4, 0.9, -0.05, 0.2, -1, "salvage_patch_b"),
                       (-2.1, -1.8, 0.1, 0.3, -1, "salvage_patch")])
    eyes(hull, mb, 1.72, 0.52, 0.3, "smug")
    deco = mb.build(f"{P}_paint_and_eyes", coll, recalc=False, smooth=None)

    mb = H.MB()
    gunwales(mb, hull, "wood_dark", 0.05, 0.05, inset=0.0)
    stem_band(mb, hull, 0.018)
    keel_strip(mb, hull, 0.05, 0.07, 0.03, 0.75)
    xt = hull.x_at(0.0, 1.0)
    mb.box((xt + 0.03, 0, 0.44), (0.07, 1.16, 0.05), "wood_dark")                               # transom cap
    zr = 0.27
    thwart(mb, hull, 0.0, zr, 0.26)                                                              # rowing thwart
    thwart(mb, hull, -1.6, zr + 0.02, 0.34)                                                      # stern seat
    thwart(mb, hull, 1.45, zr + 0.06, 0.2)                                                       # bow seat
    floorboards(mb, hull, -2.1, 1.3, -0.12, skip=(-1.05, -0.4))
    fit = mb.build(f"{P}_fittings", coll, bevel=(0.004, 1))

    # the floorboard she can lift (hinged at its forward edge)
    mb = H.MB()
    hw = hull.inner_half_width(-0.7, -0.09) - 0.04
    mb.box((-0.725, 0, -0.12), (0.64, 2 * hw, 0.02), "wood_old")
    mb.box((-0.98, 0, -0.105), (0.08, 0.04, 0.012), "wood_dark")                                # finger hole
    fb = mb.build(f"{P}_floorboard_hatch", coll, origin=(-0.41, 0, -0.12), smooth=None)
    H.moving(fb, "hinge", "Y", 0, 80, 70, "the loose floorboard: lift its aft end to hide something underneath")
    parts["floorboard_hatch"] = fb

    # the bag under the rowing bench
    mb = H.MB()
    mb.frustum((-0.19, 0.12, -0.0), (0.19, 0.12, -0.0), 0.11, 0.11, "canvas_brown", 12, caps=False)
    for sx in (-0.19, 0.19):
        mb.ellipsoid((sx, 0.12, 0.0), (0.08, 0.22, 0.22), "canvas_brown", 12, 6)
    mb.torus((0.0, 0.12, 0.1), 0.09, 0.012, "rope", axis="X", n=10, m=4, arc=0.5)
    bag = mb.build(f"{P}_bag", coll, origin=(0.0, 0.12, -0.11), smooth=60)
    parts["bag"] = bag

    # oarlocks and oars
    yw = hull.half_beam_at(0.32, 0.4) or 0.74
    rowing = BP.row_pair(P, coll, ho, 0.32, yw, hull.sheer_at(0.32) + 0.03, 2.3)
    for o in rowing:
        parts[o.name.replace(P + "_", "")] = o

    # outboard: tilt bracket -> motor (steers) -> propeller (spins); pull-cord handle slides
    zc = 0.47
    mb = H.MB()
    mb.box((xt - 0.05, 0, zc - 0.05), (0.1, 0.16, 0.2), "steel_rust")
    for s in (1, -1):
        mb.cyl((xt + 0.02, s * 0.06, zc - 0.12), 0.012, 0.12, "steel_rust", axis="X", n=6)
    tilt = mb.build(f"{P}_outboard_tilt", coll, origin=(xt - 0.07, 0, zc), smooth=None)
    H.moving(tilt, "hinge", "Y", -75, 0, -70, "outboard tilts up on its clamp bracket (out of the water)")
    parts["outboard_tilt"] = tilt

    xa = xt - 0.17
    mb = H.MB()
    mb.cyl((xa, 0, zc), 0.04, 0.2, "steel_rust", n=10)                                        # swivel tube
    mb.box((xa - 0.07, 0, zc + 0.3), (0.42, 0.28, 0.24), "paint_green_worn")                # cowling
    mb.ellipsoid((xa - 0.07, 0, zc + 0.42), (0.42, 0.28, 0.16), "paint_green_worn", 14, 6)
    mb.box((xa - 0.07, 0, zc + 0.19), (0.44, 0.3, 0.03), "steel_rust")                     # cowl seam
    mb.box((xa - 0.06, 0, zc + 0.12), (0.34, 0.24, 0.12), "steel_rust")
    mb.box((xa - 0.04, 0, zc - 0.25), (0.09, 0.1, 0.55), "paint_green_worn")                 # leg
    mb.box((xa - 0.06, 0, zc - 0.5), (0.3, 0.2, 0.012), "steel_rust")                        # cavitation plate
    mb.lathe([(0, 0), (0.045, 0.03), (0.05, 0.2), (0.03, 0.28), (0, 0.3)], "paint_green_worn", 10,
             Matrix.Translation(Vector((xa + 0.12, 0, zc - 0.6))) @ H.axis_matrix((-1, 0, 0)))  # gearcase
    mb.box((xa - 0.06, 0, zc - 0.72), (0.12, 0.015, 0.14), "steel_rust")                      # skeg
    mb.beam((xa + 0.1, 0, zc + 0.14), (xa + 0.7, 0, zc + 0.2), 0.035, 0.035, "steel_rust")   # tiller arm
    mb.cyl((xa + 0.72, 0, zc + 0.2), 0.025, 0.14, "rubber_black", axis="X", n=8)
    motor = mb.build(f"{P}_outboard", coll, origin=(xa, 0, zc), smooth=50, bevel=(0.03, 2))
    H.parent_keep(motor, tilt)
    H.moving(motor, "hinge", "Z", -35, 35, 0, "outboard steers by its tiller arm")
    parts["outboard"] = motor

    mb = H.MB()
    pc = Vector((xa - 0.2, 0, zc - 0.6))
    mb.cyl(pc, 0.025, 0.08, "steel_rust", axis="X", n=8)
    for k in range(3):
        a = 2 * math.pi * k / 3
        mb.box(pc + Vector((0, 0.07 * math.cos(a), 0.07 * math.sin(a))), (0.02, 0.05, 0.1), "brass",
               rot=(math.degrees(a) + 25, 0, 0))
    prop = mb.build(f"{P}_outboard_prop", coll, origin=pc, smooth=None)
    H.parent_keep(prop, motor)
    H.moving(prop, "spin", "X", -3600, 3600, 0, "propeller (on the rare occasion the engine runs)")
    parts["outboard_prop"] = prop

    mb = H.MB()
    hp = Vector((xa + 0.16, 0.08, zc + 0.32))
    mb.cyl(hp, 0.014, 0.1, "rubber_black", axis="Y", n=8)
    mb.cyl(hp + Vector((-0.01, 0, 0)), 0.006, 0.02, "rope", axis="X", n=6)
    pull = mb.build(f"{P}_outboard_pull_handle", coll, origin=hp, smooth=None)
    H.parent_keep(pull, motor)
    H.moving(pull, "slide", "X", 0, 0.6, 0.45, "pull-cord handle: pulled forward up to 60 cm (SYS-21)")
    parts["outboard_pull_handle"] = pull

    finish(coll, ho, [deco, fit, fb, bag, tilt])
    parts.update(paint=deco, fittings=fit)
    return coll, parts, {"hull": hull}


# ============================================================================ BOAT-03
def revati_boat(coll=None):
    """Revati's boat: a broad old working boat with a mast, nets heaped everywhere, a net
    locker at the stern, a roof to watch the race from, a cracked mast step, and the Salt
    Strike memorial rope hanging from the mast."""
    ID, P = "BOAT-03", "B03"
    coll = coll or H.kit_collection(ID, "revati_boat")
    hull = H.Hull(8.4, n=8, stations=30, transom=True, rake_bow=0.7, rake_stern=0.2,
                  beam=[(0, 0.85), (0.3, 1.32), (0.55, 1.4), (0.85, 1.0), (1, 0.02)],
                  sheer=[(0, 0.95), (0.5, 0.78), (1, 1.4)],
                  keel=[(0, -0.35), (0.3, -0.55), (0.8, -0.5), (0.95, -0.15), (1, 0.4)],
                  deadrise=[(0, 12), (0.5, 16), (1, 38)], flare=[(0, 10), (0.5, 12), (1, 26)],
                  full=[(0, 0.65), (0.5, 0.75), (1, 0.35)])
    ho = hull.build(f"{P}_hull", coll, "paint_blue_worn", solidify=0.04, bevel=(0.01, 1))
    parts = {"hull": ho}

    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, -0.2, -0.04, "paint_red_worn", t0=0.0, t1=0.985)
        hull.band(mb, side, -0.32, -0.2, "paint_cream_worn", t0=0.0, t1=0.985)
    patches(mb, hull, [(-2.6, -1.7, 0.05, 0.4, 1, "salvage_patch_b"), (0.5, 1.2, 0.0, 0.35, -1, "salvage_patch")])
    eyes(hull, mb, 3.05, 0.95, 0.85, "classic", rim="eye_black")
    deco = mb.build(f"{P}_paint_and_eyes", coll, recalc=False, smooth=None)

    mb = H.MB()
    gunwales(mb, hull, "wood_dark", 0.07, 0.06)
    rub_strake(mb, hull, -0.2, "wood_dark", 0.05, 0.05)
    stem_band(mb, hull, 0.025)
    keel_strip(mb, hull, 0.08, 0.12, 0.03, 0.9)
    hull.deck_slab(mb, 0.84, 0.995, "wood_deck", dz=-0.03, inset=0.05, camber=0.04)            # foredeck
    hull.deck_slab(mb, 0.0, 0.13, "wood_deck", dz=-0.03, inset=0.05, camber=0.03)              # stern deck
    floorboards(mb, hull, -2.9, 2.5, -0.25)
    thwart(mb, hull, 0.2, 0.42, 0.28)                                                            # rowing thwart
    thwart(mb, hull, 1.75, 0.48, 0.3)                                                            # mast thwart
    mb.cyl((1.75, 0, 0.48), 0.1, 0.05, "wood_dark", n=12)                                        # mast partner
    # the roof you can watch the race from: four posts and a planked top, with a short ladder
    rx0, rx1, rz = -2.75, -0.55, 2.05
    hwr = min(hull.inner_half_width(rx0, 0.7), hull.inner_half_width(rx1, 0.7)) - 0.02
    for x in (rx0, rx1):
        for s in (1, -1):
            mb.box((x, s * hwr, (0.7 + rz) / 2), (0.08, 0.08, rz - 0.6), "wood_dark")
    for k in range(9):
        y = -hwr - 0.12 + k * (2 * hwr + 0.24) / 8
        mb.box(((rx0 + rx1) / 2, y, rz + 0.03), (rx1 - rx0 + 0.3, (2 * hwr + 0.24) / 8 - 0.025, 0.05), "wood_deck")
    for x in (rx0, rx1):
        mb.box((x, 0, rz - 0.03), (0.1, 2 * hwr + 0.3, 0.07), "wood_dark")
    for s in (1, -1):
        mb.box(((rx0 + rx1) / 2, s * (hwr + 0.1), rz - 0.03), (rx1 - rx0 + 0.25, 0.06, 0.07), "wood_dark")
    for s in (1, -1):                                                                             # ladder rails
        mb.beam((rx0 - 0.25, s * 0.22, -0.25), (rx0 - 0.02, s * 0.22, rz), 0.05, 0.04, "wood_dark")
    for k in range(5):
        f = (k + 1) / 6
        mb.cyl((rx0 - 0.25 + 0.23 * f, 0, -0.25 + (rz + 0.25) * f), 0.018, 0.44, "wood_dark", axis="Y", n=6)
    # the cracked mast step, on the keelson at the foot of the mast
    ms = Vector((1.75, 0, -0.36))
    mb.box(ms + Vector((0, 0, 0.06)), (0.5, 0.3, 0.12), "wood_dark")
    mb.box(ms + Vector((0.12, 0, 0.07)), (0.012, 0.31, 0.125), "eye_black", rot=(0, 0, 25))   # the crack
    fit = mb.build(f"{P}_fittings", coll, bevel=(0.006, 1))

    # nets heaped everywhere, baskets, bucket, the stove for frying bread
    mb = H.MB()
    BP.net_pile(mb, (0.95, 0.2, -0.24), (1.2, 1.4, 0.4), seed=3)
    BP.net_pile(mb, (-1.6, -0.35, -0.24), (1.1, 1.0, 0.35), seed=5)
    BP.net_pile(mb, (2.7, 0.0, 0.25), (0.9, 0.9, 0.3), seed=7, floats=3)
    BP.net_pile(mb, (3.45, 0.0, hull.sheer_at(3.45) - 0.03), (0.6, 0.55, 0.2), seed=9, floats=1)
    # a net draped over the starboard gunwale
    xs = [-0.4 + 0.22 * i for i in range(8)]
    rows = [[Vector((x, -(hull.inner_half_width(x, 0.6) or 1.2) + 0.12, 0.66)) for x in xs]]
    for zz, off in ((0.84, 0.07), (0.62, 0.05), (0.42, 0.045), (0.22, 0.04)):
        row = []
        for i, x in enumerate(xs):
            z = zz - (0.06 * (i % 2) if zz < 0.8 else 0)
            p, _ = hull.project(x, hull.sheer_at(x) + 0.06 if zz > 0.8 else z, -1, off)
            row.append(p if p is not None else Vector((x, -1.4, z)))
        rows.append(row)
    mb.grid(rows, "net")
    BP.basket(mb, (-1.9, 0.5, -0.24))
    BP.basket(mb, (-2.3, 0.45, -0.24), 0.2, 0.26)
    BP.bucket(mb, (0.6, -0.55, -0.24))
    stove = Vector((-1.2, 0.55, -0.24))
    mb.lathe([(0, 0), (0.16, 0), (0.2, 0.12), (0.17, 0.26), (0.12, 0.28), (0.1, 0.27), (0, 0.27)],
             "paint_red_worn", 14, Matrix.Translation(stove))
    mb.cyl(stove + Vector((0, 0, 0.3)), 0.16, 0.03, "steel_dark", n=14)                     # frying pan
    BP.lantern(mb, (rx1 + 0.06, hwr, 1.6))
    gear = mb.build(f"{P}_nets_and_gear", coll, smooth=50)

    # net locker at the stern (Varun's sulking seat) with a hinged lid
    lz = hull.sheer_at(-3.4) - 0.03
    mb = H.MB()
    hwl = hull.inner_half_width(-3.05, lz) - 0.08
    mb.box((-3.4, 0, lz + 0.22), (0.7, 2 * hwl, 0.44), "wood_old")
    locker = mb.build(f"{P}_net_locker", coll, bevel=(0.01, 1))
    mb = H.MB()
    mb.box((-3.4, 0, lz + 0.47), (0.76, 2 * hwl + 0.06, 0.06), "wood_dark")
    lid = mb.build(f"{P}_net_locker_lid", coll, origin=(-3.78, 0, lz + 0.47), bevel=(0.01, 1))
    H.parent_keep(lid, locker)
    H.moving(lid, "hinge", "Y", -105, 0, -100, "net locker lid hinged at its aft edge")
    parts["net_locker_lid"] = lid

    # the mast (it burns in Chapter 3): pivot at the mast step, with its yard, furled sail,
    # pennant and the memorial rope as children
    mb = H.MB()
    mtop = 5.9
    mb.frustum(ms + Vector((0, 0, 0.1)), (ms.x, 0, mtop), 0.075, 0.05, "wood_old", 12)
    mb.box((ms.x, 0, mtop - 0.1), (0.12, 0.12, 0.2), "wood_dark")
    mb.cyl((ms.x - 0.07, 0, mtop - 0.2), 0.03, 0.04, "steel_dark", axis="X", n=8)          # halyard sheave
    mb.cyl((ms.x + 0.07, 0, 2.3), 0.015, 0.14, "wood_dark", axis="Y", n=6)                  # belaying pin
    mast = mb.build(f"{P}_mast", coll, origin=ms + Vector((0, 0, 0.12)), smooth=50)
    H.moving(mast, "hinge", "Y", 0, 85, 0, "the mast can fall aft from its step (it burns in Chapter 3)")
    parts["mast"] = mast

    mb = H.MB()
    ya, yb = Vector((ms.x + 1.9, 0, 1.75)), Vector((ms.x - 2.6, 0, 5.5))
    mb.frustum(ya, yb, 0.045, 0.03, "wood_old", 8)
    dd = (yb - ya).normalized()
    sail = [ya + dd * (0.3 + 3.9 * i / 10) + Vector((0, 0, -0.1)) for i in range(11)]
    rr = [0.07, 0.11, 0.14, 0.16, 0.17, 0.17, 0.16, 0.14, 0.12, 0.09, 0.06]
    for i in range(10):
        mb.frustum(sail[i], sail[i + 1], rr[i], rr[i + 1], "canvas_red", 10, caps=(i in (0, 9)))
    for i in (2, 5, 8):
        mb.torus(sail[i], rr[i] + 0.01, 0.01, "rope", axis=dd, n=10, m=4)
    flag = [Vector((ms.x, 0, mtop + 0.02)), Vector((ms.x - 0.6, 0.03, mtop - 0.08)), Vector((ms.x, 0, mtop - 0.3))]
    mb.poly(flag, "flag_a")
    mb.cyl((ms.x, 0, mtop + 0.1), 0.012, 0.25, "wood_dark", n=6)
    yard = mb.build(f"{P}_mast_yard_and_sail", coll, smooth=50)
    H.parent_keep(yard, mast)
    parts["yard"] = yard

    mb = H.MB()
    r0 = Vector((ms.x + 0.09, 0.0, 2.3))
    pts = [r0 + Vector((0.02 * math.sin(i), 0.03 * math.sin(i * 0.7), -0.11 * i)) for i in range(14)]
    mb.tube(pts, 0.012, "rope", n=6)
    for k in range(4):                                                                         # a knot per diver
        mb.ellipsoid(pts[3 + 3 * k], (0.05, 0.05, 0.06), "rope", 8, 4)
    rope = mb.build(f"{P}_memorial_rope", coll, origin=r0, smooth=60)
    H.parent_keep(rope, mast)
    rope["fh_note"] = "the Salt Strike memorial rope: one knot per diver who died; Kiran's is the third"
    parts["memorial_rope"] = rope
    for k in range(4):
        H.socket(f"knot_{k + 1}", pts[3 + 3 * k], rope, coll)

    yw = hull.half_beam_at(0.55, 0.75) or 1.35
    rowing = BP.row_pair(P, coll, ho, 0.55, yw, hull.sheer_at(0.55) + 0.03, 3.6)
    for o in rowing:
        parts[o.name.replace(P + "_", "")] = o

    finish(coll, ho, [deco, fit, gear, locker, mast])
    parts.update(paint=deco, fittings=fit, nets=gear, net_locker=locker)
    return coll, parts, {"hull": hull}


# ============================================================================ BOAT-18
def town_fishing_boat(coll=None):
    """A generic town fishing boat (6.2 m): open, with a short foredeck, a stub mast with a
    pennant, nets and crates, oars, and painted eyes. Repaint and reuse across the harbour."""
    ID, P = "BOAT-18", "B18a"
    coll = coll or H.kit_collection(ID + "a", "town_fishing_boat")
    hull = H.Hull(6.2, n=8, stations=26, transom=True, rake_bow=0.55, rake_stern=0.15,
                  beam=[(0, 0.75), (0.35, 1.05), (0.6, 1.05), (0.85, 0.8), (1, 0.02)],
                  sheer=[(0, 0.72), (0.5, 0.62), (1, 1.1)],
                  keel=[(0, -0.25), (0.35, -0.42), (0.8, -0.38), (0.95, -0.1), (1, 0.35)],
                  deadrise=[(0, 10), (0.5, 15), (1, 36)], flare=[(0, 10), (0.5, 14), (1, 26)])
    ho = hull.build(f"{P}_hull", coll, "paint_red_worn", solidify=0.035, bevel=(0.008, 1))
    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, -0.14, -0.03, "paint_cream_worn", t0=0.0, t1=0.98)
    patches(mb, hull, [(-1.6, -0.9, 0.0, 0.3, -1, "salvage_patch")])
    eyes(hull, mb, 2.3, 0.76, 0.42, "classic", rim="eye_black")
    deco = mb.build(f"{P}_paint_and_eyes", coll, recalc=False, smooth=None)
    mb = H.MB()
    gunwales(mb, hull, "wood_dark", 0.06, 0.05)
    stem_band(mb, hull, 0.02)
    keel_strip(mb, hull, 0.06, 0.1, 0.03, 0.9)
    hull.deck_slab(mb, 0.82, 0.995, "wood_deck", dz=-0.03, inset=0.05)
    floorboards(mb, hull, -2.4, 1.8, -0.22)
    thwart(mb, hull, 0.0, 0.34, 0.26)
    thwart(mb, hull, -2.2, 0.38, 0.4)
    thwart(mb, hull, 1.3, 0.4, 0.24)
    mb.frustum((1.3, 0, -0.2), (1.3, 0, 3.0), 0.06, 0.04, "wood_old", 10)
    mb.poly([(1.3, 0, 3.0), (0.8, 0.02, 2.9), (1.3, 0, 2.75)], "flag_c")
    BP.net_pile(mb, (0.7, 0.0, -0.21), (1.0, 1.1, 0.32), seed=11)
    BP.crate(mb, (-1.3, 0.25, -0.21), (0.55, 0.4, 0.3), rot=10)
    BP.crate(mb, (-1.35, -0.35, -0.21), (0.55, 0.4, 0.3), rot=-6)
    BP.lantern(mb, (2.6, 0.0, hull.sheer_at(2.6) - 0.02))
    fit = mb.build(f"{P}_fittings", coll, bevel=(0.004, 1))
    yw = hull.half_beam_at(0.35, 0.6) or 1.0
    rowing = BP.row_pair(P, coll, ho, 0.35, yw, hull.sheer_at(0.35) + 0.03, 2.9)
    finish(coll, ho, [deco, fit])
    parts = {"hull": ho, "paint": deco, "fittings": fit}
    for o in rowing:
        parts[o.name.replace(P + "_", "")] = o
    return coll, parts, {"hull": hull}


def town_rowboat(coll=None):
    """A generic small double-ended rowboat (3.9 m) with two thwarts and oars: the kids'
    boats, search boats with lamps, Jaya's brother's skiff."""
    ID, P = "BOAT-18", "B18b"
    coll = coll or H.kit_collection(ID + "b", "town_rowboat")
    hull = H.Hull(3.9, n=7, stations=24, transom=False, rake_bow=0.3, rake_stern=0.3,
                  beam=[(0, 0.02), (0.15, 0.48), (0.5, 0.7), (0.85, 0.48), (1, 0.02)],
                  sheer=[(0, 0.62), (0.5, 0.4), (1, 0.66)],
                  keel=[(0, 0.15), (0.12, -0.12), (0.5, -0.22), (0.88, -0.12), (1, 0.15)],
                  deadrise=[(0, 34), (0.5, 14), (1, 34)], flare=[(0, 20), (0.5, 14), (1, 20)],
                  full=[(0, 0.4), (0.5, 0.75), (1, 0.4)])
    ho = hull.build(f"{P}_hull", coll, "paint_green_worn", solidify=0.03, bevel=(0.008, 1))
    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, -0.08, -0.025, "paint_ochre_worn", t0=0.02, t1=0.98)
    eyes(hull, mb, 1.42, 0.5, 0.26, "classic", rim="eye_red")
    deco = mb.build(f"{P}_paint_and_eyes", coll, recalc=False, smooth=None)
    mb = H.MB()
    gunwales(mb, hull, "wood_dark", 0.045, 0.045)
    stem_band(mb, hull, 0.016)
    keel_strip(mb, hull, 0.045, 0.06, 0.02, 0.98)
    floorboards(mb, hull, -1.1, 1.0, -0.15)
    thwart(mb, hull, -0.05, 0.22, 0.24)
    thwart(mb, hull, -1.05, 0.28, 0.24)
    BP.lantern(mb, (1.3, 0.0, 0.3))
    fit = mb.build(f"{P}_fittings", coll, bevel=(0.004, 1))
    yw = hull.half_beam_at(0.28, 0.4) or 0.68
    rowing = BP.row_pair(P, coll, ho, 0.28, yw, hull.sheer_at(0.28) + 0.03, 2.2)
    finish(coll, ho, [deco, fit])
    parts = {"hull": ho, "paint": deco, "fittings": fit}
    for o in rowing:
        parts[o.name.replace(P + "_", "")] = o
    return coll, parts, {"hull": hull}

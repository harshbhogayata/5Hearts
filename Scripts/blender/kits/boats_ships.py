"""The two big ships at the Palm: the king's black ship (BOAT-08, about 55 m) and the white
Mahanagar ship (BOAT-09, about 75 m). Clean blockouts with their story parts as separate
objects. Both moor along the Palm's west side (jaladhi_constants.BLACK_SHIP, WHITE_SHIP); with
their bows north, their starboard sides face the Palm, so the gangway, the loading ramp, the
crane and the screen flank are all on the starboard (-Y) side.

The black ship is the best salvage, matched and refinished: black, bronze trim, painted eyes, and
no masts (decided 20 December 2026): a streamlined drowned-age hull with a low deckhouse, a
festival canopy and two short signal poles for the pennants.
The white ship is Mahanagar's: seamless white and gold, nothing patched, nothing repaired.
"""
import math

from mathutils import Matrix, Vector

import boats_hull as H
import boats_parts as BP


def planar_uv(o, x0, x1, z0, z1):
    """Give a flat-ish side panel a simple 0..1 UV so Unreal can put a media texture on it."""
    me = o.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co + o.location
            uv.data[li].uv = ((v.x - x0) / (x1 - x0), (v.z - z0) / (z1 - z0))


def shrouds(mb, top, foot_pts, r=0.03, mat="rope"):
    for f in foot_pts:
        mb.tube([Vector(top), Vector(f)], r, mat, n=4)


# ============================================================================ BOAT-08
def black_ship(coll=None):
    ID, P = "BOAT-08", "B08"
    coll = coll or H.kit_collection(ID, "black_ship")
    hull = H.Hull(50.0, n=10, stations=46, decked=True, bulwark=1.1, bulwark_t=0.25, camber=0.25,
                  rake_bow=4.0, rake_stern=1.2,
                  beam=[(0, 3.7), (0.15, 4.4), (0.5, 4.6), (0.8, 3.9), (1, 0.05)],
                  sheer=[(0, 5.6), (0.5, 4.2), (1, 6.6)],
                  keel=[(0, -2.2), (0.25, -3.0), (0.8, -3.0), (0.95, -1.6), (1, 1.0)],
                  deadrise=[(0, 10), (0.5, 12), (1, 40)], flare=[(0, 8), (0.5, 5), (1, 30)],
                  full=[(0, 0.6), (0.5, 0.85), (1, 0.3)])
    ho = hull.build(f"{P}_hull", coll, "paint_black", deck_mat="wood_deck", bevel=(0.05, 1))
    parts = {"hull": ho}
    dz = hull.deck_z

    # bronze trim and royal eyes
    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, -0.3, -0.12, "bronze", t0=0.0, t1=0.985, offset=0.02)
        hull.band(mb, side, 0.05, 0.12, "paint_black", ref="abs", t0=0.01, t1=0.95, offset=0.02)
    H.paint_eye(hull, mb, 20.0, 4.6, 2.4, 1, "classic", rim="bronze", iris="eye_black")
    H.paint_eye(hull, mb, 20.0, 4.6, 2.4, -1, "classic", rim="bronze", iris="eye_black")
    deco = mb.build(f"{P}_trim_and_eyes", coll, recalc=False, smooth=None)

    mb = H.MB()
    for side in (1, -1):
        pts = hull.rail_line(side, 50, 0.0, 1.0, dz=0.05, inset=0.12)
        mb.sweep(pts, [(-0.2, -0.05), (0.2, -0.05), (0.2, 0.05), (-0.2, 0.05)], "bronze")
        pts = []
        for p in hull.sheer_line(side, 50, 0.02, 0.97, dz=-1.2):
            q, _ = hull.project(p.x, p.z, side, 0.08)
            if q is not None:
                pts.append(q)
        mb.sweep(pts, [(-0.12, -0.14), (0.12, -0.14), (0.12, 0.14), (-0.12, 0.14)], "paint_black")
    mb.tube([p + Vector((0.08, 0, 0)) for p in hull.stem_line()], 0.09, "bronze", n=8)
    # king's cabin aft, with its roof deck
    cx0, cx1 = -24.0, -13.0
    cz = dz(-18.5)
    hw = (hull.half_beam_at(-18.5, cz + 0.5) or 4.4) - 0.9
    ch = 2.8
    mb.box(((cx0 + cx1) / 2, 0, cz + ch / 2), (cx1 - cx0, 2 * hw, ch), "paint_black")
    mb.box(((cx0 + cx1) / 2, 0, cz + ch + 0.1), (cx1 - cx0 + 0.5, 2 * hw + 0.5, 0.2), "wood_dark")
    mb.box(((cx0 + cx1) / 2, 0, cz + ch - 0.12), (cx1 - cx0 + 0.04, 2 * hw + 0.04, 0.16), "bronze")
    win = []
    for i in range(6):
        x = cx0 + 1.2 + i * 1.7
        for s in (1, -1):
            mb.box((x, s * (hw + 0.03), cz + 1.5), (0.8, 0.06, 1.05), "bronze")
            win.append(((x, s * (hw + 0.065), cz + 1.5), (0.62, 0.02, 0.85)))
    for y in (-2.0, 0.0, 2.0):
        mb.box((cx0 - 0.03, y, cz + 1.5), (0.06, 0.8, 1.05), "bronze")
        win.append(((cx0 - 0.065, y, cz + 1.5), (0.02, 0.62, 0.85)))
    mb.box((cx1 + 0.03, 1.4, cz + 1.1), (0.06, 1.1, 2.1), "wood_dark")                         # cabin door
    # roof rail and stern lanterns
    for side in (1, -1):
        for i in range(8):
            x = cx0 + 0.3 + i * (cx1 - cx0 - 0.6) / 7
            mb.cyl((x, side * (hw + 0.1), cz + ch + 0.6), 0.03, 0.8, "bronze", n=6)
        mb.tube([Vector((cx0 + 0.3, side * (hw + 0.1), cz + ch + 1.0)), Vector((cx1 - 0.3, side * (hw + 0.1), cz + ch + 1.0))],
                0.04, "bronze", n=6)
    xs_ = hull.x_at(0.02, 1.0) + 1.2
    for side in (1, -1):
        yy = (hull.half_beam_at(xs_, 6.0) or 3.5) - 0.4
        mb.cyl((xs_, side * yy, dz(xs_) + 1.6), 0.06, 3.2, "bronze", n=8)
        BP.lantern(mb, (xs_, side * yy, dz(xs_) + 3.2))
    # bell frame (the bell swings), hatches, capstan, carving spot
    bx = -11.2
    bz = dz(bx)
    for s in (1, -1):
        mb.box((bx, s * 0.7, bz + 1.25), (0.2, 0.2, 2.5), "wood_dark")
    mb.box((bx, 0, bz + 2.55), (0.3, 1.7, 0.2), "wood_dark")
    BP.hatch(mb, (-7.5, 0, dz(-7.5)), (2.6, 2.2))
    BP.hatch(mb, (4.0, 0, dz(4.0)), (2.6, 2.2))
    cpx = 15.5
    mb.lathe([(0, 0), (0.6, 0), (0.45, 0.2), (0.4, 0.9), (0.55, 1.0), (0, 1.0)], "bronze", 16,
             Matrix.Translation(Vector((cpx, 0, dz(cpx)))))
    for side in (1, -1):
        for x in (-20.0, -2.0, 12.0):
            yb = (hull.half_beam_at(x, dz(x) + 0.3) or 4.0) - 0.6
            BP.bollard(mb, (x, side * yb, dz(x, side * yb)), 0.16, 0.45)
    # anchors at the bow
    for side in (1, -1):
        p, nrm = hull.project(21.0, 3.6, side, 0.15)
        if p is not None:
            mb.box(p + Vector((0, 0, 0.6)), (0.15, 0.2, 1.6), "steel_dark")
            mb.torus(p + Vector((0, 0, -0.2)), 0.55, 0.09, "steel_dark", axis=(0, 1, 0), n=12, m=5, arc=0.5)
            mb.box(p + Vector((0, 0, 1.4)), (0.9, 0.15, 0.12), "steel_dark")
    # No masts (decided 20 December 2026): a streamlined drowned-age ship, matched and refinished.
    # Amidships, a low streamlined deckhouse (the helm) with a dark window band and bronze trim.
    hx_, hz_ = -4.0, dz(-4.0)
    mb.ellipsoid((hx_, 0, hz_ + 0.6), (11.0, 5.6, 5.0), "paint_black", 28, 12)                # sizes are diameters
    mb.ellipsoid((hx_ + 0.6, 0, hz_ + 1.9), (9.6, 5.7, 1.0), "steel_dark", 28, 6)              # window band
    mb.torus((hx_, 0, hz_ + 1.2), 2.72, 0.06, "bronze", n=32, m=5)
    # Forward of it, the festival canopy over the deck: four bronze posts and a red awning.
    fx_, fz_ = 10.0, dz(10.0)
    fy_ = (hull.half_beam_at(fx_, fz_ + 0.5) or 4.4) - 1.0
    for sx in (-2.6, 2.6):
        for sy in (-fy_, fy_):
            mb.cyl((fx_ + sx, sy, fz_ + 1.4), 0.07, 2.8, "bronze", n=8)
    mb.box((fx_, 0, fz_ + 2.85), (5.8, 2 * fy_ + 0.5, 0.1), "canvas_red")
    # Two short bronze signal poles carry the pennant lines and the stern lanterns' line.
    fore_top = Vector((fx_ + 3.5, 0, dz(fx_ + 3.5) + 8.0))
    main_top = Vector((-15.0, 0, dz(-15.0) + 9.0))
    for t in (fore_top, main_top):
        mb.frustum((t.x, 0, dz(t.x)), tuple(t), 0.12, 0.06, "bronze", 10)
    stem_top = hull.stem_line()[-1] + Vector((0, 0, 1.1))
    stern_top = Vector((hull.x_at(0, 1.0) + 0.5, 0, 5.6 + 1.1))
    for a, b in ((stem_top, fore_top), (fore_top, main_top), (main_top, stern_top)):
        mb.tube([a, b], 0.025, "steel_dark", n=4)
    fit = mb.build(f"{P}_superstructure", coll, bevel=(0.02, 1))

    # cabin windows: lit while the king lives, dark after (swap the material)
    mb = H.MB()
    for c, s in win:
        mb.box(c, s, "window_lit")
    wo = mb.build(f"{P}_cabin_windows", coll, smooth=None)
    wo["fh_note"] = "the king's lit cabin windows (aft); swap to a dark material after his death"
    parts["cabin_windows"] = wo

    # the dais on the bow, where the king stands for the festival and where his body lies
    mb = H.MB()
    dx_ = 19.0
    z0 = dz(dx_)
    mb.cyl((dx_, 0, z0 + 0.17), 2.3, 0.34, "wood_dark", n=28)
    mb.cyl((dx_, 0, z0 + 0.5), 1.7, 0.32, "wood_dark", n=28)
    mb.torus((dx_, 0, z0 + 0.34), 2.3, 0.04, "bronze", n=28, m=5)
    mb.torus((dx_, 0, z0 + 0.66), 1.7, 0.04, "bronze", n=28, m=5)
    dais = mb.build(f"{P}_bow_dais", coll, bevel=(0.02, 1))
    parts["bow_dais"] = dais
    H.socket("king_dais_top", (dx_, 0, z0 + 0.66), dais, coll)
    H.socket("king_body", (dx_ + 1.3, 0, z0 + 0.66), dais, coll, rot=(0, 0, 0))

    # bow rail: a polished rail over the bulwark round the bow (the king folds over it)
    mb = H.MB()
    for side in (1, -1):
        pts = hull.rail_line(side, 16, 0.8, 1.0, dz=0.65, inset=0.12)
        mb.tube(pts, 0.05, "bronze", n=8)
        for p in pts[::2]:
            mb.cyl(p - Vector((0, 0, 0.32)), 0.03, 0.64, "bronze", n=6)
    rail = mb.build(f"{P}_bow_rail", coll, smooth=50)
    parts["bow_rail"] = rail

    # the bell (tolls hourly for the dead king): swings on its yoke
    mb = H.MB()
    yoke = Vector((bx, 0, bz + 2.42))
    mb.box(yoke + Vector((0, 0, -0.05)), (0.2, 0.3, 0.12), "wood_dark")
    mb.lathe([(0, 0), (0.12, -0.02), (0.18, -0.18), (0.24, -0.45), (0.33, -0.6), (0.31, -0.64), (0.2, -0.56),
              (0.14, -0.3), (0, -0.25)], "bronze", 20, Matrix.Translation(yoke + Vector((0, 0, -0.1))))
    mb.ellipsoid(yoke + Vector((0, 0, -0.62)), (0.1, 0.1, 0.12), "bronze", 8, 4)               # clapper
    bell = mb.build(f"{P}_ship_bell", coll, origin=yoke, smooth=50)
    H.moving(bell, "hinge", "Y", -35, 35, 25, "the bell swings on its yoke to toll (hourly, for the dead king)")
    parts["ship_bell"] = bell

    # gangway to the Palm on the starboard side (rest: level, pointing out)
    gx = 1.0
    gz = dz(gx, 0) + 1.1
    gy = -((hull.half_beam_at(gx, gz - 0.1) or 4.6) + 0.05)
    mb = H.MB()
    L = 6.0
    mb.box((gx, gy - L / 2, 0.0 + gz), (1.1, L, 0.08), "wood_deck")
    for k in range(10):
        mb.box((gx, gy - 0.4 - k * 0.58, gz + 0.05), (1.1, 0.06, 0.03), "wood_dark")
    for s in (1, -1):
        mb.tube([Vector((gx + s * 0.55, gy - 0.1, gz + 0.9)), Vector((gx + s * 0.55, gy - L + 0.1, gz + 0.9))], 0.03,
                "bronze", n=6)
        for k in range(4):
            mb.cyl((gx + s * 0.55, gy - 0.1 - k * (L - 0.2) / 3, gz + 0.45), 0.025, 0.9, "bronze", n=6)
    gw = mb.build(f"{P}_gangway", coll, origin=(gx, gy, gz), bevel=(0.01, 1))
    H.moving(gw, "hinge", "X", -90, 45, 35,
             "gangway on the starboard bulwark: 0 level, +35 down onto the Palm, -90 stowed upright")
    parts["gangway"] = gw

    # festival pennants (Chapter 1-2 festival dressing)
    mb = H.MB()
    BP.pennant_line(mb, [stem_top + Vector((0, 0, 0.5)), fore_top, main_top, stern_top + Vector((0, 0, 0.5))],
                    0.7, 1.4)
    pen = mb.build(f"{P}_festival_pennants", coll, smooth=None, recalc=False)
    parts["festival_pennants"] = pen

    # Bhairav's carving spot amidships: a crate seat and a coil
    mb = H.MB()
    BP.crate(mb, (2.0, -2.6, dz(2.0, -2.6)), (0.7, 0.55, 0.5), rot=12)
    BP.coil(mb, (3.0, -2.9, dz(3.0, -2.9)), 0.4, 0.03, 4)
    carve = mb.build(f"{P}_carving_spot", coll, bevel=(0.01, 1))
    parts["carving_spot"] = carve

    for o in (deco, fit, wo, dais, rail, bell, gw, pen, carve):
        H.parent_keep(o, ho)
    return coll, parts, {"hull": hull}


# ============================================================================ BOAT-09
def white_ship(coll=None):
    ID, P = "BOAT-09", "B09"
    coll = coll or H.kit_collection(ID, "white_ship")
    hull = H.Hull(70.0, n=10, stations=50, decked=True, bulwark=0.45, bulwark_t=0.12, camber=0.15,
                  rake_bow=3.5, rake_stern=0.8,
                  beam=[(0, 5.6), (0.15, 6.4), (0.5, 6.5), (0.78, 6.0), (0.93, 3.6), (1, 0.05)],
                  sheer=[(0, 8.2), (0.5, 8.0), (1, 10.2)],
                  keel=[(0, -2.4), (0.2, -3.6), (0.85, -3.6), (0.97, -1.0), (1, 2.0)],
                  deadrise=[(0, 6), (0.5, 10), (0.9, 30), (1, 45)],
                  flare=[(0, 2), (0.5, 1.5), (0.8, 6), (1, 22)],
                  full=[(0, 0.9), (0.5, 0.95), (0.9, 0.5), (1, 0.3)])
    ho = hull.build(f"{P}_hull", coll, "mn_white", deck_mat="paint_white", bevel=(0.05, 1))
    parts = {"hull": ho}
    dz = hull.deck_z

    sx0, sx1, sz0, sz1 = -26.0, 16.0, 1.8, 7.4       # the screen flank (starboard)
    rx0, rx1, rz0 = 20.0, 24.0, 2.2                   # the loading ramp opening (starboard)
    mb = H.MB()
    for side in (1, -1):
        hull.band(mb, side, -0.55, -0.35, "mn_gold", t0=0.0, t1=0.99, offset=0.02)
        hull.band(mb, side, 0.0, 0.25, "mn_gold", ref="abs", t0=0.01, t1=0.96, offset=0.02)
    # gold frame round the screen and the ramp door
    for (x0, x1, z0, z1) in ((sx0 - 0.3, sx1 + 0.3, sz0 - 0.3, sz0 - 0.1), (sx0 - 0.3, sx1 + 0.3, sz1 + 0.1, sz1 + 0.3),
                             (sx0 - 0.3, sx0 - 0.1, sz0 - 0.1, sz1 + 0.1), (sx1 + 0.1, sx1 + 0.3, sz0 - 0.1, sz1 + 0.1),
                             (rx0 - 0.25, rx0 - 0.05, rz0, rz0 + 6.0), (rx1 + 0.05, rx1 + 0.25, rz0, rz0 + 6.0),
                             (rx0 - 0.25, rx1 + 0.25, rz0 - 0.2, rz0)):
        hull.patch(mb, x0, x1, z0, z1, -1, "mn_gold", offset=0.025, nx=max(2, int((x1 - x0) / 1.5)), nz=2)
    # the door opening the ramp closes (dark, so the lowered ramp shows a hold behind it)
    hull.patch(mb, rx0, rx1, rz0 + 0.05, rz0 + 5.9, -1, "mn_glass", offset=0.04, nx=8, nz=12)
    # anchor pockets
    for side in (1, -1):
        hull.decal(mb, H.circle_outline(28.5, 6.4, 0.7, 16), side, "mn_gold", 0.02)
        hull.decal(mb, H.circle_outline(28.5, 6.4, 0.55, 16), side, "mn_glass", 0.03)
    deco = mb.build(f"{P}_gold_trim", coll, recalc=False, smooth=None)

    # superstructure: three tiers, window bands, gold fascias, mast and radiator fins
    mb = H.MB()
    z0 = dz(-18.0)
    tiers = [(-31.0, -6.0, 5.0, 3.2), (-27.0, -10.0, 4.4, 3.0), (-21.0, -12.0, 5.6, 2.6)]
    z = z0
    for i, (x0, x1, hw, h) in enumerate(tiers):
        mb.box(((x0 + x1) / 2, 0, z + h / 2), (x1 - x0, 2 * hw, h), "mn_white")
        mb.box(((x0 + x1) / 2, 0, z + h - 0.08), (x1 - x0 + 0.06, 2 * hw + 0.06, 0.16), "mn_gold")
        gh = 0.9 if i < 2 else 1.3
        mb.box(((x0 + x1) / 2 + 0.2, 0, z + h * 0.55), (x1 - x0 - 1.0, 2 * hw + 0.04, gh), "mn_glass")
        if i == 2:
            mb.box((x1 + 0.02, 0, z + h * 0.55), (0.04, 2 * hw - 0.6, gh), "mn_glass")
        z += h
    mtop = z + 7.0
    mb.frustum((-16.5, 0, z), (-16.5, 0, mtop), 0.28, 0.12, "mn_gold", 12)
    mb.box((-16.5, 0, z + 4.5), (0.3, 3.4, 0.2), "mn_gold")
    mb.lathe([(0, 0), (0.7, 0.18), (0.75, 0.22), (0, 0.06)], "mn_white", 18,
             Matrix.Translation(Vector((-16.5, 0, mtop + 0.1))))
    zr = z0 + tiers[0][3]
    for row in (-3.0, 3.0):
        for k in range(7):
            x = -30.6 + k * 0.5
            mb.box((x, row, zr + 1.4), (0.08, 2.4, 2.8), "mn_white")
            mb.box((x, row, zr + 2.82), (0.1, 2.4, 0.06), "mn_gold")
    fit = mb.build(f"{P}_superstructure", coll, bevel=(0.04, 2))

    # cargo deck forward: crates stamped 'Spire works' (PROP-17 stand-ins)
    mb = H.MB()
    for cx, cy in ((2.0, 2.2), (6.5, 2.4), (13.0, 2.0), (2.5, -1.0)):
        zc = dz(cx, cy)
        for i in range(2):
            for j in range(2):
                for k in range(2 if (i + j) % 2 == 0 else 1):
                    c = Vector((cx + i * 1.75, cy + j * 1.3, zc + k * 1.0))
                    mb.box(c + Vector((0, 0, 0.5)), (1.6, 1.2, 0.98), "mn_white")
                    mb.box(c + Vector((0, 0, 0.5)), (1.62, 1.22, 0.1), "mn_gold")
    crates = mb.build(f"{P}_cargo_crates", coll, bevel=(0.02, 1))
    parts["cargo_crates"] = crates

    # deck rail along both sides (the humming man stands at it)
    mb = H.MB()
    for side in (1, -1):
        pts = hull.rail_line(side, 60, 0.01, 0.985, dz=0.0, inset=0.06)
        top = [p + Vector((0, 0, 0.7)) for p in pts]
        mid = [p + Vector((0, 0, 0.35)) for p in pts]
        mb.tube(top, 0.04, "mn_gold", n=6)
        mb.tube(mid, 0.025, "mn_white", n=6)
        for p in pts[::2]:
            mb.cyl(p + Vector((0, 0, 0.35)), 0.025, 0.7, "mn_white", n=6)
    rail = mb.build(f"{P}_deck_rail", coll, smooth=50)
    parts["deck_rail"] = rail
    H.socket("rail_humming_man", (-4.0, -(hull.half_beam_at(-4.0, 8.5) or 6.4) + 0.5, dz(-4.0, -5.5)), rail, coll)

    # night glow strips
    mb = H.MB()
    z = z0
    for x0, x1, hw, h in tiers:
        for s in (1, -1):
            mb.box(((x0 + x1) / 2, s * (hw + 0.02), z + 0.12), (x1 - x0 - 0.4, 0.04, 0.06), "mn_glow")
        z += h
    for side in (1, -1):
        hull.band(mb, side, -0.65, -0.6, "mn_glow", t0=0.02, t1=0.98, offset=0.03)
    glow = mb.build(f"{P}_night_glow", coll, recalc=False, smooth=None)
    glow["fh_note"] = "emissive strips for the ship's glow at night; hide by day"
    parts["night_glow"] = glow

    # the flank that lights up as a screen (starboard): its own flat-ish panel with 0..1 UVs
    mb = H.MB()
    hull.patch(mb, sx0, sx1, sz0, sz1, -1, "mn_screen", offset=0.03, nx=42, nz=6)
    scr = mb.build(f"{P}_flank_screen", coll, recalc=False, smooth=None)
    planar_uv(scr, sx0, sx1, sz0, sz1)          # u runs left to right as seen from the starboard side
    scr["fh_note"] = "starboard flank screen, 42 x 5.6 m; media texture for the broadcast (FX-50)"
    parts["flank_screen"] = scr

    # crane (slews and luffs) on the starboard side of the cargo deck
    xc, yc = 9.5, -4.2
    zc = dz(xc, yc)
    mb = H.MB()
    mb.cyl((xc, yc, zc + 1.0), 0.55, 2.0, "mn_white", n=20)
    mb.torus((xc, yc, zc + 2.0), 0.55, 0.05, "mn_gold", n=20, m=5)
    fixed_ped = mb.build(f"{P}_crane_pedestal", coll, bevel=(0.02, 1))
    zt = zc + 2.05
    mb = H.MB()
    mb.cyl((xc, yc, zt + 0.15), 0.7, 0.3, "mn_white", n=20)
    mb.box((xc - 0.6, yc + 0.5, zt + 1.1), (1.6, 1.2, 1.6), "mn_white")                       # cab
    mb.box((xc + 0.22, yc + 0.5, zt + 1.3), (0.04, 1.0, 0.7), "mn_glass")
    heel = Vector((xc, yc - 0.3, zt + 0.9))
    for s in (1, -1):
        mb.box(heel + Vector((s * 0.35, 0.2, -0.3)), (0.1, 0.8, 1.0), "mn_gold")
    slew = mb.build(f"{P}_crane_slew", coll, origin=(xc, yc, zt), bevel=(0.02, 1))
    H.moving(slew, "hinge", "Z", -180, 180, 60, "crane slews: 0 = boom out over the starboard side (to the Palm)")
    parts["crane_slew"] = slew
    luff = math.radians(35)
    Lb = 12.0
    d = Vector((0, -math.cos(luff), math.sin(luff)))
    tip = heel + d * Lb
    mb = H.MB()
    mb.cyl(heel, 0.18, 0.6, "mn_gold", axis="X", n=12)
    mb.beam(heel, heel + d * (Lb * 0.6), 0.5, 0.6, "mn_white", up=(1, 0, 0))
    mb.beam(heel + d * (Lb * 0.6), tip, 0.4, 0.45, "mn_white", up=(1, 0, 0))
    mb.box(tip + Vector((0, 0, -0.1)), (0.5, 0.6, 0.5), "mn_gold")
    boom = mb.build(f"{P}_crane_boom", coll, origin=heel, bevel=(0.02, 1))
    H.parent_keep(boom, slew)
    H.moving(boom, "hinge", "X", -40, 30, -20, "boom luffs: 0 = 35 deg up, -40 raises to 75 deg, +30 lowers to 5 deg")
    parts["crane_boom"] = boom
    H.socket("crane_hook", tip + Vector((0, 0, -0.4)), boom, coll)
    hook_top = tip + Vector((0, 0, -0.4))

    # loading ramp in the starboard flank: stowed upright, closing its door; lowers outward
    hw_r = hull.half_beam_at((rx0 + rx1) / 2, rz0 + 0.2) or 6.0
    mb = H.MB()
    rL = 6.0
    yr = -hw_r - 0.15
    mb.box(((rx0 + rx1) / 2, yr, rz0 + rL / 2), (rx1 - rx0, 0.25, rL), "mn_white")
    for k in range(12):
        mb.box(((rx0 + rx1) / 2, yr + 0.14, rz0 + 0.3 + k * 0.48), (rx1 - rx0 - 0.4, 0.05, 0.08), "mn_gold")
    for s in (0, 1):
        mb.box((rx0 + 0.1 + s * (rx1 - rx0 - 0.2), yr + 0.1, rz0 + rL / 2), (0.15, 0.1, rL), "mn_gold")
    # lean the stowed ramp out with the flank's flare so it lies flush
    hw_top = hull.half_beam_at((rx0 + rx1) / 2, rz0 + rL - 0.2) or hw_r
    lean = math.atan2(hw_top - hw_r, rL)
    import bmesh
    bmesh.ops.rotate(mb.bm, verts=mb.bm.verts, cent=Vector(((rx0 + rx1) / 2, yr, rz0)),
                     matrix=Matrix.Rotation(lean, 3, "X"))
    ramp = mb.build(f"{P}_loading_ramp", coll, origin=((rx0 + rx1) / 2, yr, rz0), bevel=(0.02, 1))
    H.moving(ramp, "hinge", "X", 0, 100, 95, "loading ramp: 0 stowed upright in the flank, +90 level, +95 resting on a quay")
    parts["loading_ramp"] = ramp

    for o in (deco, fit, crates, rail, glow, scr, fixed_ped, slew, ramp):
        H.parent_keep(o, ho)
    return coll, parts, {"hull": hull, "crane_hook": hook_top}

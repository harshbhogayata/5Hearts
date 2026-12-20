"""BOAT-05, the cargo carrier: Dhruv's heavy yellow cage on the winch cable.

What it has to do in the story (Chapter 1, scenes 13, 16, 17, 20; Chapter 2, scene 14):
- haul salvage up from the Gate: the copper spool is heaved into its cage;
- be found in the dark: yellow paint and a slow yellow beacon;
- ride heavy: new ballast plates bolted underneath;
- be a diver's refuge: a sealed dry box at the top with a hinged padded lid, outside clamps,
  the emergency hood clipped inside the lid, a flood valve, an inside release lever that
  throws the clamps (so nobody can be shut in) and an outside test ring that does the same;
- carry a 12-year-old (about 1.45 m) in the dry box, sitting, with the hood on.

Origin: the middle of the base, on the floor. The cable socket is at the top of the lift eye.
Front is -Y (the side with the test ring and the step); the lid hinges at the back (+Y).
"""
import math

from mathutils import Vector

import boats_hull as H

ID = "BOAT-05"
P = "B05"

# key sizes (metres)
CAGE_X, CAGE_Y = 1.80, 1.30          # cage footprint
POST = 0.10
TOP_Z = 1.00                         # top of the cage frame, where the dry box sits
BOX_X, BOX_Y = 1.42, 1.02            # dry box outside
WALL = 0.06
PAD = 0.04
BOX_BOTTOM = TOP_Z
RIM_Z = 2.08                         # top of the dry box walls
SEAL_T = 0.02
LID_T = 0.08
FLANGE = 0.04
HINGE_Y = BOX_Y / 2 + FLANGE + 0.025  # lid hinge axis, just behind the back flange
HINGE_Z = RIM_Z + SEAL_T + LID_T / 2
BEAM_Z = 3.25                        # top beam of the lift frame


def interior():
    """The padded space inside the dry box: (x, y, z) clear sizes with the lid shut."""
    ix = BOX_X - 2 * WALL - 2 * PAD
    iy = BOX_Y - 2 * WALL - 2 * PAD
    floor = BOX_BOTTOM + WALL + PAD
    lid_pad_bottom = RIM_Z + SEAL_T - 0.055
    return ix, iy, lid_pad_bottom - floor, floor


def build(coll=None):
    coll = coll or H.kit_collection(ID, "cargo_carrier")
    parts = {}
    Y, K, R, Pd = "paint_yellow", "hazard_black", "rubber_black", "padding"

    # ------------------------------------------------------------------ cage (root)
    mb = H.MB()
    hx, hy = CAGE_X / 2 - POST / 2, CAGE_Y / 2 - POST / 2          # post centres
    # skid runners and cross members
    for y in (0.55, -0.55):
        mb.box((0, y, 0.11), (CAGE_X + 0.06, 0.12, 0.12), Y)
        for sx in (1, -1):   # turned-up runner ends so it slides over rubble
            mb.box((sx * (CAGE_X / 2 + 0.07), y, 0.16), (0.12, 0.12, 0.08), Y, rot=(0, sx * 35, 0))
    for x in (-0.80, 0.0, 0.80):
        mb.box((x, 0, 0.13), (0.10, 1.10, 0.08), Y)
    # floor grating
    for i in range(13):
        y = -0.6 + i * 0.1
        mb.box((0, y, 0.185), (CAGE_X - 0.1, 0.014, 0.03), "steel_dark")
    for x in (-0.6, -0.3, 0.3, 0.6):
        mb.box((x, 0, 0.185), (0.014, CAGE_Y - 0.1, 0.03), "steel_dark")
    # corner posts
    for sx in (1, -1):
        for sy in (1, -1):
            mb.box((sx * hx, sy * hy, (0.17 + TOP_Z) / 2), (POST, POST, TOP_Z - 0.17), Y)
    # bottom, mid and top frames
    for z, s in ((0.21, 0.08), (TOP_Z - 0.04, 0.08)):
        for sy in (1, -1):
            mb.box((0, sy * hy, z), (CAGE_X, POST, s), Y)
        for sx in (1, -1):
            mb.box((sx * hx, 0, z), (POST, CAGE_Y, s), Y)
    for sy in (1, -1):
        mb.box((0, sy * hy, 0.55), (CAGE_X - POST, 0.06, 0.06), Y)        # mid rails (front one is the step)
    mb.box((hx, 0, 0.55), (0.06, CAGE_Y - POST, 0.06), Y)
    for x in (-0.5, 0.5):                                                 # bearers under the dry box
        mb.box((x, 0, TOP_Z - 0.04), (0.08, CAGE_Y - POST, 0.08), Y)
    # vertical bars
    for i in range(9):
        x = -0.70 + i * 0.175
        for sy in (1, -1):
            mb.cyl((x, sy * hy, 0.58), 0.018, TOP_Z - 0.08 - 0.25, Y, n=8)
    for i in range(7):
        y = -0.45 + i * 0.15
        mb.cyl((hx, y, 0.58), 0.018, TOP_Z - 0.08 - 0.25, Y, n=8)
    # corner gussets
    for sx in (1, -1):
        for sy in (1, -1):
            mb.box((sx * (hx - 0.09), sy * hy, TOP_Z - 0.13), (0.14, 0.02, 0.14), Y, rot=(0, 45, 0))
    # step tread on the front mid rail, with black hazard bands on the front top rail
    mb.box((0, -hy - 0.05, 0.575), (0.56, 0.14, 0.025), "steel_dark")
    mb.stripes((-CAGE_X / 2, -hy - POST / 2, TOP_Z - 0.08), (1, 0, 0), (0, 0, 1), CAGE_X, 0.08, 12, K)
    # gate hinge knuckles on the gate-end post (the gate itself is a moving part)
    gate_axis = Vector((-CAGE_X / 2 - 0.028, hy + 0.03, 0.0))
    for z in (0.36, 0.80):
        mb.cyl(gate_axis + Vector((0, 0, z)), 0.03, 0.08, "steel_dark", n=10)
        mb.box(gate_axis + Vector((0.03, -0.01, z)), (0.06, 0.04, 0.06), Y)
    # lift frame: an A-frame at each end, joined by a top beam
    for sx in (1, -1):
        apex = Vector((sx * hx, 0, BEAM_Z))
        for sy in (1, -1):
            mb.beam((sx * hx, sy * hy, TOP_Z), apex, 0.08, 0.08, Y, up=(1, 0, 0))
        mb.beam((sx * hx, -0.19, 2.55), (sx * hx, 0.19, 2.55), 0.06, 0.06, Y)   # cross brace, above the clamp swing
        mb.box(apex + Vector((0, 0, 0.02)), (0.12, 0.2, 0.12), Y)              # apex plate
    mb.box((0, 0, BEAM_Z + 0.02), (CAGE_X - POST + 0.1, 0.10, 0.10), Y)
    # padeye on the beam
    mb.box((0, 0, BEAM_Z + 0.13), (0.03, 0.16, 0.13), "steel_dark")
    # beacon base and guard (the lamp itself is its own part)
    bx = hx
    mb.cyl((bx, 0, BEAM_Z + 0.11), 0.07, 0.06, "steel_dark", n=12)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        mb.cyl((bx + 0.075 * math.cos(a), 0.075 * math.sin(a), BEAM_Z + 0.22), 0.007, 0.18, "steel_dark", n=6)
    mb.torus((bx, 0, BEAM_Z + 0.31), 0.075, 0.008, "steel_dark", n=16, m=5)
    cage = mb.build(f"{P}_cage", coll, origin=(0, 0, 0), bevel=(0.008, 1))
    parts["cage"] = cage

    # ------------------------------------------------------------------ ballast plates (new)
    mb = H.MB()
    for x in (-0.6, 0.0, 0.6):
        mb.box((x, 0, 0.025), (0.52, 1.24, 0.05), "steel_new")
        for dx in (-0.18, 0.18):
            for y in (0.42, 0.68, -0.42, -0.68):
                mb.cyl((x + dx, y, 0.06), 0.022, 0.022, "steel_new", n=6)
    o = mb.build(f"{P}_ballast_plates", coll, origin=(0, 0, 0.05), bevel=(0.006, 1))
    H.parent_keep(o, cage)
    parts["ballast"] = o

    # ------------------------------------------------------------------ cage gate (swings out)
    mb = H.MB()
    gx = gate_axis.x
    y0, y1 = gate_axis.y - 0.02, -hy - 0.03
    z0, z1 = 0.26, TOP_Z - 0.10
    mb.box((gx, (y0 + y1) / 2, z0), (0.045, abs(y1 - y0), 0.045), Y)
    mb.box((gx, (y0 + y1) / 2, z1), (0.045, abs(y1 - y0), 0.045), Y)
    mb.box((gx, (y0 + y1) / 2, (z0 + z1) / 2), (0.04, abs(y1 - y0), 0.04), Y)
    for y in (y0, y1):
        mb.box((gx, y, (z0 + z1) / 2), (0.045, 0.045, z1 - z0 + 0.045), Y)
    for i in range(1, 7):
        y = y0 + (y1 - y0) * i / 7
        mb.cyl((gx, y, (z0 + z1) / 2), 0.015, z1 - z0, Y, n=8)
    for z in (0.36 + 0.07, 0.80 - 0.07):
        mb.cyl((gx, gate_axis.y, z), 0.028, 0.06, "steel_dark", n=10)
    mb.box((gx - 0.04, y1 + 0.02, (z0 + z1) / 2 + 0.1), (0.05, 0.04, 0.16), "steel_dark")   # latch handle
    o = mb.build(f"{P}_cage_gate", coll, origin=(gate_axis.x, gate_axis.y, z0), bevel=(0.005, 1))
    H.parent_keep(o, cage)
    H.moving(o, "hinge", "Z", -115, 0, -105, "the salvage gate at the cage end; swings outward to load the spool")
    parts["gate"] = o

    # ------------------------------------------------------------------ beacon lamp
    mb = H.MB()
    mb.lathe([(0.055, 0), (0.055, 0.06), (0.04, 0.1), (0.0, 0.115)], "light_amber", 14,
             H.Matrix.Translation(Vector((bx, 0, BEAM_Z + 0.14))))
    o = mb.build(f"{P}_beacon_lamp", coll, origin=(bx, 0, BEAM_Z + 0.2), smooth=60)
    H.parent_keep(o, cage)
    o["fh_note"] = "slow yellow beacon: attach a point light here and pulse it (FX-08)"
    parts["beacon"] = o
    H.socket("beacon_light", (bx, 0, BEAM_Z + 0.2), o, coll)

    # ------------------------------------------------------------------ cable attach point
    mb = H.MB()
    eye_z = BEAM_Z + 0.17
    mb.torus((0, 0, eye_z), 0.035, 0.012, "steel_dark", axis="X", n=14, m=6)       # padeye hole ring
    bow = [Vector((0, 0.05 * math.cos(a), eye_z + 0.02 + 0.13 * math.sin(a) ** 0.8))
           for a in [math.pi * i / 12 for i in range(13)]]
    mb.tube(bow, 0.013, "steel_galv", n=6)                                            # shackle bow
    mb.cyl((0, 0, eye_z), 0.012, 0.13, "steel_galv", axis="Y", n=8)                 # shackle pin
    mb.cyl((0, 0, eye_z + 0.21), 0.03, 0.10, "steel_galv", n=12)                    # swivel
    mb.torus((0, 0, eye_z + 0.33), 0.05, 0.014, "steel_galv", axis="Y", n=16, m=6)  # master eye
    top = eye_z + 0.33 + 0.064
    o = mb.build(f"{P}_cable_attach", coll, origin=(0, 0, top), smooth=60)
    H.parent_keep(o, cage)
    H.moving(o, "spin", "Z", -360, 360, 0, "swivel under the winch cable; the cage can turn freely")
    parts["cable_attach"] = o
    H.socket("cable", (0, 0, top), o, coll)

    # ------------------------------------------------------------------ dry box body
    mb = H.MB()
    bz = BOX_BOTTOM
    hxb, hyb = BOX_X / 2, BOX_Y / 2
    mb.box((0, 0, bz + WALL / 2), (BOX_X, BOX_Y, WALL), Y)
    wall_h = RIM_Z - (bz + WALL)
    wz = bz + WALL + wall_h / 2
    for sy in (1, -1):
        mb.box((0, sy * (hyb - WALL / 2), wz), (BOX_X, WALL, wall_h), Y)
    for sx in (1, -1):
        mb.box((sx * (hxb - WALL / 2), 0, wz), (WALL, BOX_Y - 2 * WALL, wall_h), Y)
    # rim flange
    fz = RIM_Z - 0.02
    for sy in (1, -1):
        mb.box((0, sy * (hyb + FLANGE / 2 - 0.01), fz), (BOX_X + 2 * FLANGE, FLANGE + 0.02, 0.04), Y)
    for sx in (1, -1):
        mb.box((sx * (hxb + FLANGE / 2 - 0.01), 0, fz), (FLANGE + 0.02, BOX_Y, 0.04), Y)
    # stiffening ribs on the outside walls
    for x in (-0.28, 0.28):
        mb.box((x, -hyb - 0.012, wz - 0.05), (0.04, 0.024, wall_h - 0.2), Y)
    for y in (-0.26, 0.26):
        for sx in (1, -1):
            mb.box((sx * (hxb + 0.012), y, wz - 0.05), (0.024, 0.04, wall_h - 0.2), Y)
    # padding inside: floor and walls
    ix, iy = BOX_X - 2 * WALL, BOX_Y - 2 * WALL
    mb.box((0, 0, bz + WALL + PAD / 2), (ix, iy, PAD), Pd)
    ph = RIM_Z - (bz + WALL + PAD) - 0.02
    pz = bz + WALL + PAD + ph / 2
    for sy in (1, -1):
        mb.box((0, sy * (iy / 2 - PAD / 2), pz), (ix, PAD, ph), Pd)
    for sx in (1, -1):
        mb.box((sx * (ix / 2 - PAD / 2), 0, pz), (PAD, iy - 2 * PAD, ph), Pd)
    # quilting seams on the padding (thin dark lines read as stitched panels)
    for x in (-0.3, 0.0, 0.3):
        for sy in (1, -1):
            mb.box((x, sy * (iy / 2 - PAD - 0.002), pz), (0.012, 0.004, ph - 0.04), R)
    # lid hinge knuckles on the body (the lid's own knuckles sit between them)
    for hx_ in (-0.45, 0.45):
        for dx in (-0.12, 0.12):
            mb.cyl((hx_ + dx, HINGE_Y, HINGE_Z), 0.025, 0.1, "steel_dark", axis="X", n=10)
            mb.box((hx_ + dx, hyb + 0.03, HINGE_Z - 0.06), (0.09, 0.06, 0.12), "steel_dark")
    # clamp brackets (cheek plates and pins); the clamp arms are moving parts
    clamp_pivots = {
        "clamp_front_left":  (Vector((-0.40, -hyb - FLANGE - 0.03, RIM_Z - 0.2)), 180),
        "clamp_front_right": (Vector((0.40, -hyb - FLANGE - 0.03, RIM_Z - 0.2)), 180),
        "clamp_end_valve":   (Vector((hxb + FLANGE + 0.03, 0, RIM_Z - 0.2)), -90),
        "clamp_end_gate":    (Vector((-hxb - FLANGE - 0.03, 0, RIM_Z - 0.2)), 90),
    }
    for name, (pv, rz) in clamp_pivots.items():
        out = Vector((0, 1, 0))
        out.rotate(H.euler_matrix((0, 0, rz)).to_3x3())
        along = Vector((-out.y, out.x, 0))
        for s in (1, -1):
            mb.box(pv + along * s * 0.04 - out * 0.03, (abs(along.x) * 0.012 + abs(out.x) * 0.09 + 0.001,
                                                       abs(along.y) * 0.012 + abs(out.y) * 0.09 + 0.001, 0.09),
                   "steel_dark")
    # release mechanism: the test-ring housing outside the front, and the lever bracket inside
    ring_base = Vector((0, -hyb, RIM_Z - 0.30))
    mb.cyl(ring_base + Vector((0, -0.02, 0)), 0.03, 0.04, "steel_dark", axis="Y", n=12)
    mb.box(ring_base + Vector((0, -0.003, -0.09)), (0.16, 0.006, 0.05), "safety_red")      # TEST placard
    lever_pv = Vector((0, -iy / 2 + PAD + 0.03, RIM_Z - 0.36))
    mb.box(lever_pv + Vector((0, -0.02, 0)), (0.1, 0.03, 0.1), "steel_dark")
    mb.box((0, -iy / 2 + PAD + 0.002, RIM_Z - 0.2), (0.2, 0.004, 0.08), "safety_red")         # PULL placard
    # flood valve body through the valve-end wall, with a strainer outside
    valve_c = Vector((hxb - WALL / 2, 0.22, bz + 0.30))
    mb.cyl(valve_c, 0.045, WALL + 0.06, "steel_dark", axis="X", n=12)
    mb.cyl(valve_c + Vector((WALL / 2 + 0.04, 0, 0)), 0.07, 0.02, "steel_dark", axis="X", n=16)
    mb.cyl(valve_c + Vector((-WALL / 2 - PAD - 0.01, 0, 0)), 0.06, 0.03, "steel_dark", axis="X", n=16)
    for k in range(-2, 3):
        mb.box(valve_c + Vector((WALL / 2 + 0.052, k * 0.022, 0)), (0.006, 0.008, 0.1), R)
    # grab handles on the ends
    for sx in (1, -1):
        for y in (-0.3, 0.3):
            x0 = sx * (hxb + 0.002)
            pts = [Vector((x0, y - 0.09, bz + 0.55)), Vector((x0 + sx * 0.06, y - 0.07, bz + 0.55)),
                   Vector((x0 + sx * 0.06, y + 0.07, bz + 0.55)), Vector((x0, y + 0.09, bz + 0.55))]
            mb.tube(pts, 0.014, "steel_dark", n=6)
    box = mb.build(f"{P}_drybox", coll, origin=(0, 0, bz), bevel=(0.01, 1))
    H.parent_keep(box, cage)
    parts["drybox"] = box

    # ------------------------------------------------------------------ seal gasket (fixed)
    mb = H.MB()
    rr = 0.06
    wx, wy = hxb - WALL / 2, hyb - WALL / 2
    path = []
    for cx, cy, a0 in ((wx - rr, wy - rr, 0), (-wx + rr, wy - rr, 90), (-wx + rr, -wy + rr, 180), (wx - rr, -wy + rr, 270)):
        for k in range(5):
            a = math.radians(a0 + 90 * k / 4)
            path.append(Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), RIM_Z + SEAL_T / 2)))
    mb.sweep(path, [(-0.018, -SEAL_T / 2), (0.018, -SEAL_T / 2), (0.014, SEAL_T / 2), (-0.014, SEAL_T / 2)],
             R, closed=True)
    o = mb.build(f"{P}_drybox_seal", coll, origin=(0, 0, RIM_Z), smooth=60)
    H.parent_keep(o, box)
    o["fh_note"] = "the seal Neela runs her thumb round in the carrier check (SYS-29)"
    parts["seal"] = o

    # ------------------------------------------------------------------ lid (hinged, padded)
    mb = H.MB()
    lz0 = RIM_Z + SEAL_T
    LX, LY = BOX_X + 2 * FLANGE, BOX_Y + 2 * FLANGE
    mb.box((0, 0, lz0 + LID_T / 2), (LX, LY, LID_T), Y)
    mb.box((0, 0, lz0 + LID_T + 0.015), (LX - 0.16, LY - 0.16, 0.03), Y)               # raised top panel
    for x in (-0.25, 0.25):
        mb.box((x, 0, lz0 + LID_T + 0.035), (0.05, LY - 0.2, 0.04), Y)                  # stiffeners
    mb.stripes((-LX / 2, -LY / 2, lz0), (1, 0, 0), (0, 0, 1), LX, LID_T, 10, K)          # hazard bands, front edge
    mb.box((0, 0, lz0 - 0.0275), (ix - 2 * PAD - 0.02, iy - 2 * PAD - 0.02, 0.055), Pd)                     # padding underneath
    for x in (-0.3, 0.3):
        mb.box((x, 0, lz0 - 0.056), (0.012, iy - 2 * PAD - 0.06, 0.004), R)                        # quilting seams
    # lid hinge leaves and knuckles
    for hx_ in (-0.45, 0.45):
        mb.box((hx_, LY / 2 - 0.1, lz0 + LID_T + 0.006), (0.12, 0.24, 0.012), "steel_dark")
        mb.cyl((hx_, HINGE_Y, HINGE_Z), 0.025, 0.12, "steel_dark", axis="X", n=10)
    # keepers where the clamp hooks bite
    for name, (pv, rz) in clamp_pivots.items():
        out = Vector((0, 1, 0))
        out.rotate(H.euler_matrix((0, 0, rz)).to_3x3())
        edge = Vector((pv.x, pv.y, 0)) - out * 0.06
        edge.z = lz0 + LID_T + 0.012
        mb.box(edge, (0.06 if abs(out.y) > 0.5 else 0.05, 0.05 if abs(out.y) > 0.5 else 0.06, 0.024), "steel_dark")
    # hood clips inside the lid (spring clips that grip the hood's collar)
    hood_c = Vector((0.36, -0.05, lz0 - 0.09))
    for dy in (-0.21, 0.21):
        mb.box(hood_c + Vector((0, dy, 0.045)), (0.05, 0.02, 0.07), "steel_galv")
        mb.box(hood_c + Vector((0, dy * 0.93, 0.012)), (0.05, 0.04, 0.012), "steel_galv")
    lid = mb.build(f"{P}_drybox_lid", coll, origin=(0, HINGE_Y, HINGE_Z), bevel=(0.01, 1))
    H.parent_keep(lid, box)
    H.moving(lid, "hinge", "X", -112, 0, -110,
             "padded lid on its back hinge; 0 shut, -110 wide open; -8 is the 'pops up' of the test")
    parts["lid"] = lid

    # ------------------------------------------------------------------ the emergency hood (PROP-37)
    hood = build_hood(coll)
    hood.location = hood_c
    hood.rotation_euler = (math.pi, 0, 0)        # clipped upside down: collar to the lid, dome hanging
    H.parent_keep(hood, lid)
    hood["fh_kind"] = "detach"
    hood["fh_note"] = ("emergency hood, clipped in the lid; unclip and attach to a head socket. "
                       "Origin at the collar centre, dome along local +Z.")
    parts["hood"] = hood

    # ------------------------------------------------------------------ clamps (each swings out)
    for name, (pv, rz) in clamp_pivots.items():
        mb = H.MB()
        arm_h = (lz0 + LID_T + 0.03) - pv.z
        mb.cyl((0, 0, 0), 0.03, 0.07, "steel_dark", axis="X", n=12)                       # pivot boss
        mb.beam((0, 0, 0), (0, 0, arm_h), 0.05, 0.028, Y, up=(0, 1, 0))
        mb.beam((0, 0.005, arm_h), (0, -0.10, arm_h + 0.012), 0.05, 0.03, Y, up=(0, 0, 1))  # hook over the lid
        mb.box((0, -0.095, arm_h - 0.008), (0.05, 0.02, 0.035), "steel_dark")             # hook lip
        mb.beam((0, 0.01, arm_h - 0.06), (0, 0.10, arm_h - 0.02), 0.06, 0.02, K, up=(0, 0, 1))  # pull tab
        o = mb.build(f"{P}_{name}", coll, origin=(0, 0, 0), bevel=(0.004, 1))
        o.location = pv
        o.rotation_euler = (0, 0, math.radians(rz))
        H.parent_keep(o, box)
        H.moving(o, "hinge", "X", -125, 0, -120,
                 "over-centre clamp; 0 locked over the lid, -120 thrown. The release lever and the test ring throw all four")
        parts[name] = o

    # ------------------------------------------------------------------ inside release lever
    mb = H.MB()
    mb.cyl((0, 0, 0), 0.022, 0.08, "steel_dark", axis="X", n=10)
    mb.beam((0, 0, 0), (0, 0.0, 0.2), 0.03, 0.02, "safety_red", up=(0, 1, 0))
    mb.cyl((0, 0, 0.21), 0.02, 0.16, "safety_red", axis="X", n=10)                        # T grip
    o = mb.build(f"{P}_release_lever", coll, origin=(0, 0, 0), smooth=50)
    o.location = lever_pv
    H.parent_keep(o, box)
    H.moving(o, "hinge", "X", -75, 0, 0, "inside release: pull toward you (-70) to throw all four clamps")
    parts["release_lever"] = o

    # ------------------------------------------------------------------ outside test ring
    mb = H.MB()
    mb.cyl((0, -0.03, 0), 0.008, 0.06, "steel_galv", axis="Y", n=8)
    mb.torus((0, -0.065, -0.035), 0.035, 0.007, "safety_red", axis="Y", n=16, m=6)
    o = mb.build(f"{P}_release_test_ring", coll, origin=(0, 0, 0), smooth=60)
    o.location = ring_base + Vector((0, -0.04, 0))
    H.parent_keep(o, box)
    H.moving(o, "slide", "Y", -0.06, 0, 0, "pull out 6 cm (-Y) to test the release: the clamps spring and the lid pops")
    parts["release_test_ring"] = o

    # ------------------------------------------------------------------ flood valve handle
    mb = H.MB()
    mb.cyl((0, 0, 0), 0.03, 0.04, "steel_dark", axis="X", n=12)
    mb.beam((-0.01, 0, 0), (-0.01, 0.13, 0), 0.025, 0.03, "safety_red")
    mb.cyl((-0.01, 0.14, 0), 0.02, 0.05, "safety_red", axis="X", n=10)
    o = mb.build(f"{P}_flood_valve_handle", coll, origin=(0, 0, 0), smooth=50)
    o.location = valve_c + Vector((-WALL / 2 - PAD - 0.045, 0, 0))
    H.parent_keep(o, box)
    H.moving(o, "hinge", "X", 0, 90, 90, "quarter-turn flood valve: 0 shut (handle across), 90 open")
    parts["flood_valve_handle"] = o

    # sockets for gameplay
    ix_, iy_, ih_, floor = interior()
    H.socket("drybox_occupant", (-0.45, 0, floor), box, coll)
    H.socket("cage_cargo", (0, 0, 0.2), cage, coll)
    H.bpy.context.view_layer.update()
    H.socket("hood_air_light", hood.matrix_world @ Vector((0.24, 0.0, 0.03)), hood, coll)
    return coll, parts


def build_hood(coll):
    """PROP-37: a clear dome with a sealed collar, a small air bottle and an air light
    (green, amber, red). Sized for an adult; far too big for Varun. Built as worn: collar
    at the origin, dome up (+Z), air light at the front (+X)."""
    mb = H.MB()
    prof = []
    for k in range(9):
        a = (math.pi / 2) * k / 8
        prof.append((0.185 * math.cos(a), 0.03 + 0.30 * math.sin(a)))
    prof[-1] = (0.0, prof[-1][1])
    mb.lathe([(0.17, 0.0)] + prof, "glass_clear", 20, close=False)
    mb.torus((0, 0, 0.02), 0.19, 0.03, "rubber_black", n=20, m=6)                 # collar
    mb.frustum((0, 0, -0.05), (0, 0, 0.0), 0.22, 0.2, "rubber_black", 20, caps=False)   # neck seal skirt
    mb.box((0.215, 0, 0.03), (0.04, 0.09, 0.04), "steel_dark")                    # air light housing
    for k, m in enumerate(("light_green", "light_amber_s", "light_red")):
        mb.cyl((0.236, -0.025 + k * 0.025, 0.03), 0.008, 0.01, m, axis="X", n=8)
    mb.cyl((-0.06, 0.24, 0.0), 0.035, 0.22, "steel_galv", axis="X", n=10)         # air bottle
    mb.tube([Vector((0.05, 0.24, 0.0)), Vector((0.09, 0.22, 0.01)), Vector((0.12, 0.19, 0.02))], 0.008,
            "rubber_black", n=5)
    return mb.build(f"{P}_hood", coll, origin=(0, 0, 0), smooth=60)


def pose(parts, state):
    """Pose the carrier. state: 'closed' (rest, as exported), 'open' (lid up, clamps thrown,
    gate open, valve turned), 'released' (test ring pulled: clamps sprung, lid popped up),
    'check' (lid open, valve a quarter turn, hood in its clip)."""
    for o in parts.values():
        if "fh_kind" in o and o["fh_kind"] != "detach":
            H.set_part(o, 0)
    clamps = [o for k, o in parts.items() if k.startswith("clamp_")]
    if state == "open":
        H.set_part(parts["lid"], -110)
        for c in clamps:
            H.set_part(c, -120)
        H.set_part(parts["gate"], -105)
        H.set_part(parts["flood_valve_handle"], 90)
    elif state == "released":
        H.set_part(parts["release_test_ring"], -0.06)
        H.set_part(parts["lid"], -8)
        for c in clamps:
            H.set_part(c, -120)
    elif state == "check":
        H.set_part(parts["lid"], -105)
        for c in clamps:
            H.set_part(c, -120)
        H.set_part(parts["flood_valve_handle"], 90)

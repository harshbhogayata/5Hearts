"""BOAT-14, the ferry woman's old raft: a planked deck on two salvaged float hulls, poled
across the harbour ("Fish for a ride?"). Chapter 2 needs three states:
- intact (Chapter 1, and Chapter 2 until the spire);
- broken (scene 16, platform first): torn loose, the cracked float going under, the deck in
  pieces that sink with the divers' gear; every piece is its own object for physics;
- patched (scene 17, raft first): tied at the steps, patched with somebody's door.
"""
import math

import bmesh
from mathutils import Matrix, Vector

import boats_hull as H
import boats_parts as BP

DECK_X, DECK_Y = 5.0, 3.2
DECK_Z = 0.43
FLOAT_Y = 1.15


def _float_hull():
    return H.Hull(5.4, n=7, stations=22, decked=True, bulwark=0.0, camber=0.02, transom=False,
                  rake_bow=0.35, rake_stern=0.35,
                  beam=[(0, 0.04), (0.15, 0.32), (0.5, 0.4), (0.85, 0.32), (1, 0.04)],
                  sheer=[(0, 0.34), (0.5, 0.27), (1, 0.34)],
                  keel=[(0, 0.05), (0.15, -0.28), (0.5, -0.36), (0.85, -0.28), (1, 0.05)],
                  deadrise=[(0, 35), (0.5, 22), (1, 35)], flare=0.0, full=0.85)


def _float(name, coll, y, mat="salvage_patch", patch_mat="salvage_patch_b", seed=1):
    hull = _float_hull()
    o = hull.build(name, coll, mat, bevel=(0.01, 1))
    o.data.transform(Matrix.Translation((0, y, 0)))
    mb = H.MB()
    r = H.rng(seed)
    for side in (1, -1):
        x0 = r.uniform(-2.0, 0.5)
        hull.patch(mb, x0, x0 + r.uniform(0.5, 1.0), -0.15, 0.15, side, patch_mat, offset=0.01, nx=5, nz=3)
        H.paint_eye(hull, mb, 2.2, 0.12, 0.22, side, "classic")
    deco = mb.build(name + "_paint", coll, recalc=False, smooth=None)
    deco.data.transform(Matrix.Translation((0, y, 0)))
    H.parent_keep(deco, o)
    return o, hull


def _planks(mb, skip=(), x0=-DECK_X / 2, x1=DECK_X / 2, only=None):
    """Deck planks run along the raft; returns the plank y positions."""
    n = 13
    w = DECK_Y / n
    ys = []
    for i in range(n):
        if i in skip or (only is not None and i not in only):
            continue
        y = -DECK_Y / 2 + w / 2 + i * w
        mb.box(((x0 + x1) / 2, y, DECK_Z), (x1 - x0, w - 0.025, 0.04), "wood_old")
        ys.append(y)
    return ys


def _frame(mb, xs=(-2.0, 0.0, 2.0)):
    for x in xs:
        mb.box((x, 0, DECK_Z - 0.06), (0.14, DECK_Y + 0.1, 0.08), "wood_dark")
    for s in (1, -1):
        mb.box((0, s * FLOAT_Y, DECK_Z - 0.11), (DECK_X - 0.4, 0.1, 0.06), "wood_dark")


def _rail_and_fittings(mb):
    for s in (1, -1):
        for k in range(5):
            x = -2.3 + k * 1.15
            mb.box((x, s * (DECK_Y / 2 - 0.05), DECK_Z + 0.25), (0.07, 0.07, 0.5), "wood_dark")
        mb.box((0, s * (DECK_Y / 2 - 0.05), DECK_Z + 0.5), (DECK_X - 0.5, 0.08, 0.05), "wood_dark")
    mb.box((-2.15, 0, DECK_Z + 0.22), (0.45, DECK_Y - 0.4, 0.4), "wood_old")                  # bench / box
    for x, y in ((2.35, 1.4), (2.35, -1.4), (-2.35, 1.4), (-2.35, -1.4)):
        BP.cleat(mb, (x, y, DECK_Z + 0.02), "Y")
    mb.cyl((2.2, -1.35, DECK_Z + 0.9), 0.04, 1.8, "wood_dark", n=8)                           # lantern post
    BP.lantern(mb, (2.2, -1.35, DECK_Z + 1.8))


def _pole(name, coll, p=(0.3, 1.2, DECK_Z + 0.55), rot=(0, 2, 0)):
    mb = H.MB()
    c = Vector(p)
    d = Vector((1, 0, 0))
    d.rotate(H.euler_matrix(rot).to_3x3())
    mb.frustum(c - d * 2.75, c + d * 2.75, 0.03, 0.025, "wood_old", 8)
    mb.cyl(c - d * 2.7, 0.035, 0.12, "steel_dark", axis=d, n=8)                               # iron shoe
    o = mb.build(name, coll, origin=c, smooth=50)
    o["fh_note"] = "the ferry woman's pole (5.5 m); origin at its middle for the poling animation"
    return o


def raft(variant="intact", coll=None):
    tag = {"intact": "", "patched": "_patched", "broken": "_broken"}[variant]
    P = {"intact": "B14", "patched": "B14p", "broken": "B14b"}[variant]
    coll = coll or H.kit_collection("BOAT-14", "ferry_raft" + tag)
    parts = {}

    if variant != "broken":
        mb = H.MB()
        skip = (5, 6, 7) if variant == "patched" else ()
        _planks(mb, skip=skip)
        if variant == "patched":
            # the gap is planked only at the ends; somebody's door is nailed over the middle
            w = DECK_Y / 13
            for i in skip:
                y = -DECK_Y / 2 + w / 2 + i * w
                mb.box((-1.9, y, DECK_Z), (1.2, w - 0.025, 0.04), "wood_old")
                mb.box((1.9, y, DECK_Z), (1.2, w - 0.025, 0.04), "wood_old")
        _frame(mb)
        _rail_and_fittings(mb)
        deck = mb.build(f"{P}_deck", coll, origin=(0, 0, 0), bevel=(0.006, 1))
        parts["deck"] = deck
        fp, _ = _float(f"{P}_float_port", coll, FLOAT_Y, seed=2)
        fs, _ = _float(f"{P}_float_stbd", coll, -FLOAT_Y, seed=3)
        H.parent_keep(fp, deck)
        H.parent_keep(fs, deck)
        parts.update(float_port=fp, float_stbd=fs)
        pole = _pole(f"{P}_pole", coll)
        H.parent_keep(pole, deck)
        parts["pole"] = pole
        if variant == "patched":
            mb = H.MB()
            c = Vector((0.0, -DECK_Y / 2 + DECK_Y / 13 * 6.5, DECK_Z + 0.045))
            mb.box(c, (2.1, 0.86, 0.045), "paint_blue_worn")
            for dx in (-0.5, 0.5):
                mb.box(c + Vector((dx, 0, 0.03)), (0.85, 0.6, 0.02), "paint_blue_worn")
            mb.cyl(c + Vector((0.85, 0.3, 0.06)), 0.03, 0.04, "brass", n=8)                    # doorknob
            for dx in (-0.8, 0.8):
                mb.box(c + Vector((dx, -0.4, 0.03)), (0.14, 0.08, 0.012), "steel_dark")       # old hinges
            for k in range(10):                                                                # nails
                mb.cyl(c + Vector((-1.0 + k * 0.22, 0.4 * (1 if k % 2 else -1), 0.025)), 0.008, 0.01, "steel_dark", n=6)
            door = mb.build(f"{P}_door_patch", coll, bevel=(0.004, 1))
            H.parent_keep(door, deck)
            door["fh_note"] = "somebody's door, nailed over the broken planks (branch: raft first)"
            parts["door_patch"] = door
        return coll, parts

    # ---- broken: separate pieces, each with its own origin, posed as they come apart
    pieces = []

    def piece(name, build_fn, loc, rot):
        mb = H.MB()
        build_fn(mb)
        o = mb.build(name, coll, bevel=(0.006, 1))
        _centre(o)
        o.location = Vector(loc) + o.location
        o.rotation_euler = tuple(math.radians(r) for r in rot)
        pieces.append(o)
        return o

    def deck_a(mb):
        _planks(mb, x0=-2.5, x1=-0.4, only=range(0, 11))
        mb.box((-2.0, 0, DECK_Z - 0.06), (0.14, DECK_Y + 0.1, 0.08), "wood_dark")
        mb.box((-2.15, 0, DECK_Z + 0.22), (0.45, DECK_Y - 0.4, 0.4), "wood_old")

    def deck_b(mb):
        _planks(mb, x0=-0.3, x1=1.3, only=range(2, 9))
        mb.box((0.0, -0.2, DECK_Z - 0.06), (0.14, 2.2, 0.08), "wood_dark")

    def deck_c(mb):
        _planks(mb, x0=1.4, x1=2.5, only=range(4, 13))
        mb.box((2.0, 0.4, DECK_Z - 0.06), (0.14, 2.4, 0.08), "wood_dark")
        mb.cyl((2.2, -1.35, DECK_Z + 0.9), 0.04, 1.8, "wood_dark", n=8)

    piece(f"{P}_deck_piece_a", deck_a, (-0.4, 0.3, -0.25), (6, -9, 14))
    piece(f"{P}_deck_piece_b", deck_b, (0.9, -0.5, -0.3), (-14, 5, -22))
    piece(f"{P}_deck_piece_c", deck_c, (1.8, 0.6, -0.35), (10, 18, 35))
    for k in range(4):
        r = H.rng(40 + k)
        piece(f"{P}_loose_plank_{k + 1}", lambda mb: mb.box((0, 0, DECK_Z), (r.uniform(0.8, 1.8), 0.22, 0.04), "wood_old"),
              (r.uniform(-3, 3), r.uniform(-3, 3), -DECK_Z), (r.uniform(-8, 8), r.uniform(-8, 8), r.uniform(0, 180)))
    # the cracked float: split in two, both halves going under
    fp, hull = _float(f"{P}_float_port_aft", coll, 0.0, seed=2)
    fq, _ = _float(f"{P}_float_port_bow", coll, 0.0, seed=2)
    _split(fp, 0.25, keep="neg")
    _split(fq, 0.25, keep="pos")
    for o in fp.children:
        _split(o, 0.25, keep="neg")
    for o in fq.children:
        _split(o, 0.25, keep="pos")
    for o, loc, rot in ((fp, (-0.6, 1.5, -0.32), (14, -10, 8)), (fq, (0.7, 1.9, -0.5), (-20, 24, -18))):
        o.location = loc
        o.rotation_euler = tuple(math.radians(r) for r in rot)
        pieces.append(o)
    fs, _ = _float(f"{P}_float_stbd", coll, 0.0, seed=3)
    fs.location = (0.6, -2.6, -0.05)
    fs.rotation_euler = (math.radians(4), 0, math.radians(24))
    pieces.append(fs)
    for o in pieces:
        parts[o.name.replace(P + "_", "")] = o
        o["fh_note"] = "broken raft piece: simulate (FX-48)"
    return coll, parts


def _centre(o):
    me = o.data
    if not me.vertices:
        return
    c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    me.transform(Matrix.Translation(-c))
    o.location = o.location + c


def _split(o, x, keep="neg"):
    """Cut a float across at x with a ragged edge (the crack); keep one side."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    no = Vector((1, 0.18, 0.35)).normalized()
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=Vector((x, 0, 0)), plane_no=no,
                           clear_outer=(keep == "neg"), clear_inner=(keep == "pos"))
    bm.to_mesh(o.data)
    bm.free()

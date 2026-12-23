"""The prologue's crowd: thirteen still poses at true human size, for filling the plaza by the thousand.

They're for distances of about ten metres and more; close shots use MetaHumans. Everyone wears the white work
suit from Docs/bible/character-look.md, worn, patched and hanging loose on a thin body: no robes, shawls or
head coverings. It's the third year without a harvest. Each figure is built from a small skeleton, fused into one skin, then
thinned to about two thousand triangles.

    python3 Scripts/blender/kits/people_kit.py --preview    # all poses in a row
    python3 Scripts/blender/kits/people_kit.py --export     # FBX for Unreal, in Renders/blender/people_kit/
Feet are on z = 0 and everyone faces -Y.
"""
import math
import os
import sys

import numpy as np  # noqa: I001
import bpy  # noqa: I001
import bmesh  # noqa: I001
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fh_common import OUT, reset_scene  # noqa: E402

DIR = os.path.join(OUT, "people_kit")
SUIT, SKIN, HAIR, TRIM, BRASS, BOOT, PATCH, PERFECT = range(8)
NAMES = ["M_PE_Suit", "M_PE_Skin", "M_PE_Hair", "M_PE_Trim", "M_PE_Brass", "M_PE_Boot", "M_PE_Patch", "M_PE_White"]

STAND = dict(pelvis=(0, 0.01, 0.95), chest=(0, 0.0, 1.31), neck=(0, 0.012, 1.475), head=(0, -0.02, 1.605),
             shL=(0.175, 0.01, 1.41), shR=(-0.175, 0.01, 1.41), elL=(0.225, 0.035, 1.13), elR=(-0.225, 0.035, 1.13),
             haL=(0.215, -0.05, 0.87), haR=(-0.215, -0.05, 0.87), hipL=(0.085, 0, 0.92), hipR=(-0.085, 0, 0.92),
             knL=(0.10, -0.015, 0.50), knR=(-0.10, -0.015, 0.50), anL=(0.105, 0.03, 0.085), anR=(-0.105, 0.03, 0.085),
             toL=(0.125, -0.13, 0.035), toR=(-0.125, -0.13, 0.035))


def pose(**k):
    p = dict(STAND)
    p.update(k)
    return p


BOWL_ARMS = dict(elL=(0.215, -0.01, 1.14), elR=(-0.215, -0.01, 1.14), haL=(0.085, -0.225, 1.08), haR=(-0.085, -0.225, 1.08), bowl=(0, -0.245, 1.09))
POSES = {
    "Stand_A": pose(pelvis=(0.03, 0.01, 0.945), knR=(-0.12, -0.06, 0.50), anR=(-0.15, 0.0, 0.085), toR=(-0.20, -0.15, 0.035)),
    "Stand_B": pose(elL=(0.20, -0.06, 1.15), elR=(-0.20, -0.06, 1.15), haL=(-0.10, -0.15, 1.20), haR=(0.10, -0.165, 1.16), head=(0.01, -0.055, 1.59)),
    "Stand_C": pose(head=(0, -0.075, 1.58), neck=(0, -0.01, 1.465), chest=(0, 0.02, 1.30), haL=(0.20, -0.09, 0.86), haR=(-0.20, -0.09, 0.86)),
    "Bowl_A": pose(**BOWL_ARMS),
    "Bowl_B": pose(pelvis=(-0.03, 0.01, 0.945), knL=(0.12, -0.05, 0.50), anL=(0.15, 0.0, 0.085), toL=(0.20, -0.14, 0.035),
                   haR=(-0.24, -0.10, 0.88), bowl=(-0.25, -0.13, 0.86), head=(0.02, -0.03, 1.60)),
    "Walk": pose(pelvis=(0, 0, 0.93), knL=(0.095, -0.17, 0.52), anL=(0.10, -0.24, 0.10), toL=(0.11, -0.39, 0.07), knR=(-0.095, 0.06, 0.49),
                 anR=(-0.10, 0.27, 0.15), toR=(-0.11, 0.16, 0.035), haL=(0.215, 0.13, 0.90), haR=(-0.215, -0.19, 0.93), elL=(0.225, 0.08, 1.13), elR=(-0.225, -0.02, 1.13)),
    "Old": pose(pelvis=(0, 0.06, 0.90), chest=(0, -0.10, 1.20), neck=(0, -0.20, 1.33), head=(0, -0.29, 1.42), shL=(0.165, -0.12, 1.29), shR=(-0.165, -0.12, 1.29),
                elL=(0.215, -0.10, 1.02), elR=(-0.215, -0.10, 1.02), haL=(0.19, -0.19, 0.79), haR=(-0.19, -0.19, 0.79), hipL=(0.085, 0.05, 0.87), hipR=(-0.085, 0.05, 0.87),
                knL=(0.10, -0.03, 0.47), knR=(-0.10, -0.03, 0.47)),
    "Sit_A": pose(pelvis=(0, 0.12, 0.13), chest=(0, 0.03, 0.47), neck=(0, -0.04, 0.62), head=(0, -0.11, 0.73), shL=(0.165, 0.01, 0.57), shR=(-0.165, 0.01, 0.57),
                  elL=(0.21, -0.18, 0.44), elR=(-0.21, -0.18, 0.44), haL=(0.02, -0.38, 0.42), haR=(-0.02, -0.38, 0.40), hipL=(0.085, 0.10, 0.12), hipR=(-0.085, 0.10, 0.12),
                  knL=(0.10, -0.27, 0.47), knR=(-0.10, -0.27, 0.47), anL=(0.09, -0.40, 0.085), anR=(-0.09, -0.40, 0.085), toL=(0.10, -0.55, 0.035), toR=(-0.10, -0.55, 0.035)),
    "Sit_B": pose(pelvis=(0, 0.08, 0.13), chest=(0, 0.02, 0.48), neck=(0, -0.05, 0.63), head=(0, -0.14, 0.72), shL=(0.17, 0.0, 0.58), shR=(-0.17, 0.0, 0.58),
                  elL=(0.24, -0.04, 0.32), elR=(-0.24, -0.04, 0.32), haL=(0.17, -0.22, 0.20), haR=(-0.17, -0.22, 0.20), hipL=(0.09, 0.06, 0.12), hipR=(-0.09, 0.06, 0.12),
                  knL=(0.36, -0.22, 0.15), knR=(-0.36, -0.22, 0.15), anL=(-0.05, -0.33, 0.07), anR=(0.07, -0.25, 0.07), toL=(-0.18, -0.33, 0.06), toR=(0.20, -0.27, 0.06)),
    "Crouch": pose(pelvis=(0, 0.14, 0.34), chest=(0, -0.12, 0.60), neck=(0, -0.26, 0.70), head=(0, -0.37, 0.74), shL=(0.165, -0.17, 0.68), shR=(-0.165, -0.17, 0.68),
                   elL=(0.23, -0.30, 0.47), elR=(-0.21, -0.34, 0.42), haL=(0.12, -0.42, 0.40), haR=(-0.14, -0.52, 0.06), hipL=(0.09, 0.12, 0.32), hipR=(-0.09, 0.12, 0.32),
                   knL=(0.17, -0.26, 0.45), knR=(-0.15, -0.20, 0.32), anL=(0.13, 0.0, 0.085), anR=(-0.12, 0.10, 0.11), toL=(0.14, -0.16, 0.035), toR=(-0.13, -0.05, 0.035)),
}


def tube(bm, a, b, ra, rb, seg=12):
    """A soft limb between two joints."""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation((a + b) / 2) @ q
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=ra, radius2=rb, depth=d.length, matrix=m)
    for c, r in ((a, ra), (b, rb)):
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=8, radius=r, matrix=Matrix.Translation(c))


def sleeve(bm, a, b, ra, rb, wide=1.0, seg=16):
    """An open-ended piece of loose cloth round a limb or the body, cut off square at its hem. wide stretches it sideways."""
    a, b = Vector(a), Vector(b)
    d = b - a
    z = d.normalized()
    y = z.cross(Vector((1, 0, 0))).normalized()
    x = y.cross(z)
    m = Matrix.Translation((a + b) / 2) @ Matrix((x * wide, y, z)).transposed().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=ra, radius2=rb, depth=d.length, matrix=m)


def ball(bm, c, s, rot=0.0):
    m = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, "X") @ Matrix.Diagonal((*s, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0, matrix=m)


def body(bm, p, s=1.0, at=(0, 0, 0), child=False):
    at = Vector(at)
    J = {k: Vector(v) * s + at for k, v in p.items()}
    g = lambda v: v * s * (0.94 if child else 1.0)  # noqa: E731
    spine = J["chest"] - J["pelvis"]
    lean = -math.atan2(spine.y, spine.z)
    ball(bm, J["pelvis"], (g(0.135), g(0.092), g(0.105)), lean)
    ball(bm, J["pelvis"].lerp(J["chest"], 0.5), (g(0.122), g(0.084), g(0.21)), lean)
    ball(bm, J["chest"], (g(0.150), g(0.098), g(0.165)), lean)
    tube(bm, J["shL"], J["shR"], g(0.052), g(0.052))
    tube(bm, J["chest"].lerp(J["neck"], 0.6), J["neck"].lerp(J["head"], 0.5), g(0.050), g(0.043))
    up = (J["head"] - J["neck"])
    ball(bm, J["head"] + Vector((0, 0, 0.008 * s)), (0.076 * s, 0.096 * s, 0.116 * s), -math.atan2(up.y, up.z) * 0.6)
    ball(bm, J["head"] + Vector((0, -0.045, -0.058)) * s, (0.047 * s, 0.045 * s, 0.050 * s))           # jaw
    ball(bm, J["head"] + Vector((0, -0.094, -0.016)) * s, (0.015 * s, 0.022 * s, 0.028 * s))           # nose
    # the jacket hangs from the shoulders past the hips, unless the body is folded
    down = -spine.normalized()
    upright = spine.normalized().z > 0.93 and J["knL"].z < J["pelvis"].z - 0.2 * s
    sleeve(bm, J["pelvis"] + down * g(0.13 if upright else 0.0), J["chest"] + spine * 0.10, g(0.120), g(0.100), 1.42)
    for k in "LR":
        tube(bm, J["neck"].lerp(J["chest"], 0.18), J["sh" + k], g(0.058), g(0.056))                      # shoulders that slope
        tube(bm, J["hip" + k], J["kn" + k], g(0.080), g(0.062))
        shin = (J["an" + k] - J["kn" + k])
        sleeve(bm, J["kn" + k], J["an" + k] - shin.normalized() * 0.035 * s, g(0.063), g(0.067))
        tube(bm, J["an" + k], J["to" + k], g(0.043), g(0.036))
        tube(bm, J["sh" + k], J["el" + k], g(0.058), g(0.047))
        arm = (J["ha" + k] - J["el" + k])
        sleeve(bm, J["el" + k], J["ha" + k] - arm.normalized() * 0.030 * s, g(0.047), g(0.046))
        tube(bm, J["el" + k], J["ha" + k], g(0.030), g(0.024))
        d = (J["ha" + k] - J["el" + k]).normalized()
        ball(bm, J["ha" + k] + d * 0.035 * s, (0.030 * s, 0.034 * s, 0.046 * s))
    return J


LIMBS = [("sh" + k, "el" + k, "ha" + k, 0.052) for k in "LR"] + [("hip" + k, "kn" + k, "an" + k, 0.072) for k in "LR"]


def seam(J, c, sc):
    """The jacket's own lines: a closing down the front, a seam down the back, a yoke across the shoulders and a turned hem."""
    q = (c - J["pelvis"]) / sc
    x = q.x - (J["neck"].x - J["pelvis"].x) / sc * max(0.0, min(1.0, q.z / 0.5))
    line = lambda d, w: math.exp(-(d / w) ** 2)  # noqa: E731
    front = c.y < J["chest"].y
    cut = -0.0055 * line(x - (0.022 if front else 0.0), 0.0065)
    if front:
        cut += 0.0035 * line(x - 0.036, 0.008)                                            # the flap that overlaps
    yoke = (c.z - J["chest"].z) / sc - 0.055 - abs(x) * 0.25
    return cut - 0.0040 * line(yoke, 0.006)


def creases(me, Js, seed, clean=False):
    """Folds the way loose cloth makes them: sharp V folds packed inside a bent elbow or knee, slack stacking just above
    the boots and wrists, long soft drapes down the back from the shoulders, and nearly flat cloth everywhere else."""
    ridge = lambda q: 1 - 2 * abs(noise.noise(q))  # noqa: E731
    push = []
    for v in me.vertices:
        c = v.co
        J, sc = min(Js, key=lambda q: (c - q[0]["chest"]).length / q[1])
        if (c - J["head"]).length < 0.15 * sc or min((c - J["ha" + k]).length for k in "LR") < 0.07 * sc or min((c - J["to" + k].lerp(J["an" + k], 0.4)).length for k in "LR") < 0.11 * sc:
            push.append(0.0)
            continue
        if clean:                                      # the god-king's suit is pressed: seams, and nothing slack
            near = min((c - J["el" + k].lerp(J["ha" + k], t)).length for k in "LR" for t in (0, 0.5, 1))
            push.append(seam(J, c, sc) * 1.2 * sc if c.z > J["pelvis"].z - 0.16 * sc and near > 0.09 * sc else 0.0)
            continue
        best = None
        for m, (a_, b_, c_, r) in enumerate(LIMBS):                  # which sleeve or trouser leg this is on, and how far along
            for h, (p0, p1) in enumerate(((J[a_], J[b_]), (J[b_], J[c_]))):
                d = p1 - p0
                t = max(0.0, min(1.0, (c - p0).dot(d) / max(d.length_squared, 1e-9)))
                away = (c - p0 - d * t).length / (r * sc)
                if best is None or away < best[0]:
                    best = (away, t, h, m, d.normalized(), p0 + d * t, d.length / sc, 0.0 if h == 0 else 1.0)
        away, t, h, m, d, mid, length, _ = best
        soft = noise.noise(c * (7 / sc) + Vector((seed, 0, 0))) * 0.006
        if away < 1.75:
            out = (c - mid).normalized()
            side = d.cross(Vector((0.2, 1, 0.1))).normalized()
            ang = math.atan2(out.dot(d.cross(side)), out.dot(side))
            along = t * length
            joint = math.exp(-(((1 - t) if h == 0 else t) * length / 0.075) ** 2)       # the bend itself
            stack = math.exp(-((1 - t) * length / 0.085) ** 2) if h else 0.0              # slack above the boot or the wrist
            v_fold = ridge(Vector((math.cos(ang) * 0.9 + m * 5 + seed, math.sin(ang) * 0.9, along * 17 + abs(math.sin(ang * 0.5)) * 2.2)))
            pull = ridge(Vector((math.cos(ang) * 1.7 + m * 3, math.sin(ang) * 1.7 + seed, along * 3.2 + ang * 0.55)))     # one or two long folds down its length
            push.append((soft + (v_fold - 0.40) * 0.030 * max(joint, stack) + (pull - 0.62) * 0.022 * (1 - 0.8 * joint) * (1 - 0.7 * stack)) * sc)
        else:
            q = (c - J["pelvis"]) / sc
            hang = max(0.0, min(1.0, (J["chest"].z + 0.10 * sc - c.z) / (0.42 * sc)))      # looser the further it hangs
            drape = ridge(Vector((q.x * 9 + seed, q.y * 7, q.z * 1.7 + abs(q.x) * 4)))
            waist = ridge(Vector((q.x * 2.5 + seed * 2, q.y * 2.5, q.z * 13 + abs(q.x) * 9))) * math.exp(-((q.z - 0.10) / 0.07) ** 2)
            push.append((soft + (drape - 0.58) * (0.010 + 0.026 * hang) + waist * 0.014 + seam(J, c, sc)) * sc)
    n = len(me.vertices)                                                    # all at once: moving one point makes Blender redo every normal
    co, nor = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    me.vertices.foreach_get("normal", nor)
    me.vertices.foreach_set("co", (co.reshape(-1, 3) + nor.reshape(-1, 3) * np.array(push, np.float32)[:, None]).ravel())
    me.update()


def face(me, Js, child=False):
    """Brows and eyes, so a head at ten metres reads as a face and not a mask."""
    b = bmesh.new()
    b.from_mesh(me)
    for J, sc in Js:
        big = 1.19 if child and sc == Js[0][1] else 1.0
        up = J["head"] - J["neck"]
        tilt = Matrix.Rotation(-math.atan2(up.y, up.z) * 0.6, 4, "X")
        for sx in (-1, 1):
            for at, size in (((0.029, -0.0855, 0.006), (0.0125, 0.006, 0.0058)), ((0.030, -0.0865, 0.027), (0.018, 0.007, 0.0042))):
                m = Matrix.Translation(J["head"]) @ tilt @ Matrix.Translation(Vector((sx * at[0], at[1], at[2])) * sc * big) @ Matrix.Diagonal((*(q * sc for q in size), 1))
                for v in bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.0, matrix=m)["verts"]:
                    for f in v.link_faces:
                        f.material_index = HAIR
    b.to_mesh(me)
    b.free()


def figure(name, p, s=1.0, child=False, carry=False, mats=None, clean=False):
    bm = bmesh.new()
    Js = [(body(bm, p, s, child=child), s)]
    if child:                                      # a child's head is bigger for its body
        c = Js[0][0]["head"]
        ball(bm, c + Vector((0, 0, 0.012)), (0.090 * s * 1.12, 0.106 * s * 1.12, 0.125 * s * 1.12))
    if carry:                                      # a small child on her hip, legs either side
        q = pose(pelvis=(0, 0, 0.52), knL=(0.13, -0.17, 0.44), knR=(-0.13, -0.17, 0.44), anL=(0.13, -0.10, 0.16), anR=(-0.13, -0.10, 0.16), toL=(0.13, -0.20, 0.12),
                 toR=(-0.13, -0.20, 0.12), hipL=(0.08, 0, 0.51), hipR=(-0.08, 0, 0.51), chest=(0, -0.03, 0.86), neck=(0, -0.06, 1.0), head=(0.02, -0.10, 1.12),
                 shL=(0.15, -0.03, 0.97), shR=(-0.15, -0.03, 0.97), elL=(0.19, -0.16, 0.84), elR=(-0.19, -0.16, 0.84), haL=(0.10, -0.28, 0.90), haR=(-0.10, -0.28, 0.90))
        Js.append((body(bm, q, 0.58, at=(0.20, -0.02, 0.72), child=True), 0.62))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    r = o.modifiers.new("skin", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", 0.0085 * max(s, 0.75), True
    m = o.modifiers.new("smooth", "SMOOTH")
    m.factor, m.iterations = 0.5, 3
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    creases(o.data, Js, sum(map(ord, name)), clean)
    d = o.modifiers.new("thin", "DECIMATE")
    d.ratio = min(1.0, 12000 / max(1, len(o.data.polygons) * 2))
    bpy.ops.object.modifier_apply(modifier="thin")
    me = o.data
    b = bmesh.new()
    b.from_mesh(me)

    def cut(at, normal, reach, centre):
        near = [f for f in b.faces if (f.calc_center_median() - centre).length < reach]
        geom = list({g for f in near for g in (f, *f.edges, *f.verts)})
        bmesh.ops.bisect_plane(b, geom=geom, plane_co=at, plane_no=normal, dist=0.0004)

    for J, sc in Js:
        h = J["head"]
        for k in "LR":
            arm = J["ha" + k] - J["el" + k]
            cut(J["el" + k] + arm * 0.98, arm.normalized(), 0.10 * sc, J["ha" + k])
            cut(J["an" + k] + Vector((0, 0, 0.045 * sc)), Vector((0, 0, 1)), 0.13 * sc, J["an" + k])
        cut(h + Vector((0, 0, 0.055 * sc)), Vector((0, 0, 1)), 0.16 * sc, h)
        cut(h + Vector((0, 0.012 * sc, 0)), Vector((0, 1, 0.35)).normalized(), 0.16 * sc, h)
        cut(h + Vector((0, 0, -0.085 * sc)), Vector((0, 0, 1)), 0.14 * sc, h)
        cut(h + Vector((0, 0, -0.105 * sc)), Vector((0, 0, 1)), 0.10 * sc, h + Vector((0, 0, -0.10 * sc)))
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    for mt in mats:
        me.materials.append(mt)
    marks = []                                      # mended places, on everyone but the god-king: a knee, an elbow, the jacket's side
    for i, (J, sc) in enumerate(Js if not clean else []):
        k = "LR"[(len(name) + i) % 2]
        marks += [(J["kn" + k] + Vector((0, -0.06, 0.01)) * sc, 0.062 * sc), (J["el" + k] + Vector((0, 0.045, -0.02)) * sc, 0.050 * sc),
                  (J["pelvis"].lerp(J["chest"], 0.45) + Vector((-0.12 if k == "L" else 0.12, 0.09, 0)) * sc, 0.075 * sc)]
    for f in me.polygons:
        c = f.center
        f.material_index = PATCH if any(max(abs(c.x - q.x), abs(c.z - q.z)) < d and abs(c.y - q.y) < d * 1.3 for q, d in marks) else (PERFECT if clean else SUIT)
        f.use_smooth = True
        for J, sc in Js:
            h = J["head"]
            v = (c - h) / sc
            if v.length < 0.150 and v.z > -0.105:
                back = v.y > 0.012 - 0.35 * max(0.0, v.z)
                f.material_index = HAIR if (v.z > 0.055 or (back and v.z > -0.085)) else SKIN
            elif (c - J["neck"].lerp(h, 0.18)).length < 0.062 * sc and v.z < -0.09:
                f.material_index = TRIM
            for k in "LR":
                arm = J["ha" + k] - J["el" + k]
                t = (c - J["el" + k]).dot(arm) / arm.length_squared
                if (c - J["ha" + k]).length < 0.10 * sc and t > 0.98 and (c - J["el" + k] - arm * t).length < 0.046 * sc:
                    f.material_index = SKIN
                foot = J["to" + k] - J["an" + k]
                t = max(-0.3, min(1.3, (c - J["an" + k]).dot(foot) / foot.length_squared))
                if (c - J["an" + k] - foot * t).length < 0.085 * sc and (c - J["an" + k]).z < 0.045 * sc:
                    f.material_index = BOOT
    if "bowl" in p:                                 # an empty brass bowl
        b = bmesh.new()
        b.from_mesh(me)
        n, c = 18, Vector(p["bowl"]) * s
        prof = [(0.03, 0.0), (0.075, 0.018), (0.098, 0.055), (0.104, 0.075), (0.098, 0.074), (0.07, 0.026), (0.0, 0.012)]
        rings = [[b.verts.new(c + Vector((q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z))) for i in range(n)] for q, z in prof[:-1]]
        for A, B in zip(rings, rings[1:]):
            for i in range(n):
                f = b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
                f.material_index, f.smooth = BRASS, True
        f = b.faces.new(rings[-1])
        f.material_index = BRASS
        f = b.faces.new(list(reversed(rings[0])))
        f.material_index = BRASS
        b.to_mesh(me)
        b.free()
    face(me, Js, child)
    z = min(v.co.z for v in me.vertices)
    for v in me.vertices:
        v.co.z -= z
    o.select_set(False)
    return o


def build_all(mats):
    out = [figure("SM_PE_" + k, p, mats=mats) for k, p in POSES.items()]
    out.append(figure("SM_PE_Mother", pose(elL=(0.27, -0.05, 1.12), haL=(0.13, -0.21, 1.02), pelvis=(-0.03, 0.01, 0.945)), carry=True, mats=mats))
    out.append(figure("SM_PE_King", pose(head=(0, -0.045, 1.598), haL=(0.225, -0.02, 0.87), haR=(-0.225, -0.02, 0.87)), mats=mats, clean=True))
    out.append(figure("SM_PE_Child_A", pose(haL=(0.20, -0.08, 0.90)), s=0.70, child=True, mats=mats))
    out.append(figure("SM_PE_Child_B", pose(**BOWL_ARMS), s=0.62, child=True, mats=mats))
    return out


def materials():
    out = []
    for n, c, r, m in zip(NAMES, ((0.56, 0.53, 0.48), (0.24, 0.13, 0.08), (0.02, 0.016, 0.014), (0.55, 0.36, 0.12), (0.55, 0.38, 0.14), (0.10, 0.085, 0.07), (0.36, 0.33, 0.28), (0.78, 0.76, 0.72)), (0.85, 0.55, 0.6, 0.45, 0.35, 0.8, 0.9, 0.55), (0, 0, 0, 1, 1, 0, 0, 0)):
        mt = bpy.data.materials.new(n)
        mt.use_nodes = True
        b = mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (*c, 1), r, m
        out.append(mt)
    return out


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    reset_scene()
    objs = build_all(materials())
    for o in objs:
        o.data.calc_loop_triangles()
        print(o.name, len(o.data.loop_triangles), "triangles", tuple(round(v, 2) for v in o.dimensions))
    if "--export" in sys.argv:
        for o in objs:
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, o.name + ".fbx"), use_selection=True, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
        print("exported to", DIR)
    if "--preview" in sys.argv:
        for i, o in enumerate(objs):
            o.location = ((i % 7) * 0.95 - 2.85, -(i // 7) * 1.7, 0)
            o.rotation_euler.z = math.radians(-22 + 9 * (i % 6))
        sc = bpy.context.scene
        bpy.ops.mesh.primitive_plane_add(size=60)
        w = bpy.data.worlds.new("w")
        sc.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.52, 0.58, 1)
        L = bpy.data.lights.new("s", "SUN")
        L.energy, L.angle = 2.6, 0.2
        lo = bpy.data.objects.new("s", L)
        lo.rotation_euler = (0.9, 0, -0.8)
        sc.collection.objects.link(lo)
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
        cam.location, cam.data.lens = (0, -10.2, 2.5), float(os.environ.get("LENS", 48))
        cam.rotation_euler = (Vector((0, -0.9, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 24, True
        sc.render.resolution_x, sc.render.resolution_y = 1400, 700
        sc.render.filepath = os.path.join(DIR, "preview.png")
        bpy.ops.render.render(write_still=True)

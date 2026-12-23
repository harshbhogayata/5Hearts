"""The prologue's crowd: twenty-three different people at true human size, for filling the plaza by the thousand.

They're for distances of about four metres and more; close shots use MetaHumans. Everyone wears the white work
suit from Docs/bible/character-look.md, worn, patched and hanging loose on a thin body: no robes, shawls or
head coverings. It's the third year without a harvest. Each has a small skeleton: the suit is fused round it into one
cloth and folded, and the head, hair, hands and boots come from people_heads.py. WHO says who everybody is.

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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fh_common import OUT, reset_scene  # noqa: E402

DIR = os.path.join(OUT, "people_kit")
import people_heads as ph  # noqa: E402
from people_heads import BOOT, BRASS, EMBER, EYE, GREY, HAIR, PATCH, PERFECT, SKIN, SUIT, TRIM  # noqa: E402, F401

NAMES = ["M_PE_Suit", "M_PE_Skin", "M_PE_Hair", "M_PE_Trim", "M_PE_Brass", "M_PE_Boot", "M_PE_Patch", "M_PE_White", "M_PE_Eye", "M_PE_Grey", "M_PE_Ember"]

STAND = dict(pelvis=(0, 0.01, 0.95), chest=(0, 0.0, 1.31), neck=(0, 0.012, 1.475), head=(0, -0.02, 1.605),
             shL=(0.172, 0.01, 1.392), shR=(-0.172, 0.01, 1.392), elL=(0.225, 0.035, 1.13), elR=(-0.225, 0.035, 1.13),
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
    "Stand_D": pose(pelvis=(-0.025, 0.01, 0.945), knL=(0.12, -0.05, 0.50), anL=(0.14, 0.0, 0.085), toL=(0.19, -0.14, 0.035), elR=(-0.175, -0.10, 1.17), haR=(-0.045, -0.165, 1.415),
                    elL=(0.20, -0.05, 1.14), haL=(-0.06, -0.175, 1.13), head=(0.0, -0.04, 1.60)),
    "Stand_E": pose(pelvis=(0.02, 0.0, 0.95), chest=(0, 0.02, 1.31), neck=(0, 0.035, 1.475), head=(0, 0.045, 1.60), elR=(-0.30, -0.11, 1.44), haR=(-0.13, -0.155, 1.655), nod=-0.55),
    "Stand_F": pose(pelvis=(0.035, 0.0, 0.94), knR=(-0.12, -0.07, 0.50), anR=(-0.16, -0.02, 0.085), toR=(-0.23, -0.15, 0.035), elL=(0.345, 0.055, 1.17), haL=(0.185, -0.005, 0.99), haR=(-0.235, -0.03, 0.86)),
    "Bowl_C": pose(pelvis=(0, 0.03, 0.93), chest=(0, -0.03, 1.27), neck=(0, -0.075, 1.42), head=(0, -0.135, 1.535), shL=(0.165, -0.035, 1.35), shR=(-0.165, -0.035, 1.35), elL=(0.205, -0.05, 1.09), elR=(-0.205, -0.05, 1.09),
                   haL=(0.085, -0.265, 1.03), haR=(-0.085, -0.265, 1.03), bowl=(0, -0.285, 1.04)),
    "Walk_B": pose(pelvis=(0, 0, 0.935), knR=(-0.09, -0.13, 0.52), anR=(-0.095, -0.17, 0.09), toR=(-0.105, -0.33, 0.05), knL=(0.09, 0.04, 0.49), anL=(0.095, 0.20, 0.13), toL=(0.105, 0.08, 0.035),
                   haR=(-0.205, 0.10, 0.89), haL=(0.205, -0.15, 0.91), elR=(-0.215, 0.07, 1.13), elL=(0.215, 0.0, 1.13), head=(0, -0.06, 1.59)),
    "Woman": pose(pelvis=(0.0, 0.01, 0.95), head=(0, -0.045, 1.60), elR=(-0.275, -0.045, 1.15), haR=(-0.33, -0.235, 1.02), haL=(0.225, -0.06, 0.88), palmR=(0.25, -0.6, 1)),
    "Old_B": pose(pelvis=(0, 0.05, 0.89), chest=(0, -0.08, 1.20), neck=(0, -0.17, 1.33), head=(0, -0.255, 1.43), shL=(0.155, -0.10, 1.28), shR=(-0.155, -0.10, 1.28), elL=(0.20, -0.06, 1.02), elR=(-0.215, -0.16, 1.03),
                  haL=(0.18, -0.16, 0.80), haR=(-0.20, -0.36, 0.90), hipL=(0.085, 0.04, 0.86), hipR=(-0.085, 0.04, 0.86), knL=(0.10, -0.03, 0.47), knR=(-0.10, -0.03, 0.47), stick=((-0.20, -0.385, 0.96), (-0.23, -0.43, 0.0)), palmR=(0, 0, -1)),
    "Sit_C": pose(pelvis=(0, 0.13, 0.13), chest=(0, -0.01, 0.43), neck=(0, -0.13, 0.53), head=(0, -0.245, 0.575), shL=(0.165, -0.05, 0.50), shR=(-0.165, -0.05, 0.50), elL=(0.235, -0.24, 0.36), elR=(-0.235, -0.24, 0.36),
                  haL=(0.045, -0.42, 0.33), haR=(-0.045, -0.43, 0.29), hipL=(0.085, 0.11, 0.12), hipR=(-0.085, 0.11, 0.12), knL=(0.105, -0.25, 0.47), knR=(-0.105, -0.25, 0.47), anL=(0.085, -0.36, 0.085),
                  anR=(-0.085, -0.36, 0.085), toL=(0.10, -0.51, 0.035), toR=(-0.10, -0.51, 0.035), nod=0.55),
    "Old": pose(pelvis=(0, 0.06, 0.90), chest=(0, -0.10, 1.20), neck=(0, -0.20, 1.33), head=(0, -0.29, 1.42), shL=(0.165, -0.12, 1.29), shR=(-0.165, -0.12, 1.29),
                elL=(0.215, -0.10, 1.02), elR=(-0.215, -0.10, 1.02), haL=(0.19, -0.19, 0.79), haR=(-0.19, -0.19, 0.79), hipL=(0.085, 0.05, 0.87), hipR=(-0.085, 0.05, 0.87),
                knL=(0.10, -0.03, 0.47), knR=(-0.10, -0.03, 0.47)),
    "Sit_A": pose(pelvis=(0, 0.12, 0.13), chest=(0, 0.03, 0.47), neck=(0, -0.04, 0.62), head=(0, -0.11, 0.73), shL=(0.165, 0.01, 0.57), shR=(-0.165, 0.01, 0.57),
                  elL=(0.21, -0.18, 0.44), elR=(-0.21, -0.18, 0.44), haL=(0.02, -0.38, 0.42), haR=(-0.02, -0.38, 0.40), hipL=(0.085, 0.10, 0.12), hipR=(-0.085, 0.10, 0.12),
                  knL=(0.10, -0.27, 0.47), knR=(-0.10, -0.27, 0.47), anL=(0.09, -0.40, 0.085), anR=(-0.09, -0.40, 0.085), toL=(0.10, -0.55, 0.035), toR=(-0.10, -0.55, 0.035)),
    "Sit_B": pose(pelvis=(0, 0.08, 0.13), chest=(0, 0.02, 0.48), neck=(0, -0.05, 0.63), head=(0, -0.14, 0.72), shL=(0.17, 0.0, 0.58), shR=(-0.17, 0.0, 0.58),
                  elL=(0.24, -0.04, 0.32), elR=(-0.24, -0.04, 0.32), haL=(0.17, -0.22, 0.20), haR=(-0.17, -0.22, 0.20), hipL=(0.09, 0.06, 0.12), hipR=(-0.09, 0.06, 0.12),
                  knL=(0.36, -0.22, 0.15), knR=(-0.36, -0.22, 0.15), anL=(-0.05, -0.33, 0.07), anR=(0.07, -0.25, 0.07), toL=(-0.18, -0.33, 0.06), toR=(0.20, -0.27, 0.06), roll=1.25),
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


def fit(p, who):
    """The same pose on another body: women narrower at the shoulder and wider at the hip, and so on."""
    f, w = who.get("sex") == "f", who.get("frame", 1.0)
    p = dict(p)
    for k in "LR":
        dx = p["sh" + k][0] * ((0.89 if f else 1.0) * w - 1)
        for j, q in (("sh", 1), ("el", 1), ("ha", 0.5 if abs(p["ha" + k][0]) > 0.12 else 0.0)):
            p[j + k] = (p[j + k][0] + dx * q, *p[j + k][1:])
        if f and p["hip" + k][2] > 0.6:
            p["hip" + k] = (p["hip" + k][0] * 1.08, *p["hip" + k][1:])
    return p


def body(bm, p, s=1.0, at=(0, 0, 0), child=False, who=None):
    """The suit, filled out by what is left of the person in it."""
    who = who or {}
    at = Vector(at)
    skip = ("bowl", "nod", "roll", "stick", "palmL", "palmR")
    J = {k: Vector(v) * s + at for k, v in p.items() if k not in skip}
    g = lambda v: v * s * (0.94 if child else 1.0)  # noqa: E731
    f = who.get("sex") == "f" and not child
    spine = J["chest"] - J["pelvis"]
    lean = -math.atan2(spine.y, spine.z)
    w = (J["shL"].x - J["shR"].x) / s / 0.344
    ball(bm, J["pelvis"], (g(0.143 if f else 0.133), g(0.094), g(0.105)), lean)
    ball(bm, J["pelvis"].lerp(J["chest"], 0.5), (g(0.112 if f else 0.120), g(0.082), g(0.21)), lean)
    ball(bm, J["chest"], (g(0.146) * w, g(0.096), g(0.165)), lean)
    if f:
        for sx in (-1, 1):
            ball(bm, J["chest"] + Vector((sx * g(0.058), -g(0.070), -g(0.030))), (g(0.050), g(0.034), g(0.055)))
    tube(bm, J["shL"], J["shR"], g(0.049), g(0.049))
    ball(bm, J["chest"].lerp(J["neck"], 0.72), (g(0.080), g(0.066), g(0.055)), lean)                      # where the collar sits
    # the jacket hangs from the shoulders past the hips, unless the body is folded
    down = -spine.normalized()
    upright = spine.normalized().z > 0.93 and J["knL"].z < J["pelvis"].z - 0.2 * s
    sleeve(bm, J["pelvis"] + down * g(0.13 if upright else 0.0), J["chest"] + spine * 0.10, g(0.122), g(0.098) * w ** 0.5, 1.42 if not f else 1.40)
    for k in "LR":
        tube(bm, J["neck"].lerp(J["chest"], 0.28), J["sh" + k], g(0.052), g(0.050))                      # shoulders that slope
        tube(bm, J["hip" + k], J["kn" + k], g(0.080), g(0.062))
        shin = (J["an" + k] - J["kn" + k])
        sleeve(bm, J["kn" + k], J["an" + k] - shin.normalized() * 0.022 * s, g(0.063), g(0.069))
        tube(bm, J["sh" + k], J["el" + k], g(0.054), g(0.046))
        arm = (J["ha" + k] - J["el" + k])
        sleeve(bm, J["el" + k], J["ha" + k] - arm.normalized() * 0.022 * s, g(0.046), g(0.045))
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
        if min((c - J["ha" + k]).length for k in "LR") < 0.034 * sc or (c - J["neck"]).length < 0.075 * sc:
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
            push.append((soft + (v_fold - 0.40) * 0.024 * max(joint, stack) + (pull - 0.62) * 0.022 * (1 - 0.8 * joint) * (1 - 0.7 * stack)) * sc)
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


def dress(b, J, sc, p, who, rnd):
    """Head, neck, collar, hands and boots: everything of the person that isn't suit. Returns the bare head, to be thinned."""
    kid = bool(who.get("child"))
    big = sc * (0.965 if not kid else 1.17 if sc > 0.62 else 1.22) * who.get("size", 1.0)
    up = J["head"] - J["neck"]
    lean = -math.atan2(up.y, up.z) * 0.62 + 0.10 + p.get("nod", 0.0)
    M = (Matrix.Translation(J["head"] + Vector((0, 0, 0.010 * sc))) @ Matrix.Rotation(math.radians(who.get("turn", 0)), 4, "Z") @ Matrix.Rotation(lean, 4, "X")
         @ Matrix.Rotation(math.radians(who.get("tip", 0)), 4, "Y") @ Matrix.Scale(big, 4))
    skin = ph.put_head(b, who, M, rnd)
    base, top = J["chest"].lerp(J["neck"], 0.62), M @ Vector((0, 0.004, -0.034))
    mid = J["neck"].lerp(top, 0.45) + Vector((0, 0.004, 0)) * sc
    r = (0.050 if who.get("sex") == "f" else 0.056) * sc * (0.86 if kid else 1.0)
    ph.rope(b, [base, base.lerp(mid, 0.5), mid, top], [r * 1.20, r * 1.03, r * 0.95, r * 0.80], SKIN, 14)
    ax = (mid - base).normalized()                                                        # a low standing collar, open at the throat
    x = Vector((1, 0, 0))
    y = ax.cross(x).normalized()
    c0, n = J["chest"].lerp(J["neck"], 0.80), 22
    white = PERFECT if who.get("clean") else SUIT
    ring = lambda q, h: [c0 + ax * h * sc + (x * math.cos(t) + y * math.sin(t)) * q * sc for t in (math.pi * 1.5 + 0.13 + (2 * math.pi - 0.26) * i / n for i in range(n + 1))]  # noqa: E731
    k = r / sc
    rows = [(ring(k + 0.030, -0.028), white), (ring(k + 0.016, 0.004), white), (ring(k + 0.0125, 0.034), TRIM), (ring(k + 0.0130, 0.0395), TRIM), (ring(k + 0.0085, 0.0395), white), (ring(k + 0.010, 0.0), white)]
    vs = [[b.verts.new(q) for q in row] for row, _ in rows]
    for (A, B), (_r, m) in zip(zip(vs, vs[1:]), rows):
        for i in range(n):
            f = b.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
            f.material_index, f.smooth = m, True
    for k in "LR":
        f = J["ha" + k] - J["el" + k]
        side = 1 if k == "L" else -1
        palm = p.get("palm" + k)
        if palm is None:
            d = f.normalized()
            palm = (0, 0, 1) if "bowl" in p and abs(d.z) < 0.7 else (-side, 0.25, 0) if d.z < -0.72 else (0, 0.55, -1) if d.z < 0.2 else (side * 0.2, 1, -0.4)
        ph.hand(b, J["ha" + k] - f.normalized() * 0.018 * sc, f, palm, k == "L", sc * (0.93 if who.get("sex") == "f" else 1.0) * (0.95 if kid else 1.0), who.get("curl", 1.0) * (1.6 if "stick" in p and k == "R" else 1.0), child=kid)
        ph.foot(b, J["an" + k], J["to" + k], sc * (0.92 if who.get("sex") == "f" else 1.0), who.get("feet", "boot"), p.get("roll", 0.0) * side)
    if who.get("braid"):                                                                  # down over one shoulder blade
        a = M @ Vector((0, 0.098, -0.040))
        back = lambda t: J["neck"].lerp(J["pelvis"], t) + Vector((0.035 * sc, (0.128 - 0.02 * t) * sc, 0))  # noqa: E731
        ph.braid(b, [M @ Vector((0, 0.085, 0.0)), a, back(0.10), back(0.28), back(0.28 + who["braid"])], 0.0175 * sc, GREY if who.get("grey") else HAIR)
    if "stick" in p:
        q0, q1 = (Vector(q) * sc for q in p["stick"])
        ph.rope(b, [q0 + Vector((0.05, 0.02, 0.03)) * sc, q0 + Vector((0.015, 0, 0.035)) * sc, q0, q0.lerp(q1, 0.5) + Vector((0.008, 0, 0)), q1], [0.013 * sc, 0.0145 * sc, 0.0135 * sc, 0.012 * sc, 0.010 * sc], BOOT, 7)
    return skin, M


def thin(name, v, f, M, want):
    """A copy of the head with far fewer triangles, detail kept where the shape turns."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(q) for q in v], [], [tuple(int(i) for i in q) for q in f])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("thin", "DECIMATE")
    d.ratio = min(1.0, want / len(f))
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out = [M @ q.co for q in ev.vertices], [tuple(q.vertices) for q in ev.polygons]
    bpy.data.objects.remove(o)
    return out


def figure(name, p, s=1.0, who=None, carry=None, mats=None):
    who = dict(who or {})
    seed = sum(map(ord, name))
    rnd = np.random.default_rng(seed)
    child, clean = bool(who.get("child")), bool(who.get("clean"))
    p = fit(p, who) if not child else p
    bm = bmesh.new()
    Js = [(body(bm, p, s, child=child, who=who), s, p, who)]
    if carry:                                      # a small child on her hip, legs either side
        q = pose(pelvis=(0, 0, 0.52), knL=(0.13, -0.17, 0.44), knR=(-0.13, -0.17, 0.44), anL=(0.13, -0.10, 0.16), anR=(-0.13, -0.10, 0.16), toL=(0.13, -0.20, 0.12),
                 toR=(-0.13, -0.20, 0.12), hipL=(0.08, 0, 0.51), hipR=(-0.08, 0, 0.51), chest=(0, -0.03, 0.86), neck=(0, -0.05, 1.0), head=(0.02, -0.085, 1.135),
                 shL=(0.145, -0.03, 0.96), shR=(-0.145, -0.03, 0.96), elL=(0.19, -0.16, 0.84), elR=(-0.19, -0.16, 0.84), haL=(0.10, -0.28, 0.90), haR=(-0.10, -0.28, 0.90))
        Js.append((body(bm, q, 0.56, at=(0.20, -0.02, 0.74), child=True, who=carry), 0.56, q, carry))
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
    creases(o.data, [(J, sc) for J, sc, _, _ in Js], seed, clean)
    d = o.modifiers.new("thin", "DECIMATE")
    d.ratio = min(1.0, 8500 / max(1, len(o.data.polygons) * 2))
    bpy.ops.object.modifier_apply(modifier="thin")
    me = o.data
    for mt in mats:
        me.materials.append(mt)
    marks = []                                      # mended places, never the same two on two people. The god-king has none
    pick = np.random.default_rng(seed * 7 + len(name))
    for J, sc, _, w in (Js if not (clean or who.get("neat")) else []):
        V, r = lambda x, y, z: Vector((x, y, z)) * sc, pick.uniform  # noqa: E731, B023
        k, far = ("L", "R") if pick.random() < 0.5 else ("R", "L")
        sx = 1 if k == "L" else -1
        spots = [(J["kn" + k] + V(r(-0.01, 0.01), -0.06, r(-0.03, 0.04)), r(0.040, 0.062)), (J["el" + k] + V(0, 0.045, r(-0.05, 0.03)), r(0.030, 0.045)), (J["el" + far].lerp(J["ha" + far], 0.4) + V(0, r(-0.04, 0.04), 0), r(0.026, 0.040)),
                 (J["pelvis"].lerp(J["chest"], r(0.0, 0.95)) + V(sx * r(0.02, 0.12), 0.09, 0), r(0.030, 0.070)), (J["chest"] + V(sx * r(0.03, 0.09), -0.09, r(-0.22, -0.02)), r(0.026, 0.050)),
                 (J["sh" + far] + V(0, 0.03, -0.03), r(0.030, 0.045)), (J["hip" + far].lerp(J["kn" + far], r(0.3, 0.7)) + V(0, r(-1, 1) * 0.06, 0), r(0.034, 0.055))]
        marks += [spots[i] for i in pick.permutation(len(spots))[:pick.integers(2, 4)]]
    b = bmesh.new()
    b.from_mesh(me)
    for q, d in marks:                               # cut the cloth along each patch's sides, so its edges are straight
        for ax in (Vector((1, 0, 0.10)), Vector((-0.10, 0, 1))):
            for sg in (-1, 1):
                near = [f for f in b.faces if (f.calc_center_median() - q).length < d * 2.3]
                bmesh.ops.bisect_plane(b, geom=list({g for f in near for g in (f, *f.edges, *f.verts)}), plane_co=q + ax.normalized() * d * sg, plane_no=ax.normalized(), dist=0.0004)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    for f in me.polygons:
        c = f.center
        f.material_index = PATCH if any(max(abs((c - q).dot(Vector((1, 0, 0.10)).normalized())), abs((c - q).dot(Vector((-0.10, 0, 1)).normalized()))) < d and abs(c.y - q.y) < d * 1.3 for q, d in marks) else (PERFECT if clean else SUIT)
        f.use_smooth = True
    b = bmesh.new()
    b.from_mesh(me)
    for i, (J, sc, q, w) in enumerate(Js):
        parts, M = dress(b, J, sc, q, w, rnd)
        for v, f, mat, want in parts:
            vs, fs = thin("part", v, f, M, want if not i else want * 0.6)
            vs = [b.verts.new(x) for x in vs]
            for x in fs:
                g = b.faces.new([vs[k] for k in x])
                g.material_index, g.smooth = mat, True
    if "bowl" in p:                                 # an empty brass bowl
        n, c = 18, Vector(p["bowl"]) * s + Vector((0, 0, 0.012))
        prof = [(0.03, 0.0), (0.075, 0.018), (0.098, 0.055), (0.104, 0.075), (0.098, 0.074), (0.07, 0.026), (0.0, 0.012)]
        rings = [[b.verts.new(c + Vector((q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z))) for i in range(n)] for q, z in prof[:-1]]
        for A, B in zip(rings, rings[1:]):
            for i in range(n):
                f = b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
                f.material_index, f.smooth = BRASS, True
        for q in (rings[-1], rings[0][::-1]):
            b.faces.new(q).material_index = BRASS
    bmesh.ops.triangulate(b, faces=b.faces)
    z = min(v.co.z for v in b.verts)
    for v in b.verts:
        v.co.z -= z
    b.to_mesh(me)
    b.free()
    o.select_set(False)
    return o


BUN, LOW = (0, 0.099, 0.026), (0, 0.102, -0.022)
WHO = {
    "Stand_A": dict(age=36, hair="short", beard=0.006, turn=14, jaw=1.05),
    "Stand_B": dict(age=48, hair="receding", beard=0.011, turn=-10, wide=1.04, nose=1.12, thin=0.8),
    "Stand_C": dict(sex="f", age=29, hair="tied", braid=0.30, nose=0.95, feet="wrapped"),
    "Stand_D": dict(sex="f", age=43, hair="tied", bun=BUN, turn=-22, thin=0.9),
    "Stand_E": dict(age=19, hair="shaggy", frame=0.93, thin=0.9, nose=1.05, jaw=0.92),
    "Stand_F": dict(sex="f", age=24, hair="bob", turn=20, tip=5, wide=0.97),
    "Bowl_A": dict(age=31, hair="crop", beard=0.004, long=1.04, nose=1.1),
    "Bowl_B": dict(sex="f", age=38, hair="tied", bun=LOW, turn=-16, wide=1.03),
    "Bowl_C": dict(sex="f", age=68, hair="tied", bun=LOW, grey=True, thin=1.0, jaw=0.94, feet="wrapped"),
    "Walk": dict(age=41, hair="short", beard=0.014, jaw=1.08, nose=1.08),
    "Walk_B": dict(sex="f", age=33, hair="tied", braid=0.22, turn=8),
    "Old": dict(age=72, hair="bald", beard=0.022, grey=True, thin=1.1, nose=1.18, feet="wrapped"),
    "Old_B": dict(sex="f", age=75, hair="curls", grey=True, thin=1.1, nose=1.05, jaw=0.92),
    "Sit_A": dict(age=27, hair="shaggy", beard=0.009, turn=-18, thin=0.9),
    "Sit_B": dict(sex="f", age=35, hair="tied", braid=0.20, turn=24),
    "Sit_C": dict(age=44, hair="crop", beard=0.006, feet="bare"),
    "Woman": dict(sex="f", age=57, hair="curls", grey=True, thin=0.7, neat=True, curl=0.35),
    "Crouch": dict(age=66, hair="receding", beard=0.017, grey=True, thin=1.15, nose=1.12, feet="bare"),
}
CHILD = dict(sex="f", child=True, age=3, hair="curls", turn=-38, tip=8, thin=0.7, feet="bare")


def build_all(mats):
    out = [figure("SM_PE_" + k, POSES[k], who=w, mats=mats) for k, w in WHO.items()]
    out.append(figure("SM_PE_Mother", pose(elL=(0.27, -0.05, 1.12), haL=(0.13, -0.21, 1.02), pelvis=(-0.03, 0.01, 0.945), palmL=(0.4, 1, 0.5)), who=dict(sex="f", age=30, hair="tied", bun=LOW, turn=26, tip=-5, thin=0.9), carry=CHILD, mats=mats))
    out.append(figure("SM_PE_King", pose(head=(0, -0.045, 1.598), haL=(0.225, -0.02, 0.87), haR=(-0.225, -0.02, 0.87)), who=dict(age=50, clean=True, ember=True, thin=0.45, jaw=1.10, wide=1.02, brow=1.25, frame=1.04), mats=mats))
    out.append(figure("SM_PE_Child_A", pose(haL=(0.20, -0.08, 0.90)), s=0.70, who=dict(sex="f", child=True, age=9, hair="tied", braid=0.22, turn=12, thin=0.9), mats=mats))
    out.append(figure("SM_PE_Child_B", pose(**BOWL_ARMS), s=0.62, who=dict(child=True, age=7, hair="shaggy", thin=0.9, feet="bare"), mats=mats))
    out.append(figure("SM_PE_Child_C", pose(haL=(0.09, -0.21, 1.10), elL=(0.21, -0.03, 1.13), head=(0, -0.05, 1.60)), s=0.55, who=dict(sex="f", child=True, age=5, hair="bob", turn=-20, thin=0.7), mats=mats))
    return out


def materials():
    out = []
    for n, c, r, m in zip(NAMES, ((0.56, 0.53, 0.48), (0.24, 0.13, 0.08), (0.02, 0.016, 0.014), (0.55, 0.36, 0.12), (0.55, 0.38, 0.14), (0.10, 0.085, 0.07), (0.43, 0.40, 0.35), (0.78, 0.76, 0.72), (0.55, 0.52, 0.48), (0.30, 0.29, 0.28), (1.0, 0.03, 0.01)),
                          (0.85, 0.55, 0.6, 0.45, 0.35, 0.8, 0.9, 0.55, 0.25, 0.75, 0.3), (0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0)):
        mt = bpy.data.materials.new(n)
        mt.use_nodes = True
        b = mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (*c, 1), r, m
        if n == "M_PE_Ember":
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*c, 1), 2.0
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
            o.location = ((i % 8) * 0.92 - 3.22, -(i // 8) * 1.75, 0)
            o.rotation_euler.z = math.radians(-26 + 10 * (i % 6))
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
        cam.location, cam.data.lens = (0, -11.6, 3.1), float(os.environ.get("LENS", 50))
        cam.rotation_euler = (Vector((0, -1.4, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        if os.environ.get("HEADS"):                                                       # each head, close
            for i, o in enumerate(objs):
                v = [q.co for q in o.data.vertices]
                hi = max(q.z for q in v)
                c = [q for q in v if q.z > hi - 0.2]
                c = sum(c, Vector()) / len(c)
                o.rotation_euler.z = math.radians((-75, 12, 50)[i % 3])
                c.rotate(o.rotation_euler)
                o.location = Vector(((i % 8) * 0.36 - 1.26, 0, -(i // 8) * 0.40 + 0.40)) - c
                b = bmesh.new()
                b.from_mesh(o.data)
                bmesh.ops.delete(b, geom=[q for q in b.verts if q.co.z < hi - 0.36], context="VERTS")
                b.to_mesh(o.data)
                b.free()
            bpy.data.objects["Plane"].hide_render = True
            cam.location, cam.data.lens = (0, -7, 0), 85
            cam.rotation_euler = (math.pi / 2, 0, 0)
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 24, True
        sc.render.resolution_x, sc.render.resolution_y = 1400, 700
        sc.render.filepath = os.path.join(DIR, "heads.png" if os.environ.get("HEADS") else "preview.png")
        bpy.ops.render.render(write_still=True)

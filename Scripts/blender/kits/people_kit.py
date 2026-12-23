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


def creases(me, Js, seed):
    """Folds in the cloth: slack rings where a sleeve or a trouser leg bunches, and drag lines across the back."""
    push = []
    for v in me.vertices:
        c = v.co
        J, sc = min(Js, key=lambda q: (c - q[0]["chest"]).length / q[1])
        if (c - J["head"]).length < 0.15 * sc or min((c - J["ha" + k]).length for k in "LR") < 0.07 * sc or min((c - J["to" + k].lerp(J["an" + k], 0.4)).length for k in "LR") < 0.11 * sc:
            push.append(0.0)
            continue
        joint = min((c - J[j]).length for j in ("elL", "elR", "knL", "knR", "anL", "anR", "pelvis")) / sc
        q = Vector((c.x * 6 + seed, c.y * 6, c.z * 19 + c.x * 7)) / sc
        a = 1 - 2 * abs(noise.noise(q))
        push.append((a - 0.55) * (0.020 if joint < 0.14 else 0.011) * sc)
    for v, d in zip(me.vertices, push):
        v.co += v.normal * d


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
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", 0.0125 * max(s, 0.75), True
    m = o.modifiers.new("smooth", "SMOOTH")
    m.factor, m.iterations = 0.5, 3
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    if not clean:
        creases(o.data, Js, sum(map(ord, name)))
    d = o.modifiers.new("thin", "DECIMATE")
    d.ratio = 0.17
    bpy.ops.object.modifier_apply(modifier="thin")
    me = o.data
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
                if (c - J["ha" + k]).length < 0.088 * sc and (c - J["el" + k]).length > (J["ha" + k] - J["el" + k]).length * 0.98:
                    f.material_index = SKIN
                if (c - J["to" + k].lerp(J["an" + k], 0.5)).length < 0.115 * sc and (c - J["an" + k]).z < 0.045 * sc:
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
        cam.location, cam.data.lens = (0, -10.2, 2.5), 48
        cam.rotation_euler = (Vector((0, -0.9, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 24, True
        sc.render.resolution_x, sc.render.resolution_y = 1400, 700
        sc.render.filepath = os.path.join(DIR, "preview.png")
        bpy.ops.render.render(write_still=True)

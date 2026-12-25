"""Other views of the queen's moving city, from the scene that marudhara_dune_shot.py builds and saves.

    python3 Scripts/blender/marudhara_dune_shot.py build             # once: the dunes, the city, the failing one
    python3 Scripts/blender/marudhara_views.py sand|street [--size 1939x811] [--samples 40] [--light|--places|--finish] [--cam s,off,z,look_s,look_off,horizon,fov]

With 15 GB of memory run it three times, --light, --places, --finish: the city is too full for all in one go.
A place is given along the city's own road: `s` metres ahead of its middle, `off` metres to its left, `z` above the sand.
Output: Renders/blender/world/marudhara/views/<view>.png (not in Git).
"""
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import marudhara_dune_shot as D  # noqa: E402

arg, log = D.arg, D.log
SRC = os.path.join(D.OUT, "dune_shot.blend")
OUT = os.path.join(D.OUT, "views")
VIEWS = {
    "sand": dict(cam=(-90, 590, 2.4), look=(-455, 0), horizon=0.165, fov=86.0, air=14000.0, gain=1.6, dust=2.2, thin=2),
    "street": dict(cam=(66, 0.6, 1.65), look=(-547, 0), horizon=0.27, fov=70.0, air=5200.0, gain=1.9, on_deck=True, thin=4, sun=(353.0, 49.0), fill=1.9),
}


def thin(bpy, name, k):
    """Keep every k-th row and column of a stretch of land: it was cut fine for a lens that stood somewhere else."""
    old = bpy.data.objects[name]
    me = old.data
    q = np.empty(4, np.int32)
    q[:] = [me.loops[i].vertex_index for i in range(4)]
    m = int(q[1])                                                                 # each face runs (0, next row, next row + 1, 1)
    n = len(me.vertices) // m
    get = lambda a, f: (lambda b: (a.foreach_get(f, b), b)[1])(np.empty(n * m * 3, np.float32)).reshape(n, m, 3)  # noqa: E731
    i, j = (np.unique(np.append(np.arange(0, z, k), z - 1)) for z in (n, m))
    P = get(me.vertices, "co")[np.ix_(i, j)]
    ed = get(me.attributes["ed"].data, "vector")[np.ix_(i, j)] if "ed" in me.attributes else None
    mat = me.materials[0]
    bpy.data.objects.remove(old)
    bpy.data.meshes.remove(me)
    D.sheet(name, P, mat, ed)


def walkers(bpy, D, V):
    """People on foot in front of us, going home: the only thing here that says how big the rest is."""
    import dressed as DR
    cast = DR.crowd("marudhara", os.path.join(D.OUT, "folk.blend"), None)
    for nd in bpy.data.materials["MAR_Sand"].node_tree.nodes:                    # from this low the wind's ripples are what the ground is
        if nd.type == "BUMP":
            nd.inputs["Distance"].default_value = 2.4
    r = np.random.default_rng(8)
    f, s = np.array([-math.sin(D.YAW), math.cos(D.YAW)]), np.array([math.cos(D.YAW), math.sin(D.YAW)])
    go = f * 0.80 + s * 0.60                                                    # they cross ahead of the lens, away and to the right
    for i, (w, u) in enumerate(((13.0, -7.6), (15.2, -6.7), (16.0, -4.9), (19.5, -3.0), (21.0, -1.2), (24.5, 0.8), (29.0, 4.6), (30.5, 6.6), (37.0, 10.0), (46.0, 15.5), (48.0, 18.0), (60.0, 24.0), (75.0, 34.0))):
        p = D.CAM[:2] + f * (w + 10.0) + s * u * 1.25
        z = float(D.ground(np.array([p[0]]), np.array([p[1]]))[0])
        DR.put(cast, ("walk", "stride", "walk", "haul", "walk", "stride")[i % 6], (*p, z - 0.04), math.degrees(math.atan2(go[1], go[0])) + 90 + r.normal(0, 9), r)


def avenue_things(bpy, path):
    """What the middle street of the third deck is like at walking height: old hull plate under blown sand, everybody's shade tied to everybody
    else's, water lines, tanks, carts, and the people the street is for."""
    import homes_make as M
    import king_kit as K
    import marudhara_homes as MH
    mats, mk = M.surfaces("MARV", sea=False), M.Maker(12)
    R = mk.r
    mk.patches("plate", lambda u, v: np.stack([v, u, 0.03 + 0 * u], -1), (-6, 60, -5.6, 5.6), [(0.30, 0.235, 0.17), (0.34, 0.28, 0.21), (0.25, 0.20, 0.155), (0.38, 0.30, 0.21)], 1.9, lift=0.02, thick=0.03, seam="rivet", res=0.5, jitter=0.03)
    q = np.stack(np.meshgrid(np.linspace(-4, 70, 260), np.linspace(-6.5, 6.5, 200), indexing="ij")[::-1], -1)
    f = K.fbm(np.concatenate([q / [1.6, 5.0], 0 * q[..., :1]], -1).reshape(-1, 3), 5, 4).reshape(q.shape[:2])
    e = np.clip((np.abs(q[..., 0] + 0.8 * np.sin(q[..., 1] * 0.23)) - 2.2) / 2.4, 0, 1)
    mk.grid("sand", np.concatenate([q, (-0.06 + 0.20 * f + 0.34 * e + 0.012 * np.sin(q[..., 1] * 26 + 5 * f + q[..., 0] * 3))[..., None]], -1), (0.60, 0.40, 0.24))
    for j, y in enumerate((11.5, 17.0, 23.5, 30.0, 38.0, 47.0, 57.0)):
        a_, b = np.array([-5.0, y, R.uniform(3.9, 5.2)]), np.array([5.0, y + R.uniform(-1, 1), R.uniform(3.9, 5.4)])
        wd, (t0, t1) = R.uniform(2.0, 3.4), ((0.0, 0.60), (0.42, 1.0), (0.1, 0.9))[j % 3]
        c = [a_ + (b - a_) * t0, a_ + (b - a_) * t1 + [0, 0.3, 0], a_ + (b - a_) * t1 + [0, wd, R.uniform(-0.4, 0.5)], a_ + (b - a_) * t0 + [0, wd * R.uniform(0.7, 1.1), R.uniform(-0.2, 0.7)]]
        MH.shade(mk, R, c, MH.pick(R, MH.CLOTHS), (np.array(MH.pick(R, MH.CLOTHS)), int(R.integers(5, 11))) if R.random() < 0.6 else None, 0.07, (4 * R.normal(), 5.0, 2.0), 2 + j % 2)
        for p, e_ in ((c[0], a_), (c[1], b), (c[2], b + [0, wd, 0]), (c[3], a_ + [0, wd, 0])):
            if np.linalg.norm(p - e_) > 0.3:
                mk.rope(p, e_ + [0, 0, 0.1], 0.04, 0.012)
            mk.pole((e_[0] + 0.25 * np.sign(e_[0]), e_[1], 0), e_ + [0, 0, 0.25], 0.05, (0.26, 0.19, 0.13), 0.008)
    for y in np.arange(9, 74, 3.4):
        mk.rope((-6.5, y, R.uniform(4.5, 9)), (6.5, y + R.uniform(-3, 3), R.uniform(4.5, 9)), R.uniform(0.3, 0.9), R.choice([0.012, 0.018, 0.030]), (0.075, 0.055, 0.042), 26)
    for y in np.arange(4.5, 56, 2.3):
        for s in (-1, 1):
            k, x = R.random(), s * (4.5 + R.uniform(-0.2, 0.5))
            if k < 0.30:
                MH.tank(mk, R, (x, y, 0.1), R.uniform(1.0, 1.6), R.uniform(0.34, 0.5))
            elif k < 0.75:
                for _ in range(int(R.integers(2, 6))):
                    MH.jar(mk, R, (x + R.normal(0, 0.35), y + R.normal(0, 0.6), 0.1), R.uniform(0.35, 0.75), MH.pick(R, [(0.27, 0.135, 0.080), (0.34, 0.225, 0.140), (0.10, 0.125, 0.130), (0.20, 0.095, 0.060)]))
            elif k < 0.85:
                MH.gear(mk, R, (x, y, 0.1), 0.5, 0.3)
    MH.cart(mk, R, (1.9, 15.5, 0.08), 82, (0, 0))
    MH.cart(mk, R, (-2.3, 29.0, 0.08), 95, (0, 0))
    mats["sand"] = mats["rough"]
    o = mk.build("avenue_things", mats)
    bpy.data.libraries.write(path, {o.data}, fake_user=True)


def avenue(bpy, D, V):
    """The street's own things, made beforehand in an empty scene (cloth can't be simulated with a whole city standing by), and its people."""
    import dressed as DR
    x, y, a = D.way(*V["cam"][:2])
    gone = []                                                                    # nothing tall stands between this street and the queen's spire
    for o in bpy.data.objects["city_Rich"].children:
        s, off = D.unway(np.array(o.location[0]), np.array(o.location[1]))
        if (-265 < s < -195 and abs(float(off)) < 24 or -136 < s < -90 and -26 < off < 9) and o.location[2] > 170 and not o.name.startswith("bigcity") and not (o.name.startswith("folk") and o.location[2] < D.CAM[2]):
            gone.append(o)
    bpy.data.batch_remove(gone)
    root = bpy.data.objects.new("avenue", None)
    bpy.context.scene.collection.objects.link(root)
    root.location, root.rotation_euler = (float(x), float(y), D.CAM[2] - V["cam"][2]), (0, 0, float(a) + math.pi / 2)
    with bpy.data.libraries.load(os.path.join(OUT, "street", "avenue.blend")) as (src, dst):
        dst.meshes = src.meshes[:]
    o = bpy.data.objects.new("avenue_things", dst.meshes[0])
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    cast = DR.crowd("marudhara", os.path.join(D.OUT, "folk.blend"), None)
    r = np.random.default_rng(21)
    folk = [("talk", -1.7, 7.6, 60), ("stand", -0.75, 8.2, -40), ("stride", 1.5, 10.2, 178), ("haul", 2.6, 14.0, 5), ("walk", 0.3, 12.8, 181), ("walk", -2.6, 13.4, 3), ("talk", 3.3, 9.6, -80), ("crouch", -3.6, 10.6, 95)]
    folk += [(str(r.choice(["walk", "stride", "walk", "haul", "talk", "stand"])), r.normal(0, 1.9), y, r.choice([0, 180]) + r.normal(0, 14)) for y in 16 + 90 * r.random(95) ** 1.3]
    for pose, x, y, yaw in folk:
        DR.put(cast, pose, (x, y, 0.07), yaw, r).parent = root


EXTRA = {"sand": walkers, "street": avenue}


def main(view):
    import bpy
    V = dict(VIEWS[view])
    if "--cam" in sys.argv:
        q = [float(x) for x in arg("--cam").split(",")]
        V.update(cam=q[:3], look=q[3:5], horizon=q[5], fov=q[6])
    x, y, _ = D.way(*V["cam"][:2])
    lx, ly, _ = D.way(*V["look"])
    base = float(D.ground(np.array([x]), np.array([y]))[0])
    D.CAM[:] = (x, y, base + V["cam"][2])
    D.YAW, D.HFOV, D.HORIZON = math.atan2(-(lx - x), ly - y), V["fov"], V["horizon"]
    D.LOOK.update(haze=V["air"], gain=V["gain"], dust=V.get("dust", 1.0))
    if V.get("sun"):                                                             # the city turns, so its streets get the sun from any side
        e, a = math.radians(V["sun"][1]), math.radians(V["sun"][0])
        D.SUN[:] = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
    D.LOOK["sky"] *= V.get("fill", 1.0)
    w, h = arg("--size", "1939x811").split("x")
    out = os.path.join(OUT, view)
    os.makedirs(out, exist_ok=True)
    noise = os.path.join(D.OUT, "sand_noise.npy")
    if os.path.exists(noise) and not os.path.exists(os.path.join(out, "sand_noise.npy")):
        shutil.copy(noise, out)
    if "--finish" not in sys.argv:
        av = os.path.join(out, "avenue.blend")
        if view == "street" and not os.path.exists(av):
            import fh_common as fh
            fh.reset_scene()
            avenue_things(bpy, av)
            log("the street's own things")
            if "--things" in sys.argv:
                return
        bpy.ops.wm.open_mainfile(filepath=SRC)
        log("open", len(bpy.data.objects))
        old = bpy.data.objects["plain"]
        mat = old.data.materials[0]
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(bpy.data.meshes["plain"])
        for nm in ("lee0", "windward0", "road"):
            if V.get("thin", 1) > 1 and (nm != "road" or view == "street"):
                thin(bpy, nm, V["thin"])
        D.flat_sand(1.0 if V["cam"][2] < 20 else 0.4, mat)
        eye = os.path.join(out, "eye.txt")
        if V.get("on_deck") and os.path.exists(eye) and "--cam" not in sys.argv:
            D.CAM[2] = float(open(eye).read())
        elif V.get("on_deck"):                                                   # z was given above the deck, wherever that is
            from mathutils import Vector
            dg, o = bpy.context.evaluated_depsgraph_get(), Vector((float(x), float(y), 420.0))
            while True:
                ok, p, _, _, ob, _ = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)), distance=400)
                if not ok or ob.name.startswith("bigcity"):
                    break
                o = p - Vector((0, 0, 0.05))
            D.CAM[2] = p.z + V["cam"][2]
            open(eye, "w").write(str(D.CAM[2]))
            log("deck at", round(p.z, 1))
        if V.get("sun"):
            bpy.data.objects.remove(bpy.data.objects["sun"])
            D.light()
        if view in EXTRA:
            EXTRA[view](bpy, D, V)
        import jaladhi_water_shot as W
        W.OUT, W.camera = out, lambda half, w_, h_: D.camera(w_, h_)
        W.render("dune", load=False)
        if "--light" in sys.argv or "--places" in sys.argv:
            return
    if V.get("on_deck"):
        D.CAM[2] = float(open(os.path.join(out, "eye.txt")).read())
    D.OUT = out
    if "--out" not in sys.argv:
        sys.argv += ["--out", os.path.join(OUT, view + ".png")]
    D.finish()


if __name__ == "__main__":
    main(sys.argv[1])

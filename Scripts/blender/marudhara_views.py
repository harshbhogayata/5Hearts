"""Other views of the queen's moving city, from the scene that marudhara_dune_shot.py builds and saves.

    python3 Scripts/blender/marudhara_dune_shot.py build             # once: the dunes, the city, the failing one
    python3 Scripts/blender/marudhara_views.py sand|street|poor [--size 1939x811] [--samples 40] [--finish] [--cam s,off,z,look_s,look_off,horizon,fov]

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
    "sand": dict(cam=(-60, 690, 2.2), look=(-470, 0), horizon=0.13, fov=78.0, air=14000.0, gain=1.65),
    "street": dict(cam=(-300, 243, 151.7), look=(-420, 236), horizon=0.33, fov=76.0, air=9000.0, gain=1.9),
}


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
    D.LOOK.update(haze=V["air"], gain=V["gain"])
    w, h = arg("--size", "1939x811").split("x")
    out = os.path.join(OUT, view)
    os.makedirs(out, exist_ok=True)
    noise = os.path.join(D.OUT, "sand_noise.npy")
    if os.path.exists(noise) and not os.path.exists(os.path.join(out, "sand_noise.npy")):
        shutil.copy(noise, out)
    if "--finish" not in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=SRC)
        log("open", len(bpy.data.objects))
        old = bpy.data.objects["plain"]
        mat = old.data.materials[0]
        bpy.data.objects.remove(old)
        D.flat_sand(1.0 if V["cam"][2] < 20 else 0.4, mat)
        import jaladhi_water_shot as W
        W.OUT, W.camera = out, lambda half, w_, h_: D.camera(w_, h_)
        W.render("dune", load=False)
    D.OUT = out
    if "--out" not in sys.argv:
        sys.argv += ["--out", os.path.join(OUT, view + ".png")]
    D.finish()


if __name__ == "__main__":
    main(sys.argv[1])

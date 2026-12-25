"""Makes kits/data/king_base.npz, the three stone kings' bodies before posing and carving, and kits/data/folk_base.npz, the
bodies of Neela, Varun, and a woman and a man of the town.

The anatomy starts from MakeHuman's base body and its shape targets, which their makers released under CC0
(public domain: free to use, change and sell, no credit needed). Only this script needs the source files:

    git clone --depth 1 https://github.com/makehumancommunity/mpfb2 <folder>
    python3 Scripts/blender/kits/king_base.py <folder>/src/mpfb/data

king_kit.py and jaladhi_folk.py read the saved files, so nobody has to run this again unless a face or a build changes.
Saved space: metres for a 1.0-tall body, facing -Y, Z up, feet at 0.
"""
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "king_base.npz")
FOLK_OUT = os.path.join(HERE, "data", "folk_base.npz")

# who they are: three god-kings of one line. Ages, builds and faces differ; the calm is the same.
RACE = {"caucasian": 0.55, "african": 0.25, "asian": 0.20}
COMMON = {
    "torso/torso-vshape-incr": 0.8, "torso/torso-scale-horiz-incr": 0.6, "torso/torso-scale-depth-incr": 0.5, "torso/measure-shoulder-dist-incr": 0.6, "neck/measure-neck-circ-incr": 0.9,
    "nose/nose-scale-vert-incr": 0.35, "nose/nose-hump-incr": 0.35, "nose/nose-width1-incr": 0.3,
    "chin/chin-width-incr": 0.6, "chin/chin-prominent-incr": 0.45, "head/head-rectangular": 0.45, "chin/chin-bones-incr": 0.6,
    "ears/l-ear-lobe-incr": 1.0, "ears/r-ear-lobe-incr": 1.0, "ears/l-ear-scale-vert-incr": 0.7, "ears/r-ear-scale-vert-incr": 0.7,
    "eyes/l-eye-scale-incr": 0.6, "eyes/r-eye-scale-incr": 0.6,
    "mouth/mouth-lowerlip-volume-incr": 0.6, "mouth/mouth-upperlip-volume-incr": 0.5, "mouth/mouth-scale-horiz-incr": 0.25,
    "mouth/mouth-cupidsbow-incr": 0.5,
    "expression/units/caucasian/eye-left-closure": 0.62, "expression/units/caucasian/eye-right-closure": 0.62,
}
KINGS = {
    "king1_east": dict(old=0.5, muscle=1.0, weight=0.72, extra={
        "head/head-square": 0.4, "cheek/l-cheek-bones-incr": 0.5, "cheek/r-cheek-bones-incr": 0.5,
        "nose/nose-scale-horiz-incr": 0.35, "eyebrows/eyebrows-trans-down": 0.4, "chin/chin-jaw-drop-incr": 0.3}),
    "king2_middle": dict(old=0.25, muscle=1.0, weight=0.68, extra={
        "head/head-oval": 0.5, "nose/nose-greek-incr": 0.35, "mouth/mouth-angles-up": 0.25}),
    "king3_west": dict(old=0.35, muscle=1.0, weight=0.58, extra={
        "head/head-invertedtriangular": 0.3, "cheek/l-cheek-bones-incr": 0.8, "cheek/r-cheek-bones-incr": 0.8,
        "cheek/l-cheek-volume-decr": 0.4, "cheek/r-cheek-volume-decr": 0.4, "nose/nose-scale-depth-incr": 0.4}),
}
FOLK = {  # sex, and how much of each age, muscle and weight
    "neela": dict(sex="female", ages={"young": 0.86, "old": 0.14}, muscle=0.66, weight=0.34, extra={
        "nose/nose-hump-incr": 0.2, "eyebrows/eyebrows-trans-down": 0.25, "head/head-oval": 0.4, "mouth/mouth-scale-horiz-incr": 0.3,
        "eyes/l-eye-scale-incr": 0.35, "eyes/r-eye-scale-incr": 0.35, "torso/measure-shoulder-dist-incr": 0.35}),
    "varun": dict(sex="male", ages={"child": 1.0}, muscle=0.5, weight=0.22, extra={"eyes/l-eye-scale-incr": 0.3, "eyes/r-eye-scale-incr": 0.3}),
    "woman": dict(sex="female", ages={"young": 0.7, "old": 0.3}, muscle=0.55, weight=0.52, extra={"nose/nose-width1-incr": 0.3}),
    "man": dict(sex="male", ages={"young": 0.7, "old": 0.3}, muscle=0.62, weight=0.42, extra={"nose/nose-width1-incr": 0.3, "chin/chin-width-incr": 0.3}),
}


def read_obj(path):
    verts, faces, groups, g = [], [], [], ""
    for line in open(path):
        if line.startswith("v "):
            verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("g "):
            g = line.split(None, 1)[1].strip()
        elif line.startswith("f "):
            faces.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
            groups.append(g)
    return np.array(verts), faces, groups


def main(data):
    base, faces, groups = read_obj(os.path.join(data, "3dobjs", "base.obj"))

    def target(name):
        d = np.zeros_like(base)
        with gzip.open(os.path.join(data, "targets", name + ".target.gz"), "rt") as f:
            for line in f:
                if line.strip() and line[0] != "#":
                    i, x, y, z = line.split()
                    d[int(i)] += (float(x), float(y), float(z))
        return d

    rig = json.load(open(os.path.join(data, "rigs", "standard", "rig.default.json")))
    bones = rig.get("bones", rig)
    weights = json.load(open(os.path.join(data, "rigs", "standard", "weights.default.json")))["weights"]

    body_f = [f for f, g in zip(faces, groups) if g in ("body", "helper-l-eye", "helper-r-eye")]
    used = np.unique(np.concatenate([np.array(f) for f in body_f]))
    remap = -np.ones(len(base), int)
    remap[used] = np.arange(len(used))
    quads = np.array([[remap[i] for i in (f if len(f) == 4 else f + [f[-1]])] for f in body_f])
    cubes = {g: np.unique(np.concatenate([np.array(f) for f, gg in zip(faces, groups) if gg == g]))
             for g in set(groups) if g.startswith("joint-")}
    names = sorted(bones)
    W = np.zeros((len(base), len(names)), np.float32)
    for j, n in enumerate(names):
        for i, w in weights.get(n, []):
            W[i, j] = w
    # eyes ride with the head
    for g in ("helper-l-eye", "helper-r-eye"):
        idx = np.unique(np.concatenate([np.array(f) for f, gg in zip(faces, groups) if gg == g]))
        W[idx] = 0
        W[idx, names.index("head")] = 1
    W = W[used]
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)

    out = {"quads": quads.astype(np.int32), "bones": np.array(names)}
    top = np.argsort(-W, axis=1)[:, :4]
    out["w_idx"] = top.astype(np.int16)
    w4 = np.take_along_axis(W, top, 1)
    out["w_val"] = (w4 / w4.sum(1, keepdims=True)).astype(np.float32)

    def joint(v, spec):
        c = spec.get("cube_name")
        if c in cubes:
            return v[cubes[c]].mean(0)
        idx = spec.get("vertex_indices") or ([spec["vertex_index"]] if "vertex_index" in spec else None)
        return v[idx].mean(0) if idx else np.array(spec["default_position"])[[0, 2, 1]] * (1, 1, -1) * 10

    def build(out, k, sex, ages, muscle, weight, shapes):
        v = base.copy()
        for r, rw in RACE.items():
            for a, aw in ages.items():
                v += target(f"macrodetails/{r}-{sex}-{a}") * rw * aw
        for a, aw in ages.items():
            for m, mw in (("maxmuscle", max(0, muscle - 0.5) * 2 if sex_scale else muscle), ("averagemuscle", 1 - abs(muscle - 0.5) * 2 if sex_scale else 1 - muscle)):
                for w, ww in (("averageweight", 1 - abs(weight - 0.5) * 2), ("maxweight", max(0, weight - 0.5) * 2), ("minweight", max(0, 0.5 - weight) * 2)):
                    if aw * mw * ww > 0:
                        v += target(f"macrodetails/universal-{sex}-{a}-{m}-{w}") * aw * mw * ww
                        v += target(f"macrodetails/proportions/{sex}-{a}-{m}-{w}-idealproportions") * aw * mw * ww * 0.8
        for n, w in shapes.items():
            v += target(n) * w
        body = v[used]
        lo, hi = body[:, 1].min(), body[:, 1].max()
        s = 1.0 / (hi - lo)
        to = lambda q: np.stack([q[..., 0], -q[..., 2], q[..., 1] - lo], -1) * s  # noqa: E731
        out[k + "_v"] = to(body).astype(np.float32)
        out[k + "_head"] = to(np.array([joint(v, bones[n]["head"]) for n in names])).astype(np.float32)
        out[k + "_tail"] = to(np.array([joint(v, bones[n]["tail"]) for n in names])).astype(np.float32)

    folk = dict(out)
    sex_scale = False
    for k, p in KINGS.items():
        build(out, k, "male", {"young": 1 - p["old"], "old": p["old"]}, p["muscle"], p["weight"], {**COMMON, **p["extra"]})
    sex_scale = True  # ordinary people: 0.5 is an average build
    for k, p in FOLK.items():
        build(folk, k, p["sex"], p["ages"], p["muscle"], p["weight"], p["extra"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for path, d in ((OUT, out), (FOLK_OUT, folk)):
        np.savez_compressed(path, **d)
        print(path, os.path.getsize(path) // 1024, "KB", quads.shape, len(used))


if __name__ == "__main__":
    main(sys.argv[1])

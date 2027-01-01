"""Spend detail where the camera sees it (Docs/build/jaladhi-harbour-plan.md, section 6).

Every heavy model in a scene gets a few lighter copies, made once. For each picture, every placed thing is then given the lightest copy
whose edges are still smaller on screen than a pixel or two from that camera. A home under the lens keeps every plank; the same home on a
crown a kilometre off is a few hundred faces. The rule is one number, how many pixels an edge may cover, so it holds at any lens, picture
size or distance, and the same distances can be carried into Unreal.

    import detail
    detail.make(log)                       # once, after a scene is built: lighter copies of every mesh worth it
    detail.fit(camera, width_px, log)      # before each render: choose a copy for every object
    detail.fit(camera, width_px, log, faces=6e6)    # the same, but never more faces than this machine can hold

Without this the bigger Jaladhi (12.7 million points) needs more than 8 GB just to start a render.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

STEPS = (0.30, 0.09, 0.027, 0.008)    # each copy keeps this share of the faces of the full model
STALL = 0.6                           # a copy that kept more than this share of the copy before it: the tool could go no further
TORN = 0.55                           # a copy with less than this share of the full model's surface has lost parts of it
FINER = 2.5                           # named characters are held this many times finer than the town: a face is looked at, a roof is not
WORTH = 2500                          # models lighter than this many faces are left alone
LEAST = 350                           # and no copy goes below this
EDGE_PX = 2.0                         # the widest an edge may be on screen, in pixels, inside the frame
OUTSIDE = 5.0                         # things outside the frame only throw shadows and reflections: this many times coarser is enough


def edge(me):
    """The usual length of an edge of this mesh, in metres."""
    n = len(me.polygons)
    if not n:
        return 0.0
    a = np.empty(n, np.float32)
    me.polygons.foreach_get("area", a)
    return float(math.sqrt(max(a.sum(), 1e-9) / n))


def make(log=print, skip=("sea", "gobo", "smoke")):
    """Lighter copies of every mesh worth it. A mesh remembers its copies by name, in order, in me['lighter']."""
    scene = bpy.context.scene
    todo = [m for m in bpy.data.meshes if len(m.polygons) >= WORTH and "lighter" not in m and "full" not in m and not m.name.startswith(skip)]
    made = saved = 0
    for me in todo:
        names, src, faces = [], me, len(me.polygons)
        me["edge"] = edge(me)
        for k, share in enumerate(STEPS):
            want = int(faces * share)
            if want < LEAST:
                break
            ob = bpy.data.objects.new("detail_tmp", src)
            scene.collection.objects.link(ob)
            md = ob.modifiers.new("d", "DECIMATE")
            md.ratio = min(1.0, want / max(1, len(src.polygons)))
            new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(ob)
            # a model of many thin shells (a dressed figure) cannot be taken below a few thousand faces: the tool stalls and tears it
            # into shards. Such a copy is worse than none, so the ladder ends at the last good one.
            if len(new.polygons) > STALL * len(src.polygons) or _area(new) < TORN * _area(me):
                bpy.data.meshes.remove(new)
                break
            new.name = f"{me.name}~{k + 1}"
            new.use_fake_user = True
            new["full"], new["edge"] = me.name, edge(new)
            names.append(new.name)
            src = new
            made += 1
            saved += faces - len(new.polygons)
        if names:
            me["lighter"] = names
    log("lighter copies", made, "of", len(todo), "meshes")


def _area(me):
    n = len(me.polygons)
    a = np.empty(n, np.float32)
    me.polygons.foreach_get("area", a)
    return float(a.sum())


def _ladder(full, seen):
    """A model's copies from full to lightest, ending before any copy the tool stalled on or tore (see make): files built before that
    check was made still hold such copies."""
    if full.name not in seen:
        out = [full]
        whole = full["edge"] ** 2 * len(full.polygons)
        for n in full["lighter"]:
            m = bpy.data.meshes.get(n)
            if m is None or len(m.polygons) > STALL * len(out[-1].polygons) or m["edge"] ** 2 * len(m.polygons) < TORN * whole:
                break
            out.append(m)
        seen[full.name] = out
    return seen[full.name]


def _box(ob):
    c = np.array([ob.matrix_world @ Vector(b) for b in ob.bound_box])
    return c.min(0), c.max(0)


def fit(cam, width, log=print, px=EDGE_PX, keep=(), drop=True, faces=None, fine=("char_",)):
    """Give every object the lightest copy of its mesh that still holds up from this camera. keep: name beginnings always left whole.
    fine: name beginnings held FINER times finer than the rest (the named characters).
    drop: forget every copy no object uses afterwards, so a render starts with only what it needs in memory (don't save the file after).
    faces: the most faces the machine can hold for one picture. If the scene is over it at `px`, the rule is loosened a step at a time,
    evenly for everything, until it fits: a wide lens over the whole town on a small machine gets edges of three pixels instead of two."""
    bpy.context.view_layer.update()                        # objects placed a moment ago have no place in the world until this
    seen = {}
    for _ in range(14):
        count = _choose(cam, width, px, keep, fine, seen)
        used = sum(len(m.polygons) for m in {o.data.name: o.data for o in bpy.data.objects if o.type == "MESH"}.values())
        if not faces or used <= faces:
            break
        px *= 1.18
    if drop:
        for m in [m for m in bpy.data.meshes if m.users - int(m.use_fake_user) <= 0 and ("lighter" in m or "full" in m)]:
            bpy.data.meshes.remove(m)
    log("detail fitted: objects by copy", dict(sorted(count.items())), "unique faces in use", f"{used:,}", "edge limit in pixels", round(px, 2))
    return count


def _choose(cam, width, px, keep, fine, seen):
    eye = np.array(cam.matrix_world.translation)
    R = np.array(cam.matrix_world.to_3x3())
    right, up, fwd = R[:, 0], R[:, 1], -R[:, 2]
    th = math.tan(cam.data.angle / 2)
    tv = th * bpy.context.scene.render.resolution_y / max(1, bpy.context.scene.render.resolution_x)
    f = width / (2 * th)                                   # pixels for one metre, one metre away
    sx, sy = cam.data.shift_x * 2 * th, cam.data.shift_y * 2 * th
    count = {}
    for ob in bpy.data.objects:
        me = ob.data if ob.type == "MESH" else None
        if me is None:
            continue
        full = bpy.data.meshes.get(me["full"]) if "full" in me else me
        if full is None or "lighter" not in full:
            continue
        ladder = _ladder(full, seen)
        lo, hi = _box(ob) if ob.data is full else _box_of(ob, full)
        near = np.clip(eye, lo, hi)                        # the nearest point of its box
        d = max(float(np.linalg.norm(near - eye)), 0.5)
        v = (lo + hi) / 2 - eye
        rad = float(np.linalg.norm(hi - lo)) / 2
        z = float(v @ fwd)
        inside = z > -rad and abs(float(v @ right) - sx * z) < th * max(z, 0) + rad * 1.5 and abs(float(v @ up) - sy * z) < tv * max(z, 0) + rad * 1.5
        s = float(np.mean(np.abs(ob.matrix_world.to_scale())))
        limit = px * (1.0 if inside else OUTSIDE) / (FINER if fine and ob.name.startswith(tuple(fine)) else 1.0)
        pick = ladder[0]
        if not (keep and ob.name.startswith(tuple(keep))):
            for m in ladder[1:]:                           # from full toward lightest, stopping at the first copy that is too coarse
                if m["edge"] * s * f / d > limit:
                    break
                pick = m
        if ob.data is not pick:
            ob.data = pick
        k = ladder.index(pick)
        count[k] = count.get(k, 0) + 1
    return count


def _box_of(ob, full):
    c = np.array([ob.matrix_world @ Vector(v) for v in _corners(full)])
    return c.min(0), c.max(0)


_CORNERS = {}


def _corners(me):
    if me.name not in _CORNERS:
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        lo, hi = v.min(0), v.max(0)
        _CORNERS[me.name] = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return _CORNERS[me.name]

"""One street of Jaladhi, close up: a water lane under the eastern king, between two rows of homes built from what the sea gave back.

This is the proof for the new homes (kits/jaladhi_homes.py), before the crowns and the shore towns are filled with them.
Target: Docs/references/chapters-01-02/Refs/04-Neelas-House-Exterior-From-Water.jpg and Refs/34 (the wreck-hull harbour).

    python3 Scripts/blender/jaladhi_lane.py build
    python3 Scripts/blender/jaladhi_lane.py render [--size 1358x568] [--samples 48]
    python3 Scripts/blender/jaladhi_lane.py finish [--out street.png]

Output: Renders/blender/world/jaladhi/street/ (not in Git).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "kits")]
import jaladhi_water_shot as WS  # noqa: E402
import ocean as O  # noqa: E402

arg, log = WS.arg, WS.log
OUT = WS.OUT = os.path.join(WS.OUT, "street")
WS.CAM = np.array([402.0, -500.0, 0.0])
WS.TURN, WS.HFOV = -7.0, 70.0
WS.SUN = dict(elevation=19.0, azimuth=118.0)     # an hour up, over the right shoulder: the left row in full light, the right row in shade with its lamps on
WS.EYE["above"], WS.HORIZON["above"] = 2.6, 0.31
AT = WS.CAM.copy()


def build():
    import bpy
    import dressed as DR
    import fh_common as fh
    import homes_make as M
    import jaladhi_city as C
    import jaladhi_homes as JH
    import jaladhi_look as L
    import jaladhi_town as T
    import king_hands as KH
    from mathutils import Matrix
    fh.reset_scene()
    kobs, kinfo = KH.build(fh.collection("kings"), L.sea_stone(tone=1.2), kings=("king1_east",), levels=int(arg("--levels", 2)))
    log("king")
    mats = M.surfaces("JAL")
    cast = DR.crowd("jaladhi", os.path.join(WS.OUT, "..", "folk.blend"), mats)
    log("people", len(cast))
    town = fh.collection("street")
    r = np.random.default_rng(int(arg("--seed", 5)))
    world = Matrix.Translation(AT.tolist())
    lib = {}

    def home(kind, seed, p, yaw, lean=(0, 0), s=1.0):
        if (kind, seed) not in lib:
            mk, info = JH.KINDS[kind](seed)
            o = mk.build(f"{kind}{seed}", mats, town)
            lib[kind, seed] = o.data, info
            bpy.data.objects.remove(o)
        me, info = lib[kind, seed]
        o = bpy.data.objects.new(kind, me)
        town.objects.link(o)
        o.matrix_world = world @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(lean[0]), 4, "X") @ Matrix.Rotation(math.radians(lean[1]), 4, "Y") @ Matrix.Diagonal((-s if kind == "upturned" and yaw > 0 else s, s, s, 1))     # bows, and their eyes, toward whoever comes up the lane
        return info

    mk = M.Maker(3)                               # everything that ties the homes together, in the lane's own space
    face = {-1: 90, 1: -90}

    def folk(p, yaw, poses):
        return DR.put(cast, r.choice(poses), AT + np.asarray(p, float), yaw, r, town)
    # what stands where: side, distance up the lane, height, how far back from the water's edge, kind, seed, turn, lean
    rows = [
        (-1, 13.2, 1.00, 3.1, "barrel", 7, -36, (0, 1)), (-1, 20.6, 1.1, 3.0, "upturned", 4, -30, (0, -2)), (-1, 27.4, 1.5, 2.6, "boiler", 21, -20, (2, 2)),
        (-1, 33.0, 1.2, 2.8, "bowtower", 3, -30, (0, -2)), (-1, 39.5, 1.0, 3.0, "bigring", 22, -48, (0, 0)), (-1, 46.5, 0.9, 2.8, "ribs", 8, -30, (0, 0)), (-1, 54, 1.3, 2.4, "crooked", 5, -10, (0, 1)), (-1, 61, 1.0, 2.6, "wheelhouse", 9, -20, (0, 0)), (-1, 68, 1.2, 2.6, "crooked", 6, 0, (0, 2)),
        (-1, 15.4, 4.5, 6.0, "bowtower", 3, -34, (0, 3)), (-1, 23.4, 5.3, 5.0, "wheelhouse", 9, -28, (0, -3)), (-1, 29.4, 4.6, 4.8, "ribs", 8, -20, (0, 3)), (-1, 37.0, 6.6, 4.8, "bell", 6, -30, (0, 0)), (-1, 43.5, 6.2, 5.0, "upturned", 14, -34, (0, 3)), (-1, 50, 5.4, 4.6, "barrel", 17, -28, (0, 0)), (-1, 58, 5.6, 5.0, "bowtower", 23, -10, (0, 0)),
        (-1, 20.0, 9.2, 9.0, "bowtower", 23, -26, (0, 3)), (-1, 27.0, 9.0, 8.6, "upturned", 34, -36, (0, 2)), (-1, 35.5, 11.0, 8.8, "crooked", 35, -20, (0, -2)), (-1, 44, 10.4, 9.0, "wheelhouse", 39, -20, (0, 0)), (-1, 52, 10.5, 9.0, "boiler", 41, 0, (0, 0)),
        (1, 15.0, 1.2, 3.0, "barrel", 57, 34, (0, -1)), (1, 21.8, 0.9, 2.9, "bigring", 24, 46, (0, 0)), (1, 28.6, 1.35, 2.6, "bowtower", 27, 24, (0, 3)), (1, 34.6, 1.0, 2.9, "barrel", 47, 30, (0, 0)), (1, 41.4, 1.5, 2.6, "boiler", 51, 20, (0, -2)), (1, 48, 0.9, 2.9, "upturned", 54, 34, (0, 0)), (1, 56, 1.2, 2.5, "crooked", 55, 10, (0, 2)), (1, 63, 1.2, 2.7, "ribs", 48, 20, (0, 0)),
        (1, 17.4, 4.9, 6.2, "wheelhouse", 49, 30, (0, 2)), (1, 25.4, 5.9, 5.2, "upturned", 44, 36, (0, -3)), (1, 33.0, 5.2, 5.0, "crooked", 25, 18, (0, -1)), (1, 39.8, 5.0, 4.8, "bell", 56, 20, (0, 0)), (1, 47, 4.6, 5.0, "barrel", 57, 26, (0, 0)), (1, 55, 6.6, 5.0, "ribs", 8, 20, (0, 0)),
        (1, 28.5, 10.0, 9.0, "crooked", 6, 20, (0, 2)), (1, 37, 9.8, 8.8, "bowtower", 23, 20, (0, 0)), (1, 45, 9.6, 9.0, "upturned", 4, 30, (0, 0))]
    edge = lambda sd, y: sd * (4.9 + 0.7 * math.sin(y * 0.21 + sd) + 0.35 * math.sin(y * 0.6)) + (0.0 if y < 40 else 0.004 * (y - 40) ** 2)  # noqa: E731
    for i, (sd, y, z, back, kind, seed, turn, lean) in enumerate(rows):
        x = edge(sd, y) + sd * back
        inf = home(kind, seed, (x + sd * 0.4, y, z), face[sd] + turn, lean)
        w, d = inf["r"]
        w = min(w, 4.0) if z < 2 else min(w, 3.2) * 0.86
        ground = z < 2
        lo, hi = y - w - 0.5, y + w + 0.5
        # its landing: boards run toward the water. The deck routine lays them along y, so turn it a quarter
        front = back - 0.25 if ground else d + 0.75
        with mk.at(M.move(x, y, 0), M.rot(M.UP, face[sd])):
            JH.deck(mk, mk.r, lo - y, hi - y, -front, d + 0.7, z, mk.r.normal(0, 0.012), posts=0)
            n = max(2, int((hi - lo) / 2.6) + 1) if ground else 2
            down = -1.6 if ground or i % 3 == 0 else None
            for u in np.linspace(lo - y + 0.3, hi - y - 0.3, n):
                for v in (-front + 0.2, d + 0.4):
                    a = np.array([u + mk.r.normal(0, 0.22), v + mk.r.normal(0, 0.2), down if down is not None else z - 4.4])
                    P = mk.pole(a, (u, v, z - 0.03), 0.12 if ground else 0.10, JH.pick(mk.r, JH.WOODS), 0.014, n=9 if y < 40 else 6)
                    if ground and v < 0 and y < 36:
                        JH.crust(mk, mk.r, P, 0.13)
                if not ground:   # knee braces
                    mk.pole((u, -front + 0.2, z - 1.3), (u + 0.9 * mk.r.choice([-1, 1]), -front + 0.2, z - 0.14), 0.05, JH.pick(mk.r, JH.WOODS), 0.01, lash=False)
            if not ground:       # a rope rail with things hung over it
                q = [np.array([u, -front + 0.12, z]) for u in np.linspace(lo - y + 0.2, hi - y - 0.2, 4)]
                for a in q:
                    mk.pole(a - [0, 0, 0.1], a + [0, 0, 0.98], 0.035, JH.pick(mk.r, JH.WOODS), 0.02, lash=False, n=6)
                for h in (0.5, 0.92):
                    for a, b in zip(q[:-1], q[1:]):
                        mk.rope(a + [0, 0, h], b + [0, 0, h], 0.06, 0.016)
                k = mk.r.integers(3)
                if mk.r.random() < 0.7:
                    mk.hang(q[k] + [0.1, -0.03, 0.92], q[k] * 0.35 + q[k + 1] * 0.65 + [0, -0.03, 0.92 * 0.0 + 0.92], mk.r.uniform(0.5, 1.1), JH.pick(mk.r, JH.CLOTHS), folds=3)
            if ground and y < 45:
                for _ in range(3):
                    u, v = mk.r.uniform(lo - y + 0.4, hi - y - 0.4), mk.r.uniform(-front + 0.35, -front + 0.8)
                    JH.basket(mk, mk.r, (u, v, z + 0.03), mk.r.uniform(0.18, 0.27)) if mk.r.random() < 0.5 else JH.jar(mk, mk.r, (u, v, z + 0.03), mk.r.uniform(0.4, 0.7))
                u = mk.r.uniform(-0.4, 0.4) * (hi - lo)
                mk.ladder((u, -front - 0.45, -1.2), (u, -front + 0.02, z + 0.55), 0.5)
                for _ in range(1):
                    JH.floats(mk, mk.r, (mk.r.uniform(lo - y, hi - y), -front - 0.02, z + 0.05), 4, 0.085)
        if y < 60 and mk.r.random() < 0.75:
            yy = y + mk.r.uniform(-w * 0.7, w * 0.7)
            folk((x - sd * (front - 0.40), yy, z + 0.02), (90 if sd < 0 else -90) + mk.r.uniform(-60, 60), ("stand", "talk", "sit", "crouch", "shade", "talk") if ground else ("stand", "shade", "sit"))
    # ladders from one home's landing to the next one's
    for sd, y, z0, z1 in ((-1, 16.9, 1.15, 4.6), (-1, 22.6, 1.2, 5.2), (-1, 25.0, 5.0, 7.9), (-1, 31.5, 1.0, 6.4), (1, 21.6, 0.9, 5.4), (1, 29.6, 1.3, 6.1), (-1, 39, 1.4, 8.3), (-1, 19.2, 4.9, 9.0)):
        x = edge(sd, y) + sd * (0.35 if z0 < 3 else 2.6)
        mk.ladder((x, y, z0), (x + sd * 0.9, y + 0.5, z1 + 0.7), 0.5, r=0.042)
    # over the water: a rope bridge, washing, lantern fish for the festival
    for y, z, dz in ((27.5, 7.9, -1.6), (45, 8.2, 0.4)):
        a, b = np.array([edge(-1, y) - 3.6, y, z]), np.array([edge(1, y) + 3.6, y + 1.5, z + dz])
        t = np.linspace(0, 1, 60)
        P = a + (b - a) * t[:, None] - M.UP * (4 * 0.9 * t * (1 - t))[:, None]
        for q in P[1:-1]:
            mk.plank("wood", q + [0.0, -0.48, 0], q + [0.0, 0.48, mk.r.normal(0, 0.02)], 0.17, 0.035, mk.vary(JH.pick(mk.r, JH.WOODS)))
        for o in (-0.5, 0.5):
            mk.tube("rope", P + [0, o, 0], 0.025, (0.38, 0.27, 0.15), 6)
            mk.tube("rope", P + [0, o * 1.15, 0.95], 0.02, (0.38, 0.27, 0.15), 6)
            for q in P[::4]:
                mk.tube("rope", [q + [0, o, 0], q + [0, o * 1.15, 0.95]], 0.01, (0.38, 0.27, 0.15), 4)
        folk(P[24] + [0, 0, 0.02], 95, ("walk",))
        folk(P[36] + [0, 0, 0.02], -85, ("haul",))
    for sd, y0, x0, z0, y1, x1, z1 in ((-1, 16.5, 1.2, 4.6, 23.0, 0.6, 5.9), (1, 17.0, 1.4, 5.0, 25.0, 0.9, 5.6), (-1, 31, 1.0, 5.4, 38, 0.8, 6.3)):   # along the row, never across his face
        JH.washing(mk, mk.r, (edge(sd, y0) + sd * x0, y0, z0), (edge(sd, y1) + sd * x1, y1, z1), sag=0.35)
    JH.washing(mk, mk.r, (edge(-1, 36) - 1, 36, 6.0), (edge(1, 37) + 1, 37, 5.4), sag=0.6)
    for y, z0, z1 in ((11.5, 4.3, 4.9), (21, 4.6, 4.5), (31, 5.0, 4.8), (37, 4.8, 5.2), (43, 5.4, 5.4), (50, 5.2, 5.2)):
        a, b = np.array([edge(-1, y) - 0.6, y, z0]), np.array([edge(1, y) + 0.6, y + mk.r.uniform(-1.5, 1.5), z1])
        P = mk.rope(a, b, 0.75, 0.012)
        for t in np.linspace(0.1, 0.9, 6):
            JH.fish(mk, mk.r, P[int(t * 19)] - [0, 0, 0.44], mk.r.uniform(0.34, 0.52), yaw=mk.r.uniform(-60, 60))
    # nets drying, a drying line of the day's catch
    for sd, y, z in ((-1, 12.8, 4.1), (1, 23.6, 4.9), (-1, 33.4, 5.8), (1, 16.0, 4.0)):
        JH.net(mk, mk.r, (edge(sd, y) + sd * 0.35, y - 1.7, z), (edge(sd, y) + sd * 0.35, y + 1.7, z + 0.2), 2.1)
    mk.push(M.move(*AT))
    mk.pop()
    o = mk.build("ties", mats, town)
    o.matrix_world = world
    log("street", len(lib), "different homes,", len(o.data.vertices), "points in the ties")
    # the rest of the town behind and beyond, in the same homes
    keys = list(lib)
    n = 0
    for _ in range(int(arg("--far", 420))):
        y = r.uniform(12, 210)
        sd = r.choice([-1, 1])
        off = r.uniform(15, 80) if y < 70 else r.uniform(4 if y > 80 else 12, 95)
        k = keys[r.integers(len(keys))]
        z = 1.2 + 4.1 * r.integers(0, 4) * r.random() ** 0.5
        if y > 70 and off < 24:
            z = min(z, 7)
        home(*k, (edge(sd, min(y, 60)) + sd * off, y, z), face[sd] + r.uniform(-40, 40) + (90 if r.random() < 0.3 else 0), (r.normal(0, 2), r.normal(0, 3)), r.uniform(0.95, 1.15))
        n += 1
    log("beyond", n)
    # the king's own town, far off: a hat made of homes, and more of them wherever his shoulders are flat enough to stand on
    c, (rx, ry) = np.asarray(kinfo["king1_east"]["crown_c"]), kinfo["king1_east"]["crown_r"][:2]
    st = C.Stone(kobs)
    n = 0
    for _ in range(620):
        a, k, lay = r.uniform(0, 6.283), r.uniform(0.30, 1.02) ** 0.6, r.integers(0, 5)
        p = c + [rx * k * math.cos(a), ry * k * math.sin(a), 1 + 4.6 * lay * (1.25 - k) * 1.6]
        home(*keys[r.integers(len(keys))], p - AT, math.degrees(a) + 90 + r.uniform(-30, 30), (r.normal(0, 2), r.normal(0, 3)), r.uniform(1.0, 1.4))
        n += 1
    for _ in range(2600):       # hung on the crown's sides and stepped down his shoulders
        a = r.uniform(math.pi * 0.95, math.pi * 2.05)
        d = np.array([math.cos(a), math.sin(a), 0])
        side = r.random() < 0.35
        if side:
            z = c[2] - abs(r.normal(0, 13))
            h = st.ray([*(c[:2] + d[:2] * rx * 2.2), z], -d, rx * 2)
            if h is None:
                continue
            p = h[0] + d * 1.6
        else:
            x, y = c[0] + r.uniform(-115, 115), c[1] + r.uniform(-75, 25)
            h = st.ray([x, y, c[2] - 28], (0, 0, -1), 260)
            if h is None or h[1][2] < 0.62 or h[0][2] < 1.5:
                continue
            p = h[0] + [0, 0, 0.6 + 4 * r.integers(0, 3) * r.random()]
        home(*keys[r.integers(len(keys))], p - AT, math.degrees(a) + 90 + r.uniform(-25, 25), (0, r.normal(0, 3)), r.uniform(0.9, 1.25))
        n += 1
    log("on the king", n)
    smokes(bpy, [(np.array([edge(sd, y) + sd * b, y, z]) + AT, s) for sd, y, b, z, s in ((-1, 20.5, 6.4, 11.6, 0.16), (1, 41, 9, 12.5, 0.24), (1, 110, 22, 14, 0.6))])
    f = WS.fleet()
    import hero_boat as HB
    e = bpy.data.objects.new("near_boat", None)
    town.objects.link(e)
    e.location, e.rotation_euler = (AT + [-0.9, 13.6, 0.17]).tolist(), (0.03, -0.02, math.radians(284))
    for o in HB.build(town):
        o.parent = e
    WS.boat(f, "rowboat", AT[0] + 2.7, AT[1] + 20.0, math.radians(97), 0.02, 1.0)
    WS.boat(f, "fishing", AT[0] + 0.4, AT[1] + 47, math.radians(84), 0.0, 1.0)
    folk((2.7, 20.6, 0.30), 5, ("sit",))
    folk((0.4, 47, 0.45), 180, ("sit",))
    WS.clean_materials()
    sea = O.Sea()
    ob = WS.sea_mesh(sea, "above", np.zeros((0, 2)))
    q = np.empty(len(ob.data.vertices) * 3, np.float32)      # a lane between houses is sheltered water
    ob.data.vertices.foreach_get("co", q)
    q = q.reshape(-1, 3)
    d = np.hypot(q[:, 0] - AT[0], q[:, 1] - AT[1])
    q[:, 2] *= 0.22 + 0.78 * np.clip((d - 90) / 200, 0, 1)
    ob.data.vertices.foreach_set("co", q.ravel())
    ob.data.materials.append(WS.sea_top(sea))
    log("sea")
    for nd in ob.data.materials[0].node_tree.nodes:      # clear green water between the posts, lit from below by its own sand
        if nd.type == "EMISSION":
            nd.inputs["Strength"].default_value = 2.1
    WS.sky()
    t = bpy.context.scene.world.node_tree                 # the marched dome is violet at this hour; a clean blue suits the street
    bg = t.nodes["Background"]
    src = bg.inputs["Color"].links[0].from_socket
    mx = t.nodes.new("ShaderNodeVectorMath")
    mx.operation, mx.inputs[1].default_value = "MULTIPLY", (0.68, 1.12, 1.04)
    t.links.new(src, mx.inputs[0])
    t.links.new(mx.outputs[0], bg.inputs["Color"])
    lamps = [o for o in bpy.data.objects if o.type == "LIGHT"]
    lamps[0].data.color, lamps[0].data.energy = (1.0, 0.76, 0.50), 11.0       # an hour after sunrise: gold in the light, blue in the shade
    lamps[1].data.color, lamps[1].data.energy = (0.62, 0.78, 1.0), 1.3
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "water_shot_above.blend"), compress=False)
    log("saved")


def smokes(bpy, at):
    """Breakfast fires."""
    import jaladhi_look as L
    import king_kit as K
    for i, (p, s) in enumerate(at):
        t = np.linspace(0, 1, 26)
        cx, cy, wd = 14 * t ** 1.4 + 1.2 * np.sin(6 * t + i) * t, 1.5 * np.cos(5 * t + i) * t, 0.5 + 7.5 * t ** 0.8
        b, sh = K.Bag(), []
        for ang in (0, 0.9):
            b.grid(np.array([[[cx[j] + wd[j] * (u / 8 - 0.5) * math.cos(ang), cy[j] + wd[j] * (u / 8 - 0.5) * math.sin(ang), 30 * t[j]] for u in range(9)] for j in range(26)]))
            sh += [[u / 8, t[j], 1] for j in range(26) for u in range(9)]
        o = b.build("smoke", bpy.data.materials.get("JAL_Smoke") or L.smoke())
        o.data.attributes.new("shaft", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(sh, np.float32).ravel())
        o.location, o.scale = p.tolist(), (s, s, s)


def finish():
    from PIL import Image
    w, h = (int(x) for x in arg("--size", "1358x568").split("x"))
    img = WS.finish_above(w, h) * float(arg("--ga", 1.55))
    top = WS.read(os.path.join(OUT, "ws_above_place.exr")).sum(-1) < 100
    img = np.where(top[..., None], img * [0.68, 1.16, 1.06], img * [0.96, 1.0, 1.0])          # early gold under a clean blue, not violet
    img = O.bloom(img, 0.12, 1.0)
    x = np.linspace(-1, 1, w)
    r2 = ((x[None] * 0.6) ** 2 + ((np.arange(h) / h * 2 - 1)[:, None] * 0.42) ** 2)[..., None]
    out = O.agx(img * (1 - 0.40 * r2), float(arg("--contrast", 1.22)), 1.10, float(arg("--gain", 1.0)))
    p = os.path.join(OUT, arg("--out", "street.png"))
    Image.fromarray((np.clip(out + np.random.default_rng(1).normal(0, 0.005, (h, w, 1)), 0, 1) * 255 + 0.5).astype(np.uint8)).save(p)
    log("finished", p)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"build": build, "render": lambda: WS.render("above"), "finish": finish}[sys.argv[1]]()

"""Prologue animatic: Mahanagar, a thousand years ago (Docs/chapters/01-still-water.md, the prologue).

Builds the white city at true scale (the plaza, temple-gate towers in white stone and gold, the
god-king's tower, the empty granaries, the hungry districts beyond the barricades), the ancient
machine (rings of bronze and glass round one needle), the fire bird, the chains of light, the
crowd, the girl, the old man and the woman on the platform, then animates every beat of the
script on one timeline with a camera per shot.

    python3 Scripts/blender/prologue/prologue.py --fast          # quick preview frames (Workbench, 12 fps)
    python3 Scripts/blender/prologue/prologue.py --engine cycles  # final frames
    options: --fps N  --res WxH  --frames A-B (in seconds)  --stills (one frame per shot)  --no-render

Frames go to Renders/blender/prologue/frames/ with timeline.json (cards, lines, heartbeat), which
post_prologue.py turns into the finished video. Units are metres; +Y is north; the plaza's centre
is the origin and the god-king's tower stands to the north.
"""
import json
import math
import os
import random
import sys

import bpy  # noqa: I001  (bpy first: it provides bmesh and mathutils)
import bmesh
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fh_common import OUT, collection, mat, reset_scene  # noqa: E402


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


FAST = "--fast" in sys.argv
ENGINE = opt("--engine", "workbench")
FPS = int(opt("--fps", 12 if FAST else 24))
RES = tuple(int(v) for v in opt("--res", "480x270" if FAST else "960x540").split("x"))
END = 160.0
DIR = os.path.join(OUT, "prologue")
FRAMES = os.path.join(DIR, "frames")
random.seed(7)


def F(t):
    return int(round(t * FPS)) + 1


# ============================================================================ the beats (seconds)
SHOTS = [  # name, start, end, what it must show (from the script)
    ("black", 0, 5, "Black. One slow heartbeat."),
    ("wide", 5, 14, "Fade up on the white city. Mahanagar. A thousand years ago."),
    ("crowd", 14, 21, "The crowd, close. Hollow cheeks. Children too light on their mothers' hips."),
    ("grains", 21, 27, "In the mouth of an empty granary an old man picks single grains out of the dust."),
    ("king", 27, 33, "On the highest tower, the god-king closes his fist."),
    ("sky", 33, 37, "The red sky ripples."),
    ("burst", 37, 43, "Out of the clouds bursts the fire bird, wings wider than the city."),
    ("sweep", 43, 52, "It sweeps low over the hungry districts, and they burn."),
    ("machine", 52, 60, "From under the plaza rises an ancient machine: rings of bronze and glass round a needle."),
    ("woman", 60, 68, "A woman on a high platform turns to the crowd with her hand held open. She lowers it."),
    ("needle", 68, 74, "The needle drives into the stone. A beam of white light plunges into the planet."),
    ("chains", 74, 82, "Chains of light whip up the beam and wrap the bird's wings. It turns toward her voice."),
    ("drag", 82, 90, "The chains drag it down through the city. A tower cracks."),
    ("save", 90, 100, "A stone falls toward a small girl. One sweep of the burning wing shatters it into sparks."),
    ("under", 100, 106, "The bird is pulled into the ground. The chains stay taut and straining."),
    ("still", 106, 112, "The red fades from the sky, and from the god-king's eyes. Total stillness."),
    ("nomore", 112, 117, "No more kings. The crowd erupts."),
    ("crawl", 117, 133, "Down with the girl among the cheering legs, to the glowing crack: palm, then ear."),
    ("ear", 133, 143, "Close on her ear against the stone. Red light pulses in the cracks. Are you hurt?"),
    ("rise", 143, 152, "The camera rises up through the cheering city until the plaza is a white coin."),
    ("title", 152, 160, "Black. FIVE HEARTS. The heartbeat turns into waves."),
]
T = {s[0]: (s[1], s[2]) for s in SHOTS}
CARDS = [{"text": "Mahanagar. A thousand years ago.", "t0": 6.5, "t1": 12.5, "kind": "place"},
         {"text": "FIVE HEARTS", "t0": 153.5, "t1": 159.2, "kind": "title"}]
LINES = [{"text": "Only until the famine passes!", "t0": 61.6, "t1": 64.8},
         {"text": "No more kings.", "t0": 112.6, "t1": 115.6},
         {"text": "Are you hurt?", "t0": 137.0, "t1": 140.0, "kind": "whisper"}]


def bpm(t):  # the heartbeat under everything: faster in the fire, slower but never stopping after
    pts = [(0, 54), (33, 56), (40, 88), (60, 80), (82, 96), (98, 104), (106, 60), (112, 54), (133, 50), (152, 46), (160, 44)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return 44


BEATS = []
_t = 1.2
while _t < 158.5:
    BEATS.append(round(_t, 3))
    _t += 60.0 / bpm(_t)

# ============================================================================ places
KING = Vector((0, 185, 143))        # the god-king on the top of the highest tower (platform surface)
GIRL = Vector((86, -92, 0))         # the girl in the crowd, near the south-east tower
CRACK = Vector((80, -85, 0))        # the glowing crack, a few body-lengths from her
WOMAN = Vector((0, -57, 22))        # the woman on the high platform at the machine's south rim
SE_TOWER = Vector((127, -127, 0))   # the tower that cracks
MOTHER = Vector((-30, -95, 0))


# ============================================================================ mesh building
class MB:
    """Builds one mesh from many primitives, with a material per part."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def _tag(self, faces, m, smooth=False):
        if m not in self.mats:
            self.mats.append(m)
        i = self.mats.index(m)
        for f in faces:
            f.material_index = i
            f.smooth = smooth

    @staticmethod
    def _faces(res):
        return {f for v in res["verts"] for f in v.link_faces}

    @staticmethod
    def _m(c, rot=(0, 0, 0), s=(1, 1, 1)):
        return (Matrix.Translation(Vector(c)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
                @ Matrix.Diagonal((s[0], s[1], s[2], 1)))

    def box(self, c, s, m, rot=(0, 0, 0)):
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=self._m(c, rot, s))
        self._tag(self._faces(res), m)

    def ell(self, c, s, m, seg=16, rings=8, rot=(0, 0, 0)):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=0.5, matrix=self._m(c, rot, s))
        self._tag(self._faces(res), m, True)

    def seg(self, a, b, ra, rb, m, n=10):
        a, b = Vector(a), Vector(b)
        d = b - a
        if d.length < 1e-6:
            return
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=n, radius1=ra, radius2=rb,
                                    depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())
        self._tag(self._faces(res), m, True)

    def cyl(self, c, r, h, m, n=24, rot=(0, 0, 0), r2=None, smooth=False):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                                    radius2=r if r2 is None else r2, depth=h, matrix=self._m(c, rot))
        self._tag(self._faces(res), m, smooth)

    def torus(self, c, R, r, m, n=64, k=8):
        rings = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rings.append([self.bm.verts.new((c[0] + (R + r * math.cos(b)) * math.cos(a),
                                             c[1] + (R + r * math.cos(b)) * math.sin(a),
                                             c[2] + r * math.sin(b)))
                          for b in (2 * math.pi * j / k for j in range(k))])
        fs = []
        for i in range(n):
            for j in range(k):
                fs.append(self.bm.faces.new((rings[i][j], rings[(i + 1) % n][j], rings[(i + 1) % n][(j + 1) % k],
                                             rings[i][(j + 1) % k])))
        self._tag(fs, m, True)

    def annulus(self, c, r0, r1, h, m, n=96, a0=0.0, a1=2 * math.pi):
        """A flat ring (or a sector of one) of thickness h."""
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        cnt = n if full else n + 1
        vs = []
        for i in range(cnt):
            a = a0 + (a1 - a0) * i / n
            ca, sa = math.cos(a), math.sin(a)
            vs.append([self.bm.verts.new((c[0] + r * ca, c[1] + r * sa, c[2] + z))
                       for r, z in ((r0, -h / 2), (r1, -h / 2), (r1, h / 2), (r0, h / 2))])
        fs = []
        for i in range(n):
            j = (i + 1) % cnt
            for k in range(4):
                try:
                    fs.append(self.bm.faces.new((vs[i][k], vs[j][k], vs[j][(k + 1) % 4], vs[i][(k + 1) % 4])))
                except ValueError:  # a degenerate face at a zero inner radius
                    pass
        if not full:
            fs.append(self.bm.faces.new(vs[0][::-1]))
            fs.append(self.bm.faces.new(vs[-1]))
        self._tag(fs, m)

    def coords(self):
        return [v.co.copy() for v in self.bm.verts]

    def build(self, name, coll, parent=None, loc=(0, 0, 0)):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        coll.objects.link(o)
        o.parent = parent
        o.location = loc
        return o


def empty(name, loc, coll, parent=None):
    o = bpy.data.objects.new(name, None)
    coll.objects.link(o)
    o.parent = parent
    o.location = loc
    o.empty_display_size = 4
    return o


# ============================================================================ keyframes
def kloc(o, t, loc):
    o.location = loc
    o.keyframe_insert("location", frame=F(t))


def krot(o, t, deg):
    o.rotation_euler = [math.radians(a) for a in deg]
    o.keyframe_insert("rotation_euler", frame=F(t))


def kscale(o, t, s):
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    o.keyframe_insert("scale", frame=F(t))


def show(o, t_on=None, t_off=None):
    """Visible only between t_on and t_off (seconds)."""
    o.hide_render = t_on is not None and t_on > 0
    o.keyframe_insert("hide_render", frame=1)
    if t_on is not None and t_on > 0:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=F(t_on))
    if t_off is not None:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=F(t_off))


def kemit(m, t, frac, color=None):
    """Key a material's glow as a fraction of its full strength (Cycles) and its flat colour (Workbench)."""
    b = m.node_tree.nodes["Principled BSDF"]
    strength = frac * m.get("full", 1.0)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F(t))
    base = color or tuple(b.inputs["Emission Color"].default_value[:3])
    k = max(0.0, min(1.0, strength / max(m.get("full", strength or 1), 1e-3)))
    m.diffuse_color = (base[0] * (0.25 + 0.75 * k), base[1] * (0.25 + 0.75 * k), base[2] * (0.25 + 0.75 * k), 1)
    m.keyframe_insert("diffuse_color", frame=F(t))


def glow(name, color, strength):
    m = mat(name, color, 0.5, emit=strength)
    m["full"] = strength
    return m


# ============================================================================ materials
reset_scene()  # before any material exists, so nothing below is freed by a reset
STONE = mat("pro_stone_white", (0.84, 0.81, 0.74), 0.65)
STONE2 = mat("pro_stone_shade", (0.7, 0.67, 0.61), 0.75)
PAVE = mat("pro_plaza", (0.78, 0.75, 0.69), 0.6)
GOLD = mat("pro_gold", (0.95, 0.66, 0.26), 0.3, metal=1.0)
BRONZE = mat("pro_bronze", (0.58, 0.34, 0.15), 0.35, metal=1.0)
GLASS = glow("pro_glass", (0.42, 0.78, 0.82), 0.35)
DARK = mat("pro_dark", (0.03, 0.025, 0.025), 0.9)
POOR = mat("pro_districts", (0.5, 0.44, 0.38), 0.9)
SMOKE = mat("pro_smoke", (0.24, 0.19, 0.17), 1.0)
CLOUD = mat("pro_cloud", (0.5, 0.13, 0.06), 1.0)
CLOTH = [mat("pro_cloth_a", (0.8, 0.77, 0.7), 0.8), mat("pro_cloth_b", (0.7, 0.66, 0.58), 0.85),
         mat("pro_cloth_c", (0.6, 0.56, 0.49), 0.9)]
SKIN = mat("pro_skin", (0.42, 0.3, 0.22), 0.6)
KING_WHITE = mat("pro_king_white", (0.96, 0.95, 0.91), 0.25)
EYES = glow("pro_king_eyes", (1.0, 0.06, 0.02), 25)
BIRD_CORE = glow("pro_bird_core", (1.0, 0.5, 0.08), 2.2)
BIRD_MID = glow("pro_bird_mid", (1.0, 0.24, 0.02), 1.8)
BIRD_EDGE = glow("pro_bird_edge", (0.85, 0.06, 0.01), 1.4)
BEAM = glow("pro_beam", (0.85, 0.92, 1.0), 12)
CHAIN = glow("pro_chain", (0.72, 0.86, 1.0), 8)
FIRE = glow("pro_fire", (1.0, 0.2, 0.0), 2.6)
SPARK = glow("pro_spark", (1.0, 0.6, 0.2), 12)
CRACK_M = glow("pro_crack", (1.0, 0.07, 0.02), 8)
FLASH = glow("pro_flash", (0.9, 0.95, 1.0), 10)


# ============================================================================ the city
def gate_tower(mb, c, w, d, h, tiers, face_deg, crest=True):
    """A temple-gate tower in white stone and gold: a base with a dark gateway facing the plaza,
    then stepped tiers narrowing upward, a gold band at every lip, a smooth gold crest."""
    x, y = c
    rot = (0, 0, face_deg)
    fx, fy = math.cos(math.radians(face_deg + 90)), math.sin(math.radians(face_deg + 90))
    base_h = h * 0.26
    mb.box((x, y, base_h / 2), (w, d, base_h), STONE, rot)
    mb.box((x + fx * (d / 2 + 0.2), y + fy * (d / 2 + 0.2), base_h * 0.38), (w * 0.28, 0.6, base_h * 0.76), DARK, rot)
    mb.box((x, y, base_h + 0.4), (w + 1.2, d + 1.2, 0.8), GOLD, rot)
    z = base_h + 0.8
    th = (h - z) / tiers
    for i in range(tiers):
        k = 1 - (i + 1) / (tiers + 1.6)
        tw, td = w * (0.92 * k + 0.08), d * (0.92 * k + 0.08)
        mb.box((x, y, z + th / 2), (tw, td, th * 0.92), STONE if i % 2 == 0 else STONE2, rot)
        mb.box((x, y, z + th * 0.96), (tw + 0.8, td + 0.8, th * 0.08), GOLD, rot)
        z += th
    if crest:
        mb.ell((x, y, z + 2.2), (w * 0.22, d * 0.22, 5.0), GOLD, 16, 8, rot)
    return z


def build_city():
    C = collection("SET-30_white_city")
    mb = MB()
    # the plaza: an annulus round the machine's pit, gold inlay rings, a step down at its edge
    mb.annulus((0, 0, -0.5), 55, 135, 1.0, PAVE, 128)
    for r in (70, 100, 128):
        mb.annulus((0, 0, 0.02), r - 0.5, r + 0.5, 0.06, GOLD, 128)
    mb.annulus((0, 0, -1.2), 135, 210, 1.0, STONE2, 128)
    mb.cyl((0, 0, -40), 55.2, 78, DARK, 64)  # the dark pit under the doors
    # temple-gate towers round the plaza; the god-king's to the north is the highest
    for i, ang in enumerate((-90 + 40 * k for k in range(1, 9))):
        a = math.radians(ang)
        if abs(ang - 90) < 1:
            continue
        x, y = 180 * math.cos(a), 180 * math.sin(a)
        if (x - SE_TOWER.x) ** 2 + (y - SE_TOWER.y) ** 2 < 1600:
            continue
        gate_tower(mb, (x, y), 34, 22, 78 + 14 * (i % 3), 6, ang - 90 + 180)
    top = gate_tower(mb, (KING.x, KING.y), 50, 36, KING.z - 1.0, 9, 180, crest=False)
    mb.box((KING.x, KING.y, top + 0.5), (16, 16, 1.0), GOLD)
    # domed granaries between the towers, their doors open on bare floors
    gran = []
    for ang in (-150, -110, -30, 10, 150, 190):
        a = math.radians(ang)
        x, y = 150 * math.cos(a), 150 * math.sin(a)
        mb.cyl((x, y, 5), 17, 10, STONE, 40)
        mb.ell((x, y, 10), (34, 34, 18), STONE2, 32, 12)
        mb.annulus((x, y, 10.2), 16.6, 17.6, 0.6, GOLD, 48)
        fx, fy = -math.cos(a), -math.sin(a)
        mb.box((x + fx * 17, y + fy * 17, 3.4), (5.5, 1.2, 6.8), DARK, (0, 0, ang + 90))
        mb.cyl((x, y, 0.15), 16.4, 0.3, PAVE, 40)
        gran.append(((x, y), ang))
    # the white city beyond, and the hungry districts to the south past the barricades
    for _ in range(520):
        r = random.uniform(230, 900)
        a = random.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if y < -240:
            continue
        w, d, h = random.uniform(14, 40), random.uniform(14, 40), random.uniform(8, 45)
        mb.box((x, y, h / 2), (w, d, h), STONE if random.random() < 0.7 else STONE2, (0, 0, math.degrees(a)))
        mb.box((x, y, h + 0.3), (w * 0.9, d * 0.9, 0.6), GOLD if random.random() < 0.3 else STONE2, (0, 0, math.degrees(a)))
    for k in range(9):  # a few more gate towers out in the city
        a = math.radians(-60 + 40 * k)
        gate_tower(mb, (520 * math.cos(a) + random.uniform(-40, 40), 520 * math.sin(a) + 300), 30, 20,
                   random.uniform(60, 95), 5, random.uniform(0, 90))
    for x in range(-1000, 1001, 32):
        for y in range(-1400, -270, 32):
            if random.random() < 0.18:
                continue
            h = random.uniform(5, 18)
            mb.box((x + random.uniform(-6, 6), y + random.uniform(-6, 6), h / 2),
                   (random.uniform(14, 26), random.uniform(14, 26), h), POOR)
    for i in range(160):  # the barricades
        x = random.uniform(-900, 900)
        mb.box((x, -252 + random.uniform(-6, 6), 1.5), (random.uniform(3, 9), random.uniform(2, 5), random.uniform(2, 4)),
               POOR, (0, 0, random.uniform(0, 90)))
    mb.cyl((0, -700, -0.6), 2400, 1.0, POOR, 64)  # the ground out to the horizon
    city = mb.build("SET-30_city", C)

    # smoke rising from the barricades
    mb = MB()
    for k in range(9):
        x = -800 + 200 * k + random.uniform(-40, 40)
        for j in range(7):
            s = 6 + j * 4.5
            mb.ell((x + j * 6, -262 - j * 3, 6 + j * 13), (s, s, s * 0.85), SMOKE, 10, 5)
    mb.build("FX-18_barricade_smoke", C)
    # a dark red cloud layer the bird bursts through
    mb = MB()
    for _ in range(22):
        mb.ell((random.uniform(-1800, 1800), random.uniform(0, 2000), random.uniform(900, 1050)),
               (random.uniform(500, 1000), random.uniform(350, 700), random.uniform(25, 45)), CLOUD, 16, 6)
    clouds = mb.build("FX-19_clouds", C)
    show(clouds, None, 112.0)

    # the tower that cracks: its top is a separate piece that tilts
    mb = MB()
    zt = gate_tower(mb, (SE_TOWER.x, SE_TOWER.y), 34, 22, 52, 4, 45, crest=False)
    mb.build("SET-30_tower_SE_base", C)
    piv = empty("SET-30_tower_SE_top_pivot", (SE_TOWER.x, SE_TOWER.y, zt), C)
    mb = MB()
    mb.box((0, 0, 9), (14, 9, 18), STONE, (0, 0, 45))
    mb.box((0, 0, 18.4), (15, 10, 0.8), GOLD, (0, 0, 45))
    mb.ell((0, 0, 21), (7, 5, 5), GOLD, 12, 6, (0, 0, 45))
    mb.build("SET-30_tower_SE_top", C, piv)
    krot(piv, 87.5, (0, 0, 0))
    krot(piv, 90.5, (-9, 6, 0))

    # the plaza doors over the machine's pit: two halves that slide apart
    doors = []
    for side, (a0, a1) in ((-1, (math.pi / 2, 3 * math.pi / 2)), (1, (-math.pi / 2, math.pi / 2))):
        mb = MB()
        mb.annulus((0, 0, -0.5), 0.0, 55, 1.0, PAVE, 48, a0, a1)
        mb.annulus((0, 0, 0.02), 30, 31, 0.06, GOLD, 48, a0, a1)
        o = mb.build(f"SET-30_plaza_door_{'W' if side < 0 else 'E'}", C)
        kloc(o, 52.0, (0, 0, 0))
        kloc(o, 53.0, (0, 0, -1.6))
        kloc(o, 55.5, (side * 70, 0, -1.6))
        doors.append(o)

    # the crack in the plaza stone, glowing red after the bird goes under
    mb = MB()
    p = Vector((CRACK.x - 1.4, CRACK.y - 0.6, 0.03))
    for k in range(9):
        q = p + Vector((0.38, 0.14 + random.uniform(-0.18, 0.18), 0))
        mb.seg(p, q, 0.02, 0.016, CRACK_M, 5)
        if k in (3, 6):
            mb.seg(q, q + Vector((random.uniform(-0.1, 0.2), random.uniform(0.3, 0.5), 0)), 0.012, 0.006, CRACK_M, 4)
        p = q
    crack = mb.build("FX-19_plaza_crack", C)
    kemit(CRACK_M, 0, 0.0)
    kemit(CRACK_M, 104.0, 0.0)
    kemit(CRACK_M, 108.0, 0.25)
    for b in BEATS:  # pulses with the heartbeat once her ear is on the stone
        if 131.5 <= b <= 152:
            kemit(CRACK_M, b - 0.05, 0.25)
            kemit(CRACK_M, b + 0.12, 1.0)
            kemit(CRACK_M, b + 0.55, 0.3)
    return city, gran, crack


# ============================================================================ the machine
def build_machine():
    C = collection("SET-31_machine")
    root = empty("SET-31_machine_root", (0, 0, -46), C)
    kloc(root, 52.5, (0, 0, -46))
    kloc(root, 58.5, (0, 0, 0))
    mb = MB()
    for R, r, z in ((50, 1.8, 3.6), (38, 1.3, 5.6), (26, 1.1, 7.4)):
        mb.torus((0, 0, z), R, r, BRONZE, 128, 10)
    mb.annulus((0, 0, 3.4), 39, 49, 0.4, GLASS, 96)
    mb.annulus((0, 0, 5.4), 27, 37, 0.4, GLASS, 96)
    mb.annulus((0, 0, 3.0), 51, 55, 0.8, BRONZE, 96)  # the rim walkway
    for k in range(12):
        a = 2 * math.pi * k / 12
        mb.seg((26 * math.cos(a), 26 * math.sin(a), 7.4), (50 * math.cos(a), 50 * math.sin(a), 3.6), 0.7, 0.7, BRONZE, 8)
    for k in range(3):  # the tripod that holds the needle
        a = 2 * math.pi * k / 3 + math.pi / 2
        mb.seg((50 * math.cos(a), 50 * math.sin(a), 3.6), (0, 0, 96), 1.2, 0.8, BRONZE, 8)
    mb.cyl((0, 0, -20), 54, 44, BRONZE, 64)  # the drum it rises on
    mb.seg((0, -55, 3), (0, -57, 21.4), 0.9, 0.7, BRONZE, 8)  # the woman's platform
    mb.box((0, -57, 21.6), (3.2, 3.2, 0.4), BRONZE)
    for sx in (-1.5, 1.5):
        mb.seg((sx, -58.5, 21.8), (sx, -58.5, 22.9), 0.05, 0.05, GOLD, 6)
    mb.seg((-1.5, -58.5, 22.9), (1.5, -58.5, 22.9), 0.05, 0.05, GOLD, 6)
    mb.build("SET-31_rings", C, root)
    needle_piv = empty("SET-31_needle_pivot", (0, 0, 0), C, root)
    mb = MB()
    mb.seg((0, 0, 96), (0, 0, 10), 3.2, 0.05, KING_WHITE, 24)
    mb.cyl((0, 0, 96), 3.6, 2.0, GOLD, 24)
    mb.annulus((0, 0, 60), 3.0, 3.8, 1.2, GOLD, 24)
    mb.build("SET-31_needle", C, needle_piv)
    kloc(needle_piv, 68.2, (0, 0, 0))
    kloc(needle_piv, 69.4, (0, 0, -16))
    return root


# ============================================================================ people
def figure(mb, h, up, cloth, trim=GOLD, skin=SKIN, coat=False):
    s = h / 1.7
    for sx in (-1, 1):
        mb.seg((sx * 0.1 * s, 0, 0.9 * s), (sx * 0.11 * s, 0, 0.04 * s), 0.075 * s, 0.055 * s, cloth, 8)
    if coat:
        mb.seg((0, 0, 1.2 * s), (0, 0, 0.12 * s), 0.19 * s, 0.34 * s, cloth, 14)
    mb.seg((0, 0, 0.86 * s), (0, 0, 1.46 * s), 0.17 * s, 0.2 * s, cloth, 10)
    mb.cyl((0, 0, 1.0 * s), 0.185 * s, 0.07 * s, trim, 12)
    mb.ell((0, 0, 1.6 * s), (0.21 * s, 0.23 * s, 0.26 * s), skin, 12, 6)
    for sx in (-1, 1):
        sh = (sx * 0.23 * s, 0, 1.42 * s)
        hand = (sx * 0.33 * s, -0.12 * s, 2.03 * s) if up else (sx * 0.27 * s, -0.03 * s, 0.78 * s)
        mb.seg(sh, hand, 0.06 * s, 0.045 * s, cloth, 8)


def template(name, h, cloth, coll, cheer):
    """A crowd figure with a 'cheer' shape key (arms up); cheer is a list of (t, value)."""
    a = MB()
    figure(a, h, False, cloth)
    b = MB()
    figure(b, h, True, cloth)
    up = b.coords()
    b.bm.free()
    o = a.build(name, coll)
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="cheer")
    for v, co in zip(sk.data, up):
        v.co = co
    for t, v in cheer:
        sk.value = v
        sk.keyframe_insert("value", frame=F(t))
    return o


def build_people(gran):
    C = collection("CHR-41_crowd")
    temps = []
    for i in range(6):
        cheer = [(0, 0.0)]
        if i in (1, 3, 4):  # a ragged cheer after her line
            cheer += [(64.6 + 0.2 * i, 0.0), (65.4 + 0.2 * i, 0.75), (67.2, 0.5), (68.4, 0.0)]
        cheer += [(112.7 + 0.08 * i, 0.0)]
        t = 113.3 + 0.08 * i
        k = 0
        while t < 153:  # the crowd erupts, and keeps cheering
            cheer.append((t, 1.0 if k % 2 == 0 else 0.45 + 0.1 * (i % 3)))
            t += 0.55 + 0.07 * i
            k += 1
        temps.append(template(f"CHR-41_template_{i}", random.uniform(1.6, 1.8), CLOTH[i % 3], C, cheer))
    for o in temps:
        o.location = (0, 0, -500)

    def place(x, y, k=None):
        o = random.choice(temps) if k is None else temps[k]
        d = o.copy()
        C.objects.link(d)
        d.location = (x, y, 0)
        d.rotation_euler = (0, 0, math.atan2(-y, -x) + math.pi / 2 + random.uniform(-0.4, 0.4))
        s = random.uniform(0.88, 1.08)
        d.scale = (s, s, s)
        return d

    n = 0
    while n < 330:  # a thin crowd, thickest to the south where the platform faces
        r = random.uniform(60, 128)
        a = random.uniform(-math.pi, math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if y > 30 and random.random() < 0.75:
            continue
        if (Vector((x, y, 0)) - GIRL).length < 12:
            continue
        place(x, y)
        n += 1
    path = (CRACK - GIRL)
    n = 0
    while n < 60:  # legs to crawl between round the girl, leaving her a way to the crack
        p = GIRL + Vector((random.uniform(-11, 9), random.uniform(-9, 11), 0))
        to = p - GIRL
        along = to.dot(path.normalized())
        off = (to - path.normalized() * along).length
        if -1.5 < along < path.length + 1.2 and off < 1.1:
            continue
        if (p - GIRL).length < 0.9:
            continue
        place(p.x, p.y)
        n += 1
    # a mother with a child too light on her hip (the crowd shot)
    m = place(MOTHER.x, MOTHER.y, 2)
    m.rotation_euler = (0, 0, math.radians(200))
    kid = temps[0].copy()
    C.objects.link(kid)
    kid.parent = m
    kid.location = (0.24, -0.05, 0.86)
    kid.rotation_euler = (math.radians(-12), math.radians(-30), math.radians(10))
    kid.scale = (0.5, 0.5, 0.5)
    for dx, dy in ((1.4, 0.6), (-1.2, 0.9), (0.6, 1.8), (2.4, -0.4), (-2.2, -0.6), (1.0, -1.6)):
        place(MOTHER.x + dx, MOTHER.y + dy)

    # the girl: standing in the crowd, then lying with her ear on the crack
    G = collection("CHR-38_girl")
    mb = MB()
    figure(mb, 1.12, False, CLOTH[2], trim=CLOTH[1])
    girl = mb.build("CHR-38_girl_standing", G, loc=GIRL)
    girl.rotation_euler = (0, 0, math.radians(150))
    show(girl, None, T["crawl"][0])
    mb = MB()
    figure(mb, 1.12, True, CLOTH[2], trim=CLOTH[1])
    prone = mb.build("CHR-38_girl_ear_to_stone", G)
    prone.location = CRACK + Vector((0.0, 1.04, 0.13))
    prone.rotation_euler = (math.radians(90), math.radians(78), 0)
    show(prone, T["ear"][0], None)
    mb = MB()
    mb.seg((0.55, -0.7, 0.32), (0.04, -0.02, 0.03), 0.04, 0.032, CLOTH[2], 8)
    mb.ell((0.02, 0.0, 0.025), (0.09, 0.07, 0.035), SKIN, 10, 5)
    arm = mb.build("CHR-38_girl_hand", G, loc=CRACK)
    show(arm, 127.5, T["ear"][0])
    kloc(arm, 127.5, CRACK + Vector((0.35, -0.5, 0.2)))
    kloc(arm, 129.0, CRACK)

    # the old man in the mouth of an empty granary, picking single grains into his palm
    (gx, gy), ang = gran[0]
    a = math.radians(ang)
    out = Vector((-math.cos(a), -math.sin(a), 0))
    O = Vector((gx, gy, 0)) + out * 18.3  # just outside the dark doorway
    om = collection("CHR-41_old_man")
    root = empty("CHR-41_old_man_root", O, om)
    root.rotation_euler = (0, 0, math.atan2(out.y, out.x) - math.pi / 2)  # he faces out of the door
    mb = MB()
    c = CLOTH[1]
    for sx in (-1, 1):
        mb.seg((sx * 0.1, -0.05, 0.5), (sx * 0.12, 0.25, 0.1), 0.07, 0.06, c, 8)
        mb.seg((sx * 0.12, 0.25, 0.1), (sx * 0.12, -0.3, 0.06), 0.06, 0.05, c, 8)
    mb.seg((0, -0.05, 0.52), (0, 0.32, 0.98), 0.15, 0.17, c, 10)
    mb.ell((0, 0.46, 1.06), (0.2, 0.22, 0.24), SKIN, 12, 6)
    mb.seg((-0.2, 0.3, 0.96), (-0.12, 0.5, 0.62), 0.05, 0.04, c, 8)
    mb.ell((-0.1, 0.52, 0.6), (0.09, 0.1, 0.04), SKIN, 8, 4)  # the cupped palm
    mb.build("CHR-41_old_man", om, root)
    hand = empty("CHR-41_old_man_hand_pivot", (0.2, 0.3, 0.96), om, root)
    mb = MB()
    mb.seg((0, 0, 0), (0, 0.4, -0.86), 0.05, 0.04, c, 8)
    mb.ell((0, 0.42, -0.89), (0.07, 0.08, 0.05), SKIN, 8, 4)
    mb.build("CHR-41_old_man_arm", om, hand)
    t0, t1 = T["grains"]
    t = t0
    while t < t1:  # down to the floor for a grain, up to the palm, again
        krot(hand, t, (0, 0, 0))
        krot(hand, t + 0.7, (0, 0, 0))
        krot(hand, t + 1.3, (62, 0, -38))
        t += 2.0
    mb = MB()
    for _ in range(40):
        mb.ell((random.uniform(-1.2, 1.2), random.uniform(0.3, 2.0), 0.31), (0.012, 0.018, 0.01), GOLD, 4, 3)
    mb.build("CHR-41_grains", om, root)
    return girl, prone, O, out


def build_king():
    C = collection("CHR-40_god_king")
    root = empty("CHR-40_king_root", KING + Vector((0, -4, 0)), C)
    mb = MB()
    figure(mb, 2.0, False, KING_WHITE, trim=GOLD, skin=SKIN, coat=True)
    mb.box((0, 0, 1.72), (0.62, 0.34, 0.06), GOLD)  # shoulder plate
    for sx in (-1, 1):
        mb.ell((sx * 0.06, -0.12, 1.92), (0.045, 0.02, 0.03), EYES, 8, 4)
    mb.build("CHR-40_god_king", C, root)
    sh = empty("CHR-40_king_shoulder", (0.27, 0, 1.68), C, root)
    mb = MB()
    mb.seg((0, 0, 0), (0.08, -0.5, 0.3), 0.075, 0.06, KING_WHITE, 10)
    mb.box((0.1, -0.6, 0.36), (0.12, 0.1, 0.13), SKIN)
    mb.build("CHR-40_king_arm", C, sh)
    krot(sh, 27.0, (-10, 0, 0))
    krot(sh, 28.2, (-50, 0, 8))
    fingers = []
    for k in range(4):
        piv = empty(f"CHR-40_king_finger_{k}", (0.06 + 0.03 * k, -0.66, 0.42 - 0.02 * k), C, sh)
        mb = MB()
        mb.seg((0, 0, 0), (0, -0.09, 0.03), 0.017, 0.014, SKIN, 6)
        mb.build(f"CHR-40_king_finger_mesh_{k}", C, piv)
        krot(piv, 28.6, (0, 0, 0))
        krot(piv, 29.6 + 0.05 * k, (-105, 0, 0))
        fingers.append(piv)
    kemit(EYES, 0, 0.0)
    kemit(EYES, 29.4, 0.0)
    kemit(EYES, 30.4, 1.0)
    kemit(EYES, 107.0, 1.0)
    kemit(EYES, 110.2, 0.0)
    return root


def build_woman(machine_root):
    C = collection("CHR-39_woman_on_platform")
    root = empty("CHR-39_woman_root", WOMAN, C, machine_root)
    root.location = (0, -57, 21.8)
    mb = MB()
    figure(mb, 1.68, False, CLOTH[0], trim=GOLD)
    mb.build("CHR-39_woman", C, root)
    krot(root, 59.5, (0, 0, 170))
    krot(root, 61.0, (0, 0, 0))  # she turns to the crowd
    sh = empty("CHR-39_woman_shoulder", (0.22, 0, 1.4), C, root)
    mb = MB()
    mb.seg((0, 0, 0), (0.05, -0.62, 0.1), 0.055, 0.045, CLOTH[0], 8)
    mb.box((0.06, -0.7, 0.12), (0.1, 0.03, 0.12), SKIN)
    for k in range(4):
        mb.seg((0.03 + 0.025 * k, -0.71, 0.18), (0.02 + 0.04 * k, -0.72, 0.27), 0.011, 0.009, SKIN, 5)
    mb.build("CHR-39_woman_arm", C, sh)
    krot(sh, 60.6, (75, 0, 0))
    krot(sh, 61.6, (-20, 0, 0))   # hand held open to the crowd
    krot(sh, 65.8, (-20, 0, 0))
    krot(sh, 67.8, (72, 0, 0))    # she lowers her hand
    eng = []
    for k in range(12):  # the god-king's engineers at the rim
        a = 2 * math.pi * k / 12 + 0.2
        mb = MB()
        figure(mb, 1.7, False, KING_WHITE if k % 3 == 0 else CLOTH[0])
        o = mb.build(f"CHR-40_engineer_{k}", C, machine_root, (53 * math.cos(a), 53 * math.sin(a), 3.4))
        o.rotation_euler = (0, 0, a + math.pi / 2)
        eng.append(o)
    return root


# ============================================================================ the fire bird
def wing(mb, side):
    lens = [660, 630, 590, 540, 470, 400, 330, 260]
    for i, L in enumerate(lens):
        ang = 6 - i * 6.0
        a = math.radians(ang)
        d = Vector((side * math.cos(a), math.sin(a), 0))
        m = BIRD_CORE if i >= 6 else (BIRD_MID if i >= 3 else BIRD_EDGE)
        mb.ell(d * L / 2, (L, 74 - i * 3, 7), m, 14, 6, (0, 0, math.degrees(math.atan2(d.y, d.x))))
        mb.ell(d * L * 0.35 + Vector((0, 8, 4)), (L * 0.6, 40, 9), BIRD_CORE if i < 4 else BIRD_MID, 12, 6,
               (0, 0, math.degrees(math.atan2(d.y, d.x))))


def build_bird():
    C = collection("CRE-03_fire_bird")
    root = empty("CRE-03_bird_root", (0, 0, 0), C)
    root.rotation_mode = "XYZ"
    mb = MB()
    mb.ell((0, 0, 0), (66, 270, 56), BIRD_CORE, 24, 12)
    mb.seg((0, 110, 12), (0, 175, 40), 24, 17, BIRD_MID, 12)
    for k in range(5):  # the tail
        a = math.radians(-90 + (k - 2) * 9)
        d = Vector((math.cos(a), math.sin(a), 0))
        L = 300 + 60 * (2 - abs(k - 2))
        mb.ell(Vector((0, -110, 0)) + d * L / 2, (50, L, 6), BIRD_MID if k % 2 else BIRD_EDGE, 12, 6,
               (0, 0, math.degrees(math.atan2(d.y, d.x)) - 90))
    mb.build("CRE-03_body", C, root)
    head = empty("CRE-03_head_pivot", (0, 175, 40), C, root)
    mb = MB()
    mb.ell((0, 18, 6), (44, 70, 42), BIRD_CORE, 16, 8)
    mb.seg((0, 48, 4), (0, 92, -6), 9, 0.5, BIRD_MID, 10)
    for k in range(3):
        mb.ell((0, -30 - 18 * k, 26 + 10 * k), (14, 90, 6), BIRD_EDGE, 10, 5, (20 + 8 * k, 0, 0))
    mb.build("CRE-03_head", C, head)
    shoulders = {}
    anchors = {}
    for side, nm in ((-1, "L"), (1, "R")):
        sh = empty(f"CRE-03_shoulder_{nm}", (side * 26, 40, 12), C, root)
        sh.rotation_mode = "XYZ"
        mb = MB()
        wing(mb, side)
        mb.build(f"CRE-03_wing_{nm}", C, sh)
        shoulders[side] = sh
        anchors[nm] = empty(f"CRE-03_chain_anchor_{nm}", (side * 300, 10, 0), C, sh)
    anchors["neck"] = empty("CRE-03_chain_anchor_neck", (0, 140, 26), C, root)
    anchors["tail"] = empty("CRE-03_chain_anchor_tail", (0, -200, 0), C, root)

    path = [
        (36.0, (-350, 700, 1300), (-30, 0, 180)),
        (39.5, (-220, 300, 640), (-30, 0, 180)),
        (43.0, (-750, -250, 200), (-10, -20, 225)),
        (47.5, (-50, -520, 130), (0, 15, 270)),
        (52.0, (850, -620, 160), (5, 10, 270)),
        (56.0, (700, -100, 350), (10, -20, 360)),
        (62.0, (150, 350, 450), (0, -25, 450)),
        (68.0, (0, 220, 430), (0, 0, 540)),
        (74.0, (0, 90, 420), (0, 0, 540)),
        (78.0, (0, 50, 400), (12, 0, 540)),
        (82.0, (0, 35, 385), (-6, 0, 540)),
        (88.0, (40, -20, 160), (-25, 10, 560)),
        (92.0, (55, -45, 85), (-15, -20, 570)),
        (95.5, (45, -40, 62), (-10, -35, 575)),
        (98.0, (25, -20, 65), (0, -10, 560)),
        (100.0, (10, -5, 62), (-30, 0, 540)),
        (105.0, (0, 0, -340), (-80, 0, 540)),
    ]
    for t, loc, rot in path:
        kloc(root, t, loc)
        krot(root, t, rot)
    show(root, 35.5, 105.5)
    for o in [root] + [c for c in root.children_recursive]:
        if o.type == "MESH":
            show(o, 35.5, 105.5)

    def flap(t):
        if t < 74:
            return 26, 1.7
        if t < 82:
            return 38, 0.9   # chained: it fights harder
        if t < 100:
            return 34, 1.1
        return 0, 1.0
    t = 35.5
    while t <= 106:
        amp, per = flap(t)
        phi = amp * math.sin(2 * math.pi * t / per)
        if t >= 100:
            phi = 70 * min(1.0, (t - 100) / 3)  # the wings fold as it goes under
        for side, sh in shoulders.items():
            krot(sh, t, (0, side * phi, 0))
        t += 0.25
    krot(head, 76.5, (0, 0, 0))
    krot(head, 78.0, (-28, 0, 14))   # its head turns toward her voice
    krot(head, 81.0, (-30, 0, 10))
    krot(head, 83.0, (0, 0, 0))
    return root, anchors


# ============================================================================ beam, chains, sparks, fires
def build_fx(bird_anchors):
    C = collection("FX-20_beam_and_chains")
    mb = MB()
    mb.cyl((0, 0, 550), 5.5, 1900, BEAM, 24)
    beam = mb.build("FX-20_beam", C)
    beam.location = (0, 0, 0)
    kscale(beam, 69.4, (1, 1, 0.001))
    kscale(beam, 70.2, (1, 1, 1))
    show(beam, 69.3, 113.0)
    kemit(BEAM, 104.0, 1.0)
    kemit(BEAM, 110.0, 0.0)
    mb = MB()
    mb.cyl((0, 0, 0.3), 1.0, 0.4, FLASH, 48)
    flash = mb.build("FX-20_ground_flash", C)
    kscale(flash, 69.4, (1, 1, 1))
    kscale(flash, 70.4, (90, 90, 1))
    show(flash, 69.4, 71.6)
    order = ["L", "R", "neck", "tail"]
    for i, nm in enumerate(order):
        t0 = 74.2 + i * 0.45
        mb = MB()
        mb.cyl((0, 0.5, 0), 1.3, 1.0, CHAIN, 10, (90, 0, 0))
        ch = mb.build(f"FX-20_chain_{nm}", C)
        ch.location = (0, 0, 40)
        head = empty(f"FX-20_chain_head_{nm}", (0, 0, 60 + 50 * i), C)
        cl = head.constraints.new("COPY_LOCATION")
        cl.target = bird_anchors[nm]
        cl.influence = 0.0
        cl.keyframe_insert("influence", frame=F(t0))
        cl.influence = 1.0
        cl.keyframe_insert("influence", frame=F(t0 + 2.4))
        st = ch.constraints.new("STRETCH_TO")
        st.target = head
        st.rest_length = 1.0
        st.volume = "NO_VOLUME"
        show(ch, t0, 112.0)
        if nm in ("L", "R"):
            mb = MB()
            mb.torus((0, 0, 0), 46, 3.2, CHAIN, 48, 6)
            ring = mb.build(f"FX-20_wing_bind_{nm}", C, bird_anchors[nm])
            ring.rotation_euler = (0, math.radians(90), 0)
            kscale(ring, t0 + 2.2, 0.01)
            kscale(ring, t0 + 3.0, 1.0)
            show(ring, t0 + 2.2, 105.5)
    kemit(CHAIN, 104.0, 1.0)
    kemit(CHAIN, 111.5, 0.0)

    # the falling stone and the sparks the wing shatters it into
    S = collection("FX-18_stone_and_sparks")
    mb = MB()
    mb.box((0, 0, 0), (3.0, 2.6, 2.4), STONE, (12, 20, 8))
    stone = mb.build("FX-18_falling_stone", S)
    top = SE_TOWER + Vector((-6, 6, 60))
    hit = GIRL + Vector((4, -4, 14))
    kloc(stone, 90.0, top)
    kloc(stone, 93.2, top.lerp(hit, 0.45) + Vector((0, 0, 4)))
    kloc(stone, 95.5, hit)
    krot(stone, 90.0, (0, 0, 0))
    krot(stone, 95.5, (140, 60, 30))
    show(stone, 89.8, 95.55)
    rng = random.Random(3)
    for k in range(70):
        mb = MB()
        mb.box((0, 0, 0), (0.35, 0.35, 0.35), SPARK)
        sp = mb.build(f"FX-18_spark_{k}", S)
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 1))).normalized() * rng.uniform(6, 18)
        kloc(sp, 95.5, hit)
        kloc(sp, 96.3, hit + v * 0.9)
        kloc(sp, 97.6, hit + v * 1.6 + Vector((0, 0, -5)))
        kloc(sp, 100.0, hit + v * 2.0 + Vector((0, 0, -12)))
        show(sp, 95.5, 100.5)
    for k in range(36):  # sparks still drifting round her, at her height, in the crawl
        mb = MB()
        mb.box((0, 0, 0), (0.06, 0.06, 0.06), SPARK)
        sp = mb.build(f"FX-18_drift_{k}", S)
        p = GIRL.lerp(CRACK, rng.uniform(-0.2, 1.1)) + Vector((rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(0.8, 3)))
        kloc(sp, 116.5, p)
        kloc(sp, 124.0, p + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), -0.6)))
        kloc(sp, 133.0, p + Vector((rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4), -max(0.2, p.z - 0.2))))
        show(sp, 116.5, 133.5)

    # the hungry districts catch fire as the bird sweeps over them
    Fc = collection("FX-18_district_fires")
    for k in range(130):
        x, y = rng.uniform(-950, 950), rng.uniform(-1250, -300)
        t_on = 44.0 + (x + 950) / 1900 * 8.0 + rng.uniform(-0.4, 0.6)
        mb = MB()
        h = rng.uniform(14, 40)
        mb.seg((0, 0, 0), (0, 0, h), h * 0.32, 0.3, FIRE, 8)
        mb.ell((0, 0, h * 0.2), (h * 0.7, h * 0.7, h * 0.3), FIRE, 8, 4)
        f = mb.build(f"FX-18_fire_{k}", Fc, loc=(x, y, 12))
        kscale(f, t_on, (1, 1, 0.01))
        kscale(f, t_on + 0.7, (1, 1, 1))
        t = t_on + 0.7
        while t < 76:
            kscale(f, t, (1, 1, rng.uniform(0.75, 1.15)))
            t += 0.35
        show(f, t_on, None)


# ============================================================================ sky and light
def build_sky():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("prologue_sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    out = nt.nodes["World Output"]
    for nd in list(nt.nodes):
        if nd != out:
            nt.nodes.remove(nd)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    bgs = []
    for stops in ([(0.0, (0.95, 0.28, 0.07)), (0.12, (0.6, 0.08, 0.03)), (0.45, (0.2, 0.02, 0.02)), (1.0, (0.05, 0.01, 0.015))],
                  [(0.0, (0.36, 0.3, 0.33)), (0.2, (0.17, 0.15, 0.21)), (1.0, (0.035, 0.035, 0.06))]):
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        el = ramp.color_ramp.elements
        el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
        el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]:
            e = el.new(p)
            e.color = (*c, 1)
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        bg = nt.nodes.new("ShaderNodeBackground")
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bgs.append(bg)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(bgs[0].outputs[0], mix.inputs[1])
    nt.links.new(bgs[1].outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    fac = mix.inputs["Fac"]
    for t, v in ((0, 0.0), (106.0, 0.0), (110.5, 1.0)):
        fac.default_value = v
        fac.keyframe_insert("default_value", frame=F(t))
    st = bgs[0].inputs["Strength"]
    for t, v in ((0, 1.0), (33.0, 1.0), (33.6, 1.7), (34.3, 0.75), (35.0, 1.5), (35.8, 0.85), (36.6, 1.25), (37.5, 1.0)):
        st.default_value = v  # the red sky ripples
        st.keyframe_insert("default_value", frame=F(t))
    for t, c in ((0, (0.42, 0.07, 0.035)), (106.0, (0.42, 0.07, 0.035)), (110.5, (0.12, 0.11, 0.14))):
        w.color = c
        w.keyframe_insert("color", frame=F(t))
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.name = "sun_dusk"
    sun.rotation_euler = (math.radians(82), 0, math.radians(-90))  # low, from the west
    for t, e, c in ((0, 3.0, (1.0, 0.45, 0.22)), (106.0, 3.0, (1.0, 0.45, 0.22)), (110.5, 1.1, (0.7, 0.68, 0.82))):
        sun.data.energy = e
        sun.data.color = c
        sun.data.keyframe_insert("energy", frame=F(t))
        sun.data.keyframe_insert("color", frame=F(t))
    sun.data.angle = math.radians(3)


# ============================================================================ cameras
def look(loc, at, prev=None):
    e = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if prev is not None:
        e.make_compatible(prev)
    return e


def shot(name, p0, l0, p1=None, l1=None, lens=35, lens1=None, mid=None):
    t0, t1 = T[name]
    cd = bpy.data.cameras.new("cam_" + name)
    cd.lens = lens
    cd.clip_start = 0.02 if Vector(p0).z < 5 else 0.5
    cd.clip_end = 30000
    cam = bpy.data.objects.new("shot_" + name, cd)
    bpy.context.scene.collection.objects.link(cam)
    keys = [(t0, p0, l0, lens)] + (mid or []) + [(t1, p1 or p0, l1 or l0, lens1 or lens)]
    prev = None
    for t, p, lk, ln in keys:
        cam.location = p
        cam.rotation_euler = look(p, lk, prev)
        prev = cam.rotation_euler.copy()
        cam.keyframe_insert("location", frame=F(t))
        cam.keyframe_insert("rotation_euler", frame=F(t))
        cd.lens = ln
        cd.keyframe_insert("lens", frame=F(t))
    m = bpy.context.scene.timeline_markers.new(name, frame=F(t0))
    m.camera = cam
    cam["note"] = [s[3] for s in SHOTS if s[0] == name][0]
    return cam


def build_cameras(old_man_pos, out):
    K, G, C, W, M = KING, GIRL, CRACK, WOMAN, MOTHER
    V = Vector
    shot("black", (0, -225, 92), (0, 120, 70))
    shot("wide", (0, -225, 92), (0, 120, 70), (0, -195, 84), (0, 120, 72), 28)
    shot("crowd", M + V((5.5, -6.5, 1.55)), M + V((0, 0, 1.25)), M + V((3.2, -7.2, 1.5)), M + V((0, 0, 1.25)), 40)
    O = old_man_pos
    shot("grains", O + out * 4.5 + V((0.8, 0, 0.9)), O + V((0, 0, 0.45)) + out * 0.3,
         O + out * 2.8 + V((0.5, 0, 0.7)), O + V((0, 0, 0.4)) + out * 0.3, 45)
    shot("king", K + V((4.5, -10, 0.2)), K + V((0, -4, 1.7)), K + V((3.0, -7.5, 0.9)), K + V((0.1, -4.4, 1.9)), 50)
    shot("sky", (20, -115, 1.7), (0, 150, 330), (22, -118, 1.7), (-20, 150, 360), 18)
    shot("burst", (40, -120, 30), (-200, 330, 820), (40, -130, 30), (-330, -60, 260), 14)
    shot("sweep", (-180, -300, 70), (-700, -430, 150), (-140, -320, 70), (750, -620, 160), 22)
    shot("machine", (0, -178, 34), (0, 0, 4), (0, -150, 27), (0, 0, 14), 28)
    shot("woman", W + V((3.5, -8, -1.8)), W + V((0, 0, 1.45)), W + V((1.2, -2.8, 0.6)), W + V((0.25, -0.65, 1.85)), 45, 55,
         mid=[(64.5, W + V((2.5, -6, -0.8)), W + V((0, -0.2, 1.55)), 48)])
    shot("needle", (50, -212, 50), (0, 0, 40), (46, -200, 48), (0, 0, 130), 28)
    shot("chains", (45, -115, 6), (0, 20, 380), (32, -102, 6), (0, 40, 400), 18)
    shot("drag", (-140, -205, 40), (20, -10, 260), (-132, -196, 37), (65, -45, 70), 22)
    shot("save", G + V((-7, 6, 1.3)), G + V((5, -4, 9)), G + V((-6.5, 5.5, 1.2)), G + V((3, -3, 5)), 24)
    shot("under", (0, -200, 110), (0, 0, 30), (0, -192, 102), (0, 0, -10), 30)
    shot("still", K + V((0.4, -7.0, 1.95)), K + V((0, -4, 1.9)), K + V((0.35, -6.6, 1.95)), K + V((0, -4, 1.9)), 60)
    shot("nomore", G + V((-26, -16, 1.7)), G + V((0, 8, 2.0)), G + V((-23, -15, 1.7)), G + V((0, 8, 2.2)), 30)
    shot("crawl", G + V((1.2, -1.2, 0.45)), C + V((0, 0, 0.15)), C + V((0.32, -0.42, 0.1)), C + V((0, 0.1, 0)), 22,
         mid=[(129.0, C + V((1.0, -1.25, 0.34)), C, 22), (131.0, C + V((0.9, -1.1, 0.3)), C, 22)])
    shot("ear", C + V((0.75, -0.55, 0.28)), C + V((0.05, 0.08, 0.12)), C + V((0.6, -0.45, 0.24)), C + V((0.05, 0.08, 0.12)), 40)
    shot("rise", C + V((1.2, -1.5, 2.5)), C, (40, -60, 1750), (0, 0, 0), 30,
         mid=[(146.0, C + V((6, -9, 30)), C + V((0, 0, 0)), 30)])
    shot("title", (40, -60, 1750), (0, 0, 0))


# ============================================================================ build and render
def build():
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, F(END)
    build_sky()
    city, gran, crack = build_city()
    root = build_machine()
    girl, prone, O, out = build_people(gran)
    build_king()
    build_woman(root)
    bird, anchors = build_bird()
    build_fx(anchors)
    build_cameras(O, out)
    return sc


def setup_render(sc):
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    if ENGINE == "cycles":
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = int(opt("--samples", 12))
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 3
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 1
        sc.cycles.transmission_bounces = 1
        sc.cycles.use_light_tree = True
    else:
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light = "STUDIO"
        sh.color_type = "MATERIAL"
        sh.show_shadows = True
        sh.shadow_intensity = 0.55
        sh.show_cavity = True
        sh.cavity_type = "BOTH"
        sh.show_specular_highlight = True
        sc.display.light_direction = (-0.7, 0.2, 0.45)
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass


def main():
    os.makedirs(FRAMES, exist_ok=True)
    sc = build()
    setup_render(sc)
    with open(os.path.join(DIR, "timeline.json"), "w") as f:
        json.dump({"fps": FPS, "end": END, "frames": F(END), "res": RES, "engine": ENGINE, "shots": SHOTS,
                   "cards": CARDS, "lines": LINES, "beats": BEATS}, f, indent=1)
    blend = os.path.join(DIR, "prologue.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if "--fbx" in sys.argv:  # the set only, at rest: no baked animation (that took hours)
        bpy.ops.object.select_all(action="DESELECT")
        for o in sc.objects:
            if o.type == "MESH" and any(c.name in ("SET-30_white_city", "SET-31_machine") for c in o.users_collection):
                o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, "prologue_set.fbx"), use_selection=True, apply_unit_scale=True,
                                 apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z", bake_anim=False)
    if "--no-render" in sys.argv:
        return
    if "--stills" in sys.argv:
        for name, t0, t1, _ in SHOTS:
            for frac in (0.25, 0.75):
                t = t0 + (t1 - t0) * frac
                sc.frame_set(F(t))
                sc.render.filepath = os.path.join(DIR, "stills", f"{t:06.2f}_{name}.png")
                bpy.ops.render.render(write_still=True)
        return
    rng = opt("--frames")
    if rng:
        a, b = (float(v) for v in rng.split("-"))
        sc.frame_start, sc.frame_end = F(a), F(b)
    sc.render.filepath = os.path.join(FRAMES, "f_")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()

"""Shared helpers for the Five Hearts scene layouts (Scripts/blender/scenes/loc_*.py).

Each loc_<name>.py builds one Chapter 1 or 2 location at true scale around the numbers in
jaladhi_constants.py, so it agrees with the whole-town scale model. It then:
- places a see-through slot (fh_common.slot) for every build-list asset staged there,
- marks where the characters stand at the key beats (capsules named char_<name>_<scene>),
- puts a camera on each key shot the script describes (fh_common.shot, named by scene and beat),
- renders every shot with Workbench into Renders/blender/scenes/<loc>/, makes a contact sheet
  with each shot's note under it, writes manifest.json and saves a .blend.

Units are metres; +Y is north; +X is east; z = 0 is sea level.
Flags every loc script understands: --fast (half-size renders), --only <text> (render only the
shots whose name contains it), --norender (build and save only).

Numbers the scale model draws but jaladhi_constants.py doesn't hold yet are defined below under
"Proposed constants" and listed in Docs/build/scene-layouts.md, so they can move into the
constants file once approved.
"""
import csv
import json
import math
import os
import random
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # Scripts/blender, for fh_common and the constants

import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import fh_common as fh  # noqa: E402
from fh_common import arg, box, cyl, limb, sphere, collection, out_dir, save_blend, OUT, REPO  # noqa: E402,F401
import jaladhi_constants as J  # noqa: E402

FAST = arg("--fast")
NORENDER = arg("--norender")
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
W, H = (480, 270) if FAST else (960, 540)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------------------- proposed constants
# The scale model (jaladhi_layout.py) draws these, or the scripts need them, but they are not in
# jaladhi_constants.py yet. Each is listed in Docs/build/scene-layouts.md.
S_ = J.SHOULDER_Z

# The kings' arms as joint chains [shoulder, elbow, wrist], copied from the scale model's poses.
KING_ARMS = {
    "king1_east": {"left": [(205, 30, S_), (232, 4, 1), (214, -30, 14)],
                   "right": [(125, 30, S_), (112, 14, -40), (106, -12, -95)]},
    "king2_middle": {"left": [(40, 0, S_), (66, -36, -24), J.MARKET_WRIST],
                     "right": [(-40, 0, S_), (-62, -40, -20), (-55, -84, -1)]},
    "king3_west": {"left": [(-135, 25, S_), (-124, 12, -40), (-118, -10, -95)],
                   "right": [(-215, 25, S_), (-232, 18, 62), (-226, 8, 112)]},
}
FIRST_KING_ELBOW = KING_ARMS["king1_east"]["left"][1]
THIRD_KING_WRIST = KING_ARMS["king3_west"]["right"][2]

# Old ship hulls moored as harbours (x, y, heading in degrees), from the scale model.
HARBOUR_HULLS = [(-130, -150, 10), (-40, -175, -4), (60, -170, 6), (150, -150, -12), (230, -110, 30)]
HULL_SIZE = (78, 13, 9)

# The market hand: finger order now lives in jaladhi_constants (thumb east, little finger west).
MARKET_FINGERS = J.MARKET_FINGERS
MARKET_WRIST_ANGLE = 100      # where the forearm meets the bowl (MARKET_WRIST lies here)
MARKET_GATE_ANGLE = 120       # the market gate landing, just west of the wrist, where the bridge lands
MARKET_GATE_Z = J.MARKET_FLOOR_Z
STEPS_HEADING = 135           # the water steps run down north-west from the gate landing
STEPS_RISE = J.MARKET_FLOOR_Z + 0.4   # from the landing down to 0.4 m below the water
FERRY_STEPS_ANGLE = -8        # the far-side water steps (ferry raft), outside the hand between thumb and index
SLIPWAY_ANGLE = -168          # Mohan's slipway, cut into the outside of the little finger
DHRUV_MOORING_ANGLE = -132    # past the slipway, outside the ring finger

# The old drowned street the racers swim, east-west (now in jaladhi_constants).
RACE_STREET_X, RACE_STREET_W, AVENUE_Z = J.RACE_STREET_X, J.RACE_STREET_W, J.AVENUE_Z

# The black ship lies bow north, so its dais (Chapter 2) faces the market steps across the gap.
BLACK_SHIP_LEN, BLACK_SHIP_BEAM = 55, 10
WHITE_SHIP_LEN, WHITE_SHIP_BEAM = 75, 14

# The Held Sea wall (Chapter 2, scene 5): a ring round the town, nearest in the north-east where a
# drowned tower stands inside its thin near shoulder. Set by how it looks from the steps.
HELD_SEA_CENTER = (60, -300)
HELD_SEA_H = 900
HELD_SEA_TOWER = (900, 1000)   # the hero tower inside the near shoulder (SET-21)
# The ring passes through the hero tower, so its radius comes from the tower: about 1,548 m
# (Astra's check; a flat 1,500 m would miss the tower by about 48 m).
HELD_SEA_R = math.dist(HELD_SEA_CENTER, HELD_SEA_TOWER)

# The Gate at the foot of the abyss's south wall, and the rim depth (now in jaladhi_constants).
GATE_Y_PROPOSED = J.GATE_Y
RIM_Z = J.RIM_Z

# Neela's breakfast deck, a hand's height above the water (now jaladhi_constants.NEELA_DECK_Z).
NEELA_LOW_DECK_Z = J.NEELA_DECK_Z
NEELA_PORCH_Z = J.NEELA_FLOOR_Z   # the deck round the house at floor level, where the hunt happens

# ---------------------------------------------------------------------------- state
S = {"loc": None, "title": "", "sky": (0.62, 0.78, 0.92), "slots": [], "shots": [], "plans": [],
     "chars": [], "paths": []}
C = {}
COLLS = ("massing", "kings", "water", "slots", "fx", "chars", "labels", "big_labels", "char_labels", "paths", "cams",
         "section_only")

SKY_DAY = (0.62, 0.78, 0.92)
SKY_GOLD = (0.95, 0.74, 0.48)
SKY_DUSK = (0.55, 0.42, 0.52)
SKY_NIGHT = (0.03, 0.04, 0.10)
SEA_SHALLOW = (0.08, 0.42, 0.46)
SEA_MID = (0.03, 0.22, 0.30)
SEA_DEEP = (0.01, 0.06, 0.12)
SEA_BLACK = (0.0, 0.01, 0.02)

_build = {}


def build_names():
    """id -> name from the build list, so labels and the doc use the tracker's own names."""
    if not _build:
        p = os.path.join(REPO, "Docs", "build", "chapters-01-02-build-list.csv")
        with open(p, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                _build[r["id"]] = r["name"]
    return _build


# ---------------------------------------------------------------------------- scene set-up
def sun_dir(azimuth, elevation):
    """A light direction from a compass azimuth (0 north, 90 east) and an elevation, in degrees."""
    a, e = math.radians(azimuth), math.radians(elevation)
    return (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))


def begin(loc, title, sky=SKY_DAY, sun=(115, 18)):
    """Reset Blender and set up a Workbench layout scene for one location."""
    fh.reset_scene()
    fh._mats.clear()
    fh._slot_mats.clear()
    S.update(loc=loc, title=title, sky=sky, slots=[], shots=[], plans=[], chars=[], paths=[])
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_shadows = True
    sh.shadow_intensity = 0.35
    sh.show_object_outline = True
    sh.object_outline_color = (0.04, 0.04, 0.04)
    sh.show_specular_highlight = False
    sc.display.light_direction = sun_dir(*sun)
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("sky")
    w.color = sky
    sc.world = w
    for n in COLLS:
        C[n] = collection(n)
    build_names()
    return sc


PALETTE = {
    "stone": ((0.66, 0.60, 0.50), 1), "stone_wet": ((0.22, 0.40, 0.40), 1), "stone_deep": ((0.08, 0.20, 0.24), 1),
    "carved": ((0.50, 0.47, 0.40), 1), "ruin": ((0.05, 0.12, 0.15), 1), "city": ((0.07, 0.26, 0.29), 1),
    "tower": ((0.40, 0.46, 0.47), 1), "glass": ((0.55, 0.75, 0.80), 0.35),
    "wood": ((0.47, 0.32, 0.18), 1), "wood_dark": ((0.30, 0.20, 0.12), 1), "plank": ((0.60, 0.46, 0.30), 1),
    "tin": ((0.60, 0.62, 0.64), 1), "blue_door": ((0.10, 0.30, 0.80), 1), "hull": ((0.42, 0.24, 0.16), 1),
    "black_ship": ((0.06, 0.06, 0.07), 1), "white_ship": ((0.94, 0.92, 0.86), 1), "gold": ((0.88, 0.68, 0.25), 1),
    "rope": ((0.62, 0.52, 0.34), 1), "cloth": ((0.80, 0.34, 0.18), 1), "cloth2": ((0.20, 0.52, 0.62), 1),
    "cloth3": ((0.85, 0.75, 0.35), 1), "coral": ((0.92, 0.50, 0.52), 1), "weed": ((0.22, 0.42, 0.22), 1),
    "water": ((0.02, 0.50, 0.55), 0.45), "water_fx": ((0.10, 0.75, 0.80), 0.22), "lamp": ((1.0, 0.80, 0.35), 1),
    "yellow": ((0.95, 0.80, 0.10), 1), "red": ((0.85, 0.12, 0.10), 1), "white": ((1, 1, 1), 1),
    "dark": ((0.03, 0.03, 0.04), 1), "label": ((1.0, 1.0, 1.0), 1), "path": ((0.20, 1.0, 0.35), 1),
    "path2": ((1.0, 1.0, 1.0), 1), "sand": ((0.55, 0.50, 0.38), 1), "mosaic": ((0.85, 0.60, 0.30), 1),
}


def M(key):
    c, a = PALETTE[key]
    return fh.mat("m_" + key, c, 0.8, alpha=a)


def fix_alpha():
    """Workbench blends see-through materials only when they say so."""
    for m in bpy.data.materials:
        if m.diffuse_color[3] < 0.999:
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                m.blend_method = "BLEND"


# ---------------------------------------------------------------------------- shapes
def plane(name, center, size, m, coll=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=center, rotation=tuple(math.radians(r) for r in rot))
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    return fh._finish(o, name, m, coll or C["massing"])


def water(center=(0, 0), size=4000, z=J.SEA):
    """The sea surface, and far below it a dark backstop so deep water never shows the sky through it."""
    deep = fh.mat("m_deep_backstop", (0.02, 0.08, 0.13), 0.9)
    plane("deep_backstop", (center[0], center[1], -900), (40000, 40000), deep, C["massing"])
    return plane("sea_surface", (center[0], center[1], z), (size, size), M("water"), C["water"])


def seabed(center, size, z=J.CITY_Z, m="city", name="drowned_floor"):
    return plane(name, (center[0], center[1], z), size, M(m), C["massing"])


def section_water(center, size, bottom):
    """Tinted water from the surface down to bottom, seen only in side sections."""
    m = fh.mat("m_section_water", (0.05, 0.45, 0.60), 0.5, alpha=0.25)
    return box("section_water", (center[0], center[1], bottom / 2), (size[0], size[1], -bottom), m, C["section_only"])


def beam(name, a, b, w, h, m, coll=None):
    """A straight box from point a to point b (planks, ramps, ropes, ledges), w wide and h thick."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))   # built at the origin, then placed:
    o = bpy.context.object                                         # transform_apply would bake a location
    o.scale = (w, d.length, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d.normalized())
    o.location = (a + b) / 2
    return fh._finish(o, name, m, coll or C["massing"])


def polar(center, angle_deg, r, z=0.0):
    a = math.radians(angle_deg)
    return (center[0] + r * math.cos(a), center[1] + r * math.sin(a), z)


def depth_mat(z):
    return M("stone") if z > -3 else (M("stone_wet") if z > -40 else M("stone_deep"))


def house(name, x, y, z, w=7, d=6, h=4.0, rot=0, coll=None, door=None):
    """A salvage stilt house: a wooden box, a tin roof, stilts to the drowned roofs below."""
    coll = coll or C["massing"]
    box(name, (x, y, z + h / 2), (w, d, h), M("wood"), coll, rot=(0, 0, rot))
    box(name + "_roof", (x, y, z + h + 0.25), (w + 0.8, d + 0.8, 0.4), M("tin"), coll, rot=(0, 0, rot))
    if z > 0.5:
        for sx in (-1, 1):
            for sy in (-1, 1):
                ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
                ox, oy = sx * (w / 2 - 0.4), sy * (d / 2 - 0.4)
                cyl(f"{name}_stilt", (x + ox * ca - oy * sa, y + ox * sa + oy * ca, (z - 8) / 2), 0.18, z + 8,
                    M("wood_dark"), coll, verts=6)
    return name


def pts_along(a, b, step):
    a, b = Vector(a), Vector(b)
    n = max(1, int((b - a).length / step))
    return [a.lerp(b, i / n) for i in range(n + 1)]


def path(name, points, m="path", r=0.25, step=None, when=None):
    """A dotted line of small balls through points (a route, a drift, a cable). when: the scene ids
    whose shots show it (plans always do)."""
    pts = []
    for i in range(len(points) - 1):
        seg = pts_along(points[i], points[i + 1], step or max(1.0, r * 6))
        pts += seg if i == 0 else seg[1:]
    for i, p in enumerate(pts):
        o = sphere(f"path_{name}_{i:03d}", tuple(p), (2 * r,) * 3, M(m), C["paths"])
        o["when"] = ",".join(when) if when else "never"
    S["paths"].append({"name": name, "points": [tuple(round(c, 2) for c in p) for p in points],
                       "when": list(when or [])})


# ---------------------------------------------------------------------------- labels, slots and characters
def _label(txt, loc, size, coll, m="label"):
    bpy.ops.object.text_add(location=loc)
    o = bpy.context.object
    o.data.body = txt
    o.data.size = size
    o.data.align_x = "CENTER"
    o.data.align_y = "BOTTOM"
    o.name = "label_" + txt[:30]
    o.data.materials.append(M(m))
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    con = o.constraints.new("TRACK_TO")
    con.track_axis = "TRACK_Z"
    con.up_axis = "UP_Y"
    return o


CAT_COLORS = {"SET": (0.98, 0.55, 0.12), "PROP": (1.0, 0.88, 0.15), "BOAT": (0.92, 0.22, 0.18),
              "FX": (0.45, 0.40, 1.0), "CRE": (0.95, 0.30, 0.75)}


def slot(aid, center, size, rot=(0, 0, 0), part="", alpha=None, label=True, lsize=None, when=None):
    """A see-through placeholder for build-list asset aid (e.g. 'PROP-08'), at its real size.
    part says which piece of the asset this is when one asset has several slots here. when lists
    the scene ids it exists in (e.g. ('2.8',)); shots of other scenes hide it, plans show it."""
    names = build_names()
    if aid not in names:
        raise ValueError(f"{aid} is not in the build list")
    cat = aid.split("-")[0]
    big = max(size) > 30
    a = alpha if alpha is not None else (0.10 if big else 0.32)
    col = CAT_COLORS[cat]
    col = (col[0], col[1], round(col[2] - (0.002 if a < 0.2 else 0.0), 3))  # one material per see-through level
    o = fh.slot(aid, center, size, coll=C["slots"], rot=rot, color=col, label=False)
    o.data.materials[0].diffuse_color = (*col, a)
    o["part"] = part
    o["build_name"] = names[aid]
    o["big"] = big and cat in ("SET", "BOAT")   # whole sets and ships are already drawn as massing
    if when:
        o["when"] = ",".join(when)
    if label:
        short = names[aid] if len(names[aid]) <= 30 else names[aid][:28] + "…"
        txt = f"{aid} {short}" + (f" · {part}" if part else "")
        ls = lsize or min(5.0, max(0.04, 0.07 * (size[0] * size[1] * size[2]) ** (1 / 3)))
        lab = _label(txt, (center[0], center[1], center[2] + size[2] / 2 + ls * 0.6), ls,
                     C["big_labels"] if max(size) > 25 else C["labels"])
        lab["asset_id"] = aid
        if when:
            lab["when"] = ",".join(when)
    S["slots"].append({"id": aid, "name": names[aid], "part": part, "when": list(when or []),
                       "center": [round(v, 2) for v in center], "size": [round(v, 2) for v in size]})
    return o


# name: (colour, height in m)
CHARS = {
    "neela": ((0.10, 0.35, 0.95), 1.65), "varun": ((1.0, 0.55, 0.05), 1.32), "tara": ((1.0, 0.90, 0.10), 1.30),
    "revati": ((0.60, 0.25, 0.75), 1.55), "kavi": ((0.20, 0.80, 0.30), 1.75), "mohan": ((0.55, 0.35, 0.20), 1.70),
    "apprentice": ((0.78, 0.58, 0.36), 1.50), "dhruv": ((0.42, 0.42, 0.50), 1.78), "jaya": ((0.30, 0.58, 0.58), 1.72),
    "jaya_brother": ((0.22, 0.45, 0.45), 1.92), "bhairav": ((0.07, 0.07, 0.09), 1.95),
    "vasundhara": ((0.97, 0.97, 0.95), 1.70), "shamsher": ((0.72, 0.76, 0.80), 1.85), "gopal": ((0.60, 0.88, 0.40), 1.68),
    "old_man": ((0.86, 0.80, 0.68), 1.60), "ferry_woman": ((0.82, 0.45, 0.30), 1.62), "guard": ((0.15, 0.40, 0.72), 1.85),
    "mahanagar_soldier": ((0.95, 0.88, 0.60), 1.85), "hunter": ((0.80, 0.80, 0.74), 1.85), "crowd": ((0.55, 0.50, 0.45), 1.70),
    "kid": ((0.88, 0.62, 0.52), 1.25), "band": ((0.82, 0.30, 0.30), 1.75), "trumpet": ((0.95, 0.35, 0.30), 1.88),
    "ratnakar": ((0.10, 0.35, 0.60), 1.90), "buyer": ((0.50, 0.45, 0.32), 1.72), "rice_seller": ((0.72, 0.68, 0.40), 1.65),
    "diver": ((0.30, 0.62, 0.75), 1.75), "tithe_counter": ((0.30, 0.48, 0.72), 1.70), "lantern_girl": ((0.98, 0.60, 0.75), 1.15),
    "neighbour": ((0.62, 0.55, 0.42), 1.70), "herald": ((0.20, 0.45, 0.75), 1.75), "woman": ((0.70, 0.52, 0.48), 1.62),
}
POSE_H = {"stand": 1.0, "sit": 0.58, "kneel": 0.72, "crouch": 0.6, "lie": 1.0, "swim": 1.0}


def _capsule(name, r, h):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
    half = max(0.0, h / 2 - r)
    for v in bm.verts:
        if v.co.z > 1e-6:
            v.co.z += half
        elif v.co.z < -1e-6:
            v.co.z -= half
    cone = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r * 0.45, radius2=0.0, depth=r * 1.3)
    for v in cone["verts"]:  # point the nose along +Y, at head height
        x, y, z = v.co
        v.co = Vector((x, z + r * 0.95, -y + h / 2 - r * 0.7))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    C["chars"].objects.link(o)
    return o


def char(name, scene, pos, heading=0, pose="stand", label=True, tag=None):
    """A coloured capsule for a character at a key beat: char_<name>_<scene>. pos is where the
    body rests (feet standing, seat sitting, knees kneeling, body centre swimming). heading is the
    compass direction the face points (0 north, 90 east); the little cone is the nose."""
    col, h = CHARS.get(name, CHARS["crowd"])
    hh = h * POSE_H[pose]
    r = max(0.12, h * 0.12)
    oname = f"char_{tag or name}_{scene}"
    o = _capsule(oname, r, hh)
    m = fh.mat("char_" + name, col, 0.6)
    o.data.materials.append(m)
    x, y, z = pos
    if pose in ("lie", "swim"):
        o.location = (x, y, z + (r if pose == "lie" else 0))
        o.rotation_euler = (math.radians(-90), 0, -math.radians(heading))
    else:
        o.location = (x, y, z + hh / 2)
        o.rotation_euler = (0, 0, -math.radians(heading))
    o["scene"] = scene
    if label:
        top = z + (2 * r + 0.1 if pose in ("lie", "swim") else hh + 0.08)
        lab = _label((tag or name).replace("_", " "), (x, y, top), max(0.08, h * 0.09), C["char_labels"])
        lab["scene"] = scene
    S["chars"].append({"name": oname, "scene": scene, "pos": [round(v, 2) for v in pos], "heading": heading,
                       "pose": pose})
    return o


def crowd(scene, center, n, spread, z, seed=1, pose="stand", heading=0, jitter_h=40, name="crowd", label=False):
    rnd = random.Random(seed)
    for i in range(n):
        p = (center[0] + rnd.uniform(-spread[0], spread[0]) / 2, center[1] + rnd.uniform(-spread[1], spread[1]) / 2, z)
        char(name, scene, p, heading + rnd.uniform(-jitter_h, jitter_h), pose, label=label, tag=f"{name}{i:02d}")


# ---------------------------------------------------------------------------- cameras
def shot(sid, loc, look, lens=35, note="", bg=None, labels=True, char_labels=True, hide=(), scene=None, also=(),
         big_labels=False, hide_slots=(), big_slots=False):
    """A camera for one of the script's shots (fh_common.shot), registered for rendering. The shot
    shows the characters and timed slots of its scene (the id before the first '_', or scene=),
    plus any scenes listed in also."""
    cam = fh.shot(sid, loc, look, lens, note)
    for c in cam.users_collection:
        c.objects.unlink(cam)
    C["cams"].objects.link(cam)
    d = (Vector(look) - Vector(loc)).length
    cam.data.clip_start = max(0.01, min(1.0, d * 0.004))
    S["shots"].append({"id": sid, "cam": cam.name, "file": sid, "note": note, "lens": lens,
                       "loc": [round(v, 2) for v in loc], "look": [round(v, 2) for v in look],
                       "bg": bg, "labels": labels, "char_labels": char_labels, "hide": list(hide),
                       "scenes": [scene or sid.split("_")[0], *also], "big_labels": big_labels,
                       "hide_slots": list(hide_slots), "big_slots": big_slots})
    return cam


def plan(name, center, scale, note="", z=None, rot=0, bg=None, labels=True, side=None, hide=(), top=None, depth=None):
    """An orthographic layout view: top-down by default (top: hide everything above this height),
    or a cutaway section seen from side 'east'/'west'/'south'/'north', cut through center and
    showing depth metres beyond the cut."""
    loc = S["loc"]
    if side is None:
        z = z if z is not None else 800
        bpy.ops.object.camera_add(location=(center[0], center[1], z), rotation=(0, 0, math.radians(rot)))
    else:
        d = {"east": (1, 0), "west": (-1, 0), "south": (0, -1), "north": (0, 1)}[side]
        p = (center[0] + d[0] * 3000, center[1] + d[1] * 3000, center[2])
        bpy.ops.object.camera_add(location=p)
        bpy.context.object.rotation_euler = (Vector(center) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.context.object
    cam.name = f"plan_{loc}_{name}"
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    cam.data.clip_start = 1
    cam.data.clip_end = 10000
    if side is None and top is not None:
        cam.data.clip_start = max(0.1, z - top)
    if side is not None and depth is not None:   # a cutaway: everything from the cut plane to depth beyond it
        cam.data.clip_start, cam.data.clip_end = 3000, 3000 + depth
    cam["note"] = note
    for c in cam.users_collection:
        c.objects.unlink(cam)
    C["cams"].objects.link(cam)
    S["plans"].append({"id": f"plan_{name}", "cam": cam.name, "file": f"plan_{name}", "note": note,
                       "bg": bg, "labels": labels, "char_labels": False, "hide": list(hide), "scenes": None,
                       "big_labels": side is None, "top": side is None, "rot": rot, "hide_slots": [],
                       "big_slots": True})
    return cam


# ---------------------------------------------------------------------------- rendering
def _contact(items, out_path, cols=3, tile_w=480):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype(FONT, 13)
        head = ImageFont.truetype(FONT, 20)
    except Exception:
        font = head = ImageFont.load_default()
    tiles = []
    for p, title, note in items:
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB")
        im = im.resize((tile_w, int(im.height * tile_w / im.width)))
        lines = textwrap.wrap(f"{title}: {note}", width=tile_w // 7)[:5]
        band = 17 * len(lines) + 10
        t = Image.new("RGB", (tile_w, im.height + band), (22, 22, 22))
        t.paste(im, (0, 0))
        d = ImageDraw.Draw(t)
        for i, ln in enumerate(lines):
            d.text((6, im.height + 5 + 17 * i), ln, fill=(235, 235, 235) if i else (255, 210, 120), font=font)
        tiles.append(t)
    if not tiles:
        return None
    th = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (tile_w * cols, th * rows + 40), (12, 12, 12))
    ImageDraw.Draw(sheet).text((10, 8), f"{S['loc']}: {S['title']}", fill=(255, 255, 255), font=head)
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * tile_w, 40 + (i // cols) * th))
    sheet.save(out_path)
    return out_path


def _near_box(o, p, margin):
    """Is point p inside object o's bounding box grown by margin (in o's own axes)?"""
    q = o.matrix_world.inverted() @ Vector(p)
    xs, ys, zs = zip(*[tuple(v) for v in o.bound_box])
    return (min(xs) - margin <= q.x <= max(xs) + margin and min(ys) - margin <= q.y <= max(ys) + margin
            and min(zs) - margin <= q.z <= max(zs) + margin)


def render_all():
    """Render every plan and shot, make the contact sheet, write manifest.json, save the .blend."""
    loc = S["loc"]
    d = out_dir(f"scenes/{loc}")
    fix_alpha()
    sc = bpy.context.scene
    items = []
    labels = [o for o in bpy.data.objects if o.name.startswith("label_")]
    timed = [o for o in bpy.data.objects if "when" in o or "scene" in o]
    for it in S["plans"] + S["shots"]:
        if NORENDER or (ONLY and ONLY not in it["id"]):
            continue
        cam = bpy.data.objects[it["cam"]]
        sc.world.color = it["bg"] or S["sky"]
        for o in labels:
            for con in o.constraints:
                con.target = cam
                con.mute = bool(it.get("top"))   # plan views: labels lie flat, readable from above
            if it.get("top"):
                o.rotation_euler = (0, 0, math.radians(it.get("rot", 0)))
        scenes = it["scenes"]
        for o in timed:  # each shot shows only its own scene's characters and timed slots
            if scenes is None:
                o.hide_render = False
            elif "scene" in o:
                o.hide_render = o["scene"] not in scenes
            else:
                o.hide_render = not any(s in o["when"].split(",") for s in scenes)
        for o in C["slots"].objects:   # slots a shot's camera sits inside, and whole-set slots in shots
            if o.get("asset_id") in it["hide_slots"] or (o.get("big") and not it["big_slots"]):
                o.hide_render = True
            elif "when" not in o:
                o.hide_render = False
        inside = set()
        if scenes is not None:         # a shot never looks out through a slot its camera stands in
            cp = cam.matrix_world.translation
            for o in C["slots"].objects:
                if not o.hide_render and _near_box(o, cp, 0.8):
                    o.hide_render = True
                    inside.add(o.get("asset_id"))
        for o in labels:               # and the labels of slots hidden that way, and labels too close to read
            if o.get("asset_id") in it["hide_slots"]:
                o.hide_render = True
            elif "when" not in o and "scene" not in o:
                o.hide_render = False
            if scenes is not None and not o.hide_render:
                dist = (o.matrix_world.translation - cam.matrix_world.translation).length
                if dist < 22 * o.data.size:
                    o.hide_render = True
        hide = list(it["hide"])
        if it["id"].startswith("plan_") and it.get("top") is False:
            pass
        else:
            hide.append("section_only")
        if not it["labels"]:
            hide += ["labels", "big_labels"]
        if not it["big_labels"]:
            hide.append("big_labels")
        if not it["char_labels"]:
            hide.append("char_labels")
        p = fh.render(cam, f"scenes/{loc}/{it['file']}", W, H, engine="BLENDER_WORKBENCH", hide=hide)
        items.append((p, it["id"], it["note"]))
    if items and not ONLY:
        _contact(items, os.path.join(d, f"contact_{loc}.png"))
    man = {k: S[k] for k in ("loc", "title", "slots", "shots", "plans", "chars", "paths")}
    with open(os.path.join(d, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1)
    if not ONLY:
        save_blend(f"scenes/{loc}/loc_{loc}")
    print(f"[{loc}] slots {len(S['slots'])}, shots {len(S['shots'])}, plans {len(S['plans'])}, "
          f"characters {len(S['chars'])}")


# ---------------------------------------------------------------------------- the town's big pieces
def king_body(name, cx, cy, coll=None, houses=True, seed=0):
    """A 300 m king facing south, as in the scale model: chest breaking the water, head, crown."""
    coll = coll or C["kings"]
    box(f"{name}_chest", (cx, cy, S_ - 30), (82, 42, 60), depth_mat(S_ - 50), coll)
    box(f"{name}_belly", (cx, cy, -45), (64, 38, 110), M("stone_deep"), coll)
    cyl(f"{name}_neck", (cx, cy, S_ + 6), 11, 14, M("stone"), coll)
    sphere(f"{name}_head", (cx, cy - 2, S_ + 30), (28, 32, 38), M("stone"), coll)
    sphere(f"{name}_nose", (cx, cy - 18, S_ + 30), (5, 6, 9), M("stone"), coll)
    limb(f"{name}_crown", (cx, cy - 2, S_ + 46), (cx, cy - 2, S_ + 60), 14, 17, M("stone"), coll)
    for i in range(6):
        a = i * math.tau / 6
        limb(f"{name}_crownpt{i}", (cx + 15 * math.cos(a), cy - 2 + 15 * math.sin(a), S_ + 60),
             (cx + 17 * math.cos(a), cy - 2 + 17 * math.sin(a), S_ + 72), 3, 0.8, M("stone"), coll)
    if houses:
        rnd = random.Random(seed)
        for i in range(7):  # houses lashed to the crown like a hat made of homes
            a = i * math.tau / 7 + seed
            house(f"{name}_crown_h{i}", cx + 10 * math.cos(a), cy - 2 + 10 * math.sin(a), S_ + 60 + rnd.uniform(0, 3),
                  5, 4, 3.2, rot=math.degrees(a), coll=C["massing"])
        for i in range(8):  # and along the shoulders, where climbers string lanterns
            side = -1 if i % 2 else 1
            house(f"{name}_shoulder_h{i}", cx + side * rnd.uniform(22, 40), cy + rnd.uniform(-12, 8), S_ + 11,
                  6, 5, 3.6, rot=rnd.uniform(-20, 20), coll=C["massing"])


def arm(name, chain, coll=None):
    coll = coll or C["kings"]
    sh, el, wr = chain[:3]
    sphere(f"{name}_shoulder", sh, (26, 26, 26), depth_mat(sh[2]), coll)
    limb(f"{name}_upper", sh, el, 11, 9, depth_mat(min(sh[2], el[2])), coll)
    limb(f"{name}_fore", el, wr, 9, 7, depth_mat(min(el[2], wr[2])), coll)


def third_king_hand(coll=None):
    """The third king's raised right hand, fingers spread to the sky (SET-05), as in the scale model."""
    coll = coll or C["kings"]
    wr = THIRD_KING_WRIST
    sphere("king3_palm", wr, (24, 12, 26), M("stone"), coll)
    tips = []
    for f, (ox, oz) in enumerate(((-12, 20), (-4, 26), (4, 27), (12, 22), (-18, 6))):
        tip = (wr[0] + ox, wr[1], wr[2] + oz)
        limb(f"king3_finger{f}", (wr[0] + ox * 0.5, wr[1], wr[2] + 8), tip, 3.5, 2.8, M("stone"), coll)
        tips.append(tip)
    return tips


def palm(coll=None, detail=False):
    """The middle king's right hand held flat at sea level: the Palm (SET-12), fingers south,
    thumb on the east toward the market, at the scale model's numbers."""
    coll = coll or C["kings"]
    px, py = J.PALM_CENTER
    pw, pl = J.PALM_SIZE
    top = J.PALM_TOP_Z
    box("palm_flat", (px, py + pl * 0.18, top - 2.5), (pw, pl * 0.64, 5), M("stone"), coll)
    for f in range(4):
        fx = px - pw / 2 + 5 + f * (pw - 10) / 3
        box(f"palm_finger{f}", (fx, py - pl * 0.32, top - 2.7), (7.5, pl * 0.36, 4.6), M("stone"), coll)
    box("palm_thumb", (J.PALM_THUMB[0], J.PALM_THUMB[1], top - 2.6), (9, 22, 4.8), M("stone"), coll, rot=(0, 0, 30))
    return {"west_edge": px - pw / 2, "east_edge": px + pw / 2, "north": py + pl * 0.5, "south": py - pl * 0.5}


def ships(coll=None, dais=False, lit_windows=True):
    """The king's black ship (bow north) and the white Mahanagar ship outboard of it, as massing."""
    coll = coll or C["massing"]
    bx, by = J.BLACK_SHIP
    box("black_ship_hull", (bx, by, 1.5), (BLACK_SHIP_BEAM, BLACK_SHIP_LEN, 7), M("black_ship"), coll)
    box("black_ship_cabin", (bx, by - BLACK_SHIP_LEN / 2 + 9, 7.0), (8, 14, 4), M("black_ship"), coll)
    if lit_windows:  # the king's cabin windows face forward along the deck (Bhairav looks aft at them, 1.19)
        box("black_ship_windows", (bx, by - BLACK_SHIP_LEN / 2 + 16.1, 7.2), (6, 0.2, 1.0), M("lamp"), coll)
    cyl("black_ship_mast", (bx, by + 4, 16), 0.35, 22, M("dark"), coll, verts=8)
    if dais:
        box("black_ship_dais", (bx, by + BLACK_SHIP_LEN / 2 - 4, 5.8), (6, 5, 1.6), M("gold"), coll)
    wx, wy = J.WHITE_SHIP
    box("white_ship_hull", (wx, wy, 2.5), (WHITE_SHIP_BEAM, WHITE_SHIP_LEN, 9), M("white_ship"), coll)
    box("white_ship_house", (wx, wy - 10, 10.5), (11, 26, 7), M("white_ship"), coll)
    box("white_ship_bridge", (wx, wy - 4, 15.5), (9, 8, 3), M("white_ship"), coll)
    box("white_ship_trim", (wx, wy, 7.1), (WHITE_SHIP_BEAM + 0.2, WHITE_SHIP_LEN, 0.4), M("gold"), coll)
    return {"black_bow": (bx, by + BLACK_SHIP_LEN / 2, 5.0), "black_stern": (bx, by - BLACK_SHIP_LEN / 2, 5.0)}


def hulls(coll=None):
    coll = coll or C["massing"]
    for i, (x, y, r) in enumerate(HARBOUR_HULLS):
        box(f"harbour_hull{i}", (x, y, -1.5), HULL_SIZE, M("hull"), coll, rot=(0, 0, r))


def market_hand(coll=None, stalls=True, seed=3, keep_clear=()):
    """The middle king's cupped left hand at the waterline: the market bowl (SET-14), fingers curled
    up round it (anatomical order, see MARKET_FINGERS), the heel at the wrist where the gate and the
    water steps are. keep_clear: (x, y, r) circles where no generic stall goes (named stalls, cameras).
    Returns the key points."""
    coll = coll or C["kings"]
    mc = J.MARKET_CENTER
    R = J.MARKET_RADIUS
    fz = J.MARKET_FLOOR_Z
    cyl("market_bowl", (mc[0], mc[1], fz - 6), R, 12, M("stone"), coll, verts=48)
    sphere("market_back_of_hand", (mc[0], mc[1], fz - 12), (2 * R - 8, 2 * R - 8, 8), M("stone_wet"), coll)

    def rim_h(a):  # the hand's edge round the bowl: heel by the wrist, the thumb's mound, low between fingers
        a = (a + 360) % 360
        if 95 <= a <= 200:
            return fz + 1.1          # the heel of the hand, little-finger side (west): a low lip
        if 15 <= a < 95:
            return fz + 1.1 + 5.0 * math.sin(math.radians((a - 15) * 180 / 80))  # the thumb's mound
        return fz + 0.9
    for a in range(0, 360, 6):
        if abs(((a - MARKET_GATE_ANGLE + 180) % 360) - 180) < 5 or abs(((a - FERRY_STEPS_ANGLE + 180) % 360) - 180) < 4:
            continue  # openings: the market gate and the far-side water steps
        h = rim_h(a)
        p = polar(mc, a, R - 0.5)
        box(f"market_rim_{a:03d}", (p[0], p[1], (h + fz - 4) / 2), (3.4, 3.4, h - fz + 4), M("stone"), coll,
            rot=(0, 0, a))
    fingers = {}
    for name, ang in MARKET_FINGERS.items():
        if name == "thumb":
            base, kn, tip, r1, r2 = polar(mc, ang, R, -2), polar(mc, ang + 6, R + 4, 9), polar(mc, ang + 14, R + 1, 15), 5.0, 4.0
        elif name == "little":
            base, kn, tip, r1, r2 = polar(mc, ang, R, -3), polar(mc, ang, R + 3.2, 10), polar(mc, ang, R - 3, 17), 3.7, 3.1
        else:
            base, kn, tip, r1, r2 = polar(mc, ang, R, -3), polar(mc, ang, R + 3.5, 12), polar(mc, ang, R - 3.5, 21), 4.3, 3.6
        limb(f"market_{name}_lower", base, kn, r1, r1 * 0.95, M("stone"), coll)
        limb(f"market_{name}_upper", kn, tip, r1 * 0.95, r2, M("stone"), coll)
        sphere(f"market_{name}_tip", tip, (2 * r2,) * 3, M("stone"), coll)
        fingers[name] = {"base": base, "knuckle": kn, "tip": tip, "angle": ang}
    # the gate landing at the heel, just west of the wrist, where the plank bridge lands
    gate = polar(mc, MARKET_GATE_ANGLE, R + 3.5, MARKET_GATE_Z)
    box("market_gate_landing", (gate[0], gate[1], MARKET_GATE_Z - 0.6), (9, 8, 1.2), M("stone"), coll,
        rot=(0, 0, MARKET_GATE_ANGLE))
    # the water steps, down north-west from the landing into the water inside the king's elbow
    hd = math.radians(STEPS_HEADING)
    ux, uy = math.cos(hd), math.sin(hd)
    top = (gate[0] + ux * 3.5, gate[1] + uy * 3.5)
    n = 10
    for i in range(n):
        z = MARKET_GATE_Z - (i + 1) * STEPS_RISE / n
        c = (top[0] + ux * (0.55 * i + 0.3), top[1] + uy * (0.55 * i + 0.3))
        box(f"water_step_{i:02d}", (c[0], c[1], z - 0.6), (5.0, 0.6, 1.2 + 0.0), M("stone_wet" if z < 0.3 else "stone"),
            coll, rot=(0, 0, STEPS_HEADING - 90))
    foot = (top[0] + ux * (0.55 * n + 0.6), top[1] + uy * (0.55 * n + 0.6), 0.0)
    # the far-side water steps (the ferry woman's raft), outside the hand between thumb and index
    fa = math.radians(FERRY_STEPS_ANGLE)
    for i in range(8):
        c = polar(mc, FERRY_STEPS_ANGLE, R + 1.5 + 0.6 * i)
        box(f"ferry_step_{i}", (c[0], c[1], fz - (i + 1) * 0.42 - 0.5), (4, 0.6, 1.0), M("stone"), coll,
            rot=(0, 0, FERRY_STEPS_ANGLE - 90))
    ferry_foot = polar(mc, FERRY_STEPS_ANGLE, R + 7, 0)
    # the ledge outside the little-finger side, from the foot of the water steps through the
    # slipway to Dhruv's mooring: no way round
    ledge_pts = [foot[:2] + (1.1,)] + [polar(mc, a, R + 4.2, 1.1) for a in (150, 170, 190, -168, -150, -136)]
    for i in range(len(ledge_pts) - 1):
        beam(f"market_ledge_{i}", ledge_pts[i], ledge_pts[i + 1], 1.8, 0.6, M("stone"), coll)
    if stalls:
        rnd = random.Random(seed)
        for i in range(30):
            r, a = rnd.uniform(6, R - 7), rnd.uniform(0, 360)
            if abs(((a - MARKET_GATE_ANGLE + 180) % 360) - 180) < 25 and r > 14:
                continue
            p = polar(mc, a, r, fz)
            if math.dist(p[:2], mc) < 7 or any(math.dist(p[:2], k[:2]) < k[2] for k in keep_clear):
                continue
            box(f"stall_{i:02d}", (p[0], p[1], fz + 1.2), (3.2, 2.6, 2.4), M("wood"), C["massing"], rot=(0, 0, a))
            box(f"awning_{i:02d}", (p[0], p[1], fz + 2.7), (4.0, 3.4, 0.15), M(rnd.choice(("cloth", "cloth2", "cloth3"))),
                C["massing"], rot=(0, 0, a + 8))
    return {"fingers": fingers, "gate": gate, "steps_top": top + (MARKET_GATE_Z,), "steps_foot": foot,
            "ferry_foot": ferry_foot, "ledge": ledge_pts, "slipway": polar(mc, SLIPWAY_ANGLE, R + 4.5, 1.2),
            "dhruv": polar(mc, DHRUV_MOORING_ANGLE, R + 9, 0)}


def plank_bridge(gate, coll=None):
    """The plank bridge from the Palm's thumb to the market gate landing (SET-13)."""
    coll = coll or C["massing"]
    a = (J.PALM_THUMB[0] + 3, J.PALM_THUMB[1] + 1, 2.2)
    b = (gate[0] - 3.5, gate[1] - 2.0, 2.6)
    beam("plank_bridge_deck", a, b, 2.2, 0.25, M("plank"), coll)
    for p in pts_along(a, b, 6)[1:-1]:
        cyl("plank_bridge_post", (p.x, p.y, (p.z - 8) / 2), 0.2, p.z + 8, M("wood_dark"), coll, verts=6)
    return a, b


def race_street(coll=None, avenue=True):
    """The old drowned street between the hands (SET-20), east-west (see RACE_STREET_X), and the
    avenue under its broken roadway."""
    coll = coll or C["massing"]
    y = J.RACE_STREET[1]
    x0, x1 = RACE_STREET_X
    cx = (x0 + x1) / 2
    L = abs(x0 - x1)
    box("race_street_deck", (cx, y, J.CITY_Z - 0.4), (L, RACE_STREET_W, 0.8), M("stone_wet"), coll)
    if avenue:
        box("avenue_floor", (cx, y, AVENUE_Z - 0.4), (L + 30, RACE_STREET_W + 8, 0.8), M("city"), coll)
        for side in (-1, 1):
            for i in range(7):
                x = x1 + 4 + i * (L + 22) / 7
                box("avenue_shopfront", (x, y + side * (RACE_STREET_W / 2 + 6), (AVENUE_Z + J.CITY_Z) / 2),
                    (7.5, 3, J.CITY_Z - AVENUE_Z), M("city"), coll)
    return {"y": y, "x0": x0, "x1": x1}


def neela_house_massing(coll=None):
    """Neela's house as simple massing, for locations that only see it from across the water."""
    coll = coll or C["massing"]
    nx, ny = J.NEELA_HOUSE
    house("neela_house", nx, ny, J.NEELA_FLOOR_Z, 8, 6, 2.6, coll=coll)
    box("neela_door", (nx, ny - 3.05, J.NEELA_FLOOR_Z + 1.05), (1.0, 0.1, 2.0), M("blue_door"), coll)
    box("neela_low_deck", (nx, ny - 5.5, NEELA_LOW_DECK_Z - 0.1), (7, 4, 0.2), M("plank"), coll)


def _timed(o, when):
    if when:
        o["when"] = ",".join(when)
    return o


def standing_tide_ring(when=("2.4",), clearance=10.0, height=10.0, width=3.0):
    """The Standing Tide (FX-22): a ring of glassy standing water three storeys high round the Palm and
    the two ships, drawn as a rounded rectangle 'clearance' metres outside them."""
    x0, x1 = J.WHITE_SHIP[0] - WHITE_SHIP_BEAM / 2 - clearance, J.PALM_CENTER[0] + J.PALM_SIZE[0] / 2 + clearance
    y0 = min(J.PALM_CENTER[1] - J.PALM_SIZE[1] / 2, J.BLACK_SHIP[1] - BLACK_SHIP_LEN / 2) - clearance
    y1 = J.WHITE_SHIP[1] + WHITE_SHIP_LEN / 2 + clearance
    m = M("water_fx")
    pts = []
    rc = 18.0  # corner radius
    for cx, cy, a0 in ((x1 - rc, y1 - rc, 0), (x0 + rc, y1 - rc, 90), (x0 + rc, y0 + rc, 180), (x1 - rc, y0 + rc, 270)):
        for k in range(7):
            a = math.radians(a0 + k * 15)
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        o = beam("standing_tide", (a[0], a[1], height / 2), (b[0], b[1], height / 2), width, height, m, C["fx"])
        _timed(o, when)
    return (x0, x1, y0, y1)


def held_sea_wall(when=("2.5",), segments=120):
    """The Held Sea (FX-26): a wall of turquoise water round the whole town, set by how it looks from the
    market steps. Its near shoulder in the north-east is thinner and clearer, and the hero drowned tower
    (SET-21) stands inside it."""
    cx, cy = HELD_SEA_CENTER
    R = math.dist(HELD_SEA_CENTER, HELD_SEA_TOWER)
    ta = math.degrees(math.atan2(HELD_SEA_TOWER[1] - cy, HELD_SEA_TOWER[0] - cx))
    far = fh.mat("m_held_sea", (0.05, 0.62, 0.66), 0.3, alpha=1.0)
    near = fh.mat("m_held_sea_near", (0.25, 0.80, 0.82), 0.3, alpha=0.35)
    for i in range(segments):
        a = i * 360 / segments
        d = abs(((a - ta + 180) % 360) - 180)
        thin = d < 14
        w = 2 * math.pi * R / segments + 2
        o = box("held_sea_wall", (cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)), HELD_SEA_H / 2),
                (40 if thin else 90, w, HELD_SEA_H), near if thin else far, C["fx"], rot=(0, 0, a))
        _timed(o, when)
    tx, ty = HELD_SEA_TOWER
    box("held_sea_tower", (tx, ty, (J.CITY_Z + 96) / 2), (34, 34, 96 - J.CITY_Z), M("tower"), C["massing"], rot=(3, -2, 20))
    return R

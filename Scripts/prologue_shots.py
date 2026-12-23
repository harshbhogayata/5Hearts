"""The prologue's opening cameras, and what the plaza looks like in each. One source for the level, the stills and,
later, the Level Sequence. The order and timing follow Docs/build/prologue-animatic.md.

Metres, +Y north. state: "sealed" (doors shut, no machine), "risen" (machine up, needle high) or
"strike" (needle down, white light). Each shot has a start and an end, so it can become a slow move.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import machine_layout as ml  # noqa: E402
import outer_city as oc  # noqa: E402
import prologue_layout as pl  # noqa: E402

NEEDLE = {"risen": ml.NEEDLE_UP, "strike": ml.NEEDLE_DOWN}


def _granary():
    """The granary whose doorway faces the plaza from the north-west, and a way to turn its own measure into the plaza's."""
    g = [p for p in pl.layout() if "Granary" in p["mesh"]][3]
    c, s = math.cos(math.radians(g["yaw"])), math.sin(math.radians(g["yaw"]))
    return g, lambda u, v, z: (g["x"] + u * c - v * s, g["y"] + u * s + v * c, g["z"] + z)


def strike_dust(sec, crowd=None):
    """How big the blow's dust is (across, up). sec: seconds after the blow. crowd: 0 to 1 through the last shot, which
    shows the same moment again from the crowd's height, until the dust stands right in front of the camera."""
    if crowd is None:
        return 1.3 + 13.0 * (1 - math.exp(-sec * 0.75)), 0.8 + 6.2 * (1 - math.exp(-sec * 1.3))
    return 3.4 + 4.9 * crowd ** 0.8, 3.4 + 4.6 * crowd


def granary_lights():
    """Light inside the old man's granary, in the building's own measure (door toward -v). The sun has set, so only a dim
    reddish shaft falls through the hatch. What it scatters is stronger here than in life, so his hands can be seen."""
    red, soft = (255, 176, 150), (255, 200, 182)
    return [dict(name="Hatch", at=(0, 0, 15.3), cd=5200.0, rgb=red, inner=4.0, outer=9.0, size=60.0),
            dict(name="HatchSoft", at=(0, 0, 15.2), cd=420.0, rgb=soft, inner=60.0, outer=82.0, size=120.0),
            dict(name="Pool", at=(1.5, -4.0, 1.6), cd=110.0, rgb=soft, inner=None, outer=None, size=140.0)]


def cast():
    """People the shots need, on top of the crowd. MetaHumans replace them later."""
    g, at = _granary()
    x, y, z = at(-0.9, -17.2, 0.05)
    kx, ky, kz = pl.king_position()
    out = [dict(mesh="SM_PE_Crouch", x=x, y=y, z=z, yaw=g["yaw"] + 150, scale=0.96, who="OldMan"),
           dict(mesh="SM_PE_King", x=kx, y=ky - 21.3, z=kz, yaw=4.0, scale=1.08, who="GodKing")]
    x, y, z = at(2.1, -21.0, 0.05)
    out.append(dict(mesh="SM_PE_Child_B", x=x, y=y, z=z, yaw=g["yaw"] + 170, scale=1.0, who="WaitingChild"))
    return out


def shots():
    g, at = _granary()
    kx, ky, kz = pl.king_position()
    wx, wy, wz = ml.on_rim(ml.PULPIT, ml.rim_walk()[0] + 0.2, ml.rim_walk()[1] + ml.PULPIT_Z)
    q = [p for p in pl.crowd() if p["mesh"].startswith("SM_PE_") and p["z"] < 0]
    # a spot beside the north-west queue, looking along it toward its granary's counter
    s = math.radians(30)
    c0, c1 = at(27.5 * math.sin(s) + 7.5, -27.5 * math.cos(s) - 11.5, 0), at(25 * math.sin(s), -25 * math.cos(s), 0)
    assert q
    S = []

    def add(name, state, t, p0, l0, p1, l1, mm, note):
        S.append(dict(name=name, state=state, time=t, p0=p0, l0=l0, p1=p1, l1=l1, mm=mm, note=note))

    # A1's own view: out on the south-west gate's balcony, one of its ribs close on the left
    add("Cam_A1", "sealed", (5, 14), (-125.9, -179.5, 32.4), (22, 200, 30), (-122.6, -175.0, 31.8), (20, 200, 31), 29.0, "The white city, a thousand years ago")
    add("Cam_High", "sealed", None, (-52, -196, 74), (-22, 120, 34), (-52, -196, 74), (-22, 120, 34), 24.0, "A test view of the whole plaza from the air")
    add("Cam_Crowd", "sealed", (14, 21), (c0[0], c0[1], pl.APRON_Z + 1.55), (c1[0], c1[1], pl.APRON_Z + 1.5),
        (c0[0] + 0.8, c0[1] + 0.8, pl.APRON_Z + 1.5), (c1[0], c1[1], pl.APRON_Z + 1.5), 35.0, "In the queue: thin people, empty bowls, a shutter that stays shut")
    add("Cam_Grains", "sealed", (21, 27), at(-3.0, -11.4, 0.8), at(-0.3, -21.0, 1.55), at(-2.3, -12.8, 0.65), at(-0.5, -21.0, 1.4), 28.0,
        "Inside an empty granary, an old man picks grains out of the dust")
    add("Cam_King", "sealed", (27, 33), (kx + 3.7, ky - 18.0, kz + 2.7), (kx - 20.0, ky - 60, kz - 12.5), (kx + 3.0, ky - 18.6, kz + 2.4), (kx - 18.0, ky - 60, kz - 14.0), 28.0,
        "On the highest gate the god-king looks down on all of it")
    add("Cam_Sky", "sealed", (33, 37), (18, 118, 1.7), (-10, 262, 122), (18, 116, 1.7), (-10, 262, 134), 18.0, "Up between the ribs, the red sky")
    add("Cam_Rise", "risen", (52, 60), (-30, -176, 40), (0, 0, 22), (-24, -150, 32), (0, 0, 26), 26.0, "From under the plaza rises an ancient machine")
    add("Cam_Woman", "risen", (60, 68), (wx + 4.6, wy - 8.6, wz - 0.6), (wx - 1.5, wy + 6, wz + 5.0), (wx + 2.4, wy - 5.2, wz + 0.6), (wx - 0.6, wy + 4, wz + 3.4), 35.0,
        "A woman on a high platform turns to the crowd")
    add("Cam_A2", "strike", (68, 74), (0, -172, 50), (0, 6, 27), (0, -164, 47), (0, 6, 27), 24.0, "The needle drives into the stone")
    add("Cam_Strike", "strike", (68, 74), (31, -96, 1.7), (-3, 0, 25), (30, -92, 1.7), (-3, 0, 25), 22.0, "The same moment from the crowd's height")
    add("Cam_Ground", "sealed", None, (30, -118, 1.7), (-6, 210, 52), (30, -118, 1.7), (-6, 210, 52), 24.0, "A test view from standing height")
    add("Cam_City", "sealed", None, (-60, -190, 118), (-520, -900, -10), (-60, -190, 118), (-520, -900, -10), 26.0, "A test view of the outer city: the dry river, the bridges and the hungry districts")
    w = min((w for w in oc.wards() if w["mid"] == "Riser_A" and w["ring"] == 1), key=lambda w: w["y"])
    q = math.radians(w["yaw"] + 22.5 + 45 * 3)
    sx, sy = w["x"] + (w["open"] + 1.0) * math.cos(q), w["y"] + (w["open"] + 1.0) * math.sin(q)
    add("Cam_Street", "sealed", None, (sx, sy, oc.ground(sx, sy) + 1.7), (w["x"] - 6, w["y"] - 6, oc.ground(sx, sy) + 17), (sx, sy, oc.ground(sx, sy) + 1.7), (w["x"], w["y"], oc.ground(sx, sy) + 17), 20.0, "A test view from a square in the outer city")
    add("Cam_Gate", "sealed", None, (44, 96, 12), (0, 236, 66), (44, 96, 12), (0, 236, 66), 28.0, "A test view of the king's gate")
    return S


if __name__ == "__main__":
    for s in shots():
        print(s["name"].ljust(11), s["state"].ljust(7), str(s["time"]).ljust(9), tuple(round(v, 1) for v in s["p0"]), s["note"])

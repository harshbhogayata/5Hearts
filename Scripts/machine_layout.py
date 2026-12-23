"""The prologue machine's measurements: one source for its Blender model and for the Unreal level.

Metres, +Y north, the plaza's centre is the origin, z = 0 is the paving. Four bronze rings hang one inside
another like a gyroscope: each turns on an axle carried by the ring outside it, so tilting one carries
everything inside it along. Final looks wait for the approved picture (Docs/gemini-handover.md, prompt 1).
"""
import math

Z0 = 15.5              # the rings' shared centre, once the machine is up
APEX = 76.0            # where the three legs meet: half as high as the king's gate
ANVIL_R = 13.0         # the disc of old stone left standing in the pit, which the needle breaks
PIT_R, PIT_Z = 55.0, -34.0
#            centre radius, width, height, axle's compass angle, tilt on that axle
RINGS = [dict(name="Ring_1", R=48.0, w=5.0, h=9.0, axis=0.0, tilt=4.0),
         dict(name="Ring_2", R=37.2, w=4.4, h=8.4, axis=64.0, tilt=10.0),
         dict(name="Ring_3", R=27.0, w=3.8, h=7.8, axis=128.0, tilt=15.0),
         dict(name="Ring_4", R=17.4, w=3.2, h=7.0, axis=12.0, tilt=21.0)]
LEGS = (90.0, 210.0, 330.0)
WALK_IN, WALK_OUT = 0.1, 2.3                    # the walkway hangs off the outer ring's rim
PULPIT = 270.0                                  # the woman's platform stands on the south rim
PULPIT_Z = 8.0                                  # its floor, above the walkway
NEEDLE_UP, NEEDLE_DOWN = 9.0, -5.5              # where the needle's point is before and after it strikes
DOOR_SLIDE, DOOR_DROP = 49.0, -1.75             # the doors sink a little and slide away under the paving


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def apply(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def turn(axis_deg, deg):
    """Rotation by deg about a level axis pointing at axis_deg."""
    x, y = math.cos(math.radians(axis_deg)), math.sin(math.radians(axis_deg))
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c + x * x * (1 - c), x * y * (1 - c), y * s], [x * y * (1 - c), c + y * y * (1 - c), -x * s], [-y * s, x * s, c]]


def poses(tilts=None):
    """Each ring's rotation, carried down from the ring outside it."""
    m, out = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], []
    for i, r in enumerate(RINGS):
        m = mul(m, turn(r["axis"], r["tilt"] if tilts is None else tilts[i]))
        out.append(m)
    return out


def on_rim(a_deg, r, z):
    """A point fixed to the outer ring, in the plaza's own measure."""
    a = math.radians(a_deg)
    p = apply(poses()[0], (r * math.cos(a), r * math.sin(a), z))
    return (p[0], p[1], p[2] + Z0)


def rim_walk():
    r = RINGS[0]
    return r["R"] + r["w"] / 2 + (WALK_IN + WALK_OUT) / 2, r["h"] / 2


def crew(seed=4):
    """The god-king's own engineers at the rail, and the woman on her platform. True-size people."""
    import random
    rnd = random.Random(seed)
    r, z = rim_walk()
    out = []
    for a in [rnd.uniform(0, 360) for _ in range(30)] + [262, 257, 281, 284, 288]:
        if abs(a - PULPIT) < 5:
            continue
        x, y, h = on_rim(a, r + rnd.uniform(-0.2, 0.7), z)
        inward = rnd.random() < 0.55
        out.append(dict(mesh="SM_PE_" + rnd.choice(("Stand_A", "Stand_C", "Stand_B", "Stand_E", "Stand_F", "Stand_D", "Walk", "Walk_B")), x=x, y=y, z=h,
                        yaw=a + (-90 if inward else 90) + rnd.gauss(0, 25), scale=rnd.uniform(0.95, 1.04)))
    x, y, h = on_rim(PULPIT, r + 0.2, z + PULPIT_Z)
    out.append(dict(mesh="SM_PE_Woman", x=x, y=y - 0.7, z=h + 0.12, yaw=0.0, scale=0.98))
    return out

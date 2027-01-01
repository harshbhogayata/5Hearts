"""The east elbow: Neela's home and the neighbours who share her water (Docs/build/jaladhi-harbour-plan.md, section 2).

Everything here is a proposal for the owner's review, built so the pictures can be judged: nothing in the scripts or the shared numbers is
changed by it. Each piece says why it is where it is, because the plan asks that every house has a reason to be here.

Three ways to stand, each with its load path in view:
    on stone     galleries hung under an armour lip: the ropes end in rings at the lip, braces take the deck's weight to the stone below,
                 short ladders join one landing to the next, and a hoist beam brings a coil up without a crane;
    under stone  Neela's home on its own pilings, the stone a roof far overhead, her low deck a hand's height above the sea;
    afloat       a broken hull for a shared kitchen, a dock on sealed drums, moorings, and a gangway that changes level with the tide.

Every piece stands in metres with the sea at z = 0 and faces -y, and comes back as (Maker, info). info holds the named places the scene
needs: where a bridge lands, where people sit, where a boat ties up.
"""
import math

import numpy as np

import jaladhi_constants as J
import jaladhi_homes as JH
from homes_make import UP, Maker, bez, move, rot, unit

# one blue, four ages of it: the paint Neela could get, put on whenever she could get it
BLUE = [(0.030, 0.165, 0.52), (0.045, 0.23, 0.60), (0.085, 0.29, 0.56), (0.028, 0.12, 0.38)]
BLUE_DOOR = (0.030, 0.20, 0.62)
SHELL = [(0.47, 0.465, 0.43), (0.44, 0.445, 0.42), (0.49, 0.475, 0.42)]      # the hull section she lives in: one alloy, made to fit
SEAL = (0.035, 0.030, 0.026)                                                # the black sealant every repair on Jaladhi is bedded in
FLOOR = J.NEELA_FLOOR_Z        # 3.0
LOW = J.NEELA_DECK_Z           # 0.4: a hand's height above the sea
L, R = 6.0, 2.0                # the room: 6 x 4 m
ZC = FLOOR + R * 0.62
pick = JH.pick


def _shell(u, v, out=0.0):
    """The hull section: u along it, v from the front round over the top to the back."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    rad = (R + out) * (1 - 0.07 * np.abs(2 * u - 1) ** 3.2)
    return np.stack([L * (u - 0.5), -rad * np.cos(v), ZC + rad * np.sin(v)], -1)


def wing(u, v):
    """The roof: tin over recovered ribs. It follows the shell over the top, then leaves it and reaches forward over the porch, further at
    the east end than the west, and lifts at the tip. From the air it is one bent blue wing, and no other roof in town has that outline."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    u, v = np.broadcast_arrays(u, v)
    k, a1, rr = 0.52, 0.86, R + 0.26
    a = np.pi + 0.22 + (a1 - np.pi - 0.22) * np.clip(v / k, 0, 1)
    t = np.clip((v - k) / (1 - k), 0, 1)
    reach = 1.35 + 2.3 * np.clip(u, 0, 1) ** 1.7
    y0, z0 = -rr * math.cos(a1), ZC + rr * math.sin(a1)
    y = np.where(v <= k, -rr * np.cos(a), y0 - reach * t)
    z = np.where(v <= k, ZC + rr * np.sin(a), z0 - 0.82 * t + (0.50 + 0.55 * u) * t ** 3)
    z = z + 0.07 * np.sin(np.pi * u) - 0.10 * (1 - u) * (v > k) * t
    x = (L + 1.5) * (u - 0.5) + 0.45 * u + 0.55 * t * (u - 0.25)
    return np.stack([x, y, z], -1)


def _sheets(mk, r, surf, nu, nv, cols, bare=0.16, over=0.10):
    """Roofing like JH.tin, but most sheets keep their paint: ribbed, lapped, corners lifting, and now and then a bare one."""
    us = np.linspace(0, 1, nu + 1) + np.concatenate([[0], r.normal(0, 0.16 / nu, nu - 1), [0]])
    for i in range(nu):
        vs = np.linspace(0, 1, nv + 1) + np.concatenate([[0], r.normal(0, 0.2 / nv, nv - 1), [r.normal(0, 0.03)]])
        for j in range(nv - 1, -1, -1):
            a, b = us[i] - 0.05 / nu, us[i + 1] + 0.08 / nu
            c, d = vs[j] - over / nv, vs[j + 1] + over / nv
            e = surf(np.array([a, b, a]), np.array([c, c, d]))
            wide = np.linalg.norm(e[1] - e[0])
            m = max(9, int(wide / 0.021))
            s, t = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, 8), indexing="ij")
            sk = r.normal(0, 0.03, 2)
            P = surf(a + (b - a) * (s + sk[0] * (t - 0.5)), c + (d - c) * (t + sk[1] * (s - 0.5)))
            N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
            N *= np.sign(N[..., 2:].mean() + 1e-9)
            edge = np.maximum(np.abs(2 * s - 1), np.abs(2 * t - 1)) ** 8
            up = 0.016 * np.sin(s * wide * 2 * np.pi / 0.13) + 0.012 + 0.014 * ((i % 2) + 0.7 * (nv - 1 - j)) + edge * r.uniform(-0.02, 0.09) * (t > 0.5) * (s > 0.5) * (r.random() < 0.5)
            old = r.random() < bare
            mk.grid("tin" if old else "paint", P + N * up[..., None], mk.vary(pick(r, JH.TINS) if old else pick(r, cols), 0.10), 0.004)


def _wheel(mk, r_=0.15):
    """The hand wheel that dogs a pressure door shut."""
    a = np.linspace(0, 2 * np.pi, 25)
    mk.tube("steel", np.stack([r_ * np.cos(a), r_ * np.sin(a), 0 * a + 0.07], -1), 0.016, (0.30, 0.21, 0.11), 6, caps=False)
    for o in (0.3, 2.4, 4.5):
        mk.tube("steel", [(0, 0, 0.07), (r_ * math.cos(o), r_ * math.sin(o), 0.07)], 0.011, (0.26, 0.19, 0.11), 5)
    mk.tube("steel", [(0, 0, 0.0), (0, 0, 0.08)], 0.026, (0.22, 0.17, 0.12), 8)


def _coil(mk, p, r_=0.34, turns=7, col=(0.30, 0.18, 0.09), mark=True):
    """A salvaged coil of cable, the town's money, with its finder's mark chalked on it."""
    a = np.linspace(0, turns * 2 * np.pi, turns * 18)
    with mk.at(move(*p)):
        mk.tube("steel", np.stack([(r_ - 0.02 * np.sin(a * 0.5)) * np.cos(a), (r_ - 0.02 * np.sin(a * 0.5)) * np.sin(a), 0.04 + 0.28 * a / a[-1]], -1), 0.028, mk.vary(col), 6)
        if mark:   # a wave: the mark Kiran used
            t = np.linspace(0, 1, 12)
            mk.tube("rough", np.stack([r_ * 1.03 * np.cos(-0.6 + 0.9 * t), r_ * 1.03 * np.sin(-0.6 + 0.9 * t), 0.19 + 0.04 * np.sin(t * 12.5)], -1), 0.010, (0.80, 0.77, 0.68), 4)


def _drum(mk, r, p, h=0.9, k=0.29, col=None, lid=True):
    with mk.at(move(*p)):
        c = mk.vary(col or pick(r, JH.PAINTS))
        mk.lathe("plate", [(k * 0.96, 0), (k, 0.03), (k, h * 0.33), (k * 1.04, h * 0.35), (k, h * 0.37), (k, h * 0.66), (k * 1.04, h * 0.68), (k, h * 0.70), (k, h - 0.02), (k * 0.96, h)], c, 18, 0.01)
        if lid:
            mk.lathe("plate", [(0.001, h - 0.03), (k * 0.96, h - 0.03)], c * 0.8, 18)
        else:
            mk.lathe("dark", [(0.001, h - 0.12), (k * 0.94, h - 0.12)], (0, 0, 0), 18)


def _crate(mk, r, p, s=(0.7, 0.5, 0.45), yaw=0.0):
    x, y, z = s
    with mk.at(move(*p), rot(UP, yaw)):
        c = pick(r, JH.WOODS)
        for sy in (-1, 1):
            JH.boards(mk, r, -x / 2, x / 2, lambda q: z, lambda q: 0.0, lambda q, zz, sy=sy: np.array([q, sy * y / 2, zz]), [c], 0.14, 0.02, "wood", 0.0)
        for sx in (-1, 1):
            JH.boards(mk, r, -y / 2, y / 2, lambda q: z, lambda q: 0.0, lambda q, zz, sx=sx: np.array([sx * x / 2, q, zz]), [c], 0.14, 0.02, "wood", 0.0)
        mk.grid("wood", np.array([[(-x / 2, -y / 2, z), (x / 2, -y / 2, z)], [(-x / 2, y / 2, z), (x / 2, y / 2, z)]]), mk.vary(c), 0.02, False)


def _pile(mk, r, x, y, top, foot=-4.5, k=0.15, lean=0.14):
    """One piling: a trunk or a spar driven into the drowned roofs below, crusted where the tide works."""
    P = mk.pole((x + r.normal(0, lean), y + r.normal(0, lean), foot), (x, y, top), k, pick(r, JH.WOODS), 0.012)
    JH.crust(mk, r, P, k + 0.02)
    return P


def _brace(mk, r, a, b, k=0.055):
    mk.pole(a, b, k, pick(r, JH.WOODS), 0.01, lash=False, n=6)
    for p in (a, b):
        q = np.array([np.asarray(p, float) - [0, 0, 0.12], np.asarray(p, float) + [0, 0, 0.12]])
        mk.lash(np.repeat(q, 2, 0)[1:], np.full(3, k * 1.5), 0.3)


# ---------------------------------------------------------------------------- home
def neela_house(seed=11, lit=True):
    """Neela's house. A length of a drowned ship's hull, precision-made and long out of anyone's power to make again, kept in service by
    a diver with tin, planks and sealant. Four levels: a dock on drums, the low deck a hand's height above the sea, the porch at the blue
    door, and the roof where Varun keeps his bucket. Kiran cut the net hatch in the low deck; it matters on the night of the hunt."""
    mk = Maker(seed)
    r = mk.r
    # the shell: even plates, close seams, riveted. Nothing on Jaladhi is made like this any more.
    mk.patches("plate", _shell, (0, 1, -0.62, math.pi + 0.62), SHELL, 1.30, lift=0.008, seam="rivet", jitter=0.025)
    for sx in (0, 1):
        E = lambda u, v, sx=sx: np.stack([(L / 2 + 0.40 * R * np.sqrt(np.clip(1 - u ** 2, 0, 1))) * (1 if sx else -1) + 0 * v, -R * 0.93 * u * np.cos(v) * (1 if sx else -1), ZC + R * 0.93 * u * np.sin(v)], -1)  # noqa: E731
        mk.patches("plate", E, (0.02, 1.0, -0.66, math.pi + 0.66), SHELL, 1.1, lift=0.008, seam="rivet", jitter=0.03)
    with mk.at(JH.facing((-L / 2 - 0.40 * R * 0.93, 0.25, ZC + 0.45), (-1, 0, 0.12))):      # the west end's round window, over Varun's hammock
        JH.window(mk, r, 0.50, 0.50, 0.25, lit=lit)
    for u in np.linspace(0.02, 0.98, 6):     # the hull's own frames, outside now
        v = np.linspace(-0.62, 0.80, 18)
        mk.tube("steel", _shell(np.full(18, u), v, 0.045), 0.055, mk.vary(JH.BONE), 8)
    # the old repair: a wound in the shell, low at the east end, closed with deck planks, a sheet of tin and somebody's hatch cover,
    # bedded in black sealant and laced with wire. It has held for years.
    box = (0.60, 0.93, -0.52, 0.62)
    mk.patches("wood", lambda u, v: _shell(u, v, 0.045), (box[0], 0.80, box[2], box[3]), [JH.WOODS[1], JH.WOODS[3], JH.WOODS[0]], 0.55, lift=0.02, thick=0.025, seam="stitch", aspect=0.3, jitter=0.2)
    mk.patches("tin", lambda u, v: _shell(u, v, 0.06), (0.78, box[1], box[2], 0.22), [JH.TINS[0], JH.TINS[2]], 0.8, lift=0.02, thick=0.006, seam="stitch", jitter=0.2)
    mk.patches("paint", lambda u, v: _shell(u, v, 0.07), (0.80, box[1], 0.20, box[3]), [(0.36, 0.13, 0.10)], 1.0, lift=0.02, thick=0.02, seam="rivet", jitter=0.1)
    e = np.concatenate([np.stack([np.linspace(box[0], box[1], 14), np.full(14, box[2])], -1), np.stack([np.full(14, box[1]), np.linspace(box[2], box[3], 14)], -1),
                        np.stack([np.linspace(box[1], box[0], 14), np.full(14, box[3])], -1), np.stack([np.full(14, box[0]), np.linspace(box[3], box[2], 14)], -1)])
    mk.tube("rough", _shell(e[:, 0], e[:, 1] + 0.02 * np.sin(np.arange(len(e)) * 1.7), 0.075), 0.035, SEAL, 6, caps=False)
    # the blue pressure door, left of the middle, with its wheel
    dx = -0.95
    with mk.at(JH.facing((dx, -R * 0.985 - 0.10, FLOOR + 0.10), (0, -1, 0))):
        JH.door(mk, r, 0.88, 1.88, BLUE_DOOR, 0.36, 0.32, ajar=False, marks=True)
        with mk.at(move(-0.02, 0.98, 0.0)):
            _wheel(mk)
        # Kiran's board by the door: Mohan painted it years ago, and the salt has softened it
        with mk.at(move(0.78, 1.30, -0.06)):
            mk.grid("paint", np.array([[(-0.15, -0.19, 0), (0.15, -0.19, 0)], [(-0.15, 0.19, 0), (0.15, 0.19, 0)]]), (0.50, 0.42, 0.26), 0.02, False)
            a = np.linspace(0, 2 * np.pi, 17)
            JH.plate(mk, "paint", np.stack([0.085 * np.cos(a), 0.01 + 0.105 * np.sin(a), 0 * a + 0.006], -1), (0.30, 0.165, 0.095))
            mk.tube("paint", np.stack([0.095 * np.cos(a[:9] + 0.0), 0.03 + 0.115 * np.sin(a[:9]), 0 * a[:9] + 0.010], -1), 0.022, (0.03, 0.025, 0.02), 5)
            mk.tube("paint", np.stack([0.045 * np.cos(a[9:16]), -0.015 + 0.04 * np.sin(a[9:16]), 0 * a[9:16] + 0.012], -1), 0.007, (0.78, 0.74, 0.66), 4)
            mk.tube("rope", [(0, 0.19, 0), (0, 0.27, -0.03)], 0.006, (0.3, 0.22, 0.12), 4)
    # gill shutters: five narrow lids cut in the shell where the old ship breathed. Each swings on its forward edge, and she sets them by
    # the wind. Inside is the one room.
    for i in range(5):
        x = 0.55 + 0.44 * i
        op = (62, 38, 50, 18, 44)[i]
        with mk.at(JH.facing((x, -R * 0.965 - 0.03, FLOOR + 1.28), (0, -1, 0.20))):
            P = JH.ring(0.30, 1.16, 0.12)
            P[:, 1] -= 0.58
            JH.plate(mk, "dark", P, (0, 0, 0), -0.05)
            if lit:
                JH.plate(mk, "glow", P * [0.82, 0.88, 1], np.array(JH.LAMP) * 0.42, -0.045)
            mk.tube("steel", P, 0.022, mk.vary(JH.BONE), 6, caps=False)
            with mk.at(move(-0.15, 0, 0.0), rot((0, 1, 0), -op), move(0.15, 0, 0)):
                q = np.array([[(-0.15 + 0.30 * a_, -0.58 + 1.16 * b_, 0.03 * math.sin(math.pi * a_)) for a_ in np.linspace(0, 1, 4)] for b_ in np.linspace(0, 1, 6)])
                mk.grid("plate", q, mk.vary(SHELL[i % 3], 0.05), 0.012)
                mk.tube("steel", [(0.13, -0.2, 0.02), (0.13, -0.2, -0.16)], 0.008, (0.2, 0.16, 0.12), 4)
    # ribs recovered from some other wreck carry the roof; the tin on them has been blue four times
    us = np.linspace(0.03, 0.97, 7)
    for u in us:
        v = np.linspace(0.0, 1.0, 26)
        q = wing(np.full(26, u), v) - UP * 0.075
        mk.tube("steel", q, np.linspace(0.085, 0.05, 26), mk.vary((0.40, 0.37, 0.31)), 7, flat=0.75)
        b = wing(np.array([u]), np.array([0.0]))[0]
        mk.tube("steel", [b - UP * 0.075, (b[0], b[1] * 0.98, FLOOR + 0.05)], 0.07, mk.vary((0.38, 0.35, 0.30)), 7)
    for v in (0.50, 0.80, 0.985):   # purlins lashed across them
        q = wing(np.linspace(0.0, 1.0, 14), np.full(14, v)) - UP * 0.04
        mk.tube("wood", q, 0.038, mk.vary(pick(r, JH.WOODS)), 6)
    _sheets(mk, r, wing, 9, 6, BLUE)
    info = dict(r=(L / 2 + 1.6, R + 1.2), h=ZC + R + 0.3, yard={})
    Y = info["yard"]
    # the floor: the porch in front, a walkway round the west end, so nobody has to go through the room to reach the bridge
    x0, x1, yf, yb = -4.55, 3.75, -3.15, 1.95
    JH.deck(mk, r, x0, x1, yf, yb, FLOOR, 0.004, 0.0, False)
    piles = [(x, y) for x in (-4.3, -1.6, 1.1, 3.5) for y in (-2.95, 1.75)]
    for x, y in piles:
        _pile(mk, r, x, y, FLOOR - 0.05)
    for (a, b) in (((-4.3, -2.95), (-1.6, -2.95)), ((1.1, -2.95), (3.5, -2.95)), ((-4.3, 1.75), (-4.3, -2.95)), ((3.5, 1.75), (3.5, -2.95))):   # cross-braces: her own, not a neighbour's
        _brace(mk, r, (*a, 0.55), (*b, FLOOR - 0.45))
        _brace(mk, r, (*b, 0.55), (*a, FLOOR - 0.45))
    rail = [np.array([x, yf + 0.10, FLOOR]) for x in (1.2, 2.4, 3.65)] + [np.array([3.65, y, FLOOR]) for y in (-1.9,)]
    for p in rail:
        mk.pole(p - [0, 0, 0.1], p + [0, 0, 1.0], 0.035, pick(r, JH.WOODS), 0.02, lash=False, n=5)
    for a, b in zip(rail[:-1], rail[1:]):
        mk.rope(a + [0, 0, 0.92], b + [0, 0, 0.92], 0.06, 0.016, n=8)
    # storage clear of the walking route: slung under the floor between her pilings, out of the spray and out of the way
    sl = np.array([[(-1.3 + 2.1 * a_, -2.6 + 3.9 * b_, FLOOR - 0.55 - 0.55 * math.sin(math.pi * a_) * math.sin(math.pi * b_)) for a_ in np.linspace(0, 1, 9)] for b_ in np.linspace(0, 1, 11)])
    mk.grid("cloth", sl, mk.vary((0.25, 0.27, 0.24)))
    for c in ((-1.3, -2.6), (0.8, -2.6), (-1.3, 1.3), (0.8, 1.3)):
        mk.rope((*c, FLOOR - 0.55), (c[0], c[1], FLOOR - 0.12), 0.0, 0.014, n=4)
    _coil(mk, (-0.5, -1.2, FLOOR - 1.08), 0.30)
    _coil(mk, (0.1, 0.2, FLOOR - 1.10), 0.26, mark=False)
    _crate(mk, r, (-0.4, -0.2, FLOOR - 1.05), (0.6, 0.45, 0.35), 0.3)
    # the second ladder, up the east end to the roof and Varun's bucket
    top = wing(np.array([0.93]), np.array([0.30]))[0]
    mk.ladder((3.25, -1.45, FLOOR), top + [0.12, -0.25, 0.25], 0.46)
    with mk.at(move(*(wing(np.array([0.80]), np.array([0.26]))[0] + [0, 0, 0.03]))):
        mk.lathe("tin", [(0.12, 0), (0.15, 0.27), (0.155, 0.28)], (0.20, 0.25, 0.30), 14, 0.02)
        mk.lathe("glass", [(0.001, 0.24), (0.148, 0.24)], (0.1, 0.3, 0.35), 14)
        a = np.linspace(0, np.pi, 9)
        mk.tube("steel", np.stack([0.15 * np.cos(a), 0 * a, 0.27 + 0.13 * np.sin(a)], -1), 0.006, (0.2, 0.18, 0.15), 4)
    Y["bucket"] = wing(np.array([0.80]), np.array([0.26]))[0]
    # the stove's vent, through the roof at the back, and the ridge beam's end with the breath marks: a ladder of scratches, one deep K
    Y["pipe"] = JH.pipe(mk, r, wing(np.array([0.24]), np.array([0.16]))[0] - [0, 0, 0.1], 1.25)
    b = wing(np.array([0.03]), np.array([0.985]))[0] - UP * 0.06
    post = mk.pole((b[0] - 0.05, b[1] + 0.02, FLOOR), b, 0.075, JH.WOODS[1], 0.006)
    for i in range(9):
        z = FLOOR + 0.95 + 0.055 * i
        mk.tube("rough", [(b[0] - 0.135, b[1] - 0.045, z), (b[0] - 0.135, b[1] + 0.06, z + 0.004)], 0.006, (0.74, 0.70, 0.62), 4)
    for q in ([(0, 1.66), (0, 1.80)], [(0, 1.73), (0.06, 1.80)], [(0, 1.73), (0.06, 1.66)]):
        mk.tube("rough", [(b[0] - 0.135, b[1] - 0.02 + q[0][0], FLOOR + q[0][1]), (b[0] - 0.135, b[1] - 0.02 + q[1][0], FLOOR + q[1][1])], 0.009, (0.80, 0.76, 0.66), 4)
    del post
    for u in (0.42, 0.72, 0.97):     # posts under the wing's reach
        q = wing(np.array([u]), np.array([0.975]))[0] - UP * 0.07
        foot = (q[0], max(q[1] + 0.25, yf + 0.12), FLOOR) if q[1] > yf - 0.2 else (q[0] + 0.1, q[1] + 0.3, -4.0)
        P = mk.pole(foot, q, 0.07, pick(r, JH.WOODS), 0.010)
        if foot[2] < 0:
            JH.crust(mk, r, P, 0.09)
    JH.washing(mk, r, (x0 + 0.12, yf + 0.3, FLOOR + 2.05), (x0 + 0.10, yb - 0.5, FLOOR + 2.15), sag=0.16)      # along the west walkway, clear of the door
    for y in (yf + 0.3, yb - 0.5):
        mk.pole((x0 + 0.1, y, FLOOR - 0.1), (x0 + 0.1, y, FLOOR + 2.2), 0.04, pick(r, JH.WOODS), 0.01, lash=False, n=6)
    JH.fish(mk, r, wing(np.array([0.60]), np.array([0.96]))[0] - UP * 0.62, 0.36, yaw=0.5)
    # the low deck, a hand's height above the sea, off the west walkway: the side the morning reaches first, and the side the bridge looks down on
    lx0, lx1, ly0, ly1 = -10.3, -4.80, -4.7, 1.25
    JH.deck(mk, r, lx0, lx1, ly0, ly1, LOW, 0.0, 0.0, False)
    for x in (lx0 + 0.3, -7.5, lx1 - 0.3):
        for y in (ly0 + 0.3, ly1 - 0.25):
            _pile(mk, r, x, y, LOW - 0.04, -4.0, 0.11, 0.1)
    mk.ladder((x0 - 0.50, -0.55, LOW), (x0 + 0.02, -0.55, FLOOR + 0.55), 0.50)
    Y["ladder"] = np.array([x0 - 0.45, -0.55, LOW])
    # Kiran's net hatch: a lid in the deck, and under it a box of slats half in the water, where the wet nets went. Room for a boy.
    hx, hy = -6.1, 0.35
    hp = JH.ring(1.05, 0.85, 0.05)
    hp = np.column_stack([hp[:, 0] + hx, hp[:, 1] + hy - 0.42, np.full(len(hp), LOW + 0.03)])
    mk.tube("wood", hp, 0.035, mk.vary(JH.WOODS[2]), 5, caps=False)
    mk.tube("rope", bez([(hx - 0.2, hy, LOW + 0.04), (hx, hy, LOW + 0.16), (hx + 0.2, hy, LOW + 0.04)], 9), 0.014, (0.40, 0.29, 0.16), 5)
    for sx in np.linspace(-0.5, 0.5, 6):
        mk.plank("wood", (hx + sx, hy - 0.40, LOW - 0.05), (hx + sx, hy - 0.40, -0.75), 0.11, 0.02, mk.vary(JH.WOODS[0]), up=(0, 1, 0))
        mk.plank("wood", (hx + sx, hy + 0.40, LOW - 0.05), (hx + sx, hy + 0.40, -0.75), 0.11, 0.02, mk.vary(JH.WOODS[0]), up=(0, 1, 0))
    Y["hatch"] = np.array([hx, hy, LOW])
    # the shade over breakfast is also how she gets her water: pieced from three old sails, its low corner tied over the rain drum
    c0, c1 = np.array([lx0 + 0.45, ly0 + 0.75, 1.70]), np.array([lx0 + 0.55, ly1 - 0.55, 2.25])
    c2, c3 = np.array([x0 - 0.10, ly1 - 0.75, FLOOR - 0.22]), np.array([x0 - 0.10, ly0 + 1.1, FLOOR - 0.30])
    sag = lambda u, v: (c0 * ((1 - u) * (1 - v))[..., None] + c1 * (u * (1 - v))[..., None] + c2 * (u * v)[..., None] + c3 * ((1 - u) * v)[..., None]  # noqa: E731
                        - UP * (0.26 * np.clip(16 * u * (1 - u) * v * (1 - v), 0, None) ** 0.7)[..., None])
    mk.patches("cloth", sag, (0, 1, 0, 1), [(0.60, 0.50, 0.34), (0.60, 0.50, 0.34), (0.56, 0.20, 0.10), (0.17, 0.22, 0.32), (0.62, 0.58, 0.50)], 1.5, lift=0.012, thick=0.0, seam="stitch", jitter=0.25)
    for c in (c0, c1):
        P = mk.pole((c[0] + r.normal(0, 0.08), c[1] + 0.06, -4.0), c + [0, 0, 0.12], 0.06, pick(r, JH.WOODS), 0.01)
        JH.crust(mk, r, P, 0.08)
    for c in (c2, c3):
        mk.rope(c, c + [0.4, 0.0, 0.12], 0.0, 0.012, n=4)
    _drum(mk, r, (c0[0] + 0.40, c0[1] + 0.10, LOW + 0.03), 0.95, 0.31, (0.10, 0.20, 0.27), lid=False)
    mk.rope(c0 + [0.12, 0.05, 0], (c0[0] + 0.40, c0[1] + 0.10, LOW + 0.85), 0.02, 0.012, n=6)
    Y["rain"] = np.array([c0[0] + 0.40, c0[1] + 0.10, LOW])
    Y["table"] = np.array([-7.45, ly0 + 1.35, LOW + 0.045])        # the breakfast table is its own prop: see breakfast_table()
    Y["seats"] = [np.array([-8.25, ly0 + 0.05, LOW + 0.045]), np.array([-6.75, ly0 + 0.05, LOW + 0.045])]       # at the front edge, feet in the sea
    # the dock on drums under the wing's long end: the wet work happens here, in the shade, within reach of the boat
    fx0, fx1, fy0, fy1 = 0.25, 4.35, -6.2, -3.55
    JH.deck(mk, r, fx0, fx1, fy0, fy1, 0.20, 0.0, 0.0, False)
    for x in np.linspace(fx0 + 0.55, fx1 - 0.55, 3):
        with mk.at(move(x, (fy0 + fy1) / 2, -0.02), rot((1, 0, 0), 90)):
            mk.lathe("plate", [(0.001, -1.25), (0.27, -1.22), (0.29, -0.4), (0.29, 0.4), (0.27, 1.22), (0.001, 1.25)], mk.vary(pick(r, JH.HULLS)), 14, 0.01)
    mk.ladder((fx0 + 0.55, fy1 - 0.02, 0.24), (fx0 + 0.55, yf - 0.02, FLOOR + 0.5), 0.46)                              # from the dock up to the porch
    for p in ((fx1 - 0.2, fy0 + 0.2), (fx0 + 0.25, fy0 + 0.2)):
        P = mk.pole((p[0], p[1], -4.0), (p[0], p[1], 1.15), 0.085, pick(r, JH.WOODS), 0.006)
        JH.crust(mk, r, P, 0.1)
    Y["moor"] = np.array([fx1 - 0.2, fy0 + 0.2, 0.9])
    Y["skiff"] = np.array([2.6, fy0 - 0.95, 0.0])
    JH.net(mk, r, (fx0 + 0.5, fy1 - 0.15, 2.45), (fx1 - 0.3, fy1 - 0.1, 2.5), 1.9)
    JH.basket(mk, r, (3.5, -4.3, 0.24), 0.26)
    _coil(mk, (1.2, -4.5, 0.24), 0.33)
    _coil(mk, (1.75, -5.2, 0.24), 0.28)
    _drum(mk, r, (0.75, -5.6, 0.24), 0.55, 0.26, (0.26, 0.14, 0.08), lid=False)           # the rinse tub
    for i in range(2):   # Kiran's fins are inside on the wall; these are hers, drying
        with mk.at(move(3.3 + 0.32 * i, -3.72, 1.15), rot((1, 0, 0), 78)):
            q = np.array([[(0.11 * (1 + 0.9 * b_) * a_, 0.62 * b_, 0.012 * math.sin(3 * b_)) for a_ in (-1, -0.4, 0.4, 1)] for b_ in np.linspace(0, 1, 6)])
            mk.grid("paint", q, (0.045, 0.05, 0.06), 0.012)
    # where the bridge from the neighbours lands: the back corner of the west walkway
    Y["bridge"] = np.array([x0 + 0.45, yb - 0.05, FLOOR])
    Y["door"] = np.array([dx, -R - 0.45, FLOOR])
    Y["porch"] = [np.array([0.6, -2.75, FLOOR]), np.array([-2.5, -2.7, FLOOR]), np.array([-4.1, -0.6, FLOOR])]
    Y["piles"] = piles
    # a little of the room, for the shutters and the window to show: the bench with the open helmet, and the hammock
    with mk.at(move(1.5, 0.9, FLOOR + 0.02)):
        mk.grid("wood", np.array([[(-0.9, -0.3, 0.8), (0.9, -0.3, 0.8)], [(-0.9, 0.3, 0.8), (0.9, 0.3, 0.8)]]), JH.WOODS[1], 0.05, False)
        with mk.at(move(0.1, 0, 1.0)):
            mk.lathe("plate", [(0.001, -0.17), (0.15, -0.12), (0.185, 0), (0.15, 0.13), (0.001, 0.19)], (0.40, 0.30, 0.16), 14)
    hm = np.array([[(-2.7 + 1.9 * a_, 0.35 + 0.5 * b_ - 0.25, FLOOR + 1.35 - 0.45 * math.sin(math.pi * a_) - 0.10 * math.sin(math.pi * b_)) for a_ in np.linspace(0, 1, 9)] for b_ in np.linspace(0, 1, 5)])
    mk.grid("cloth", hm, (0.42, 0.36, 0.26))
    return mk, info


def breakfast_table(seed=3):
    """The battered table, a prop of its own: the Crown ending's last shot is this table a year later, so it has to lift out and travel.
    A slab of old deck on two cast feet from some machine, a pot of rice, grilled fish, two bowls."""
    mk = Maker(seed)
    r = mk.r
    mk.fine = 2.5
    a = np.linspace(0, 2 * np.pi, 33)
    rim = np.stack([0.62 * np.cos(a) * (1 + 0.05 * np.sin(3 * a)), 0.40 * np.sin(a) * (1 + 0.04 * np.cos(2 * a)), 0 * a], -1)
    rows = [rim * k + [0, 0, 0.34] for k in (0.001, 0.5, 0.96, 1.0)] + [rim + [0, 0, 0.285], rim * 0.96 + [0, 0, 0.28], rim * 0.001 + [0, 0, 0.28]]
    mk.grid("wood", np.array(rows), mk.vary(JH.WOODS[1], 0.05))
    for sx in (-0.36, 0.36):
        q = bez([(sx - 0.10, 0, 0.0), (sx - 0.12, 0, 0.14), (sx, 0, 0.285), (sx + 0.12, 0, 0.14), (sx + 0.10, 0, 0.0)], 15)
        for sy in (-0.2, 0.2):
            mk.tube("steel", q + [0, sy, 0], 0.028, (0.36, 0.26, 0.12), 7, flat=0.5)
    with mk.at(move(0.05, 0.05, 0.34)):                              # the rice pot
        mk.lathe("steel", [(0.10, 0), (0.135, 0.05), (0.14, 0.13), (0.125, 0.16), (0.13, 0.17)], (0.06, 0.055, 0.05), 16, 0.01)
        mk.lathe("rough", [(0.001, 0.145), (0.08, 0.14), (0.122, 0.13)], (0.74, 0.71, 0.63), 16)
    for x, y in ((-0.34, -0.12), (0.36, -0.14)):                     # two bowls
        with mk.at(move(x, y, 0.34)):
            mk.lathe("rough", [(0.035, 0), (0.075, 0.03), (0.09, 0.06), (0.084, 0.058), (0.07, 0.03), (0.001, 0.012)], mk.vary((0.36, 0.30, 0.22)), 14)
    with mk.at(move(-0.18, 0.16, 0.345)):                            # grilled fish on a leaf of tin
        mk.grid("tin", np.array([[(-0.16, -0.08, 0), (0.16, -0.08, 0.003)], [(-0.16, 0.08, 0.002), (0.16, 0.08, 0)]]), (0.30, 0.31, 0.30), 0.004, False)
        for o in (-0.035, 0.035):
            x = np.linspace(-0.12, 0.12, 9)
            w = 0.028 * np.sin(np.pi * np.clip((x + 0.12) / 0.26 + 0.04, 0, 1)) ** 0.7
            mk.tube("rough", np.stack([x, 0 * x + o, 0 * x + 0.02], -1), np.maximum(w, 0.004), (0.24, 0.15, 0.08), 6, flat=0.5)
    del r
    return mk, dict(r=(0.62, 0.40), h=0.5)


# ---------------------------------------------------------------------------- the neighbours
def net_loft(seed=21):
    """The net maker's: a tall open bay where nets hang their whole length to dry and be mended, and a loft over it under half a boat.
    Tall and narrow because nets are long and the air under the stone is still; its landing is the neighbours' crossroads."""
    mk = Maker(seed)
    r = mk.r
    W, D, H0, H1 = 3.1, 2.4, 4.4, 10.6          # half width, half depth, the terrace, the loft floor
    legs = [(sx * W, sy * D) for sx in (-1, 1) for sy in (-1, 1)] + [(0, -D), (0, D)]
    for x, y in legs:
        P = mk.pole((x + r.normal(0, 0.2), y + r.normal(0, 0.2), -4.5), (x * 0.94, y * 0.94, H1 + 0.1), 0.15, pick(r, JH.WOODS), 0.006, n=12)
        JH.crust(mk, r, P, 0.17)
    JH.deck(mk, r, -W - 1.5, W + 1.5, -D - 1.6, D + 0.6, H0, 0.0, 0.0, False)
    JH.deck(mk, r, -W - 0.2, W + 0.2, -D - 0.3, D + 0.3, H1, 0.0, 0.0, False)
    for sy in (-1, 1):
        _brace(mk, r, (-W, sy * D, 0.7), (W * 0.94, sy * D * 0.94, H0 - 0.4), 0.07)
        _brace(mk, r, (W, sy * D, H0 + 0.3), (-W * 0.94, sy * D * 0.94, H1 - 0.4), 0.06)
    for i, x in enumerate(np.linspace(-W + 0.5, W - 0.5, 4)):      # the drying bay: nets the height of a house
        JH.net(mk, r, (x, -D + 0.15, H1 - 0.25), (x + 0.1, D - 0.15, H1 - 0.3), 5.2 + 0.3 * (i % 2))
    hull = JH.hull_fn(7.8, 2.5, 2.3, 0.5, H1 + 1.7)                   # the loft's roof: a fishing boat's after half, her eye still on it
    JH.strakes(mk, r, hull, 0.0, 0.62, [JH.PAINTS[2], JH.PAINTS[4], JH.WOODS[1]], 6, 26)
    JH.eye(mk, hull, 0.52, 0.55, 0.40)
    for sy in (-1, 1):
        at = lambda x, zz, sy=sy: np.array([-3.9 + x, sy * (D + 0.05), zz])  # noqa: E731
        JH.boards(mk, r, 0.3, 5.6, lambda x: H1 + 1.9, lambda x: H1, at, [JH.WOODS[0], JH.WOODS[1], JH.PAINTS[2]], 0.19)
    with mk.at(JH.facing((0.9, -D - 0.12, H1 + 0.05), (0, -1, 0))):
        JH.door(mk, r, 0.8, 1.7, JH.PAINTS[2], 0.2, 0.08, ajar=True)
    mk.ladder((W + 0.9, -D - 0.9, H0), (W + 0.25, -D - 0.25, H1 + 0.5), 0.46)
    mk.ladder((-W - 0.9, -D - 1.9, -2.5), (-W - 0.9, -D - 1.55, H0 + 0.5), 0.5)
    rail = [np.array([x, -D - 1.5, H0]) for x in np.linspace(-W - 0.2, W + 1.4, 5)]
    for p in rail:
        mk.pole(p - [0, 0, 0.1], p + [0, 0, 1.0], 0.035, pick(r, JH.WOODS), 0.02, lash=False, n=5)
    for a, b in zip(rail[:-1], rail[1:]):
        mk.rope(a + [0, 0, 0.92], b + [0, 0, 0.92], 0.06, 0.016, n=8)
    JH.basket(mk, r, (-1.0, -D - 0.8, H0 + 0.04), 0.3)
    JH.floats(mk, r, (W + 0.6, D + 0.1, H0 + 1.6), 9, 0.12)
    p = JH.pipe(mk, r, (-1.5, 0.6, H1 + 3.3), 1.1)
    return mk, dict(r=(W + 1.5, D + 1.6), h=H1 + 4.2, pipe=p, yard=dict(
        east=np.array([W + 1.5, -0.4, H0]), west=np.array([-W - 1.5, -0.4, H0]), south=np.array([0.6, -D - 1.6, H0]), north=np.array([0.0, D + 0.6, H0]),
        stand=[np.array([-0.5, -D - 0.9, H0 + 0.045]), np.array([1.8, -D - 1.0, H0 + 0.045]), np.array([-2.6, -1.0, H0 + 0.045])]))


def painter_slip(seed=22):
    """The boat painter's: a slip so low a boat floats onto it at high water and dries out on the ebb. Paint wants shade and no wind, which
    is why the painters are under the stone; every bow that leaves here has its eye."""
    mk = Maker(seed)
    r = mk.r
    Lw, W = 7.5, 2.1
    for i in range(int(Lw / 0.24)):                                 # the ramp: greased planks running down into the sea
        x = -Lw / 2 + 0.24 * i
        z = 0.95 - 1.75 * (i * 0.24) / Lw
        mk.plank("wood", (x, -W, z + r.normal(0, 0.006)), (x + r.normal(0, 0.01), W, z), 0.215, 0.05, mk.vary(pick(r, JH.WOODS), 0.14))
    for x in np.linspace(-Lw / 2 + 0.3, Lw / 2 - 0.3, 4):
        for y in (-W + 0.2, W - 0.2):
            z = 0.95 - 1.75 * (x + Lw / 2) / Lw
            P = mk.pole((x + r.normal(0, 0.1), y, -4.0), (x, y, z - 0.03), 0.10, pick(r, JH.WOODS), 0.01)
            JH.crust(mk, r, P, 0.11)
    for y in (-0.55, 0.55):                                          # two rails the keel rides
        mk.tube("steel", [(-Lw / 2, y, 1.0), (Lw / 2, y, -0.78)], 0.045, (0.20, 0.15, 0.11), 7)
    JH.deck(mk, r, -Lw / 2 - 3.2, -Lw / 2 + 0.1, -W - 0.8, W + 0.8, 0.98, 0.0, 0.0, False)
    for x in (-Lw / 2 - 2.9, -Lw / 2 - 0.2):
        for y in (-W - 0.5, W + 0.5):
            P = mk.pole((x, y, -4.0), (x, y, 3.3 + 0.5 * (x > -Lw / 2 - 1)), 0.09, pick(r, JH.WOODS), 0.01)
            JH.crust(mk, r, P, 0.1)
    T = lambda u, v: np.stack([-Lw / 2 - 3.4 + 4.0 * u, -W - 1.0 + (2 * W + 2.0) * v, 3.25 + 0.55 * u - 0.12 * np.sin(np.pi * v)], -1)  # noqa: E731
    JH.tin(mk, r, T, 4, 3)
    # the bench: pots, brushes in a jar, a stool, practice planks with eyes on them
    bx = -Lw / 2 - 2.3
    mk.grid("wood", np.array([[(bx - 0.7, W + 0.1, 1.78), (bx + 0.7, W + 0.1, 1.78)], [(bx - 0.7, W + 0.55, 1.78), (bx + 0.7, W + 0.55, 1.78)]]), JH.WOODS[1], 0.05, False)
    for sx in (-0.6, 0.6):
        mk.pole((bx + sx, W + 0.32, 0.98), (bx + sx, W + 0.32, 1.75), 0.04, JH.WOODS[0], 0.01, lash=False, n=5)
    for i, c in enumerate(((0.62, 0.10, 0.06), (0.05, 0.18, 0.40), (0.78, 0.74, 0.62), (0.03, 0.03, 0.03), (0.70, 0.46, 0.08))):
        with mk.at(move(bx - 0.55 + 0.27 * i, W + 0.30 + 0.05 * (i % 2), 1.83)):
            mk.lathe("tin", [(0.06, 0), (0.07, 0.13)], (0.25, 0.24, 0.22), 10)
            mk.lathe("paint", [(0.001, 0.11), (0.066, 0.11)], c, 10)
    with mk.at(move(bx + 0.2, 0.9, 0.98)):
        mk.lathe("wood", [(0.001, 0.42), (0.17, 0.42), (0.17, 0.38), (0.04, 0.36), (0.05, 0.0)], JH.WOODS[3], 10)
    for i in range(3):
        with mk.at(move(bx - 0.9 + 0.1 * i, -W - 0.55 + 0.08 * i, 0.98), rot((0, 1, 0), -12), rot(UP, 90)):
            mk.grid("paint", np.array([[(-0.55, 0, 0.0), (0.55, 0, 0.0)], [(-0.55, 0, 0.42), (0.55, 0, 0.42)]]), pick(r, JH.PAINTS), 0.02, False)
            H_ = lambda u, s: np.stack([(u - 0.5) * 1.0 + 0 * s, 0 * u - 0.012, 0.21 + 0.2 * s], -1)  # noqa: E731
            JH.eye(mk, H_, 0.5, 0.0, 0.22, 0.004)
    return mk, dict(r=(Lw / 2 + 3.4, W + 1.0), h=3.9, yard=dict(cradle=np.array([0.6, 0.0, 0.35]), slope=math.degrees(math.atan2(1.75, Lw)),
                                                               stand=[np.array([bx + 0.2, 0.2, 1.03]), np.array([-Lw / 2 - 0.9, -1.2, 1.03])], land=np.array([-Lw / 2 - 3.2, 0, 0.98])))


def kitchen_hull(seed=23):
    """The shared kitchen: the after end of a broken hull, stood open to the lane. Six families cook here because one fire under a steel
    shell is safer than six in tin houses, and because the hull's own flue still draws. It floats on its old tanks; the gangway hinges."""
    mk = Maker(seed)
    r = mk.r
    Lh, B, Hh = 13.0, 3.6, 5.2
    cols = [pick(r, JH.HULLS) for _ in range(4)] + [(0.34, 0.15, 0.09)]
    rad = lambda u: 1 - 0.55 * np.clip(2 * u - 1, 0, 1) ** 2.2        # the stern narrows; the other end is where she broke  # noqa: E731
    S = lambda u, v: np.stack([Lh * (u - 0.5), -B * rad(u) * np.cos(v), 0.35 + Hh * rad(u) ** 0.6 * np.maximum(np.sin(v), -0.18)], -1)  # noqa: E731
    mk.patches("plate", S, (0.0, 1.0, 0.95, math.pi + 0.12), cols, 1.5, seam="rivet", gone=0.05)          # the back and the roof: the front is open
    mk.patches("plate", S, (0.0, 1.0, -0.12, 0.30), cols, 1.4, seam="rivet", gone=0.08)                   # a low wall along the lane
    for u in np.linspace(0.0, 0.97, 8):
        v = np.linspace(-0.12, math.pi + 0.12, 34)
        mk.tube("steel", S(np.full(34, u), v) * [1, 0.985, 0.985] + [0, 0, 0.01], r.uniform(0.07, 0.10), mk.vary(JH.BONE), 8)
    e = np.linspace(0.30, math.pi + 0.1, 40)                           # the torn edge, bent and rusted
    q = S(np.full(40, 0.0), e) + np.stack([-0.25 * np.abs(np.sin(e * 7)), 0 * e, 0 * e], -1)
    mk.tube("plate", q, 0.06, (0.22, 0.09, 0.04), 6)
    JH.deck(mk, r, -Lh / 2 + 0.2, Lh / 2 - 1.2, -B - 1.7, B * 0.72, 0.62, 0.0, 0.0, False)
    for i, x in enumerate(np.linspace(-Lh / 2 + 1.4, Lh / 2 - 3.0, 3)):      # three hearths on a bed of tile, a shared flue up the shell
        with mk.at(move(x, B * 0.38, 0.66)):
            mk.lathe("rough", [(0.55, 0), (0.58, 0.38), (0.5, 0.42), (0.45, 0.30), (0.001, 0.28)], (0.30, 0.17, 0.11), 14, 0.03)
            mk.lathe("glow", [(0.001, 0.30), (0.40, 0.31)], (1.0, 0.36, 0.08), 12)
            mk.lathe("steel", [(0.26, 0.44), (0.30, 0.60), (0.31, 0.62)], (0.05, 0.045, 0.04), 12, 0.02)
            mk.tube("tin", bez([(0.5, 0.45, 0.5), (0.45, 0.8, 2.4), (0.2, 0.9, Hh * 0.84)], 9), 0.09, (0.09, 0.08, 0.07), 8)
    top = S(np.array([0.42]), np.array([math.pi / 2 + 0.25]))[0]
    p = JH.pipe(mk, r, top + [0, 0, 0.1], 1.9, 0.13)
    tx = -Lh / 2 + 2.2                                               # one long table, benches both sides
    mk.grid("wood", np.array([[(tx, -B - 0.95, 1.42), (tx + 5.6, -B - 0.98, 1.42)], [(tx, -B - 0.1, 1.42), (tx + 5.6, -B - 0.05, 1.42)]]), JH.WOODS[1], 0.06, False)
    for y in (-B - 1.35, -B + 0.3):
        mk.grid("wood", np.array([[(tx + 0.1, y - 0.14, 1.08), (tx + 5.5, y - 0.14, 1.08)], [(tx + 0.1, y + 0.14, 1.08), (tx + 5.5, y + 0.14, 1.08)]]), JH.WOODS[0], 0.045, False)
        for x in np.linspace(tx + 0.4, tx + 5.2, 4):
            mk.pole((x, y, 0.64), (x, y, 1.05), 0.04, JH.WOODS[2], 0.0, lash=False, n=4)
    for x in np.linspace(tx + 0.3, tx + 5.3, 4):
        for y in (-B - 0.85, -B - 0.2):
            mk.pole((x, y, 0.64), (x, y, 1.40), 0.045, JH.WOODS[2], 0.0, lash=False, n=4)
    for i in range(7):
        JH.jar(mk, r, (Lh / 2 - 2.0 + r.uniform(-0.5, 0.5), -B * 0.2 + 0.45 * i - 1.2, 0.66), r.uniform(0.5, 0.8))
    for i in range(4):
        with mk.at(move(tx + 0.8 + 1.3 * i, -B - 0.5 + r.uniform(-0.15, 0.15), 1.48)):
            mk.lathe("rough", [(0.05, 0), (0.12, 0.05), (0.13, 0.09), (0.11, 0.085), (0.001, 0.02)], mk.vary((0.36, 0.30, 0.22)), 12)
    JH.washing(mk, r, S(np.array([0.1]), np.array([0.32]))[0] + [0, -0.3, 0.1], S(np.array([0.8]), np.array([0.32]))[0] + [0, -0.3, 0.2], sag=0.25)
    for u in (0.12, 0.55, 0.85):
        JH.fish(mk, r, S(np.array([u]), np.array([1.0]))[0] + [0, -0.9, -0.5], 0.40, yaw=r.uniform(0, 3))
    # the gangway: hinged at the hull, free on its rollers at the dock, so it takes up the tide; and the moorings, fore and aft
    g0, g1 = np.array([Lh / 2 - 1.3, -B - 1.2, 0.66]), np.array([Lh / 2 + 3.1, -B - 2.0, 0.24])
    mk.plank("wood", g0, g1, 0.85, 0.05, JH.WOODS[1])
    for o in (-0.42, 0.42):
        side = unit(np.cross(g1 - g0, UP)) * o
        mk.rope(g0 + side + [0, 0, 0.9], g1 + side + [0, 0, 0.9], 0.05, 0.014, n=8)
        for t in (0.0, 0.5, 1.0):
            q = g0 + (g1 - g0) * t + side
            mk.pole(q, q + [0, 0, 0.92], 0.025, JH.WOODS[0], 0.0, lash=False, n=4)
    return mk, dict(r=(Lh / 2, B + 1.7), h=Hh + 2.0, pipe=p, yard=dict(
        gangway=g1, moor=[np.array([-Lh / 2 + 0.3, -B - 1.6, 0.9]), np.array([Lh / 2 - 1.4, B * 0.7, 0.9])],
        seats=[np.array([tx + 0.9 + 1.25 * i, -B - 1.35, 1.12]) for i in range(4)] + [np.array([tx + 1.5 + 1.25 * i, -B + 0.3, 1.12]) for i in range(3)],
        stand=[np.array([-Lh / 2 + 1.4 + 2.9 * i, B * 0.38 - 1.0, 0.665]) for i in range(3)], fires=[np.array([x, B * 0.38, 1.0]) for x in np.linspace(-Lh / 2 + 1.4, Lh / 2 - 3.0, 3)]))


def trader_deck(seed=24):
    """The trader's: a loading deck broad enough for two boats at once, roofed so the stock stays dry while it is counted. On the outer edge
    of the neighbourhood, at the mouth of the lane, where a loaded boat need not pass anyone's washing."""
    mk = Maker(seed)
    r = mk.r
    W, D, Z = 5.2, 3.3, 1.25
    JH.deck(mk, r, -W, W, -D, D, Z, 0.0, 0.0, False)
    for x in np.linspace(-W + 0.3, W - 0.3, 4):
        for y in (-D + 0.25, 0.0, D - 0.25):
            P = mk.pole((x + r.normal(0, 0.12), y + r.normal(0, 0.12), -4.5), (x, y, Z - 0.05 if abs(y) < 1 else 4.6 + 0.9 * (y > 0)), 0.12, pick(r, JH.WOODS), 0.008, n=10)
            JH.crust(mk, r, P, 0.13)
    T = lambda u, v: np.stack([-W - 0.6 + (2 * W + 1.2) * u, D + 0.7 - (2 * D + 1.9) * v, 5.55 - 1.05 * v - 0.16 * np.sin(np.pi * u) + 0.05 * np.sin(5 * u)], -1)  # noqa: E731
    JH.tin(mk, r, T, 8, 3)
    for v in (0.06, 0.5, 0.94):
        q = T(np.linspace(0, 1, 9), np.full(9, v)) - UP * 0.06
        mk.tube("wood", q, 0.05, mk.vary(pick(r, JH.WOODS)), 6)
    # a counting shed at the back with a shuttered hatch, scales, and stock in stamped crates
    for sx in (-1, 1):
        at = lambda x, zz, sx=sx: np.array([sx * 1.9, D - 2.2 + x, zz])  # noqa: E731
        JH.boards(mk, r, 0.0, 2.1, lambda x: Z + 2.3, lambda x: Z, at, [JH.WOODS[0], JH.PAINTS[3]], 0.18)
    at = lambda x, zz: np.array([-1.9 + x, D - 2.2, zz])  # noqa: E731
    JH.boards(mk, r, 0.0, 3.8, lambda x: Z + 2.3, lambda x: Z + (1.05 if 1.0 < x < 2.8 else 0.0), at, [JH.WOODS[1], JH.PAINTS[3], JH.WOODS[0]], 0.18)
    mk.grid("wood", np.array([[(-0.95, D - 2.45, Z + 1.05), (0.95, D - 2.45, Z + 1.05)], [(-0.95, D - 2.1, Z + 1.05), (0.95, D - 2.1, Z + 1.05)]]), JH.WOODS[3], 0.05, False)
    with mk.at(move(0.3, D - 2.32, Z + 1.10)):                       # the scales
        mk.tube("steel", [(0, 0, 0), (0, 0, 0.42)], 0.014, (0.35, 0.25, 0.12), 6)
        mk.tube("steel", [(-0.24, 0, 0.40), (0.24, 0, 0.40)], 0.009, (0.35, 0.25, 0.12), 5)
        for sx in (-0.24, 0.24):
            with mk.at(move(sx, 0, 0.14)):
                mk.lathe("steel", [(0.001, 0.0), (0.08, 0.015)], (0.40, 0.29, 0.14), 10)
            mk.tube("rope", [(sx, 0, 0.40), (sx, 0, 0.16)], 0.004, (0.2, 0.15, 0.1), 3)
    spots = [(-3.9, 1.6), (-3.1, 2.3), (-4.1, 0.6), (3.6, 2.0), (4.2, 1.1), (3.2, 1.0), (-3.6, -0.6)]
    for i, (x, y) in enumerate(spots):
        s = (r.uniform(0.6, 0.85), r.uniform(0.45, 0.6), r.uniform(0.38, 0.5))
        _crate(mk, r, (x, y, Z + 0.045), s, r.uniform(-0.3, 0.3))
        if i % 3 == 0:
            _crate(mk, r, (x + 0.05, y, Z + 0.05 + s[2]), (s[0] * 0.9, s[1] * 0.9, 0.36), r.uniform(-0.4, 0.4))
    for i in range(4):
        _drum(mk, r, (1.2 + 0.68 * (i % 2), 1.6 + 0.66 * (i // 2), Z + 0.045))
    for i in range(3):
        _coil(mk, (-1.0 + 1.0 * i, -D + 0.9, Z + 0.05), 0.36, mark=True)
    for x in (-W + 0.5, 0.0, W - 0.5):                               # bitts along the loading edge, with old rope fenders
        P = mk.pole((x, -D + 0.15, Z - 0.3), (x, -D + 0.15, Z + 0.55), 0.09, JH.WOODS[2], 0.0, lash=True, n=5)
        JH.floats(mk, r, (x + 0.4, -D - 0.1, Z - 0.1), 3, 0.14)
        del P
    mk.ladder((W - 0.6, -D - 0.25, -1.5), (W - 0.6, -D + 0.05, Z + 0.5), 0.5)
    return mk, dict(r=(W + 0.6, D + 1.2), h=6.0, yard=dict(berths=[np.array([-2.6, -D - 1.35, 0.0]), np.array([2.4, -D - 1.35, 0.0])],
                                                           stand=[np.array([-2.4, -D + 0.8, Z + 0.045]), np.array([0.9, -0.9, Z + 0.045]), np.array([2.6, -D + 0.9, Z + 0.045])],
                                                           land=np.array([-W, 0.8, Z])))


def float_dock(seed=25, n=3):
    """A dock on sealed drums, for whoever ties up: a level that moves with the sea beside decks that don't."""
    mk = Maker(seed)
    r = mk.r
    ln = 2.6 * n
    JH.deck(mk, r, -ln / 2, ln / 2, -1.1, 1.1, 0.22, 0.0, 0.0, False)
    for x in np.linspace(-ln / 2 + 0.7, ln / 2 - 0.7, n * 2):
        with mk.at(move(x, 0, 0.0), rot((1, 0, 0), 90)):
            mk.lathe("plate", [(0.001, -1.05), (0.26, -1.02), (0.28, -0.3), (0.28, 0.3), (0.26, 1.02), (0.001, 1.05)], mk.vary(pick(r, JH.HULLS)), 12, 0.01)
    for x in (-ln / 2 + 0.2, ln / 2 - 0.2):
        P = mk.pole((x, 1.0, -4.5), (x, 1.0, 1.6), 0.10, pick(r, JH.WOODS), 0.006)
        JH.crust(mk, r, P, 0.12)
        a = np.linspace(0, 2 * np.pi, 13)
        mk.tube("steel", np.stack([x + 0.16 * np.cos(a), 1.0 + 0.16 * np.sin(a), 0 * a + 0.30], -1), 0.018, (0.2, 0.15, 0.1), 5, caps=False)     # the ring that lets it rise
    JH.basket(mk, r, (r.uniform(-1, 1), 0.5, 0.26), 0.24)
    return mk, dict(r=(ln / 2, 1.1), h=1.6, yard=dict(ends=[np.array([-ln / 2, 0, 0.26]), np.array([ln / 2, 0, 0.26])]))


# ---------------------------------------------------------------------------- on stone
def gallery(seed=31, ln=6.4, w=1.9, drop=3.2, hoist=False, home=True):
    """A landing hung on the stone. The wall is at y = 0 behind it and rises; an armour lip is `drop` metres overhead. Two beams are let into
    old mooring holes and carry the deck; braces take its outer edge down to the stone; hangers run up to rings set under the lip, and
    that is where every rope on it ends. With hoist: a sheer-legs over the edge and a coil on its way up, the way a household gets one home."""
    mk = Maker(seed)
    r = mk.r
    JH.deck(mk, r, -ln / 2, ln / 2, -w, 0.1, 0.0, 0.0, 0.0, False)
    xs = np.linspace(-ln / 2 + 0.35, ln / 2 - 0.35, 3)
    for x in xs:
        mk.pole((x, 0.55, -0.12), (x, -w - 0.12, -0.12), 0.085, pick(r, JH.WOODS), 0.004, lash=False, n=6)            # beam into the wall
        _brace(mk, r, (x, 0.35, -1.9 - 0.3 * r.random()), (x, -w + 0.12, -0.16), 0.06)                                 # brace to the stone below
        top = np.array([x + r.normal(0, 0.1), 0.25, drop])
        mk.rope((x, -w + 0.08, 0.0), top, 0.0, 0.02, n=10)                                                              # hanger to the lip
        a = np.linspace(0, 2 * np.pi, 11)
        mk.tube("steel", top + np.stack([0.07 * np.cos(a), 0 * a, 0.07 * np.sin(a) - 0.03], -1), 0.014, (0.22, 0.13, 0.07), 5, caps=False)      # the ring
        mk.tube("steel", [top + [0, 0, 0.02], top + [0, 0.3, 0.22]], 0.02, (0.2, 0.12, 0.07), 5)
    rail = [np.array([x, -w + 0.06, 0.0]) for x in np.linspace(-ln / 2 + 0.1, ln / 2 - 0.1, 4)]
    for p in rail:
        mk.pole(p - [0, 0, 0.1], p + [0, 0, 1.0], 0.032, pick(r, JH.WOODS), 0.02, lash=False, n=5)
    for a, b in zip(rail[:-1], rail[1:]):
        for z in (0.5, 0.95):
            mk.rope(a + [0, 0, z], b + [0, 0, z], 0.05, 0.014, n=8)
    if home:
        if r.random() < 0.6:
            JH.washing(mk, r, (-ln / 2 + 0.3, -w + 0.2, 2.1), (ln / 2 - 0.3, -w + 0.25, 2.2), sag=0.18)
        for _ in range(int(r.integers(1, 4))):
            p = (r.uniform(-ln / 2 + 0.4, ln / 2 - 0.4), r.uniform(-w + 0.3, -0.5), 0.04)
            JH.basket(mk, r, p, r.uniform(0.18, 0.26)) if r.random() < 0.5 else JH.jar(mk, r, p, r.uniform(0.4, 0.6))
    info = dict(r=(ln / 2, w), h=drop, yard=dict(ends=[np.array([-ln / 2, -w / 2, 0.0]), np.array([ln / 2, -w / 2, 0.0])], stand=[np.array([x, -w * 0.55, 0.045]) for x in (-1.6, 0.4, 2.0)]))
    if hoist:
        hx = ln / 2 - 0.9
        head = np.array([hx, -w - 1.55, 3.0])
        for sx in (-0.55, 0.55):
            mk.pole((hx + sx, -w + 0.25, 0.0), head, 0.065, pick(r, JH.WOODS), 0.006, lash=False, n=8)
        mk.lash(np.array([head - [0, 0, 0.3], head - [0, 0, 0.1], head + [0, 0, 0.1]]), np.full(3, 0.09), 0.3, turns=8)
        mk.rope(head, (hx, 0.2, 2.6), 0.0, 0.02, n=6)                                    # backstay to a ring in the wall
        with mk.at(move(*(head - [0, 0, 0.28]))):
            mk.lathe("wood", [(0.001, -0.10), (0.07, -0.07), (0.085, 0), (0.07, 0.07), (0.001, 0.10)], JH.WOODS[2], 10)   # the block
        fall = head - [0, 0, 0.38]
        load = fall - [0, 0, 5.5]
        mk.rope(fall, load + [0, 0, 0.5], 0.0, 0.016, n=8)
        for o in (0.0, 2.1, 4.2):
            mk.rope(load + [0, 0, 0.5], load + [0.3 * math.cos(o), 0.3 * math.sin(o), 0.16], 0.0, 0.01, n=4)
        _coil(mk, load - [0, 0, 0.05], 0.34)
        mk.rope(fall + [0.05, 0, 0], (hx - 0.5, -w + 0.3, 0.9), 0.25, 0.016, n=10)      # the hauling part, to hand
        info["yard"]["load"], info["yard"]["hauler"] = load, np.array([hx - 0.7, -w + 0.55, 0.045])
    return mk, info


def crown_home(seed=41):
    """The crowded home high on the arm: three rooms on a ledge meant for one, everything it needs coming up on a rope. Up here there is sun
    all day and a view of the whole harbour, and the price is carrying every jar of water up or hoisting it."""
    mk, info = gallery(seed, 9.5, 2.6, 6.5, hoist=True, home=True)
    r = mk.r
    for i, (x, z, k) in enumerate(((-2.6, 0.0, 1.0), (0.7, 0.0, 0.9), (-1.2, 2.55, 0.85))):
        w, d, h = 1.45 * k, 1.05 * k, 2.3 * k
        cols = [pick(r, JH.WOODS), pick(r, JH.PAINTS), pick(r, JH.WOODS)]
        for sy, y in ((-1, -0.55 - 2 * d), (1, -0.55)):
            JH.boards(mk, r, -w, w, lambda q: z + h, lambda q: z, lambda q, zz, y=y, x=x: np.array([x + q, y, zz]), cols, 0.18)
        for sx in (-1, 1):
            JH.boards(mk, r, -d, d, lambda q: z + h, lambda q: z, lambda q, zz, sx=sx, x=x, d=d, w=w: np.array([x + sx * w, -0.55 - d + q, zz]), cols, 0.18)
        with mk.at(JH.facing((x + 0.2, -0.55 - 2 * d - 0.06, z + 0.03), (0, -1, 0))):
            JH.door(mk, r, 0.7 * k, 1.7 * k, None, 0.12, 0.05, ajar=i == 1)
        with mk.at(JH.facing((x - 0.75 * k, -0.55 - 2 * d - 0.05, z + 1.4 * k), (0, -1, 0))):
            JH.window(mk, r, 0.36, 0.40, 0.05)
        if z > 0 or i == 1:
            T = lambda u, v, x=x, z=z, w=w, d=d, h=h: np.stack([x - w - 0.3 + (2 * w + 0.6) * u, -0.1 - (2 * d + 0.9) * v, z + h + 0.55 - 0.5 * v - 0.1 * np.sin(np.pi * u)], -1)  # noqa: E731
            JH.tin(mk, r, T, 3, 2)
    mk.ladder((-0.1, -2.3, 0.0), (-0.3, -2.0, 2.6), 0.42)
    JH.pipe(mk, r, (-1.2, -1.0, 5.1), 1.0)
    JH.washing(mk, r, (-4.5, -2.45, 2.0), (-0.4, -2.5, 4.4), sag=0.3)
    info["h"] = 6.5
    return mk, info


def link(seed, length, rise=0.0, w=1.05, sag=None):
    """A plank walk on two cables between landings: the upper walkways. It starts at the origin and runs along +x."""
    mk = Maker(seed)
    r = mk.r
    sag = length * 0.045 if sag is None else sag
    n = max(6, int(length / 0.27))
    t = (np.arange(n) + 0.5) / n
    on = lambda q: np.stack([length * q, 0 * q, rise * q - 4 * sag * q * (1 - q)], -1)  # noqa: E731
    C = on(t)
    for i in range(n):
        if r.random() < 0.025:
            continue
        mk.plank("wood", C[i] + [0, -w / 2 - r.uniform(0, 0.06), r.normal(0, 0.008)], C[i] + [r.normal(0, 0.01), w / 2 + r.uniform(0, 0.06), 0], 0.235, 0.04, mk.vary(pick(r, JH.WOODS), 0.14))
    q = np.linspace(0, 1, max(12, int(length / 0.8)))
    for sy in (-1, 1):
        mk.tube("rope", on(q) + [0, sy * w / 2, -0.05], 0.03, mk.vary((0.36, 0.26, 0.14)), 6)
        mk.tube("rope", on(q) + np.stack([0 * q, 0 * q + sy * (w / 2 + 0.06), 1.0 - 0.10 * np.sin(np.pi * q)], -1), 0.02, mk.vary((0.40, 0.29, 0.15)), 5)
        for u in np.linspace(0.02, 0.98, max(4, int(length / 1.5))):
            p = on(np.array([u]))[0]
            mk.tube("rope", [p + [0, sy * w / 2, -0.03], p + [0, sy * (w / 2 + 0.06), 1.0 - 0.10 * math.sin(math.pi * u)]], 0.011, (0.38, 0.27, 0.14), 4)
    return mk, dict(r=(length, w / 2), h=1.1, yard=dict(on=on))

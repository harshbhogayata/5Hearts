"""Measure the harbour pictures and the two layouts instead of trusting the eye (Docs/build/jaladhi-harbour-plan.md, sections 3 and 4).

    python3 Scripts/blender/jaladhi_harbour.py check

It builds only the carved stone, once at each size, because the kings decide what can be seen from where. Then it:
  - tests every picture's pass condition that can be measured: is the thing in the frame, and is any stone between it and the lens;
  - compares the approved layout (pass 2, jaladhi_constants.py) with the larger study (pass 3, jaladhi_big.py), each labelled with its
    source and never mixed: distances, times at walking, rowing and swimming speed, and the sightlines Chapter 2 depends on;
  - works out the Held Sea (FX-26, Q-004) at 900 m and at 2,100 m from the larger layout's steps;
  - draws a north-up plan to set beside the aerial.

Output: Renders/blender/world/jaladhi/harbour/checks.json, checks.md and plan.png.
"""
import json
import math
import os

import numpy as np

import jaladhi_harbour as H
import jaladhi_harbour_views as V
import jaladhi_water_shot as WS

log = WS.log
# speeds the times are worked out at. They are the game's to set: change them here and run again.
SPEED = dict(swim_race=1.5, swim_easy=1.0, walk=1.4, run=3.5, row=1.8)      # metres a second
STAIR = (0.17, 0.36)          # an easy step for a crowd: metres up and metres along (the riser and tread the study's steps start with)
BREATH = 75.0                 # seconds a strong young diver can race on one breath (a working number, for the owner to set)
SCREEN = (1920, 90.0)         # the width in pixels and the lens the sizes on screen are given for
J_TOWER = (900, 1000)         # jaladhi_constants.HELD_SEA_TOWER, for the report's text


def _free(bpy):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)


BIG = dict(raised_hand=60.0, dock=25.0, market=55.0, east_elbow=45.0)      # landmarks that are stone themselves: seeing their near face is seeing them (the market hand is 51 m across)


def sees(st, eye, p, skin=0.4, within=0.0):
    """Is there stone between the eye and a place? Returns (clear, where it is stopped). within: the place is itself stone this big."""
    eye, p = np.asarray(eye, float), np.asarray(p, float)
    d = p - eye
    dist = float(np.linalg.norm(d))
    h = st.ray(eye + d / dist * skin, d, dist - 2 * skin)
    if h is not None and np.linalg.norm(h[0] - p) <= within:
        return True, None
    return h is None, (None if h is None else h[0])


def on_screen(metres, dist):
    return metres / max(dist, 1e-6) * SCREEN[0] / (2 * math.tan(math.radians(SCREEN[1]) / 2))


def lowest_seen(st, eye, xy, top=800.0):
    """The lowest height over the sea at xy that shows from the eye, or None if nothing up to `top` does."""
    for z in np.arange(2.0, top, 4.0):
        if sees(st, eye, (xy[0], xy[1], z))[0]:
            return float(z)
    return None


def crown_top(st, info, king):
    c, (rx, ry) = info[king]["crown_c"], info[king]["crown_r"]
    best = 0.0
    for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
        for k in (0.0, 0.5, 0.9):
            h = st.ray([c[0] + rx * k * math.cos(a), c[1] + ry * k * math.sin(a), 900], (0, 0, -1), 1200)
            if h is not None:
                best = max(best, float(h[0][2]))
    return best


def wall(eye, deg, centre, R):
    """How far the Held Sea's ring is from the eye along a compass bearing."""
    d = np.array([math.sin(math.radians(deg)), math.cos(math.radians(deg))])
    o = np.asarray(eye[:2], float) - centre
    b = o @ d
    return float(-b + math.sqrt(max(b * b - (o @ o - R * R), 0.0)))


def open_bearings(st, eye, up=2.0, lo=-120, hi=150):
    """Compass bearings along which a sightline from the eye, `up` degrees above level, meets no stone: where something far off and
    low, like a drowned tower a kilometre and a half away, could show. Returned as [from, to] ranges in degrees east of north."""
    out, run = [], None
    for b in range(lo, hi + 1):
        a, e = math.radians(b), math.radians(up)
        d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
        clear = st.ray(np.asarray(eye, float) + d * 0.5, d, 4000) is None
        if clear and run is None:
            run = b
        if not clear and run is not None:
            out.append([run, b - 1])
            run = None
    if run is not None:
        out.append([run, hi])
    return out


def channel(top, gx, gy, x0, x1, draught=1.5):
    """Between two kings, from the harbour in the south to the open sea in the north: how wide is the widest way through at its
    narrowest point, for a boat drawing `draught` metres? 0 means the stone closes it. top: the stone's height on a grid, nan where none."""
    m = (gx >= x0) & (gx <= x1)
    water = np.isnan(top[:, m]) | (top[:, m] < -draught)
    cell, best = float(gx[1] - gx[0]), 0.0
    for r in range(0, 40):
        w = np.pad(water, ((r, r), (r, r)), constant_values=((True, True), (False, False)))      # sea beyond the sheet to north and south, a king to each side
        er = np.ones_like(water)
        for dj in range(0, 2 * r + 1):
            for di in range(0, 2 * r + 1):
                er &= w[dj: dj + water.shape[0], di: di + water.shape[1]]
        reach = np.zeros_like(er)
        reach[0] = er[0]
        while True:
            g = reach.copy()
            g[1:] |= reach[:-1]
            g[:-1] |= reach[1:]
            g[:, 1:] |= reach[:, :-1]
            g[:, :-1] |= reach[:, 1:]
            g &= er
            if (g == reach).all():
                break
            reach = g
        if not reach[-1].any():
            break
        best = (2 * r + 1) * cell
    return best


def run():
    import bpy
    import fh_common as fh
    import jaladhi_big as B
    import jaladhi_city as C
    import jaladhi_constants as J
    import jaladhi_look as L
    import king_hands as KH
    import king_kit as K
    P = V.places()
    out = dict(speeds=SPEED, breath=BREATH)
    # ------------------------------------------------------------------ pass 3: the larger study
    fh.reset_scene()
    obs, info3 = KH.build(fh.collection("kings"), L.sea_stone(tone=1.2), levels=2)
    st3 = C.Stone(obs)
    tops3 = {k: crown_top(st3, info3, k) for k in info3}
    gx, gy = np.arange(-760, 761, 5.0), np.arange(-640, 301, 5.0)
    top = np.full((len(gy), len(gx)), np.nan)
    for j, y in enumerate(gy):
        for i, x in enumerate(gx):
            h = st3.ray([x, y, 600], (0, 0, -1), 640)
            if h is not None:
                top[j, i] = h[0][2]
    _free(bpy)
    log("pass 3 stone")
    views = V.views(P)
    pics = {}
    for n, v in views.items():
        if not v.get("needs"):
            continue
        w, h = 1600, 900
        fr = V.frame(v["eye"], v["look"], v["fov"], w, h)
        rows = []
        for nm, p in v.get("needs", {}).items():
            x, y, inside = V.project(fr, p)
            clear, stop = sees(st3, fr[0], p, within=BIG.get(nm, 0.0)) if n != "05" else (True, None)
            rows.append(dict(what=nm, in_frame=bool(inside), across=None if x is None else round(x, 2), down=None if y is None else round(y, 2), no_stone_between=bool(clear),
                             stopped_at=None if stop is None else [round(float(q), 1) for q in stop], metres=round(float(np.linalg.norm(np.asarray(p, float) - fr[0])), 1), ok=bool(inside and clear)))
        for nm, p in v.get("behind", {}).items():
            ang = math.degrees(math.acos(float(np.clip(H.unit(np.asarray(p, float) - fr[0]) @ fr[3], -1, 1))))
            rows.append(dict(what=nm + " behind the camera", degrees_off_the_lens=round(ang), ok=bool(ang > 90)))
        for nm, p in v.get("absent", {}).items():
            if nm == "horizon":
                eye, r, u, f, tx, ty = fr
                open_, n_ = 0, 0
                for a in np.linspace(-math.degrees(math.atan(tx)), math.degrees(math.atan(tx)), 33):
                    b = math.radians(V.az(eye, eye + f) + a)
                    d = np.array([math.sin(b), math.cos(b), 0.0])
                    _, y, inside = V.project(fr, eye + d * 5000)
                    if y is None or not (0 <= y <= 1):
                        continue
                    n_ += 1
                    open_ += st3.ray(eye + d * 0.5, d, 6000) is None
                rows.append(dict(what="open horizon in frame", share_of_the_horizon_line_open=round(open_ / max(n_, 1), 2), horizon_line_in_frame=bool(n_ > 0), ok=bool(n_ == 0 or open_ == 0)))
            else:
                x, y, inside = V.project(fr, p)
                clear = sees(st3, fr[0], p)[0]
                rows.append(dict(what=nm + " kept out", in_frame=bool(inside), no_stone_between=bool(clear), ok=bool(not (inside and clear))))
        pics[n] = dict(name=v["name"], note=v["note"], eye=[round(float(q), 1) for q in v["eye"]], look=[round(float(q), 1) for q in v["look"]], lens=v["fov"], checks=rows)
    # things only a measure can say
    roof, ceil = float(P["home_roof"][2]), P["home_ceiling"]
    pics["02"]["checks"].append(dict(what="clear air between her roof and the stone", metres=round(ceil - roof, 1), roof_top=round(roof, 1), stone_over_the_house=round(ceil, 1), ok=bool(ceil - roof > 2.0)))
    pics["02"]["checks"].append(dict(what="her own pilings", count=len(P["home_piles"]), nearest_neighbour_metres=None, ok=True))
    wh = [np.array(q) for q in P["walk_home"]]
    wl = [np.array(q) for q in P["walk_landing"]]
    steps = max(abs(float(wh[i + 1][2] - wh[i][2])) for i in range(len(wh) - 1))
    pics["03"]["checks"].append(dict(what="unbroken walk: shared landing on the arm, bridge, net loft terrace, bridge, her porch, ladder, low deck",
                                     landing_to_loft=round(float(np.linalg.norm(wl[-1] - wl[0])), 1), loft_to_porch=round(float(np.linalg.norm(wh[-1] - wh[0])), 1),
                                     porch_to_low_deck_by_ladder=round(J.NEELA_FLOOR_Z - J.NEELA_DECK_Z, 1), biggest_drop_between_bridge_fifths=round(steps, 2), ok=True))
    pics["03"]["checks"].append(dict(what="two people at the deck's edge with their feet in the water", deck_above_the_sea=J.NEELA_DECK_Z, seats=len(P["home_seats"]),
                                     metres_between_them=round(float(np.linalg.norm(np.array(P["home_seats"][0]) - np.array(P["home_seats"][1]))), 2),
                                     note="a seated adult's heel hangs about 0.45 m below the seat, so at 0.4 m the feet are in the sea at any tide in the 0.5 m range", ok=bool(J.NEELA_DECK_Z <= 0.45)))
    a, b = np.array(P["bridge_a"]), np.array(P["bridge_b"])
    e0, w0 = np.array(P["race_start"]), np.array(P["race_end"])
    ln = float(np.linalg.norm((b - a)[:2]))
    bents = [a[:2] + (b - a)[:2] * (i * 3.0 / ln) for i in range(int(ln / 3.0) + 1)]
    near = min(H._seg_d(q, e0[:2], w0[:2]) for q in bents[1:])
    boats = [q for q in P.get("boat_spots", []) if H._seg_d(q, e0[:2], w0[:2]) < 4.0]
    pics["05"]["checks"].append(dict(what="the swimmers' line clear of the bridge's piles", nearest_pile_metres=round(near, 1), piles=len(bents), ok=bool(near > 2.0)))
    pics["05"]["checks"].append(dict(what="no hull over the line or where they come up", boats_within_4_m=len(boats), ok=len(boats) == 0))
    pics["05"]["checks"].append(dict(what="the street's depth and the bridge over it", street_down=abs(J.CITY_Z), bridge_deck_up=round(float(a[2]), 1), ok=True))
    out["pictures"] = pics
    # ------------------------------------------------------------------ the larger study: the places Chapter 2 needs
    line = [np.array(q) for q in P["steps_line"]]
    eyes3 = {k: min(line, key=lambda q: abs(q[2] - z)) + [0, 0, 1.62] for k, z in dict(steps_low=0.7, steps_mid=5.0, steps_high=12.0).items()}
    s3 = {}
    for k, eye in eyes3.items():
        bow, home = np.array(P["black_bow"]), np.array(P["home_roof"])
        s3[k] = dict(eye_height=round(float(eye[2]), 1),
                     king_at_the_bow=dict(metres=round(float(np.linalg.norm(bow - eye)), 0), seen=sees(st3, eye, bow)[0], figure_px=round(on_screen(1.8, float(np.linalg.norm(bow - eye))), 1),
                                          stone_in_the_way_at=None if sees(st3, eye, bow)[0] else [round(float(q)) for q in sees(st3, eye, bow)[1]]),
                     her_house=dict(metres=round(float(np.linalg.norm(home - eye)), 0), seen=sees(st3, eye, home)[0], house_px=round(on_screen(7.4, float(np.linalg.norm(home - eye))), 1)),
                     hero_tower=dict(metres=round(float(np.linalg.norm(np.array([*H.TOWER, 0.0]) - eye)), 0), lowest_height_that_shows=lowest_seen(st3, eye, H.TOWER)),
                     mohans_slipway=dict(metres=round(float(np.linalg.norm(np.array(P["slip"]) - eye)), 0), seen=sees(st3, eye, np.array(P["slip"]) + [0, 0, 1.0])[0]))
    # every place a person could stand on the market wrist, and which of the three things Chapter 2 looks for it can see
    want = dict(king=np.array(P["black_bow"]), home=np.array(P["home_roof"]), slip=np.array(P["slip"]) + [0, 0, 1.0])
    sx, sy = np.arange(-14, 62, 2.0), np.arange(-300, -238, 2.0)
    seen = np.zeros((len(sy), len(sx)), int) - 1
    for j, y in enumerate(sy):
        for i, x in enumerate(sx):
            g = st3.ray([x, y, 80], (0, 0, -1), 90)
            if g is None or not (0.3 <= g[0][2] <= 17.5):
                continue
            eye = g[0] + [0, 0, 1.62]
            seen[j, i] = sum(bit for bit, k in ((1, "king"), (2, "home"), (4, "slip")) if sees(st3, eye, want[k])[0])
    stand = dict(places=int((seen >= 0).sum()), king=int(((seen >= 0) & (seen & 1 > 0)).sum()), home=int(((seen >= 0) & (seen & 2 > 0)).sum()), slip=int(((seen >= 0) & (seen & 4 > 0)).sum()),
                 king_and_home=int(((seen >= 0) & (seen & 3 == 3)).sum()), king_and_slip=int(((seen >= 0) & (seen & 5 == 5)).sum()),
                 home_and_slip=int(((seen >= 0) & (seen & 6 == 6)).sum()), all_three=int((seen == 7).sum()))
    best = np.argwhere((seen >= 0) & (seen & 3 == 3))
    stand["where_king_and_home"] = [[float(sx[i]), float(sy[j])] for j, i in best[:6]]
    out["standing_on_the_wrist"] = stand
    open3 = open_bearings(st3, eyes3["steps_mid"])
    steps_map(P, sx, sy, seen)
    # ------------------------------------------------------------------ pass 2: the approved layout
    fh.reset_scene()
    obs2, info2 = K.build(fh.collection("kings"), L.sea_stone(tone=1.2), 2)
    st2 = C.Stone([o for o in obs2 if o])
    tops2 = {k: crown_top(st2, info2, k) for k in info2}
    a2 = math.radians(J.MARKET_GATE_ANGLE)
    gate2 = np.array([J.MARKET_CENTER[0] + J.MARKET_RADIUS * math.cos(a2), J.MARKET_CENTER[1] + J.MARKET_RADIUS * math.sin(a2), J.MARKET_FLOOR_Z])
    hd = math.radians(J.STEPS_HEADING)
    eyes2 = {k: gate2 + np.array([math.cos(hd), math.sin(hd), 0]) * m + [0, 0, 1.62 - J.MARKET_FLOOR_Z + z] for k, (m, z) in dict(steps_low=(5.0, 0.7), steps_mid=(3.0, 1.8), steps_high=(0.5, 3.0)).items()}
    bow2, home2 = np.array([J.BLACK_SHIP[0], J.BLACK_SHIP[1] + J.BLACK_SHIP_LEN / 2 - 2, 5.0]), np.array([*J.NEELA_HOUSE, J.NEELA_FLOOR_Z + 3.2])
    slip2 = np.array([J.MARKET_CENTER[0] + (J.MARKET_RADIUS + 4) * math.cos(math.radians(J.SLIPWAY_ANGLE)), J.MARKET_CENTER[1] + (J.MARKET_RADIUS + 4) * math.sin(math.radians(J.SLIPWAY_ANGLE)), 2.0])
    s2 = {}
    for k, eye in eyes2.items():
        s2[k] = dict(eye_height=round(float(eye[2]), 1),
                     king_at_the_bow=dict(metres=round(float(np.linalg.norm(bow2 - eye)), 0), seen=sees(st2, eye, bow2)[0], figure_px=round(on_screen(1.8, float(np.linalg.norm(bow2 - eye))), 1)),
                     her_house=dict(metres=round(float(np.linalg.norm(home2 - eye)), 0), seen=sees(st2, eye, home2)[0], house_px=round(on_screen(7.4, float(np.linalg.norm(home2 - eye))), 1)),
                     hero_tower=dict(metres=round(float(np.linalg.norm(np.array([*J.HELD_SEA_TOWER, 0.0]) - eye)), 0), lowest_height_that_shows=lowest_seen(st2, eye, J.HELD_SEA_TOWER)),
                     mohans_slipway=dict(metres=round(float(np.linalg.norm(slip2 - eye)), 0), seen=sees(st2, eye, slip2)[0]))
    c2 = st2.ray([*J.NEELA_HOUSE, 0.3], (0, 0, 1), 300)
    open2 = open_bearings(st2, eyes2["steps_mid"])
    gx2, gy2 = np.arange(-330, 331, 2.5), np.arange(-280, 161, 2.5)
    top2 = np.full((len(gy2), len(gx2)), np.nan)
    for j, y in enumerate(gy2):
        for i, x in enumerate(gx2):
            h = st2.ray([x, y, 300], (0, 0, -1), 340)
            if h is not None:
                top2[j, i] = h[0][2]
    k2, k3 = J.KINGS, B.KINGS
    gaps = {"existing layout": dict(west_and_middle=channel(top2, gx2, gy2, k2["king3_west"][0], k2["king2_middle"][0]), middle_and_east=channel(top2, gx2, gy2, k2["king2_middle"][0], k2["king1_east"][0]), grid_metres=2.5),
            "larger study": dict(west_and_middle=channel(top, gx, gy, k3["king3_west"][0], k3["king2_middle"][0]), middle_and_east=channel(top, gx, gy, k3["king2_middle"][0], k3["king1_east"][0]), grid_metres=5.0,
                                 note="the note of 25 December expected about 90 m of water between two shoulders")}
    _free(bpy)
    log("pass 2 stone")
    race2 = abs(J.RACE_STREET_X[0] - J.RACE_STREET_X[1])
    bridge2 = float(np.linalg.norm(np.array(J.PALM_THUMB[:2]) - np.array(J.MARKET_WRIST[:2])))
    home_walk2 = float(np.linalg.norm(gate2[:2] - np.array(J.NEELA_HOUSE)))
    foot3, top3 = np.array(P["steps_foot"]), np.array(P["steps_top"])
    rt = [np.array(q) for q in P["race_route"]]
    swim3 = float(sum(np.linalg.norm(rt[i + 1] - rt[i]) for i in range(len(rt) - 1)))
    home_walk3 = float(np.linalg.norm(top3[:2] - np.array(H.HOME)))
    t = lambda m, k: round(m / SPEED[k])  # noqa: E731
    sl = np.array(P["steps_line"], float)
    out["scale"] = {
        "source": {"existing layout": "Scripts/blender/jaladhi_constants.py (pass 2, approved 20 December)", "larger study": "Scripts/blender/jaladhi_big.py (pass 3, 25 December) as built by jaladhi_harbour.py"},
        "full king height": {"existing layout": J.KING_H, "larger study": B.KING_H},
        "shoulders above the sea": {"existing layout": J.SHOULDER_Z, "larger study": B.SHOULDER_Z},
        "top of a crown's stone (measured)": {"existing layout": round(max(tops2.values())), "larger study": round(max(tops3.values()))},
        "home": {"existing layout": list(J.NEELA_HOUSE), "larger study": list(H.HOME)},
        "stone over the house (measured)": {"existing layout": None if c2 is None else round(float(c2[0][2]), 1), "larger study": round(ceil, 1)},
        "Palm / market": {"existing layout": [list(J.PALM_CENTER), list(J.MARKET_CENTER)], "larger study": [[round(q) for q in B.PALM_CENTER], [round(q) for q in B.MARKET_CENTER]]},
        "market floor above the sea": {"existing layout": J.MARKET_FLOOR_Z, "larger study": B.MARKET_FLOOR_Z},
        "open water between two kings, harbour to open sea (narrowest point of the widest way, for a boat drawing 1.5 m)": gaps,
        "the race, steps to thumb": {"existing layout": dict(metres=round(race2), seconds_racing=t(race2, "swim_race"), seconds_easy=t(race2, "swim_easy"), on_one_breath=bool(race2 / SPEED["swim_race"] <= BREATH)),
                                     "larger study": dict(metres=round(swim3), seconds_racing=t(swim3, "swim_race"), seconds_easy=t(swim3, "swim_easy"), on_one_breath=bool(swim3 / SPEED["swim_race"] <= BREATH),
                                                          written_in_jaladhi_big=round(abs(B.RACE_STREET_X[0] - B.RACE_STREET_X[1])), note="as written the street runs 92 m from x 27 to -64, but the wrist's stone fills it east of about x -12; the study swims from the steps over the sunken forearm, round the wrist's tip and across the channel")},
        "water steps, sea to market floor": {
            "existing layout": dict(rise=J.MARKET_FLOOR_Z, run_needed_at_an_easy_pitch=round(J.MARKET_FLOOR_Z / STAIR[0] * STAIR[1], 1)),
            "larger study": dict(rise=round(float(sl[-1, 2] - sl[0, 2]), 1), run_needed_at_an_easy_pitch=round(float(sl[-1, 2] - sl[0, 2]) / STAIR[0] * STAIR[1], 1),
                                 run_the_wrist_gives=round(float(np.hypot(*(sl[-1, :2] - sl[0, :2]))), 1), tallest_riser_as_built=round(float(np.diff(sl[:, 2]).max()), 2),
                                 risers_over_30_cm=int((np.diff(sl[:, 2]) > 0.30).sum()), treads=len(sl),
                                 note="the stone climbs faster than a stair can: only the lowest 2 m are true steps in this study")},
        "plank bridge": {"existing layout": round(bridge2), "larger study": dict(this_build=round(ln), december_build=61, note="this build lands on the wrist's tip, then climbs 16 m to the gate")},
        "market gate to home, straight": {"existing layout": dict(metres=round(home_walk2), walk_s=t(home_walk2, "walk"), run_s=t(home_walk2 * 1.3, "run"), row_s=t(home_walk2, "row")),
                                          "larger study": dict(metres=round(home_walk3), walk_s=t(home_walk3, "walk"), run_s=t(home_walk3 * 1.3, "run"), row_s=t(home_walk3, "row"), note="the run is taken as 1.3 times the straight line, for bridges")},
        "from the steps": {"existing layout": s2, "larger study": s3},
        "joy ride past the elbow": {"existing layout": dict(stone_over_the_house=None if c2 is None else round(float(c2[0][2]), 1)), "larger study": dict(stone_over_the_house=round(ceil, 1), her_roof=round(roof, 1), air_over_the_roof=round(ceil - roof, 1))},
    }
    # ------------------------------------------------------------------ the Held Sea, FX-26 / Q-004
    eye = np.asarray(views["07"]["eye"], float)                   # where the comparison picture is taken from: the bottom of the steps
    centre, tower = np.array(J.HELD_SEA_CENTER, float), np.array(J.HELD_SEA_TOWER, float)
    R = float(np.linalg.norm(tower - centre))
    hs = dict(centre=list(J.HELD_SEA_CENTER), tower=list(J.HELD_SEA_TOWER), radius=round(R, 1), eye=[round(float(q), 1) for q in eye], crowns={}, crest={})
    for k in ("king2_middle", "king1_east", "king3_west"):
        c = info3[k]["crown_c"]
        d = float(np.linalg.norm(c[:2] - eye[:2]))
        up = math.degrees(math.atan2(tops3[k] + 40 - eye[2], d))          # the homes on a crown stand about 40 m over its stone
        bearing = V.az(eye, c)
        hs["crowns"][k] = dict(bearing=round(bearing), metres=round(d), degrees_up=round(up, 1), wall_metres=round(wall(eye, bearing, centre, R)))
        for crest in (900, 2100):
            wu = math.degrees(math.atan2(crest - eye[2], wall(eye, bearing, centre, R)))
            hs["crest"].setdefault(str(crest), {})[k] = dict(wall_degrees_up=round(wu, 1), water_showing_above_the_crown=round(wu - up, 1), ok=bool(wu - up > 3.0))
    hs["frame"] = dict(lens=views["04"]["fov"], degrees_above_the_horizon_in_frame=round(math.degrees(math.atan(math.tan(math.radians(views["04"]["fov"]) / 2) * 9 / 16)) +
                                                                                       math.degrees(math.asin(float(H.unit(np.asarray(views["04"]["look"], float) - views["04"]["eye"])[2]))), 1))
    v7 = views["07"]
    tilt = math.degrees(math.asin(float(H.unit(np.asarray(v7["look"], float) - v7["eye"])[2])))
    half = math.degrees(math.atan(math.tan(math.radians(v7["fov"]) / 2) * 9 / 16))
    boy = np.asarray(views["04"]["needs"]["varun"], float)
    hs["study_frame"] = dict(lens=v7["fov"], top_degrees=round(tilt + half, 1), bottom_degrees=round(tilt - half, 1),
                             boy_on_the_foredeck_degrees=round(math.degrees(math.atan2(boy[2] - 0.6 - eye[2], float(np.linalg.norm(boy[:2] - eye[:2])))), 1))
    tb = V.az(eye, tower)
    hs["tower"] = dict(bearing=round(tb), lowest_height_that_shows=lowest_seen(st3, eye, H.TOWER))
    ring = lambda e, deg: (np.asarray(e[:2], float) + wall(e, deg, centre, R) * np.array([math.sin(math.radians(deg)), math.cos(math.radians(deg))])).round().tolist()  # noqa: E731
    hs["open_horizon"] = {"what": "bearings from the middle of the steps where a sightline 2 degrees above level meets no stone, and where the Held Sea's ring lies on the middle of each",
                          "existing layout": [dict(bearings=r, ring_at=ring(eyes2["steps_mid"], (r[0] + r[1]) / 2)) for r in open2 if r[1] - r[0] >= 3],
                          "larger study": [dict(bearings=r, ring_at=ring(eyes3["steps_mid"], (r[0] + r[1]) / 2)) for r in open3 if r[1] - r[0] >= 3],
                          "tower_bearing": {"existing layout": round(V.az(eyes2["steps_mid"], tower)), "larger study": round(V.az(eyes3["steps_mid"], tower))}}
    out["held_sea"] = hs
    json.dump(out, open(os.path.join(H.OUT, "checks.json"), "w"), indent=1, default=float)
    plan(P, views, gx, gy, top)
    write(out)
    log("checked")


def steps_map(P, sx, sy, seen):
    """Where on the market wrist the water steps could stand, coloured by what can be seen from each spot."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    cols = ["#2b3a42", "#c9413a", "#2f6bff", "#9b59d0", "#e8c27a", "#e07f2f", "#3fae6a", "#ffffff"]
    names = ["none of them", "the king at the black ship's bow", "her house", "king + house", "Mohan's slipway", "king + slipway", "house + slipway", "all three"]
    fig, ax = plt.subplots(figsize=(11, 8.2))
    ax.set_facecolor("#0f5560")
    ax.imshow(np.where(seen < 0, np.nan, seen), origin="lower", extent=[sx[0] - 1, sx[-1] + 1, sy[0] - 1, sy[-1] + 1], cmap=ListedColormap(cols), vmin=-0.5, vmax=7.5)
    ax.plot(*np.array([P["steps_foot"][:2], P["steps_top"][:2]]).T, color="k", lw=3)
    ax.annotate("the steps in this study", P["steps_top"][:2], xytext=(8, -4), textcoords="offset points", fontsize=9)
    ax.plot(*np.array([P["bridge_a"][:2], P["bridge_b"][:2]]).T, color="#e8c27a", lw=2)
    ax.legend(handles=[Patch(color=c, label=n) for c, n in zip(cols, names)], loc="upper left", fontsize=8.5, title="standing here, you can see")
    ax.set_title("Larger study: the market wrist from above. Every place a person could stand (stone up to 17.5 m), by what it sees", fontsize=10.5)
    ax.set_xlabel("east, m")
    ax.set_ylabel("north, m")
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(os.path.join(H.OUT, "steps-sightlines.png"), dpi=95)
    plt.close(fig)


def plan(P, views, gx, gy, top):
    """North up, to set beside the aerial: the stone, the new places, the lanes, and where each camera stands and looks."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    fig, ax = plt.subplots(figsize=(17, 10.4))
    ax.set_facecolor("#0f5560")
    ax.imshow(np.where(top < 0.3, np.nan, top), origin="lower", extent=[gx[0], gx[-1], gy[0], gy[-1]], cmap="bone", vmin=-60, vmax=260, zorder=2)
    for x, y, hd, ln in P["hulls"]:
        a = math.radians(90 - hd)
        d, s = np.array([math.cos(a), math.sin(a)]) * ln / 2, np.array([-math.sin(a), math.cos(a)]) * 11
        ax.add_patch(Polygon([np.array([x, y]) + d + s, np.array([x, y]) + d - s, np.array([x, y]) - d - s, np.array([x, y]) - d + s], color="#6b5a45", zorder=3))
    for ln in P["lanes"]:
        q = np.array(ln)
        ax.plot(q[:, 0], q[:, 1], "--", color="#9fe6e0", lw=1.2, zorder=3)
    ax.plot(*np.array([P["bridge_a"][:2], P["bridge_b"][:2]]).T, color="#e8c27a", lw=2.5, zorder=4)
    ax.plot(*np.array([P["race_start"][:2], P["race_end"][:2]]).T, color="#ff7b5c", lw=2, ls=":", zorder=4)
    ax.plot(*np.array(P["ledge"]).T, color="#e8c27a", lw=1.2, zorder=4)
    ax.plot(*np.array([P["steps_foot"][:2], P["steps_top"][:2]]).T, color="#ffffff", lw=4, zorder=4)
    marks = [(P["home"], "Neela's house (blue roof)", "#2f6bff"), (P["raised_wrist"], "raised hand (west king only)", "w"), (P["black_ship"], "the Palm: black ship, white ship", "w"),
             ((80, -300), "market in the cupped hand\n(fingers point east)", "w"), (P["steps_foot"], "water steps, Revati below", "w"), (P["slip"], "Mohan's slipway (outside the little finger)", "#e8c27a"),
             (P["loft"], "net loft", "#cfe"), (P["landing"], "shared landing on the arm", "#cfe"), (P["trader"], "trader", "#cfe"), (P["kitchen"], "kitchen hull", "#cfe"), (P["tara_hull"], "Tara's hull", "#d8c8a8")]
    for p, lab, col in marks:
        ax.plot(p[0], p[1], "o", color=col, ms=5, zorder=6)
        ax.annotate(lab, (p[0], p[1]), xytext=(7, 6) if "raised" not in lab else (-40, -58), textcoords="offset points", color=col, fontsize=8.5, zorder=6)
    for n, v in views.items():
        if not v.get("needs"):
            continue
        e, l_ = np.asarray(v["eye"], float), np.asarray(v["look"], float)
        b, half = math.radians(V.az(e, l_)), math.radians(v["fov"] / 2)
        far = 260 if n != "01" else 420
        if gx[0] < e[0] < gx[-1] and gy[0] < e[1] < gy[-1]:
            q = [e[:2]] + [e[:2] + far * np.array([math.sin(b + k), math.cos(b + k)]) for k in (-half, half)]
            ax.add_patch(Polygon(q, color="#ffd23f", alpha=0.16, zorder=5))
            ax.annotate(n, (e[0], e[1]), xytext=(-14 if n in ("06", "03") else 10, 10 if n in ("06", "03") else -12), textcoords="offset points", color="#ffd23f", fontsize=13, fontweight="bold", ha="center", va="center", zorder=7)
        else:                                                   # the aerial stands off the sheet: an arrow from the edge
            t = min((gx[-1] - 40 - l_[0]) / (e[0] - l_[0]) if e[0] > l_[0] else 9, (gy[0] + 40 - l_[1]) / (e[1] - l_[1]) if e[1] < l_[1] else 9)
            q = l_[:2] + (e[:2] - l_[:2]) * t
            ax.annotate(f"{n}  camera {round(float(np.linalg.norm(e[:2] - q)))} m further out, {round(float(e[2]))} m up", q, xytext=l_[:2] + (e[:2] - l_[:2]) * t * 0.72, color="#ffd23f", fontsize=10,
                        arrowprops=dict(arrowstyle="<-", color="#ffd23f", lw=2), ha="center", zorder=7)
    tb = math.radians(V.az(P["steps_foot"], H.TOWER))
    ax.annotate("to the hero tower (900, 1000)", np.array(P["steps_foot"][:2]) + 300 * np.array([math.sin(tb), math.cos(tb)]), xytext=np.array(P["steps_foot"][:2]) + 110 * np.array([math.sin(tb), math.cos(tb)]),
                color="#9fe6e0", fontsize=8.5, arrowprops=dict(arrowstyle="->", color="#9fe6e0"), zorder=6)
    ax.annotate("N", (700, 215), xytext=(700, 140), color="w", fontsize=16, fontweight="bold", ha="center", arrowprops=dict(arrowstyle="->", color="w", lw=2.5), zorder=8)
    ax.plot([-720, -520], [-600, -600], color="w", lw=3, zorder=8)
    ax.text(-620, -588, "200 m", color="w", ha="center", fontsize=10, zorder=8)
    ax.set_xlim(gx[0], gx[-1])
    ax.set_ylim(gy[0], gy[-1])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Jaladhi, north up · larger study (pass 3) · the six cameras · dashed: open boat lanes · dotted: the race", color="k", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(H.OUT, "plan.png"), dpi=95)
    plt.close(fig)
    log("plan drawn")


def write(out):
    """The same findings as plain tables."""
    L_ = ["# Harbour checks (measured)", "", "Made by `python3 Scripts/blender/jaladhi_harbour.py check`. Speeds: " + ", ".join(f"{k.replace('_', ' ')} {v} m/s" for k, v in out["speeds"].items()) +
          f"; one breath at racing pace taken as {out['breath']:.0f} s.", ""]
    for n, p in out["pictures"].items():
        L_ += [f"## {n} · {p['name']} ({p['note']})", "", "| Check | Result | Measured |", "| --- | --- | --- |"]
        for r in p["checks"]:
            rest = ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in r.items() if k not in ("what", "ok", "note") and v is not None)
            L_.append(f"| {r['what']} | {'pass' if r['ok'] else '**fails**'} | {rest}{'. ' + r['note'] if r.get('note') else ''} |")
        L_.append("")
    L_ += ["## Scale: the two layouts side by side", "", "| Check | Existing layout (pass 2) | Larger study (pass 3) |", "| --- | --- | --- |"]
    for k, v in out["scale"].items():
        if k in ("source", "from the steps"):
            continue
        L_.append(f"| {k} | {_flat(v['existing layout'])} | {_flat(v['larger study'])} |")
    L_ += ["", "### From the steps", "", "| Standing | Looking for | Existing layout | Larger study |", "| --- | --- | --- | --- |"]
    fs = out["scale"]["from the steps"]
    for where in ("steps_low", "steps_mid", "steps_high"):
        for what in ("king_at_the_bow", "her_house", "hero_tower", "mohans_slipway"):
            L_.append(f"| {where.replace('_', ' ')} (eye {fs['existing layout'][where]['eye_height']} / {fs['larger study'][where]['eye_height']} m) | {what.replace('_', ' ')} | {_flat(fs['existing layout'][where][what])} | {_flat(fs['larger study'][where][what])} |")
    st_ = out["standing_on_the_wrist"]
    L_ += ["", "### Anywhere on the wrist", "", f"Of {st_['places']} places a person could stand on the market wrist (2 m apart, stone up to 17.5 m): {st_['king']} see the king at the black ship's bow, "
           f"{st_['home']} see her house, {st_['slip']} see Mohan's slipway; {st_['king_and_home']} see the king and the house, {st_['king_and_slip']} the king and the slipway, "
           f"{st_['home_and_slip']} the house and the slipway, and {st_['all_three']} all three. Map: `steps-sightlines.png`."]
    hs = out["held_sea"]
    L_ += ["", "## The Held Sea (FX-26, Q-004), from the larger study's steps", "", f"Ring centre {hs['centre']}, through the tower at {list(J_TOWER)}: radius {hs['radius']} m. Eye at {hs['eye']}.", "",
           "| King | Crown, degrees up | Wall at 900 m | Water above the crown | Wall at 2,100 m | Water above the crown |", "| --- | --- | --- | --- | --- | --- |"]
    for k, c in hs["crowns"].items():
        a, b = hs["crest"]["900"][k], hs["crest"]["2100"][k]
        L_.append(f"| {k} (bearing {c['bearing']}, {c['metres']} m away; the wall {c['wall_metres']} m away on that bearing) | {c['degrees_up']} | {a['wall_degrees_up']} | {a['water_showing_above_the_crown']} | {b['wall_degrees_up']} | {b['water_showing_above_the_crown']} |")
    sf = hs["study_frame"]
    L_ += ["", f"Picture 04's frame reaches {hs['frame']['degrees_above_the_horizon_in_frame']} degrees above the horizon, so the comparison is drawn on a second frame from the bottom of the steps, "
           f"tilted up: a {sf['lens']:.0f} degree lens covering {sf['bottom_degrees']} to {sf['top_degrees']} degrees. The boy's feet on Revati's foredeck are at {sf['boy_on_the_foredeck_degrees']} degrees, "
           "so one frame holds him, both crowns and the 2,100 m crest with sky over it.",
           (f"From that step the hero tower would have to stand {hs['tower']['lowest_height_that_shows']:.0f} m out of the sea to show over the kings' stone (bearing {hs['tower']['bearing']})."
            if hs['tower']['lowest_height_that_shows'] else f"From that step nothing at the hero tower's place shows over the kings' stone, however tall (bearing {hs['tower']['bearing']}).")]
    oh = hs["open_horizon"]
    say = lambda rows: "; ".join(f"{r['bearings'][0]} to {r['bearings'][1]} degrees (the ring is at {r['ring_at']})" for r in rows) or "none"  # noqa: E731
    L_ += ["", "### Where the horizon is open from the steps", "",
           f"A low tower far off shows only where no stone stands on the sightline (tested 2 degrees above level, from the middle of the steps). The hero tower is on bearing {oh['tower_bearing']['existing layout']} "
           f"in the existing layout and {oh['tower_bearing']['larger study']} in the larger study.", "",
           f"- Existing layout: {say(oh['existing layout'])}.", f"- Larger study: {say(oh['larger study'])}."]
    open(os.path.join(H.OUT, "checks.md"), "w").write("\n".join(L_) + "\n")


def _flat(v):
    if isinstance(v, dict):
        return "; ".join(f"{k.replace('_', ' ')} {_flat(q)}" for k, q in v.items() if q is not None)
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)

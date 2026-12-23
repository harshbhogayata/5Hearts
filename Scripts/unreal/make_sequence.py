"""Turn the prologue's opening cameras into one moving cut: a Level Sequence with slow camera moves, the doors
sliding away, the machine rising out of the pit while its rings swing open, and the needle's strike.

    bash Cloud/unreal-python.sh Scripts/unreal/make_sequence.py       # makes /Game/Prologue/Seq_Opening
    bash Cloud/render-opening.sh                                      # renders it to a video

It can be run again at any time. Timings and cameras come from Scripts/prologue_shots.py. The bird's shots
(0:37 to 0:52 in the animatic) aren't here yet, so this cut runs straight from the red sky to the machine.
"""
import math
import os
import sys

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
sys.path.insert(0, os.path.join(ROOT, "Scripts"))
import machine_layout as ml  # noqa: E402
import prologue_shots as ps  # noqa: E402

FPS = 24
MAP, DIR, NAME = "/Game/Maps/Prologue_Plaza", "/Game/Prologue", "Seq_Opening"
STOWED = -96.0                       # how far down the machine waits: its highest point is then 14 m under the paving
AWAY = -250000.0                     # centimetres: the strike's lights wait far below, where they reach nothing
EAL = unreal.EditorAssetLibrary
LINEAR = unreal.MovieSceneKeyInterpolation.LINEAR


def log(*a):
    unreal.log("FH: " + " ".join(str(x) for x in a))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    path = f"{DIR}/{NAME}"
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, DIR, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS, 1))

    plan, f = [], 0
    for s in ps.shots():
        if s["time"]:
            n = int(round((s["time"][1] - s["time"][0]) * FPS))
            if s["name"] in ("Cam_A2", "Cam_Strike"):
                n = int(4.5 * FPS)
            plan.append((s, f, f + n))
            f += n
    end = f
    seq.set_playback_start(0)
    seq.set_playback_end(end)
    span = {s["name"]: (a, b) for s, a, b in plan}

    def move(actor, keys, rot=None, size=None, hold=()):
        """keys: {frame: (x, y, z)} in Unreal's centimetres; rot: {frame: (roll, pitch, yaw)}."""
        for c in actor.get_components_by_class(unreal.SceneComponent):
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
        b = seq.add_possessable(actor)
        sec = b.add_track(unreal.MovieScene3DTransformTrack).add_section()
        sec.set_range(0, end)
        ch = sec.get_all_channels()
        r0, sc = actor.get_actor_rotation(), actor.get_actor_scale3d()
        rot = rot or {0: (r0.roll, r0.pitch, r0.yaw)}
        for fr, v in keys.items():
            for i in range(3):
                ch[i].add_key(unreal.FrameNumber(int(fr)), float(v[i]), interpolation=LINEAR)
        prev = None
        for fr, v in sorted(rot.items()):
            v = list(v)
            if prev:                                      # never the long way round
                v = [q + 360 * round((p - q) / 360) for p, q in zip(prev, v)]
            prev = v
            for i in range(3):
                ch[3 + i].add_key(unreal.FrameNumber(int(fr)), float(v[i]), interpolation=LINEAR)
        for fr, v in (size or {0: (sc.x, sc.y, sc.z)}).items():
            for i in range(3):
                ch[6 + i].add_key(unreal.FrameNumber(int(fr)), float(v[i]), interpolation=unreal.MovieSceneKeyInterpolation.CONSTANT if fr in hold else LINEAR)
        return b

    # cameras, and the cuts between them
    cuts = seq.add_track(unreal.MovieSceneCameraCutTrack)
    for s, a, b in plan:
        cam = actors[s["name"]]
        pos, rot = {}, {}
        for fr in range(a, b + 1, 4):
            t = (fr - a) / (b - a)
            t = t * 0.7 + ease(t) * 0.3                   # nearly even, soft at both ends
            p = [u + (v - u) * t for u, v in zip(s["p0"], s["p1"])]
            l = [u + (v - u) * t for u, v in zip(s["l0"], s["l1"])]
            if s["state"] == "strike":                    # the ground shakes after the blow
                k = max(0.0, 1 - max(0, fr - HIT(span)) / (2.2 * FPS)) if fr >= HIT(span) else 0.0
                p[2] += 0.10 * k * math.sin(fr * 2.9)
                l[0] += 0.9 * k * math.sin(fr * 2.1)
                l[2] += 0.7 * k * math.sin(fr * 3.3)
            if s["state"] == "risen" and s["name"] == "Cam_Rise":      # and trembles while the doors and the machine move
                k = min(1.0, (fr - a) / 20) * min(1.0, max(0, b - 20 - fr) / 60)
                p[2] += 0.035 * k * math.sin(fr * 2.3)
                l[0] += 0.22 * k * math.sin(fr * 1.7)
                l[2] += 0.26 * k * math.sin(fr * 2.9)
            d = [v - u for u, v in zip(p, l)]
            pos[fr] = (p[0] * 100, -p[1] * 100, p[2] * 100)
            rot[fr] = (0.0, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(-d[1], d[0])))
        bind = move(cam, pos, rot)
        sec = cuts.add_section()
        sec.set_range(a, b)
        sec.set_camera_binding_id(seq.get_binding_id(bind))

    # the doors sink and slide away as the machine's shot begins
    r0, r1 = span["Cam_Rise"]
    for side, n in ((-1, "SM_MO_Door_W"), (1, "SM_MO_Door_E")):
        door = next(a for k, a in actors.items() if k.startswith(n))
        keys = {0: (0, 0, 0)}
        for fr in range(r0 - 12, r0 + 67, 3):
            t = (fr - r0 + 12) / 78
            keys[fr] = (side * ml.DOOR_SLIDE * 100 * ease((t - 0.18) / 0.82), 0, ml.DOOR_DROP * 100 * ease(t / 0.18))
        move(door, keys)

    # the machine climbs, and its rings swing out of the flat one after another
    def lift(fr):
        return STOWED * (1 - ease((fr - r0 - 30) / (r1 - r0 - 42)))

    hit = HIT(span)
    marks = [0] + list(range(r0, r1 + 1, 3)) + [end]
    for n, a in actors.items():
        if n.startswith("Machine_") and n != "Machine_Shaft" and not n.startswith("Machine_Ring") and n != "Machine_Needle":
            z = a.get_actor_location().z
            move(a, {fr: (0, 0, z + lift(fr) * 100) for fr in marks})
    keys = {fr: (0, 0, (lift(fr) + ml.NEEDLE_UP) * 100) for fr in marks if fr < hit}
    for k in range(9):                                    # it falls like a hammer, and stops dead
        t = k / 8
        keys[hit - 8 + k] = (0, 0, (ml.NEEDLE_UP + (ml.NEEDLE_DOWN - ml.NEEDLE_UP) * t * t) * 100)
    move(actors["Machine_Needle"], keys)
    rots = [{} for _ in ml.RINGS]
    steps = [0] + list(range(r0, end + 1, 3))
    for fr in steps:
        tilts = []
        for i, g in enumerate(ml.RINGS):
            t = 1.0 if i == 0 else ease((fr - r0 - 84 - 14 * i) / 96)
            drift = 0.0 if i == 0 else 1.6 * i * math.sin((fr - r0) / FPS * 0.35 + i) * t     # never quite still
            tilts.append(g["tilt"] * t + drift)
        for i, m in enumerate(ml.poses(tilts)):
            ax = [unreal.Vector(*(m[q][k] * (-1 if (q == 1) != (k == 1) else 1) for q in range(3))) for k in range(3)]
            r = unreal.MathLibrary.make_rotation_from_axes(*ax)
            rots[i][fr] = (r.roll, r.pitch, r.yaw)
    for i, g in enumerate(ml.RINGS):
        a = actors["Machine_" + g["name"]]
        move(a, {fr: (0, 0, (ml.Z0 + lift(fr)) * 100) for fr in marks}, rots[i])

    # a thousand years of dust lifts off the doors' rim as they go, hangs, and sinks back into the pit
    if "Rise_Dust" in actors:
        k = [(0, AWAY, 4.9, 0.6), (r0 - 1, AWAY, 4.9, 0.6), (r0, -380, 4.9, 0.6), (r0 + 22, 0, 5.1, 3.2), (r0 + 70, 0, 6.0, 6.0), (r0 + 120, -160, 7.0, 5.4), (r0 + 188, -1500, 8.4, 3.0), (r0 + 189, AWAY, 8.4, 3.0)]
        move(actors["Rise_Dust"], {fr: (0, 0, z) for fr, z, _, _ in k}, size={fr: (w, w, h) for fr, _, w, h in k})

    if "Stone_Plug" in actors:                            # the old stone is whole until the needle goes through it
        move(actors["Stone_Plug"], {0: (0, 0, 0), hit - 1: (0, 0, 0), hit: (0, 0, AWAY)})

    # white light, from the blow on
    for n, a in actors.items():
        if n.startswith("Strike_"):
            z = a.get_actor_location().z
            size, hold = None, ()
            if n == "Strike_Dust":                        # the blow's dust rolls outward, fast and then slowly
                size = {fr: (1.3 + 15.0 * (1 - math.exp(-(fr - hit) / FPS * 0.75)),) * 2 + (0.8 + 7.5 * (1 - math.exp(-(fr - hit) / FPS * 1.3)),) for fr in range(hit, end + 1, 2)}
                c0, c1 = span["Cam_Strike"]                   # the same moment again from the crowd: a wall of it comes at the camera
                size = {fr: v for fr, v in size.items() if fr < c0}
                hold = (max(size),)
                for fr in range(c0, end + 1, 2):
                    t = (fr - c0) / (c1 - c0)
                    size[fr] = (3.4 + 3.5 * t ** 0.8,) * 2 + (3.6 + 5.4 * t,)      # it stops short of the camera: from inside, it's only a thin sheet
            move(a, {0: (0, 0, AWAY), hit - 1: (0, 0, AWAY), hit: (0, 0, z)}, size=size, hold=hold)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    EAL.save_loaded_asset(seq)
    log("sequence saved", path, end, "frames,", round(end / FPS, 1), "seconds; the needle hits at", round(hit / FPS, 1))
    make_config()


def HIT(span):
    return span["Cam_A2"][0] + int(1.4 * FPS)


def make_config():
    """Two render presets: Cfg_Draft, 1280x720 for a quick look, and Cfg_Final, 1920x1080 with twice the smoothing."""
    for name, w, h, n in (("Cfg_Draft", 1280, 720, 2), ("Cfg_Final", 1920, 1080, 4)):
        path = f"{DIR}/{name}"
        if EAL.does_asset_exist(path):
            EAL.delete_asset(path)
        cfg = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DIR, unreal.MoviePipelinePrimaryConfig, unreal.MoviePipelinePrimaryConfigFactory())
        out = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        out.set_editor_property("output_resolution", unreal.IntPoint(w, h))
        out.set_editor_property("output_directory", unreal.DirectoryPath(os.path.join(ROOT, "Renders", "opening")))
        out.set_editor_property("file_name_format", "{frame_number}")
        out.set_editor_property("override_existing_output", True)
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_JPG)
        aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        aa.set_editor_property("spatial_sample_count", 1)
        aa.set_editor_property("temporal_sample_count", n)
        aa.set_editor_property("render_warm_up_count", 48)
        aa.set_editor_property("engine_warm_up_count", 48)
        aa.set_editor_property("render_warm_up_frames", True)
        aa.set_editor_property("use_camera_cut_for_warm_up", False)
        EAL.save_loaded_asset(cfg)
        log("render preset saved", path)


main()

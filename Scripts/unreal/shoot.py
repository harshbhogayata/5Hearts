"""Take a still from each named camera in the prologue level. Run with Cloud/unreal-shoot.sh."""
import os

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT = os.path.join(ROOT, "Renders", "unreal")
W, H = (int(v) for v in os.environ.get("FH_RES", "1920x1080").split("x"))
CAMS = [c for c in os.environ.get("FH_CAMS", "Cam_A1,Cam_Ground,Cam_Gate").split(",") if c]
WARM = int(os.environ.get("FH_WARM", "240"))       # frames to let light, clouds and Lumen settle
os.makedirs(OUT, exist_ok=True)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(os.environ.get("FH_MAP", "/Game/Maps/Prologue_Plaza"))
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
DROP = [d for d in os.environ.get("FH_DROP", "").split(",") if d]     # for finding a fault: leave these out, unsaved
if DROP:
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(tuple(DROP))]
    unreal.log(f"FH: left out {len(gone)} actors matching {DROP}")
    eas.destroy_actors(gone)
if os.environ.get("FH_PLAIN"):                                      # same shapes, Unreal's own plain material
    plain = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for i in range(c.get_num_materials()):
                c.set_material(i, plain)
    unreal.log("FH: plain material on everything")
cams = {a.get_actor_label(): a for a in eas.get_all_level_actors() if isinstance(a, unreal.CineCameraActor)}
unreal.log(f"FH: {len(cams)} cameras, shooting {CAMS}")
state = {"i": -1, "f": 0, "task": None}


def tick(dt):
    st = state
    if st["task"] is None:
        if st["f"] == 0:
            st["i"] += 1
            if st["i"] >= len(CAMS):
                unreal.unregister_slate_post_tick_callback(handle)
                unreal.log("FH: shots done")
                unreal.SystemLibrary.quit_editor()
                return
            c = cams.get(CAMS[st["i"]])          # a map without our cameras is shot from the editor's own view
            if c is None:
                st["f"] = 1
                return
            unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(c.get_actor_location(), c.get_actor_rotation())
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).pilot_level_actor(c)
        st["f"] += 1
        if st["f"] >= WARM:
            c = cams.get(CAMS[st["i"]])
            path = os.path.join(OUT, CAMS[st["i"]] + ".png")
            if os.path.exists(path):
                os.remove(path)
            st["path"] = path
            st["task"] = unreal.AutomationLibrary.take_high_res_screenshot(W, H, path, camera=c, delay=0.5) if c else unreal.AutomationLibrary.take_high_res_screenshot(W, H, path, delay=0.5)
    elif st["task"].is_task_done():
        unreal.log(f"FH: shot {CAMS[st['i']]} saved {os.path.exists(st['path'])}")
        st["task"], st["f"] = None, 0


handle = unreal.register_slate_post_tick_callback(tick)

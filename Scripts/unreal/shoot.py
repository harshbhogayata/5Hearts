"""Take a still from each named camera in the prologue level. Run with Cloud/unreal-shoot.sh."""
import os
import sys

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT = os.path.join(ROOT, "Renders", "unreal")
W, H = (int(v) for v in os.environ.get("FH_RES", "1920x1080").split("x"))
sys.path.insert(0, os.path.join(ROOT, "Scripts"))
import machine_layout as ml  # noqa: E402
import prologue_shots as ps  # noqa: E402

STATE = {s["name"]: s["state"] for s in ps.shots()}
CAMS = [c for c in os.environ.get("FH_CAMS", ",".join(STATE)).split(",") if c]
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


def dress(look):
    """Set the plaza for a shot: doors shut and no machine, the machine risen, or the needle's strike. Never saved."""
    for a in eas.get_all_level_actors():
        n = a.get_actor_label()
        if n.startswith(("Machine_", "Strike_", "Rise_", "Stone_")):
            on = look != "sealed" and (n.startswith("Machine_") or look == "strike") and not n.startswith("Rise_")
            on = {"Machine_Shaft": True, "Stone_Plug": look != "strike"}.get(n, on)       # the old stone shows through the shut doors
            for c in a.get_components_by_class(unreal.SceneComponent):
                c.set_visibility(on)
            if n == "Machine_Needle" and look != "sealed":
                a.set_actor_location(unreal.Vector(0, 0, ps.NEEDLE[look] * 100), False, True)
        elif "SM_MO_Door_" in n:
            side = -1 if "Door_W" in n else 1
            a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            a.set_actor_location(unreal.Vector(*((0, 0, 0) if look == "sealed" else (side * ml.DOOR_SLIDE * 100, 0, ml.DOOR_DROP * 100))), False, True)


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
            dress(os.environ.get("FH_STATE") or STATE.get(CAMS[st["i"]], "sealed"))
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

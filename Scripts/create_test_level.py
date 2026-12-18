"""Create an empty test level with a sun, sky, sky light and fog.

Run it inside the Unreal editor (Tools > Execute Python Script), or ask an agent
connected through Unreal MCP to run it. Running it again opens the existing level
instead of making a second one.
"""
import unreal

LEVEL_PATH = "/Game/Maps/Test_Desert"

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
    level_editor.load_level(LEVEL_PATH)
    unreal.log(f"Opened existing level {LEVEL_PATH}")
else:
    level_editor.new_level(LEVEL_PATH)

    def spawn(actor_class, location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
        roll, pitch, yaw = rotation
        return actors.spawn_actor_from_class(
            actor_class,
            unreal.Vector(*location),
            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
        )

    # Low afternoon sun for long desert shadows
    spawn(unreal.DirectionalLight, (0.0, 0.0, 1000.0), (0.0, -25.0, 35.0))
    spawn(unreal.SkyAtmosphere)
    spawn(unreal.SkyLight)
    spawn(unreal.ExponentialHeightFog)

    level_editor.save_current_level()
    unreal.log(f"Created {LEVEL_PATH}")

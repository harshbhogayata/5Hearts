# Blender scripts

Five Hearts builds its assets in Blender from Python scripts, so every model can be rebuilt, reviewed as a text diff and changed by editing numbers. The scripts run without a graphics card, so they work in a cloud workspace as well as on a PC.

## Set up

Blender's Python module installs with pip. It needs the Python version it was built for (Blender 5.3 needs Python 3.13):

```
pip install bpy==5.3.1 --break-system-packages
```

Check it with `python3 -c "import bpy; print(bpy.app.version_string)"`.

## Run

```
python3 Scripts/blender/jaladhi_layout.py          # full quality: renders, a .blend and an .fbx
python3 Scripts/blender/jaladhi_layout.py --fast   # quick low-resolution previews
python3 Scripts/blender/jaladhi_layout.py --only hands   # one view
```

Output goes to `Renders/blender/`, which Git ignores: renders, `.blend` files and `.fbx` exports are rebuilt from the scripts, not stored.

## Conventions

- Units are metres. +Y is north, +X is east, and z = 0 is sea level on Jaladhi.
- `fh_common.py` holds the shared helpers: shapes, materials, cameras, sun and sky, rendering, saving and FBX export.
- FBX exports use Blender's metres with unit scale applied, so they arrive in Unreal at true size (Unreal works in centimetres).
- Rendering uses Cycles on the CPU. The Workbench engine also works for quick checks.

## Scripts

- `jaladhi_layout.py`: the Jaladhi scale model, pass 1. The three stone kings at true scale, the town on them, the drowned city, and a section north to the abyss and the Gate. It settles the waterline, poses, distances and depths before any real art. The numbers are written up in `Docs/build/jaladhi-layout.md`.

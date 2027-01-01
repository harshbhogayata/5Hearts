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

- `pipeline/clean_generated.py`: turns a generated or scanned model (GLB, OBJ, FBX, PLY or STL, e.g. from TRELLIS.2) into an Unreal-ready static mesh: true size, pivot on the ground, named by tracker id, with LODs, a turnaround sheet and a report. `pipeline/test_clean.py` tests it. The route from concept image to Unreal is in `Docs/build/asset-pipeline.md`.
- `jaladhi_layout.py`: the Jaladhi scale model, pass 1. The three stone kings at true scale, the town on them, the drowned city, and a section north to the abyss and the Gate. It settles the waterline, poses, distances and depths before any real art. The numbers are written up in `Docs/build/jaladhi-layout.md`.
- `kits/town_kit.py` (with `kits/town_parts.py` and `kits/town_mesh.py`): the town and market kit, 80 salvage-built pieces (stilts, decks, walls, roofs, ladders, rope and plank bridges, stalls, water steps, props, festival lanterns, the tithe table), plus Neela's house and a market corner built only from them. One FBX per piece. See `Docs/build/kit-town.md`.
- `kits/boats_kit.py` (with `kits/boats_*.py`): the boats, built from hull cross-sections, with every moving part pivoted on its hinge: the working cargo carrier (dry box lid, clamps, flood valve, release lever, test ring), Dhruv's winch boat, the skiff, Revati's boat, the black and white ships, the ferry raft (intact, broken, patched) and town boats. See `Docs/build/kit-boats.md`.
- `kits/underwater_kit.py` (with `kits/uw_*.py`): the underwater architecture kit for Jaladhi's three layers of drowned history (modern towers and streets, the old palace, the first kings' city and the Gate), four vignettes built from it, kit sheets, one FBX per piece and a .blend. Pieces, sizes and open questions are in `Docs/build/kit-underwater.md`.
- `scenes/`: the scene layouts for Chapters 1 and 2. One `loc_<name>.py` per location builds it at true scale from `jaladhi_constants.py`, places a see-through slot for every build-list asset staged there, marks where the characters stand and puts a camera on each key shot, then renders the shots with Workbench. `python3 Scripts/blender/scenes/build_all.py` runs them all (`--fast` for half size). See `Docs/build/scene-layouts.md`.
- `prologue/prologue.py` and `prologue/post_prologue.py`: the prologue animatic, the white city, the machine, the fire bird and every beat of the script, rendered and finished into a video with sound. See `Docs/build/prologue-animatic.md`.
- `jaladhi_water_shot.py` (with `jaladhi_big.py` and `jaladhi_city.py`): the bigger Jaladhi, 900 m kings with about 5,000 homes on them, in one frame half above and half under the sea. Run `above build`, `above render`, `under build`, `under render`, then `join`; add `--size 970x406 --samples 12` for a quick look. Its water, sky, hands, boat, people and drowned street are in `kits/` (`ocean.py`, `clouds.py`, `king_hands.py`, `hero_boat.py`, `jaladhi_folk.py`, `jaladhi_street.py`).
- `marudhara_dune_shot.py` (with `kits/platform_city.py`): Marudhara from partway up a 750 m dune, the queen's 2.6 km city on the plain below. Run `build`, `render`, then `finish`; for a quick look use `build --res 0.5`, `render --size 1164x487 --samples 10` and `finish --size 1164x487 --steps 90`. The finished frame was made at 2908x1217 and brought down.
- `jaladhi_lane.py` (with `kits/jaladhi_homes.py`) and `marudhara_lane.py` (with `kits/marudhara_homes.py`): one street of each world, close up, to prove the new homes. Run `build`, `render --size 1358x568 --samples 32`, then `finish --size 1358x568`; add `--poor` to all three of Marudhara's for the lane on the platform that is falling behind. Both kits draw with `kits/homes_make.py`: bent plate, planks, lapped shell, cloth and rope, each piece with its own grain and wear. The people come from `kits/dressed.py` (cloth is simulated, so the first build of each world spends a few minutes making them; delete `Renders/blender/world/<world>/folk.blend` to make them again). `render --people` and `finish --people` take the close view of Marudhara's people.
- `jaladhi_views.py kings|market` and `marudhara_views.py sand|street`: other cameras in the full cities. They open the scenes that `jaladhi_water_shot.py above build` and `marudhara_dune_shot.py build` save. The queen's city holds so many homes that on 15 GB of memory its views run in three goes: `--light`, `--places`, `--finish`.
- `jaladhi_harbour.py` (with `jaladhi_harbour_views.py` and `jaladhi_harbour_check.py`): the harbour of the three kings, for `Docs/build/jaladhi-harbour-plan.md`. One town on the bigger layout, built once and photographed six times, so every picture shows the same roof, dock, bridges and waterline. `build` (about 13 minutes, 5 GB of memory) adds to the December town what the plan asks for: Neela's house and her neighbours under the east elbow, the water steps and Revati's mooring, the plank bridge, the ledge and Mohan's slipway, inhabited breakwater hulls with open lanes between them, the raised hand's cuff, the northern towers, the old street the race swims, and the festival evening in a collection of its own. `view 01` to `view 06` render the pictures (`--size 1440x810 --samples 32`; add `--cam ex,ey,ez,lx,ly,lz,fov` to try another lens). `check` measures each picture's pass conditions and the two layouts side by side, and draws a north-up plan and a map of what each spot on the market wrist can see. `view 07` then `held` draw the Held Sea at 900 m and 2,100 m over a frame from the bottom of the steps (Q-004). `sheet` puts the six on one page. What it found is in `Docs/build/jaladhi-harbour-review.md`.
- `kits/jaladhi_elbow.py`: Neela's house (a hull section under a blue wing of patched tin, gill shutters, the blue pressure door, the shade that is also her rain catcher, low deck, net hatch, dock on drums), the breakfast table as a prop of its own, and the neighbours: net loft, boat painter's slip, shared kitchen in a broken hull, trader's loading deck, a dock on drums, galleries hung under the armour's lips with a hoist, a crowded home high on the arm, and plank walks between them. Each piece returns the named places the scene needs (where a bridge lands, where people sit, where a boat ties up).
- `kits/detail.py`: spends detail where the camera sees it. `make` gives every heavy model a few lighter copies, once; `fit` gives each placed object the lightest copy whose edges stay under about two pixels from the current camera, and drops what no object uses. The bigger Jaladhi holds 12.7 million points: without this it needs more than 8 GB to start a render, with it a picture uses 5 to 6 GB. The rule is one number (`EDGE_PX`), so it holds at any lens or size. Three guards: a copy the simplifier stalled on or tore apart is never used (dressed figures turn to shards below a few thousand faces); objects named `char_` are held finer than the town; and `faces=` loosens the rule evenly until a picture fits the machine (the harbour views pass 6 million, `--faces` to change it).
- `jaladhi_world.py` (with `jaladhi_town.py`): Jaladhi at the first, smaller size: the carved kings, about 760 houses, the harbour wrecks, boats, people, the drowned city and the sea, with six views. `--fast` for quick previews, `--only harbour` for one view, `--reuse` to render again without rebuilding. Building takes about 45 seconds; it needs no graphics card or display.
- `kits/king_kit.py`: the three stone kings (pose, scale armour, shoulder plates, collars, crowns, hair) and the middle king's two hands. Their bodies start from `kits/data/king_base.npz`, made by `kits/king_base.py` from MakeHuman's base body, which is CC0 (public domain, no credit or licence needed).
- `kits/jaladhi_look.py`: wet stone, clear sea, morning haze and sky, sun shafts, smoke, and ageing for the kits' plain materials. The colours and distances in it are the ones to copy into Unreal.

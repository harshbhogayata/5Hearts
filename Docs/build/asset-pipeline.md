# Asset pipeline: from concept image to Unreal

How a prop, boat or set piece gets from Astra's concept image to a placed asset in Unreal, at true size, named by its tracker id. The build list ([chapters-01-02-build-list.csv](chapters-01-02-build-list.csv)) says what to build. This page says how.

## The route

1. **Concept.** Astra makes the reference image, named after the tracker id: `BOAT-03_revati.png`.
2. **Pick a route** (next section): generate it, script it, take it from Megascans, or make it in MetaHuman.
3. **Make the model.** TRELLIS.2 on Brev ([Cloud/trellis/](../../Cloud/trellis/README.md)), a Blender script in `Scripts/blender/`, or Fab.
4. **Clean it.** Every generated or scanned model goes through `Scripts/blender/pipeline/clean_generated.py`. It fixes the mess generators leave, scales the model to its real size, puts the pivot on the ground and writes an FBX with LODs, a turnaround sheet and a report.
5. **Check it.** Look at the turnaround and read the report (checklist at the end).
6. **Import it** into `Content/` with the settings below. Build its material in Unreal.
7. **Place it** where its slot is. Blockout scripts mark each hero asset's place with a see-through box named `slot_<id>` (`fh_common.slot`), so the real asset drops into a space already sized for it.

## Which route suits which asset

The build list's "build route" column is the source of truth. Most props, boats and sets say `Blender -> Unreal`. This table splits that into the agreed routes. The ids are suggestions; the owner decides.

| Kind of asset | Route | Why | Examples from the build list |
| --- | --- | --- | --- |
| Natural surfaces: rock, sand, coral, weed, barnacles, bark | **Megascans** (free on Fab) | Real scanned detail, ready for Unreal | Marine growth (PROP-49), stone and coral on the kings, the sea floor |
| One-off hero props and boats with a concept image, with organic, worn or irregular shapes | **TRELLIS.2** on Brev, then the cleaner | A first real model from Astra's image in minutes | Half-conch (PROP-18), tin cup (PROP-48), crab (CRE-05, rigged later), lost diver's lamp (PROP-43), Varun's shelf things (PROP-13), the hero boats' hulls (BOAT-01, 02, 03, 06) |
| Hard-surface, exact-fit, moving or repeated pieces | **Scripted Blender** | Exact sizes, rebuilt from a script, reviewed as a text diff | Cargo carrier (BOAT-05), buoys and clamps (BOAT-17), buoyancy puzzle set (PROP-05), emergency hood (PROP-37), winch (PROP-38), spears (PROP-22), town and house kits (SET-06, PROP-15, PROP-50) |
| Giants and big sets | **Scripted blockout now, sculpt later**, Nanite | Scale is decided first; detail comes later | The kings (SET-02), the Gate (SET-23), the sea god's base (CRE-01) |
| People | **MetaHuman** on Brev | Faces and rigs for the cast | Every `MetaHuman (...)` row |
| Effects, water, light, UI | Not this pipeline | Niagara, Unreal Water, C++ and UMG | `Niagara`, `Unreal (lighting)`, `C++`, `UMG` rows |

How to choose between generating and scripting:

- **Generate** when there's a concept image and the shape is organic, worn or a one-off.
- **Script** when the thing must fit something exactly (a hand, a hatch, another prop), moves or opens, is measured by gameplay (heights, gaps, buoyancy), repeats as a kit, or is mostly straight lines and flat panels.
- **Mix** when it helps: generate a boat's hull for its look, script the deck parts people stand on. The cleaner can also tidy a scripted model.
- If a generated model needs more than about an hour of fixing, script it instead.

## Names

Names come from the tracker id, so an asset can always be traced back to its build-list row, its report and its slot.

| What | Name | Example |
| --- | --- | --- |
| Static mesh | `SM_<id>` | `SM_BOAT-03` |
| One piece of a kit | `SM_<id>_<part>` | `SM_PROP-50_crate` |
| LODs inside the FBX | `SM_<id>_LOD0` to `_LOD3`, in a LOD group named `SM_<id>` | `SM_BOAT-03_LOD2` |
| Material from the cleaner | `M_<id>`, or `M_<id>_1`, `_2` for several | `M_BOAT-03_1` |
| Material instance in Unreal | `MI_<id>` | `MI_BOAT-03` |
| Texture | `T_<id>_<role>` | `T_BOAT-03_BaseColor`, `_Normal`, `_MetallicRoughness` |
| Hand-made collision | `UCX_SM_<id>_00`, `_01` (Epic's rule: `UCX_` + render mesh name + number) | `UCX_SM_BOAT-05_00` |
| Placeholder in a blockout | `slot_<id>` | `slot_BOAT-05` |

- Don't rename the id part. Add a part name for kit pieces instead.
- `_MetallicRoughness` is glTF's packed map: green is roughness, blue is metallic.

## Real size, pivot and facing

- **Metres in Blender, true size in Unreal.** Blender works in metres; the FBX carries the units, so 1 m arrives as 100 cm. Import at scale 1.0 and never rescale in Unreal. If something looks wrong, fix the number given to the cleaner and run it again.
- **Sizes come from the scripts and the bible.** Check them against the true-scale layout ([jaladhi-layout.md](jaladhi-layout.md)) and the 1.8 m figure on the turnaround sheet. Give the cleaner one real measurement (`--length`, `--height` or `--width`); it scales evenly from that.
- **Pivot at the base centre:** the middle of the footprint, at the lowest point. Placed at a deck's height, the asset stands on the deck. Things that hang (lanterns) or swing (lids, doors, hatches) need the pivot at the hook or hinge: script those, or use `--pivot center` and fix it in Blender.
- **Face +X**, Unreal's forward: a boat's bow, a stall's front, a creature's face. The red arrow on the turnaround shows +X. The cleaner lines up the long side with X but can't tell front from back; if it's backwards, rerun with `--turn 180`.
- **Transforms applied, nothing mirrored.** The cleaner bakes rotation and scale into the mesh, so the asset arrives with no rotation and a scale of 1.

## Triangle budgets and LODs

LOD0 budgets by kind and real size. The cleaner picks one from the tracker id and size (`Scripts/blender/pipeline/pipeline_common.py`), and `--tris` overrides it. Generated models arrive with half a million to a million triangles, so the cleaner nearly always cuts them down. These are starting numbers: revise them after the first look test (FX-01, SET-32) shows what a busy harbour shot costs.

| Kind | Largest size | LOD0 triangles | Nanite | Examples |
| --- | --- | --- | --- | --- |
| Hand prop | up to 0.6 m | 8,000 | no | hook-knife, reed straw, tin cup, conch, bucket |
| Prop | up to 3 m | 20,000 | no | helmet on the bench, crates, lamp, catch bag |
| Large prop | over 3 m | 40,000 | yes | tithe table, altar and spool, crane |
| Small boat | up to 6 m | 40,000 | yes | Gopal's skiff, Kavi's rowboat, punt, raft |
| Working boat | up to 20 m | 80,000 | yes | Revati's boat, Dhruv's winch boat, fish boat |
| Ship or floating structure | over 20 m | 150,000 | yes | the black ship, the white ship, the spire platform |
| Small creature | up to 2 m | 30,000 | no (rigged) | Gopal's crab |
| Large creature base mesh | over 2 m | 80,000 | no (rigged) | the sea god's base, before sculpting |
| Costume or armour piece | any | 30,000 | no | Blender armour for MetaHumans |
| Set piece | up to 10 m / over 10 m | 60,000 / 300,000 | yes | stalls, slipway, house; drowned towers |
| Kit piece | any | half the above | as above | town building kit, dressing kit |

- **LODs:** four levels, each half the last: 100%, 50%, 25% and 12.5% of LOD0. They're in the FBX as one LOD group, plus separate `lods/SM_<id>_LOD<n>.fbx` files as a fallback.
- **Nanite:** turn it on for the "yes" rows. With Nanite on, Unreal ignores our LODs and builds its own fallback mesh. The LODs still matter for anything that can't use Nanite: glass and clear parts (the emergency hood's dome), some masked materials, and skinned meshes.
- **Textures:** 2048 for most props and boats; 4096 only for hero boats and props the camera gets close to. The cleaner warns above 4096 and for sizes that aren't powers of two.

## Content folder in Unreal

Folders follow the build list's categories, one folder per tracker id, with everything for that asset inside it.

```
Content/
  Worlds/
    Jaladhi/
      Boats/BOAT-03/        SM_BOAT-03, MI_BOAT-03, T_BOAT-03_*
      Props/PROP-18/
      Sets/SET-06/          a kit keeps all its pieces together: SM_SET-06_<part>
      Creatures/CRE-05/
    Marudhara/ ...          the same layout for each world
  Shared/                   assets used in more than one world (rope, lamps, crates)
  Materials/                master materials and shared functions; MI_ instances live with their asset
  Characters/               the cast, built on MetaHumans
  Maps/
  Cinematics/
  MetaHumans/               ignored by Git (see .gitignore)
```

- Fab and Megascans downloads stay in the folder the Fab plugin makes. Moving them breaks updates.
- Raw generated GLBs, renders and reports stay out of Git: they live under `Renders/` (ignored) or on the Brev disk with its backup. Keep the concept image, GLB, `manifest.json` and cleaner report together, so a model can be made again.

## Import settings

- Import LODs ("Import Mesh LODs" in older dialogs): **on**. Without it only LOD0 comes in.
- Uniform scale **1.0**, Convert Scene **on**, Force Front X Axis **off**, Combine Meshes **on**.
- Normals: **Import Normals** (the cleaner sets smooth shading and hard edges).
- Generate Lightmap UVs: **off** unless the asset will have baked lighting. Lumen doesn't need them.
- Collision: Auto Generate is fine for small props. For anything walked on or climbed (decks, the Palm, stalls), add simple collision in the Static Mesh Editor or make `UCX_` shapes in Blender.
- Nanite: per the budget table.
- Materials: make `MI_<id>` from a shared master and plug in the `T_<id>_*` textures. Don't keep the auto-made materials.

## Per-asset checklist

1. The build-list row has an id, a route, a real size and a concept image named `<id>_<name>.png`.
2. Make the model: generate a few seeds and pick one, run the Blender script, or download from Fab.
3. Clean it: `python3 Scripts/blender/pipeline/clean_generated.py raw.glb --id BOAT-03 --length 7.5`.
4. Turnaround: right size next to the 1.8 m figure, the front on the red arrow (+X), standing on the ground, no missing parts or floating crumbs.
5. LOD sheet: LOD3 still reads as the same object from a distance.
6. Report (`SM_<id>_report.json`): triangles within budget, textures found, UVs kept or made, warnings read. Open edges are fine for props seen from outside.
7. Import into `Content/Worlds/<world>/<category>/<id>/` with the settings above. In the Static Mesh Editor, check the LOD count and Nanite.
8. Material instance, collision, then place it at its `slot_<id>` and check it against a mannequin.
9. Mark the build list's status column, and keep the source files together outside Git.

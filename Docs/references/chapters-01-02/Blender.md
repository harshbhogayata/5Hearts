# Five Hearts • Jaladhi

Open Jaladhi-Assets.blend in the Blender folder. Use the scene selector for the spire, red buoy, platform, air pocket, clamp, section, plan and isolated wall. Market-Steps-2.5.blend contains the wall in the Chapter 2 market camera. The nine Review frames show these views. The spreadsheets and art references are separate from the Blender kit.

## Bringing an asset into the layout

Use File → Append → Jaladhi-Assets.blend → Collection. Select the collection by tracker ID. All four collections already use world coordinates. Their single parent objects carry the base pivots. Leave the linked hinge pivots at the pins. Hide any previous layout markers for the asset, especially the placeholder wall. The chapter camera defines scale. The concept sheets are lighting, character and staging studies for owner review.

- FX-26 uses the exact radius from the centre to the tower. The shoulder is 40 m thick. The rest is 90 m thick.
- BOAT-16 extends from −240 to +100 m on the Gate axis.
- BOAT-15 is moored on the east face of the exposed stump. Scrub frames 1, 103 and 168. The figures under the fold are clearance guides.
- BOAT-17 contains three red buoys and their cable runs and clamps. The grey disc is a range guide for the dead water. The clamp positions and buoy centres are in placements.json.

## Rebuild

Run these commands in order at the root of this folder or in the story checkout. Use a fresh background Blender process for each command. The included source scripts create new scenes and write under Renders/blender. Existing files with the same generated names there will be replaced.

```sh
blender -b --python-exit-code 1 -P Scripts/blender/scenes/loc_market_steps.py -- --norender
blender -b --python-exit-code 1 -P Scripts/blender/kits/jaladhi_spire.py
blender -b --python-exit-code 1 -P Scripts/blender/kits/check_jaladhi_spire.py -- --norender
```

Omit the last --norender to render nine preview frames. The checker verifies the roots and names, hinge movement, vertical bounds and projection into the 2.5 camera. It does not test visibility behind objects or simulate flood physics. Built and reopened in Blender 4.3.2. Blender 5.3 and Unreal integration are untested. Water, materials, rig and human scale marks are for layout.

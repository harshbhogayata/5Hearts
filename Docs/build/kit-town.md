# Town and market kit, pass 1

This kit is how Jaladhi's salvage town gets built: stilts, decks, walls, roofs, doors, ladders, bridges, market stalls, water steps, mooring gear, everyday props and the festival's paper fish lanterns. It covers build-list row SET-06 (the town building kit) and gives SET-10 (Neela's house), SET-11 (the breakfast deck and table), SET-13 (plank bridge), SET-14 (the market), SET-15 (the water steps) and SET-16 (the ledge and slipway) their parts. It also makes the props in PROP-08, PROP-16, PROP-25 to PROP-29, PROP-31, PROP-32 and PROP-50 that a level needs in bulk.

Every piece is built by a script in Blender, so it can be rebuilt and changed by editing numbers. Nothing is a crude block: planks have gaps and are spliced and replaced, sheets overlap and rust, ropes sag, joints are sleeved or lashed, and drowned-age panels (smooth, rounded, sealed with dark sealant) sit beside boards. The town is built from salvage by people who repair everything, so no two pieces match. Materials are simple placeholders grouped by surface type; final materials and lighting happen in Unreal.

Built: 80 pieces, about 127,000 triangles in all, plus two scenes built only from kit pieces: Neela's house on stilts with its breakfast deck, and a corner of the market.

## Rebuild

```
python3 Scripts/blender/kits/town_kit.py              # everything, about 40 seconds
python3 Scripts/blender/kits/town_kit.py --fast       # smaller renders, no FBX, no .blend
python3 Scripts/blender/kits/town_kit.py --only house # just the renders whose name has 'house'
python3 Scripts/blender/kits/town_kit.py --cycles     # also one Cycles image of the house (adds about 40 seconds)
python3 Scripts/blender/kits/town_kit.py --no-export  # skip the FBX files
```

The scripts:

- `Scripts/blender/kits/town_mesh.py` builds meshes from plain vertex and face lists: bevelled boxes, round rods, lathed shapes, rope tubes that follow a curve, thin double-sided sheets (tin, cloth, nets), rounded salvaged panels, rough stone. It is fast (the whole kit builds in about 2 seconds) and lets every plank carry its own colour.
- `Scripts/blender/kits/town_parts.py` holds one function per piece. Each takes its sizes as arguments, so a level can ask for any length of bridge or size of deck.
- `Scripts/blender/kits/town_kit.py` lists the 80 exported variants, lays them out on the kit sheets, builds the two scenes, renders, exports and writes the stats.

It imports `fh_common.py` and `jaladhi_constants.py` and changes neither. Neela's floor (3 m), her deck (1 m) and the market floor (3 m) come from `jaladhi_constants.py`; the drowned roofs 11 m down and the king's arm come from `Docs/build/jaladhi-layout.md` and `jaladhi_layout.py`.

Output goes to `Renders/blender/kits/town/` (git-ignored):

- `fbx/KIT_TOWN_*.fbx`: one FBX per piece (80 files, about 4 MB).
- `town_kit.blend`: every piece, the kit sheets and both scenes, with cameras.
- `town_kit_stats.json` and `town_kit_stats.md`: every piece's purpose, parameters, size and triangle count (the tables below come from it).
- `town_kit_vignettes.json`: where each piece sits in the two scenes, in Jaladhi world coordinates, so Unreal can rebuild them with a script.
- The renders (listed under Renders).

## Conventions

- **Names.** `KIT_TOWN_<Piece>_<Variant>`, for example `KIT_TOWN_WallPanel_SalvageA` or `KIT_TOWN_StiltFrame_TimberW7H13m7`. Sizes in names use `m` for the decimal point: `2m4` is 2.4 m. Each piece is one mesh in its own collection of the same name.
- **Units.** Metres; Z up; a piece's front faces -Y. FBX exports use the same settings as `fh_common.export_fbx` (unit scale applied, -Y forward, Z up), so pieces arrive in Unreal at true size.
- **Pivots.** Each piece's origin is at its base centre, so it stands on whatever it is placed on. Five kinds of piece differ, on purpose, because their base is not where you place them from:
  - floors, decks and bridges pivot on their **walking surface** (a bridge at its start end), so they snap straight to the floor heights in `jaladhi_constants.py`. A deck's structure goes 0.30 m below it: planks 0.03, joists 0.12, bearers 0.15. A stilt frame or post must therefore end 0.30 m below the floor height.
  - doors and shutters pivot on the **base of the hinge side**, so they swing by rotating.
  - roofs pivot on the **wall-top plane** at the house centre.
  - the mooring ring pivots on the **wall face** behind it.
  - hung pieces (lanterns, lantern strings, bunting, washing lines, the rope ladder) pivot at the **point they hang from**.
- **Materials.** Seven placeholder slots, one per surface type: `M_TOWN_Wood`, `M_TOWN_Rope`, `M_TOWN_Sailcloth`, `M_TOWN_SalvageMetal` (sheets, pipes, drums, brackets), `M_TOWN_SalvagePanel` (drowned-age composite panels, glass, floats, sealant), `M_TOWN_Stone` (carved stone, concrete footings, clay jars) and `M_TOWN_Paper` (lanterns). Unreal gets a handful of materials to replace with real ones.
- **Vertex colour.** Each part's own colour (paint, weathering, a replaced plank, a rusted sheet, the blue door) is stored as vertex colour (`Col`, sRGB). The renders use it directly. In Unreal it can tint the real materials, give painted parts their paint, or be ignored.
- **UVs.** Every mesh has box-mapped UVs at real scale: one UV unit is one metre. Tiling textures (Megascans wood, rope, metal, stone) land at true size without unwrapping. They are not unique UVs; anything that needs baked detail will need its own unwrap.
- **Triangles.** Bevels are one-segment chamfers (the cheapest bevel that still catches light). Small props are a few hundred triangles, wall panels about 1,000, stalls and roofs 3,000 to 7,000, the 85 m rope bridge about 15,000. Nanite will take the structural pieces easily.
- **FBX, one file per piece.** Each piece is exported alone, moved to the origin first. Why: Unreal imports each file as one static mesh named after the piece, a piece can be fixed and reimported without touching the others, and nothing ends up offset from its pivot (Unreal bakes an object's position into the mesh when it imports). One big file would need every piece moved to the origin anyway and is harder to reimport piece by piece.

### Importing into Unreal

Import the `fbx` folder as static meshes, with vertex colour set to Replace and Nanite on for the structural pieces (stilts, frames, decks, walls, roofs, bridges, steps). Make the seven `M_TOWN_*` materials once and the whole kit picks them up. Paper wants a light emissive for lit lanterns; sailcloth, nets and washing want two-sided materials (they are thin double-sided sheets already, so this is optional); the net sheets want a masked net texture. The two scenes can be rebuilt from `town_kit_vignettes.json` (piece name, location in metres, rotation in degrees, and a scale that is 1 except where a lantern string is stretched a few percent to meet its anchors).

## The pieces

Every piece appears on a kit sheet beside a 1.8 m figure on a 1 m checker floor.

### Stilts and frames (sheet 1)

The house stands on stilts that reach the drowned roofs about 11 m below the surface. The frames are bents: a row of stilts tied by walers, X-braced, with a cap beam and knee braces under the deck.

| Piece | What it is for | Parameters | Size x, y, z (m) | Tris |
| --- | --- | --- | --- | --- |
| `StiltPost_Timber14m` | One stilt: a salvaged pole on a broken-concrete footing, spliced in a rusted sleeve, lashed at the top. From the drowned roofs to a 3 m floor. | L=14, timber, r=0.12 | 0.58 x 0.58 x 14 | 292 |
| `StiltPost_Pipe12m` | One stilt from drowned-age pipe in mismatched painted and rusted lengths, flanged at the joints. | L=12, pipe, r=0.11 | 0.46 x 0.46 x 12 | 508 |
| `StiltFrame_TimberW7H13m7` | A braced bent of three stilts with walers, X-braces, a cap beam and knee braces. Carries Neela's 3 m floor from the drowned roofs. | W=7.2, H=13.7, 3 posts | 7.77 x 0.59 x 13.7 | 1,664 |
| `StiltFrame_CableW6H11m7` | The same bent cross-braced with salvaged cable and turnbuckles. Carries the 1 m breakfast deck. | W=6, H=11.7, 3 posts | 6.58 x 0.58 x 11.7 | 1,536 |
| `Post_Timber2m4` | A porch or awning post, one storey. | L=2.4 | 0.16 x 0.16 x 2.4 | 116 |
| `Post_Timber3m` | A lantern pole for the market and the rails. | L=3 | 0.15 x 0.15 x 3 | 116 |
| `CornerPost_2m4` | Covers the joint where two wall panels meet at a corner. | H=2.4 | 0.16 x 0.16 x 2.4 | 132 |
| `AnchorBracket_Bolted` | How the town fixes to the kings: a steel shoe bolted into the stone holding a lashed post stub. | 0.42 plate | 0.42 x 0.42 x 0.82 | 364 |

### Ladders (sheet 1)

The script asks for ladders bolted into carved stone and ladders on every house. Timber ladders stand vertical; lean them by rotating about X (or Y) around their base.

| Piece | What it is for | Parameters | Size x, y, z (m) | Tris |
| --- | --- | --- | --- | --- |
| `Ladder_Timber1m5` | Landing to deck: two poles, lashed rungs, one rung replaced with a pipe. | L=1.5 | 0.5 x 0.09 x 1.5 | 384 |
| `Ladder_Timber2m4` | Deck to porch, one storey. | L=2.4 | 0.5 x 0.09 x 2.4 | 656 |
| `Ladder_Timber3m6` | Walkway or porch up to a roof. | L=3.6 | 0.5 x 0.09 x 3.6 | 928 |
| `Ladder_Bolted6m` | Steel ladder bolted into the kings' stone, with stand-offs (the wall is at y = +0.2) and grab hoops over the top. | L=6 | 0.49 x 0.24 x 6.96 | 1,048 |
| `Ladder_Rope4m` | Rope ladder off a hull or a bridge; hangs from its two hooks. | L=4 | 0.52 x 0.17 x 4.13 | 548 |

### Floors and rails (sheet 2)

| Piece | What it is for | Parameters | Size x, y, z (m) | Tris |
| --- | --- | --- | --- | --- |
| `Deck_Floor7x5` | Neela's house floor: the room, the front porch and an east walkway in one deck. | W=7.4, D=5.1 | 7.6 x 5.16 x 0.31 | 2,092 |
| `Deck_Hatch6x3` | The breakfast deck, with the net hatch Kiran cut and the dark net box under it where Varun hides in Chapter 2. | W=6, D=3, hatch 0.8 x 0.7, box 0.68 deep | 6.2 x 3.06 x 0.78 | 1,884 |
| `Deck_4x4` | A floor for a small house. | W=4, D=4 | 4.2 x 4.06 x 0.31 | 1,652 |
| `Deck_2x2` | A porch, a landing or a platform on a stone shoulder. | W=2, D=2 | 2.2 x 2.06 x 0.31 | 864 |
| `Deck_Landing2x1` | A boat landing just above the water. | W=2, D=1.4 | 2.2 x 1.46 x 0.31 | 732 |
| `SeaStep_3m` | A step hung off a deck edge 0.55 m down: sit with your feet in the sea, or step into a boat. | W=3, drop 0.55 | 3.03 x 0.42 x 0.75 | 484 |
| `Railing_Rope2m` | Deck rail with sagging rope. | L=2, h=0.95 | 2.02 x 0.1 x 1.15 | 620 |
| `Railing_Plank2m` | Deck rail with a plank top (lanterns tie on here on festival day). | L=2, h=0.95 | 2.06 x 0.11 x 1.19 | 220 |

The `deck()` function makes any size, with or without a hatch; bearers run along X at 0.25 m in from the front and back edges (and down the middle past 3.6 m), and that is where frames or posts go.

### Walls, doors and shutters (sheet 3)

Wall panels are 2.0 m wide, 2.4 m tall and 0.1 m thick, outside to -Y, studs showing inside (they read from the house interior too). Put corner posts where two panels meet.

| Piece | What it is for | Tris |
| --- | --- | --- |
| `WallPanel_PlankVertA`, `PlankVertB` | Vertical boards with gaps and battens; two so neighbours don't match. | 860, 1,036 |
| `WallPanel_PlankHorizA` | Lapped horizontal boards, some whitewashed, some spliced. | 1,080 |
| `WallPanel_SheetA`, `SheetB` | Two corrugated sheets and a patch on a timber frame. | 688 each |
| `WallPanel_SalvageA` | Rounded drowned-age panels riveted on, dark sealant in the seams, a board nailed over a crack. | 888 |
| `WallPanel_PortholeA` | A big salvaged panel with a round drowned-age window (0.57 m), boards below. | 1,344 |
| `WallPanel_WindowA` | Boards with an open window (0.84 x 0.73) and a top-hinged shutter propped on a stick: shade and air by day, shut for storms. | 1,752 |
| `WallPanel_DoorA` | Boards with a door opening (0.92 x 2.02) and casing; hang a door in it. | 960 |
| `Door_PlankBlue` | Neela's blue door: ledged and braced, paint worn at the edges, a rusted kick plate. 0.86 x 1.96. | 608 |
| `Door_PlankBare` | A bare plank door for anyone else. | 596 |
| `Door_Hatch` | A drowned-age hatch reused as a door, with a porthole and a lever. 0.8 x 1.9. | 568 |
| `Shutter_Plank`, `Shutter_Sheet` | Shutter leaves, 0.45 x 0.75. | 192, 304 |

`wall_panel()` takes any width and height for the odd gap.

### Roofs (sheet 4)

| Piece | What it is for | Parameters | Size x, y, z (m) | Tris |
| --- | --- | --- | --- | --- |
| `Roof_ShedNeela` | Neela's tin roof: a 6-degree slope so Varun can lie on it with his bucket; covers the porch; stones and ropes hold the sheets. Plates under it stand on stubs, leaving an open air gap under the eaves (a tin house at noon needs it). | 7.2 x 5.9, supports at the porch, front and back walls | 7.24 x 5.96 x 0.94 | 5,920 |
| `Roof_Gable5x5` | A gable tin roof for a 4 m house. | pitch 22 | 5.07 x 5.06 x 1.22 | 6,228 |
| `Roof_Vault5x5` | Patched sailcloth over bent pipe hoops, roped down over each hoop, cloth ends closing the gables. | rise 1.1 | 5 x 4.19 x 1.68 | 3,512 |

Sheets overlap by one corrugation sideways and 0.15 m down the slope, each slightly turned, a few rusted or patched.

### Bridges (sheets 5 and 6)

| Piece | What it is for | Parameters | Size x, y, z (m) | Tris |
| --- | --- | --- | --- | --- |
| `RopeBridge_8m` | House to house: planks on two foot ropes, hand ropes, hangers every 0.9 m, posts and backstays at each end. | span 8, sag 0.35 | 10.52 x 1.25 x 1.75 | 2,576 |
| `RopeBridge_Washing8m` | The same, hung with washing (the bridge Bhairav crosses to Neela's in Chapter 2). | span 8, sag 0.35 | 10.52 x 1.25 x 1.75 | 2,812 |
| `RopeBridge_16m` | Across a channel. | span 16, sag 0.7 | 18.52 x 1.25 x 1.97 | 4,812 |
| `RopeBridge_30m` | Shoulder to shoulder on one king. | span 30, sag 1.3 | 32.52 x 1.38 x 2.57 | 8,636 |
| `RopeBridge_85m` | King to king, across the 85 m of water between neighbouring shoulders. | span 85, sag 3.5 | 87.52 x 1.51 x 4.77 | 14,896 |
| `PlankBridge_8m` | A short plank bridge on two pile bents, deck 1 m above the water. | L=8, piles 4 m deeper | 8.58 x 2.43 x 6.01 | 5,900 |
| `PlankBridge_Bay3m` | One 3 m bay of the Palm-to-market bridge (SET-13), deck 1.6 m above the water, piles down to the drowned street 14 m below. Repeat it 25 times for the bridge's 75 m. | L=3 | 3.4 x 2.43 x 16.61 | 2,252 |

`rope_bridge(span, sag, w, dz)` makes any span, with the far end higher or lower by `dz`; one plank in thirteen is a scrap of metal sheet. `plank_bridge(L, ...)` makes any length.

### Market (sheet 7)

Stalls face -Y and have their goods built in. The awnings reach out over the customers and are guyed to stones.

| Piece | What it is for | Size x, y, z (m) | Tris |
| --- | --- | --- | --- |
| `Stall_AwningA` | Counter under a striped awning with a scalloped edge, jars on shelves behind, crates under: fry stall, sweet tea, fish. | 2.89 x 3.21 x 2.64 | 4,592 |
| `Stall_LeanToB` | Lean-to with a plank back wall, corrugated roof and shelves of lamp-oil jars and cans, drums beside it. | 2.81 x 2.03 x 2.76 | 7,156 |
| `Stall_CanopyC` | A patched canopy on four leaning poles over a low table of rice sacks, with a chalk slate for prices. | 4.68 x 4.22 x 2.65 | 3,684 |
| `Stall_SalvageD` | The salvage buyer (PROP-26): heavy table, balance scale, ledgers, lidded crates waiting to go up to the station, a strongbox and a stool. | 2.78 x 3.25 x 2.6 | 3,944 |
| `Awning_Ridge` | Free-standing ridge awning, open all round: the divers' table under the middle finger. | 4.33 x 3.99 x 2.74 | 800 |
| `WaterSteps_Wide3m6` | The market's water steps (SET-15), cut into the stone from the bowl floor down under the sea: 18 steps of 0.2 x 0.34, a 1.2 m landing at the top, carved cheek walls, a wet and weedy band at the waterline, mooring rings on the cheek ends. Place at z = -0.6 so the top is at the 3 m market floor. | 5.08 x 7.48 x 4.06 | 2,100 |
| `WaterSteps_Narrow2m` | Narrow steps (1.6 m wide, 2 m rise) for a shoulder or the Palm's edge. | 2.48 x 4.76 x 2.48 | 1,748 |
| `TitheTable_Long6m` | The king's long tithe table on the Palm (PROP-16): heavy planks, three trestles, a steel strip on the front edge where coils are slapped down all day. | 6 x 0.92 x 0.82 | 848 |
| `Scale_Balance` | Balance scale for the tithe table and the buyer. | 0.7 x 0.2 x 0.52 | 344 |
| `Ledger_Stack` | Tithe ledgers. | 0.35 x 0.26 x 0.12 | 168 |

### Props and mooring (sheet 8)

| Piece | What it is for | Size x, y, z (m) | Tris |
| --- | --- | --- | --- |
| `Crate_Slat` | Open slatted crate. | 0.62 x 0.42 x 0.35 | 752 |
| `Crate_Lidded` | Lidded crate with rope handles and a painted band where a mark decal goes (Gopal's crates, the share crate, "Spire works"). | 0.93 x 0.51 x 0.5 | 788 |
| `Barrel_Wood` | Staved barrel with iron hoops. | 0.57 x 0.57 x 0.85 | 416 |
| `Barrel_Drum` | Drowned-age steel drum, paint going to rust. | 0.6 x 0.59 x 0.89 | 496 |
| `Sack_Jute` | Tied rice or salt sack. | 0.44 x 0.32 x 0.56 | 156 |
| `Bucket_Tin` | Tin bucket with a wire handle: Varun's breath-contest bucket (PROP-08). | 0.32 x 0.32 x 0.46 | 288 |
| `Table_Breakfast` | Neela's battered low table (SET-11): four mismatched planks, one leg a salvaged pipe, a strap repair. Its own piece because the Crown ending carries it up to the Chancellery. | 0.93 x 0.63 x 0.4 | 372 |
| `Stool_Round`, `Bench_Plank` | Seating. | 0.33 x 0.35 x 0.45; 1.4 x 0.3 x 0.45 | 132, 160 |
| `RopeCoil_Flat` | Coiled rope with its tail. | 0.62 x 0.6 x 0.08 | 1,340 |
| `NetRack_AFrame` | A net hung to dry over a pole on two A-frames, floats on the hems. | 3.1 x 1.16 x 1.97 | 1,464 |
| `NetPile_Heap` | Heaped nets waiting to be mended, tails trailing, floats caught in them (Revati's boat, the divers' table). | 2.11 x 1.45 x 0.38 | 1,056 |
| `WashingLine_6m` | A line of washing between two anchors. | 6 x 0.02 x 1.14 | 528 |
| `Bollard_Stone`, `Bollard_StoneRoped` | Carved stone bollard on a rough plinth; the roped one has turns of mooring line and a tail running off toward the water. | 0.57 x 0.59 x 0.8 | 242, 692 |
| `Bitt_Steel` | Salvaged steel double bitt. | 0.82 x 0.3 x 0.48 | 372 |
| `MooringRing_Iron` | Iron ring on a staple in a stone block, for walls and step cheeks. | 0.3 x 0.18 x 0.4 | 202 |
| `MooringPost_Timber` | Timber mooring post for landings. | 0.24 x 0.29 x 1.19 | 292 |

### Festival (sheets 9 and 10)

The paper fish lanterns are folded, so the body is six-sided and faceted, with a forked tail, fins and eyes. The festival uses them two ways: strung on rails and shoulders, and lit and released to rise (Chapter 2, "Light and release your lantern"). So each lantern has a small burner hung in its open belly and works both ways.

| Piece | What it is for | Size x, y, z (m) | Tris |
| --- | --- | --- | --- |
| `FishLantern_Orange` | One lantern, 0.5 m long, hung from a 0.25 m string. | 0.49 x 0.26 x 0.48 | 188 |
| `FishLantern_Red` | A smaller red one, 0.4 m. | 0.39 x 0.21 x 0.43 | 188 |
| `FishLantern_Big` | The lantern bigger than the kid carrying it, 1.3 m, on its carry pole. | 1.82 x 0.66 x 0.81 | 214 |
| `LanternString_8m` | Nine lanterns on a sagging line: shoulders, rails, the market. | 8 x 0.25 x 1 | 1,948 |
| `LanternString_4m` | Four lanterns across a lane or along a porch eave. | 4 x 0.22 x 0.75 | 1,008 |
| `Bunting_Fish10m` | Bunting of small flat folded-paper fish, for between the kings' shoulders on festival day. | 10 x 0.01 x 0.7 | 496 |
| `LanternStack_Basket` | Lanterns folded flat and stacked in a basket for tomorrow ("lanterns stacked everywhere"). | 0.95 x 1.07 x 0.37 | 2,352 |

## The two scenes

Both are built only from kit pieces (linked copies of the same meshes), plus plain context shapes named `CTX_` (the king's stone, the drowned roofs, the sea) and 1.8 m figures. Neither context nor figures are exported.

### Neela's house (SET-10, SET-11)

At `NEELA_HOUSE` (240, -8), below the first king's elbow, which comes from the arm in `jaladhi_layout.py`. The house is tucked into the crook of the arm, 2 to 3 m from the stone.

- **The house:** a 6 x 4 m room, its floor at 3 m (`NEELA_FLOOR_Z`), walls 2.4 m, tin roof with a 6-degree slope rising to the back. Ten wall panels, all different: a window, the door panel with the blue door ajar and a plank panel at the front; sheet, porthole and lapped boards at the back; sheet and boards on the west; salvaged panels and a window on the east.
- **The floor** runs 0.9 m past the front wall as a porch under the roof, and 1.2 m past the east wall as a walkway. Two timber frames carry it from the drowned roofs at -11 m.
- **The breakfast deck:** 6 x 3 m in front of the porch, a hand's height (0.4 m) above the water (`NEELA_DECK_Z`), on two cable-braced frames, so you can sit on its edge with your feet in the sea. It has the net hatch near the house, the battered table, a crate, a coil of rope and a rail on the west edge. The sea step piece stays in the kit for decks that stand higher.
- **The landing:** 2 x 1.4 m at 0.35 m, east of the deck, on four pipe stilts, with a mooring post. This is where the skiff ties up and where the swell tears things away in Chapter 2.
- **Ladders:** landing to deck (1.5 m), deck to porch (2.4 m, leaning on the porch edge), walkway to roof (3.6 m, leaning on the east eave and standing 0.6 m above it). Varun's bucket sits on the roof.
- **The next house east:** a 4 x 4 m house on four timber stilts with a sailcloth vault roof and a hatch door, its own porch, and a rope bridge hung with washing from Neela's walkway to that porch (the bridge Bhairav crosses in Chapter 2). Fish lanterns are going up for tomorrow: four along Neela's porch eave, tied to the roof's front edge, and nine along the bridge's hand rope.

### A corner of the market (SET-14, SET-15)

Near the market wrist, at world (40, -86), floor at `MARKET_FLOOR_Z` (3 m). It is a corner, not placed exactly against the layout's hand.

- The wide water steps cut into the edge of the hand, down to the sea, with bollards each side and bunting on two poles over the top: the way in from the boats.
- A walkway runs from the top of the steps into the market, about 4 m wide, lined both sides with stalls (all four kinds, with a second row behind), lantern strings along it and across it on 3 m poles, and two baskets of folded lanterns by the top of the steps, where the children fold them.
- The divers' ridge awning stands beside the steps with benches, a crate and a heap of nets; a net rack dries on the other side.
- One of the king's fingers curls up at the east edge as context.

## Renders

In `Renders/blender/kits/town/`, Workbench at 960 x 540:

- `town_kit_sheet_01_stilts.png` to `town_kit_sheet_10_festival_strings.png`: every piece, named, beside a 1.8 m figure on a 1 m checker.
- `town_vig_house_01_from_skiff.png`, `_02_high.png`, `_03_stilts_no_water.png` (the frames down to the drowned roofs), `_04_on_the_deck.png`.
- `town_vig_market_01_from_water.png`, `_02_high.png`, `_03_eye_level.png`.
- `town_vig_house_cycles.png`: the house in golden morning light, Cycles at 16 samples, with a see-through sea so the stilts read.
- `town_kit_contact.png`: all of the above on one sheet.

## What I checked

- Every piece is on a kit sheet; the script stops if a piece is missing from the sheets.
- Re-imported FBX files come back at true size with the pivot at the origin, the material slots, the vertex colours and the UVs.
- Face normals point outward on every kind of shape the kit uses (boxes, rods, lathed shapes, rope tubes, rounded and holed panels, rough stone), checked by script.
- In the scenes nothing floats: stilts reach the drowned roofs, frames meet the deck bearers, roof plates sit on posts or stubs, ladders stand on a floor and rest on an edge, bridges land on decks, lantern strings end on posts or the roof edge, rails sit clear of ladders. (Two things I caught and fixed this way: a porch rail that ran across the porch, and a lantern string that ended in mid-air.)
- Heights match `jaladhi_constants.py`; the market steps run from the 3 m floor to 0.4 m under the sea.

## Known limits

- Materials are placeholders; textures, wetness and salt crust come in Unreal. UVs are box-mapped, good for tiling textures, not for baked detail.
- Rope is a solid tube and nets are solid sheets; close up, nets need a masked material.
- No collision meshes yet: Unreal's auto-convex collision will do for props; decks and bridges want simple box collision.
- The house interior (PROP-15: hammock, stove, shelf, mat) is not in this kit, nor are the poster wall, the tide board, the band platform, Mohan's slipway and the hulls; those are next.

## Open questions for the owner

1. **The breakfast deck's height.** Settled: `NEELA_DECK_Z` is now 0.4 m, so their feet reach the sea as the script says. The vignette drops the sea step and the landing ladder automatically when the deck is that low.
2. **Tides.** The tide board says "TURN: SUNDOWN" and Dhruv talks of "the turn", so the sea rises and falls. By how much? It decides how high landings, decks and the wet band on the steps should be.
3. **The house's size.** The layout blockout is 8 x 6 m; I made a 6 x 4 m room with a porch and a side walkway (7.4 x 5.1 m floor). Small, poor and loved; is that the right size?
4. **The ladders.** The script names a ladder from the landing to a low deck and another to the roof. I added a third, deck to porch, because the door is 2 m above the deck. Is that right, or should the door open onto the deck?
5. **King-to-king crossings.** The gaps between the kings' shoulders are about 85 m. A simple rope bridge at that span sags 3.5 m and would sway hard. Keep it, or make the long crossings cable footbridges hung from salvaged towers on each shoulder?
6. **The fish lanterns.** I made a faceted folded-paper fish, 0.5 m long, that can hang or be lit and released. Is that the design, and how big? Is there a "right way" to fold one we should match (Neela folds one "in four moves")?
7. **Market colours.** Striped awnings read as a market anywhere; do we want a Jaladhi palette for cloth (faded sea colours, dyes from salvage) so the market feels like nowhere else?
8. **Drowned-age panels.** I gave salvaged composite panels smooth rounded shapes, pale sea colours and dark sealant seams, after the character-look rule ("smooth water-shaped surfaces, sealant scars"). Should the town show more of them, or keep them rare and precious?

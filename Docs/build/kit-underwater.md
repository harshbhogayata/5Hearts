# Underwater architecture kit (Jaladhi)

The kit for Jaladhi's three layers of drowned history: the modern glass-and-steel city near the surface, the old palace below it, and the first kings' city and the Gate at the bottom. Every piece comes from a Python script, so it can be rebuilt, reviewed as a text diff and changed by editing numbers.

What the kit gives Unreal:

- clean, correctly sized, modular architecture
- every piece with its pivot at its base, a clear name, and one simple material slot per surface type

Unreal adds the real materials, Megascans coral, rock, silt and weed, water and light. The carved figures (sea kings, faces, fins, the creature on the lintel) are blockouts for sculpting later (PROP-51).

Built for SET-18 to SET-28 and PROP-40 and PROP-41 in `chapters-01-02-build-list.csv`, using the dive scenes in Chapters 1 and 2 and the depths in `jaladhi-layout.md`.

## How to rebuild

```
python3 Scripts/blender/kits/underwater_kit.py            # everything: renders, stats, FBX per piece, .blend (about 90 s)
python3 Scripts/blender/kits/underwater_kit.py --fast     # small renders only
python3 Scripts/blender/kits/underwater_kit.py --only gate   # only renders whose name contains "gate"
python3 Scripts/blender/kits/underwater_kit.py --no-render   # build, export and save only
```

Output goes to `Renders/blender/kits/underwater/`, which Git ignores:

- 10 kit sheets (`kit_*.png`)
- 9 vignette views (`vig_*.png`)
- `contact_sheet.png`
- `kit_stats.csv`, with the size and triangle count of every piece
- `fbx/`, one FBX per piece
- `underwater_kit.blend`

The scripts:

| File | What it holds |
| --- | --- |
| `Scripts/blender/kits/underwater_kit.py` | Entry point: builds, lays out the sheets, renders, exports, saves |
| `uw_geom.py` | Mesh builder and shapes: broken slab edges, rebar, I-beams, chamfered blocks, smooth arches, ribbed shells, ribbons and parapets of carved waves, materials |
| `uw_modern.py` | Family 1: the drowned modern city |
| `uw_palace.py` | Family 2: the old palace |
| `uw_ancient.py` | Family 3: the first kings' city and the Gate |
| `uw_vignettes.py` | The four vignettes, assembled from kit pieces |

## Conventions

- **Names:** `KIT_UW_<family>_<piece>_<variant>`, for example `KIT_UW_Modern_Tower_B_Broken`. Each piece is one mesh in its family's collection: `KIT_UW_Modern`, `KIT_UW_Palace` or `KIT_UW_Ancient`.
- **Units and axes:** metres; +Y north, +X east, Z up. `export_fbx` turns metres into true size in Unreal.
- **Pivots:** every piece's pivot is at the centre of its base, except where the table below says otherwise:

| Pieces | Where the pivot is |
| --- | --- |
| Wall-type pieces (`Arch_*`, `WallPanel_*`, `Portal_A`, `Shopfront_*`, `Hall_DoorWall_A`) | Bottom of the front face. The front faces south (-Y), and the wall runs back to +Y, so they snap edge to edge. |
| `Balcony_A` | Its back face is at y = 0, so it sits on a wall. |
| `Steps_*` | The foot of the first step. They rise to the north. |
| `Gate_A` | Centre of the front of its base. It faces south. |
| `Hall_*` | Centre of the front edge of the floor. |
| `Road_*` | The underside of the deck beams. The carriageway is 1.0 m above it, and slabs hanging into the avenue reach below it. |
| `Ceiling_A_Suspended` | Its lowest hanging part. The T-grid is about 1.7 m above that. |

- **Materials:** one slot per surface type, so Unreal can swap in real materials by name.
  - `M_UW_Concrete`, `M_UW_Asphalt`, `M_UW_Glass`, `M_UW_Steel` and `M_UW_Paint` for the modern city
  - `M_UW_PalaceStone`, `M_UW_MosaicBlue` and `M_UW_MosaicGold` for the palace
  - `M_UW_AncientStone`, `M_UW_Bronze` and `M_UW_Copper` for the first kings' city
- **Glass:** glass panes are single-sided, so give the glass material two-sided translucency in Unreal.
- **UVs:** box-projected at real scale, one tile every 2 m, so tiling Megascans surfaces keep their size. Let Unreal generate lightmap UVs.
- **Triangle counts:** about 342,000 in all. The modern family has 185,000, the palace 72,000 and the ancient family 85,000. The towers, the Gate, the halls and the palace domes should use Nanite. Everything else is small enough for ordinary static meshes.

## Family 1: the modern drowned city

These are the glass-and-steel towers ("broken teeth") and the drowned streets around the kings. They follow a real office grid:

- 7.5 m structural bays
- 3.75 m from floor to floor
- a 5 m lobby
- 0.3 m slabs
- a 1.5 m curtain-wall module, so five panes to a bay

The towers are built the way real ones are, floor by floor: slabs, columns, steel beams, a concrete stair core on every floor, and a curtain wall. That's why a broken one breaks like a building, not like a box.

**`office_tower()`** has these parameters:

| Parameter | What it does |
| --- | --- |
| `bays` | The footprint, in bays |
| `floors` | Floors above the lobby |
| `pane_broken` | The share of panes gone or left as shards |
| `fracture` | A tilted, ragged plane. Everything above it has snapped off, leaving torn slab edges with rebar, snapped columns with their rebar cages, bent mullions and hanging I-beams. |
| `holes` | Collapsed parts of a floor, in half-bay cells, with broken edges |
| `roof_holes` | Collapsed parts of the roof, in half-bay cells |
| `lean` | A lean baked into the mesh, pivoting on the base edge |
| `force_broken` | Particular windows that must be broken |
| `core` | Where the stair core goes |
| `atrium` | A void running through several floors |

| Piece | What it's for | Size (m) | Triangles |
| --- | --- | --- | --- |
| Tower_StoneHand | The tower at the stone hand: a lobby and 13 floors. The top floor is Neela's office. Its roof has fallen in over the north-west, its top floor has a collapsed section, and two windows on its south face are broken for the rope line. | 23 x 31 x 58 | 21,900 |
| Tower_A_Whole | A whole tower: 21 floors, with its roof, plant room and parapet | 31 x 31 x 88 | 36,500 |
| Tower_B_Broken | Snapped off at an angle, like a broken tooth | 34 x 34 x 96 | 48,500 |
| Tower_C_Leaning | Broken, and leaning 7 degrees east (the lean is in the mesh) | 33 x 33 x 89 | 37,100 |
| Tower_D_Stump | A stump a few floors high. It's for the abyss rim (SET-28), and the spire platform moors to one (SET-27). | 26 x 26 x 29 | 15,200 |
| Block_Low | A low block with its top broken, for the street sides | 18 x 33 x 15 | 7,900 |
| FloorSlab_A_Whole | One bay of floor, with its beam | 7.5 x 7.5 x 0.8 | 56 |
| FloorSlab_B_BrokenEdge | A floor bay torn along one side, with rebar out | 8 x 7.5 x 0.8 | 200 |
| FloorSlab_C_BrokenCorner | A floor bay with its corner gone | 8 x 8.3 x 0.8 | 344 |
| FloorSlab_D_Collapsed | A floor bay dropped 32 degrees, hanging by its rebar from its west edge | 6.9 x 7.5 x 4.4 | 412 |
| Column_A | A 0.7 m concrete column, one storey | 1.1 x 1.1 x 3.5 | 24 |
| Column_B_Snapped | Snapped, with its rebar cage showing and the top half lying beside it | 2.3 x 1.5 x 3.4 | 200 |
| ColumnGrid_A | A frame two bays square, one storey: nine columns and steel beams | 15.7 x 15.7 x 3.5 | 636 |
| ColumnGrid_B_Broken | Two columns snapped and beams hanging or down | 16.2 x 16.2 x 3.9 | 720 |
| StairCore_A | The stair core, one storey: a door, landings, two flights. Cores stack. | 7.5 x 3.75 x 4 | 516 |
| StairCore_B_Broken | Walls broken and the upper flight fallen | 7.5 x 3.75 x 4 | 684 |
| Road_A | 15 m of the drowned street: an 8 m carriageway, kerbs, 2 m pavements, on a deck with beams | 12 x 15 x 1.2 | 2,100 |
| Road_B_BrokenHole | The broken roadway, opening to the avenue below, with a slab hanging into the hole | 12 x 15 x 3.2 | 3,400 |
| Road_C_BrokenEnd | The deck collapsed at one end, with a slab hanging into the avenue | 12.4 x 12 x 3.6 | 3,200 |
| Kerb_A | A loose kerb stone, 1 m | 1 x 0.2 x 0.2 | 44 |
| Kerb_B_Broken | A broken kerb stone | 0.9 x 0.4 x 0.3 | 88 |
| LampPost_A | An 8 m street lamp | 0.4 x 2.3 x 8.4 | 114 |
| LampPost_B_Bent | A street lamp folded over at 2.5 m | 0.4 x 6.6 x 7.1 | 114 |
| Shopfront_A | A 7 m shop bay on the avenue: shutter, sign, glass, door | 7.5 x 2.8 x 7 | 176 |
| Shopfront_B_Broken | The shutter torn, the sign hanging, the glass gone | 7.5 x 4.3 x 7 | 362 |
| DeckColumn_A | Holds the street deck over the avenue | 2.2 x 2.2 x 7 | 224 |
| Bus_A | A 12 m bus shell | 12 x 2.6 x 3.1 | 564 |
| Bus_B_OnSide | The bus on its side, as in the avenue (Chapter 2) | 12 x 3.1 x 2.6 | 564 |
| Car_A | A stripped car shell | 4.4 x 1.8 x 1.5 | 280 |
| Desk_A | An office desk | 1.6 x 0.8 x 0.7 | 60 |
| Desk_B_Overturned | A desk on its back, drawers spilled | 2.3 x 1.6 x 0.8 | 84 |
| DeskBank_A | Six desks back to back: the rusted desks in rows | 4.9 x 1.6 x 1.2 | 372 |
| Chair_A | An office chair. Flip it upside down at the ceiling for the chair stuck there. | 0.6 x 0.7 x 1 | 224 |
| Partition_Glass_A | A full-height glass partition. The coil-winding etchings are a decal on the glass. | 3.1 x 0.1 x 2.9 | 64 |
| Partition_Glass_B_Broken | A glass partition with one pane shattered and shards on the floor | 3.1 x 1 x 2.9 | 74 |
| FilingCabinet_A | A four-drawer cabinet | 0.5 x 0.7 x 1.3 | 156 |
| FilingCabinet_B_Open | A cabinet with its drawers out, tipped | 0.5 x 1 x 1.4 | 228 |
| Ceiling_A_Suspended | One bay of failing ceiling: tiles gone or hanging, a light down on its wires | 7.2 x 7.2 x 1.7 | 1,400 |
| Ceiling_B_FallenSlab | A fallen ceiling slab, propped on debris. It's the slab Neela lifts off the coil (PROP-05). | 4.3 x 3.8 x 0.9 | 344 |
| NoticeBoard_A | By the stairwell. ALL STAFF TO UPPER FLOORS is a decal. | 1.3 x 0.1 x 1.8 | 84 |

## Family 2: the old palace

These are older and deeper, all in one pale carved stone with mosaic inlays. The style is Jaladhi's own, shaped by water, and never Mughal. It follows the rulebook decision of 20 December 2026 ("Each world's giant", Jaladhi):

- low, wide domes, about half as high as their radius, ribbed like a scallop shell (or, on the great dome, a nautilus spiral), with an open eye at the top ringed by a plain moulding; no finials, no petal bands
- smooth rounded arches whose shoulders narrow slightly towards a parabola; no points, no cusps
- ribbed columns that flare gently at the top under a round rolled cap; no brackets
- friezes of rolling waves, rolled cornices, and parapets of breaking waves in place of eaves and battlements
- a window screen carved as rows of rolling waves, pierced so light comes through
- a small open pavilion: a low shell dome on four ribbed columns
- a curved balcony with a parapet of rolling waves
- carved scallop shells in niche heads and over the east hall doorway
- mosaic floors of sea creatures

The domes are hollow and open at the bottom, so a broken one shows the mosaic floor of the hall below. That's the Chapter 1 descent's "through a broken dome, a mosaic floor of sea creatures". Light also falls into a hall through each dome's open eye.

`dome()` takes:

- `D`: the diameter
- `drum_h`: the drum's height
- `ribs`, `rib_amp`: how many ribs, and how deep (a share of the diameter)
- `twist`: how far the ribs turn as they rise (0 for a scallop, about 0.9 for a nautilus spiral)
- `rise`: the shell's height as a share of its radius (0.5 by default)
- `broken`: a ragged hole torn in one side

Arcade bays tile every 4.5 m. Wall panels are 4.5 m wide and 8 m high, so they line up with the arcades. The arcade tops stay flat at 8 m so the domes' ring bases sit on them; the wall panels' wave parapets rise 0.15 m above that.

| Piece | What it's for | Size (m) | Triangles |
| --- | --- | --- | --- |
| Dome_A_Whole | A low dome ribbed like a scallop shell, with an open eye, on a short drum (round ribs, a band of rolling waves, a rolled cornice) on an octagonal ring base, 16 m across | 18.7 x 18.7 x 8.9 | 13,300 |
| Dome_B_Broken | The same dome, broken open like an egg (Chapters 1 and 2) | 18.7 x 18.7 x 8.9 | 11,800 |
| Dome_C_Great | The great dome, 24 m, its ribs turning in a slow nautilus spiral | 26.7 x 26.7 x 11.8 | 14,200 |
| Pavilion_A | A small open pavilion: a round stepped platform, four ribbed columns, a beam carved with rolling waves, a low shell dome with an open eye | 6.2 x 6.2 x 5.6 | 7,800 |
| Rubble_DomeShards_A | Curved, ribbed shell pieces from a fallen dome | 13.7 x 14.3 x 3.2 | 830 |
| Arch_A | A round-arched arcade bay with ribbed colonnettes, a ribbon of rolling waves and a rolled cornice | 4.5 x 1.5 x 8 | 1,800 |
| Arch_B_Broken | An arcade bay with its top torn away and pieces at its foot | 4.7 x 3.2 x 8.1 | 1,600 |
| Arch_C_Fallen | A fallen arch ring leaning on a broken pier, with a hollow under it. The crate of copper lies there (PROP-47, Chapter 2). | 7.9 x 7.9 x 3 | 750 |
| Column_A | A ribbed column, 6.5 m, flaring at the top, with a band of rolling waves half way up | 1.4 x 1.4 x 6.5 | 1,900 |
| Column_B_Snapped | A column with its shaft snapped | 1.2 x 1.2 x 3 | 520 |
| Column_C_Fallen | A column lying in pieces, its flared top further off | 7.8 x 2.4 x 1.4 | 1,800 |
| WallPanel_A_Carved | A carved wall panel: plinth, a round-headed niche with a carved scallop shell, a frieze of rolling waves, a rolled cornice, a parapet of breaking waves | 4.6 x 1.5 x 8.2 | 1,100 |
| WallPanel_B_WaveScreen | A wall panel with a round-headed window filled with a stone screen carved as rolling waves | 4.6 x 1.5 x 8.2 | 2,300 |
| WallPanel_C_Broken | A wall panel with its top torn away and blocks fallen | 4.5 x 4.3 x 6.1 | 400 |
| Portal_A | The east hall's dark doorway: a smooth rounded arch 4.4 m wide and 7.6 m high, with stepped frames, a scallop shell over it and ribbed half-columns either side | 10.1 x 2.3 x 12.2 | 4,400 |
| HallFloor_A_Mosaic | An 8 m floor slab with a mosaic of sea creatures: a blue border, a gold roundel and fish | 8 x 8 x 0.5 | 2,400 |
| HallFloor_B_Broken | A floor slab with a corner fallen through, ragged, and a piece tipped into the hole | 8 x 8 x 1.9 | 2,000 |
| Steps_A | Wide palace steps with cheek walls, each ending in a block carved as a breaking wave | 9.6 x 5.3 x 2 | 610 |
| Steps_B_Broken | Steps shifted, one missing, a cheek wall broken | 9.5 x 6 x 2.1 | 570 |
| Balcony_A | A curved balcony on a corbel carved like the underside of a shell, with a parapet of rolling waves that carries the top rail | 3.2 x 1.3 x 2.3 | 1,600 |

## Family 3: the first kings' city and the Gate

Massive dark stone. The Gate is the temple gateway the script describes, carved with sea kings and sea creatures, in the same water-shaped style as the palace (rulebook decision of 20 December 2026): it keeps its stepped silhouette, but nothing on it is temple ornament. Its main dimensions:

- 200 m tall in all
- a carved base storey 150 m wide, 44 m deep and 62 m high
- one door, 16 m wide and 30 m high, with a smooth rounded arch
- nine stepped storeys of 13 m each, with pilasters and cornices; every ledge carries a parapet of breaking waves, 6 m tall, rolling out from the middle of each face towards the corners
- a smooth crest on top, shaped like a great wave peaking: highest in the middle, its lip curling south over the door and peeling off to both ends. No finials.

Its carvings:

- two colossal sea kings, 36 m tall, stand in niches either side of the door, each holding out an open palm big enough to stand in
- the long creature, covered in carved star-dots, runs the whole width of the lintel band, with children riding its back
- curled carved fins flank the threshold, which is where Kiran's rope is tied (PROP-42)

Behind the Gate, on the abyss side of the wall, a lower hall block runs north over the halls:

- part of its roof has fallen in over the last hall, which is where the carrier comes down
- its back wall is broken open onto the abyss floor

The Gate is hollow where the halls go. The hall modules sit inside it at fixed places. The numbers live at the top of `uw_ancient.py` (`HALL_Y`, `ROOF_HOLE`) and are shared by the Gate and the vignette, so moving a hall moves both.

The wall the Gate stands in comes in 40 m segments that tile along X, so it can run away for miles as instances. Each segment is 48 m high and 24 m thick, faced with coursed blocks on both sides, with a stepped plinth and coping.

The halls are open at both ends. A door wall goes between halls. Each hall is 24 m wide, 24 m long and 34 m to a corbelled ceiling on carved beams, with pilasters and sleeping stone faces down both walls. In the Gate there are three:

1. The entrance hall
2. The collapsed hall, with narrow gaps between fallen slabs, for timing the water's breathing
3. The last hall

The altar set (PROP-40) is four separate objects: the altar, the spool, two axle clamps and a strap over the drum. That way the spool can be pried free and dragged.

| Piece | What it's for | Size (m) | Triangles |
| --- | --- | --- | --- |
| Gate_A | The Gate, with the hall block behind it | 156 x 124 x 200 | 29,600 |
| Wall_A | 40 m of the wall that runs away for miles | 40 x 27 x 48 | 6,000 |
| Wall_B_Breach | A wall segment with a ragged V torn out and blocks spilled both sides | 40 x 55 x 48 | 5,500 |
| Hall_A | A carved hall | 28 x 24 x 38 | 10,800 |
| Hall_B_Collapsed | The floor fallen into a pit of tilted slabs, with narrow gaps and a fallen beam | 28 x 24 x 48 | 12,600 |
| Hall_C_Last | The last hall: back wall broken onto the abyss floor, a roof hole for the blue shaft, a fallen beam, the altar dais | 28 x 26 x 38 | 11,800 |
| Hall_DoorWall_A | The wall between halls, with a 10 x 20 m corbelled doorway | 28 x 3 x 38 | 260 |
| WallBlock_A | A dressed block | 4 x 2 x 2 | 44 |
| WallBlock_B_Carved | A block with a band of carved waves | 6 x 2.7 x 3 | 370 |
| WallBlock_C_Split | A block split in two | 5.3 x 2.5 x 2.6 | 260 |
| Rubble_FallenSlabs_A | Great slabs fallen against each other, with gaps a diver can squeeze through | 14 x 9 x 7 | 440 |
| Beam_Carved_A | A carved ceiling beam: the beams that come down and pin Varun (PROP-41) | 9.1 x 1.4 x 1.4 | 320 |
| Face_Sleeping_A | A stone face with closed eyes, 4.5 m tall (a sculpt blockout) | 3.4 x 2.1 x 4.5 | 4,500 |
| Fin_Carved_A | The curl of a carved fin | 2.3 x 1 x 3.8 | 310 |
| Altar_A | The altar: a moulded block with two cradles for the spool's axle. Its top is 1.15 m up. | 3.6 x 2.2 x 1.7 | 600 |
| CopperSpool_A | The copper spool: 1 m flanges, a 0.9 m drum of winding, a 2 m bronze axle | 2 x 1 x 1 | 1,200 |
| BronzeClamp_A | A bronze strap over one end of the axle, bolted down. Two are used, one at each end. | 0.2 x 0.7 x 0.7 | 160 |
| BronzeClamp_B_Strap | A wide bronze band over the drum | 0.3 x 1.4 x 1 | 240 |

To assemble the altar set in Unreal:

- put the spool at the altar's top + 0.02 m
- put the axle clamps at x = ±0.86 m, at the altar's top
- put the strap at the centre

The altar sheet shows the set held down and pried free.

## Vignettes

Each vignette is built only from linked copies of kit meshes (the way Unreal instances them), at its true place and depth from `jaladhi_constants.py`.

Things that aren't part of this kit are see-through reference shapes in each vignette's `REF_` collection:

- the stone hand
- the middle king's hands
- the sea surface and sea floor
- a 1.8 m person
- Neela's rope
- the carrier's cable

1. **The stone hand dive (SET-18).** Tower_StoneHand leans 5 degrees west onto the stone hand's wrist, 26 m east of it. Its top floor is at 12 m down and its foot at about 62 m down.
   - The rope runs from a knuckle to a broken window on the south face.
   - The office has rows of desks, a chair on the ceiling, etched glass partitions (one shattered), cabinets, the fallen ceiling slab, failing ceiling bays, the roof fallen in and the notice by the stairwell.
   - Views: `vig_stonehand_1_dive` (from the south: the hand, the lean, the waterline) and `vig_stonehand_2_office` (inside, from the broken window).
2. **The drowned street (SET-20).** 120 m of the racers' street between the middle king's hands, its deck at 14 m down. It has a broken hole and a collapsed gap.
   - The avenue runs 8 m below the street: shop bays down both sides, columns holding the deck, a bus on its side under the hole, lamp posts leaning up through the gap, kerbs, a car.
   - Low broken blocks stand along both sides.
   - Views: `vig_street_1_aerial` and `vig_street_2_avenue`.
3. **The palace domes (SET-22).** A terrace of mosaic floors on the slope, about 80 m down:
   - a hall of arcades under the whole dome
   - a hall under the broken dome, its mosaic open to the water
   - the great dome behind
   - the east hall's doorway with a balcony
   - a colonnade, some of it fallen; two open pavilions; the fallen arch; dome shards; steps up from the sea floor
   - Views: `vig_palace_1_domes` and `vig_palace_2_broken_dome`.
4. **The Gate (SET-23, SET-24).** The Gate on the abyss floor at 600 m down, with eight wall segments running away on each side (two of them breached).
   - Inside: the three halls with door walls, and the altar set on the last hall's dais.
   - A diver stands at the threshold for scale, and the carrier's cable drops to the roof hole.
   - Views: `vig_gate_1_wide`, `vig_gate_2_threshold` (the 1.8 m diver at the 30 m door) and `vig_gate_3_last_hall` (from behind Neela's position: the altar, and the black beyond the broken wall).

## What I checked

- I looked at every render and fixed what read wrong:
  - the sheet layout and labels
  - the leaning tower leaning away from the camera
  - Neela's window pressed against the hand
  - a column capital, the petals on the domes, the broken wall panel's niche
  - the fallen arch not resting on its pier
  - fins below the Gate's base
- I re-imported FBX files into a fresh Blender. They come back at true size (the stone hand tower is 23.3 x 30.8 x 57.85 m), with the pivot at the base, the material slots named and one UV map.
- `pyflakes` is clean on all kit scripts.
- After the restyle (20 December 2026) I looked at the palace sheets, the Gate sheet, both palace vignettes and all three Gate views, plus close-ups of every changed piece, and checked for bulbs, points, cusps, finials, lattice stars, kiosks and battlements. Things I fixed on the way:
  - wave parapets that read as sawteeth (the waves were too short)
  - a wave screen that read as a woven lattice (rows too close, waves too short)
  - fat dome ribs that read as a pumpkin
  - a crown that read first as a loaf, then as a temple dome
  - the balcony's top rail floating above its wave ribbon
  - a spiky snapped column top
- I re-imported the restyled FBX files (Gate, pavilion, wave screen, dome, balcony). They come in at true size with the pivot at the base. The Gate is 200.0 m to the top of its crest, as before its pivot is the centre of the front of its base, and its halls, altar, spool and clamps are unchanged.

## Not in this kit

- The stone hand and the kings are hero assets.
- PROP-05's tanks and pipe.
- The crate of copper (PROP-47).
- The lost lamp (PROP-43).
- Marine growth (PROP-49, from Megascans).
- The spire's anchor clamps.
- The carrier.
- The low domes, square and carved boats of the first kings' city (SET-25 is planned in Unreal).
- The final Gate carvings (PROP-51, to be sculpted).

## Open questions for the owner

Things the story doesn't settle. I chose something sensible for each.

1. **How deep the stone hand tower stands.** The layout's drowned-city floor is 14 m down, but a tower whose top floor is 12 m down needs deeper ground. I put its foot at about 62 m down, in a hollow round the stone hand (the layout's own blockout runs the hand down to 120 m). That makes the tower a lobby and 13 floors. A shorter tower sunk into the city would also work.
2. **The tower's lean and Neela's window.** I chose a 5 degree lean, so the desks still sit on the floor (the layout blockout used 9 degrees). The rope goes to a window on the south face, because the west face is pressed against the wrist.
3. **The atrium (SET-19).** A broken skylight can't sit below the top floor of a tower. I left a void through floors 4 to 10 as a placeholder. Should the atrium be in a lower block beside the tower, lit through its broken roof?
4. **The avenue.** How far below the street? I chose 8 m (22 m down). Where along the street are the breaks, and how big? I made one hole and one collapsed gap.
5. **The dome sizes.** Confirm 16 m and 24 m across. (The style is settled: see the rulebook decision of 20 December 2026.)
6. **The palace depth.** The layout puts the domes 40 to 150 m down, and my vignette sits at about 80 m. The Chapter 2 crate is a one-breath dive from Dhruv's boat, so the east hall should be at the shallow near end (about 40 m).
7. **The Gate's proportions.** Confirm a base 150 m wide and a door 16 x 30 m. "The eye is wider than the arch" holds. The wave-shaped crest on top is my reading of "a smooth crest"; a plainer cap would also work.
8. **The wall.** I made it 48 m high and 24 m thick. The layout blockout had 140 m, and the story only says it runs for miles.
9. **The halls.** I put them behind the Gate on the abyss side of the wall, so the last hall's broken back wall opens onto the floor where the god lies, and the carrier comes in through the hall block's fallen roof. There are three halls, each 24 x 24 x 34 m. Is that right?
10. **The spool's size and weight.** A copper spool this size (1 m flanges) would weigh tonnes. It should be smaller, or read as hollow, if one diver drags it a few metres.
11. **The sea kings' pose.** Each holds out an open palm (my reading of "a carved hand big enough to stand in"). The final pose and dress are for the sculpt and the king design still being decided.
12. **Tower variety.** All the towers share one office design. Should the north skyline have a few distinct crowns or setbacks so the broken teeth differ?

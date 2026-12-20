# Boats and machines kit, pass 1

This kit holds Jaladhi's boats for Chapters 1 and 2. Every boat is built by a script in Blender, so it can be rebuilt and changed by editing numbers. The hulls are lofted from cross-sections, so they curve like real boats. Every working part (lids, clamps, valves, oars, booms, ramps, rudders) is a separate object whose origin sits on its pivot, ready to animate or drive from gameplay. Materials are simple placeholders grouped by surface type; final materials and lighting happen in Unreal.

Built: BOAT-05 the cargo carrier (fully working), BOAT-04 Dhruv's winch boat, BOAT-01 Gopal's skiff, BOAT-03 Revati's boat, BOAT-08 the king's black ship, BOAT-09 the white Mahanagar ship, BOAT-14 the ferry raft (intact, broken and patched), and BOAT-18 two town boats. PROP-37, the emergency hood, is built as part of the carrier.

## Rebuild

```
python3 Scripts/blender/kits/boats_kit.py              # everything, about 15 seconds
python3 Scripts/blender/kits/boats_kit.py --fast       # smaller renders
python3 Scripts/blender/kits/boats_kit.py --no-export  # skip the FBX files
```

Output goes to `Renders/blender/kits/boats/`, which Git ignores:

- `fbx/BOAT-xx_<name>.fbx`: one file per boat, in the rest pose, at true size.
- `boats_kit_report.json`: every boat's size, triangle count, moving parts (axis, range, pivot in metres and in Unreal centimetres) and sockets.
- `boats_kit.blend`: the whole kit laid out in a lineup, with the preview figures.
- The renders listed under "Renders", and `boats_contact_sheet.png`.

The scripts, all in `Scripts/blender/kits/`:

| File | What it holds |
| --- | --- |
| `boats_kit.py` | Runs everything: builds, exports, lays out, renders, writes the report |
| `boats_hull.py` | The hull-from-profiles generator, the mesh builder, materials, pivot tagging |
| `boats_parts.py` | Oars and rowlocks, deck props, nets, fenders, pennants, the scale figures |
| `boats_carrier.py` | BOAT-05 and the hood, plus `pose(parts, state)` for open, closed, released and check |
| `boats_working.py` | BOAT-04, BOAT-01, BOAT-03 and the two BOAT-18 town boats |
| `boats_ships.py` | BOAT-08 and BOAT-09 |
| `boats_raft.py` | BOAT-14 in its three states |

## Conventions

- Units are metres. On every boat the bow points +X, which is forward in Unreal. Port is +Y. The waterline is z = 0.
- Each boat's root object (its hull, or the raft's deck) sits at (0, 0, 0), midships on the waterline. The carrier's root is the middle of its base, on the floor.
- Each boat is a collection named `KIT_BOAT_<id>_<name>`, and its objects are named `B<id>_<part>`. A moving part is parented to whatever carries it (a clamp to the dry box, an oar to its rowlock), so the hierarchy is the mechanism.
- Every moving part carries custom properties that go into the FBX: `fh_kind` (hinge, slide, spin, or detach), `fh_axis` (the local axis), `fh_min` and `fh_max` (degrees, or metres for slides), `fh_open` (the pose used for the "open" renders) and `fh_note`. The rest pose, 0, is the pose that's exported.
- Gameplay attach points are empties named `SOCKET_<name>`, parented to the mesh they belong to. Unreal turns these into static mesh sockets.
- Every mesh has box-projected UVs, where 1 UV unit is 1 metre, so tiling materials work straight away. The white ship's screen panel has its own 0 to 1 UVs for a video texture.
- Axes in Unreal: Blender +X stays +X, and Blender +Y becomes Unreal −Y. So a rotation sign about X or Z may flip in Unreal. Check each part once after import.

### Importing into Unreal

- Use Import Into Level (the FBX scene import), or a static mesh import with Combine Meshes off and Transform Vertex to Absolute off. Otherwise Unreal bakes every part's pivot to the boat's origin and the hinges stop working.
- The previews (figures, cables, the sea, labels) live in `KIT_PREVIEW_*` collections and are never exported.
- No collision meshes or LODs yet. Unreal can make simple collision; the boats that float will want hand-made boxes.

## The hull generator

`Hull` in `boats_hull.py` lofts a hull from cross-sections. Each section is a curve from the keel to the sheer, the top edge of the side. Seven numbers shape it, and each can change smoothly from stern to bow:

- **beam**: half the width at the sheer.
- **sheer**: the height of the gunwale or deck edge. It rises toward the bow and stern on most boats.
- **keel**: the depth of the bottom on the centreline. It rises at the forefoot.
- **deadrise**: how V-shaped the bottom is.
- **flare**: how far the topsides lean out. Bows flare more.
- **full**: how firm the turn of the bilge is, from a straight V to a full, round bilge.
- **bottom**: the half-width of a flat bottom, for plank skiffs.

Options give a hard chine (the corner on plank skiffs), a square transom or a pointed stern, a raked stem and transom, and, for decked boats, a deck with camber and bulwarks of any height and thickness. Open boats get a shell with real thickness; decked boats get a closed hull with the deck and bulwarks built in.

The hull keeps a copy of its surface, so paint bands, salvage patches and Mohan's painted eyes are projected onto it and follow its curves exactly.

## The boats

Sizes are for the hull, including the raked stem and transom. Triangle counts include everything in the boat's collection after bevels: hull, fittings, props and moving parts.

| Boat | Hull length × beam | Triangles | Objects |
| --- | --- | --- | --- |
| BOAT-05 cargo carrier | 1.80 × 1.30 m cage, 3.81 m to the lift eye | 16,236 | 16 |
| BOAT-04 Dhruv's winch boat | 16.0 × 4.55 m | 20,952 | 8 |
| BOAT-01 Gopal's skiff | 5.1 × 1.57 m | 8,088 | 13 |
| BOAT-03 Revati's boat | 9.3 × 2.84 m | 13,401 | 13 |
| BOAT-18a town fishing boat | 6.9 × 2.13 m | 8,252 | 7 |
| BOAT-18b town rowboat | 4.5 × 1.42 m | 5,560 | 7 |
| BOAT-14 ferry raft | 5.0 × 3.3 m deck, 5.4 m floats | 5,186 | 6 |
| BOAT-14p ferry raft, patched | the same | 6,310 | 7 |
| BOAT-14b ferry raft, broken | 10 loose pieces | 4,364 | 13 |
| BOAT-08 the king's black ship | 56.4 × 9.4 m (yards 17 m wide) | 22,933 | 10 |
| BOAT-09 the white Mahanagar ship | 74.6 × 13.0 m | 18,272 | 11 |

These counts are well within game budgets. Unreal's Nanite can take the big ships much denser if their close-ups need it.

### BOAT-05, the cargo carrier

The carrier is a heavy yellow cage on Dhruv's winch cable. It hauls salvage up from the Gate, and its dry box is a diver's refuge (scenes 1.13, 1.16, 1.17 and 1.20, and 2.14).

**Size.** The cage is 1.80 × 1.30 m and 1.0 m tall to the top of its frame. The dry box sits on top: 1.42 × 1.02 m outside, with its rim 2.08 m above the base. The lift frame rises to a top beam at 3.25 m, and the cable eye is at 3.81 m.

**The dry box fits Varun.** Inside the padding it is 1.22 m long, 0.82 m wide and 0.945 m tall with the lid shut. Varun is nine (Chapter 1, scene notes), about 1.33 m; the check uses a larger child of 1.45 m for margin. Sitting on the floor with his knees up and his back against the end wall, his head clears the lid padding by about 0.15 m, or about 0.04 m with the hood on. The closed renders ghost the box so you can see him inside. An adult diver fits only hunched or curled on one side (see open questions).

**Parts:**

- **Cage** (the root). Skid runners with turned-up ends, so it slides over rubble; a steel grating floor; bars on three sides; a mid rail on the front that doubles as a step; black hazard stripes on the front rail.
- **Ballast plates**: three new steel plates bolted under the skids, left unpainted so they stand out. They are why "she'll ride heavy" (1.13) and why the carrier is heavy with a boy hidden in it (1.16).
- **Cage gate**: a barred gate at one end, for heaving the copper spool in (1.17).
- **Lift frame and beacon**: an A-frame at each end joined by a top beam. The beacon is a yellow lens on the top beam, with a guard round it, and is its own object so Unreal can pulse a light on it (FX-08).
- **Cable attach**: padeye, shackle, swivel and lift eye. `SOCKET_cable` is where the winch cable connects.
- **Dry box**: steel walls with stiffening ribs, dark padding inside with quilted seams, grab handles on the ends, and a strainer outside the flood valve.
- **Seal**: the black rubber gasket round the rim, its own object so the thumb check (SYS-29) can highlight it.
- **Lid**: hinged at the back, padded underneath, with hazard stripes on its front edge and keepers where the clamps bite.
- **Emergency hood** (PROP-37): a clear dome on a rubber collar, with a neck seal, a small air bottle and a three-colour air light (green, amber, red). It is adult-sized and clipped upside down inside the lid by two spring clips. It detaches; its origin is the collar centre, with the dome along local +Z, ready for a head socket. `SOCKET_hood_air_light` marks the light.
- **Clamps**: four over-centre clamps, two on the front and one on each end. Each swings out on its own pivot.
- **Release lever**: a red T-handle on the inside front wall, with a PULL placard. Pulling it throws all four clamps, so nobody can be shut in.
- **Test ring**: a red pull ring on the outside front, with a TEST placard. It does the same as the lever, from outside (1.13).
- **Flood valve**: a quarter-turn handle inside the valve end. The valve body goes through the wall to a strainer outside.

**What moves:**

| Part | Moves | Range | Notes |
| --- | --- | --- | --- |
| `B05_drybox_lid` | hinge about local X, at the back edge | 0 shut to −112° | −110 is wide open; −8 is the "pop" when the release springs |
| `B05_clamp_front_left`, `_front_right`, `_end_valve`, `_end_gate` | hinge about each clamp's local X | 0 locked to −125° | −120 is thrown. Each clamp is turned to face out from its wall, so the same number works for all four |
| `B05_release_lever` | hinge about X | 0 to −75° | pull toward you (−70) to release |
| `B05_release_test_ring` | slide along Y | 0 to −0.06 m | pull it out 6 cm to test |
| `B05_flood_valve_handle` | hinge about X | 0 shut to 90° open | the quarter turn of the check |
| `B05_cage_gate` | hinge about Z | 0 shut to −115° | swings outward |
| `B05_cable_attach` | spins about Z | free | the swivel under the cable |
| `B05_hood` | detaches | — | parented to the lid until a diver takes it |

**Gameplay.** For the carrier check, one call poses it all: `boats_carrier.pose(parts, state)`, where state is `closed` (the rest pose), `open`, `check` or `released`. In Unreal, the release lever and the test ring each drive all four clamps together, then pop the lid 8 degrees. Sockets: `SOCKET_cable`, `SOCKET_beacon_light`, `SOCKET_drybox_occupant` (where Varun sits), `SOCKET_cage_cargo` (where the spool goes) and `SOCKET_hood_air_light`.

### BOAT-04, Dhruv's winch boat

The biggest working boat in town. It is a decked steel work boat of 16 m, patched with salvage plates in two metals and painted blue, with a cream bulwark, a boot stripe and Mohan's eyes on the bow.

- **Winch arm** (on the starboard side): a yellow king post on a pedestal that slews, and a 5 m boom that luffs from its heel pin. The boom tip has a sheave block, and `SOCKET_cable_out` is where the carrier's cable leaves it.
- **Winch drum**: on deck aft of the arm, with cable wound on it, a motor and a red brake lever.
- **Steering**: a rudder hung on the transom, with a tiller over the stern.
- **On deck**: a small cuddy forward with a corrugated roof, portholes and a lantern; a rack of five air bottles; crates; coils of line; a gear bench; a hatch.
- **Hull fittings**: a dive ladder over the starboard side, old tyres hung as fenders, four bollards, and a towing post aft for the skiff (1.15, 1.16).

| Part | Moves | Range |
| --- | --- | --- |
| `B04_crane_slew` | hinge about Z | ±100°; 0 points the boom over the starboard side, where it works |
| `B04_crane_boom` (child of the slew) | hinge about X | −25° (raised to 77°) to +40° (lowered to 12°); 0 is 52° up |
| `B04_winch_drum` | spins about Y | free, as the cable pays out |
| `B04_rudder_tiller` | hinge about Z | ±35° |

The render `winch_boat_with_carrier` shows the carrier hanging from the arm with its base at deck height, 2 m off the hull, as in scene 1.13. The cables in it are previews; the real winch cable is an Unreal cable component (PROP-38) running from `SOCKET_cable_drum` via `SOCKET_masthead` to `SOCKET_cable_out`, with a topping lift to `SOCKET_topping_lift`.

### BOAT-01, Gopal's borrowed skiff

The player's boat in Chapter 1. It is a flat-bottomed plank skiff of 4.6 m (5.1 m with the raked stem and transom), with a hard chine. It is painted worn teal with a cream stripe under the gunwale, patched with salvage plates, and carries Mohan's smug eyes: the lids are half shut.

- **Inside**: a rowing bench with Neela's bag under it, a stern seat, a bow seat and slatted floorboards.
- **The loose floorboard** (`B01_floorboard_hatch`): hinged at its forward edge, it lifts 0 to 80° to hide something underneath.
- **The bag** (`B01_bag`): a loose prop under the bench.
- **Rowlocks and oars**: two rowlocks with 2.3 m oars. Each rowlock turns about Z (±50°) for the sweep; each oar is its child and turns about its local X (−15° to +25°) to lift and dip the blade. The starboard pair is built like the port pair and turned 180°, so the same angle lifts either blade; the sweep sign is mirrored, so a stroke is + on port and − on starboard.
- **The outboard**, older than Neela, in four parts: `B01_outboard_tilt` tilts up 0 to −75° on its clamp; `B01_outboard` steers ±35° about Z; `B01_outboard_prop` spins; and `B01_outboard_pull_handle` slides out up to 0.6 m for the cord pulls (SYS-21).

### BOAT-03, Revati's boat

A broad old working boat, 8.4 m long (9.3 m overall) and 2.84 m wide. It is painted worn blue with a red band and a cream band, and has a big painted eye on each side of the bow.

- **The roof** you can watch the race from (2.2): a planked flat top 2.05 m above the water on four posts, with a ladder.
- **Mast** (`B03_mast`): hinged at its step about Y, 0 to 85°, so it can fall aft when it burns in Chapter 3. A lateen yard with a furled red sail and a red pennant are its children.
- **The cracked mast step**: a block at the mast's foot with a visible crack, which Vasundhara points out (2.3).
- **The memorial rope** (`B03_memorial_rope`): hangs from a pin on the mast, with four knots. Kiran's is the third. `SOCKET_knot_1` to `SOCKET_knot_4` mark them for Varun's fingers (1.11).
- **The net locker** at the stern, Varun's sulking seat. Its lid (`B03_net_locker_lid`) hinges at its aft edge, 0 to −105°.
- **Nets heaped everywhere**: three heaps with cork floats, and a net draped over the starboard gunwale.
- **Gear**: two baskets, a bucket, and a clay stove with a pan for the fried bread.
- **Rowing**: a foredeck, a stern deck, floorboards, two thwarts, and two rowlocks with 3.6 m oars, which move as on the skiff.

### BOAT-18, town boats

These two boats can be repainted and reused across the harbour, with different eyes.

- **BOAT-18a, the town fishing boat**: 6.9 m, worn red with a cream band, classic eyes. It has a foredeck, a stub mast with a pennant, a net heap, crates, a lantern, and rowlocks with 2.9 m oars.
- **BOAT-18b, the town rowboat**: 4.5 m and double-ended, worn green with an ochre band, with red-rimmed eyes. It has two thwarts, a lantern, and rowlocks with 2.2 m oars. It suits the kids' boats, search boats with lamps, and Jaya's brother's skiff.

### BOAT-14, the ferry raft

The ferry woman's old raft: a 5.0 × 3.3 m planked deck on two salvaged float hulls of 5.4 m. It has a low rail on both long sides, a bench box, cleats, and a lantern post. The floats carry small painted eyes and patches. The pole (`B14_pole`, 5.5 m) is a loose prop with its origin at its middle, for the poling animation.

- **Intact** (`KIT_BOAT_14_ferry_raft`): Chapter 1, and Chapter 2 up to the spire.
- **Broken** (`KIT_BOAT_14_ferry_raft_broken`): for scene 2.16 when the platform is saved first. It comes as ten separate pieces, posed coming apart, ready for physics (FX-48): three deck pieces, four loose planks, the cracked port float split in two, and the starboard float drifting away.
- **Patched** (`KIT_BOAT_14_ferry_raft_patched`): for scene 2.17 when the raft is saved first. Three planks are gone, and somebody's blue door is nailed over the gap, knob, old hinges and all.

### BOAT-08, the king's black ship

The king's ship, 56.4 m long and 9.4 m wide, black with bronze trim. It is the best salvage, matched and refinished, with nothing patched. It has a raked clipper bow, bronze-rimmed painted eyes and anchors at the bow.

- **The dais on the bow** (`B08_bow_dais`): a two-step round platform, where the king stands for the festival and where his body lies. `SOCKET_king_dais_top` and `SOCKET_king_body` mark the spots.
- **The bow rail** (`B08_bow_rail`): a polished bronze rail over the bulwark round the bow. The king folds forward over it (2.4).
- **The king's cabin aft**: a deckhouse with a railed roof deck and bronze-framed windows. The window panes are their own object, `B08_cabin_windows`, lit while the king lives; swap them to a dark material after his death.
- **The bell** (`B08_ship_bell`): in a frame in front of the cabin, swinging ±35° about Y on its yoke to toll for the dead king.
- **The gangway** (`B08_gangway`): on the starboard side, the side that faces the Palm. It hinges about X: 0 is level, +35 rests on the Palm, −90 is stowed upright.
- **Bhairav's carving spot** (`B08_carving_spot`): amidships on the starboard side, a crate seat and a coil of line (1.15, 1.19).
- **No masts** (decided 20 December 2026): a low streamlined deckhouse amidships with a dark window band and bronze trim, a festival canopy forward, and two short bronze signal poles that carry the pennant lines. The festival pennants are their own object, `B08_festival_pennants`, so they can come down after the festival. Everything above the deck except the moving parts is `B08_superstructure`.

### BOAT-09, the white Mahanagar ship

Mahanagar's ship, 74.6 m long and 13 m wide. It is seamless white and gold, with nothing repaired: white because white reflects heat, gold because gold reflects radiation (rulebook). It has no painted eyes, because it belongs to no one here.

- **The screen flank** (`B09_flank_screen`): a 42 × 5.6 m panel on the starboard side that follows the hull's curve, framed in gold. Its 0 to 1 UVs take the broadcast as a media texture (FX-50).
- **The loading ramp** (`B09_loading_ramp`): in the starboard flank, forward. At rest it stands upright and closes its door, leaning with the hull's flare. It hinges about X: +90 is level, +95 rests on a quay. Behind it is a dark door opening.
- **The crane**: a fixed pedestal, a slewing cab (`B09_crane_slew`, ±180°) and a 12 m boom (`B09_crane_boom`, −40° raises it to 75°, +30 lowers it to 5°). `SOCKET_crane_hook` is where the hook hangs. Its job is swinging the "Spire works" crates aboard (1.15).
- **Cargo crates** (`B09_cargo_crates`): white and gold, in stacks on the cargo deck. They stand in for PROP-17; the stencil is a decal to add later.
- **The deck rail** (`B09_deck_rail`): runs along both sides. `SOCKET_rail_humming_man` marks where the humming man stands (1.15).
- **The night glow** (`B09_night_glow`): emissive strips along the hull and the superstructure, to hide by day.
- **The superstructure**: three tiers with window bands and gold fascias, a mast, and two rows of radiator fins aft (practical engineering, like the city's radiator towers).

### Materials

The placeholder materials are named `M_<surface>` and grouped by surface type. **Paint**: yellow, black, white, and worn teal, blue, red, cream, green and ochre. **Mahanagar**: white, gold, glass, screen, glow. **Metal**: dark steel, new steel, galvanised steel, rust, two salvage patch metals, bronze, brass. **Wood**: old, deck, dark. **Soft goods**: rubber, padding, canvas, red canvas, brown canvas, rope, net, orange floats. **Glass and lights**: clear glass, amber beacon, the hood's green, amber and red lights, lit windows. **Painted eyes**: white, black, iris, red. **Flags**: three colours.

The painted eyes are made of geometry for now. BOAT-19 will replace them with decals in Mohan's hand.

## Renders

All renders are in `Renders/blender/kits/boats/`, made with Workbench at 960 × 540 (the side elevations at 960 × 320):

- `boats_lineup_small_side`, `boats_lineup_small`: the small craft beside a 1.8 m figure, side-on and in three-quarter view.
- `boats_lineup_all_side`, `boats_lineup_all`: everything, with both ships.
- `carrier_open_a`, `carrier_open_b`: lid up, clamps thrown, gate open and valve turned, with a 1.45 m child sitting in the dry box and a 1.68 m figure beside it for Neela.
- `carrier_closed_a_boxghosted`, `carrier_closed_b_boxghosted`: the same two angles shut, with the box drawn see-through so the child shows inside.
- `carrier_closed_exterior`: the carrier shut, as it really looks.
- `carrier_test_ring_pulled`: the release test, with the ring out, the clamps sprung and the lid popped.
- `winch_boat_with_carrier`, `skiff_gopal`, `revati_boat`, `town_boats_and_skiff`, `black_ship`, `white_ship_ramp_down`, `ferry_raft_variants`.
- `boats_contact_sheet.png`: all of the above.

## What I checked

- The pivots and ranges in the report, one by one, against the open, closed and released renders: the lid clears the lift frame, the end clamps swing between the A-frame legs, and the gate swings clear of the skids.
- The child fits: 1.45 m, sitting with the hood on, inside 0.945 m of headroom with the lid shut.
- The carrier's FBX, re-imported into a fresh scene: the hierarchy, the pivot positions, the `fh_` properties and the sockets all survive, at scale 1.
- Every exported mesh has UVs.
- The ship lengths match `jaladhi_constants.py`: the black ship is 56.4 m (about 55 m) and the white ship is 74.6 m (about 75 m).

## Known limits

- No LODs and no collision meshes yet.
- The broken raft's float halves keep the raft centre as their origin, and their cut faces are open.
- Rope, nets and sails are simple stand-ins. The working cables belong in Unreal.
- The skiff towing behind the winch boat isn't set up in the preview; there is a towing post for it.

## Open questions for the owner

1. **"Lowered to deck height"** (1.13). The dry box rim is 2.08 m above the carrier's base, so Neela (about 1.68 m) steps onto the cage's mid rail to look in. Is that right? Or should the carrier hang over the side with its base below the gunwale, so the box is at chest height from the deck?
2. **Should the dry box fit an adult?** The script calls it the divers' refuge. At 1.22 × 0.82 × 0.945 m it fits Varun with the hood on, but an adult diver must hunch or curl up. Making it fit an adult sitting upright would make the box, and the whole carrier, about 0.2 m taller.
3. **The cage gate** for loading the spool isn't in the script. Keep it, or should she heave the spool over the top?
4. **Varun's age.** Settled: Chapter 1 says he behaves like a nine-year-old (about 1.33 m). The box was checked with a 1.45 m child, so it fits him with room to spare.
5. **The memorial rope has four knots**, for the four strikers Bhairav chose (characters.md); Kiran's is the third. Did anyone else die in the strike?
6. **Painted eyes on the king's black ship**: I gave it bronze-rimmed eyes, since Mohan paints every bow. Should a royal ship have them? The carrier has none.
7. **The black ship's rig.** Settled 20 December 2026: no masts. The owner chose whichever serves the story better, and a streamlined drowned-age hull fits the bible's "best salvage, matched and refinished" and Astra's references 30 and 46. The hull lines can be made sleeker still when it's modelled for real.
8. **The white ship's mooring and its ramp.** `WHITE_SHIP` sits 19 m west of `BLACK_SHIP`, so its 6 m ramp can't reach the Palm with the black ship in between. Options: the crane does all the loading across the gap; the ramp lands on a pontoon; or the white ship moors at the Palm's fingertips. Also, the screen, ramp and crane face the Palm only if the ships lie bow-north. Is that right?
9. **Gopal's skiff size** is marked as a decision in the build list. I made it 4.6 m (5.1 m overall), a one-person rowing skiff with an outboard.
10. **The raft's hull.** The script says the raft's "cracked hull" goes under. I made two salvaged float hulls under a plank deck, so one float cracks. Should it be a single hull instead?
11. **The flood valve's job** isn't specified. I treated it as a valve that lets water in to equalise the box, so the lid can open at depth, operated from inside.
12. **Which side is which.** The winch arm is on the starboard side, and so are the ships' Palm-side parts. If any scene's staging needs them on the other side, the models need mirroring.

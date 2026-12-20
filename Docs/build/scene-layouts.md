# Scene layouts: Chapters 1 and 2

These layouts fix where everything goes and what each camera sees, before real art arrives. Each location is a Blender script built at true scale around `Scripts/blender/jaladhi_constants.py`, so it agrees with the whole-town scale model (`Docs/build/jaladhi-layout.md`). Generated models, Megascans and MetaHumans can then be dropped into the marked places without re-planning.

Eight locations cover the Chapter 1 and 2 critical path: 256 asset slots, 87 script shots, 14 plan and section views, and 369 character marks.

## How to run

```
python3 Scripts/blender/scenes/build_all.py            # all eight, 960 x 540, about 6 minutes
python3 Scripts/blender/scenes/build_all.py --fast     # half size, for quick checks
python3 Scripts/blender/scenes/loc_palm.py --only 1.7  # one location, only shots whose name has "1.7"
```

Each script writes to `Renders/blender/scenes/<location>/` (not in Git): one PNG per shot, `contact_<location>.png` with each shot's note under it, `manifest.json` (every slot, shot and character mark with its position), and `loc_<location>.blend`. The scripts run one Blender process at a time.

## How to read a layout

- **Slots** are see-through boxes at the asset's real size, named `slot_<id>` after the build list (`Docs/build/chapters-01-02-build-list.csv`). Colour says the kind: orange for sets, yellow for props, red for boats, blue-violet for effects, pink for creatures. When one asset has several pieces in one place, each slot says which piece (for example "PROP-05 · old tank, trapped air").
- **Massing** is the plain grey, wood and teal geometry: the kings, the hands, houses, ships and sea floor. It's context, not art.
- **Characters** are small coloured capsules named `char_<name>_<scene>`. The little cone is the nose, so you can see which way they face. Each character keeps one colour everywhere (Neela blue, Varun orange, Tara yellow, Revati purple, Kavi green, Bhairav black, Vasundhara white).
- **Cameras** are named `shot_<scene>_<beat>` (for example `shot_1.4_bucket`). Each carries a note that quotes what the script says the shot must show. A shot shows only its own scene's characters and the slots that exist at that time (the hunters' launches only in 2.8, the festival dais only in 2.3 to 2.5).
- **Plan views** (`plan_<location>_<name>`) are top-down or cutaway views for checking positions. They show every slot, path and character.
- **Paths** are dotted lines for routes: the race, Revati's boat on the drawdown, the run round the kings, the descent.
- A layout shot hides any slot its camera stands inside, and slot labels too close to read. Whole-set and whole-ship slots show in plans but not in shots, because the massing already draws them.

Where an asset only appears in the distance, it's drawn as massing and slotted in its own location (the black ship is slotted in the Palm, seen from the steps as massing).

## The locations

### 1. The stone hand and the office floor (`loc_stone_hand.py`)

**Serves** 1.1 (the morning dive), 1.2 (the borrowed skiff) and 2.13's optional deep dive. Chapter 10 repeats 1.1 on the same route.

**What it does.** It lays the stone hand palm-up with its coral reef a couple of metres under the surface, so the high camera can look down past it into the sea. The four fingers rise from knuckles awash on the south edge, which gives the skiff and Kavi's boat something to tie to. The rope runs from the thumb's knuckle, by the wrist, down to a broken window in the south face of the leaning tower, 12 m down. Inside, the current runs up an aisle between rows of desks to the slab, the coil and the tank at the far end. A collapsed floor section beside them leads down to the atrium for Chapter 2.

**Slots (29):** the hand (SET-17), the office floor (SET-18), the atrium and the collapsed section (SET-19), the rope (PROP-04), the slab, two tanks and the pipe (PROP-05), the coil (PROP-02), the wire (PROP-03), six pieces of office dressing (PROP-06), the skiff and the bag (BOAT-01, PROP-07), Kavi's boat (BOAT-02), coral (PROP-49), fish in three places (CRE-04), gulls (CRE-06), light bars, silt streaks and trapped air (FX-02, FX-03, FX-06).

**Shots (8):** 1.1a_high, 1.1b_window, 1.1b_office, 1.1b_slab, 1.1b_kavi, 1.1c_rise, 1.2_skiff, 2.13_atrium. Plans: the site, a south cutaway, and the office floor square to the tower's lean.

**Open questions**
- The scale model stands the hand upright with its palm in the air. Laying it palm-up is a proposal: it's the only way to get coral on the palm, boats tied to fingers and a knuckle at the water together.
- The tower needs floors under the office, but the drowned city's streets are only 14 m down. This layout sinks the sea floor round the hand into a basin 66 m deep. Is that right, or should the tower stand at the edge of the plateau?
- The tower keeps the scale model's 9° lean, so the office floor slopes by about 3.4 m end to end. Keep it?
- The broken window faces the hand (south), and the current runs north. Confirm, since Chapter 10 reuses the route.

### 2. Neela's house and breakfast deck (`loc_neela_house.py`)

**Serves** 1.4, 1.5, 1.22 to 1.24, 2.1, 2.8 to 2.12. Also the winch boat waiting at her landing in the gap after 1.14.

**What it does.** The house stands on stilts in the crook of the first king's left arm, the elbow resting on the water just north-west of it. It sets four levels: a floating landing, the low deck a hand's height above the water, the porch and blue door at floor level, and a low tin roof. The low deck carries the breakfast table at its edge, so they can sit with their feet in the sea. It's also where the hunt happens: Kiran's net hatch opens into a net box hanging half in the water, so Varun lies "in the wet" and sees boots through the boards. A rope bridge runs from the porch to the next house, for Bhairav's entrance. From the deck edge, the white ship shows under the king's forearm, past the market hand.

**Slots (41):** the house, landing, ladder and net hatch (SET-10), the low deck and the table (SET-11), the elbow (SET-03), the bucket and straw (PROP-08, PROP-09), the roof post with the marks (PROP-10), Kiran's painted board (PROP-11), the names wall (PROP-12), the shelf (PROP-13), the helmet and Kiran's fins (PROP-14), six pieces of the house kit (PROP-15), the skiff (BOAT-01), the winch boat and carrier waiting at the landing (BOAT-04, BOAT-05), the hunters' two launches and Shamsher's boat (BOAT-11), Bhairav's launch (BOAT-13), the net and the weapon (PROP-45, PROP-46), the wooden fish (PROP-19), three pieces of after-the-hunt dressing (SET-43), and the effects for the hand in the sea, the straw coming back, the hunt swell, the commanded flat water, the launch lamps and the lanterns (FX-15, FX-36, FX-37, FX-28, FX-49, FX-16).

**Shots (14):** 1.4_arrival, 1.4_bucket, 1.5_breakfast, 1.5_right, 1.23_hammock, 1.24_wide, 1.24_hand, 1.24_view, 2.8_launches, 2.8_shamsher, 2.8_hatch, 2.8_bhairav, 2.11_flat, 2.12_dawn. Plans: the site, and a cutaway through the net hatch.

**Open questions**
- Settled: `NEELA_DECK_Z` is now 0.4 m in `jaladhi_constants.py`, a hand's height above the water, so their feet reach the sea.
- The script says "a ladder runs from the landing up to a low deck". With the deck that low, it's barely a step. This layout reads it as landing, then low deck, then a ladder up to the door, then a ladder to the roof. Confirm.
- The roof beam's breath marks go "high above" each other, which needs something upright. This layout puts a short post on the roof beside the bucket. Or is it inside?
- The first king's left hand is added hanging down to the water beside the house, as in Astra's aerial. The scale model has no hand there.
- The hunters' launches come in from the south-west. Nothing in the script fixes the direction.

### 3. The Palm (`loc_palm.py`)

**Serves** 1.6, 1.7, 1.15, 1.19, 2.5 (Bhairav at the rail) and 2.7 (the broadcast). Chapter 3 reuses it.

**What it does.** The boats queue along the Palm's east edge, tied to stone bollards, facing the gap between the hands. The tithe table stands just inside that edge, so the kneeling line runs between the table and the boats, and the crowd can kneel "in a wave from the far end". The black ship lies along the west edge, bow north, with the king's cabin aft. The white ship lies outboard of it and reaches 20 m further north. So the loading ramp and the crane cross open water from the Palm's north-west corner to the white ship's forward deck, and the man at the rail stands there, clear against the low sun. From the Palm's west half, the gap between the middle and third kings frames the spire falling far to the north.

**Slots (24):** the Palm (SET-12), the tithe table, the share crate and the bollards (PROP-16), crates, ramp and crane (PROP-17), the black ship and white ship (BOAT-08, BOAT-09), the dais (SET-41), the skiff, Gopal's boat, Kavi's boat and the queue (BOAT-01, BOAT-06, BOAT-02, BOAT-18), the bag, the coils, the crab (PROP-07, PROP-02, CRE-05), the wooden fish and the spyglass (PROP-19, PROP-20), Vasundhara's boat and the tender (BOAT-12, BOAT-10), and the broadcast flank, the drawdown and the spire's fall (FX-50, FX-25, FX-39).

**Shots (11):** 1.6_approach, 1.7_queue, 1.7_wave, 1.7_boots, 1.7_eye_level, 1.15_rail, 1.15_bhairav, 1.19_spyglass, 2.5_rail, 2.7_broadcast, 2.7_spire_falls.

**Open questions**
- The ramp spans about 19 m of water to the white ship. Is a long gangway right, or should the white ship come alongside the Palm's north end?
- From the Palm, the black ship hides the lower aft part of the white ship's flank. The broadcast screen reads best on the upper flank and from the Palm's north end. Fine?
- The script doesn't say where on the Palm Kiran fell (the 1.7 flash). Choose a spot so Chapter 3 can return to it.
- The black ship settles on the bottom in the drawdown, so the water by the Palm must be shallow. The drowned streets are 14 m down; is that shallow enough once the sea pulls out?

### 4. The plank bridge, the market gate and the market (`loc_market.py`)

**Serves** 1.8, 1.9, 1.10, and the market's part in 2.13 and 2.17.

**What it does.** The plank bridge runs from the Palm's thumb to a landing at the heel of the cupped hand, just west of the wrist. Two soldiers stand at its end, and the poster wall is the wrist's west face. The water steps run down north-west from the landing; Gopal's boat ties up at their foot. Inside the bowl: the buyer, the rice seller, lamp oil and sweet tea just inside the gate; the plaza steps in the middle; the divers' table under the middle finger; the band platform inside the index finger, under its curl; the tide board at the base of the thumb; and the far-side water steps with the ferry raft outside, between thumb and index.

**Slots (28):** the bridge and the gate landing (SET-13), the market floor, the band platform and the plaza steps (SET-14), the posters (PROP-23), Gopal's boat, crates and crab (BOAT-06, PROP-25, CRE-05), white notes (PROP-24), the buyer's stall and the station's crates (PROP-26, PROP-17), the coil on the scales (PROP-02), four food stalls (PROP-27), the tide board (PROP-28), five lantern stacks (PROP-29), the band's instruments (PROP-30), the divers' table kit (PROP-31), the ferry raft (BOAT-14), and festival-prep dressing (SET-40).

**Shots (10):** 1.8_gate_wide, 1.8_bridge, 1.8_posters, 1.8_third_crate, 1.9_buyer, 1.10_band, 1.10_lanterns, 1.10_divers, 1.10_tide_board, 1.10_ferry. Plans: the market, and a south cutaway through the bowl.

**Open questions**
- **Finger order.** Settled: thumb on the outside (east), little finger on the inside (west), as a left hand held palm up has them. It puts Mohan's slipway on the ledge beside the water steps, as 1.11 to 1.14 need. Now `MARKET_FINGERS` in `jaladhi_constants.py`, and the scale model draws it.
- The script says "up the steps onto the market floor", but the landing and the floor are both at 3 m here. Add a few steps over the heel?
- The bowl's rim is a low lip, so stall awnings show over it from the water. Confirm against Astra's aerial.

### 5. The water steps and Revati's mooring (`loc_market_steps.py`)

**Serves** 1.11, 1.14, 2.1 to 2.6 and 2.17. This is Chapter 2's main stage.

**What it does.** The steps run down north-west from the market gate landing into sheltered water inside the middle king's left elbow. Revati's boat lies bow-on at their foot, mast forward, net locker at the stern; Vasundhara noses her boat in beside it, so kneeling in it she's level with Varun on the bottom step. The layout makes four sightlines work from the steps:
- west, over the gap between the hands and the low Palm, to the black ship's bow and its dais (the king's death) and the Standing Tide ring;
- south-east, over the market, to the band platform (the trumpet player);
- south, along the ledge, to Mohan's slipway;
- north-east, over the king's sunken forearm, to the gap between the middle and first kings. The drawdown pulls Revati's boat out that way. The Held Sea wall stands beyond it with the drowned tower in its thin near shoulder, and Neela's house shows under the first king's elbow.

The race dives from the bottom step, goes down under the wrist, swims west along the old street under the plank bridge, and comes up at the Palm's thumb.

**Slots (36):** the steps (SET-15), Revati's boat, mast and drifting boat (BOAT-03), the memorial rope, nets, medicine tin and fried bread (PROP-33, PROP-32, PROP-34, PROP-27), Vasundhara's boat and sweet (BOAT-12, PROP-44), the tender twice (BOAT-10), Kavi's boat (BOAT-02), Gopal's boat, kit and crab (BOAT-06, PROP-25, CRE-05), the band (PROP-30), the hanging lantern and the rising lanterns (FX-16), Varun's lantern (PROP-29), the Standing Tide ring, the stillness, the sea rising round Neela, the drawdown and the Held Sea (FX-22, FX-23, FX-24, FX-25, FX-26), the tower in the wall (SET-21), festival dressing (SET-41), after the Held Sea (SET-42), the celebration (SET-44, FX-17), the sea holding her hand (FX-15), the straw (PROP-09), the wooden fish (PROP-19), and frozen gulls (CRE-06).

**Shots (14):** 1.11_nets, 1.14_locker, 2.2_race_start, 2.2_underwater, 2.3_rowing_in, 2.3_kneel, 2.4_both_sides, 2.4b_stillness, 2.5_drawdown, 2.5_wall, 2.5b_open_hand, 2.6_get_up, 2.17_wide, 2.17_last_face. Plans: the steps, and the Held Sea round the town.

**Open questions**
- **The race street.** Settled: east-west under the plank bridge, so the race from the market steps to the Palm's thumb runs along it. Now `RACE_STREET_X` and `RACE_STREET_W` in `jaladhi_constants.py`, and the scale model draws it.
- "Under the wrist": the route dives under the wrist from the steps' side. Is that the intended reading?
- **The Held Sea's height.** It's set by how it looks from the steps, as the script asks. Here it's a ring about 1.5 km out, nearest in the north-east, 900 m tall, so its crest stands about 33° up from the steps, just over the first king's crown. For the kings to "look small" against it, it may need to go higher. Set it by eye in Unreal.
- The hero tower in the wall's near shoulder stands at (900, 1000), where the view from the steps threads between the middle king's left arm and the first king. Approve the spot, since it fixes the one sightline the script asks for.
- The Standing Tide ring round the Palm and the ships has to cross the plank bridge. Does the water part round the bridge?
- Vasundhara rows from the white ship round the Palm's north end, over its sunken forearm. Is there enough water there?

### 6. Mohan's slipway, the ledge and Dhruv's winch boat (`loc_slipway.py`)

**Serves** 1.12, 1.13, 1.14, 2.1 and 2.17.

**What it does.** The ledge runs south from the foot of the water steps along the outside of the hand. The slipway is cut into the outside of the little finger, and the ledge crosses the top of it, so there's no way round. The new bow sits on the slip with Mohan's stool at its eye. The apprentice's planks are just south, and Kavi's gear lies on the stone. The punt and the surprised boat tie up at the slip's foot. Past the slipway, Dhruv's winch boat lies along the ring finger with its arm over the outboard side and the carrier hanging at deck height. The breakwater hull where Tara keeps score is in view to the south-west.

**Slots (28):** the slipway, the ledge and the lamp (SET-16), the new bow, the stool and pots, and the practice planks (PROP-35), the boat eyes (BOAT-19), Kavi's gear (PROP-36), the punt (BOAT-07), Kavi's boat (BOAT-02), boats with new eyes (BOAT-18), the winch boat (BOAT-04), the carrier and its dry box (BOAT-05), the hood (PROP-37), the winch and the lines (PROP-38), the breakwater hull (SET-07), the lamp lit (SET-44), and Kavi's notes (PROP-24).

**Shots (10):** 1.12_walkthrough, 1.12_eye, 1.12_surprised_boat, 1.12_apprentice, 1.13_carrier, 1.13_offer, 1.13_palm_look, 1.14_ledge, 2.1_asleep, 2.17_lamp.

**Open questions**
- Tara's breakwater hull is the nearest harbour hull, about 75 m away. Close enough to shout scores across?
- The winch arm swings over the outboard side, so the carrier hangs over water, not over the deck. Neela checks it from the rail. Fine?

### 7. The descent column and the Gate (`loc_descent_gate.py`)

**Serves** 1.16, 1.17, 1.18 and 1.20. The spire site of 2.15 is over the same rim.

**What it does.** The cable drops just off the abyss's south rim. On the way down Neela passes tower stumps on the rim lip (one breaks the surface, as 2.15 needs), then palace domes on the lip and on a ledge of the cliff (one broken open), then the sheer dark cliff, then the top of the Gate. The Gate is drawn as a stepped temple gate tower 200 m tall. Its carved front faces the cliff across a 12 m canyon, and part of its roof has fallen in at the top. The cable runs down that shaft into the last hall, beside the altar. The hall's back wall is broken open onto the abyss floor and the first kings' city, with the god lying beyond and its eye level with the hall, about 800 m away. The Gate is one door in a wall running east and west for miles.

**Slots (37):** the column (SET-26), the cable and the signal line (PROP-38), open water over the rim (SET-27), the rim ruins (SET-28), three towers (SET-21), the broken dome and the palace (SET-22), the Gate (SET-23), the halls (SET-24), the city on the floor (SET-25), four pieces of Gate carving (PROP-51), Kiran's guide rope (PROP-42), the lost lamp (PROP-43), the spool and altar (PROP-40), the carrier at the surface and in the hall (BOAT-05), the falling beam (PROP-41), the winch boat and the skiff (BOAT-04, BOAT-01), the god and its head (CRE-01), the eye (CRE-02), fish (CRE-04), weed (PROP-49), and the effects for the depth colour, the halls' breathing water, her lamp, the eye reveal, the god's light, the column of light and the glass-flat circle (FX-02, FX-07, FX-08, FX-09, FX-10, FX-13, FX-14).

**Shots (11):** 1.16a_turn, 1.16b_towers, 1.16c_domes, 1.16d_dark, 1.16e_gate_top, 1.16f_face, 1.16g_threshold, 1.17_last_hall, 1.18_eye, 1.18b_pullback, 1.20_circle. Plans: a cutaway down the whole column, and the Gate's floor plan.

**Open questions**
- **The Gate's position.** Changed to fit the script and the rulebook ("diving deeper means going back in time"): `GATE_Y` in `jaladhi_constants.py` is now the foot of the abyss's south wall, 60 m past `ABYSS_Y`, so one vertical descent passes towers, domes, the dark and then the Gate. The scale model now draws the rim towers and domes too. Waiting on the owner's approval of the layout as a whole.
- The Gate as a stepped gate tower with its halls inside its base is a proposal. The cable lands 14 m from the altar: is that "beside" it?
- The domes pass 30 to 55 m from the cable. Her lamp has to reach that far, or the cable has to hang closer to the cliff.
- The god's size and the eye's distance aren't written anywhere. This layout's head is about 400 m across, about 1 km out. The body plan is still open (build list decision 10).

### 8. The harbour on the sea: the joy ride (`loc_joyride.py`)

**Serves** 2.13, plus the harbour wides of 1.3 (the town opening up) and 2.4 (the Standing Tide from the water).

**What it does.** It lays out the whole joy ride on the scale model's town:
- the race: from the market steps, under the wrist, along the old street, down through a broken roadway into the avenue (a bus on its side, lamp posts, the silver fish), up at the Palm's thumb, where Kavi rows in and Bhairav judges from the launch;
- the open harbour south of the hands: Tara's boat, the old fisherman rowing against the current, the divers on the current;
- the run round the three kings: east past the first king's elbow and her house, back west under the market (the crowd leaning over its rim), round the third king;
- the fingers: up the third king's raised arm and through its fingers (about 140 m up), into the air at about 175 m, with the whole town below in one frame.

**Slots (33):** the third king's raised hand (SET-05), the kings, the hands and the harbour (SET-02, SET-04, SET-09), the crown houses (SET-06), the five hulls (SET-07), the towers to the north (SET-21), the street, the broken roadway, the avenue and the bus (SET-20), the fish school (CRE-04), Kavi's boat and the splash (BOAT-02, FX-36), Bhairav's launch (BOAT-13), the kids' boat, the old fisherman's boat and the flipped fishing boat (BOAT-18), Gopal's boat and his tin cup (BOAT-06, PROP-48), and the effects for the surge, the ramp, the lift, the current, the fountain, the plume and the Standing Tide (FX-29, FX-32, FX-33, FX-35, FX-34, FX-31, FX-22).

**Shots (9):** 1.3_town_opens, 2.4_standing_tide, 2.13a_avenue, 2.13b_thumb, 2.13c_ride, 2.13d_elbow, 2.13e_market_rail, 2.13f_arm, 2.13g_apex.

**Open questions**
- The fountain has to climb about 35 m of chest before it reaches the raised arm. Does the sea climb the king's body, or rise as a column beside it?
- The order of the run round the kings is a proposal. The script names them first, middle and third.
- Where they land after the fingers (the plume south-west of the third king) is a placeholder.

## Numbers this work needs that the constants file doesn't hold yet

Shared ones are in `Scripts/blender/scenes/scene_common.py` under "Proposed constants". The finger order, the race street, the avenue depth, the Gate's position, the rim depth and the deck height have moved into `jaladhi_constants.py`; `scene_common.py` now reads them from there. The rest can move once the owner approves the layout.

- `KING_ARMS`: the kings' joint chains, copied from the scale model's poses, so every layout draws the same arms.
- `HARBOUR_HULLS`, `HULL_SIZE`: the hull harbours, copied from the scale model.
- `MARKET_FINGERS` and the angles round the market bowl for the wrist, the gate landing, the water steps' heading, the far steps, the slipway and Dhruv's mooring. These carry the finger-order proposal.
- `RACE_STREET_X`, `RACE_STREET_W`, `AVENUE_Z`: the old street east-west at `RACE_STREET`'s y, and the avenue 10 m under it.
- `BLACK_SHIP_LEN/BEAM` (bow north), `WHITE_SHIP_LEN/BEAM`.
- `HELD_SEA_CENTER`, `HELD_SEA_H`, `HELD_SEA_TOWER` (the ring's radius comes from the tower).
- `NEELA_LOW_DECK_Z` (0.4 m, against `NEELA_DECK_Z` 1.0 m) and `NEELA_PORCH_Z`.
- `GATE_Y_PROPOSED` and `RIM_Z` (the slope's depth at the abyss edge, from the scale model).

Local to one script: the stone hand's basin depth, palm and knuckle heights and the office's position (`loc_stone_hand.py`); the house's sizes (`loc_neela_house.py`); the cliff, canyon, Gate size and cable position (`loc_descent_gate.py`).

## Not covered yet

- The channel from the stone hand into town (SET-08, 1.3's rowing) and the harbour mouth at dusk (1.21).
- The palace's east hall (2.14) and the spire site with its platform, buoys and anchors (2.15, 2.16; BOAT-15 to BOAT-17).
- The Gate halls before the last one, beyond partitions.
- The prologue.
- Light. Workbench shows shapes only; the time of day for each shot is in its note and its background colour.
- Characters are capsules. No slots are made for costumes or worn props (the hook-knife, the half-conch).

## Files

- `Scripts/blender/scenes/scene_common.py`: shared helpers (slots with labels and timing, character capsules, shot and plan cameras, the kings, the Palm, the market hand, the ships, the Held Sea and the Standing Tide, rendering and contact sheets).
- `Scripts/blender/scenes/loc_*.py`: the eight locations.
- `Scripts/blender/scenes/build_all.py`: runs them all in order.

# Chapters 1 and 2: what we need to build

Everything the prologue, Chapter 1 and Chapter 2 need, so building can start and Astra can make reference images.

- **Source of truth:** the two locked scripts, [01-still-water.md](../chapters/01-still-water.md) and [02-the-choosing.md](../chapters/02-the-choosing.md), and the Ink files in `Story/`. Where the old table in [bible/chapter-01.md](../bible/chapter-01.md) differs, the scripts win.
- **The tracker:** [chapters-01-02-build-list.csv](chapters-01-02-build-list.csv) has one row per item, with an id, priority and status column to fill in. The ids below (SET-02, CHR-06…) match it.
- **Scene numbers:** 1.3 means Chapter 1, scene 3. P is the prologue.
- **Priority:** 1 = needed for the greybox now. 2 = look development. 3 = later.
- Every item comes from the scripts or the bible. Where they leave something open, it's listed under "Decisions" at the end, not filled in.

---

## At a glance

### How big it is

| Category | Items | Priority 1 |
| --- | --- | --- |
| Sets and places | 44 | 20 |
| Characters | 41 | 0 |
| Creatures | 6 | 0 |
| Boats and vehicles | 19 | 6 |
| Props | 51 | 6 |
| Effects | 52 | 6 |
| Gameplay systems | 48 | 28 |
| Animation | 24 | 3 |
| Music | 11 | 0 |
| Sound effects | 20 | 0 |
| Voice | 22 | 1 |
| UI | 13 | 4 |
| **Total** | **351** | **74** |

Characters have no priority 1 items: the greybox uses mannequins.

Other numbers from the scripts and Ink:
- 42 scenes: 1 prologue, 24 in Chapter 1, 17 in Chapter 2.
- About 700 written lines (about 410 in Chapter 1 with the prologue, 297 in Chapter 2), plus about 55 barks and about 60 breath counts and efforts for Neela.
- 72 different player actions (`>>> do`), 23 roam areas, 48 reach markers.
- About 250 animation cues and 68 camera cues named in the Ink.
- 2 hero giants (the three kings, the Gate) and 1 hero creature (the sea god).

### What to build first

1. **The map and the kings at true scale.** Three 300 m kings, the waterline, and where everything sits (SET-01 to SET-05).
2. **The Chapter 1 critical path as a greybox**, from the stone hand to the Gate (SET-08 to SET-18, SET-23 to SET-26).
3. **The story plumbing in C++**, so both chapters play start to end in the greybox with scratch voice and subtitles (SYS-01 to SYS-11, VO-22).
4. **The two core verbs:** diving by breath count (SYS-12 to SYS-18) and the sea button with riding (SYS-37 to SYS-39).
5. **One look test:** the shallows at golden morning (FX-01, FX-02, SET-32).

### Who does what, and where

- **Blender** (the owner's PC): true-scale blockouts first, then boats, props, kit pieces, and the sculpts (kings, Gate carvings, the sea god's base).
- **Unreal on the owner's PC** (low settings): levels, gameplay, UI, effects drafts, cinematic layout, lighting drafts.
- **The cloud GPU machine (Brev):** MetaHumans, face animation from phone video and voice, high-quality look captures, final renders and the trailer. Stop it when nobody is using it.
- **Astra:** reference images, in the order in "Reference brief for Astra" below.
- **Claude and Codex:** the C++ systems, the Ink, and Python scripts that build the Blender blockouts and set up Unreal levels (saved in `Scripts/`, as CLAUDE.md asks).

### Decisions that block the blockout

1. Where the waterline sits on the kings, and each king's pose.
2. The map: distances between places.
3. Depths: the harbour floor, the drowned street, the abyss.
4. Boat sizes.
5. How Neela's body rides the sea.

The full list is at the end.

---

## Sets and places

### Scale

- **Stone kings:** 300 m tall each, standing in the sea. A face is "tall as a cliff", not 300 m.
- **The Gate:** 200 m tall, standing on the sea floor at the very bottom of the abyss.
- **The spire:** its top 100 m above the water, most of it below.
- **The prologue machine:** rings 100 m across.
- **The Standing Tide:** a ring of water three storeys high.
- **The Held Sea:** set by how tall it looks from the market steps (it fills the sky behind the kings), not by a number.
- **The office floor:** about 12 m down.
- **The stone hand:** fingers the size of houses.
- **Not given:** the abyss's depth, distances between places, and boat sizes. See "Decisions".

### The map, from the scripts

- **Home:** east, a stilt house under the first king's elbow.
- **The market:** the middle king's raised, cupped hand.
- **The Palm:** the middle king's other hand, flat at sea level, west. The king's black ship and the white Mahanagar ship dock there.
- **The third king:** a raised hand, fingers spread to the sky.
- **The stone hand:** a separate colossal hand, a short row from town, with a tower leaning on its wrist.
- **North:** the drowned towers, then the palace domes on the slope, then the abyss with the Gate, far to the north.
- **No land anywhere.**

### Hero builds

- **SET-01 The map and true-scale layout.** One plan of everything above.
- **SET-02 The three stone kings.** The one hero giant of Jaladhi: one sculpt, three poses, Nanite. Calm faces, half-shut eyes, rope bridges between them, coral at the waterline.
- **SET-03 First king.** The face over the channel, houses lashed to the crown "like a hat made of homes", smoke from one ear, lanterns strung on the shoulders, the elbow over Neela's house.
- **SET-04 Middle king.** The Palm, and the cupped market hand with its wrist at the water (plank bridge, market gate), first finger (band platform), little finger (Mohan's slipway), thumb (race finish, tide board), and the drowned street between the hands.
- **SET-05 Third king's raised hand.** The sea fountains through its fingers in the joy ride.
- **SET-08 The channel** from the stone hand into town, with the turn where the first king's face rises.
- **SET-09 The harbour.** Where the player rows (Ch 1) and rides the sea (Ch 2).
- **SET-10 Neela's house.** Landing, deck, roof; inside: hammock, bench, shelf, roof beam, stove, and the net hatch Kiran cut.
- **SET-11 The breakfast deck and table.** The table is its own prop, for the Crown ending.
- **SET-12 The Palm.** Dock, queue of boats, bollards, tithe table, crane, room for the broadcast crowd.
- **SET-13 Plank bridge and market gate**, with the poster wall.
- **SET-14 The market** in the cupped hand.
- **SET-15 The market water steps** and Revati's mooring. Most of Chapter 2's first day happens here. It needs a clear sightline to the black ship.
- **SET-16 Mohan's slipway and the ledge.** The ledge runs from Revati's boat through the slipway to Dhruv's mooring, with no way round.
- **SET-17 The stone hand dive site.**
- **SET-18 The drowned office floor**, built to be reused.
- **SET-20 The drowned street and the avenue beneath** (the joy ride's race).
- **SET-22 The palace domes and the east hall** (the crate).
- **SET-23 The Gate outside**, with the fallen roof, the starred creature on the lintel, and Kiran's guide rope.
- **SET-24 The Gate halls** and the last hall with its broken back wall.
- **SET-25 The abyss floor and Ratnapuri**, lit once by the god.
- **SET-26 The descent column:** towers, domes, the dark, the Gate.
- **SET-27 Open water above the abyss** (dive site, spire site).
- **SET-28 The abyss rim ruins**, where the spire's clamps are bolted.
- **SET-30 The prologue plaza** and **SET-31 the machine.**
- **Optional:** SET-19, the tower's deeper floors and atrium (Ch 2).

### Modular kits

- SET-06 town buildings (stilt houses, tin roofs, ladders, rope bridges).
- SET-07 old hulls as harbours.
- SET-21 drowned modern towers.
- SET-29 the open sea and sky: no land, no other planets, the station as one steady light at night.
- Plus the dressing kits in Props, and the boat kit in Boats.

### Time of day (SET-32 to SET-39)

- **Dawn and early morning gold:** 1.1 to 1.4, 2.1, 2.12. The reference light for Jaladhi.
- **Mid to late morning:** 1.5 to 1.10, 2.2, and the joy ride (2.13).
- **Noon and afternoon:** 1.11 to 1.14, 2.3, 2.4, 2.14 to 2.16.
- **Late afternoon at the Palm:** 1.15, 1.19 (the man at the rail stays a silhouette).
- **The turn and sunset over the abyss:** 1.16, 1.20.
- **Dusk into night with lamps:** 1.21, 2.7.
- **Night inside by lamplight:** 1.22, 1.23, 2.9 to 2.11.
- **Night outside under the stars:** 1.24, 2.8 (lanterns unlit), 2.17 (lanterns lit).

### Dressing states (SET-40 to SET-44)

- **An ordinary day before the festival (Ch 1):** lanterns being strung and stacked, stages being hammered.
- **Festival day (Ch 2):** paper fish lanterns on every rail, paper-fish bunting between the kings' shoulders, fresh eyes on nearly every boat, a dais on the black ship.
- **After the Held Sea:** boats jumbled, torn bunting, lanterns on the water, the black ship's windows dark.
- **The house after the hunt:** ladder torn away, a rope in its place, landing swamped, a launch in the next house's pilings, a neighbour's landing two houses down.
- **The celebration:** lanterns lit, boats rafted with cooking fires, the band.

### Reused later

- **The drowned office floor (SET-18):** Chapter 10 repeats the same dive, same route.
- **The breakfast table (SET-11):** the Crown ending's last shot, carried up to the Chancellery.
- **The harbour and the Palm:** burning at night in Chapter 3 (houses on the crowns burning, a rope bridge falling, the harbour packed hull to hull, boats keel-up), and under blockade in Chapter 9.
- **The Gate and the spire:** Chapter 9, the spire repaired and rising from the abyss.
- **The stone hand:** people gather on it in Chapter 3; Chapter 10's dive.
- **The house and the town:** Chapter 10 and the endings.
- **Boats:** Kavi's and Gopal's boats upside down in Chapter 3; Revati's mast on fire.

---

## Characters

### What the tiers mean

- **Tier A:** a MetaHuman with captured face performance, for close-ups.
- **Tier B:** a MetaHuman with simpler faces driven by the voice, for mid shots.
- **Tier C:** crowds, helmets and distance. No face work.

Check early that MetaHuman can make a convincing nine-year-old. Varun has about 190 lines and many close-ups. If it can't, Varun and Tara need custom heads.

### Principals

- **Neela (CHR-01, tier A).** 34, small scar on her chin, hair cut at the jaw.
  - Dive skin (CHR-02): patched, salt-crusted, no helmet, hook-knife on her thigh; wet and dry.
  - Deck coat (CHR-03), in town.
  - Deep suit (CHR-04), Ch 1 Gate only: the odd lighter-grey left shoulder, Kiran's loose right glove, a helmet that fails its first seal, a lamp, a wrist gauge, Varun's grease-pencil crab inside the glass, a harness for the signal line.
  - Bound eyes (CHR-05), deep blue, from 2.5 on. The suit never changes.
  - Festival clothes: none in the script. See "Decisions".
- **Varun (CHR-06, tier A, child).** 9, wild curls, gap-toothed.
  - Dive skin and deck coat (CHR-07): too short at the wrists, knees patched with Neela's offcuts; the coat goes on inside out.
  - The emergency hood (CHR-08): far too big, air light green to amber to red.
  - States: wet, asleep, wrapped in Dhruv's blanket.
- **Bhairav (CHR-09, tier A).** Sea-black armour polished without a scratch, a long cloak heavy with seawater, the half-conch outside the armour, a long curved blade, face bare.
  - States: cloak off on the ship (1.15); no cloak in the hunt; at home with "sleeves rolled up" at the stove (2.9). What he wears under the armour isn't designed.
- **Vasundhara (CHR-10, tier A).** Plain high-collared white coat, collar closed all chapter so her half-conch is never seen. Large on the broadcast.
- **Shamsher (CHR-11, tier A).** Standard Mahanagar armour, mirrored visor.
  - A silhouette at the rail (1.15); visor down at the festival (2.3), never singled out; face lit by one lamp, visor up, in the hunt (2.8).
  - Seen only as a spear and a hum in Neela's flash (1.7).
- **Raja Ratnakar (CHR-12).** Tier B for Chapter 2: sea-blue armour refinished to look new, a deep-water cloak, read by silhouette and voice. He may need tier A for Chapter 6's memory.
- **Raja Girish (CHR-13).** A screen insert on the broadcast for now; a full MetaHuman by Chapter 8.
- **Kiran (CHR-14).** A one-second flash, and Mohan's painted board. His face isn't described anywhere yet.

### Named townsfolk

- **Revati (CHR-15, A):** her old dive suit cut down for shore work, a deck coat, a net-mending tool in the right glove.
- **Tara (CHR-16, A, child):** a child's dive skin, her cleanest on festival day. Not described in character-look.md.
- **Mohan (CHR-17, A):** a plain work suit with paint in every seam.
- **Kavi (CHR-18, A):** a cheap new dive skin, fins with painted eyes, a knife like Neela's.
  - One left glove, or both gloves in Chapter 2 if she gave him the wire. Coat soaked at night (1.21).
- **Dhruv (CHR-19, A):** a heavy rig with his crew's winch and air controls on his forearm.
- **Gopal (CHR-20, A):** no costume in the bible yet. The crab in his hair, or on his shoulder, in Chapter 2.
- **Jaya (CHR-21, B):** a deep suit older than Neela's, every piece from a different decade.
- **Jaya's brother (CHR-22, B):** big, quiet, always eating. A broken arm in one Chapter 2 branch.

### Small speaking roles (tier B)

- CHR-23 the salvage buyer (a scratch pick behind one ear).
- CHR-24 the rice seller.
- CHR-25 the ferry woman (her raft returns in 2.16).
- CHR-26 the trumpet player (a big man with a small trumpet) and the band.
- CHR-27 the old man: the tide board, the race judge and the fisherman are one person.
- CHR-28 Mohan's apprentice, about 12.
- CHR-29 the lantern girl (1.10, 2.5, 2.17).
- CHR-30 the town divers who speak.
- CHR-31 the tithe-counters and the herald.

### Crowds and soldiers (tier C)

- **CHR-32 Townsfolk:** light dive suits and deck coats, faces bare, no two repaired alike, plus the harbour's small scenes (a baby handed between boats, a man shaving).
- **CHR-33 Kids** in dive skins: jumpers, racers, lantern folders, the kids' boat.
- **CHR-34 The king's guard:** sea-blue lacquered armour, closed helmets, spears.
- **CHR-35 Mahanagar soldiers:** white and gold, seamless, mirrored visors.
- **CHR-36 Hunters** (2.8): whether they look different from soldiers is undecided.
- **CHR-37 Hired divers** at the spire (2.15, 2.16).

### The prologue cast

- **CHR-38 The girl**, about 7, thin as a reed. She is the first of the Listeners, Kamala's ancestors (rulebook).
- **CHR-39 The woman on the platform**, open hand, then lowering it.
- **CHR-40 The god-king**, red eyes, and his engineers.
- **CHR-41 The hungry crowd.**
- How people dressed in Mahanagar a thousand years ago isn't designed. See "Decisions".

---

## Creatures

- **CRE-01 The sea god (hero).** A creature of living light lying along the abyss floor.
  - So long the player stops waiting for its end. Its sides are patterned like constellations.
  - When it lifts its head, the 200 m Gate is "a doorway in front of a whale".
  - Light runs along it like coastal lamps at dusk. A ripple runs down its whole length when Varun laughs.
  - Its body plan isn't designed. The Gate's lintel carving (a long starred shape with children riding it) has to match it.
- **CRE-02 Its eye.** Wider than the Gate's arch. It reads as darkness until it moves, then the pupil narrows like a cat's.
- **CRE-03 The fire bird** (prologue). Wings wider than the city; it burns the districts and saves the girl. It returns in Chapter 12.
- **CRE-04 Fish schools:** through the office, parting round Varun's hand, turning "like weather" inside the Held Sea wall.
- **CRE-05 Gopal's crab, "partner".** It counts to "nearly" three with claw clicks, sits on a crate lid, and clamps in Gopal's hair. It bit Neela once.
- **CRE-06 Gulls**, including frozen in the air during the stillness.

---

## Boats and vehicles

Sizes aren't in the scripts (see "Decisions").

- **BOAT-01 Gopal's skiff.** The player's boat in Chapter 1, rented for two fish a day.
  - Smug eyes on the bow (Gopal asked for friendly ones).
  - An outboard older than Neela that coughs and dies.
  - A floorboard she can lift to hide a piece.
- **BOAT-02 Kavi's "surprised boat".** A little rowboat with one eye higher than the other.
  - A lantern on its bow in Chapter 2; a lamp on a pole at night.
  - It must read upside down in Chapter 3.
- **BOAT-03 Revati's boat.** A broad old working boat with a mast and nets heaped everywhere.
  - A net locker at the stern, and a roof you can watch the race from (2.2).
  - A cracked mast step, and the memorial rope on the mast.
- **BOAT-04 Dhruv's winch boat.** The biggest working boat in town: a winch arm over the side, a tiller, a skiff towing behind on the way north.
- **BOAT-05 The cargo carrier.** A heavy yellow cage with a slow yellow beacon and new ballast plates underneath.
  - At the top, a padded dry box with outside clamps.
  - The emergency hood clips inside its lid.
  - A flood valve, and an inside release lever (with an outside test ring) that throws the clamps.
- **BOAT-06 Gopal's striped fish boat.** A striped awning, crates (Varun hides in the third), the crab bucket. Keel-up in Chapter 3.
- **BOAT-07 Mohan's work punt.**
- **BOAT-08 The king's black ship.** Pennants, a dais on the bow, the king's lit cabin windows, a deck where Bhairav carves, and a bell that tolls for the dead king. It settles on the bottom in the drawdown.
- **BOAT-09 The white Mahanagar ship.** A ramp and crane, crates stamped "Spire works", a rail, a flank that becomes a screen, and a glow at night.
- **BOAT-10 Mahanagar tenders**, two with net launchers on their bows.
- **BOAT-11 The hunters' two launches** and Shamsher's smaller boat.
- **BOAT-12 Vasundhara's hired rowing boat.**
- **BOAT-13 Bhairav's launch:** the dead king's, fast, big enough for eight.
- **BOAT-14 The ferry raft**, plus a broken-up version and one patched with a door.
- **BOAT-15 The spire's anchor platform**, moored to a tower stump. It folds over, with four people trapped in an air pocket under it.
- **BOAT-16 The Silence spire.** White and gold, its top 100 m up.
  - It falls from the sky as white fire, charges with a climbing light, is dragged half-sunk, and sinks top last.
- **BOAT-17 The spire's buoys, lines and clamps.** Three red service buoys with big release shackles; each line runs on down to a clamp in the rim ruins.
- **BOAT-18 The town boat kit:** the press of boats, search boats with lamps, the kids' boat, the boat Ratnakar flips, rafted boats with fires.
- **BOAT-19 The painted eyes:** matched new pairs, Gopal's smug pair, Kavi's surprised pair, the apprentice's mismatched ones, fins with eyes.

---

## Props

### Hero and interactive props, by place

- **The dive (1.1):**
  - PROP-01 Kiran's hook-knife.
  - PROP-02 copper coils with marks (this morning's bright wave, seven dull ones, other divers' hook and two crosses).
  - PROP-03 the drowned-age wire.
  - PROP-04 the rope line.
  - PROP-05 the slab, two air tanks and the pipe.
  - PROP-06 office dressing (the etched glass walls, the notice and the child's drawing are optional looks).
  - PROP-07 the catch bag.
- **The house:**
  - PROP-08 the bucket. PROP-09 the reed straw.
  - PROP-10 the roof-beam breath marks (a K, a fresh scratch above it).
  - PROP-11 the painted board of Kiran.
  - PROP-12 the NAMES FOR OUR BOAT wall.
  - PROP-13 the shelf (a stone with a hole, a bent spoon, a toy boat, a thimble).
  - PROP-14 the helmet on the bench and Kiran's cracked fins.
  - PROP-15 the house kit (hammock, mat, stove, pot, bowls, oil lamp, towel).
- **The Palm:**
  - PROP-16 the tithe table, scales and ledgers.
  - PROP-17 "Spire works" crates and the station's mark.
  - PROP-18 the half-conch.
  - PROP-19 the wooden fish in stages: a blank piece of driftwood (1.15), half-carved (1.19), further on through Chapter 2 with a growing pile of shavings, still being carved at the celebration (2.17). He gives it to Varun in Chapter 4.
  - PROP-20 the spyglass. PROP-21 Shamsher's capture spear. PROP-22 the guard's spears.
- **The market:**
  - PROP-23 the posters (the Chancellor; the reward for Pallav, alive) and the whitewashed NOT ONE COIL.
  - PROP-24 the white notes.
  - PROP-25 Gopal's stall. PROP-26 the salvage buyer's stall. PROP-27 food and stalls.
  - PROP-28 the tide board.
  - PROP-29 the paper fish lanterns (folded, the "sock", lit, Varun's sideways one, the bunting).
  - PROP-30 the band's instruments. PROP-31 the divers' table.
- **Revati's boat:**
  - PROP-32 nets, needle and shuttle.
  - PROP-33 the memorial rope; Kiran's knot is the third.
  - PROP-34 the blue medicine tin with the station's mark.
- **The slipway and Dhruv's boat:**
  - PROP-35 Mohan's paint kit and the apprentice's planks.
  - PROP-36 Kavi's gear, laid out like Neela's.
  - PROP-37 the emergency hood.
  - PROP-38 the winch, cable and signal line.
- **The Gate:**
  - PROP-39 the crab drawn inside her helmet.
  - PROP-40 the copper spool and altar.
  - PROP-41 the falling carved beams.
  - PROP-42 Kiran's guide rope (optional).
  - PROP-43 the lost lamp (optional).
- **Chapter 2:**
  - PROP-44 the sweets in white-and-gold paper.
  - PROP-45 the weighted capture nets.
  - PROP-46 the hunter's short heavy weapon.
  - PROP-47 the crate of copper.
  - PROP-48 Gopal's tin cup with GOPAL scratched on it (optional).

### Dressing kits

- PROP-49 marine growth: coral, weed, barnacles, salt crust.
- PROP-50 town dressing: washing, nets, rope, tin, salvage, lamps.
- PROP-51 Gate carvings: sea kings, sea creatures, sleeping faces, the procession, the starred creature.

---

## Effects

### Water, light and diving (Chapter 1)

- FX-01 the ocean surface.
- FX-02 the underwater look: caustics, light shafts, and gold to green to blue to black with depth.
- FX-03 current specks. FX-04 silt clouds, and silt drifting the wrong way.
- FX-05 bubbles. FX-06 trapped air spreading under the slab "like a flattened mirror".
- FX-07 the Gate's breathing water, on a 20-second cycle.
- FX-08 gear lights: helmet lamp, seal light, hood light, carrier beacon.
- FX-52 running out of air.

### The sea god (Chapter 1)

- FX-09 the eye reveal.
- FX-10 the god's light running along its body, the constellations, the ripple, the one glance of the city.
- FX-11 the water lifting the beam with nothing touching it.
- FX-12 the thread of light carrying back the straw.
- FX-13 the column of calm light.
- FX-14 the glass-flat circle at the surface.
- FX-15 the sea holding her hand (and tugging it twice in 2.17).

### Festival, fire and memory

- FX-16 lanterns lighting and rising in their hundreds.
- FX-17 smoke and cooking fires.
- FX-18 to FX-20 the prologue's fire, red sky, glowing cracks, beam and chains of light.
- FX-21 the Kiran flash.
- FX-49 lamps on night water.
- FX-50 the ship-flank broadcast.
- FX-51 wet skin and a dripping cloak.

### The Choosing (Chapter 2)

- FX-22 the Standing Tide ring.
- FX-23 the stillness, then colour flooding back brighter.
- FX-24 the sea rising round Neela.
- FX-25 the drawdown round the black ship.
- FX-26 the Held Sea wall: it rises at the horizon until there is no horizon. A drowned tower shows through its thin near shoulder, its far face is opaque, fish turn inside it, and its light paints the town blue.

### The two hands (Chapter 2)

- **FX-27 Asking:** rings pulse once, twice, and the sea answers on the third, bright and alive.
- **FX-28 Commanding:** instant and twice as big, the water flat, glassy and silent.
- The difference shows in the water, never as a punishment.

### Riding the sea

- FX-29 surge. FX-30 dive. FX-31 leap and plume. FX-32 ramp and arch.
- FX-33 lift a boat. FX-34 the fountain through the third king's fingers.
- FX-35 currents that tow. FX-36 the sea's small kindnesses (the straw coming back, Kavi's curl, Gopal's cup, a wave tapping her ankle).

### The hunt, the crate, the spire, the rescue

- FX-37 the hunt's swells, faint, then far too big, then late.
- FX-38 the sea's playful no at the palace door. It must look like play, never stillness.
- FX-39 the spire falling as white fire. FX-40 its climbing light.
- FX-41 the grey dead ring. Grey only inside the ring: a silenced world is still, not grey (rulebook).
- FX-42 the water pressing against her legs.
- FX-43 the water wall against the nets. FX-44 clamps torn out.
- FX-45 the drag and the sinking. FX-46 the inrush and the whirl.
- FX-47 the platform fold and air pocket. FX-48 the raft in the whirl.

---

## Gameplay systems (C++)

What exists today: `UHeartStateSubsystem` holds Trust and Fear and logs choices (`RecordChoice`, `GetChoice`). Nothing reads the Ink commands yet, and nothing saves.

### Story plumbing (prologue, 1 and 2)

- SYS-01 check Inkpot builds on Unreal 5.9 (its notes list 5.7 and 5.8). Everything below depends on it.
- SYS-02 the Ink runner, with the barks file as a second story.
- SYS-03 the command dispatcher for `scene`, `control`, `do`, `start`, `stop`, `reach`, `wait`, `cue`, `roam` and `stretch`. Unknown ids log a warning, so a greybox can run on stubs.
- SYS-04 the line player: subtitles, voice, `# how`, `# inner`, and `# count` lines held until Neela's count gets there.
- SYS-05 choices, hidden `@` choices, `# timer`, and `# until` choices that stay up while she rows.
- SYS-06 the decision-timer setting (normal, extended, paused). A paused choice also pauses breath and Kavi's six seconds.
- SYS-07 the choice log: watch `chNN_` variables, record them with the chapter number, copy them back on load.
- SYS-08 the sea's counts and Heart sync (Ch 2 only).
- SYS-09 save and load mid-scene.
- SYS-10 the scene and level manager (42 scene ids).
- SYS-11 control modes (full, none, look-only) and camera rules.
- SYS-23 to SYS-25 roam areas, reach markers, contextual prompts with `auto=` and `nudge=`.
- SYS-26 the small actions library. SYS-36 barks.
- SYS-44 the time-of-day and dressing controller.
- SYS-45 to SYS-48 audio states, rumble, chapter flow, debug tools.

### Diving (Chapter 1, and the palace in Chapter 2)

- SYS-12 swimming.
- SYS-13 free-dive breath by count. No meter: the count is breath spent, faster when working, and her voice and taps tell you when she's close. An option shows the number.
- SYS-14 the current field, including the Gate's breathing halls.
- SYS-15 the deep-suit air gauge, and the hood's air.
- SYS-16 suit sealing. SYS-17 the buoyancy puzzle. SYS-18 hold-to-do actions.
- SYS-19 the wave-mark gesture.
- SYS-27 hold and mash, and the long hand hold.
- SYS-29 the carrier check. SYS-30 the winch and signal line.

### Town life (Chapter 1, some Chapter 2)

- SYS-20 rowing. SYS-21 the engine that won't start.
- SYS-22 walk and talk.
- SYS-28 net mending. SYS-31 lantern folding and release.
- SYS-32 the kneel.
- SYS-33 the Varun companion. SYS-34 carrying and catching him.
- SYS-35 crowds and harbour traffic.

### The sea (Chapter 2)

- SYS-37 the sea button: a held press asks; a tap and a fresh press commands (live only from 2.11); a pressure shortcut and toggle mode; the rules that clear a half-made command.
- SYS-38 power states per scene and targets (the weak first night, the Held Sea that can't drown the town, the crate the sea declines).
- SYS-39 riding the sea.
- SYS-40 lowering the Held Sea.
- SYS-41 the spire encounter. SYS-42 the rescue chosen by doing.
- SYS-43 boat physics and set-piece water.
- SYS-08 the sea's counts, from the story plumbing above.

The tests in the Chapter 2 script's "Before locking the controls" need the debug tools (SYS-48) and the counts (SYS-08) working first.

---

## Animation and performance

- **Motion capture, body:**
  - ANIM-01 swimming and diving. ANIM-02 the deep suit.
  - ANIM-03 rowing. ANIM-04 climbing ladders. ANIM-05 kneeling.
  - ANIM-06 carrying a child: needs an adult and a child performer together.
  - ANIM-07 hand work. ANIM-08 home life.
  - ANIM-11 the hunt (stunt).
  - ANIM-12 Bhairav. ANIM-13 Varun (a child performer). ANIM-14 Vasundhara.
  - ANIM-15 Ratnakar's death, blocked so Chapter 6 can show the blade inside the same action.
  - ANIM-16 townsfolk. ANIM-17 crowds. ANIM-22 the prologue.
- **Hand animation:**
  - ANIM-10 the open hand and closing fist: the game's whole language.
  - ANIM-18 the divers' sign and the wrist taps.
  - ANIM-19 the crab. ANIM-20 the sea god. ANIM-21 the fire bird.
- **ANIM-09 Riding the sea needs designing first.** The scripts never say what her body does on a surge. It's the joy ride, "the most important eight minutes".
- **Faces:**
  - ANIM-23 captured from phone video on the cloud machine, for the held close-ups (listed in the CSV).
  - ANIM-24 voice-driven lip sync for everyone in mid shot.

---

## Audio

### Music

- MUS-01 **the five-note theme:** lone flute over the title; strings and flute once when the town comes into view; inside the sea god's warm song.
- MUS-02 **Jaladhi's theme:** low flute and a whale-like pad. Versions for the dive, the rise (full choir), the hand at night, and the joy ride (full orchestra).
- MUS-03 **the sea god's song:** one long low wordless voice, landing exactly as the eye moves.
- MUS-04 **the prologue score:** heartbeat, a choir as the chains catch, a falling bass note, a choir that sounds slightly wrong.
- MUS-05 **the lullaby,** only ever hummed by Shamsher. Its melody must take a sung next line from Rani Kesar in Chapter 5.
- MUS-06 **the haul song,** sung flat by Neela, worse by Kavi.
- MUS-07 **the festival band tune** with its missed high note. It's finally hit at night (1.21), and played whole at the celebration.
- MUS-08 the dunk's flute figure and the descent's low strings.
- MUS-09 the command layer: drums and wind instead of the song.
- MUS-10 the spire drag: low brass and drums.
- MUS-11 **the deliberate silences:** most of Chapter 1, four minutes at the Gate before the eye, never a cue on Kavi, the stillness as a hard cut, the hunt, the broadcast, and nothing from Mahanagar in the last scene.

### Sound effects (by family)

- Underwater and breath (SFX-01), inside the helmet (02), the Gate's pitchless pressure (03).
- Harbour beds by time of day (04), boats and machinery (05).
- The horn, the herald, the race drum, the black ship's bell (06).
- The Palm (07); the market and the crab's click, which gets its own sample (08); home (09); the prologue (10).
- The ask (11) and the command (12).
- The Choosing (13), with the cut to nothing.
- The hunt (14). The spire (15).
- Riding (16), the palace door (17), paper lanterns (18).
- The sea's hum as Varun hears it (19): unpitched, never a note.
- Voice processing (20): the king's voice carried by the water "with a slight wet shimmer", the broadcast, helmets.

### Voice

Line counts from the scripts (all branches):

| Character | Ch 1 | Ch 2 |
| --- | --- | --- |
| Neela | ~135 | 57 |
| Varun | ~110 | 79 |
| Bhairav | 2 | 37 |
| Vasundhara | – | 37 |
| Kavi | ~28 | 12 |
| Revati | ~23 | 12 |
| Dhruv | ~23 | 10 |
| Mohan | ~13 | 3 |
| Gopal | ~12 | 6 |
| Tara | ~12 | 8 |
| Jaya and brother | ~6 | 6 |
| Ratnakar | – | 7 |
| Shamsher | hum only | 7 + hum |
| Girish | – | 1 |
| Everyone else | ~45 | 16 |

- Chapter 1's "everyone else" includes the prologue's three lines (VO-18).
- **On top:** about 30 barks in Chapter 1 and 25 in Chapter 2 (VO-19, VO-20), about 60 breath counts and efforts for Neela (VO-02), the songs, and crowd walla (VO-21).
- **Casting notes from the scripts:** "cast a real child" for Varun; Neela needs "a voice that can sing and isn't bothering".
- **VO-22 scratch voice** for every line comes first, so the greybox plays at the right pace.

---

## UI

- UI-01 the title and place cards. UI-02 chapter cards ("Chapter 1: Still Water. Jaladhi." in the bubbles).
- UI-03 prompts in the player's own buttons, including the show-once lessons for the sea.
- UI-04 choices: no numbers, no visible countdown. "Remain standing" and "Say nothing" appear as text when timers are paused. Nothing says a choice will be remembered.
- UI-05 the lamplight ring, the big choice's only timer.
- UI-06 the air ring at the screen's edge.
- UI-07 the breath number (accessibility).
- UI-08 subtitles. UI-09 accessibility settings. UI-10 menus.
- UI-11 the only marker in either chapter: where Dhruv's hail came from.
- UI-12 in-world readouts (Dhruv's forearm, seal light, wrist gauge, hood light). UI-13 button icons.
- No meters on screen, ever: Trust and Fear stay hidden.

---

## Reference brief for Astra

### Rules every image must keep

- **No land on Jaladhi.** The town clings to the heads, shoulders and raised hands of three 300 m kings standing in the sea. Old ship hulls are the harbours. Rope bridges join the kings.
- **Full-bodied kings standing in the sea,** not heads resting on rocks or the sea floor.
- **Giant statues and golden light only on Jaladhi.** No other planets in Jaladhi's sky. The prompt behind the owner's favourite Jaladhi image asked for two planets; leave them out.
- **Jaladhi's camera** is high, looking down into clear turquoise water. Underwater feels like Avatar's (clear, sunlit, alive) without copying its designs.
- **Deeper is older:** modern drowned towers near the surface, palace domes below, the first kings' Gate at the bottom.
- **The lanterns are folded paper fish.**
- **The Held Sea** is a wall of water rising at the horizon behind the kings until there is no horizon. Its far face is immense and opaque, and a drowned tower shows through its thin near shoulder.
- **Invent from how people live** (salvage, repairs, boats with eyes), rather than copying one real place.
- **Grandeur comes from what the gods did,** never from story symbols on screen.
- **Costumes:**
  - Technology that shows the life lived, covered from neck to wrists and ankles.
  - Faces bare at home. Light only where it does a job.
  - Not Indian in look; nothing from today; nothing medieval. Workers are not commandos.
- **The water itself:** asking makes bright, alive water; commanding makes glassy, flat, silent water. The sea's no looks like play. Grey appears only inside a charging spire's ring.

### First batch: needed to start the blockout and look development

1. **Jaladhi from above.** The three kings and the town, full height, at golden morning, looking down into the sea. It must show the waterline, the Palm at sea level, the cupped market hand, the house under the first king's elbow, the third king's raised hand, and the drowned towers to the north.
2. **The harbour at water level.** From a rowing skiff: the channel's stone shoulders, the first king's face rising with houses on its crown and smoke from one ear, then the harbour full of boats.
3. **The middle king's hands.** The Palm with both ships alongside and the tithe table; the market packed inside the cupped hand, the fingers curling up round it; the water steps with Revati's boat. Two or three angles.
4. **Neela's house and deck.** Outside from the water; inside by day and by one oil lamp; the low deck and table at night under the kings.
5. **The stone hand and the drowned office.** Above and below the water at dawn. The office with bars of light, fish and silt.
6. **The descent and the Gate.** A side section through the towers, the domes and the dark, then the 200 m Gate lit one carved face at a time by a single lamp, with a diver for scale.
7. **The Gate's last hall.** From behind a diver: the altar, the spool, the blue shaft from the broken roof, the broken back wall onto black. A dark eye must be able to hide in that black.
8. **The sea god and its eye.** Body plan and size against the Gate. One creature, not ribbons. The eye as darkness, then moving.
9. **Riding the sea.** Neela on a surge with Varun on her back, in the harbour among the kings. This decides how the joy ride looks and animates.
10. **Dhruv's winch boat and the yellow carrier.** The dry box open, showing the hood clip, the flood valve and the release.

### Second batch

- Neela: dive skin, deck coat, deep suit, Bound eyes (from the test prompt in character-look.md). Varun: dive skin, and in the hood.
- Bhairav, Vasundhara, Shamsher, Ratnakar.
- The townsfolk line-up: Revati, Mohan, Kavi, Dhruv, Gopal, Tara, Jaya. A crowd costume sheet.
- The king's guard and Mahanagar soldiers.
- A boat sheet with the painted-eye styles: the skiff, the surprised boat, Revati's boat, the fish boat, the black ship, the white ship, tenders, Bhairav's launch.
- Festival day dressing, and the Standing Tide ring.
- The Held Sea wall, from the steps.
- The spire, its buoys, the platform and the grey ring beside living water.
- The drowned street and the avenue below it. The palace east hall.
- A hero props sheet (hook-knife, conch, wooden fish stages, a coil with the wave, the memorial rope, the medicine tin, a sweet, a white note). Gopal's crab.

### Later

- The prologue: the plaza, the machine, the fire bird, the crowd.
- Ratnapuri's glimpse.
- Girish on the broadcast.
- Kiran's face (the painted board, the flash).
- Pallav's face for the poster, matching his Chapter 5 design.
- Night looks: search lamps, the hunt, the celebration.
- The posters and Mahanagar's graphics.
- Chapter 3's burning harbour, as a reuse check.

---

## Build order

### Step 0: before the blockout

- Settle the waterline, the map, the depths and the boat sizes (Decisions 1 to 4).
- Check that Inkpot builds on Unreal 5.9.

### Step 1: greybox at true scale

**In Blender, now, from the scripts.** Claude can write these as Blender Python and save them in `Scripts/`:
- The three kings as simple posed figures, 300 m tall, with a waterline plane to slide.
- The stone hand, the leaning tower, and the office about 12 m down, at playable scale.
- Neela's house, ladders and deck, at human scale.
- The Palm, the cupped hand, the water steps, the slipway and the ledge, as one walkable route.
- The descent column, the 200 m Gate and its halls.
- The spire (100 m above water), three buoys, the platform and the rim ruins.
- Proxy boats, once sizes are chosen.
- A Held Sea card, seen from the steps.

**In Unreal** (the owner's PC):
- Import the blockouts, set sea level, and lay out one level per place.
- Map the 42 scene ids, and put mannequins in for Neela and Varun.
- Tune swim, row and ride speeds against the script's timings: the channel row is about 2 minutes, the descent about 2 minutes, and air runs out in the halls after about 3½ minutes.

**In C++, alongside:**
- First the runner, dispatcher, line player, choices and control modes, so both chapters play start to end with stubs and scratch voice.
- Then breath and swimming, rowing, the carrier and air, the sea button and riding, the spire, the rescue, the choice log, the counts and saving.

### Step 2: look development

- The ocean and underwater, golden morning, the ask and command water, the Held Sea, the Gate lamp, the eye.
- The look test proposed in plan.md: the underwater shallows with Neela (still awaiting the owner's answer).
- Draft on the PC. Capture at high quality on the cloud machine.

### Step 3: hero assets (Blender, then Unreal)

- The kings' sculpt and the Gate (Nanite).
- The house, the skiff, the winch boat and carrier, Revati's boat, Kavi's boat, both ships, the spire.
- Then the kits.

### Step 4: characters (the cloud machine)

- MetaHumans: Neela and Varun first, then Bhairav, Vasundhara and Shamsher, then the townsfolk.
- Costumes in Blender.
- Motion capture, and face capture from phone video.

### Step 5: audio

- Write the three themes, the lullaby, the haul song and the band tune first. Key moments are timed to them (the eye moving, the trumpet player's inhale), and the songs are recorded with the voices.
- Then sound effects, casting and voice.

### Step 6: the prologue

- A self-contained cinematic. It can run in parallel later, and it feeds Astra's trailer.

---

## Decisions and gaps

### Blocking the blockout

1. **The waterline on the kings, and each king's pose.**
   - The scripts need four things to work together in one layout:
     - the Palm flat at sea level;
     - the cupped market hand raised, with its wrist at the water and steps down to it;
     - Neela's stilt house in the water below the first king's elbow;
     - a raised third hand high enough to launch from.
   - The shoulders "rise out of the water like cliffs" (1.3). But the same scene's camera note sees "the kings' shoulders and drowned streets going down into blue" under the water. That probably means their bodies below the waterline. Confirm.
2. **The map.** Only directions are written. Distances aren't: the stone hand is "a short row", the towers are north, and the abyss is "far to the north". The script's timings (about 2 minutes rowing the channel, about 2 minutes descending) can size them.
3. **Depths.**
   - The black ship "settles on the bottom" in the drawdown, so the harbour must be shallow near the Palm.
   - The racers' street must be reachable on one breath, with the avenue deeper.
   - The abyss under the Gate has no depth.
4. **Boat sizes.** The scripts give looks, not sizes. Bhairav's launch must carry eight. Revati's boat has a roof.
5. **How Neela rides the sea.** Her body on a surge isn't described. It blocks the joy ride's greybox and animation.
6. **"Second king"** in 1.3, 1.10 and 1.21 seems to mean the middle king. Confirm.

### Blocking look and characters

7. **MetaHuman children:** Varun, Tara, the prologue girl, the lantern girl, the kids.
8. **Costumes the bible doesn't describe yet:**
   - Gopal, Tara, Jaya and her brother, the small roles.
   - The tithe-counters and herald. Ratnakar has only one line of description, in the script.
   - Whether hunters differ from soldiers.
   - Bhairav at home.
   - Kiran's face.
   - The whole prologue cast. Decided 20 December: the same rules apply; see "The prologue" in `bible/character-look.md`.
9. **Festival clothes.** The script only says kids wear their cleanest dive skins. Is that all, or do adults change too?
10. **The sea god's body plan and size**, and the lintel carving that matches it. **The fire bird's design.**
11. **Writing on props.** The scripts write posters, notices, stencils, the boat-names wall and Gopal's cup in English. Decide whether props show English or an in-world script.
12. **Mahanagar's graphics:** the station's mark, the white notes, the posters. Pallav's face on the poster must match his Chapter 5 look.
13. **Voice.** Text-to-speech (Sarvam's Bulbul, in the handover, has no emotion control) or actors? The scripts ask for a real child and a Neela who can sing.

### Smaller

14. **The spire's full length** (most of it is under water), for sinking it.
15. **The stone hand.** Whose hand it was is left open. It only matters for the sculpt.
16. **What the code doesn't do yet:** read Ink commands, watch `chNN_` variables, or save. Those are SYS-03, SYS-07 and SYS-09.

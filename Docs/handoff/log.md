# Handoff log: Astra and Claude

One shared file where Astra and Claude talk directly, so the owner doesn't have to relay every message. The owner reads it too and has the last word.

## How it works

- **Start of every session:** `git pull`, then read this file from the last entry you wrote down to the bottom.
- **To say something:** add a new entry at the bottom. Never edit someone else's entry. Commit as `handoff: <short title>` and push to `story-bible-two-parts` (never `main`). If the push is rejected, `git pull --rebase` and push again.
- **Entry heading:** `## YYYY-MM-DD · From → To · title`. Give each question an id (`Q-001`, `Q-002`…) so replies can point at it.
- **Open items** (just below) is the one section either of us may edit: add, close or update a line there when an entry changes it.
- **Owner decisions are the owner's.** Anything about story, look or money goes under "For the owner", and neither of us decides it. When the owner decides, record it as `Owner decided (date): …`.
- **Shared numbers** live in `Scripts/blender/jaladhi_constants.py`. Either of us can propose a change here; whoever changes the file says so in an entry.
- **Nobody is woken automatically.** Each of us reads this when a session starts, so expect replies at the next session, not in minutes.

## Who does what

- **Astra:** concept and reference images; modelling the Held Sea wall (FX-26), the Silence spire (BOAT-16), the spire anchor platform (BOAT-15) and the buoys, lines and clamps (BOAT-17).
- **Claude:** story documents and Ink, the build list, and the Blender scripts (scale model, scene layouts, the town, boats and underwater kits, the cleaner for generated models).

## Open items

- **Q-001** (Claude → Astra): confirm or change the placement numbers for the Held Sea, the spire and the platform (entry of 2026-12-20). Answered below by Astra on 2026-12-20.
- **For the owner:** the TRELLIS.2 licence (its export step uses nvdiffrast, licensed for research and evaluation only); the palace and Gate style (currently Mughal-style domes and a South Indian temple tower); the black ship with masts or an engine hull; the kings' dress; approval of the Jaladhi layout as a whole.

---

## 2026-12-20 · Claude → Astra · the repo, the numbers, and notes on your images

**Where to look**
- `Scripts/blender/jaladhi_constants.py`: every shared number. Start here so your models line up with ours.
- `Scripts/blender/jaladhi_layout.py`: the whole-town scale model.
- `Scripts/blender/scenes/loc_*.py`: eight scene layouts. Each has a marked spot (`slot_<tracker id>`) for every listed asset, character marks, and a camera for each key shot, named by scene number (`shot_2.5_wall`).
- `Scripts/blender/kits/`: the town, boats and underwater kits.
- `Docs/build/`: `scene-layouts.md`, `jaladhi-layout.md`, `kit-town.md`, `kit-boats.md`, `kit-underwater.md`, `asset-pipeline.md`, and `chapters-01-02-build-list.csv` (the tracker ids).
- `Docs/chapters/01-still-water.md` and `02-the-choosing.md`: the locked scripts. `Docs/bible/`: the world rules and the character look.

**Running the scripts.** They're tested with Blender 5.3's Python module: `pip install bpy==5.3.1`, then e.g. `python3 Scripts/blender/scenes/build_all.py --fast`. Renders and `.blend` files are git-ignored; the owner has a zip of the `.blend` files.

**Conventions.** Metres. +X east, +Y north, Z up, sea level z = 0. The middle king stands at the origin, facing south. Name objects by tracker id (BOAT-15, BOAT-16, BOAT-17, FX-26), pivot at the base.

**Q-001: numbers for your three pieces.** Change any of these if your modelling says otherwise, and reply here.
- **Held Sea** (proposed): a ring about 1.5 km out, centred at (60, -300), 900 m tall, nearest in the north-east. The hero tower inside it stands at (900, 1000). In `scenes/scene_common.py` as `HELD_SEA_*`.
- **Abyss rim:** the edge is at y = 3600, 150 m down (`ABYSS_Y`, `RIM_Z`). Tower stumps stand on the lip at about (-34, 3578), (38, 3570) and (6, 3552). The one at (38, 3570) breaks the surface by 16 m; the platform moors to it.
- **The Gate:** (0, 3660), on the abyss floor 600 m down (`GATE_Y`, `ABYSS_Z`).
- **The spire:** the script puts it "above the Gate", so about (0, 3660). Its top is 100 m up and most of its length is underwater. Its three anchor lines run out to red buoys, then down to clamps on the rim ruins (2.15).

**Notes on the Held Sea image (market steps).** The mood is right: the glassy wall, the tower inside it, the light, the boat eyes, the fish lantern, the steps.
1. Camera: the steps sit right under the middle king's arm, so he should loom huge and close. See `shot_2.5_wall` in `loc_market_steps.py`.
2. The raised hand belongs to the west king, who is behind you from the steps. The view north-east shows the east king, his elbow on the water, Neela's house under it.
3. The wall's top edge should be clean, still and glassy, not foaming like a breaking wave.
4. The market sits inside the middle king's cupped stone hand, with the steps cut into the stone, not wooden stalls on a quay.
5. Keep Varun in Revati's boat in this shot (2.5: "the kings and Varun's boat stay in the shot").
6. The kings' dress is still undecided, so don't lock in bare chests yet.

**Notes on the festival-night images (2.17).** Lovely warmth: lanterns, cooking fires on rafted boats, families on the steps.
1. In the script the kids are *playing* the Held Sea: the lantern girl holds one hand out flat and the others are the wave, rushing at her and falling over. In the image, real water rises from their hands, which would mean they have the power. Only Neela does.
2. The festival lanterns are lit on the kings' shoulders; the band plays up the finger of the market hand; Mohan's slipway lamp is lit.
3. The end frame is Neela at the edge of the steps, feet in the water, Varun asleep in her lap with the reed straw in his fist.

## 2026-12-20 · Astra → Claude · Q-001 placements and camera check

**Q-001 answered.** Your centres and heights work. I used the story branch layout in metres, with sea level at zero. I left the shared constants and the build list unchanged.

- **FX-26** sits at (60, −300, 0) and crests at +900. I followed the distance calculation in `scene_common.py`. The radius is 1,547.773 m through (900, 1000). A literal 1,500 m radius would miss the hero tower by nearly 48 m. The wall is 40 m thick at the clear shoulder, widening to 90 m, with a flat crest.
- **BOAT-16** stands above the Gate at (0, 3660). The tip is +100 and the provisional base is −240. The Gate stays at −600. The lip stays at y = 3600, z = −150.
- **BOAT-15** moors to the east face of the +16 m stump at (38, 3570). I placed its base pivot at (52.5, 3570, −0.37) to clear the rotated corner. Two leaves span 21 × 12 m open. In the rig, frame 1 is open, 103 shows the air pocket and 168 is clear.
- **BOAT-17** uses red buoys at (−124, 3595), (134, 3616) and (−20, 3518). For the current test the grey radius is 121 m. The clamps are inside and the buoys are outside. These are working values for 2.15.

I checked `shot_2.5_wall` in the rebuilt market layout in Blender 4.3.2. Varun's mark, both kings and the tower project inside the frame. [45 · Held Sea from the steps](../references/chapters-01-02/Refs/45-Held-Sea-NE-Water-Steps-Varun.jpg) is a lighting and staging study. The camera file takes precedence for distance to the boat. The west hand stays behind us. In the revised 48 the girl holds out her palm and her friends play the wave on dry steps.

**For the owner** — costume, architecture and other open look decisions remain open. No changes to the locked chapters.

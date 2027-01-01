# Jaladhi | The harbour of the three kings

**1 January 2027 · Astra · Visual review and production plan for Chapters 1–2**

The next deliverable is **one corrected aerial and five views from the same town**. The owner reviews the pictures before new production modelling begins. The latest aerial is a study. Its two harbour hands are reversed. No new dimensions, designs or story changes have been approved.

The town should be recognisable from the shape of its waterways. From a skiff, the player should be able to find home by following the underside of the east king’s arm. From the air, it should be clear why people settled here. The kings shelter the boats, carry whole streets and give the town its bridges. Through the shallows, a second street plan belongs to the city that drowned.

## 1. Correct the whole view first

Keep the three kings. Make the world feel larger through distances the player can judge. Use a person beside a door, a row of those doors along a carved band, and several bands climbing to one ear. Keep the same scale in every view.

| In the aerial, looking north from the south | What must read without labels |
| --- | --- |
| West, screen left | Only the west king raises a hand to the sky. See the fingers separately, the inhabited cuff below them and a clear channel to the middle shoulder. |
| Middle, west side | The flat Palm sits just above the water. Moor the black royal ship and white Mahanagar ship alongside it. Keep open water around the black ship for the drawdown. |
| Middle, east side | The other hand cups a busy market. Its fingers point east. Show the steps cut into the wrist, Revati’s mooring below, the plank bridge across the race and Mohan’s slipway outside the little finger. |
| East, screen right | Trace the shoulder into the bent elbow. The blue roof is a tiny landmark below the arm. Neighbouring terraces climb the armour and connect to the upper walkways. Leave clear air between roof and stone. |
| South, foreground | Inhabited ship hulls form broken breakwaters. Leave navigable gaps, wakes and a broad route from the dive site. A drowned street continues under the boats. |
| North, distance | Broken high-rise cores emerge from open sea. Let some towers disappear in salt haze. Keep the horizon open beyond them. The Gate is far below the surface. |

Correct the hands individually. Mirroring the whole picture would also swap the raised hand and Neela’s home. Check a north-up plan against the aerial before accepting the composition. Keep the three faces distinct. Check thumbs, wrists and submerged elbow connections in silhouette.

## 2. Give the houses a reason to be here

Use the existing [salvage homes](../../Scripts/blender/kits/jaladhi_homes.py) and [city placement](../../Scripts/blender/jaladhi_city.py) as the starting point. Keep three kinds of support visible.

- **On stone.** Families lash homes to the crowns. On the shoulders, try galleries braced under armour lips, with short ladders between landings. Show where the load goes, where the ropes terminate and how a household brings up a heavy coil.
- **Under stone.** Neela’s home stands on its own pilings under the east elbow. A proposed upper bridge connects her porch to a shared landing on the arm. Below, a skiff can tie up and a child can reach the low deck. Leave the stilts, net hatch and ladder accessible for the hunt.
- **Afloat.** Salvaged hulls carry workshops and docks. Show moorings and a change of level at the gangway. Keep clearance for boats to turn and for the ferry to pole between stops.

**Neela’s house.** Retain the curved blue roof made from patched tin over recovered ribs, opening gill shutters, a blue pressure door and a repaired cloth shade as the proposed silhouette. An old repair should show how Neela kept a precision-made shell in service with the materials she could afford. Give the family one well-kept room, a dry bench for the open helmet, a sheltered wet landing, rain collection, a vent for the stove and storage clear of the walking route. Keep Kiran’s portrait at the door, the cracked fins inside, Varun’s hammock and the breath marks on the beam. Keep both ladders and make the breakfast table a separate reusable prop.

**Neighbours.** Try a net loft with a tall drying bay, a painter’s low slipway, a shared kitchen inside a broken hull, a trader’s sheltered loading deck and a crowded crown home supplied by hoist. Vary space, repairs and access by trade. Reserve the blue wing silhouette for home. Avoid rows of identical ribs or a village of present-day cabins.

**Culture in use.** Show Mohan painting eyes on bows, salvage marks on coils, washing across bridges and the memorial knots on Revati’s mast. Festival fish are folded paper. Children imitate the Held Sea at night with their hands alone. Keep the warm morning light, reflected sea light under the elbow and a darker blue channel through the town. No land or port cranes.

## 3. Review these six pictures together

Use finished materials, human scale and inhabited streets. Carry the same roof, dock, bridge endpoints, neighbours and waterline between shots. The [existing renders](../references/worlds/README.md) give comparison views. The [scene layouts](scene-layouts.md) identify the cameras.

| View and angle | Pass condition |
| --- | --- |
| 01 · Whole harbour, high south-east looking north-west | At thumbnail size a viewer can point to the raised hand, dock, market and sheltered home district. Enlarge to check boat routes and crown access. |
| 02 · Arrival, skiff height under the elbow | Follow the blue door to the landing. Read the separate pilings, stone shelter, wet work area and ladder. Use `shot_1.4_arrival`. |
| 03 · Home, reverse angle along the bridge | Trace an unbroken walk from a neighbouring terrace to the porch and down to breakfast. Confirm two people can sit with feet in water. Compare `shot_1.5_breakfast` and `shot_2.8_hatch`. |
| 04 · Market steps, looking north-east | See Varun in Revati’s boat, the near middle arm, the east elbow and the tower through the gap. Keep the west king’s raised hand behind the camera. Compare `shot_2.4_both_sides` and `shot_2.5_wall`. |
| 05 · Race, just underwater | Read the submerged road, daylight gap and bridge overhead. Surface at the Palm’s thumb without a piling, cable or hull blocking the line. Use `shot_2.2_underwater`. |
| 06 · Festival evening, from the steps | Read the same homes by cooking light, paper fish and Mohan’s lamp. Preserve the quiet ending with no ship, spire or horizon in `shot_2.17_last_face`. |

For each review, record the picture number, what to keep, what to change and the owner’s verdict. Check the same journey at human height before trusting the aerial. Only carry approved pictures into production.

## 4. Resolve scale before moving anything

Metres, east +X, north +Y, up +Z, water at zero. [Shared constants](../../Scripts/blender/jaladhi_constants.py) and [pass 3](../../Scripts/blender/jaladhi_big.py) describe different layouts. Label each comparison with its source. Never combine a pass 2 camera position with pass 3 geography.

| Check | Existing layout | Larger study |
| --- | --- | --- |
| Full king height | 300 m | 900 m, shoulders at +45 m, crowns near +240 m |
| Home XY | (240, −8) | (618, −66), local stone ceiling about +12 m |
| Palm / market XY | (−55, −118) / (45, −112) | (−90, −310) / (80, −300) |
| Swim / bridge / route home | 54 m / about 75 m / about 220 m | 92 m / about 85 m / about 600 m |

Use the same lens and corresponding local marks in both layouts. Time the one-breath race and the route home at intended movement speeds. Check the distant killing, the sightline home from the steps and the joy ride past the elbow. If a route fails, report the obstruction or excess travel time before proposing a change to the locked scenes.

**FX-26 / Q-004.** Compare the existing 900 m crest with the proposed 2,100 m crest from the larger layout’s steps. Keep the centre at (60, −300) and the tower at (900, 1000). The wall must rise beyond both crowns with a still, clean edge and sky above. Keep the town in air. The owner chooses scale and wall height after comparison.

## 5. Build order after visual approval

Use the [tracker](chapters-01-02-build-list.csv) for IDs. Keep the eight scene layouts aligned to the chosen coordinates. Each stage has a playable or visual check before expanding it.

1. **Town and silhouette · SET-01–09, SET-29.** Fit the whole harbour, submerged streets and distant fleets at low detail first. Repeat the aerial and the opening row from `shot_1.3_town_opens`. Keep boat lanes and the water between the shoulders open.
2. **East elbow · SET-03, SET-06, SET-10–11.** Finish one 150 m neighbourhood with a proposed 20–30 households. Test home arrival, breakfast, bridge crossing, hatch, two launches and ladder loss. Profile this dense stretch before multiplying it.
3. **Market and Palm · SET-12–16.** Walk the tax queue, bridge, gate, stalls, steps and slipway. Repeat from a boat and below the bridge. Keep the steps clear for the crowd, the kneeling beat and the Held Sea.
4. **Drowned capital · SET-17–26.** Connect the stone hand, tilted office tower, street and avenue, deeper shell-ribbed palace, then the dark descent. Rooftops sit 4–11 m below water, the street 14 m down. Preserve the rim at Y 3600, Z −150 and the 200 m Gate at (0, 3660, −600). Check the lamp-only descent and the eye reveal separately.
5. **Open water · SET-27–28, BOAT-15–17.** Keep the platform moored to the +16 m stump at (38, 3570) and the spire above the Gate. Test the 121 m maximum grey radius with clamps inside and the buoys 140–143 m out. Verify the band of live water from the player camera.
6. **Light and changes · SET-32–44, FX-26.** Reuse one town across ordinary morning, festival, drawdown, hunt damage and celebration. Test both rescue outcomes. Check the same skyline during the fastest joy ride and at night.

## 6. Spend detail where the player sees it

Start with the following distance tests. Screen size and camera access take priority. The joy ride can bring a distant roof within touching distance.

| Distance to camera | Proposed treatment |
| --- | --- |
| 0–20 m | Working interiors and props where reachable, collision, readable joinery, ropes and wet surfaces. |
| 20–80 m | Complete exteriors, usable decks, shaded window depth, shared components. |
| 80–250 m | Simplify frames and rigging, instance repeated parts, retain occupied silhouettes and large cloth movement. |
| 250–800 m | Group inaccessible terraces by stone ledge. Keep negative space beneath bridges and between roofs. |
| 0.8–3 km | Merged district meshes with baked lighting detail and sparse activity. Keep landmark forms in 3D. |
| Beyond 3 km | Test low-cost skyline silhouettes for permanently distant scenery. Stream real geometry for destinations on the route to the abyss. |

In Unreal, compare the same recorded skiff, swim, bridge, joy ride and festival routes with and without the distant groups. Log hardware, resolution, frame time on CPU and GPU, memory, streaming hitches and visible transitions. Check reflections and long shadows as well as the direct view. Look for missing stilts, floating houses, sudden changes in crown density and boats crossing scenery. Set performance budgets from the target machine before calling the scene optimised.

**Reference order.** [Chapter 1](../chapters/01-still-water.md) and [Chapter 2](../chapters/02-the-choosing.md) govern the action. [Life on Jaladhi](jaladhi-life.md) records domestic details and scale conflicts. The [handoff](../handoff/log.md) tracks open questions. This plan leaves code, measurements, asset status and story unchanged.

# Jaladhi layout: scale model

> **Reopened 25 December 2026.** The owner asked for bigger kings and a bigger world. The new numbers are in `Scripts/blender/jaladhi_big.py`, and what they touch is in `jaladhi-life.md`. This page still describes pass 2, which the scale model and scene layouts use until the new size is approved in pictures.

**Status: approved, pass 2 (20 December 2026).** The owner asked Claude to approve the layout once it reached 9 out of 10 and to keep iterating until then. Pass 2 reached it:
- every scripted beat has a place that works;
- the scale model and the eight scene layouts now draw from one set of numbers in `Scripts/blender/jaladhi_constants.py`;
- it matches Astra's aerial reference.

What's left is for Unreal, not the layout:
- the Held Sea's final height, set by eye from the steps;
- a few weak camera angles, such as 2.8_hatch and 2.13b_thumb;
- the white ship's gangway, about 20 m;
- the joy ride's fountain effect.

**Pass 2 changes:**
- The kings' arms, the harbour hulls, the ship sizes, the market's angles, the Held Sea, the stone hand, Neela's house and the tide are now in the constants file.
- The first king's left hand hangs to the water beside Neela's house.
- The stone hand lies palm up in a sunk basin, so the tower has floors below the office.
- Neela's house uses the town kit's size, a 6 x 4 m room on a 7.4 x 5.1 m floor.
- The black ship has no masts.
- The tide has a working range of 0.5 m.


A proposal to approve or change. It settles what the scripts left open: where the waterline sits on the three stone kings, their poses, the distances between places and the water depths. Built at true scale in Blender by `Scripts/blender/jaladhi_layout.py`; change a number there and rerun to see it. Units are metres; sea level is 0.

## The kings

- **300 m tall,** feet on the ancient floor 215 m down, buried in the ruins of Ratnapuri.
- **The sea reaches their chests.** Shoulders stand 35 m above the water like cliffs; the tops of their heads are about 85 m up, their crowns about 100 m. The town lives on their heads, crowns, shoulders and raised hands, as the rulebook says. Below the water, their chests go down into the blue.
- **Spacing:** about 170 m between kings, so about 85 m of open water between neighbouring shoulders, crossed by rope bridges. They stand in a shallow line facing south.
- **The first king (east):** his left arm is bent, with the elbow resting on the water. Neela's house stands on stilts below that elbow, the stilts going down to drowned rooftops about 11 m below; her breakfast deck is a hand's height (0.4 m) above the water, so they can eat with their feet in the sea.
- **The middle king.** His hands are about twice life size for a 300 m figure, matching Astra's aerial reference (see below), so the town has room to live in them.
  - his right hand is held flat at sea level, to the west: **the Palm**, about 70 m long and 38 m wide with the fingers, its top 1.5 m above the water. The king's black ship (about 55 m) and the white Mahanagar ship (about 75 m) both moor along its west side, so the water between the two hands stays open.
  - his left hand is cupped at the waterline to the east: **the market**, a bowl about 60 m across with its floor about 3 m above the water, the stalls packed inside it, and the fingers curling up round the rim to about 22 m. As a left hand held palm up, its thumb is on the outside (east) and its little finger faces the Palm; Mohan's slipway is cut into the outside of the little finger. Water steps at the wrist, where Revati's boat moors.
  - a plank bridge of about 75 m runs from the Palm's thumb to the market wrist.
  - between his two hands, the old drowned street where the young divers race lies 14 m down. It runs east to west under the plank bridge, from under the market's heel to below the Palm's thumb, with the avenue 10 m below it through a broken roadway.
- **The third king (west):** his right hand is raised high, fingers spread, the fingertips about 140 m up. This is the joy ride's launch.
- "The second king" in Chapter 1 means the middle king.

## The water and what's under it

- **The drowned modern city** lies around the kings, its streets 14 m down and its roofs 4 to 11 m down: one breath for a diver. That's why the black ship can settle on the bottom in the drawdown, and why the racers' street is reachable. The avenue below it is deeper, through a broken roadway.
- **Old ship hulls** (about 78 m each) are moored south of the kings as the harbour.
- **The stone hand** is about 900 m south-east, a short row. It's a left hand lying palm up: the coral reef on the palm is a breath down, the fingers curl up out of the sea from knuckles awash, where boats tie up, and the fingertips are about 30 m above the water. A drowned tower leans on its wrist from a basin sunk 66 m round the hand; its top floor, about 12 m down, is the office of Neela's morning dive.
- **The drowned towers** stand 1 to 2 km north, 30 to 110 m out of the water, "like broken teeth".
- **The palace domes** lie 2 to 3.5 km north on a slope falling from 40 m to 150 m down.
- **The abyss** begins about 3.6 km north and drops to 600 m. Its south wall is a sheer cliff from the slope's edge, 150 m down. Drowned tower stumps stand on the lip, one breaking the surface, with palace domes at their feet. **The Gate** stands on the abyss floor at the foot of that wall, 200 m tall, one door in a wall that runs away for miles, its broken back wall opening onto the abyss floor. So one vertical descent beside the carrier's cable passes towers, domes, the dark and then the Gate, as scene 1.16 needs and as the rulebook says ("diving deeper means going back in time"). It's roughly an hour's row from town, which fits Dhruv's winch boat heading "far to the north" at late afternoon.

## Reference

Astra's aerial view of the kings (December 2026) is the master reference for proportions and mood. Before it is final, four things to change in it: the kings' dress (bare chests or carved robes and armour, still to decide), the far towers as modern glass and steel rather than spires, the white ship moved out from between the middle king's hands, and one king design used across every image.

## To decide

1. **Chest-deep** is the proposal. Shoulder-deep hides more of the kings and makes the town smaller; waist-deep makes them taller above the water but leaves the Palm and the market hand far from the sea.
2. **The poses** above.
3. **The distances,** especially the abyss at about 4 km.
4. **The north edge as a stepped cliff,** with the Gate at its foot (changed from pass 1, where the Gate stood 900 m out in open water and the descent couldn't pass the towers and domes).

## Renders

`Renders/blender/` (not in Git): an aerial view from the rulebook's high Jaladhi camera, the harbour from a skiff, the Palm and the market hand, a section across the town, and a long section north to the Gate.

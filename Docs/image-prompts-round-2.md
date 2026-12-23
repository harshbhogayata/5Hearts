# Image prompts, round 2: for Astra

Written 23 December 2026 by Claude. These replace the world prompts in [image-prompts.md](image-prompts.md) wherever both cover the same place. Each block is complete: paste it as it is. File names in "Attach" are in `Docs/references/`.

## Why the images turn to slop around the third try, and how to avoid it

The owner has seen quality drop at about the third image in a chat. Each new version is made from the last one, so small mistakes get copied and grow. Typical signs are waxy skin, repeating windows, rising contrast and a drift toward the same glossy orange-and-teal look. So:

1. **One image, one fresh chat.** Never make a second shot in the same chat.
2. **Two goes at most in a chat:** the first image, then one edit. If it still isn't right, stop, change the words of the prompt here, and start a new chat.
3. **Always go back to the approved original.** Attach the approved picture itself, never an edited copy of a copy.
4. **One change per edit,** and say what must stay the same: "Keep everything else exactly as it is. Only remove the smoke on the left."
5. **Attach only what "Attach" lists,** and say in one line what to take from it ("use this only for the shape of the towers"). More references give a muddier picture.
6. **One frame per file.** No sheets with two or three panels: each panel gets a fraction of the detail, and we can't build from it.
7. **Don't add hype words** such as "epic", "masterpiece", "8K", "hyper-detailed", "cinematic concept art" or "Unreal Engine". They tend to pull the picture toward a glossy, generic average. Our earlier prompts opened with "Concept art for a big-budget epic"; these don't, on purpose.
8. **Make four versions of the first image if the tool allows it,** and pick one. Picking beats fixing.
9. **Save the original full-size PNG** straight from the tool, not a screenshot.

**Check every image at full size before sending it:**
- Hands have the right number of fingers, and straight lines stay straight from end to end.
- No windows, people or stones repeat.
- There is somewhere empty for the eye to rest.
- All the light comes from where the prompt says it does.
- With the impossible part covered, it could pass for a photograph.

If any one of these fails, start a new chat.

## Rules every image follows

- **No Mughal architecture,** with one exception. **Old Mahanagar may carry a subtle hint of it in a few places** (owner's decision, 23 December 2026): in A1 that's one scalloped entrance and one pierced screen, and that's about the right amount. **The rebuilt Covenant City may carry a subtle Hindu influence.** Everywhere else, including the desert platform: no onion or pointed domes, cusped or pointed arches, star-lattice screens, domed kiosks or stepped battlements.
- **Old Mahanagar's doors are small gates** (owner, 23 December 2026): a flat lintel, with sides that sweep outward at the foot. No round arches there; those are Jaladhi's. The one scalloped granary entrance is the exception.
- **No robes, shawls, drapes, capes or crowns** on living people.
- **Gold light only on Jaladhi. Giant statues only on Jaladhi. Planets in the sky only on Himavat and in space.**
- **Dune's sand and Avatar's water are the quality bar, not the design.** We want sand that heavy and water that alive. No creature, plant, ship, costume or building should be recognisable from either film.

## The order

| Code | Image | What it's for |
| --- | --- | --- |
| A1 | Old Mahanagar, before the machine (approved: v2) | Done. `round-2/A1-old-mahanagar-v2.png` is the reference for everything in Round A. |
| A2 | The machine is up and the needle strikes | Sets the machine's real build, and how the light changes when the beam fires. |
| A3 | The bird comes out of the clouds | The one shot that has to be too big for the frame. |
| A4 | The bird is chained | Shows how the chains of light grip it, for the effects work. |
| A5 | The girl and the crack | The playable moment: the player's eye level, the stone, the light. |
| A6 | The god-king | Costume and face for the MetaHuman. |
| A7a | Model sheet: one gate, straight from the front | I trace the ribs' curves from this one, so it must be flat-on, with no perspective. |
| A7b | Model sheet: the same gate from the corner | Shows how deep the ribs are and how the feet spread toward the back. |
| A8 | Model sheet: one granary (second version) | Goes into 3D modelling, and into the old man's close-up. |
| A9 | Model sheet: a section of the machine | For the ring joints, the glass and the rivets. |
| B1 | Jaladhi from the air | The opening look of the ocean world, with the kings in armour. |
| B2 | The reef on the stone hand, by day | The water benchmark. If one image sets how Jaladhi feels to swim in, it's this one. |
| B3 | The same reef at night | Sets the glow. The rule is that light answers movement. |
| B4 | The eye | The biggest reveal in Chapter 1. Only the eye: the sea god's body isn't designed yet. |
| B5 | Water study: the split line | A reference for the water shader: surface, refraction and depth colour in one frame. |
| C1 | The dune is coming | The desert's signature shot, in its own light: white noon, no gold. |
| C2 | Sand study: the crest | A reference for the sand material and the wind effect. |
| C3 | The cup on the sill | The whole world of Marudhara in one small room. |
| C4 | Water from the night | Night on the desert world: cold, quiet, and where the water comes from. |
| D1 | Aranya: the city the trees are carrying | Redo in its own slot: misty green dawn, from inside the canopy. |
| D2 | Himavat: the mountain breathes in | Redo in its own slot: blue polar night, from an approaching ship. |
| D3 | Mahanagar today | The same city as A1 a thousand years on. Beautiful first, wrong second. |
| D4 | Antariksh: hiding in the ice | Space, for Chapter 4. |

## Round A: the prologue (needed now)

The Unreal build is waiting on these. A1 is approved (v2), so everything here can start. A7a comes next: the 3D gate is traced from it.

### A1. Old Mahanagar, before the machine (approved: v2)

**Attach:** `50-Prologue-Plaza-Tower-And-Ground.jpg` (top half only, for the towers and the plaza).

```
A white stone capital at dusk in a famine year, on another planet, a thousand years before the main story. We are 90 metres up in the air at the south edge of an enormous circular plaza, looking north across it, through a 28mm lens.

The plaza is 270 metres across, paved in pale worn marble with three thin rings of gold set flush into the stone, and a wider lower step running all the way round it. At its exact centre two huge half-circle stone doors, 110 metres across together, lie shut and flush with the paving; only a hairline seam gives them away.

Eight colossal gates stand round the plaza. Each is made of tall continuous ribs of white stone that rise almost straight at the top and sweep outward at the foot in long concave curves, like the roots of a tree or the folds of a heavy curtain. Between the ribs sit recessed galleries with thin worn gold edges, and through the middle runs one high straight-lintelled opening with the city visible behind it. The god-king's gate, directly ahead, is the tallest at 143 metres, with a flat gold-edged platform between its rib tips and one tiny figure on it.

Between the gates sit six low, wide granaries with shallow ribbed domes. One has a scalloped entrance and a band of pierced stone screen, the only place that detail appears. Their doors are open on bare floors. Long thin queues of people in mended pale suits wait outside them for grain that isn't there.

Light: the sun has just gone. The sky is a heavy deep red, brightest low on the left, with long torn cloud. That red is the only strong colour. The stone is cool grey with a faint warm edge on the left side of each rib. A few small lamps and gallery lights, no more. Thin dark smoke rises from the hungry districts. Each gate is paler than the one in front of it.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** stacked tiers or step pyramids; gold everywhere instead of thin worn edges; carved gods or faces; grain in the granaries; a full plaza; the machine already showing.

### A2. The machine is up and the needle strikes

**Attach:** `round-2/A1-old-mahanagar-v2.png`, plus `50` (top half) for the rings only.

```
The same white stone plaza at dusk, seen from 50 metres up on its south side through a 28mm lens. The two giant half-circle stone doors have slid apart, and an ancient machine 110 metres across has risen out of the pit between them, taller than a twenty-storey building.

The machine: four heavy concentric rings of dark bronze, tilted at slightly different angles like a gyroscope caught mid-turn, each as thick as a house. Between the rings are long curved panes of old thick glass, rippled and faintly green, some cracked, some patched with riveted bronze plate. Three straight bronze legs lean in from the outer ring and meet high above the centre, holding one long bronze needle, point down. Everything is built, bolted and hand-finished: cast seams, rivets in rows, green corrosion in the joints, bright worn metal where hands and cables have rubbed. A walkway with a plain rail runs round the outer ring, and small figures in work suits stand along it, gripping the rail.

The moment: the needle has just driven through the stone. A column of white light no wider than a doorway runs straight down from its point into the planet, so bright that its core is pure white and the air round it glows for ten metres. It throws hard shadows outward from the centre, every figure and every ring casting a long black line across the marble, and it turns the ribs of the nearest gates cold white while the far side of the city stays under the deep red sky. Dust jumps off the paving in a low circular wave. Marble slabs near the needle have lifted and split.

The crowd nearest the machine has flinched back, arms over faces. No fire, no lightning, no floating symbols.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** clean sci-fi metal; glowing blue circuits; decorative clockwork gears; a beam going up into the sky; more than one light source at the centre.

### A3. The bird comes out of the clouds

**Attach:** `52-Prologue-Fire-Bird-Aerial-And-Needle-Low.jpg` (top half, for the bird's long neck and glassy body only).

```
Looking up from rooftop height over the white stone city at dusk, 24mm lens tilted steeply toward the sky. The deep red cloud layer has just torn open, and a bird made of living fire is coming down through the hole. It is wider than the city. We see only part of it: one entire wing, the breast and the long curved neck. The other wing is still inside the cloud, lighting it from within, and both wingtips run out of the frame.

Its body behaves like molten glass, not like flames painted on a bird: translucent, deep red at the edges, orange further in, a white-gold heat at the breast that is almost too bright to look at. Long separate feathers hang from the wing like sheets of cooling glass, each hundreds of metres long, dark along the spine and glowing along the torn edges, shedding a slow rain of embers. Heat bends the air under it, so the gates directly below wobble. The head is narrow and long-beaked like a wading bird, with one small dark eye. It looks driven, not evil.

Scale: along the bottom of the frame, the curved stone rib tips of three white gates, small and sharp, and on the nearest gallery two people no taller than a grain of rice, one of them already running.

Light: the bird is the light. Orange pours down the outer curves of the ribs and leaves the galleries between them black. The cloud round the hole is lit copper; further away it falls back to dark wine red. Real smoke, real glow, with detail kept in the brightest feathers.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a phoenix logo pose with both wings spread evenly; the whole bird fitting neatly in frame; cartoon flames; an eagle's head; lens-flare streaks.

### A4. The bird is chained

**Attach:** the approved A2 and A3, one line each on what to take.

```
Ground level in the white plaza at dusk, 35mm lens at a standing person's eye height, looking across broken marble toward the machine of bronze rings 80 metres away. The gigantic bird of molten red glass has been pulled down on top of it. Its breast is pressed against the rings, one wing is crushed over the nearest gate, whose tall stone ribs have cracked through near the top and are leaning, and the other wing drags across the plaza toward us and out of the right side of the frame.

The chains: they climb out of the white beam at the needle and wrap round the wings. They are light, but they behave like heavy metal. Each link is as long as a bus, white at the core with a thin gold edge, taut, biting into the glassy feathers, and where they bite, the bird's fire goes dark and grey like cooling lava. The links blur slightly where they shake.

The bird's neck is twisted back toward a small platform on a mast at the machine's near side, where one grey-haired woman in a pale work suit stands with her open hand just lowered. It is looking at her. Its beak is open.

In front of us, out of focus and dark against the glare, are the backs of six or seven thin people in mended pale suits. Sparks the size of leaves drift between us and the bird. White light from the needle on the left, dying orange light from the bird on the right, red sky above, and long shadows running toward the camera.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** real iron chains; a dragon; the bird looking triumphant; people cheering (that comes later); clean unbroken stone.

### A5. The girl and the crack

**Attach:** `51-Prologue-Platform-Profile-And-Listener-Close.jpg` (right panel only).

```
Camera lying on the ground, lens ten centimetres above the stone, 40mm, very shallow focus. A girl of seven lies on her side on worn white marble paving with her ear pressed to the stone and one hand flat beside her face. Between her hand and her cheek runs a crack as wide as a finger. Deep inside it something glows red, low and steady, like the last coal in a fire.

She is thin: sharp wrist, hollow under the cheekbone, dark tangled hair with white stone dust in it, a smear of soot on her jaw, chapped lips slightly open. She is listening hard, and she is worried for whoever is down there. Her clothes are a fitted white-and-gold suit made for someone bigger, sleeves turned back twice, one shoulder patched with a different white cloth in small careful stitches, the gold piping worn down to thread.

Behind her, completely out of focus, a forest of adult legs in pale suits, some jumping, feet off the ground: the crowd is celebrating. Dust kicked up by their feet hangs in the air.

Light: the red from the crack touches only her fingertips, the underside of her cheek and the wet line of her lower eyelid. Everything else is soft cool dusk with no red in it, because the sky has just lost its colour. The marble is real: scratches, grit, old drip stains, chipped slab edges, one grain of wheat near her hand.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a pretty, clean, posed child; tears; a wide lava crack; a shawl, scarf or robe; anyone in the background in focus.

### A6. The god-king

**Attach:** `51` (left panel, for the face only; ignore the robe).

```
Portrait from the waist up, 85mm lens, slightly below his eye line, on the open platform at the top of a white stone gate at dusk with nothing behind him but deep red sky and one blurred gold edge of the platform. A man of about fifty, lean, shaved head, deep lines beside the mouth, skin dry from wind, completely still. His irises are red, lit from inside like a coal seen through smoke, with normal whites, normal wet highlights and dark pupils. He is looking down at his city the way a man looks at an unpaid bill.

He wears a fitted one-piece ceremonial suit, not a robe: heavy matte white technical cloth cut close to the body, high closed collar, narrow overlapping panels across the chest like the plates of a folding fan, each edged with a hair-thin line of real gold. The seams are perfect. It is the only spotless thing in the city. His right hand is raised to the bottom of the frame, closing into a fist, with tendons showing.

Light: soft red sky light from behind and above on his scalp and shoulders, a weak cool fill on his face, and a faint red glint on the lower eyelids from his own eyes. Pores, stubble, a small old scar through one eyebrow.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a crown, cape, robe, shawl or jewels; glowing eye beams; a snarl; smooth plastic skin.

### A7a. Model sheet: one gate, straight from the front

**Attach:** `round-2/A1-old-mahanagar-v2.png` (the tallest gate only).

```
A single colossal white stone gate, 143 metres tall in reality, photographed exactly straight on from the front with a very long lens from far away, so there is no perspective and the left and right halves can be compared. The whole gate is in frame, from the tips of its ribs to the last metre of the curved feet.

It is made of continuous ribs of pale limestone, five on each side of the middle. They stand almost vertical in the top third, then sweep outward in long smooth concave curves to the ground, the outer ones reaching furthest, so the foot is about three times as wide as the top. Each rib is a deep blade of stone with a flat front edge about three metres wide. Between the ribs, set well back, are seven floors of open galleries with plain square pillars and one thin worn gold edge each.

In the middle, a straight-sided opening with a flat lintel runs up a third of the height, clear all the way through. Between the rib tips at the top sits a flat stone platform with a thin gold edge. The ribs carry visible joints between large blocks, grey weathering in the hollows, and a few chipped edges near the ground. One tiny person stands beside the opening.

Photographed as a museum-quality physical model under soft even daylight on a plain light grey background, no cast shadow behind it, no other objects, no people unless asked for. The whole object is in frame with clear space on every side. Neutral colour, sharp from front to back. One object, one view, one frame: no panels, no labels, no text, no watermark.
```

**Reject it if you see:** any angle or perspective; stacked tiers; round or pointed arches; curved ribs that cross or merge; a cropped foot.

### A7b. Model sheet: the same gate from the corner

**Attach:** the approved A7a.

```
The same single white stone gate as in the attached picture, unchanged, seen from its front corner at forty-five degrees and slightly above, 85mm lens, whole and uncropped. We can see that every rib is a deep blade, about eight metres from its front edge to its back, that the ribs sweep outward at the sides as well as at the front, and that the gate is about as deep at the foot as a city block. The galleries run round the side between the ribs. The opening passes right through. Broad shallow steps climb between the feet of the ribs. One tiny person stands on the steps.

Photographed as a museum-quality physical model under soft even daylight on a plain light grey background, no cast shadow behind it, no other objects, no people unless asked for. The whole object is in frame with clear space on every side. Neutral colour, sharp from front to back. One object, one view, one frame: no panels, no labels, no text, no watermark.
```

**Reject it if you see:** any change to the number or shape of the ribs; a thin flat gate like a stage set; dramatic light.

### A8. Model sheet: one granary (second version, 23 December 2026)

**Attach:** `round-2/A7a-gate-front-v2.png` (only for how the ribs stand and sweep) and `round-2/A8-granary.png` (only for the doorway).

```
A single low round stone granary from an ancient city, 48 metres across in reality, seen from the height of a standing person about forty metres away, slightly to the right of its entrance, 40mm lens. We look a little up at it. The whole building is in frame.

Its shape comes from holding a great weight of grain. Twenty-four stone ribs start at a flat cap in the middle of the low domed roof, run out over the roof as raised spines, turn over the edge and carry on down the outside of the wall, then sweep outward at the foot in short concave curves, like small versions of the ribs on the great gate. Roof and wall read as one ribbed shell, wide and heavy, pressed into the ground. The wall between the ribs is set back a hand's depth and leans in slightly.

Along the foot of the wall, between the ribs, is a row of low dark slots at ankle height with small bronze flaps, once used to keep the grain dry with warm air. Old brown and grey heat stains fan up the stone above them.

The entrance is a small version of the great gate: a flat lintel eight metres up, and on each side three close ribs that sweep outward at the foot. Two tall dark bronze doors stand open against the inside walls, the gold nearly rubbed off them. Beside the entrance, one bay of the wall holds a stone counter at waist height under a bronze shutter pulled three quarters down, its front edge worn into a shallow dip.

Through the doorway we see that it is empty. An open hatch in the roof cap drops one soft shaft of light onto a bare swept floor. On the pale back wall are old level marks, one under another like rings in a bath, showing where the grain once reached: the highest near the roof, the lowest a hand above the floor. A few grains lie by the threshold.

A thousand years of use show in the stone. The threshold is patched and has two smooth cart ruts. The paving in front is worn into a long, shallow, curving channel where people have always queued, and the wall beside it is darker and polished at shoulder height. No two blocks are the same size, and several are replacements in a slightly different white.

Photographed as a museum-quality physical model under soft even daylight on a plain light grey background, no cast shadow behind it, no other objects, no people. The whole object is in frame with clear space on every side. Neutral colour, sharp from front to back. One object, one view, one frame: no panels, no labels, no text, no watermark.
```

**Reject it if you see:** a smooth blank drum; a tent, stadium or water-tank look; round arches; bright gold; grain on the floor in any amount; writing or symbols; ribs that stop at the roof edge.

### A9. Model sheet: a section of the machine

**Attach:** the approved A2.

```
A single curved section cut from a giant machine ring, about twelve metres long in reality, seen at a three-quarter angle, 70mm lens. Two heavy bars of cast dark bronze, each as thick as a person is tall, run side by side in a gentle curve, joined by cross ribs. Between them sits a curved pane of old thick glass, rippled, faintly green, with small bubbles in it. The glass is held by riveted bronze clamps with thin lead packing. One pane has a crack stopped with a neat riveted patch. The casting seams, tool marks, green corrosion in the joints and bright rubbed edges are all visible. One person in a pale work suit stands beside it for scale.

Photographed as a museum-quality physical model under soft even daylight on a plain light grey background, no cast shadow behind it, no other objects, no people unless asked for. The whole object is in frame with clear space on every side. Neutral colour, sharp from front to back. One object, one view, one frame: no panels, no labels, no text, no watermark.
```

**Reject it if you see:** lights or screens; gears; polished gold; the whole machine instead of one section.

## Round B: Jaladhi and its water

B2 and B5 matter most: they set how the water is built in Unreal. All the creatures and plants are to be our own.

### B1. Jaladhi from the air

**Attach:** `Cinematic-Worlds-01-Jaladhi.jpg` for mood and `Docs/build/jaladhi-layout.md` for positions.

```
An ocean planet with no land, early morning. Aerial view from 130 metres up, 28mm lens, looking down at about twenty-five degrees and north-west across clear water toward three colossal stone kings standing chest-deep in the sea in one row, close together, all facing the same way, so that from here they overlap and recede into haze. Their shoulders stand out of the water like cliffs 35 metres high, and their crowned heads reach 85 metres. Most of each statue is under the sea.

The kings: dark grey-brown stone, a thousand years wet. Calm broad faces with half-shut eyes. Carved scale armour from high collar to wrist, with broad layered plates on the shoulders, every plate edge furred with green weed and white with salt and birds. Bare stone hands, enormous for their bodies. The middle king holds both of his at the waterline: one lies flat and serves as the town's dock, with one black ship and one longer white ship tied along its outer edge, and the other is cupped and holds a whole market. The furthest king has one hand raised above his own head. A fishing town lives on all three, on the crowns, along the shoulder plates and in the hands: patched tin roofs, washing lines, cranes made of ship parts, ladders, smoke from breakfast fires. From here it is a crust of tiny detail on an enormous simple shape.

The water is the subject. It is glass clear, light turquoise, and through it we can plainly see a drowned modern city lying fourteen metres down all round the kings: street grids, flat roofs only four metres under, a fallen tower. Beside the statues, where their bodies go down past the streets, and far off to the north, the colour falls through teal into a blue that is nearly black. The surface has long lazy swell with small wind ripples riding on it in patches. The low sun makes one broken path of glitter on the left, and everywhere else we look straight through. Cloud shadows slide over it. A dozen small boats, each with a clean V of wake and its own shadow on the sea floor below.

Light: low warm gold sun from the left, long soft shadows, sea mist in the distance eating the third king down to a pale outline.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** bare stone chests; onion domes, pointed arches or lattice screens; opaque blue water; planets in the sky; town detail as big as the face.

### B2. The reef on the stone hand, by day

**Attach:** none: start clean.

```
Fully underwater, six metres down, midday sun. 24mm lens in an underwater housing, looking slightly up. A woman of 34 and a skinny boy of nine swim side by side over a coral reef, on one breath, no masks, no tanks. The reef has grown across the open palm of a gigantic drowned stone hand, and the stone fingers, each as thick as a lighthouse, curl up around them and break through the surface overhead.

The water: astonishingly clear for the first twenty metres, then it thickens into soft blue. Red fades first, so skin is slightly cool and only things close to the lens keep their warm colours. Fine specks drift everywhere, catching light. Overhead, the surface is a moving sheet of liquid mirror with one bright round window of sky in it, edged in rainbow, with the wobbling shape of a small boat's hull crossing the rim.

The light: a dozen soft shafts of sun lean down from the window and sway. A bright shifting net of light runs over everything that faces up: the sand, the coral, the boy's back, the stone fingers. It is sharp on the shallow coral and blurred on the deeper sand.

Life: branching and plate corals in ochre, violet and dusty pink, some bleached patches, sea grass bending one way in the current. A loose ball of a few hundred small silver fish parts round the boy and closes behind him. Each fish catches the light at a different moment.

The people: she wears a close-fitting grey-blue dive skin from neck to wrists and ankles, patched many times in different materials; dark jaw-length hair lifts off her face; small bubbles leave her nose. His suit is too short at the wrists and ankles, with patched knees, and his wild curls float straight up. He is upside down, grinning with his cheeks full of air. She is watching him, not the fish.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** goggles, tanks or swimwear; perfectly even light rays like a fan; tropical-aquarium saturation; blue-skinned or alien people; fish all facing the same way.

### B3. The same reef at night

**Attach:** the approved B2.

```
The same drowned stone hand and reef, at night, five metres down, 28mm lens, looking along the reef. No moon, no lamps. All the light in the picture comes from living things, and most of the frame is allowed to be dark.

The boy of nine drifts across the middle of the frame, one arm stretched out. Wherever the water moves against him, thousands of tiny points wake up blue-green and fade again within a second, so his hand trails a glove of sparks, his kick leaves two slow spirals behind him, and his outline is drawn in faint light while his face stays almost black except for the glow on his cheek.

On the reef, the coral tips hold a dim steady violet and the folds between them a deep green. Small jellies the size of a thumb hang at different depths like dust in a sunbeam, each with one thin ring of pale light. On the sand, faint dotted lines of light pulse outward from where his shadow passes, one after another. The giant stone fingers are only felt: black shapes blocking out the glow behind them.

Far below and behind the hand, where the sea floor drops off, one very large, very soft patch of blue light is moving slowly through the deep. It has no clear edge. He hasn't seen it.

Exposure is that of a very sensitive night camera: real noise in the blacks, no bloom over the whole picture, and the brightest thing in frame is the water touching his fingertips.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** neon; everything glowing at once; glowing floating jellyfish trees or anything lifted from a known film; a visible whale; daylight-level brightness.

### B4. The eye

**Attach:** `06-Descent-Side-Elevation-Through-Three-Ages.jpg` for the Gate's halls.

```
The floor of an ocean abyss, no sunlight at all. We stand just behind the shoulder of a diver in a scratched grey hard-shell deep suit, 28mm lens, inside a ruined carved stone hall whose back wall has fallen away. Through the gap there is only black water and a level plain of silt running off into nothing.

One weak warm lamp on her helmet lights the near edge of the broken wall, some drifting silt and the back of her glove. It dies within eight metres.

Far out beyond it, level with her, taking up two thirds of the width of the gap, is an eye. At first glance it is just a slightly paler darkness. A long curved rim, barely lighter than the black round it. Inside it a deep blue-black iris scattered with fine points of light at different depths, like stars seen through moving water, thinning toward a pupil that is simply a hole in the picture. A wet, slow highlight slides along the upper curve. Around the rim, the first few dots of light are waking on the skin beyond, running away into the dark and suggesting something enormous that we can't see.

The silt between her and the eye hangs motionless. Beside her, a small boy in a sealed hood far too big for him has raised one open hand toward it, as if waving to a passing boat.

Almost everything is black. The only colours are the small warm pool of her lamp and the cold blue points in the eye.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a reptile or cat eye; a bright glowing eye; the rest of the creature; teeth; any light that explains the scale too quickly.

### B5. Water study: the split line

**Attach:** none: start clean.

```
A split-level photograph taken with the lens half in and half out of clear sea water, 20mm behind a glass dome, at eight in the morning. The waterline crosses the frame just above the middle, thick, curved and slightly out of focus, with one bead of water running down the glass above it.

Above: calm open sea, a small patched wooden fishing boat ten metres away with eyes painted on its prow, one eye a little higher than the other, pale warm sky, a huge stone shoulder fading in mist behind.

Below: the same boat's hull, bigger and nearer because of the water, dark, bearded with weed, with a rope going down. Beneath it, white sand at five metres with light rippling across it, then the flat roof of a drowned building with sea grass on it, then a drop into blue. The colour changes with depth in clear steps: pale green at the top, turquoise at mid-water, slate blue at the edge of the drop.

The underside of the surface is a rolling mirror that reflects the sand, broken by one bright patch where the sky shows through. Small bubbles cling under it. Nothing dramatic is happening.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a perfectly straight waterline; the same boat size above and below; stormy waves; a shark, a diver or any other subject.

## Round C: Marudhara and its sand

The light here is white noon and cold blue shadow. Gold belongs only to Jaladhi.

### C1. The dune is coming

**Attach:** `Cinematic-Worlds-02-Marudhara.jpg` for the idea only; its light is too warm.

```
A desert planet at noon. Camera on a tripod half a metre above the sand, 50mm lens, looking slightly up. The whole left and centre of the frame is one advancing sand dune, 600 metres high, and nothing else. Its shape is very simple: one long clean knife-edge crest running from the top left down to the right, a smooth windward face in full glare, and a steep lee face in hard blue shadow. Sand pours down that shadowed face in slow sheets, with small avalanches fanning out at the foot.

A thin veil of sand smokes off the entire length of the crest and trails away downwind for a kilometre.

Low on the right, tiny and dark against the pale plain, a city is leaving. It is a single flat platform two kilometres long, riding on rows of tracked machines, with a low, stepped, windowless skyline of overlapping pale ceramic shells angled away from the sun, and thin tall masts leaning back with the movement. It drags a low wall of dust. At this distance it is only a few centimetres of the picture, and it is losing the race by just enough to worry us.

Between us and it lies flat hard sand combed into fine ripples, each with a lit side and a shaded side, crossed by fresh track marks as wide as roads.

Light: the sun is straight overhead and out of frame. The sky is white at the horizon and only faintly blue at the top. The palette is bone, chalk, pale straw and one cold blue in the shadows. Heat shimmer melts the platform's lower edge into the ground, so it seems to float. Half of the picture is empty.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** orange or golden light; a sunset; ruins; palaces with balconies or domed kiosks on the platform; statues; planets or moons; camels; more than one big dune.

### C2. Sand study: the crest

**Attach:** none: start clean.

```
The knife-edge crest of a very large dune at noon in a hard wind, photographed from one metre away and just below the edge, 65mm lens, looking along it as it curves away for half a kilometre. The lit side is nearly white, with fine wind ripples about a hand's width apart, sharp near us and merging into smooth tone further off. The shaded side is clean blue-grey and falls away steeply, with thin tongues of dry sand slipping down it and leaving soft fan shapes.

Off the edge itself, sand streams into the air in a flat, transparent sheet, thick at the lip and gone within three metres. Single grains are visible against the shadow as tiny bright streaks. The grains near the lens are mixed: mostly pale quartz, some amber, a few black.

One line of human footprints crosses the crest close to us, and the wind has already half filled it. Beyond the crest there is only haze.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a warm orange grade; smooth plastic sand; ripples of identical spacing; any person, plant or building.

### C3. The cup on the sill

**Attach:** none: start clean.

```
Inside a small poor home on a moving desert city, midday, 35mm lens at a seated person's eye level. In sharp focus in the middle of the frame, a plain dented metal cup full of water stands on a windowsill. The surface of the water is perfectly flat and level with the bottom of the picture.

Through the unglazed window behind it, the outside world is tilted almost thirty degrees: the deck, the railings, the neighbouring houses and the blinding white plain all lean steeply, because the city is climbing a slope and this room hangs in its own cradle that keeps the floor level. Outside the window edge we see part of that cradle: a thick curved steel rail, a greased pivot with grit stuck to it, a counterweight on a chain.

The room is narrow and shaded. Pale ceramic wall panels scoured matte by years of sand, their edges re-glazed by hand in slightly different whites. A folded sleeping mat, a shelf with a raised lip so nothing slides off, three bowls hung on hooks, a child's drawing scratched into the glaze. Sand in every corner. A small girl's hand is just entering the frame from the left, reaching for the cup.

Light: the window is blown almost to white, and the light bounces off the sill to the ceiling and falls softly on everything else. Dust turns slowly in it. The water throws one small wobbling patch of light on the wall.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a tilted room; tilted water; decorative rugs and lamps; warm golden light; a palace interior.

### C4. Water from the night

**Attach:** the approved C1 for the platform's design.

```
Before dawn on the deck of a giant moving desert platform, 40mm lens at head height. Rows of tall thin metal cooling fins, each the size of a tennis court stood on its edge, rise on both sides like the pages of a half-open book. They have gone cold in the night and are running with dew: thousands of beads that join into threads and slide down dull scratched metal into a narrow gutter at the bottom.

A woman and an old man in matte, layered ceramic desert shells, face shields pushed up, walk along the gutter with long soft brushes, sweeping the last drops down. Their breath shows. A row of dented tanks, each painted with a different family's stripe, stands where the gutters end.

Between the fins we see the plain far below, moving slowly past, and on the horizon the black outline of a dune with one thin line of pale green-grey dawn above it.

Light: deep blue, almost no contrast, with one small work lamp behind the figures catching the drops so each fin is edged with silver. Everything is wet and cold in the driest place imaginable.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** rain or puddles; moons; a sunrise with colour in it; neon; clean new metal.

## Round D: the other worlds

Nothing in the build waits on these. Do them last.

### D1. Aranya: the city the trees are carrying

**Attach:** `Cinematic-Worlds-03-Aranya.jpg` for the size of the branches only.

```
Two kilometres up inside a forest of trees as tall as mountains, at first light, 40mm lens, looking straight across from one branch to the next. Heavy mist fills the space between. There is no ground and no sky in the picture.

Across the gap, lifted by the roots over centuries, hangs an ordinary railway station from an older age: iron and glass roof, two platforms, a stopped clock, and tracks that run out past the end of the platform and off into leaves. It is tilted eight degrees. Roots as thick as trains have come up through the floor and out through the roof, and people live in it: curtains in the ticket windows, a kitchen fire on platform two, a boy fishing in a gutter stream. Above it in the fog, dimmer, is a leaning block of flats with a trunk growing through every storey. Further back still, only shapes.

The bark near the lens is wet, deeply split, with ferns, orange fungus and a line of ants. Water drips from everything.

Light: soft, shadowless and green, coming from everywhere through leaves and fog, brighter toward the upper left. A few small warm windows. Each layer of trees is paler than the one before, down to almost nothing. One huge leaf in the foreground has turned to face us while the others face the light.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** golden sunbeams; elf architecture; waterfalls; statues or temples; glowing plants; planets; one single giant tree.

### D2. Himavat: the mountain breathes in

**Attach:** `Cinematic-Worlds-04-Himavat.jpg` for the scale of the cliff.

```
Polar night on a mountain planet, seen through the frosted front window of a small ship flying slowly toward a cliff, 32mm lens. The dark window frame and two dim instrument lights are at the edges of the picture.

Ahead is a wall of blue ice and black rock more than a kilometre high, and stacked up it from the cloud to the summit is a town: narrow houses of dark timber and stone on ledges, roofs loaded with snow, joined by ladders, cable lifts and short covered bridges with visible sliding joints. A few hundred small warm windows. Beside every door hangs one small bronze bell on a ribbon. Halfway up, a line of bells has begun to swing, all leaning the same way, and the ones above them are still.

The whole mountain range behind is rising. We can tell because fresh snow is sliding off every ridge at the same moment, in long thin falls, and because the sea of cloud at its feet has pulled back from the rock and left a dark wet line.

Light: deep blue, lit only by snow and by one broad, slow curtain of green aurora behind the peaks, soft, with no hard edge. The windows are the only warm colour. One pale planet, very faint, low on the right. Ice crystals drift past the glass.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** gold roofs or real-world monasteries; prayer flags; faces in the mountain; purple and pink aurora; daylight; a giant yak.

### D3. Mahanagar today

**Attach:** `Cinematic-Worlds-05-Mahanagar.jpg` for the reservoir.

```
High above the clouds over a city that covers its whole planet, mid-afternoon, 50mm lens from two kilometres up. Six white radiator towers stand up through a thin, broken cloud layer, each a single slim curved blade more than a kilometre tall, slightly different in lean, their gold inner faces shedding visible heat so the sky behind them ripples. A dead-straight elevator cable rises from the clouds between them and keeps going out of the top of the frame.

Through wide gaps in the cloud we see the city itself: white terraces and rings of streets, long stepped reservoirs of still green water with children's boats on them, roof gardens, a train crossing a bridge, a whole district repainted in faded red for a festival. It is lovely, and it goes on to the curved horizon with no field, forest or bare hill anywhere.

Light: bright, soft and coming from several directions at once, because mirrors in orbit hold back the night. Shadows are so faint they are hard to find. There is no sunset colour and no dark side to anything. A faint line of evenly spaced bright points crosses the upper sky: the mirrors.

The picture is calm, generous and very clean, and just a little too still.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** a dystopia; flying cars; neon; statues, symbols or a chained bird; lens flares; a sunset.

### D4. Antariksh: hiding in the ice

**Attach:** none: start clean.

```
Deep space, 40mm lens. In the foreground, close enough to read the rivets, the side of a small, ugly, much-repaired smuggler's ship drifts with its engines off behind a tumbling block of dirty ice as big as a house. Its hull is panels from a dozen other ships: grey, rust red and one bright yellow door that doesn't match, with neat weld lines, hand-painted numbers half scraped off, a taped-over porthole with one dim warm light behind it.

Beyond the ice, crossing the entire width of the frame and running out of both sides, is a warship the size of a city. We see only its flank: a white cliff with thin gold seams and thousands of tiny square windows, sliding past in silence. Its shadow is just reaching the edge of the ice.

Light: one hard distant sun from the right. Lit surfaces are bright and crisp, shadows are completely black, and the only fill is pale light bouncing off the white hull onto the smuggler's ship. Loose ice crystals glitter in a thin band between the two ships. A few stars only, because the exposure is set for sunlit white metal.

Photographed, not illustrated: one real frame from a large-format digital cinema camera, natural restrained colour, soft highlight roll-off, true blacks with detail in them, fine sensor grain, real lens falloff toward the corners. Surfaces are uneven, worn and asymmetrical, and no two windows, stones, boats or people repeat. Large quiet areas are left empty. One single uncropped widescreen 16:9 frame: no panels, no split screen, no border, no text, no watermark.
```

**Reject it if you see:** nebulae; coloured engine trails; laser fire; the whole warship visible; dense star fields.

## Naming and where to put them

Save each approved picture as `Docs/references/round-2/<code>-<short-name>.png`, for example `A1-old-mahanagar.png`. Keep the runner-up as `A1-old-mahanagar-alt.png`. Then add a line to `Docs/handoff/log.md` with the code and anything you had to change in the prompt, so the working prompt gets saved too.

# Marudhara: how people live on the moving cities

Taken from the rulebook, story.md, key-scenes.md and character-look.md. Built so far in `Scripts/blender/kits/platform_city.py` and seen in one frame, `Scripts/blender/marudhara_dune_shot.py`.

| What the texts say | How it's built now |
| --- | --- |
| Dunes as tall as mountains; a high hard sun on amber sand; the camera partway up the dune, above the city and still looking up | One great dune, about 750 m at its top, its crest running out of the frame, with more ranges behind it, hidden from here; four people on the near crest for size |
| Cities on giant moving platforms that keep ahead of the dunes | Two: Rani Kesar's, five linked decks 2.6 km long with about 39,000 homes, turning along a wide arc; and a poor one, 300 m long with about 1,270 |
| Every home rides in its own gimbal cradle and stays level | Homes hang one to a bay in racks 2 to 22 storeys high, a shell hood over each mouth. The rails and counterweights aren't modelled at this distance |
| On a failing platform the gimbals go first, so a tilted house is the first sign | The poor platform lists 4.5 degrees and some of its racks lean further |
| Broken cities are stripped for parts | Its hull plates are missing or patched, and some of its shells come from other cities |
| Shells: smooth, overlapping, rich ones polished, poor ones scoured matte | Lapped plates down the skirts of the hull, hoods over the homes; the queen's court is ring on ring of tall polished shells |
| No rain; tall cold surfaces sweat dew at night into gutters and tanks | Stands of tall ribbed blades, 45 to 130 m, a trough under each; a gutter under every rim; roof tanks with a painted family stripe |
| Wealth is deck space and tank-lines | The queen's city has open squares, bridges between its decks, cranes at the rails and people along them; the poor one piles homes to the edge and hangs shacks over the side |

Not built yet: the cup on the sill and the inside of a home, the queen's hall, the jammed lift under the failing platform, the buried city, the oasis, the sand lion. The people on the cities' decks are only specks.

**Numbers to build against:** crest line, slopes and heights are one formula, `ground(x, y)`, in the dune shot. The slip face stands at 33.5 degrees, the angle real dry sand rests at; the first version stood at about 50 and read as rock. The windward side climbs gently to the crest.

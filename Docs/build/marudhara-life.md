# Marudhara: how people live on the moving cities

Taken from the rulebook, story.md, key-scenes.md and character-look.md. Built so far in `Scripts/blender/kits/platform_city.py` and seen in one frame, `Scripts/blender/marudhara_dune_shot.py`.

| What the texts say | How it's built now |
| --- | --- |
| Dunes as tall as mountains; the camera low, looking up; blinding white noon | One great dune, about 650 m, with eight ranges behind it. It can be seen two ways, `--view high` or `--view low`, in two lights, `--look warm` or `--look noon`. The owner is choosing; nothing in the rulebook has changed |
| Cities on giant moving platforms that keep ahead of the dunes | Two: the queen's, 1,700 m long with 3,599 homes on five terraces, and a poor one 150 m long with 126 |
| Every home rides in its own gimbal cradle and stays level | On the poor platform each home hangs between two curved rails with a counterweight under the floor. In the queen's city they sit in racks, one to a bay; the rails there aren't modelled yet |
| On a failing platform the gimbals go first, so a tilted house is the first sign | The poor platform lists 4.5 degrees and some of its homes tilt with it |
| Broken cities are stripped for parts | Its hull plates are missing or patched, and some of its shells come from other cities |
| Shells: smooth, overlapping, rich ones polished, poor ones scoured matte | Every roof is lapped ceramic shells; the queen's court alone has a mirror polish: six great pointed shells, one behind the other |
| No rain; tall cold surfaces sweat dew at night into gutters and tanks | Great ribbed fins raked aft, up to 175 m, that make the city's outline; small fins, gutters under every rim, tanks with a painted family stripe |
| Wealth is deck space and tank-lines | The queen's city has street walls with deep arcades, halls, squares, awnings, banners and pennants; the poor one stacks homes three high |

Not built yet: the cup on the sill and the inside of a home, the queen's hall, the jammed lift under the failing platform, the buried city, the oasis, the sand lion, people on the big city's decks.

**Numbers to build against:** crest line, slopes and heights are one formula, `ground(x, y)`, in the dune shot. The slip face stands at 33.5 degrees, the angle real dry sand rests at; the first version stood at about 50 and read as rock. The windward side climbs gently to the crest.

# Marudhara: how people live on the moving cities

Taken from the rulebook, story.md, key-scenes.md and character-look.md. Built so far in `Scripts/blender/kits/platform_city.py` and seen in one frame, `Scripts/blender/marudhara_dune_shot.py`.

| What the texts say | How it's built now |
| --- | --- |
| Dunes as tall as mountains; the camera low, looking up; blinding white noon | One dune, 640 m, its crest running out of the top of the frame; sun high behind it, so the slip face is in cold shade |
| Cities on giant moving platforms that keep ahead of the dunes | Two: a big one 1,700 m long with 7671 homes, and a poor one 150 m long with 126 |
| Every home rides in its own gimbal cradle and stays level | Each home hangs between two curved rails with a counterweight under the floor |
| On a failing platform the gimbals go first, so a tilted house is the first sign | The poor platform lists 4.5 degrees and some of its homes tilt with it |
| Broken cities are stripped for parts | Its hull plates are missing or patched, and some of its shells come from other cities |
| Shells: smooth, overlapping, rich ones polished, poor ones scoured matte | Every roof is lapped ceramic shells; the queen's court alone has a mirror polish |
| No rain; tall cold surfaces sweat dew at night into gutters and tanks | Rows of tall fins with gutters under them, a gutter along every deck, tanks with a painted family stripe |
| Wealth is deck space and tank-lines | The big city has halls, fins and streets; the poor one stacks homes three high |

Not built yet: the cup on the sill and the inside of a home, the queen's hall, the jammed lift under the failing platform, the buried city, the oasis, the sand lion, people on the big city's decks.

**Numbers to build against:** crest line, slopes and heights are one formula, `ground(x, y)`, in the dune shot. Windward side 0.6 to 8 degrees, slip face about 50 degrees. A real slip face stops near 34 degrees; ours is steeper so that it stands like a wall and stays in shade at noon.

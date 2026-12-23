# Prologue animatic

A watchable cut of the whole prologue ("Only until the famine passes", in `Docs/chapters/01-still-water.md`). It's built and animated in Blender at true scale, rendered with Cycles, and finished with glow, letterbox, cards, subtitles and a synthesized soundtrack. It's for judging timing, staging and the turn the script cares about most: the bird burning the districts because it was commanded, then saving the girl because it chose to. The set exports to Unreal as the starting point for the real level.

## How to rebuild

```
python3 Scripts/blender/prologue/prologue.py --fast --stills        # one test frame per shot, quick
python3 Scripts/blender/prologue/prologue.py --engine cycles --fps 12 --res 640x360 --samples 8   # the frames (about 3 hours on 2 CPUs)
python3 Scripts/blender/prologue/post_prologue.py                    # glow, text, sound, MP4
python3 Scripts/blender/prologue/prologue.py --no-render --fbx       # the set as FBX for Unreal (city and machine)
```

Output goes to `Renders/blender/prologue/` (git-ignored): `frames/`, `timeline.json`, `prologue.blend`, `prologue_sound.wav` and `prologue_animatic.mp4`.

## The cut

About 2 minutes 40 seconds, inside the script's "2:15, or up to about 2:45 if its storyboard needs more room". The extra time goes to the save beat, as the script asks.

| Time | Shot | What it must show |
| --- | --- | --- |
| 0:00 to 0:05 | `black` | Black. One slow heartbeat. |
| 0:05 to 0:14 | `wide` | Fade up on the white city. Mahanagar. A thousand years ago. |
| 0:14 to 0:21 | `crowd` | The crowd, close. Hollow cheeks. Children too light on their mothers' hips. |
| 0:21 to 0:27 | `grains` | In the mouth of an empty granary an old man picks single grains out of the dust. |
| 0:27 to 0:33 | `king` | On the highest tower, the god-king closes his fist. |
| 0:33 to 0:37 | `sky` | The red sky ripples. |
| 0:37 to 0:43 | `burst` | Out of the clouds bursts the fire bird, wings wider than the city. |
| 0:43 to 0:52 | `sweep` | It sweeps low over the hungry districts, and they burn. |
| 0:52 to 1:00 | `machine` | From under the plaza rises an ancient machine: rings of bronze and glass round a needle. |
| 1:00 to 1:08 | `woman` | A woman on a high platform turns to the crowd with her hand held open. She lowers it. |
| 1:08 to 1:14 | `needle` | The needle drives into the stone. A beam of white light plunges into the planet. |
| 1:14 to 1:22 | `chains` | Chains of light whip up the beam and wrap the bird's wings. It turns toward her voice. |
| 1:22 to 1:30 | `drag` | The chains drag it down through the city. A tower cracks. |
| 1:30 to 1:40 | `save` | A stone falls toward a small girl. One sweep of the burning wing shatters it into sparks. |
| 1:40 to 1:46 | `under` | The bird is pulled into the ground. The chains stay taut and straining. |
| 1:46 to 1:52 | `still` | The red fades from the sky, and from the god-king's eyes. Total stillness. |
| 1:52 to 1:57 | `nomore` | No more kings. The crowd erupts. |
| 1:57 to 2:13 | `crawl` | Down with the girl among the cheering legs, to the glowing crack: palm, then ear. |
| 2:13 to 2:23 | `ear` | Close on her ear against the stone. Red light pulses in the cracks. Are you hurt? |
| 2:23 to 2:32 | `rise` | The camera rises up through the cheering city until the plaza is a white coin. |
| 2:32 to 2:40 | `title` | Black. FIVE HEARTS. The heartbeat turns into waves. |

The crawl (1:57 to 2:13) is playable in the game; here it's a camera at the girl's height. Spoken lines are subtitles. Cards: "Mahanagar. A thousand years ago." and the title.

## Sound

Everything is synthesized in `post_prologue.py`:
- the heartbeat under everything, faster in the fire and slower after, but never stopping;
- the distant crowd, muffled, which goes inside the girl's head during the crawl;
- the fire roar and crackle, the machine grinding, and the needle's impact;
- the scream with no sound (a low pressure swell);
- a wordless choir as the chains catch, and a slightly wrong one at the cheer;
- the long falling bass note, and waves over the title.

The five-note theme (MUS-01) isn't written yet, so the title has no flute.

## What's placeholder

- **People:** simple figures in the prologue's white-and-gold costumes (`character-look.md`); no faces or cloth.
- **The fire bird:** made of glowing feather blades. Its real design is still open (build list decision 10).
- **Fire, smoke and clouds:** solid shapes, not simulations.
- **Speed:** rendered at 12 frames a second and 640x360, so the full cut fits in a few hours without a graphics card. On the Brev machine or in Unreal it can run at 24 fps and full size.

## In Unreal

The city, the machine, the doors and the needle come across as the FBX set. The bird, the chains, the beam, the fire and the crowd become Niagara effects, MetaHumans and a Level Sequence. The camera list above becomes that Sequence's shot track. `timeline.json` keeps the timings and the heartbeat beats in one place.

## The Unreal cut (started 23 December 2026)

The opening now exists in the real level: nine cameras in `Scripts/prologue_shots.py`, joined into one moving cut by `Scripts/unreal/make_sequence.py`. It runs 57 seconds and covers the white city, the queue, the old man in the granary, the god-king, the red sky, the machine rising, the woman and the needle's strike. The bird's shots, the chains and everything after the strike aren't in it yet. `Scripts/blender/prologue/preview_shots.py` draws every camera quickly without a graphics machine.

**How it looks now:** the stone, plaster and bronze come from our own 4K sheets (`Scripts/unreal/make_textures.py`), so nothing in the picture is borrowed. The first shot starts on the south-west gate's balcony and rises over a broken parapet. The machine has pipes, bolts, chains, cables and glass you can see through. The streets are filled with ten kinds of house in the gates' own shape, small rib towers, a dry river with bridges, ruins, barricades and smoke (`Scripts/outer_city.py` and `Scripts/blender/kits/outer_kit.py`). The crowd is twenty-three different people (`Scripts/blender/kits/people_kit.py`). The outer city and the new people haven't been rendered in Unreal yet. Dust lifts off the doors as they open, and a ring of it rolls out from the blow.

**To render it:** `bash Cloud/render-opening.sh` for a quick 1280x720 look, or `bash Cloud/render-opening.sh Final` for 1920x1080.

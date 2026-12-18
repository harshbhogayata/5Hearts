# Plan

The full story is in [story.md](story.md), and the chapters, art direction, tech and budget are in [game-design.md](game-design.md). Both started in the Five Hearts doc on Claude; the copies here are the up-to-date ones for building.

## Decisions so far

- **Engine:** Unreal Engine 5.9 for the whole game, C++ first.
- **Look:** realistic, with MetaHuman faces.
- **Story:** Ink, run in Unreal with Inkpot. Three endings, about 40 choices that matter.
- **First release:** Part One (chapters 1 to 4) and a 2.5-minute trailer, for Windows.
- **Credits:** $1,000 of NVIDIA Brev credits for GPU time and AI generation.
- **Building:** Claude and Codex drive the editor through Unreal MCP. Level and gameplay work can run at low settings on a modest PC; MetaHumans, face animation and final renders run on a Brev L4 machine in Mumbai.

## Next steps

1. Test session on Brev: install Unreal 5.9 with `Cloud/`, check streaming lag from India, time one test render.
2. Check that Inkpot and Unreal MCP work with Unreal 5.9 in this project.
3. Look test: one MetaHuman close-up and one desert test level, judged side by side.
4. Update the budget in the doc with real hours from the test.

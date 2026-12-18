# Five Hearts

A cinematic story adventure with hard choices, set across five worlds and the space between them. The story comes in two parts; Part One (a prologue and 5 chapters) and a trailer come first.

- **Engine:** Unreal Engine 5.9, C++ first, with MetaHuman faces.
- **Story:** written in [Ink](https://www.inklestudios.com/ink/), run in Unreal with the [Inkpot](https://github.com/The-Chinese-Room/Inkpot) plugin.
- **Platform:** Windows.
- **Built with:** Claude and Codex driving the editor through Unreal MCP, plus Brev cloud GPUs for MetaHumans and final renders.

The core of the project:

- **[Docs/story.md](Docs/story.md):** the story in two parts: the world, the cast, every chapter, the endings and the big choices.
- **[Docs/bible/](Docs/bible/):** the story bible: world rules, characters, setups and payoffs, character look, and chapter breakdowns timed second by second.
- **[Docs/image-prompts.md](Docs/image-prompts.md):** prompts for photoreal concept art.
- **[Docs/game-design.md](Docs/game-design.md):** how it plays, art and sound, tech, the trailer, the production plan and the budget (being updated to the two-part story).
- **[Docs/plan.md](Docs/plan.md):** decisions so far and next steps.

## What's in here

| Folder | What it holds |
| --- | --- |
| `FiveHearts.uproject` | The Unreal project file |
| `Source/` | Game code in C++ (Heart Trust/Fear, choice log, and later saves and dialogue) |
| `Config/` | Engine and game settings |
| `Content/` | Unreal assets (stored with Git LFS; `Content/MetaHumans/` stays out of Git) |
| `Story/` | Ink chapter files |
| `Scripts/` | Python scripts that build things inside the editor |
| `Cloud/` | Scripts for the Brev GPU machine: desktop streaming, Unreal install, renders |
| `Docs/` | Plan and notes |

## Getting started

1. Install Unreal Engine 5.9 and Git LFS (`git lfs install`).
2. Clone this repo and open `FiveHearts.uproject`. Unreal builds the C++ code on first open.
3. In **Edit > Plugins**, turn on **Unreal MCP**, restart, then run `ModelContextProtocol.GenerateClientConfig ClaudeCode` in the editor console so Claude Code can drive the editor.
4. Read `CLAUDE.md` before asking Claude or Codex to build anything.

## Big files

GitHub refuses single files over 100 MiB unless they go through Git LFS, and a free account includes 10 GiB of LFS storage. MetaHumans and raw renders are far bigger, so they live on the Brev disk with a separate backup, not in Git.

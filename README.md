# Five Hearts

A cinematic story adventure with hard choices, set across five worlds and the space between them. Episode 1 (Part One, 4 chapters) and a trailer come first.

- **Engine:** Unreal Engine 5.9, C++ first, with MetaHuman faces.
- **Story:** written in [Ink](https://www.inklestudios.com/ink/), run in Unreal with the [Inkpot](https://github.com/The-Chinese-Room/Inkpot) plugin.
- **Platform:** Windows.
- **Built with:** Claude and Codex driving the editor through Unreal MCP, plus Brev cloud GPUs for MetaHumans and final renders.

The full story and game design live in the Five Hearts doc (see `Docs/plan.md`).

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

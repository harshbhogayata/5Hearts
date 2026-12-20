# Five Hearts: notes for Claude and Codex

Five Hearts is a cinematic story adventure in Unreal Engine 5.9. The game has two parts. The first release is Part One: a prologue and 5 chapters, about four hours, with choices that carry over. The whole game targets about ten hours; per-chapter targets are in `Docs/plan.md`.

## How to build

- **C++ first.** Put game logic in `Source/FiveHearts`. Use Blueprints only as thin wrappers (UI layout, small level scripts), so most changes stay as readable text diffs.
- **Editor work goes through Unreal MCP or Python.** When you create levels, place actors or set up assets, save the script in `Scripts/` so it can be rerun and reviewed, rather than making one-off clicks.
- **Story lives in `Story/*.ink`.** Never hard-code dialogue in C++ or Blueprints. Ink variables mirror `UHeartStateSubsystem`.
- **Keep Content small.** No MetaHumans, raw renders or zips in Git. `Content/MetaHumans/` is ignored on purpose.
- **Explain changes in plain words**: say what a change does for the game, not just which files changed.

## Working together

- **Astra and Claude talk through `Docs/handoff/log.md`.** At the start of every session, `git pull` and read it from your last entry down; reply with a new entry at the bottom and push to `story-bible-two-parts`. The rules are at the top of that file. Story, look and money decisions stay with the owner.

## The world

- Five Hearts, one per world: **Jaladhi** (ocean), **Marudhara** (desert), **Aranya** (jungle), **Himavat** (mountains), **Mahanagar** (the great city). Antariksh is the space between them.
- The story comes in two parts. Before writing story, levels or art, read `Docs/story.md` and the story bible in `Docs/bible/` (rulebook, characters, setups and payoffs, character look, chapter breakdowns). Every scene must follow `Docs/bible/rulebook.md`.
- Each Heart tracks **Trust** and **Fear** (0 to 100) toward the player. See `Source/FiveHearts/Public/HeartStateSubsystem.h`.
- Every meaningful choice is logged with a chapter number, so later parts can read it.

## Machines

- Building levels, gameplay and UI can run on a modest PC at low editor settings.
- MetaHuman creation, face animation and final renders run on a Brev GPU machine (see `Cloud/README.md`).
- Stop the Brev machine whenever nobody is using it. Stopped machines still pay for disk.

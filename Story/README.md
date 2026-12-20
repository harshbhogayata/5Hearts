# Story

Each chapter is one Ink file: `chapter00.ink` is the prologue, then `chapter01.ink`, `chapter02.ink` and so on. Shared variables live in `globals.ink`. Start a new chapter from `chapter_template.ink`.

Unreal reads these files through the [Inkpot](https://github.com/The-Chinese-Room/Inkpot) plugin from The Chinese Room. Inkpot is C++ source that goes in `Plugins/Inkpot/` and compiles with the project. Check that it builds against Unreal 5.9 before relying on it.

You can play a chapter without Unreal in [Inky](https://github.com/inkle/inky), inkle's free Ink editor, or check every branch from the command line with `Scripts/ink/check_story.mjs` (see its header).

The written chapter scripts in `Docs/chapters/` are where a chapter is reviewed and locked. Once a chapter is locked, its Ink file is the source the game runs, and it keeps the script's dialogue, scene order, emotional beats and choice consequences exactly.

## How a chapter file talks to the game

Ink only holds what the game has to say or wait for. Camera, lighting, animation and mix details stay in the chapter script and the level; Ink names them with short cue ids.

Only core Ink is used: knots, stitches, choices, gathers, variables, conditions, tunnels, tags and `INCLUDE`. No flows, no choice tags and no external functions, so any ink runtime (Inkpot, Inky, inkjs) plays the files the same way.

### Lines

- **Spoken line:** the speaker's name in capitals, a colon, then the line: `NEELA: Papa never cheated.` Names can have spaces (`WOMAN ON THE PLATFORM:`). Every spoken line gets a subtitle and, later, a voice file.
- **How it's said:** an optional tag, `# how: under her breath`. Lines Neela says inside the count or to herself also get `# inner`.
- **Breath counts:** a counted line during a free dive carries `# count: <n>`, for example `NEELA: Forty… forty-one… # inner # count: 40`. The game holds it until Neela's count reaches that number, then plays it.
- **Pauses:** `>>> wait <seconds>` also works between spoken lines, for a written pause.
- **Blank lines:** Ink sometimes outputs an empty line, for example when a story ends right after a choice. The game skips them.
- **Stage directions** that the game doesn't need are Ink comments (`// He eats it.`), so the file still reads like the script.
- **Lines that aren't spoken and aren't commands** are not allowed. The checker flags them.

### Commands

A line that starts with `>>>` is an instruction to the game, never shown to the player.

| Command | What the game does |
| --- | --- |
| `>>> scene <id>` | A new scene starts: load or move to that place and time. One per knot, at the top. If the place is already loaded, there's no cut; the id just marks the new scene |
| `>>> control on` / `off` / `look` | Full control; none; or look-only (the camera turns, Neela can't move) |
| `>>> do <action>` | The player performs a gameplay action (`pinch_straw`, `pry_coil`, `row_to_palm`). Ink waits until it's done. Optional `key=value` details follow, for example `>>> do hold_hand min=12`. `auto=<seconds>` means that if the player hasn't done it by then, the game does it for them and carries on. `nudge=<seconds> bark=<knot>` means that if the player hasn't done it by then, the game plays that bark as a hint and keeps waiting. Prompted actions work under `control look` too |
| `>>> start <action>` / `>>> stop <action>` | Begin an ongoing action the player keeps doing while people talk (mending a net, pulling at the beam), without waiting; `stop` ends it. A `stop` for an action that isn't running does nothing, which happens when a save loads in the middle of a scene |
| `>>> reach <marker>` | Wait until the player reaches a place in the level |
| `>>> wait <seconds>` | Wait: for timing in no-control stretches, or a written pause between lines |
| `>>> cue <kind> <id>` | Start something and carry on without waiting. Kinds: `music`, `sound`, `camera`, `anim`, `vfx`, `light`, `text` (an on-screen title or caption, with the words after the id) |
| `>>> roam <area>` | Free play in an area. The choices that follow are triggers, not dialogue options (see below). `nudge=<seconds> bark=<knot>` works here too: if the player lingers that long, the game plays the bark as a hint. `auto=<seconds>` means the area closes by itself after that long (a band strikes up, a race starts): the game takes its one sticky exit for the player. The same roam line can come again later in the area with a different hint; play carries on |
| `>>> stretch begin <id>` / `>>> stretch end <id>` | A counted stretch of sea use starts or ends (see "The sea's counts" below). Neither waits |

### Choices

- **Dialogue choices** are shown as normal: `* [Tell him why it matters]`.
- **Hidden choices** start with `@` and are never shown as text. The game picks them itself (`@timeout` is described below):
  - `@trigger:<id>` when the player walks into or uses something in a `>>> roam` area (an optional conversation, an object to look at, the exit);
  - `@stand` and `@silent`, the "do nothing" answers. They're hidden while timers run. With timers paused (an accessibility setting), the game shows them as **Remain standing** and **Say nothing**, so doing nothing stays a choice.
- **Timed choices:** the line just before the choices carries `# timer: <seconds>` and `# timeout: <n>`, where `<n>` is the number of the choice (counting from 1) the game picks when time runs out. The decision-timer setting can stretch the time (extended) or remove it (paused). While a choice is paused, the game also stops anything that would otherwise run out, such as breath.
- **Choices that close at a place:** instead of a timer, the line before the choices can carry `# until: <marker>` with `# timeout: <n>`. The choices stay up while the player moves, and if they reach the marker without choosing, the game picks choice `<n>`. Timer settings don't apply, because the player is in control.
- **`@timeout`** is a hidden choice the game picks only when time runs out or the marker is reached, for a do-nothing answer that has no words and doesn't need showing when timers are paused.
- **Roam areas** loop back to themselves after each trigger. Optional content uses once-only choices (`*`), so each plays once. The exit uses a sticky choice (`+`). A trigger the player needs to get on (two of three must be done before the exit opens) is sticky with a test that hides it once it has played, `+ {not tara_turn} [@trigger:tara]`, so the area always offers a way on.

### The sea button

From Chapter 2, Neela has one sea button. Holding it keeps a current, carries a boat, lifts something or shields someone. A normal press, held, at any depth, asks: her hand is open, the water pulses once, twice, and the sea answers on the third. A quick tap, then a fresh press before the answer arrives, commands: her hand closes, and it's instant and twice as big. A full squeeze on a pressure-sensitive trigger is an optional shortcut for the command, calibrated per player and off unless they turn it on. In toggle mode a tap starts the hold and the next tap releases it, and the command has its own remappable input. A release used to leap, a completed ask, an interrupted hold and a scene change all clear a pending second press, so a command never carries over by accident. Diving has its own input. Ink only says `>>> do hold_sea`; which hand is the player's to decide. `pulses=2` waits only for the second pulse, so lines can play during a hold before the next `>>> do hold_sea` waits for the answer. Each chapter's script says when the command is live (in Chapter 2, from scene 11; before that, every press asks).

### What the game remembers

Every meaningful choice sets a variable declared in `globals.ink`, named for its chapter: `~ ch01_wire = "gave"`. The game watches every variable that starts with `chNN_`, and when one changes it logs it with `RecordChoice` and the chapter number. When a chapter loads, the game copies the logged choices back into these variables, so later chapters can test them: `{ch01_papa == "truth": …}`. A choice nobody reached stays `""`.

Variables only one chapter needs stay in that chapter's file, not in `globals.ink`.

Heart values change only through the `trust_` and `fear_` variables in `globals.ink`.

#### The sea's counts

The sea's trust and fear follow how Neela uses her hands over a stretch of play, not single presses. Each chapter's script says which stretches count, and Ink marks each one with `>>> stretch begin <id>` and `>>> stretch end <id>`. Only completed asks and commands count; a hold let go before the sea answers counts as nothing. After each counted stretch, when the game reaches `stretch end`, it writes the completed asks and commands it saw into `sea_asks` and `sea_commands`, before it carries on. Ink then adds the chapter's step to `trust_` (more asks) or `fear_` (more commands), adds neither on a tie, and sets both back to 0:

```ink
>>> stretch end spire
{
- sea_asks > sea_commands:
    ~ trust_jaladhi += 2
- sea_commands > sea_asks:
    ~ fear_jaladhi += 2
}
~ sea_asks = 0
~ sea_commands = 0
```

Keep at least one line between that block and the next choice: Ink runs the logic just before a choice early, before the game has written the counts. Nothing outside a stretch counts. The counts and the values are saved with each checkpoint, so reloading never applies a stretch twice.

### Barks

Short lines the game plays on its own, outside the main story, live in a separate file per chapter, for example `chapter01_barks.ink`: failure lines ("Greedy."), retries, and pools of ambient calls. The game runs it as a second story. Each bark is a knot named for the event that plays it (`fail_dive_breath`, `harbour_call`) and ends with `-> END`; the game jumps to the knot it needs. A pool is one knot that uses Ink's shuffle, so it picks a different call each time. Barks can use `cue` and `wait`, and never set `chNN_` variables.

# Handover: 18 December 2026

What a new Claude session needs to pick up Five Hearts without rereading the old chat.

## The project

- **Five Hearts:** a cinematic, choice-driven story game in three parts (12 chapters). The first release is Part One (4 chapters) plus a 2.5-minute trailer, aimed at the owner's portfolio and later Steam.
- **Story and design:** `Docs/story.md` (universe, worlds, characters, all three parts, ending) and `Docs/game-design.md` (how it plays, chapters, choices, art, tech, cloud machine, trailer, plan, budget). They began in a Claude doc at https://claude.ai/artifact/SZrGxZMJpnrkH71SFrUURa, which still describes the old Godot plan. The repo copies are the current ones.
- **Look:** realistic, with MetaHuman faces. Story inspirations: Interstellar, Avatar, The Last of Us, Dune, Game of Thrones, Baahubali, Marvel. Villains are rational, heroes morally right, and it ends in contentment.

## Decisions made

1. **Unreal Engine 5.9 for the whole game**, C++ first. Godot was dropped on 18 December.
2. **Claude and Codex build through Unreal MCP**, which ships with Unreal (5.8+) and runs inside the editor over local HTTP. So the agent has to run on the same machine as the editor (the Unreal Assistant panel can run Claude Code or Codex directly).
3. **Brev cloud GPU** for MetaHumans, face animation (MetaHuman Animator runs on Linux since 5.8) and renders. The chosen machine is a GCP L4 in Mumbai (asia-south1): 32 GB RAM, 8 CPUs, can be stopped, $1.07/hr plus about $0.06/hr for a 300 GB disk (prices checked 18 December). Streaming uses Sunshine on the machine and Moonlight on the owner's laptop; scripts are in `Cloud/`.
4. **Budget:** $1,000 of Brev credits (the balance showed $1,000.00 on 18 December). The current estimate is $400 for Part One and $600 for Parts Two and Three, assuming levels and gameplay are built on the laptop.
5. **Windows only.** No browser version, because Unreal's web export uses the mobile renderer.
6. **Video models:** LTX-2.5 for a few wide shots. MiniMax H3 was dropped.

## Open questions to ask the owner first

1. **Ink or not?** The owner said "Ink was when it was 2D". Ink is only the dialogue and choice script format, not visuals: The Chinese Room (Vampire: The Masquerade – Bloodlines 2) made Inkpot to run Ink inside Unreal. The alternative is Unreal-native dialogue (data tables plus C++). Explain this in plain words and let the owner decide. `Story/` currently holds Ink files.
2. **Can the owner's laptop run Unreal for level building?** They said Unreal runs but MetaHuman doesn't. If level building has to happen in the cloud too, add roughly $320 per part, and the $1,000 only covers about Part One.
3. **Deploy the Brev machine?** Not deployed yet. Name `five-hearts-unreal`, GCP L4 Mumbai, 300 GB disk, about $1.13/hr. Clicking Deploy also consents to sharing deployment details with Google Cloud, so get an explicit yes first. The owner's Chrome is connected to Claude in Chrome and signed in to Brev.
4. **Update the Claude doc** to match the repo (all-Unreal)?
5. **Write Chapter 1** next?

## Other options checked on Brev (18 December)

| Machine | Price/hr | Note |
| --- | --- | --- |
| A10G, India (AWS), 32 GB RAM | $1.75 | 60% more than the L4 |
| L40S, India (AWS) | $2.68 | Too expensive |
| L40S, Crusoe, 147 GB RAM | $1.74 | Can stop; outside India; good for render batches |
| RTX 6000 Ada / A6000 / L40 (MassedCompute, Hyperstack) | $0.61–1.20 | No stop/start and fixed ports: avoid |

## How the owner likes to work

- Explain things in plain words by what they do.
- Check facts before answering; don't guess and correct later.
- Ask before making a decision on their behalf. They don't mind questions.
- Pitch ideas briefly before writing anything long.
- They mostly read on a phone, so keep replies short.
- Start a fresh session for each new piece of work.

## Not done yet

- The C++ and the `Cloud/` scripts haven't been compiled or run (no Unreal or GPU was available). Test them in the first Brev session.
- Inkpot hasn't been checked against Unreal 5.9 (its notes list 5.7).
- No chapter scripts, levels or assets exist yet.

# Handover: 18 December 2026 (second session)

What a new Claude session needs to pick up Five Hearts without rereading the old chats.

## The project

- **Five Hearts:** a cinematic, choice-driven story game in Unreal Engine 5.9, in two parts. The first release is Part One (a prologue and 5 chapters) plus a 2.5-minute trailer, aimed at the owner's portfolio and later Steam.
- **Where things are:**
  - [story.md](story.md): the two-part story (draft 3).
  - [bible/rulebook.md](bible/rulebook.md): the world's rules, look and scale, and timeline.
  - [bible/characters.md](bible/characters.md): wants, wounds, secrets and arcs.
  - [bible/setups-and-payoffs.md](bible/setups-and-payoffs.md): every setup, payoff, quiet scene and goosebumps moment.
  - [bible/character-look.md](bible/character-look.md): costumes, which need significant work.
  - [bible/chapter-01.md](bible/chapter-01.md): the prologue and Chapter 1 timed second by second.
  - [image-prompts.md](image-prompts.md): concept-art prompts.
  - [game-design.md](game-design.md): older design notes, partly out of date.
- **Pages the owner reads on their phone** (claude.ai artifacts, private to the owner):
  - Story bible: https://claude.ai/artifact/N1Z55Fb3cy21K4eyHHujHw
  - Image prompts: https://claude.ai/artifact/1ArCgigie6tLSYKxwMW619
  - Story draft 3 with the rejected code sketches: https://claude.ai/artifact/VvguQh7Nw3SbfQ3BmJpEm3
  - The original Claude doc (still the old Godot plan): https://claude.ai/artifact/SZrGxZMJpnrkH71SFrUURa

## Decisions made this session

1. **Two parts, not three.** Part One ends like Baahubali's Kattappa moment: Bhairav, the sworn protector, carries Varun onto the enemy ship. "Because I love you both." Part Two opens with the answer.
2. **Storytelling from Rajamouli's Baahubali and RRR:** emotion first, goosebumps every 10 to 15 minutes, hero entrances, a big shock halfway through each part, backstory as flashback, a Baahubali-scale war at the end, and a Dhurandhar-style bittersweet last scene.
3. **Indian names** for characters and worlds (table at the end of story.md). The world and Ink variables in `Source/` and `Story/` are renamed to match.
4. **Ink stays** as the script format.
5. **Lessons from the review and from criticism of the new Avengers film:** the hero acts, Part Two has one goal, a smaller cast, a rule for every twist, room to breathe, and everyone in the finale set up earlier.
6. **Look:** as grand as Mahishmati, one giant per world. Modern drowned towers are fine (it's 1,000+ years in the future). Underwater should feel like Avatar's.
7. **Characters:** covered, tech-first costumes, faces only in key shots, not Indian in look, inspired by Aquaman's Atlantis and Wakanda's underwater city but further in the future. Several image rounds failed (see character-look.md); the owner rated the best so far "12 out of 100".
8. **Voices:** Sarvam's Bulbul v3 would cost roughly ₹2,600 (about ₹1,250 to ₹5,800) for both parts with retakes. It's billed separately from Brev, the audio can ship commercially, and it has no emotion control.

## Where the world visuals got to

- **What works:** prompts that give the world's context (its history and what its gods did), then describe one layered shot: a human story in the foreground, a god's presence, history stacked in layers, a colossal ruin, other planets in the sky. Shopping-list prompts give busy, generic images.
- **Jaladhi reference (the owner's favourite so far):** a serene colossal stone head with a radiant crown and a raised stone hand pouring a waterfall, a salvage town clinging to it, clear turquoise water showing drowned temples and a collapsed high-speed rail viaduct, the sea god glowing underneath, a salvage boat lowering a diver's cage in the foreground, and two planets in the sky. The prompt is at the top of [image-prompts.md](image-prompts.md). To push it further: make the sea god read as one creature rather than ribbons, and make the town smaller so the head feels bigger.
- **Marudhara:** the first try was "meh". The lion in the storm was too literal, and the frame had no clear focal point. Pick this up next.
- **Ideas pitched, not yet answered:** grandeur from impossible things the gods caused (the Held Sea, a standing wall of water kilometres high on Jaladhi; dunes rolling like slow tsunamis; a forest that migrates; mountains that breathe), and Neela holding up the falling Held Sea as her first act as Bound in Chapter 2.
- **Gemini vs ChatGPT:** the owner found Gemini's results more generic.

## Open questions for the owner

1. **Character look:** keep iterating on Neela in the new direction. The owner was asked for two or three images that are "100 out of 100" for them, which would help a lot.
2. **Look test:** should the first Unreal look test be an underwater shallows scene with Neela instead of the desert? (Asked, not answered.)
3. **Laptop:** which GPU and how much RAM? Epic recommends 32 GB RAM and an 8 GB+ DirectX 12 card for Unreal 5.9; Lumen and Nanite need roughly an RTX 2000-series or newer.
4. **Brev machine:** not deployed. `five-hearts-unreal`, GCP L4 Mumbai, 300 GB disk, about $1.13/hr. Deploying also consents to sharing deployment details with Google Cloud, so get an explicit yes. A cloud session can't reach the owner's Chrome, so they'd click Deploy themselves or use the desktop app.
5. **New story ideas awaiting approval:** the Salt Strike and Kiran, Shamsher as a Sonagarh survivor, the spires built from Jaladhi salvage, Varun as Heart-touched, Kamala and the Listeners, Zoya absorbing Ishaan's role, Ratnapuri and the Gate.
6. **The old Claude doc:** update it or retire it?

## How the owner likes to work

- **Short messages:** they read on a phone. Explain in plain words by what things do.
- **No pop-up question cards.** They lose the context; ask in the chat instead.
- **Check facts before stating them, and ask before deciding for them.** They don't mind questions.
- **Pitch briefly before writing anything long,** and give overviews before details so they can iterate.
- **Photoreal images only.** They want visuals they can judge, so code-drawn sketches are out. They react to images and push hard on quality.
- **A fresh session for each new piece of work.**

## Not done yet

- The C++ and `Cloud/` scripts haven't been compiled or run.
- Inkpot hasn't been checked against Unreal 5.9 (its notes list 5.7 and 5.8).
- Chapters 2 to 12 haven't been broken down; no Ink scripts, levels or assets exist yet.
- game-design.md still describes the three-part story.

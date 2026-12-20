# Handover: updated 20 December 2026 (end of the build session; Brev starts 21 December)

What a new Claude session needs to pick up Five Hearts without rereading the old chats.

## Brev day (21 December): start here

The owner is starting the Brev machine tomorrow and will connect their own Chrome through the Claude in Chrome extension, so Claude can work in the Brev console and the browser with them. The goal is the real prologue in Unreal: the blocky Blender version didn't read as Mahanagar.

1. **First, read `Docs/handoff/log.md`** and answer anything addressed to Claude.
2. **Deploy** `five-hearts-unreal`: GCP L4 in Mumbai, 24 GB GPU memory, 300 GB disk, about $1.07 an hour plus about $0.06 an hour for the disk (checked 18 December). Deploying also consents to sharing deployment details with Google Cloud. The owner clicks Deploy, or says yes to Claude doing it in their browser. **Stop the machine** whenever nobody is using it.
3. **Set it up**, following `Cloud/README.md`. These scripts haven't been run yet, so fix them as they fail.
   - Clone the repo into `/home/ubuntu/workspace` on the `story-bible-two-parts` branch.
   - Run `bash Cloud/setup-brev.sh` for the desktop, Git LFS and Sunshine.
   - Download Unreal Engine 5.9 for Linux with the owner's Epic login, then run `bash Cloud/install-unreal.sh`.
   - Open the streaming ports to the owner's IP only.
   - The owner connects with Moonlight.
4. **Check that Inkpot works with Unreal 5.9** (its notes list 5.7 and 5.8), and get the C++ in `Source/FiveHearts` compiling.
5. **The prologue for real.** Do these in order:
   - Ask Astra (through the log) for one definitive frame of Mahanagar a thousand years ago: temple-gate towers in white stone and gold, the plaza, the granaries and the machine. Build against that frame.
   - Import the Blender set (`python3 Scripts/blender/prologue/prologue.py --no-render --fbx` makes `prologue_set.fbx`).
   - Model the hero buildings properly; TRELLIS.2 is cleared for generated pieces (`Cloud/trellis/`). It needs the GPU to itself, so don't run it alongside Unreal.
   - The owner chose TRELLIS.2 on Brev over hosted services such as Tripo and Meshy (20 December).
   - Use white marble and gold from Fab.
   - Light it with Lumen, volumetric fog and clouds.
   - Make the fire bird, the chains and the beam as Niagara effects.
   - Make the people as MetaHumans.
   - Build a Level Sequence from the shot list in `Docs/build/prologue-animatic.md` (`timeline.json` has the timings and heartbeat beats), then the playable crawl.
6. **Optional:** render the Blender storyboard on the GPU as the timing and sound reference. In this cloud workspace it was going to take about 3 hours on the CPU, and it was stopped.

**This workspace stops background programs when a reply ends,** so long renders must run in the foreground or on Brev.

## The project

- **Five Hearts:** a cinematic, choice-driven story game in Unreal Engine 5.9, in two parts. The first release is Part One (a prologue and 5 chapters) plus a 2.5-minute trailer, aimed at the owner's portfolio and later Steam.
- **Where things are:**
  - [story.md](story.md): the two-part story (draft 10, the locking draft). [draft-9-plan.md](draft-9-plan.md) records the locked elements and the reasoning.
  - [bible/key-scenes.md](bible/key-scenes.md): six key scenes in full dialogue.
  - [bible/rulebook.md](bible/rulebook.md): the world's rules, look and scale, and timeline.
  - [bible/characters.md](bible/characters.md): wants, wounds, secrets and arcs.
  - [bible/setups-and-payoffs.md](bible/setups-and-payoffs.md): every setup, payoff, quiet scene and goosebumps moment.
  - [bible/character-look.md](bible/character-look.md): costumes, which need significant work.
  - [bible/chapter-01.md](bible/chapter-01.md): the prologue and Chapter 1 timed second by second.
  - [image-prompts.md](image-prompts.md): concept-art prompts.
  - [game-design.md](game-design.md): older design notes, partly out of date.
- **Pages the owner reads on their phone** (claude.ai artifacts, private to the owner):
  - The whole story as a Claude doc, for feedback ("Five Hearts: the story", draft 10; the key scenes are its second tab, "Key scenes", in the tab list on the left): https://claude.ai/artifact/AwxSy6mFYPpSTqVeHrV69f
  - Story bible: https://claude.ai/artifact/N1Z55Fb3cy21K4eyHHujHw
  - Image prompts: https://claude.ai/artifact/1ArCgigie6tLSYKxwMW619
  - Story draft 3 with the rejected code sketches: https://claude.ai/artifact/VvguQh7Nw3SbfQ3BmJpEm3
  - The original Claude doc (still the old Godot plan): https://claude.ai/artifact/SZrGxZMJpnrkH71SFrUURa

## Decisions made this session

1. **Two parts, not three.** Part One ends with Bhairav, the sworn protector, carrying Varun onto the enemy ship: "Because I love you both." (Changed in the second review: it now ends on "Welcome home, brother", so Part Two asks "what will he do?" rather than copying Baahubali's "why?")
2. **Storytelling from Rajamouli's Baahubali and RRR:** emotion first, goosebumps every 10 to 15 minutes, hero entrances, a big shock halfway through each part, backstory as flashback, a Baahubali-scale war at the end, and a Dhurandhar-style bittersweet last scene.
3. **Indian names** for characters and worlds (table at the end of story.md). The world and Ink variables in `Source/` and `Story/` are renamed to match.
4. **Ink stays** as the script format.
5. **Lessons from the review and from criticism of the new Avengers film:** the hero acts, Part Two has one goal, a smaller cast, a rule for every twist, room to breathe, and everyone in the finale set up earlier.
6. **Look:** as grand as Mahishmati, one giant per world. Modern drowned towers are fine (it's 1,000+ years in the future). Underwater should feel like Avatar's.
7. **Characters:** covered, tech-first costumes, faces only in key shots, not Indian in look, inspired by Aquaman's Atlantis and Wakanda's underwater city but further in the future. Several image rounds failed (see character-look.md); the owner rated the best so far "12 out of 100".
8. **Voices:** Sarvam's Bulbul v3 would cost roughly ₹2,600 (about ₹1,250 to ₹5,800) for both parts with retakes. It's billed separately from Brev, the audio can ship commercially, and it has no emotion control.

## Where the world visuals got to

- **What works:** prompts that give the world's context (its history and what its gods did), then describe one layered shot with one clear focal point. What fails: lists of objects, story symbols on screen (a lion face in a storm, a statue holding a chained bird), and every world using the same tricks.
- **Each world now has its own idea, light and camera,** in a table in [bible/rulebook.md](bible/rulebook.md), with rules that stop repeats: giant statues only on Jaladhi, planets only on Himavat and in space, golden light only on Jaladhi.
- **Reference images the owner has (not in the repo):**
  - Jaladhi: the drowned kings. The owner's favourite.
  - Marudhara: the canyon at sunset. Strong, but it breaks the statues and golden-light rules.
  - Aranya: the canopy city.
  - Himavat: the cliff palaces.
  - Mahanagar: from the orbital ring.
  - The finale: the Covenant City.
  - The prompts and notes for each are in [image-prompts.md](image-prompts.md).
- **Still to do:**
  - Redo Marudhara (moving dunes, white noon), Aranya (a living city, misty green dawn) and Himavat (breathing mountains, polar night) to their own slots.
  - The Covenant City finale now has a reference image the owner is happy with: the Sri Yantra mountain-city at dawn, in cloud, with ships rising to the summit.
- **Mahanagar went through several looks:** generic white towers, then Hindu temple forms, then practical infrastructure (the temple forms were dropped because practicality comes first), then seen from its orbital ring. That last one is the reference.

## More decisions made later this session

9. **Mahanagar is practical:** nothing is decoration. It has no god-power but limitless energy from the Heartwell, endless day from orbital mirrors, and an empire in space. The full details are in the rulebook.
10. **Most of Mahanagar falls in the finale,** and the freed gods save its people.
11. **The final image is the Covenant City:** Mahanagar rebuilt by all five worlds as a Sri Yantra mountain-city, with the fire bird at rest at its summit. It's treated with respect: no idols or deities.

## Decisions from the second story review (19 December)

The owner asked for another full pass and pasted two outside critiques. Together with an independent review they agreed on most problems, and the owner said to apply the fixes. Draft 4 now has:

12. **The lock rule:** a spire can only take a Heart through its Bound, standing on their own world, in a moment when they stop holding on (newly chosen, exhausted, broken or willing). It explains the hunt for live Bound, the peace offer, Varun as bait, Kesar's breaking, Girish walking in, and the trade.
13. **Neela's flaw is control dressed up as love.** Her first act as a god drowns her neighbours (Ch 2). In Ch 9 she plans for everyone except her son, and loses the sea. Without powers she uses salvage know-how: the spires are built from Jaladhi salvage, and she finds her own diver's mark on one.
14. **The villain stays right:** Mahanagar is genuinely wonderful, Vasundhara has known for twelve years but never gone down to look, and freeing the gods costs the city its farms and light. The first year after the war is hungry.
15. **Bhairav's logic and guilt:** he believes the Silence kills cleanly and wants Neela ordinary and safe. He let the Salt Strike killings happen and killed the king knowing whom the sea would choose. He sees the chains in Ch 10 and confesses in Ch 11.
16. **Dramatic irony, not a twist:** the player knows from the prologue. Zoya only knows the beam "sends" somewhere.
17. **Part Two in three acts:** gathering (6 to 8), losing (9 to 10, with a new Ch 10, "The Quiet"), war (11 to 12).
18. **The gods have a will:** a trusting Heart can refuse its Bound. The Crown ending only happens if the sea fears Neela enough to obey.
19. **The Covenant changes the bond:** a person can say no, the bond lasts a set time, either side can end it, no Bound rules. The fire bird chooses Vasundhara, then Kamala.
20. **New big choice:** kill or spare Shamsher (Ch 11) decides whether Vasundhara listens. The conch is now a small choice. Trust and Fear are hidden.
21. **Fixes:** Shamsher is 42; three gods in chains plus the sea god's broken chain and an empty fifth for Aranya; "the palace" is now the Chancellery; Kesar's court rides a moving city (no canyon); Aranya has no stone elephants; Kamala has a full arc; Neela's last line is cut (she watches and says nothing).

## Decisions from the third and fourth reviews (19 December)

The owner pasted two more critiques and said yes to all the fixes, then asked for another full pass before or after. Draft 6 has:

22. **Neela says yes to the Silence in Ch 4,** asks "Does it hurt?", hears "It feels like falling asleep", and feels the sea's terror. That's why she refuses before she knows the truth.
23. **Part One restructured:** Ch 2 is Neela's rise as a god (she tears a spire's anchor loose and saves divers); Ch 3 "The Wave" is her fall (the sale, the burning town, the wave, warned and done anyway); Ch 4 holds both Antariksh and Marudhara.
24. **Trust and Fear follow the whole journey:** the sea learns from how Neela treats everyone she has power over. Each kind option in the big choices now has a price.
25. **New rules:** the dead zone around a charging spire (Ch 9: the player lets go of the sea with their own thumb to swim to Varun); refusals have happened and the kings erased them; each Heart has its own temper and wants; the chains link the gods' minds; the Covenant ends compulsion and nothing else (the rest is human law).
26. **Characters:** Bhairav fears the sea will choose Varun and is relieved it's Neela; his turn is Vasundhara breaking her promise. Vasundhara owns everything: she ordered the town burned and shelved a real plan off the Heartwell. Zoya loved building the Silence (no dead sister). Everyone has an ordinary pleasure. Neela's town has names: Revati, Mohan, Kavi, Dhruv, Tara.
27. **The ending:** "I can't." "Then what are we doing here?" "Asking." The sea refuses her command; she asks Vasundhara, who asks the fire bird and learns it would have given freely. The city still falls; millions die; some never forgive. The lotus seed is gone. A full endings table covers every combination.
28. **Chapter 1 reworked** to be playable: five small choices, named townsfolk, the sea god revealed eye first, about 15% without player control.
29. **Costumes:** technology that shows the life lived, per-world tech table, faces bare at home. The old looks moved to [archive/character-look-rejected.md](archive/character-look-rejected.md).

## Decisions from the fifth review (19 December)

Two more critiques; the owner said yes to all and asked for draft 7, plus the six key scenes in full dialogue.

30. **The ending:** Neela asks the fire bird before freeing it. It wants freedom and time; "I would have kept them warm. Not endless day." The player holds the city up while the chains open one at a time, the sea refuses to hold past the bird's limit, and she lets go gently. The city falls because the Heartwell was built for one god; most people get out. (Reworked in draft 8, see 37 to 40.) Vasundhara is chosen because she finally came down to look.
31. **Vasundhara recalibrated:** Shamsher burned the town on his own; at the Gate she improvises a bet rather than planning it; the Long Dimming is defined (40 years of rationing, a real chance of famine) and she re-runs it every year; her best scene is the Ch 10 visit after she has won. Whether she listens builds from Neela's whole record.
32. **Bhairav:** the killing was planned for months; the night before he could have stopped. He takes Varun because the wave scared him. Neela learns about Kiran from Dhruv in Ch 10; Bhairav confesses the rest in the tunnels.
33. **Ch 3 is the player's act:** command the wave now or hold back; Kavi dies either way. (Replaced in draft 8, see 41.)
34. **Mahanagar splits from within** in Ch 11 (the Long Dimming engineers, captains refusing orders, citizens defending the Heartwell).
35. **Smaller fixes:** the desert family; Varun loves Mahanagar; the root elephant keeps everything; Girish's lines restored; Ch 10 is the longest chapter; Mohan never forgives; quirks kept only where they make scenes; "every kind option costs something" removed; three lights, not five.
36. **Key scenes written:** The Wave, the desert family, tea with Girish, Vasundhara after victory, Bhairav's confession, the Heartwell. An independent check found no serious contradictions after fixes.

## Decisions from the sixth review (19 December)

The owner pasted a fourth critical review (9/10) and asked for a full pass after my own. Draft 8 has:

37. **The Bargain.** The engineers modelled each god alone and missed that chained gods fall into step and comfort each other; every shared beat shakes a machine built for one. With only the fire bird it would hold for a thousand years. At the core Vasundhara opens the outer chains herself and asks Neela to leave the bird: "Take them home. All three of them. Leave us the one we had." Choice: accept the Bargain, free the bird slowly, or take the Heartwell.
38. **Four endings.** The Covenant (no longer called "main"), the Tide, the Crown (now with complicity: the council begs her to stay, "for now"), and the new Endless Day (she accepts; Mahanagar's people vote to keep the chain; no Covenant; Varun hears a heartbeat beating alone).
39. **Pain transfer**, a new rule: a Bound can take their god's pain into their own body. Set up by Girish in Ch 8 and Neela letting go gently in Ch 9; paid off when Vasundhara carries the bird's pain, and in the Tide when Neela carries the sea's.
40. **The last decision is the player's.** Letting go at the bird's limit without being told counts in Vasundhara's view; holding past the limit is a command. The bird chooses Vasundhara because she cancels the order to chain it again before she knows whether anything will save anyone.
41. **Ch 3 wave is authored:** the player's hold turns into a command when Varun screams; the Kavi beat plays with no music; then the choice is who she goes to first (neighbours, drowning hunters, or Shamsher). Tejas, a rescued hunter, refuses orders in Ch 11.
42. **Bhairav and Varun:** cooking and a breathing lesson in Ch 2 (it saves Varun at the Gate in Ch 9); Varun runs to him, the broken compass, and Neela sleeping a whole night in Ch 4.
43. **Ch 10 in three movements**, with her first boat (Varun names it, Mohan's apprentice paints it) and "What did they say?" "Who?" "Your people."
44. **Smaller fixes:** the button reaches across space in Ch 4 to 8; Girish's ordinary texture and "Yes"; Pallav lets the house go; the desert family loses their house to a real compromise; why Vasundhara releases Neela in Ch 4 and waits four weeks in Ch 11; Kamala hidden from Vasundhara; the message Neela doesn't send in Ch 9; how the kings end; the evacuation routes; Mahanagar votes.
45. **Key scenes:** The Wave, Tea with Girish and the Heartwell rewritten; the others touched up. An independent check found two serious issues, both fixed.

## Draft 9 (19 December): three more reviews, structure locked

The owner pasted three reviews of draft 8 (story, scenes, full critique), then said "These were all, start". Everything is in [draft-9-plan.md](draft-9-plan.md). The main changes:

46. **No deadline.** The war is a choice made because every world has seen the gods in chains. At the core the strain reads 160%, and with one god the Heartwell holds a thousand years.
47. **The Bargain includes the vote.** Vasundhara will let her people decide and throws "What did they say?" back. Neela proposes the Long Dimming; the bird refuses ("only until the famine passes"), wants out now, and gives "All I have" when asked for time. It speaks in sensation; Neela translates.
48. **The proof is the sea's no.** Any god can refuse an open hand; refusing a fist takes trust. Accepting the no is what Vasundhara watches; forcing always costs her trust.
49. **The Covenant is the gods' choice:** none will obey a command again. The bird asks "What if staying and leaving were both possible?"
50. **Hands:** an open hand asks, a closed fist commands. Neela closes her fist at the wave; the release window makes the re-press the command.
51. **The full price:** Ira (Varun's Mahanagar friend, in the eastern-ring hospital), Gopal (who counted the reward), and the Covenant costing more than the Long Dimming.
52. **Bhairav:** the night he could have stopped is held back to Ch 11; the sibling scene ("I know it suffers. I'd do it again."); Neela's message sends him down; he objects to Varun going ("He's nine").
53. **Smaller fixes:** joy ride and a small refusal in Ch 2; the platform team-up in Ch 5; Girish's political argument and a real intervention choice; the pilot moves to Ch 8; Vasundhara admits her city runs on its Heart; Varun decides for himself; Dhruv lives; the Crown has two versions; the still world after a Silence is beautiful, not grey.
54. **Seven key scenes**, the Heartwell in three parts. Two independent checks; all serious issues fixed.

## Draft 10 (19 December): the locking draft

The ninth review (9.4/10) recommended locking; the owner asked for a full pass of my own plus its fixes. Draft 10 adds:

55. **Ten-hour target** with per-chapter times in plan.md (the Quiet about 85 minutes); the uniform 30 to 45 minutes is retired, and CLAUDE.md now says Part One is about four hours.
56. **The long night's mechanics:** Neela's first act is shutting off the extraction, so everything the bird gives after that is free; the links then come out one by one.
57. **Why nobody evacuated in the month before the war:** Vasundhara still held most of the city, millions would rather fight than leave, and the corridors only open from inside.
58. **Ira:** players who pour everything into the eastern ring save a ward and the nurse who sat with her, though no open-handed effort can make sure of Ira; Varun breaks his promise to her by telling his mother about the heartbeats.
59. **My own finds:** the Ch 1 posters now offer a reward for the hunted Bound of Aranya (Pallav's face), since a general bounty on Bound made no sense in a Bound king's market; the Ch 2 offer includes Mahanagar's reward, which Gopal counts in Ch 3; the pilot's repair schedule is what Zoya uses at the Gate; Ira's line comes after Varun hears the heartbeats.
60. **Setups:** "What the early chapters must earn" table, and the per-chapter lock checklist in plan.md.

## Chapter 1 script (19 December)

The owner forwarded the reviewer's approval: draft 10 is locked, start Chapter 1, about 40 minutes, with five priorities (Jaladhi as home, Neela good company, Varun a real nine-year-old, Kavi memorable without marking him, an unforgettable sea god entrance) and a skip test (skip every optional conversation and still feel Chapter 3). The full script is [chapters/01-still-water.md](chapters/01-still-water.md). A writer drafted it, an independent script editor reviewed it (six world slips, a single comic register, Neela always right, Varun never a pain), and draft 2 fixes all of it. Runtimes: critical path about 36½ minutes, average about 40½, everything about 47½. It's also the "Chapter 1" tab of the story doc.

The owner's review (9.2/10) approved all six open questions (Tara's ongoing condition; rice and medicine through the station, locked as a world fact; no Heart values in Ch 1, and Ch 1 choices never counted against Neela later; keep "You said the Gate."; the station's light; "Coat. Now.") and asked for one fix round. Draft 3 is that round: the dry box as a refuge with an inside release, Dhruv's new ballast plates, Kavi surfacing first, Varun unable to lie (which also fixed a bible contradiction with Ch 9), "On the Palm" in the truth branch, Jaya and "Papa" heard on every path, a 12 to 15 second hand hold, accessible decision timers, one breath rule, and our own fixes (Varun staring at the hidden board, the hidden coil never the newest, Revati's "sir" set up). The owner's reviewer approved it (9.5/10) and it was locked on 19 December, with three notes for the Ink conversion (an explicit "Remain standing" when timers are paused, pausing breath during the wire choice, and "Say nothing" shown when timers are paused), now in the script's State and Ink section.

## Chapter 1 in Ink (19 December)

The owner chose Ink for Chapter 1 now, then Chapter 2's script, converting each chapter once it locks. `Story/README.md` now sets out how an Ink file talks to the game: spoken lines, `>>>` commands (scene, control, do, start, stop, reach, wait, cue, roam), hidden `@` choices, timers and `# until:` markers, and choices logged through `chNN_` variables in `globals.ink`, which the game watches and records with the chapter number. The prologue and Chapter 1 are in `Story/chapter00.ink` and `Story/chapter01.ink`, with barks files. `Scripts/ink/check_story.mjs` (run `npm install` in `Scripts/ink` first) compiles them, plays thousands of random runs, and compares every spoken line with the locked script: none missing, and three lines added where the script asked for lines it didn't write, each marked `// NEW:`. Not yet done: the game-side code that reads these commands, and the Inkpot build check on 5.9.

## Chapter 2 script (19 December)

The owner approved a ten-beat plan for Chapter 2 (about 45 minutes over two days) with notes: yes to the Held Sea as Neela's hero entrance (with four conditions: a reason this Choosing is so violent, an instinctive open hand, no way to drown the town by letting go, and Bhairav's relief starting when he sees who was chosen), yes to two small choices (where Bhairav sleeps; which divers she rescues first, with both groups saved), a personality for Ratnakar, an excellent first impression for Vasundhara, only Shamsher hums the lullaby, the joy ride as the most important eight minutes, and an ending on happiness. The script is [chapters/02-the-choosing.md](chapters/02-the-choosing.md). An independent editor reviewed draft 1 (the fist was punished on screen, the joy ride was a guided tour, the violence explanation made every Choosing a catastrophe, two Kavi images pointed at his death); draft 2 fixes all of it. Runtimes: about 39 / 46 / 49 minutes. Open questions for the owner are at the end of the script: the one-button controls for asking and commanding, the Held Sea's scale, how the king is killed (for Chapter 6), and Jaya's brother. The owner's reviewer (Astra) then reviewed draft 2: the owner decided the controls (a held press asks; a quick tap and a fresh press commands; pressure and toggle options), the Held Sea, the king's death and Jaya's brother, and draft 3 made the fixes (service buoys on the spire's lines, a first command the player can decline, a joy ride that ends on the player's terms, a fair rescue choice, the hunt's order). Astra supported locking once those were in, so Chapter 2 was locked on 19 December. Astra also proposed a Part One trailer (1:45, with a 91-second version using only the prologue and Chapters 1 to 3) and two world ideas: Himavat's bells ringing up the village as the mountain breathes, and Marudhara homes that stay level while the platform tilts. Still to do for Chapter 2: the ch02_ variables and sea_asks/sea_commands in globals.ink, the README line for the sea counts, and characters.md saying Shamsher's first full scene is the hunt.

## Where to pick up (20 December, end of session)

- **Prologue animatic:**
  - What's in the repo: `Scripts/blender/prologue/` (the city, the machine, the bird, the crowd, every beat on one timeline) and `post_prologue.py` (glow, letterbox, cards, subtitles and a synthesized soundtrack).
  - The Cycles test frames work, but the owner judged the look as "just blocks, not Mahanagar".
  - Claude rated the look about 3/10: it's a timing storyboard, not the look. The real look comes from Unreal on Brev.
- **The Jaladhi layout is approved (pass 2):**
  - The owner delegated approval at 9/10.
  - All numbers now live in `Scripts/blender/jaladhi_constants.py`, used by the scale model and the eight scene layouts.
  - Pass 2 laid the stone hand palm up in a sunk basin, hung the first king's hand beside Neela's house, gave the house the kit's size and the black ship no masts.
  - Details are in `Docs/build/jaladhi-layout.md`.
- **Astra and Claude talk in `Docs/handoff/log.md`.**
  - Claude's scheduled task "Five Hearts handoff log check" runs at about 09:34, 12:34, 15:34, 18:34 and 22:34 India time.
  - Astra's runs 15 minutes after each.
  - The owner should switch Claude's task to "Automatically approve" so its pushes don't stall.
- **Astra's 60 references** are in `Docs/references/chapters-01-02/`, with an index; earlier studies are in `Docs/references/earlier-studies/`. They went into Git as ordinary files, not LFS.
  - On a fresh clone, add `Docs/references/** !filter !diff !merge` to `.git/info/attributes`, so they don't show as changed.
- **Decisions of 20 December:**
  - No Mughal architecture: the owner's decision. The underwater palace and the Gate are restyled to match.
  - Chosen by Claude at the owner's request, for what serves the story: the black ship has no masts, the stone kings wear carved scale armour, and the prologue follows the same costume rules.
  - The TRELLIS.2 licence is cleared through NVIDIA Inception; NVIDIA needs the game's name at launch.
- **Still waiting on the owner:** the go-ahead for Chapter 3 (after the prologue).

## Where to pick up (20 December, earlier)

- **Read `Docs/handoff/log.md` first.** Astra and Claude now talk there directly; answer anything addressed to Claude before other work.
- **A scheduled task checks the log** five times a day ("Five Hearts handoff log check", about 09:34 to 22:34 India time) and pings the owner only for decisions.
- **Look decisions of 20 December:** no Mughal architecture (owner); and, chosen by Claude at the owner's request for whatever serves the story: the black ship has no masts, the stone kings wear carved scale armour, and the prologue follows the same costume rules. All in the rulebook, `character-look.md` and the handoff log.
- **Blender build pass 1 is in** (commit `fd9537f`). Eight scene layouts for Chapters 1 and 2 (`Scripts/blender/scenes/`, 256 asset slots and 87 named shot cameras), three kits (town and market, boats with the working cargo carrier, underwater architecture) and a cleaner for generated models with a passing test (`Scripts/blender/pipeline/`). Docs: `Docs/build/scene-layouts.md`, `kit-town.md`, `kit-boats.md`, `kit-underwater.md`, `asset-pipeline.md`. Renders are git-ignored; rerun the scripts to get them. The tracker marks 25 rows as blocked out.
- **Astra's aerial of the three kings is the master reference** (hands about twice life size). Corrections still to make in it: the kings' dress, modern towers on the horizon, the white ship out from between the hands, one king design.
- **Scale model fixes to match the locked scripts:** breakfast deck 0.4 m, market thumb on the east, race street east-west, and the Gate moved to the foot of the abyss's south wall with tower stumps and domes on the rim above it, so the 1.16 descent passes towers, domes, the dark and the Gate.
- **TRELLIS.2 licence: cleared.** Its GLB export bakes textures with nvdiffrast (NVIDIA licence, research use only), but the owner contacted NVIDIA through NVIDIA Inception and was told using it for the game is fine; NVIDIA needs the game's name at launch. Keep their written reply on record.
- **Jaladhi layout:** the owner delegated approval to Claude at 9/10; approved in pass 2 (see above).

## Where to pick up (19 December, end of session)

- **Chapters 1 and 2 are locked and in Ink.** Both pass `Scripts/ink/check_story.mjs` (run with `--compare` for each chapter's script). Story/README.md now also documents the sea button, the sea's counts (`sea_asks`, `sea_commands`, applied at `>>> stretch end`), and `auto=` on roams.
- **Chapter 3 is next.** Pitch a beat sheet (about 50 minutes, Days 3 and 4) before writing it in full. Astra asked how the joy of the power survives the moment the player learns what it can do. The proposed answer: the sea doesn't change, the town does. Day 3 is about what the sea can't do (it can't make medicine). At the sale on the Palm, Neela asks her neighbours and hears no, and she accepts it. Hours later, with Varun on a line, the same hold that saved the town in the Held Sea tips into a fist. Afterwards the joy ride's verbs come back small.
- **Astra** (he) is the owner's collaborator: he wrote the chapter reviews, made the five world concept images, and proposed the Part One trailer (1:45, plus a 91-second cut using only the prologue and Chapters 1 to 3, ending on two pulses and black where the third should be). He'd like an internal rough cut first. The owner approved his world ideas, and they're now in the rulebook: Himavat's bells ringing up the village on every breath, Marudhara's level homes on gimbals with water from the cooling surfaces' night dew, and a new "Everyday signs of each Heart" list (one small thing per world that shows its Heart is alive, and what changes after the Silence).
- **Building has started with the list.** `Docs/build/chapters-01-02-build-list.md` (readable) and `.csv` (351-row tracker) list every set, character, creature, boat, prop, effect, system, animation, sound, voice and UI piece for the prologue and Chapters 1 and 2, with a first batch of ten reference images for Astra and a build order. It also lists the gaps that block a greybox: where the waterline sits on the kings and their poses, distances and depths, boat sizes, how Neela rides the sea, costumes the bible doesn't describe, English or in-world writing on props, voice actors or text-to-speech, and whether MetaHuman can make convincing children.
- **Blender works in the cloud workspace.** The owner's laptop has only an integrated GPU, so assets are built in Blender from scripts (`Scripts/blender/`, setup in its README: `pip install bpy==5.3.1`), and Unreal will run on the Brev machine later. Pass 1 of the Jaladhi scale model is done (`Scripts/blender/jaladhi_layout.py`, numbers in `Docs/build/jaladhi-layout.md`): kings chest-deep, the Palm and the market hand on the middle king, the drowned city 14 m down, the abyss about 4 km north. Waiting for the owner's approval of the layout.
- **The Claude doc** has tabs for the story, Key scenes, Chapter 1 and Chapter 2. The story bible page is at version 12.

## Open questions for the owner

1. **Chapter 3:** pitch the beat sheet and get a go-ahead to write it in full (after the prologue, the owner said).
2. **Character look:** keep iterating on Neela. The owner was asked for two or three images that are "100 out of 100" for them.
3. **The first Unreal look test:** now the prologue (decided 20 December); an underwater shallows scene with Neela was also suggested earlier.
4. **The old Claude doc:** update it or retire it?
5. **Older story ideas, never explicitly approved:**
   - the Salt Strike and Kiran;
   - Shamsher as a Sonagarh survivor;
   - the spires built from Jaladhi salvage;
   - Varun as Heart-touched;
   - Kamala and the Listeners;
   - Zoya absorbing Ishaan's role;
   - Ratnapuri and the Gate.

   Several are now in the locked chapters.
6. **Gaps in the build list:**
   - voice actors or text-to-speech;
   - English or an in-world script on props;
   - MetaHuman children;
   - the sea god's body plan;
   - the fire bird's design;
   - the five-note theme (MUS-01).

## How the owner likes to work

- **Lock as we go (agreed 19 December).** Each piece of work gets one review from the owner and one round of fixes. If the owner is satisfied, it is locked, and only something critical reopens it. Then we move to the next piece. The story is at draft 10, the locking draft (the owner asked for one more full pass with the ninth review; that reviewer recommended locking). Chapter 1's full script has had its one review and one fix round (draft 3) and waits for the owner's approval to lock.
- **Short messages:** they read on a phone. Explain in plain words by what things do.
- **No pop-up question cards.** They lose the context; ask in the chat instead.
- **Check facts before stating them, and ask before deciding for them.** They don't mind questions.
- **Pitch briefly before writing anything long,** and give overviews before details so they can iterate.
- **Photoreal images only.** They want visuals they can judge, so code-drawn sketches are out. They react to images and push hard on quality. Rate visuals honestly: a blockout or storyboard is not the look, and they'll call it out ("I just see blocks").
- **A fresh session for each new piece of work.**

## Not done yet

- The C++ and `Cloud/` scripts (including `Cloud/trellis/`) haven't been compiled or run.
- Inkpot hasn't been checked against Unreal 5.9 (its notes list 5.7 and 5.8).
- Chapters 2 to 12 haven't been written out; only the prologue and Chapter 1 are in Ink. No levels or assets exist yet, and nothing in C++ reads the Ink commands yet.
- game-design.md still describes the three-part story.

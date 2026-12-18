# Five Hearts: game design

> **Partly out of date (18 December 2026).** The story is now two parts rather than three, with Indian names, new characters and a new chapter list. Where this file disagrees with [story.md](story.md) or the story bible in [bible/](bible/), those win. Old names here map to new ones in the table at the end of story.md. The tech, cloud, trailer and budget sections still hold, except that Part One is now a prologue and 5 chapters.

## At a glance

Five Hearts is a cinematic story game in three parts. You play Kessa, a diver chosen by her ocean world’s living soul, and every choice changes who trusts you, who survives, and whether the Hearts end up freed or ruled.

|  |  |
| --- | --- |
| Genre | Cinematic story adventure: exploring, dialogue choices and action set pieces |
| The feel we’re after | Hard choices like The Walking Dead, desert scale like Dune, ocean wonder like Avatar. We copy the feeling, never the designs |
| Structure | 3 parts of 4 chapters each. Chapters run 30 to 45 minutes, about 7 to 9 hours in total |
| Who you play | Kessa for most of the game, plus short playable chapters as Ari, Pell and Corvan |
| Look | Realistic 3D in big worlds, with MetaHuman faces in gameplay and cutscenes. Cutscenes play live in the engine, with AI video for a few wide shots |
| Engine | Unreal Engine 5.9 for the whole game, C++ first, with the story written in Ink |
| Platforms | Windows download on itch.io, with the trailer as your portfolio link. Steam later |
| First release | Part One (4 chapters) and a 2.5-minute trailer |
| Replay value | 3 endings, around 40 choices that matter, and a Heart that remembers how you treated it |

## How it plays

Every chapter mixes exploring, talking, choosing, Heart powers and action, and the game remembers everything you do.

**The core loop**

1. **Explore.** Walk through 3D scenes with a cinematic camera and examine things. Optional story moments are hidden around, like old letters, salvage, or Ari’s drawings.
2. **Talk and choose.** Conversations offer up to four replies, with a timer when things are tense. Saying nothing counts as a choice. Big decisions slow time down so the moment lands.
3. **Heart powers.** These only work on Kessa’s own world. She can raise water, calm waves, call leviathans and sense life. Off her world, the power icons go dark, so you feel as helpless as she does.
4. **Action.** Set pieces use simple inputs: a direction, a timed press, a hold. Anyone can finish them, and a mistake restarts you a few seconds back.
5. **Puzzles.** Light puzzles built into the world: flooding chambers, steering currents, timing dune waves.

**Signature systems**

- **The Heart remembers.** Each time Kessa uses the ocean’s power, you choose how: by asking gently or by commanding it. The game quietly tracks two values, Trust and Fear. High Trust unlocks new powers and the best ending. High Fear makes the power stronger but colder, and leads toward the darkest ending. Pell’s jungle Heart works the same way in his chapters.
- **People remember.** Kessa’s relationships with Ari, Corvan, Pell, Ilka, Juno, Lio and Teodric all shift with your choices, and the screen notes it: “Pell will remember that.” These relationships decide who helps in Part Three and who survives it.
- **Switching characters.** Short chapters let you play as Ari exploring Meridian’s palace, as Pell defending Verda with full jungle powers, and as Corvan in the flashback to the flood.
- **Choice recap.** Each chapter ends with a summary of your big choices. Once the game is online, it also shows what share of players chose the same.

## Part One: The Choosing

Part One teaches every system on the ocean world, then strips Kessa’s powers away in space and in the desert. It runs about 2.5 hours.

| Chapter | Setting and who you play | What you do | Big choice |
| --- | --- | --- | --- |
| 1. Still Water | Nerith’s salvage town and a drowned city. Kessa | Opening cinematic of Meridian silencing its Heart a thousand years ago. Salvage-dive tutorial, home life with Ari, and Ari nearly drowning until the sea lifts him | Tell Ari how his father really died, or protect him from it. Changes Ari’s trust |
| 2. The Choosing | The Tide Festival on a floating city. Kessa | The festival, King Oren’s assassination, water rising around Kessa, her first Heart power, fighting beside Corvan and a leviathan chase through coral cathedrals | Trust Corvan, or try to run alone with Ari. Changes Corvan’s trust and the chase route |
| 3. The Reach | Juno’s ship, the Bad Idea, out in space. Kessa, with no powers | Hiding from a Meridian patrol in a stealth sequence, Juno’s jokes, and Voss’s broadcast to all five worlds | Answer Meridian’s public offer with “yes”, “maybe” or “never”. Changes how Voss treats Kessa in Part Two |
| 4. Glass and Sand | Calder’s canyon city and the deep desert. Kessa | Training with Ilka, meeting Pell, the oasis scene where Kessa first feels the Heart, the sandstorm battle fought without powers, and Corvan’s betrayal | Mid-battle, save Ilka’s soldiers or protect Pell. At the end, fire at Corvan or lower the gun; if you fire, he carries the scar into Part Three |

## Part Two: The Silence

Part Two lets you play the people around Kessa. The team wins one battle and loses the war. It runs about 2.5 hours.

| Chapter | Setting and who you play | What you do | Big choice |
| --- | --- | --- | --- |
| 5. Brother | Meridian’s glass palace. Ari, then Corvan in flashback | As Ari: exploring the palace, Voss’s kindness, and the heartbeat under the floor at night. As Corvan: the flood, saving his sister, twenty years as Oren’s champion and the assassination | As Ari, accept Voss’s gift (a pendant from her drowned village) or refuse it. Decides whether Voss will listen to Ari in Part Three |
| 6. Verda | Pell’s jungle world. Kessa, then Pell | Canopy rivers and tree-cities, Ilka learning to climb, Lio crash-landing. As Pell: the battle of Verda with full jungle powers. Then Meridian’s second assault and Ilka’s death | Let Lio join the team, or leave him in the jungle. If you leave him, Juno brings him back later, but he trusts you less |
| 7. The Mountain Who Said No | Ossir’s cliff cities above the clouds. Kessa | Climbing between hanging cities, an avalanche escape and the debate with King Teodric | Respect Teodric’s choice, or try to stop him by force. If you respect it, he gives you a map of Meridian’s old tunnels that opens a safer route in Part Three |
| 8. The Trade | A Meridian dreadnought in the Reach, then Nerith. Kessa | Reunion with Ari, the conversation with Voss (your answers decide whether she listens later), the Silence firing, and Ari’s discovery | As the Heart is torn away, say goodbye gently or fight to hold on. Goodbye raises Trust; fighting injures Kessa and raises Fear |

## Part Three: The Heartwell

Part Three pays off every choice: who comes to help, who survives and how it ends. It runs about 2.5 hours.

| Chapter | Setting and who you play | What you do | Big choice |
| --- | --- | --- | --- |
| 9. The Gift | Nerith and Meridian in the golden age. Kessa | Free power everywhere, Lio’s proof of the Heartwell, Teodric’s grief, confronting Voss and Corvan turning | Reveal the truth now, or wait and gather proof first. Revealing now brings more allies but more riots; waiting means fewer riots and fewer allies |
| 10. Everyone Comes | Calder, Verda and Ossir. Kessa, with one Pell scene | Winning back each world: Ilka’s old soldiers, the cliff-dwellers, and Pell’s beasts led by Moss. Who answers depends on choices from Parts One and Two | Choose who leads the fleet, Juno or Corvan. Decides who is in danger during the battle |
| 11. The Battle of the Reach | Space aboard the Bad Idea, then Meridian’s gates. Kessa and Juno | Flying through the armada, Lio’s confession, Corvan opening the gates from inside | Save the ship’s crew or push for the gates. If Kessa’s trust with Juno or Lio is low, one of them can die here |
| 12. The Heartwell | Kilometres beneath Meridian. Kessa, Ari, Pell, Lio and Teodric | The descent into the cathedral of machines, Corvan holding the door, breaking the chains, and Meridian’s Heart waking in rage | The final choice decides the ending (see Choices and endings below) |

## Choices and endings

Three hidden scores carry across all three parts: the Heart’s Trust, the Heart’s Fear, and whether Voss has learned to listen. Together with each companion’s trust, they decide which of three endings you can reach.

**The three endings**

| Ending | How you reach it | What happens |
| --- | --- | --- |
| The Covenant (main ending) | High Heart Trust, and Voss has learned to listen through Ari’s pendant and your talk on the dreadnought | Voss takes the rage of Meridian’s Heart and dies at peace. The Hearts go home and Kessa proposes the Covenant. This is the story as written |
| The Tide | High Heart Trust, but Voss won’t listen | Kessa steps into the core herself and takes the rage. She dies, and the Ocean Heart chooses Ari. Voss lives to face trial and rebuild Meridian. Bittersweet |
| The Crown | High Heart Fear | Kessa uses the freed Hearts’ power to crush Meridian’s Heart and keeps command of all five worlds. The wars stop because nobody dares oppose her. The last shot is Ari watching her, afraid. The darkest ending |

**The choices that matter most**

| Part | Choice | What it changes |
| --- | --- | --- |
| Every chapter | Ask the Heart, or command it | Heart Trust versus Heart Fear |
| One | Tell Ari the truth about his father | Ari’s trust, and how he reacts to Corvan later |
| One | Trust Corvan, or run alone | Corvan’s trust and how hard his betrayal hits |
| One | Answer Meridian: yes, maybe or never | Voss’s first impression and her tone in Part Two |
| One | Save Ilka’s soldiers, or protect Pell | Ilka’s or Pell’s trust, and who gets wounded |
| One | Fire at Corvan, or lower the gun | His scar, and whether he forgives himself in Part Three |
| Two | Ari accepts or refuses Voss’s pendant | Whether Voss listens to Ari in the Heartwell |
| Two | Let Lio join, or leave him | Lio’s trust, and how fast he can break the chains |
| Two | Respect Teodric, or try to stop him | The tunnel map that opens a safer route in Part Three |
| Two | Say goodbye to the Heart, or fight to hold it | Heart Trust versus Heart Fear |
| Three | Reveal the truth now, or wait | More allies versus more riots |
| Three | Juno or Corvan leads the fleet | Who is in danger during the battle |

**Who lives and dies.** Ilka and Teodric die in every version. Voss survives only in The Tide. Juno or Lio can die in the battle, and Corvan can die holding the door, if Kessa’s trust with them is low.

## Art and sound

The look is realistic 3D. Tiny figures against enormous landscapes give the scale, and light tells the story. Faces are MetaHumans everywhere, so a character looks the same in a close-up and in the gameplay around it.

**Each world’s look**

| World | Colours | Light and mood | How its Heart shows |
| --- | --- | --- | --- |
| Nerith | Deep teal, black, glowing cyan | Sunbeams in water, glowing life in the deep | Slow tides of light drifting far below the surface |
| Calder | Amber, bone white, glare off glass dunes | Heat haze, vast empty space, total silence | Shimmer patterns rolling across the dunes |
| Verda | Emerald, gold, firefly green | Light broken by the canopy, mist on rivers in the sky | Pulses of light running through roots and vines |
| Ossir | Slate, ice blue, white | Thin cold air, clouds below your feet | A slow glow breathing inside the ice |
| Meridian | White stone, gold, glass | Bright, clean and sterile, with no wild life anywhere | Hidden: a faint red pulse under the streets |
| The Reach | Black, violet, starlight | Lonely and quiet | None. This is why the Bound are powerless here |
| The Heartwell | Deep red and amber | Five chained lights in a cathedral of machines | The Hearts themselves, suffering |

**Characters.** The main human cast is built in MetaHuman Creator, which gives realistic faces and a full face rig. The same MetaHumans appear in gameplay and cutscenes. The leviathans, Moss and other creatures start as reference sheets, become 3D models through an image-to-3D model on Brev, and get custom rigs. Background humans are rigged with Mixamo. Act scenes out yourself on phone video to use as motion reference.

**Cutscenes.** Cutscenes play live in Unreal’s Sequencer with the game’s own MetaHumans, which costs nothing per shot. The heaviest close-ups can be pre-rendered on a Brev GPU and played as video. LTX-2.5 makes the few shots the engine can’t do well: the prologue, the Heart visions and the biggest wide shots, with no faces up close.

**The rule.** Chase the feeling of Dune’s desert and Avatar’s ocean, but never copy their designs, creatures or shots.

**Music.** One simple five-note main theme, with a variation for each Heart: low and whale-like for the ocean, dry drums for the desert, playful for the jungle, deep horns for the mountains, cold synth for Meridian. When a Heart is silenced, its variation drops out of the score, so players hear the loss before anyone says it.

**Sound.** Silence is a weapon. A silenced world has no ambient sound at all.

**Voices.** AI voices are cheap and fine for building and testing. For the final release, consider human actors for Kessa and Ari, because emotion carries this game. Steam requires you to disclose AI-generated art and voices.

## Tech

Unreal Engine 5.9 runs the whole game and Ink runs the story. Unreal and MetaHuman are free until a game earns $1 million.

- **Engine:** Unreal Engine 5.9. Game code is C++, with Blueprints only as thin wrappers, so most changes are readable text. Claude Code and Codex drive the editor through Unreal MCP, which ships with Unreal and runs inside the editor.
- **Graphics:** Lumen lighting and reflections, Nanite geometry and virtual shadow maps for the realistic look, with MetaHuman faces in real time.
- **3D assets:** MetaHuman Creator makes the human cast. Claude writes Blender and Unreal Python scripts that build the worlds and clean up models, and TRELLIS.2 or Hunyuan3D on Brev turns reference images into creatures and props.
- **Story:** each chapter is one Ink file, the language built for branching stories. Unreal runs it through Inkpot, The Chinese Room's open-source plugin. Its notes list Unreal 5.7, so check early that it builds with 5.9.
- **Saves:** an autosave at every scene, plus a log of every choice. Each part reads the previous part’s save, so choices carry over.
- **Platforms:** Windows only. Unreal 5.9 can export to browsers experimentally, but only with its mobile renderer, so the realistic look stays on Windows and the trailer is your portfolio link.
- **Steam later:** $100 per game, paid back once the game earns $1,000. Steam requires you to disclose AI-made art, video and voices that players see or hear.
- **Who builds what:** Claude writes the C++ code, the Ink scripts, the editor and Blender scripts and the cloud scripts, and works in the editor through Unreal MCP. You build the MetaHumans, set up the big shots, direct, review and play-test. Codex can act as a second coder and tester.

## The cloud machine

MetaHumans, face animation and final renders run on a rented Brev GPU, because your laptop can’t handle MetaHuman. Your laptop only shows the cloud machine’s screen.

**Why it can run in the cloud.** MetaHuman 5.8 brought MetaHuman Animator to Linux, so face animation from voice lines or phone video works on Brev’s Linux machines. Only single-camera body capture still needs Windows.

**The machine.** An L4 on Google Cloud in Mumbai: 24 GB of video memory, 32 GB of RAM and 8 CPU cores, $1.07 an hour plus about $0.06 an hour for a 300 GB disk (prices checked 18 December 2026). It can be stopped without losing data; the disk keeps billing while it’s stopped.

**The steps**

1. **Test session, 2 to 3 hours (about $3 to $4).** Create the machine, run the scripts in `Cloud/`, install Unreal 5.9, stream the desktop with Sunshine and Moonlight, and check the lag from India. Time one test render.
2. **Make the cast, about 20 hours.** Build about 10 main characters in MetaHuman Creator, about 2 hours each.
3. **Animate the faces.** Record the voice lines first, then let MetaHuman Animator turn each line into face animation. Act key moments out on phone video when a line needs more than the voice gives.
4. **Set up the big shots.** Camera, lighting and face animation in Sequencer. Most play live in the game.
5. **Pre-render only what needs it.** Shots too heavy to play live render from the command line with no screen attached. If the L4 is too slow, move render batches to an L40S.
6. **Stop or delete the machine.** Download everything when a session ends, then stop it; delete it when a sprint ends.

**Working rules**

- Do the MetaHuman work for a part in one 2 to 3 week sprint.
- Use GPUs built for graphics (L4, L40S). H100s and A100s are built for AI training.
- Machines that can only be deleted, not stopped, keep billing until you delete them, so avoid them.

## The trailer

A 2.5-minute trailer for Part One, built from the game’s own cutscenes. It doubles as the movie pitch.

| Time | Shot | Sound or line |
| --- | --- | --- |
| 0:00–0:08 | Black screen | A slow heartbeat |
| 0:08–0:20 | A glassy ocean at dawn. Ari dives, and the sea lifts him back up | The ocean Heart’s theme, very quiet |
| 0:20–0:35 | One shot of each world: ocean, desert, jungle, mountains, the city world | Text: “Five worlds. Four living Hearts.” |
| 0:35–0:55 | The Tide Festival. King Oren falls, every wave stops, water rises around Kessa and her eyes turn deep blue | The music cuts to silence, then a single low note |
| 0:55–1:10 | Voss on every screen, crowds cheering | “Your worlds will be quiet, and you will be free.” |
| 1:10–1:25 | A sandstorm the size of a continent hits Meridian’s fleet | The desert theme on drums |
| 1:25–1:35 | Kessa alone at the oasis, feeling the Heart for the first time | “It’s afraid.” |
| 1:35–1:55 | Fast cuts: the leviathan chase, the Bad Idea dodging a patrol, the Silence spire falling, the dunes freezing | The theme building to full |
| 1:55–2:05 | Corvan carrying Ari onto the Meridian ship | “Because I love you both.” |
| 2:05–2:12 | Voss, close up | “Show me a better trade.” |
| 2:12–2:25 | Title card | FIVE HEARTS. Part One: The Choosing |
| 2:25–2:30 | Kessa’s hand on still water, and the water ripples back | One heartbeat |

## Production plan and budget

Ship Part One and the trailer first, for about $400 of the $1,000. This assumes levels and gameplay are built on your own laptop, with the Brev GPU used only for MetaHumans, face animation and renders. The test session will replace these estimates with real hours.

**Phases** (rough timings, assuming 15 to 20 hours a week)

1. **Look test, 2 weeks.** One MetaHuman character in a test desert level, shown live and as a pre-rendered close-up, plus one LTX-2.5 wide shot, cut together to check they match.
2. **Playable first chapter, 4 weeks.** Chapter 1, complete from start to finish.
3. **The rest of Part One, 8 to 10 weeks.** Chapters 2 to 4 with all models, animation, voices and music, including the 2 to 3 week close-up sprint.
4. **Trailer and launch, 2 weeks.** The trailer, the Windows release on itch.io, and gathering feedback.
5. **Part Two, about 3 months.** Chapters 5 to 8.
6. **Part Three, about 3 months.** Chapters 9 to 12.

**How the $1,000 of Brev credits splits**

| Item | Part One | Parts Two and Three | Notes |
| --- | --- | --- | --- |
| 3D models | $40 | $60 | Creatures and props made from images on Brev |
| Images and reference sheets | $30 | $40 | Concept art, textures and character sheets |
| LTX-2.5 wide shots | $100 | $160 | About 2 minutes of finished shots per part; in-engine cutscenes cost nothing |
| Brev GPU time | $110 | $190 | MetaHumans, face animation and renders on the Mumbai L4 at $1.07 an hour |
| Cloud disk | $30 | $50 | 300 GB at about $0.06 an hour, kept through each 2 to 3 week sprint |
| Voices | $30 | $50 | Open voice models |
| Music and sound | $20 | $30 |  |
| Trailer and upscaling | $40 | – |  |
| Spare for redos | – | $20 |  |
| **Total** | **$400** | **$600** | **$1,000** |

**The video maths.** About two minutes of finished AI video per part, keeping about 1 take in 6, means about 12 minutes of generated video. LTX’s own paid service charges $0.09 a second at 720p and $0.15 at 1080p, so the worst case is about $110 per part at 1080p. Running LTX-2.5 yourself on Brev should cost less, because it needs only a 16GB-class GPU; Parts Two and Three assume about $80 per part that way. Check Brev’s console for live prices before each batch.

**The GPU maths.** Part One needs about 20 hours to make the cast, 30 hours to animate faces and set up the big shots, and 30 to 60 hours of renders on the L4, so about 80 to 110 hours ($85 to $120). Parts Two and Three reuse most of the cast but have about twice the shots ($190). If levels and gameplay also have to be built in the cloud, add roughly 300 hours (about $320) per part, and the $1,000 would cover little more than Part One.

**Tools**

- **Claude:** game code, Ink story scripts, Blender scripts, cloud setup and render scripts, shot lists and the scripts that generate assets.
- **Codex:** optional second coder and tester.
- **Unreal Engine 5.9 with MetaHuman and Unreal MCP:** the whole game; free until a game earns $1 million.
- **Inkpot:** runs the Ink story inside Unreal; open source.
- **MetaHuman Animator:** turns voice lines and phone video into face animation.
- **Sunshine and Moonlight:** free; stream the cloud machine’s screen to your laptop.
- **Blender:** free; builds and cleans up 3D assets through Claude’s scripts.
- **TRELLIS.2 or Hunyuan3D on Brev:** turn reference images into creature and prop models.
- **Mixamo:** free rigging and animation for background humans. Adobe barely maintains it, so keep copies of everything you download.
- **LTX-2.5 on Brev:** the AI video model for wide shots; free for anyone earning under $10M a year.
- **Gemini (optional):** backup images and video. Sora is gone: OpenAI shut it down in April 2026.

**Brev rules to follow**

- Pick machines that can be stopped. On some providers a machine can only be deleted, and it keeps billing until you do.
- Stop machines between sessions and delete them when a batch or sprint finishes; stopped machines still charge for storage.
- Download every output straight away. If credits hit zero, Brev eventually deletes everything that’s left.

**Risks**

- **Characters looking different from shot to shot.** Lock each character’s MetaHuman or 3D model and reference sheet in the first two weeks, before making anything else.
- **Faces that look fake.** MetaHuman faces carry every emotional close-up; AI video is kept to wide shots with no faces up close.
- **Inkpot on Unreal 5.9.** Its notes only list Unreal 5.7. Build it in the first week; if it fails, fix the plugin build before writing much story.
- **Cloud hours.** Every hour spent in the cloud costs about $1.13. Build levels and gameplay on your laptop, and script repeatable editor work so it runs without a live screen.
- **Lag on the cloud screen.** The Mumbai machine is the closest Brev offers. If the test session still feels too slow, move more MetaHuman steps into scripts that run without a live screen.
- **Scope creep.** Release Part One before starting Part Two.
- **Players who dislike AI art.** Steam requires disclosure, so be upfront about it, and consider human voices for the leads.

## Open decisions for you to confirm

These are my recommendations; tick each one off or change it.

- [ ] **Level building:** on your laptop (cheapest) or in the cloud
- [ ] **Brev region:** Mumbai unless the test session shows too much lag
- [ ] **Voices:** AI voices throughout, or human actors for Kessa and Ari in the final release
- [ ] **Price:** Part One free (best for a portfolio and for finding players) or paid
- [ ] **Age rating:** teen (violence and loss, no gore) is my recommendation
- [ ] **Online stats:** show players what share of others made the same choices
- [ ] **Title:** “Five Hearts” is a working title; check that it’s free before announcing

## Sources

Prices and platform details checked Dec 18, 2026.

- [Epic: MetaHuman 5.8 release notes (Animator on Linux)](https://dev.epicgames.com/documentation/metahuman/metahuman-5-8-release-notes-in-unreal-engine)
- [Epic: MetaHuman hardware requirements](https://dev.epicgames.com/documentation/metahuman/metahuman-hardware-requirements-in-unreal-engine)
- [Epic: command-line rendering with Movie Render Queue](https://dev.epicgames.com/documentation/unreal-engine/using-command-line-rendering-with-move-render-queue-in-unreal-engine)
- [Unreal forums: disk space for Unreal 5.8 on Linux](https://forums.unrealengine.com/t/storage-required-to-install-unreal-engine-5-8-1/2740177)
- [Sunshine streaming host on GitHub](https://github.com/LizardByte/Sunshine)
- [NVIDIA Brev: GPU types](https://docs.nvidia.com/brev/latest/reference/gpu-types)
- [NVIDIA: Brev GPU and disk prices](https://www.nvidia.com/en-us/launchables/pricing)
- [GetDeploying: L40S rental prices](https://getdeploying.com/gpus/nvidia-l40s)
- [NVIDIA AI Workbench: stoppable and non-stoppable Brev machines](https://docs.nvidia.com/ai-workbench/how-to/locations/add-brev)
- [NVIDIA Brev: console and billing reference](https://docs.nvidia.com/brev/guides/console-reference)
- [Unreal Engine 5.9 release announcement](https://forums.unrealengine.com/t/unreal-engine-5-9-released/2880274)
- [Epic: Unreal MCP in the Unreal Editor](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor)
- [Inkpot: Ink for Unreal, by The Chinese Room](https://github.com/The-Chinese-Room/Inkpot)
- [Steamworks: the Steam Direct fee](https://partner.steamgames.com/doc/gettingstarted/appfee)
- [VGC: Valve rewrites Steam’s AI disclosure rules](https://www.videogameschronicle.com/news/valve-has-significantly-rewritten-steams-rules-for-how-developers-much-disclose-ai-use)
- [LTX-2.5 on Hugging Face](https://huggingface.co/Lightricks/LTX-2.5)
- [Ngram: LTX-2.5 licence, VRAM and API prices](https://www.ngram.com/blog/ltx-2-5-open-weights-ai-video-model)
- [Cinevva: AI 3D model generation in 2026 (TRELLIS.2)](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026)
- [Adobe: Mixamo questions and answers](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html)
- [Google Flow: credit costs per generation](https://support.google.com/flow/answer/16526234)
- [OpenAI: Sora is no longer available](https://openai.com/blog/sora-is-here/)

// Chapter 1: Still Water
// Converted from the locked production script, Docs/chapters/01-still-water.md (draft 3). Every spoken
// line, the scene order, the branches and the choice consequences come from it word for word. The few
// lines the script asks for but doesn't write are marked "// NEW:".
//
// Conventions are in README.md. In this file:
//   - One knot per scene, s01_dive to s24_open_hand, each opening with >>> scene and >>> control.
//   - Where the script gives a fallback time: ">>> do <action> auto=<s>" if the game finishes it for the
//     player, "nudge=<s> bark=<knot>" if it only hints. Untimed fallbacks are comments.
//   - ">>> start" / ">>> stop" for what the player keeps doing while people talk (eating, mending the
//     net, pulling at the beam).
//   - Breath counts on the free dive carry "# count: <n>".
//   - Barks named in comments (fail_dive_breath and so on) live in chapter01_barks.ink.
//   - Waits in no-control stretches are first-build guesses; tune them against the storyboard.
//   - Branches test the logged ch01_ variables, which the game restores on load, so they survive a
//     reload in the middle of a scene. The script's mirror flags (wire_given, share_hid, knelt,
//     rope_told, dive_crew, papa_truth, papa_silent) would only duplicate them, so they aren't declared.
//   - No Heart values change in Chapter 1, on any path.

INCLUDE globals.ink

// Chapter-only flags. Not logged.
VAR saw_board = false   // looked at Kiran's painted board (4); unlocks Mohan's "I made it smaller." (12)
VAR haggled = false     // scratched the coil herself or walked away from the buyer (9); used at the fry stall (10)
VAR tea = false         // hid a piece and bought sweet tea with it (9); used at the fry stall (10)

~ chapter = 1

-> s01_dive


// ============================================================================
// 1. The morning dive. Dawn, at the stone hand; the drowned office twelve metres under.
//    Build this floor to be reused: Chapter 10 repeats this dive, same building, same route.
// ============================================================================
=== s01_dive ===
>>> scene stone_hand_dive_dawn
>>> control off
// Black. Bubbles. A muffled breath out, very close.
>>> cue sound breath_out_close
>>> cue text chapter_card Chapter 1: Still Water. Jaladhi.
>>> wait 4
// Breath: there's no meter. The game runs Neela's count from her count recordings, with two fingers
// tapping her left wrist on each count. The count is breath spent: faster when she works hard (against
// the current, prying), barely moving when she glides. Her limit this morning is about ninety; past
// seventy her voice tightens, her heartbeat comes up under the count, and the taps go ragged.
// An accessibility option shows the number faintly. The counts written below are the script's beats;
// each carries "# count:", and the game holds it until her count reaches that number.
// Out of breath at about ninety: she breaks off and kicks for the surface on her own (two seconds out of
// the player's hands), comes up at the top of her rope line gasping, plays bark fail_dive_breath, takes
// two breaths and dives again from the line. Anything she's done stays done; the slab stays wedged.
NEELA: One. # inner # count: 1
// Light. Turquoise water, gold from above. The camera hangs high and looks down into the sea:
// Neela, small, sliding head-first past the stone hand. Fish lift off the coral as she passes.
>>> cue camera high_down_into_sea
// Jaladhi's theme on the way down: low flute and a whale-like pad, with her heartbeat under it.
>>> cue music jaladhi_theme
>>> wait 5
>>> control on
// She follows her rope line down the wrist.
NEELA: Twelve… thirteen… # inner # count: 12
>>> reach office_window
// The line ends at a broken window on the tower's top floor: an office two hundred years drowned.
// Rusted desks in rows. A chair stuck to the ceiling. Fish moving through bars of light.
// The theme thins away as she enters. From here only her count, her heartbeat, creaking metal and the
// rumble of trapped air: the count is the clock, so the music stays out.
>>> cue music fade_out
// Silt streaks across the floor toward the far end: a current, going where she's going. No prompt says
// so. Swimming across it quickens her taps; letting it carry her, she glides.
// Optional things on the office floor cost breath, so each is a small gamble.
>>> roam drowned_office
-> office

= office
* [@trigger:glass_walls]
    // The partitions are glass, etched floor to ceiling with drawings of coil windings: lines that go
    // round, back, under and round again. She runs a fingertip along one, the way you'd trace a road
    // you've walked a hundred times. (Where her hands learned the old windings. Nobody says so.)
    >>> cue anim trace_glass_winding
    -> office
* [@trigger:notice_board]
    // A drowned notice board, its letters still readable: ALL STAFF TO UPPER FLOORS. This was the top floor.
    >>> cue camera notice_board
    -> office
* [@trigger:desk]
    // A cup still on it, coral grown through the handle. Under a cracked desk pad, a child's drawing
    // has survived: a boat with eyes.
    >>> cue camera desk_drawing
    -> office
+ [@trigger:coil]
    -> coil

= coil
// The coil lies under a collapsed floor section: a fat drum of old copper winding, under a slab of
// fallen ceiling. Near it, an old tank on its side with a silver pocket of trapped air in its cracked top.
NEELA: Forty… forty-one… # inner # count: 40
>>> do roll_tank_under_slab
// Cracking the valve when the tank isn't under the slab wastes the air up the window. A second, smaller
// tank is wedged under a desk nearby. Wasting that too, she levers the slab with the pipe alone: it works,
// but takes about two dives of breath, and she surfaces with bark fail_dive_air_wasted.
>>> do crack_valve
// The air rises in a silver rush, spreads under the slab like a flattened mirror, and lifts it a hand's
// width with a low rumble.
>>> do jam_pipe
>>> do pry_coil
// Close on the coil in her hand. The hook-knife scratches copper.
>>> cue camera coil_close
// The player traces a small wave with the thumbstick. Any wave-like stroke works; a scribble still
// gets her wave, a little rougher. A bright little wave in the brown-green metal. Hers.
>>> do mark_wave
// Where the slab lay, a bundle of fine drowned-age wire, still as bright as the day it was wound.
// A month's rice.
>>> cue camera wire_reveal
// A shadow at the broken window: Kavi, Mohan's son, seventeen, cheeks full. A cheap new dive skin, his
// gear set exactly the way she sets hers, eyes painted on his fins, hands empty, tapping his wrist far
// too fast. He sees her see him. Two fingers to his brow, then to the water: the divers' sign, very
// correct. Then he points at the wire, at her, at himself, and makes a hopeful face with no air in it.
>>> cue anim kavi_at_window
NEELA: Seventy… # inner # count: 70 # timer: 6 # timeout: 2
// CHOICE · ch01_wire. No timer on screen: Kavi's breath is the timer, about six seconds, then he has to go.
// Timers paused: Kavi hangs there puffing his cheeks, and the game stops his breath and Neela's count
// while the player decides. Out of breath during the choice: she grabs the wire on the way up (Take it).
* [Wave him over]
    ~ ch01_wire = "gave"
    // Kavi stares and points at himself: me? She pushes the bundle into his hands and jabs a finger
    // upward. He does a slow, delighted somersault that wastes the last of his air, then kicks for the
    // light as if he's been fired from something.
    >>> cue anim kavi_takes_wire
* [Take it]
    ~ ch01_wire = "kept"
    // She tucks the wire into her belt. Kavi spreads his empty hands, makes a face, gives her the sign
    // anyway, and goes up.
    >>> cue anim neela_keeps_wire
-
// Either way, Neela pushes off the floor and kicks up into a shaft of sunlight. The camera follows
// from below as she rises toward the bright skin of the surface and breaks it.
>>> do swim_up
// Gulls, waves and distant hammering burst in.
>>> cue sound surface_burst
-> s02_skiff


// ============================================================================
// 2. The borrowed skiff. Dawn, the stone hand.
// ============================================================================
=== s02_skiff ===
>>> scene stone_hand_surface_dawn
>>> control on
// The borrowed skiff is tied to a stone finger. It's Gopal's, rented for two fish a day; Mohan painted
// Gopal's eyes on its bow, friendly ones asked for, smug ones given. The outboard is older than Neela.
// On the next finger, Kavi's little rowboat, the surprised boat: one painted eye higher than the other.
// No music: gulls, water slapping stone, the engine's coughs, hammering from town (festival stages).
// Neela hangs off the skiff's side and breathes up: three long breaths. At the next finger, Kavi is
// already up, hanging off the surprised boat and gasping like something just landed.
>>> do climb_into_skiff
// She drops the coil into her bag, and the wire too if she kept it. She regards the engine like an old enemy.
>>> do pull_cord
// It coughs.
NEELA: Haul away, haul away, down where it's cold… # how: singing, flat
>>> do pull_cord
// Cough.
NEELA: The king gets the copper, the diver gets old… # how: singing
>>> do pull_cord
// A splutter, and something rattles loose inside.
NEELA: And Gopal gets his engine back in a bucket… # how: singing
>>> do pull_cord
// It dies.
NEELA: That doesn't even scan.
{ch01_wire == "gave":
    // Kavi has his breath back. He's holding the wire up over his head in both hands, like a fish he's
    // caught, and has been waiting for her to look.
    KAVI: Neela! Look! Look at it, it's—
    NEELA: I know. I gave it to you.
    KAVI: I know!
    // He flops into the surprised boat, nearly turns it over, and rights it.
    >>> cue anim kavi_flops_into_boat
    KAVI: I'm selling it. Now. Before the king wakes up, before anyone—
    NEELA: Get a fair price.
    KAVI: I always get a fair price!
    // He rows off toward the market, hard and crooked.
    >>> cue anim kavi_rows_off
    KAVI: Your engine's dead! # how: over his shoulder
    NEELA: Thank you, Kavi.
- else:
    // Kavi is still hanging off the side of his boat, empty-handed, blowing hard.
    KAVI: I had it. I was about to get it. One more second and I'd have—
    NEELA: You were purple.
    KAVI: I was nearly purple. Seventy. I did seventy. Did you see? You didn't see.
    NEELA: I heard. The whole tower heard.
    // He climbs into the surprised boat and looks at her engine.
    KAVI: Want a tow?
    NEELA: No.
    KAVI: I could sing to it. I sing better than you. Everyone says I—
    NEELA: Go home, Kavi.
    // He rows off, singing her song, worse.
    >>> cue anim kavi_rows_off
    KAVI: The king gets the copper, and Kavi gets… nothing… # how: singing, fading
}
// Optional: pull the cord again, up to three more times. A new verse each time, each worse, then she
// refuses. The exit is taking the oars.
>>> roam skiff
-> cord

= cord
* (verse_one) [@trigger:pull_cord]
    // NEW: the script asks for a new verse on each extra pull and doesn't write them. First extra pull.
    NEELA: Haul away, haul away, the engine's a… thing… # how: singing
    -> cord
* (verse_two) {verse_one} [@trigger:pull_cord]
    // NEW: second extra pull, worse.
    NEELA: Haul. Away. # how: singing
    -> cord
* {verse_two} [@trigger:pull_cord]
    NEELA: No. You don't get the chorus.
    -> cord
+ [@trigger:take_oars]
    // Neela takes the oars.
    -> s03_stone_kings


// ============================================================================
// 3. The stone kings. Early morning, golden: the channel from the stone hand into town, then the harbour.
// ============================================================================
=== s03_stone_kings ===
>>> scene channel_harbour_morning
>>> control on
// Row: alternate the left and right oars, steer with the stick. Bumping a wall or a boat, the skiff
// scrapes and she plays bark skiff_bump. Nothing else happens.
// Stone shoulders close in on both sides and hide the view. Coral at the waterline. Ladders bolted into
// carved stone. Rope bridges overhead, with washing on them. Her oars echo.
>>> reach first_king_face
// The channel turns. A stone king's face rises over the boat, calm, eyes half shut, tall as a cliff,
// with houses lashed to its crown like a hat made of homes. Smoke from breakfast fires drifts out of one ear.
>>> reach second_king
// A second king beyond it, one hand raised and cupped, full of market stalls.
>>> reach channel_opens
// The whole town: three stone kings rising from the sea shoulder to shoulder, rope bridges strung between
// them, old ship hulls moored as harbours, boats everywhere. To the north, on the horizon, the drowned
// modern towers stand in the sea like broken teeth.
// The camera lifts off the skiff and rises high over the harbour, looking down: turquoise water, and under
// it, dimly, the kings' shoulders and drowned streets going down into blue. Then it comes back down to the oars.
>>> cue camera harbour_rise
// The five-note theme swells once, on strings and flute, only now, and doesn't come back. Then the open
// harbour all at once: hammering, gulls, voices, frying, the bad trumpet, kids shrieking.
>>> cue music five_note_theme_once
// The town teaches the map as she rows; there are no markers. Home, east: a tin-roofed house on stilts
// below the first king's elbow, with a blue door. The market, in the middle king's cupped hand. The Palm,
// his other hand, flat at the water, west, with the king's black ship (festival pennants) and a
// white-and-gold ship that doesn't belong to anyone here. The deep sites, north, past the drowned towers.
// As she passes: climbers stringing paper lanterns on the first king's shoulders for tomorrow's Tide
// Festival; a woman handing a baby across the gap between two boats in the middle of an argument with
// someone else; a man shaving on his deck with a hook-knife and a bucket; frying dough, a line of smoke
// you can see; a band above whose trumpet misses the same high note every time it comes round.
// Calls from the boats: the game plays the harbour_call bark two or three times as she rows.
>>> reach breakwater_hull
// On an old hull moored as a breakwater, kids jump into the sea one after another. Tara, nine, Revati's
// granddaughter, stands on the keel keeping score.
TARA: Four! That was a four!
TARA: Neela! Tell Varun I did a nine! # how: spotting Neela
NEELA: A nine what?
TARA: He'll know!
>>> roam breakwater_hull
-> hull

= hull
* [@trigger:hull_stop]
    // Stop by the hull. A boy cannonballs in.
    >>> cue anim boy_cannonball
    TARA: Two! Splash is bad!
    -> hull
+ [@trigger:row_on]
    -> revati

= revati
>>> reach revati_moorings
// Revati, on her boat moored below the market steps, mends a net and doesn't look up.
REVATI: Your boy's been in that bucket since sunrise.
NEELA: Since sunrise?
REVATI: Since before. I heard bubbling in my sleep.
>>> roam revati_moorings
-> alongside

= alongside
* [@trigger:revati_stop]
    // Stop rowing alongside Revati's boat.
    REVATI: Is he eating?
    NEELA: Like a gull.
    REVATI: Send him at noon. Fried bread. And he's to bring my shuttle back. And wash first.
    -> alongside
+ [@trigger:row_on]
    -> home

= home
>>> reach mohan_slipway
// Mohan, on his slipway under the market, a brush in his hand. He lifts the brush at her. Not quite a wave.
>>> cue anim mohan_lifts_brush
>>> reach divers_hull
// Divers mending gear on a hull give her the divers' sign as she passes. Returning it (press: two
// fingers to her brow, then to the water) is optional and the game's own; they nod. Nothing is logged.
>>> cue anim divers_sign
>>> reach home_landing
-> s04_breath_contest


// ============================================================================
// 4. The breath contest. Neela's house: tin roof, stilts, blue door.
// ============================================================================
=== s04_breath_contest ===
>>> scene house_morning
>>> control on
// A ladder runs from the landing up to a low deck, and another up to the roof. Varun, nine, lies flat on
// the roof with his head in a bucket of water. Skinny, all elbows, wild curls; his cheap child's dive skin
// already too short at the wrists, the knees patched with offcuts of hers.
// No music, apart from the dunk: tin ticking in the sun, water slapping the stilts.
// She ties the skiff at the landing and climbs.
>>> do climb_to_roof
// Muffled bubbling from the bucket. Varun's two fingers tap his wrist, very fast, the way he's seen divers do it.
>>> do sit_by_bucket
// She counts with him under her breath. The player can tap along with his wrist taps if they like.
>>> start tap_along
NEELA: Forty-one. Forty-two. # inner
// Behind the bucket, half hidden by the handle, a reed straw pokes up over the rim, running from inside
// the water to the open air. The prompt appears only once the camera finds it.
// Never found: after about forty seconds Varun comes up on his own, the straw still in his teeth, and the
// rest plays the same.
>>> do pinch_straw auto=40
// Neela pinches the straw shut between two fingers. Waits. One. Two.
// Varun explodes out of the bucket, gasping and streaming water.
>>> stop tap_along
>>> cue anim varun_bursts_out
VARUN: Two hundred!
NEELA: Two hundred what?
VARUN: Seconds!
NEELA: You can't count to two hundred.
VARUN: I can count to a thousand.
NEELA: Go on, then.
VARUN: …Later.
VARUN: I beat Papa's record. # how: triumphant
// She holds up the straw.
>>> cue anim holds_up_straw
NEELA: Papa never cheated.
VARUN: Papa never got caught.
// She dunks him. He comes up shrieking and drags her down with him, and they collapse on the hot tin,
// laughing. A short, playful flute figure under the dunk, and nowhere else.
>>> cue anim dunk
>>> cue music dunk_flute
>>> wait 4
// He's still out of breath when he starts.
VARUN: Two hundred. So I can come down the hand with you tomorrow.
NEELA: No.
VARUN: Kavi goes.
NEELA: Kavi's seventeen.
VARUN: Kavi comes up purple. I don't come up purple.
NEELA: Not the hand. Not the towers. Nowhere deep.
VARUN: Why?
NEELA: Because I said.
VARUN: That's not a why.
// She flicks the straw off the roof into the sea.
>>> cue anim flick_straw
VARUN: Hey!
NEELA: Breakfast.
// Optional: the house is small, and each thing plays once. The exit is the ladder down to the deck.
>>> roam house
-> house

= house
* [@trigger:roof_beam]
    // Breath records scratched into the wood with a nail: a ladder of little marks, and high above them
    // one deep notch with a K beside it. A fresh scratch sits above the K.
    VARUN: That's me. That's me. That's me, me, me. That's Papa.
    NEELA: And that one?
    VARUN: That's today.
    NEELA: That's the straw.
    VARUN: That's today.
    -> house
* [@trigger:painted_board]
    // By the blue door: a small board painted with Kiran's face, laughing, the paint gone soft with salt.
    // Mohan painted it years ago.
    ~ saw_board = true
    VARUN: Mohan made his nose too big.
    NEELA: Mohan was being kind.
    -> house
* [@trigger:names_wall]
    // The wall by Varun's hammock: a list scratched into the planks in a child's capitals.
    // NAMES FOR OUR BOAT. SHARK. TWO HUNDRED. THE CRAB (IF WE GET THE CRAB). NOT GOPAL'S.
    // (In Chapter 10 Varun names Neela's first boat from this list.)
    NEELA: "Not Gopal's."
    VARUN: It's a good name.
    NEELA: It's a description.
    -> house
* [@trigger:shelf]
    // The shelf over the hammock: a stone with a hole in it, a bent spoon, a toy boat, a thimble.
    VARUN: I dropped all of those off the deck. They came back.
    NEELA: The tide brings things back.
    VARUN: The stone?
    // Neela picks up the stone, turns it over, and puts it back. She doesn't answer.
    >>> cue anim turns_stone_over
    -> house
* [@trigger:bench]
    // The deep suit's helmet lies open on a cloth, mid-repair, small tools laid out in a row.
    // Neela presses the seal ring. It sticks.
    >>> cue anim presses_seal_ring
    NEELA: Not today.
    -> house
* [@trigger:kiran_fins]
    // Kiran's fins on the wall, one cracked. She touches the crack. No line.
    >>> cue anim touches_fin_crack
    -> house
+ [@trigger:ladder_down]
    -> straw

= straw
>>> reach ladder_foot
// At the foot of the ladder the straw is bobbing against a stilt, right where they're going to sit.
// Varun fishes it out, and forgets for a second to be furious.
>>> cue anim varun_fishes_straw
VARUN: It came back.
NEELA: Things float.
// He remembers. He tucks the straw up his sleeve and stamps to the table.
>>> cue anim varun_stamps_to_table
-> s05_breakfast


// ============================================================================
// 5. Breakfast. The low deck at the foot of the house, a hand's height above the water.
//    Build this deck and table to be reused: the Crown ending's last shot is this table, a year later.
// ============================================================================
=== s05_breakfast ===
>>> scene house_deck_morning
>>> control look
// A battered table, a pot of rice, grilled fish, two bowls. They sit with their feet in the sea.
// No music: water under the deck, tin ticking, the town waking up.
// Eat: the player eats when they like, all through breakfast.
>>> start eat
// Varun sits with his back half turned to her and his arms folded.
NEELA: Eat.
VARUN: I'm not hungry.
NEELA: Eat anyway.
// He eats, fast, still sulking. Rice on his chin. Then he forgets he's sulking.
VARUN: Tara swears she saw a light under the water. Bigger than a boat. Going against the current.
NEELA: Tara swears a lot.
// Pick one, not logged. If the player doesn't pick, Neela gives the first after a few seconds.
VARUN: Underwater the sea hums, Maa. Like it's thinking. # how: mouth full # timer: 5 # timeout: 1
* [That's your ears.]
    NEELA: That's your ears, little fish.
    VARUN: My ears don't think.
* [What's it thinking about?]
    VARUN: Me, probably. # how: considers it seriously
* [Eat.]
    VARUN: I am eating. I'm eating and listening. Both.
-
VARUN: Can we buy Gopal's crab?
NEELA: No.
VARUN: It can count.
NEELA: To three.
// Pick one, not logged. If the player doesn't pick, Neela gives the first after a few seconds.
VARUN: Nearly. # timer: 5 # timeout: 1
* [It bit me.]
    NEELA: That crab bit me.
    VARUN: It was saying hello.
    NEELA: It drew blood.
    VARUN: It was saying hello hard.
* [What would you give up?]
    VARUN: I'll do the nets. For a year.
    NEELA: You don't do the nets now.
    VARUN: I'll start.
    NEELA: For a year.
    VARUN: For a month.
    // She waits.
    VARUN: A week. And the crab.
* [Where would it live?]
    VARUN: In the bucket.
    NEELA: You live in the bucket.
    VARUN: We can share.
-
VARUN: Why don't crabs share?
// A pause.
VARUN: Because they're… crabby. No. Wait. Shellfish. Because they're shellfish.
NEELA: Very good. # how: flat
VARUN: You didn't laugh.
// She eats.
VARUN: Maa. You didn't— is that Papa's knife? Can I hold— no, wait, and then Tara said it went under the hull, and— who finished the rice?
// The pot is empty.
NEELA: You did.
VARUN: You did. You had a hundred spoons.
NEELA: I had four.
VARUN: A hundred.
// He licks his bowl. Then, mid-lick, out of nowhere:
VARUN: Papa drowned at the Gate, right?
// After "right?" the town's sound pulls back for one second: not silence, just further away.
// Hold on Neela. Nothing else moves.
>>> cue sound town_pulls_back
>>> cue camera hold_on_neela
// Neela's hands stop.
NEELA: Yes.
VARUN: That's why nobody dives there.
NEELA: That's why nobody dives there. Eat.
// Hand him your fish. If the player doesn't, Varun takes it himself and plays bark fish_not_handed
// (the script gives no time).
>>> do hand_fish
// She tips her fish into his bowl. He eats it.
>>> stop eat
// For the team: this is Neela's lie. Kiran didn't drown. He was killed on the Palm three years ago, in
// the Salt Strike, and the whole town knows it. She told Varun the Gate took him, and the town has gone
// along with it. Everything Varun does at the Gate comes from this.
-> s06_horn


// ============================================================================
// 6. The horn. The deck, mid-morning, then across the harbour to the Palm.
// ============================================================================
=== s06_horn ===
>>> scene harbour_horn_midmorning
>>> control on
// A huge horn sounds from the west: long, low, deep enough to feel in the deck.
>>> cue sound palm_horn
// Everyone on the water stops. The man shaving on his deck stops with the blade at his jaw. The kids on
// the hull stop mid-jump, and one goes in anyway. The band stops on its wrong note.
>>> cue anim harbour_stops
// Silence after the horn. Then real quiet: oars, hulls bumping, whispers, Gopal's grumbling count. No music.
>>> cue sound silence_after_horn
>>> wait 3
// Neela's face closes.
NEELA: Coat. Now.
VARUN: Wh—
NEELA: Coat.
// He pulls his deck coat on inside out, then the right way round.
>>> cue anim varun_coat
// Pack the catch. Her bag from under the bench: eight coils from the week, seven with dull old wave marks
// and this morning's bright; a handful of scrap; the wire, if she kept it.
>>> do pack_catch
// Row. Varun in the bow.
>>> do cast_off
// Every boat in the harbour is turning west at once, bumping, crowding the channel toward the Palm.
// Nobody calls out now. People tuck things out of sight. A woman slides something into a fish's belly.
// A man sits down on a sack and stays sitting.
>>> reach press_of_boats
// Whispers from boat to boat.
DIVER: Doubled again, they're saying.
SECOND DIVER: They can't double everything.
DIVER: They can if they take everything.
>>> reach gopal_alongside
// Gopal's fish boat noses in alongside: striped awning, a bucket on the gunwale with the crab in it.
// Gopal is counting fish into a basket for the soldiers' kitchen.
GOPAL: …ten, eleven, twelve. Twelve. Every time, twel— partner, that's the soldiers' fish, put it— twelve. Twelve fish for one big—
// He sees the soldiers on the Palm and stops.
// Neela pulls the skiff away from his boat. Then she shifts along the bench to the far side and rows
// lopsided, all the way to the queue.
>>> start row_lopsided
VARUN: It's in a bucket.
// Neela keeps rowing lopsided.
VARUN: Maa. It's in a bucket.
NEELA: It got out once.
>>> reach kavi_in_press
// Kavi's surprised boat is in the press, Kavi rowing with nothing in it.
{ch01_wire == "gave":
    KAVI: Nothing to declare! # how: cheerfully, too loud
    NEELA: Quietly, Kavi.
- else:
    KAVI: Nothing to declare. Again.
    KAVI: Don't look at me like that. # how: to his boat
}
>>> reach palm_in_view
// Ahead, the Palm: the king's black ship, and beside it the white-and-gold Mahanagar ship, where soldiers
// in mirrored visors are loading crates up a ramp. Varun squints at the stencils.
VARUN: Spire… works. What's a spire?
// CHOICE · ch01_share. No timer: the choices stay up while she rows, until they reach the queue.
// Reaching the queue without a choice, she leaves the bag (@timeout: no words).
NEELA: Something tall. Sit down. # until: palm_queue # timeout: 3
* [Hide one piece]
    ~ ch01_share = "hid"
    // Neela lifts a floorboard with her heel and slides a piece under it: the wire if she kept it,
    // otherwise the heaviest of the old coils (never this morning's). She lowers the board.
    // Varun watches, eyes enormous, and says nothing at all.
    >>> cue anim hide_piece
* [Leave the bag]
    ~ ch01_share = "declared"
    // Varun looks at the bag, then at her.
    VARUN: Aren't you going to—
    NEELA: No.
* [@timeout]
    ~ ch01_share = "declared"
-
>>> reach palm_queue
>>> stop row_lopsided
// They join the queue along the Palm's edge. Varun throws the mooring line round a stone bollard and ties
// it off: the first knot every Jaladhi child learns. Neela pulls it loose with one tug.
>>> cue anim varun_ties_line
NEELA: Again. Properly.
// He ties it again, properly.
>>> cue anim varun_ties_properly
-> s07_palm


// ============================================================================
// 7. The Palm. Mid-morning: the middle king's open hand, held flat at sea level.
// ============================================================================
=== s07_palm ===
>>> scene palm_midmorning
>>> control look
// The king's black ship, with festival pennants. Beside it the white-and-gold Mahanagar ship, taking on
// crates stamped "Spire works" while Mahanagar soldiers in mirrored visors watch. The king's soldiers wear
// sea-blue lacquered armour with closed helmets. At a long table, tithe-counters with scales and ledgers
// read each diver's mark and weigh each catch. Dhruv, the crew chief, is at the table with his own catch.
// Sound: crates thudding, boots on boards, her heartbeat. No music.
// Soldiers walk the line of boats, jabbing into hulls with their spear butts.
TITHE-COUNTER: Hook mark. Three. Share.
// Three coils go into a crate.
TITHE-COUNTER: Two crosses. Five. Share.
// A diver at the table is arguing with a tithe-counter, low and fast, his hands flat on the boards.
// Crates thud onto the white ship.
// A soldier steps down into the skiff. Boots on her boards. The skiff rocks. Her heartbeat.
>>> cue anim soldier_boards_skiff
>>> cue sound heartbeat
// The player has nothing to do but stay still. Touching the stick only tightens Neela's hand on the
// gunwale, and the soldier glances at her. Nothing worse.
{ch01_share == "hid":
    // Varun is staring straight at the board. He can't help it. The soldier follows his eyes, stops on
    // that board, and bends to get his fingers under its edge.
    >>> cue anim soldier_finds_board
- else:
    // He jabs the floorboards, the bow, the bag, and finds what's meant to be there.
    >>> cue anim soldier_searches
}
>>> wait 4
// Then Bhairav arrives, and we see it in other people. The camera doesn't look at him until the crowd
// kneels. At the table, the arguing diver stops mid-sentence. The soldier in her boat straightens up,
// takes his fingers off the board, and climbs out. On the dock, a woman pulls her son behind her. At the
// end of the dock, a diver quietly drops something into the water. In the market behind, the haggling
// goes on, but quieter. Gulls, wood creaking, water dripping off his cloak.
>>> cue anim bhairav_arrives
// A whisper goes along the boats.
VOICES: The champion. # how: a whisper along the boats
VOICES: Bhairav. # how: a whisper
>>> control on
// Climb onto the dock with the bag.
>>> do climb_onto_dock
// The crowd goes down in a wave from the far end of the dock, so the player sees it coming. Dhruv, at
// the table, is first down, and doesn't look up. Bhairav walks the line: tall, heavy, sea-black armour
// polished without a scratch, a long sea-cloak heavy with seawater, dripping on the stone. Face bare.
// Half of a conch shell on a cord at his chest, outside the armour. We see him first as boots and a
// dripping cloak passing the kneeling line.
>>> cue anim kneel_wave
// The wave reaches her.
>>> wait 4 # timer: 3 # timeout: 2
// CHOICE · ch01_kneel. A single prompt, [Kneel], up for about three seconds once the wave reaches her.
// Extended timers: twice that. Timers paused: it waits, and @stand shows as [Remain standing].
// Moving toward Varun while everyone kneels: a soldier's spear shaft bars the way.
* [Kneel]
    ~ ch01_kneel = "knelt"
    // She's one of the crowd. His eyes go past her, to Varun.
* [@stand]
    ~ ch01_kneel = "stood"
    // His eyes rest on her for one beat. A soldier steps toward her. Bhairav lifts two fingers, and
    // the soldier stops.
    >>> cue anim bhairav_stops_soldier
    DHRUV: Get down. # how: still looking at the boards
    // She kneels.
    >>> cue anim neela_kneels
-
// Either way: Varun has scrambled up onto the dock behind her and onto a crate to see better, and he
// hasn't knelt at all. Neela, on her knees, can't reach him. Bhairav stops in front of the boy.
// The camera sits at Neela's kneeling eye level, looking up at both of them. Silence.
>>> cue camera kneeling_eye_level
>>> cue sound silence
// A long beat. Something like a smile. Then he moves on.
>>> wait 4
// No control (about 1:05).
>>> control off
// Soldiers empty Neela's bag onto the table. The tithe-counter turns the coils over.
>>> cue anim bag_emptied
{
- ch01_share == "hid" && ch01_wire == "gave":
    // She hid an old coil.
    TITHE-COUNTER: Wave. Seven.
- ch01_share == "declared" && ch01_wire == "kept":
    // She kept the wire and declared it: he lifts that too.
    TITHE-COUNTER: Wave. Eight. And wire.
- else:
    TITHE-COUNTER: Wave. Eight.
}
// He weighs them and sweeps them all toward the crate.
TITHE-COUNTER: Share. All of it.
TITHE-COUNTER: Doubled. # how: writing
// A one-second flash: a rope. A crowd. A long capture spear. Kiran falling. On the dock behind him, a
// tall figure who doesn't move. Under it all, a man humming a lullaby.
>>> cue camera kiran_flash
>>> cue sound lullaby_hum
>>> wait 1
// Then silence.
>>> cue sound silence
>>> wait 2
// Bhairav reaches past the counter and lifts one coil from the pile: the newest, its little wave still
// bright. He puts it into Neela's hand without a word. The counter opens his mouth, Bhairav looks at him,
// and the counter writes something in his ledger instead.
>>> cue anim bhairav_returns_coil
>>> wait 6
// Varun jumps down off his crate and runs straight up to Bhairav. A soldier moves to strike the boy.
// Bhairav lifts a hand, and the soldier stops.
>>> cue anim varun_runs_to_bhairav
VARUN: Where's the other half of your shell?
BHAIRAV: With someone I made a promise to.
VARUN: What promise?
BHAIRAV: To finish something.
>>> control on
// Neela grips Varun's wrist and walks him off the Palm, toward the plank bridge into the market.
VARUN: He gave it back, Maa.
NEELA: Kings' men don't give. They lend.
{ch01_share == "hid":
    // The walk passes the skiff. Prompt: [Take it].
    >>> reach skiff_on_way_out
    >>> do take_hidden_piece
    // Neela steps down, lifts the board and pockets the piece while Varun keeps lookout, thrilled to be asked.
    VARUN: You didn't get caught. # how: a delighted whisper
    NEELA: You looked at it.
    VARUN: I didn't look at it.
    NEELA: You looked right at it.
    VARUN: …I looked a bit.
    NEELA: Walk.
- else:
    // No line. As they walk, Varun copies her: head bowed, for two steps. Then he forgets.
    >>> cue anim varun_copies_bow
}
>>> reach plank_bridge
-> s08_market_gate


// ============================================================================
// 8. The market gate. Late morning: the plank bridge from the Palm onto the middle king's stone wrist.
// ============================================================================
=== s08_market_gate ===
>>> scene market_gate_late_morning
>>> control on
// Two of the king's soldiers stand at the market end of the bridge. A wall of posters on the wrist.
// Below it, at the water steps, Gopal's fish boat: striped awning, empty fish crates stacked on deck, the
// crab's bucket on the gunwale. Above, the market climbs the cupped hand's fingers. Lanterns everywhere.
// No music: the market's noise rising, Gopal's calls, the band above still missing its note.
// The crab's click is a small, dry, distinctive sound with its own sample.
// Halfway across, Varun is still full of Bhairav. He swings Neela's hand and sings, loud, straight at
// the two soldiers at the end of the bridge.
>>> reach bridge_halfway
VARUN: The king gets the copper, the king gets a— # how: singing, loud
// Neela's hand goes over his mouth.
>>> cue anim hand_over_mouth
// Both closed helmets turn toward them. One soldier takes a step. Neela smiles at him. A long second.
// He looks away.
>>> cue anim soldier_steps_forward
>>> wait 3
// She keeps her hand over his mouth until they're past the soldiers and down the far side of the steps.
>>> reach market_steps_foot
// When she takes it away, her hand is shaking.
>>> cue anim hand_shaking
NEELA: Not here. Not ever here. # how: low
VARUN: Tara says those are the words.
NEELA: Varun.
// He shuts up, for about ten steps. The market noise comes back up around them.
>>> cue sound market_noise_up
GOPAL: Sprats! Silver sprats, twelve a cone, eleven for div— partner, that's not yours— eleven for divers! # how: calling from his boat
// He sees Neela.
GOPAL: How's my engine?
NEELA: Dead.
GOPAL: It was fine yester— partner, no.
// Neela keeps walking.
>>> reach poster_wall
// New posters, bright: CHANCELLOR VASUNDHARA OF MAHANAGAR WILL ATTEND THE TIDE FESTIVAL. Beside them,
// older ones, rain-stained and peeling: Mahanagar's reward for the hunted Bound of Aranya, alive. A boy's
// face, fifteen at most. Under it, a number with a lot of noughts.
// Two divers stand in front of it. This plays as the path passes.
DIVER: Find me a Bound and I'll retire.
SECOND DIVER: Find yourself a bath first.
// Varun reads the poster aloud, slowly.
VARUN: Re-ward. For the Bound of A-ran-ya. A-live.
// A pause.
VARUN: Why does it say alive?
NEELA: Because they want him alive.
VARUN: Why?
NEELA: Walk.
>>> reach basket_women
// Two women with baskets pass on the steps. This plays as the path passes.
WOMAN WITH A BASKET: Dhruv's looking for divers. For the Gate.
HER FRIEND: He's lost his mind.
WOMAN WITH A BASKET: He's lost his money.
// Neela turns round. Varun is gone.
>>> cue anim varun_gone
// Find him: the player looks around the steps, the crowd, the poster wall.
GOPAL: Third crate. # how: over his scales
// Not found within about 20 seconds: Gopal says it again, louder, and the crab clicks at the lid.
>>> do open_third_crate nudge=20 bark=varun_not_found
// The third crate on Gopal's deck has the crab sitting on its lid. Neela lifts the lid, and the crab
// sidles off. Varun is folded inside with his knees by his ears, very pleased with himself.
VARUN: I was testing.
NEELA: Testing what?
VARUN: If I fit.
NEELA: And?
VARUN: I fit.
GOPAL: Every week a different— last week it was the ice box, I nearly sold him with the—
// The crab clicks.
>>> cue sound crab_click
GOPAL: Partner.
// Varun unfolds. Gopal scoops the crab back into its bucket.
VARUN: Can it count?
GOPAL: Can it count.
// He taps the bucket rim three times.
>>> cue anim gopal_taps_bucket
GOPAL: Partner. Show the Captain.
// The crab clicks its claw. Once. Twice. A long, long pause.
>>> cue sound crab_click_twice
>>> wait 4
GOPAL: Nearly.
VARUN: Nearly!
// Neela has taken two steps back from the bucket, and stays there.
>>> cue anim neela_steps_back
// A customer pays Gopal for a cone of sprats with a white Mahanagar note. Gopal holds it up to the light,
// squints through it, and snaps it straight.
>>> cue anim gopal_white_note
GOPAL: Mahanagar paper. Only money that doesn't go so— partner, no— soggy.
// Optional, all missable. The exit is up the steps onto the market floor.
>>> roam market_gate
-> gate

= gate
* [@trigger:painted_over_wall]
    // Under the posters, big letters ghost through a coat of whitewash: NOT ONE COIL.
    VARUN: What did it say?
    NEELA: Old words.
    GOPAL: Mohan painted that over. Same week. Didn't even charge, he just—
    // He goes back to his scales.
    -> gate
* [@trigger:chancellor_poster]
    VARUN: Who's she?
    NEELA: Someone important.
    VARUN: She looks like a teacher.
    GOPAL: Coming tomorrow. They say she's very— partner. They say she's very.
    VARUN: Very what?
    // Gopal is busy with a customer.
    -> gate
+ [@trigger:market_steps]
    -> s09_salvage_buyer


// ============================================================================
// 9. The salvage buyer. The market floor, in the cupped hand.
// ============================================================================
=== s09_salvage_buyer ===
>>> scene salvage_buyer_late_morning
>>> control on
// Under an awning, the salvage buyer: narrow, sour, a scratch pick tucked behind one ear, a set of scales,
// and crates stamped with the white-and-gold mark of Mahanagar's station, waiting to go up. Next to him
// the rice seller, with white-and-gold sacks that came down through the station and the price chalked on
// each. Jars of lamp oil. A sweet-tea stall.
// No music: the pick scratching copper, notes being counted, the market around them.
// Sell the coil.
>>> do sell_coil
BUYER: Your wave again. They never give anything back. # how: turning the coil over
NEELA: Today they did.
BUYER: Hm.
// He scratches it with his pick and squints at the scratch.
>>> cue anim buyer_scratches_coil
BUYER: Third winding. Maybe.
// Pick one, not logged: it decides how much money she walks away with.
* [Take it.]
    NEELA: Fine.
    // He counts out white notes: enough for rice and oil, nothing over.
* [Scratch it yourself.]
    ~ haggled = true
    // She takes the pick out of his hand, scratches beside his mark, longer, and tilts the coil to the light.
    >>> cue anim neela_scratches_coil
    NEELA: Second winding. Look at the colour.
    BUYER: It's brown.
    NEELA: It's the right brown.
    // He breathes out through his nose for a long time, then counts out more notes.
* [Walk away.]
    ~ haggled = true
    // She takes the coil back and turns. Two steps.
    >>> cue anim neela_walks_two_steps
    BUYER: Second winding. Probably.
    // The same money as scratching it, and a sniff.
-
{ch01_wire == "gave":
    BUYER: Mohan's boy was here before the horn. Drowned-age wire.
    NEELA: I know.
    BUYER: Gave him half what it was worth.
    NEELA: Half.
    BUYER: He thanked me. Twice.
}
{ch01_share == "hid":
    // Sell the hidden piece too, quietly.
    >>> do sell_hidden_piece
    // Neela sets the hidden piece on the boards. The buyer's eyes go to the Palm and back.
    // He pays without a word: less than it's worth, more than nothing.
    BUYER: Never saw it.
    // Neela puts the notes away.
}
// The rice seller taps the chalked price under the station's stamp.
RICE SELLER: Station put it up.
NEELA: Again?
RICE SELLER: Argue with the sky.
// Buy rice and lamp oil: a small sack of rice and a jar of lamp oil. Then she counts what's left under her breath.
>>> do buy_rice_and_oil
NEELA: …three, four. # inner
VARUN: You're counting.
NEELA: I'm breathing.
{ch01_share == "hid":
    ~ tea = true
    // There's enough left for a cup of sweet tea. She buys one and closes her eyes for the first sip.
    // Varun gets the last.
    >>> cue anim sweet_tea
    VARUN: It's all sugar at the bottom. # how: tipping it up
    NEELA: I know.
}
-> s10_market


// ============================================================================
// 10. Around the market (optional). The market floor and the cupped hand's stone fingers, late morning.
// ============================================================================
=== s10_market ===
>>> scene market_late_morning
>>> control on
// Optional from start to finish: walking straight down the water steps skips it all. Wander; Varun runs
// ahead and comes back. Each encounter plays once.
// Lingering more than about three minutes: Varun tugs her hand toward the steps. The hint sits on the
// roam line, since the area has no ">>> do" to carry it.
// No score: the festival band rehearsing (the tune, the missed note, the tune again), frying, hammering,
// kids, gulls.
>>> roam market nudge=180 bark=market_lingered
-> market

= market
* [@trigger:band]
    // Up the steps of the first finger to the band's platform, under the lanterns. Five musicians. The
    // trumpet player is a big man with a small trumpet. The tune comes round, and he misses the high note again.
    >>> cue sound trumpet_misses
    TRUMPET: It's not me. It's the note.
    NEELA: The note's fine.
    TRUMPET: It's too high. Somebody wrote it too high.
    VARUN: Can I try?
    TRUMPET: No.
    VARUN: Why?
    // He lifts the trumpet and goes for the note again, and misses it again. The drummer puts his head in his hands.
    >>> cue sound trumpet_misses
    -> market
* [@trigger:lanterns]
    // Varun runs to the kids folding paper fish lanterns on the plaza steps.
    A GIRL: You're doing it wrong.
    VARUN: It's a shark.
    A GIRL: It's a sock.
    // Prompt: [Fold one]. Neela kneels and folds a fish in four moves. The girl takes it.
    >>> do fold_lantern
    VARUN: Do it with your eyes shut.
    NEELA: No.
    VARUN: You can't.
    // She shuts her eyes and folds another. It's a sock.
    >>> cue anim fold_eyes_shut
    >>> wait 3
    VARUN: It's a shark that ate a sock.
    -> market
* [@trigger:divers_table]
    // Under the awning beneath the middle finger, three divers sit repairing fins and splicing line.
    // They give her the divers' sign.
    >>> cue anim divers_sign
    FIRST DIVER: Neela. Settle it. North reef tomorrow?
    // Prompt: [Read the current]. Neela looks past them at the water: a feather drifting by the steps,
    // the colour along the second king's arm.
    >>> do read_current
    NEELA: Not north. Turn's wrong all week. Round the back of the second king, under the elbow.
    SECOND DIVER: Told you. # how: to the first
    FIRST DIVER: You said north.
    SECOND DIVER: I said not north.
    FIRST DIVER: You said north, and then you said "not" about an hour later, that's not the same as—
    // Neela has already gone.
    -> market
* [@trigger:fry_stall]
    // Honey-dough twists for the festival, and sprats in paper cones. Varun stops dead.
    VARUN: Can we?
    NEELA: No.
    VARUN: Can we?
    {haggled || tea:
        // She gives in and buys him a twist. He eats it in two bites, then eats half her sprats.
        >>> cue anim buys_twist
    - else:
        // He stands with his eyes shut, breathing it in, until she takes him by the collar and steers him away.
        >>> cue anim varun_breathes_it_in
    }
    -> market
* [@trigger:tide_board]
    // The slate at the base of the thumb, where the harbourmaster chalks the day's turn. Someone has chalked
    // TURN: SUNDOWN. Neela picks up the chalk as she passes and adds "−20".
    >>> cue anim chalk_minus_twenty
    OLD MAN: Oi!
    NEELA: It's early today.
    // The old man squints at the water.
    OLD MAN: …It's early today.
    -> market
* [@trigger:ferry_woman]
    // The water steps on the far side of the hand, where she ties up her raft.
    {ch01_kneel == "stood":
        FERRY WOMAN: You stood nice and tall for the champion.
        NEELA: I was thinking.
        FERRY WOMAN: Don't. Not on the Palm.
    - else:
        FERRY WOMAN: You went down quick for the champion.
        NEELA: I've had practice.
    }
    FERRY WOMAN: Mahanagar came in early.
    NEELA: For the festival.
    FERRY WOMAN: For our copper.
    -> market
+ [@trigger:water_steps]
    -> s11_revati


// ============================================================================
// 11. Revati's boat. Around noon, at the bottom of the market's water steps.
// ============================================================================
=== s11_revati ===
>>> scene revati_boat_noon
>>> control on
// A broad old working boat with a mast, nets heaped everywhere, a net locker at the stern. From the mast
// hangs the Salt Strike memorial: a rope with a knot for each diver who died. Revati wears her old dive
// suit cut down for shore work, under a deck coat, a net-mending tool built into the right glove. She
// hasn't dived in years. Tara sits at her feet.
// No music: the net needle, water against the hull, Tara gagging, Tara laughing.
>>> reach revati_boat
REVATI: Sit. Eat. Don't drip on my nets. # how: not looking up from her net
// Varun sits. She puts a piece of fried bread in his hand without looking.
>>> cue anim revati_gives_bread
NEELA: He's had breakfast.
REVATI: He's had your breakfast.
VARUN: I'm not hungry.
// He eats it.
REVATI: Three years I've been feeding him.
// She holds the net needle out to Neela.
REVATI: That hole. Then that one. Tighter than last time.
// Mend the net: work the needle through the mesh, pull, knot, next hole, one hole at a time, for the
// rest of the scene. A loose knot just gets a look from Revati, and Neela redoes it.
>>> start mend_net
// When Revati reaches behind her for the shuttle, Varun has already put it in her hand. Neither of them notices.
>>> cue anim varun_hands_shuttle
TARA: Two hundred doesn't count. Gran heard the straw.
VARUN: She was asleep.
TARA: She heard it in her sleep.
VARUN: Ninety, then.
TARA: I did a hundred.
VARUN: You did not.
TARA: In my head I did.
// He throws a corner of his bread at her. She catches it and eats it.
>>> cue anim bread_caught
TARA: And I saw the light. It was bigger than the middle king. # how: to Neela
REVATI: The share's doubled again. Next year they'll take the nets.
// She opens a small blue tin stamped with the station's mark and holds out a spoon.
>>> cue anim medicine_tin
REVATI: Tara. Spoon. Now. All of it.
TARA: I had it.
REVATI: You had it on the floor.
// Tara takes it and gags. Varun holds out his hand. Tara lets him lick the spoon. He makes a long, dying
// noise and falls over backwards into the nets, and Tara laughs so hard she has to hang on to the mast.
>>> cue anim varun_dies
>>> wait 3
REVATI: When sir has finished dying. # how: very polite
// Varun stops dying.
REVATI: Four nets, that tin. # how: closing the tin
TARA: I'm going to jump.
TARA: You can go first if you're quick. # how: to Varun
// She's off up the steps toward the hull. Varun, still lying in the nets, reaches up and runs his fingers
// down the memorial rope, knot by knot. He stops at the third. As his fingers reach the rope, the market
// sound dips very slightly: a mix move, not a cue.
>>> cue anim varun_touches_rope
VARUN: That's Papa's knot.
// A pause.
VARUN: Why is Papa on the strike rope if the Gate took him?
// Revati's hands stop on the net. So do Neela's.
>>> stop mend_net
// CHOICE · ch01_rope. No timer.
* [Tell him why it matters]
    ~ ch01_rope = "told"
    NEELA: Three years ago the divers stopped diving for the king. Your papa and Dhruv led it. That took more courage than any dive.
    // Varun sits up and turns to Revati.
    VARUN: Did Papa stop diving?
    REVATI: He stopped. Dhruv stopped. Thirty boats stopped.
    VARUN: What happened?
    REVATI: They stood up.
    VARUN: Where?
    REVATI: Go and jump before Tara beats your score.
    // He goes.
    >>> cue anim varun_runs_to_hull
* [Brush it off]
    ~ ch01_rope = "brushed"
    NEELA: It's an old rope. Go and find Tara.
    // Varun runs off after Tara. Revati looks at Neela for a long moment and says nothing.
    >>> cue anim varun_runs_to_hull
    >>> cue camera revati_long_look
    >>> wait 3
-
// Either way, Revati goes back to her net, and Neela to the hole she was on.
>>> start mend_net
REVATI: Dhruv was asking for you.
// Varun comes back down the steps, dripping and sulking.
>>> cue anim varun_back_dripping
VARUN: Tara cheats.
TARA: I do not! # how: from up on the hull
// He takes Neela's hand and comes with her.
>>> stop mend_net
// Optional: stay and talk to Revati. The exit is the ledge toward Dhruv's winch boat, through Mohan's slipway.
>>> roam revati_boat
-> stay

= stay
* [@trigger:talk_revati]
    REVATI: I did a hundred and ten once.
    NEELA: You did ninety.
    // Revati pulls a knot tight with her teeth.
    >>> cue anim revati_knot_teeth
    REVATI: A hundred and ten.
    -> stay
+ [@trigger:ledge]
    -> s12_slipway


// ============================================================================
// 12. Mohan's slipway. Early afternoon, cut into the outside of the cupped hand's little finger.
// ============================================================================
=== s12_slipway ===
>>> scene mohan_slipway_afternoon
>>> control on
// Boats are hauled out of the water here for painting. Paint pots, brushes, the smell of fresh paint.
// Mohan sits on a stool painting an eye on someone's new bow with a fine brush, tongue between his teeth.
// A plain work suit with paint in every seam and on both gloves; it has never been deep. Kavi stands
// beside him handing him brushes, his own dive gear laid out on the stone exactly as Neela lays out hers.
// Below the slipway, Mohan's own work punt, and beside it Kavi's surprised boat. Off to one side, Mohan's
// apprentice, a boy of about twelve, paints practice eyes on scrap planks. None of them match.
// The ledge from Revati's boat runs straight through; there's no way round it.
// No music: brush strokes, the clink of paint pots, the band far off.
>>> reach slipway
MOHAN: Hold still. # how: to the bow
// Varun stops at the new bow and stares at the wet eye.
VARUN: Why does every boat have eyes?
MOHAN: Eyes, so the boat can find its way home.
VARUN: You always say that.
// Mohan keeps painting. Varun moves on to the apprentice's planks.
VARUN: They don't match.
APPRENTICE: They're not meant to match yet.
MOHAN: They're meant to match.
// Kavi sees them.
{ch01_wire == "gave":
    // Kavi holds up a fan of white notes.
    KAVI: Neela! Look!
    NEELA: The buyer says he gave you half.
    KAVI: Half's a lot! Do you know how many— that's a month, that's more than a—
    NEELA: Half is half, Kavi.
    KAVI: Half of a lot is a lot.
    // Mohan looks up at Neela and gives her one stiff nod. Nothing more.
    >>> cue anim mohan_stiff_nod
- else:
    KAVI: Nothing today. # how: cheerfully
    MOHAN: Brush.
    // Kavi hands him the wrong one. Mohan uses it anyway.
    >>> cue anim wrong_brush
}
// Either way, Mohan reaches up and wipes a smear of paint off Kavi's cheek with his thumb, his eyes
// still on the bow.
>>> cue anim mohan_wipes_cheek
KAVI: Papa. People can see. # how: ducking away
// Varun has stopped dead at the surprised boat. He won't move on until somebody answers, so this always
// plays in full.
VARUN: Kavi's boat looks scared.
KAVI: She's not scared. She's alert.
MOHAN: He bumped my arm.
KAVI: And she's been alert ever since. Alert's faster. Everyone knows that. A boat that's paying attention is—
// Varun leans down and looks the boat in its higher eye. It looks back. Then he lets Neela walk him on.
>>> cue anim varun_eyes_boat
// Kavi straps his knife on and turns to show her.
KAVI: Look. Same as yours.
MOHAN: Don't learn the wrong things from her. # how: to Kavi
KAVI: She's the best diver on the water.
MOHAN: Kiran was the best diver on the water.
// He goes back to the eye. Neela walks on. Optional: stop to talk. The exit is on along the ledge.
>>> roam slipway
-> talk

= talk
* [@trigger:talk_mohan]
    MOHAN: You went down on the turn this morning. # how: painting
    NEELA: Slack water.
    MOHAN: He always went on the turn.
    // Neither of them says anything for a while.
    >>> wait 3
    {saw_board:
        NEELA: Varun says you made his nose too big.
        MOHAN: I made it smaller.
        // He almost smiles. Then, to the bow:
        MOHAN: Hold still. # how: to the bow
    }
    -> talk
* [@trigger:talk_kavi]
    KAVI: He's been on that eye since breakfast. Since breakfast. It's one eye. It's the size of my hand. I could have painted ten eyes by— # how: low, to Neela
    MOHAN: Brush.
    // Kavi hands him one. The right one, this time.
    >>> cue anim right_brush
    -> talk
+ [@trigger:ledge_to_winch_boat]
    -> s13_winch_boat


// ============================================================================
// 13. Dhruv's winch boat. Early afternoon, moored past the slipway.
// ============================================================================
=== s13_winch_boat ===
>>> scene winch_boat_afternoon
>>> control on
// The biggest working boat in town, with a winch arm over its side. From the arm hangs the cargo carrier,
// a heavy yellow cage for hauling salvage up from the deep, lowered to deck height. At its top, a sealed
// dry box with a hinged lid, padded inside: it brings up old glass and anything else that hates water,
// and it's also the divers' refuge. The emergency hood clips inside the lid. There's a flood valve, and a
// release lever on the inside that throws the outside clamps as well, so nobody can be shut in. Dhruv has
// just bolted new ballast plates under the cage.
// Dhruv wears a heavier rig than any diver, the winch and air controls for his whole crew on his forearm.
// He speaks carefully, like a man doing sums. Two crew divers check gear on deck: Jaya, in her forties,
// blunt, and her brother, big, quiet, always eating. Kavi has run on ahead and is aboard, coiling line
// for Dhruv for a few coins.
// No music: the winch's whine, the carrier's cage clinking, gulls.
>>> reach winch_boat
DHRUV: If you dive for me, you check the carrier yourself. Everyone does.
// Check the carrier. If the player skips it, Dhruv waits, and says it again (bark carrier_not_checked).
// While she works, Varun circles the carrier and watches every move.
>>> do open_dry_box
// She lifts the dry box lid. It's empty and padded, and smells of oil and old glass.
VARUN: Why's it yellow?
DHRUV: So that it can be found.
// She runs her thumb round the seal.
>>> do check_seal
// She clips the emergency hood into its place inside the lid. Varun points at it as she does.
>>> do clip_hood
VARUN: What's that for?
DHRUV: Emergencies. If a diver's suit fails, she gets in the box, puts the hood on, and I bring her up.
VARUN: How long does the air last?
DHRUV: Five minutes. Ten, if she doesn't panic.
// A quarter turn of the flood valve and back.
>>> do turn_flood_valve
VARUN: Can I try it on?
DHRUV: No.
VARUN: Why?
DHRUV: It's for emergencies.
VARUN: This is an emergency. I've never tried it on.
// She shuts the lid, clamps it, and pulls the release's test ring. The clamps spring and the lid pops up,
// the same as if someone had pulled the lever inside.
>>> do test_release
DHRUV: Does he stop? # how: to Neela
NEELA: No.
DHRUV: New ballast plates under her. She'll ride heavy. # how: slapping the cage
DHRUV: Jaya. Take the slack out of that line. # how: without turning
JAYA: It's out.
DHRUV: Take it out again.
// Dhruv turns to Neela properly.
DHRUV: First dive to the Gate since the strike. Right at the bottom of old Ratnapuri. Copper as thick as your arm.
// A pause.
DHRUV: If you come back.
NEELA: Why me?
DHRUV: Because you'll come back.
NEELA: That's not a reason.
DHRUV: It's the only one I've got.
// He lets that sit.
>>> wait 2
DHRUV: A crew of four, the pay split four ways. Or you hire the winch and go down alone. Full share, less the winch.
// Neela looks back toward the Palm, where the table stands empty now.
>>> cue camera palm_table_empty
// CHOICE · ch01_dive. No timer. She takes the job either way: the share took everything.
* [Dive with the crew]
    ~ ch01_dive = "crew"
    NEELA: Crew.
    JAYA: Good. You don't talk. # how: checking her seals
* [Go alone]
    ~ ch01_dive = "alone"
    NEELA: Alone.
    DHRUV: Full share, less the winch.
    JAYA: Told you. # how: to her brother
-
KAVI: Take me. # how: from the line he's coiling
DHRUV: No.
KAVI: I did seventy this morning. I can carry, I can hold the line, I can—
NEELA: You were purple.
DHRUV: The Gate is not for one breath, lad. Get yourself a suit.
KAVI: I've got the left glove.
// Jaya laughs, once, like a cough. Kavi sulks for exactly three seconds, then goes back to coiling
// Dhruv's line, faster.
>>> cue anim jaya_laughs
DHRUV: We'll go at sundown.
NEELA: We go on the turn.
DHRUV: Turn's at sundown.
NEELA: Turn's twenty minutes before.
// Dhruv looks at the water for a while.
>>> wait 3
DHRUV: On the turn, then. I'll come by your landing. Bring your own boat behind; I'll not be ferrying you home after.
// Neela nods. Optional, all missable. The exit is back along the ledge.
>>> roam winch_boat
-> deck

= deck
* [@trigger:talk_jaya]
    JAYA: My grandmother said the Gate breathes. She was mad. Right about most things, mind.
    // Her brother eats.
    -> deck
* [@trigger:talk_dhruv]
    NEELA: You knelt fast this morning.
    DHRUV: My knees are old. # how: checking the winch, not looking at her
    NEELA: They weren't, three years ago.
    // Dhruv goes on checking the winch.
    -> deck
+ [@trigger:leave_winch_boat]
    // Something to notice: as Neela leaves, Dhruv hands Jaya a coil of new line to take to Revati's
    // boat rather than walk it over himself, past the rope on her mast.
    >>> cue anim dhruv_sends_jaya_with_line
    -> s14_leaving_varun


// ============================================================================
// 14. Mohan, and leaving Varun. The ledge between Dhruv's boat and Revati's, then Revati's boat.
// ============================================================================
=== s14_leaving_varun ===
>>> scene ledge_afternoon
>>> control on
// No music: the market, Mohan's lowered voice.
// From the hull, Tara's voice.
TARA: Varun! I did a ten!
// Varun's gone, running.
>>> cue anim varun_runs_to_hull
// Mohan has followed Neela along the ledge, his brush still in his hand.
MOHAN: The Gate. You told the boy that's where— # how: low
NEELA: Mohan.
// He stops. He looks over at Varun, out on the hull with Tara. Then he walks back to his slipway and
// doesn't look round.
>>> cue anim mohan_walks_back
>>> reach revati_boat_afternoon
// Revati's boat. Varun has come back, dripping, and Neela crouches to his height.
>>> cue anim crouch_to_varun
VARUN: Can I come?
NEELA: No.
VARUN: I'll stay in the boat.
NEELA: No.
VARUN: I'll stay in the boat with my eyes shut.
NEELA: No.
VARUN: I just want to see it. Where Papa…
NEELA: No.
VARUN: Papa would have—
NEELA: No.
// She kisses his forehead. He lets her, furious about it.
>>> cue anim kiss_forehead
REVATI: Go on. I've got him.
// Varun climbs up onto Revati's net locker and sits with his back to everyone and his arms folded.
>>> cue anim varun_sulks_on_locker
REVATI: Leave him. He's been sulking on that locker since he was six. He'll stop when the bread's hot.
// Neela climbs the steps toward the skiff.
>>> reach steps_to_skiff
// No control (0:05).
>>> control off
// The camera stays behind for a moment. Varun, on the net locker, turns to watch her go. Then he looks
// down at the water. Under the market's noise, very faint, a low hum rises, and his head tilts toward it.
// The hum is heard only in these five seconds, mixed as if it's in his ears: a low, unpitched pressure,
// not a note. Cut.
>>> cue camera stay_with_varun
>>> cue sound hum_in_his_ears
>>> wait 5
// For the team: off screen, Varun slips away from Revati in the late afternoon, while the bread is frying.
// He runs home across the rope bridges and climbs into the carrier's unclamped dry box while the winch boat
// waits at his own landing for Neela to bring her suit down. Nothing in the game shows this until the Gate.
-> s15_dusk_ships


// ============================================================================
// 15. Dusk on the ships. The Palm, late afternoon, the sun low over the sea. 50 seconds, no control.
// ============================================================================
=== s15_dusk_ships ===
>>> scene palm_ships_late_afternoon
>>> control off
// Neela has rowed home for her deep suit. Dhruv will pick her up from her landing on his way north.
// The white Mahanagar ship at the Palm, the low sun behind it. Crates stamped "Spire works" swing aboard
// on a crane. A man stands at the rail, watching the town. His visor is raised, but the sun is behind him
// and his face stays in shadow: a silhouette, never closer than a mid-shot. He is humming the lullaby
// from Neela's flash, softly, as if to himself. No music.
>>> cue camera ship_rail_silhouette
>>> cue sound lullaby_hum
>>> wait 15
// The king's black ship, beside it. Bhairav alone on the deck, his cloak off. He lifts the half-conch from
// his chest and holds it to his ear, like a child listening for the sea, and closes his eyes. Then he takes
// out a knife and a piece of driftwood and starts to carve: a small fish. From behind, then from the side,
// with the winch boat a speck in the corner of the frame. The sea, and the knife on wood.
>>> cue camera bhairav_on_deck
>>> cue sound knife_on_wood
>>> wait 20
// Far off across the harbour, Dhruv's winch boat pulls away from a landing under the first king's elbow
// and heads north, with a small skiff towing behind it.
>>> cue anim winch_boat_heads_north
>>> wait 15
-> s16_gate_down


// ============================================================================
// 16. The Gate: going down. Far to the north, above the abyss. Twenty minutes before sundown, on the turn.
// ============================================================================
=== s16_gate_down ===
>>> scene gate_dive_site_turn
>>> control on
// Low gold light lying on the water. Dhruv's winch boat, with Gopal's skiff tied astern. The carrier hangs
// from the arm, ready.
// Dhruv walks round the carrier, swings the dry box lid down and clamps it shut. He frowns at the readout
// on his forearm.
>>> cue anim dhruv_clamps_lid
DHRUV: Carrier's heavy today.
// He taps the readout, and answers himself.
DHRUV: New plates.
// He lets it go. Nobody checks.
// Neela sits on the gunwale and seals herself into her drowned-age suit: old, heavy, patched a hundred
// times. The left shoulder is from a different generation of the material, smoother and a lighter grey.
// The right glove was Kiran's. It sits loose at the wrist, and she pulls the strap tight with her teeth.
// Seal in her order. Out of order, the seal light blinks red and she redoes it.
>>> do seal_collar
>>> do seal_left_wrist
>>> do seal_right_wrist
// Helmet. She lowers it and twists. The seal light blinks red.
>>> do seal_helmet
// She knocks the collar ring with the heel of her hand, like a door that sticks, and twists again. Green.
>>> do knock_collar_ring
>>> do seal_helmet
// Close-up, inside the helmet: on the rim of the glass, where only she can see it, Varun has drawn a
// cross-eyed crab in grease pencil.
>>> cue camera helmet_crab
// From here her air shows on a gauge on her wrist, and as a thin ring at the edge of the screen that
// empties with it.
>>> cue vfx air_ring
{ch01_dive == "crew":
    // Jaya and her brother seal into their own deep suits beside her: older than hers, every piece from
    // a different decade.
    JAYA: On the turn.
    // Neela nods. Jaya gives her the divers' sign, and Neela returns it.
    >>> cue anim jaya_divers_sign
- else:
    // Dhruv clips the signal line to her harness himself.
    DHRUV: Three tugs and you come up. I'll not argue about it afterwards.
    // Neela nods.
}
// The carrier swings out on its cable and drops.
>>> cue anim carrier_drops
>>> do step_off
// Steer down beside the carrier's cable, through three layers of drowned history. Drifting off the cable:
// one tug from Dhruv's winch draws her gently back. Air can't run out on the way down.
// Low strings on the way down. The creak of stone. Her breathing, loud inside the helmet. The cable humming.
>>> cue music low_strings
>>> reach drowned_towers
// Sunlight still reaches this deep. Glass and steel furred with weed, schools of fish turning through
// empty floors. The gold goes green.
>>> reach palace_domes
// Older, deeper. The green goes blue, and she turns on her helmet lamp. Carved balconies. Through a broken
// dome, a mosaic floor of sea creatures, its colours dull in the lamp.
>>> cue light helmet_lamp
>>> reach the_dark
// For a long moment, nothing but the cable and her lamp. Then, rising out of the dark below her, stone:
// the top of the Gate.
>>> reach gate_top
// The Gate stands on the sea floor at the very bottom: a temple gateway two hundred metres tall, carved
// with sea kings and sea creatures. Her lamp lights one piece of it at a time: a sea king's eye, bigger
// than she is; the curl of a stone fin; a carved hand big enough to stand in. She sinks past the lintel and
// down its face, and keeps sinking. Her lamp is the only light, and it shows how small she is.
// Insert: the cross-eyed crab on the rim of her glass, with a carved stone eye behind it.
>>> cue camera crab_and_stone_eye
// The carrier's cable runs on past her, down to where part of the Gate's roof has fallen in, and the
// carrier disappears through the hole into the hall below. She lands on the sea floor at the foot of the
// Gate and goes in by the front, through the arch. Optional, both missable and never explained.
>>> roam gate_face
-> face

= face
* [@trigger:lintel]
    // Among the carved creatures, one long shape runs the whole width of the lintel, its body covered in
    // rows of small carved dots, like stars. Children are carved riding on its back.
    >>> cue camera lintel_shape
    -> face
* [@trigger:threshold_rope]
    // At the threshold, an old guide rope tied off to a carved fin, green with growth and still holding.
    // It's a diver's knot. Neela's hand, in Kiran's glove, rests on it for a moment.
    // (Before the strike, Kiran's crew dived the Gate. It's his knot.)
    >>> cue anim hand_on_rope
    -> face
+ [@trigger:arch]
    -> s17_gate_halls


// ============================================================================
// 17. The Gate: the halls. Carved halls with collapsed floors, stone faces with closed eyes like sleepers.
// ============================================================================
=== s17_gate_halls ===
>>> scene gate_halls
>>> control on
// The strings fade out as she passes under the Gate's lintel. No music again until the eye moves: about
// four minutes without a score, on purpose. The groan of pressure on stone, her breathing, the tick of the
// air gauge, the slow hush of the water breathing in and out.
>>> cue music fade_out
// Her air ticks down at her wrist. Far ahead through the halls, the carrier's beacon blinks, slow and
// yellow. She follows it. Every twenty seconds or so the water leans toward the black at the back, then
// back out; the silt shows it. The gaps between fallen slabs can only be squeezed through while the flow
// is with her; against it, she's pushed back out, unhurt.
// For the team: the eye is already out there, far off across the abyss floor beyond the last hall's broken
// back wall, level with them, unlit, a slightly darker patch in a dark frame, from the moment she enters.
// On a second playthrough, players can find it.
// Air runs out before Varun appears (more than about three and a half minutes in the halls): her breathing
// goes ragged, the view narrows, the cable jerks as Dhruv starts hauling, and the screen fades to black on
// a long, soft breath in. No text. The game picks up at the last marker with the air she had there: the
// start of this knot (the Gate's threshold), or s17_gate_halls.last_hall once she has reached it.
// Anything she has done stays done.
>>> roam gate_halls
-> halls

= halls
* [@trigger:carved_procession]
    // Along one wall of the second hall: small figures swimming, and above them, filling the wall, the
    // same long starred shape as on the lintel.
    >>> cue camera procession_wall
    -> halls
* [@trigger:lost_lamp]
    // On a ledge: a diver's lamp from before the strike, crusted with growth.
    >>> cue camera lost_lamp
    -> halls
+ [@trigger:last_hall]
    -> last_hall

= last_hall
// The last hall. The carrier sits on the floor beside the altar, its beacon blinking, the blue from the
// broken roof on its cage. Beyond the altar, the broken back wall, and the dark.
// While she works at the altar, with her back to the carrier, the dry box lid lifts a crack. A thin line of
// bubbles. If the player happens to turn, they can see it. Most won't. (Inside the box, Varun has done
// exactly what he watched his mother test: hood on from its clip, flood valve, release.)
>>> cue anim dry_box_lid_lifts
// The spool is held down by old bronze clamps. She works Kiran's hook-knife under each one and pries (hold).
>>> do pry_spool
// The spool comes free, heavier than it looked. She drags it the few metres to the carrier, her air ticking
// faster with the effort, and heaves it into the cage.
>>> do drag_spool_to_carrier
// A crack runs across the floor. Silt boils up out of it. The floor tilts a finger's width.
>>> cue anim floor_cracks
{ch01_dive == "crew":
    // Through the arch to the next hall, Jaya shakes her fist twice, the danger sign, then jabs a finger
    // upward. She and her brother clip onto the down-line, and Dhruv starts winching them up.
    // Neela signs back: coming.
    >>> cue anim jaya_danger_sign
- else:
    // Three tugs come down the line. Dhruv: come up.
    >>> cue anim three_tugs
}
>>> wait 3
// A tap on Neela's shoulder. She turns.
>>> cue anim shoulder_tap
// Close-up through her glass: the cross-eyed crab on the rim, and right behind it, Varun, in the carrier's
// emergency hood, far too big for him: a clear dome over his head with his curls flattened inside it, the
// collar sealed down over his dive skin. A small air light blinks green at the collar. He's grinning.
// Then he sees her face, and stops grinning. Her heartbeat comes up loud.
>>> cue camera varun_through_glass
>>> cue sound heartbeat_loud
>>> wait 3
// From here nothing can fail. Both gauges sit in red but can't reach zero before the eye.
// Sign him back to the carrier: thumb up, hard, then a jab at the carrier. UP!
>>> do sign_up
// Varun holds up one finger: wait. He turns away from her, toward the black beyond the broken wall, where
// she told him his father drowned. Very seriously, he puts two fingers to the brow of his hood, then to the
// water: the divers' sign.
>>> cue anim varun_divers_sign
>>> wait 4
// The Gate groans. Carved beams come down from the ceiling, slow, as everything falls underwater. One lands
// across Varun's leg and pins it in a cloud of silt.
>>> cue anim beams_fall
// Pull (hold and mash). Neela gets her hands under the beam and heaves. It doesn't move. She braces her feet
// and heaves again. Nothing. The beam can't be moved; the pull goes on into the next scene, and if the
// player stops pulling, Neela keeps pulling on her own.
>>> start pull_beam
// Her air ring drops into red. His collar light goes amber, then red.
>>> cue vfx air_ring_red
// Varun is calm. He isn't looking at the beam, or at her. His eyes are on the dark beyond the broken wall,
// and he's listening. The reed straw slips out of his cuff and floats beside him in the silt.
>>> cue anim straw_slips_out
// Under everything, a low pressure is building, too low to be a sound: unpitched, a pressure and a rumble
// with no note in it, starting so low it's hard to say when it began. If it has a pitch, it's music, and
// the music waits for the eye.
>>> cue sound pressure_builds
-> s18_eye


// ============================================================================
// 18. The eye. The last hall, at the Gate's broken back wall, then the rise. No cut from the halls.
// ============================================================================
=== s18_eye ===
>>> scene gate_last_hall
>>> control look
// The camera has settled over Neela's shoulder as she pulls, so the black beyond the broken wall fills the
// frame. The player can only turn it a little. They're still pulling. While the eye is hidden, no music:
// only her breathing, the groan of stone and the unpitched pressure, growing. Light and dress the eye so
// it reads as darkness, with a few specks that could be silt in the lamp.
>>> cue camera over_shoulder_into_dark
// The water stops moving. The silt stops falling. It hangs. Then it starts to drift the wrong way: away from
// them, out through the broken wall and across the floor into the dark, slowly, as if something huge and far
// off is breathing in.
>>> cue vfx silt_drifts_out
>>> wait 4
// The reed straw goes with it, turning end over end, smaller and smaller, until the dark has it.
>>> cue anim straw_drifts_away
>>> wait 4
// Out in the black, far off and level with them, a faint curve, a little lighter than the dark, slowly
// widens. Specks of light in it, like stars. It's wider than the Gate's arch.
>>> cue light eye_curve
>>> wait 4
// Varun's free hand comes up, open, toward it, as if he's waving to a boat going by.
>>> cue anim varun_open_hand
>>> wait 3
// It's an eye. It has been in the frame the whole time.
// The eye moves. It looks at Varun.
>>> cue anim eye_moves
// Silence. Then, only now, the first note of the sea god's song, landing as the eye moves: one long, low
// voice, held, felt in the controller as much as heard.
>>> cue sound silence
>>> cue music sea_god_first_note
// No control (0:15).
>>> control off
// Light runs along the dark. Out from the eye it travels along curves and lines, the way lamps come on along
// a coast at dusk, one after another, until the shape is there: a creature of living light lying along the
// floor of the abyss, its sides covered in patterns like constellations, the same specks that were in its eye.
// It lifts its head from the sea floor. The Gate, two hundred metres of carved stone, stands in front of its
// face like a doorway in front of a whale. The camera pulls back and up, slowly, until Neela and Varun are two
// specks at the broken back wall and the god's lifted head fills the frame beyond it. The song builds out of
// that note, wordless, vast and low.
>>> cue light god_lights_up
>>> cue camera pull_back_reveal
>>> cue music sea_god_song
>>> wait 9
// Then, close: the beam on Varun's leg moves. Nothing touches it. The water itself takes it, lifts it, slow
// and careful, and lays it down on the floor beside him. No new sound: the song simply holds.
// Hold on that. Neela's hands are still braced under the place where the beam was, holding nothing.
>>> cue camera close_on_beam
>>> cue anim beam_lifts
>>> stop pull_beam
>>> wait 6
// Look control returns. Neela grabs Varun and holds on. From here the camera drifts on its own path and the
// player can turn it freely; it eases toward the straw coming back and the eye resting on Neela by itself,
// so nobody misses them.
>>> control look
>>> cue anim neela_holds_varun
>>> cue camera drift
// The god moves. Its body passes over the Gate and around them, and passes, and passes: light running along
// it, constellations sliding by, so long that the player stops waiting for the end of it.
>>> cue anim god_passes
>>> wait 25
// For a moment its light shows what's around the Gate, as far as the light reaches: the first kings' city on
// the sea floor, avenues and low domes and a square, and a stone harbour where carved boats with eyes on their
// prows still sit at their moorings. The Gate isn't the end of anything. It's one door in a wall that runs away
// for miles, on into the dark. One glance; the god carries the scale.
>>> cue light city_glimpse
>>> wait 8
// Its head comes round. It slows. One vast eye stops beside them, close enough that its light fills Varun's
// hood. The pupil narrows, the way a cat's does when it's looking at something very small.
>>> cue anim eye_beside_them
>>> wait 6
// A thread of brightness comes toward Varun, carrying something. The reed straw, turning slowly. It comes to
// rest against his open glove.
>>> cue camera ease_to_straw
>>> cue anim straw_returned
>>> wait 6
// Varun closes his hand on it. Inside the hood he laughs: a burst of bubbles, a muffled shriek. His laugh sits
// clear on top of everything.
>>> cue anim varun_laughs
>>> cue sound varun_laugh
>>> wait 3
// A ripple runs down the god's whole length, head to tail, every constellation flickering in turn.
>>> cue vfx ripple_down_body
>>> wait 4
// Varun grabs his mother's hand. The eye moves to her, and rests on her for one beat. Then it moves away.
>>> cue anim varun_grabs_hand
>>> cue camera ease_to_eye_on_neela
>>> cue anim eye_rests_on_neela
>>> wait 4
// The water carries mother and son up in a tight column of calm light. Its spill touches the palace domes as
// they pass, a flash of mosaic gold and blue, then the drowned towers, light in their broken windows, and
// nothing further. Up toward the setting sun. Jaladhi's theme comes in under the song with full choir.
>>> cue anim column_rise
>>> cue music jaladhi_theme_choir
>>> wait 12
// Below them, the god's light sinks back into the dark.
>>> cue light god_sinks
>>> wait 4
// For the team: the god never makes a sound that could be a word, and nothing on screen names it. No title
// card, no subtitle, no line from Neela. Its light stays at the bottom of the sea: from the surface only a
// glow around Dhruv's boat, from town nothing a person would notice without a spyglass. Bringing back the
// straw is the sea's sense of humour; its look at Neela is the moment it notices the person Varun loves most.
// Cut away during the rise, before they reach the surface.
-> s19_spyglass


// ============================================================================
// 19. The spyglass. The king's black ship at the Palm, as the sun goes down. 20 seconds, no control.
// ============================================================================
=== s19_spyglass ===
>>> scene palm_ships_sundown
>>> control off
// The choir from the rise cuts dead on the cut to him. Wind. Faint laughter from the king's cabin. No music.
>>> cue music cut
>>> cue sound wind_and_cabin_laughter
// Bhairav sits alone on the deck with the half-carved fish in one hand and the knife in the other, looking
// aft at the lit windows of the king's cabin. He has been looking for a long time.
>>> cue camera bhairav_looks_aft
>>> wait 6
// Far to the north, the sea lights up from below around Dhruv's tiny boat. He raises a spyglass: a column of
// light, and in it a woman holding a small boy.
>>> cue anim spyglass
>>> wait 6
// He lowers it, and looks back at the king's windows. His knife stops halfway through the fish.
// Keep it to a look: no push-in on his face, no line, no music cue.
>>> cue anim knife_stops
>>> wait 8
// For the team: the look at the king's windows is the only hint that Bhairav and his sister plan to kill the
// king tomorrow. That he watched the sea save Varun and could have stopped comes out only in Chapter 11.
-> s20_current


// ============================================================================
// 20. "A current." The surface above the abyss, at sunset, beside Dhruv's winch boat.
// ============================================================================
=== s20_current ===
>>> scene abyss_surface_sunset
>>> control off
// They burst out into a circle of glass-flat sea around Dhruv's boat, with the sunset lying on it without a
// ripple. Then ordinary waves roll back in from the edges. Gulls. The winch. No music.
>>> cue anim burst_into_flat_sea
>>> cue sound waves_rush_back
>>> wait 4
// Neela tears off her helmet. She pulls Varun's hood off and clutches him. He coughs, then laughs.
>>> cue anim hood_off_clutch
>>> wait 3
VARUN: It hummed, Maa!
{ch01_dive == "crew":
    // Jaya and her brother are already on Dhruv's deck, helmets off, winched up the down-line when the floor cracked.
    JAYA: The silt lit up under us. Like a lamp in a bucket.
    HER BROTHER: Saw it.
}
// Dhruv is staring at the water, which was flat a moment ago.
DHRUV: What was that?
NEELA: A current.
>>> control on
// She hauls Varun up the side.
>>> do haul_varun_aboard
// The winch whines. The carrier comes up out of the sea, streaming: the spool in the cage, and the dry box
// at the top hanging open and empty. Dhruv looks at the dry box. Then at Varun.
>>> cue anim carrier_surfaces
>>> wait 4
DHRUV: Heavy.
// Neela doesn't answer.
>>> wait 2
-> s21_lamps


// ============================================================================
// 21. Lamps on the water. The harbour mouth, dusk going to night.
// ============================================================================
=== s21_lamps ===
>>> scene harbour_mouth_night
>>> control on
// The harbour is full of small boats with lamps, spread across the water, too many for Dhruv's big winch boat
// to get through. Varun asleep against her, wrapped in a blanket from Dhruv's boat. Her deep suit in the
// bottom of the skiff. No score: waves and oars, the calls passing across the water. The camera stays with
// Neela throughout.
// Neela casts off Gopal's skiff and rows in through them.
>>> do cast_off_skiff
// Festival lanterns light up one by one across the stone kings' shoulders.
>>> cue light festival_lanterns
>>> reach search_lamps
// All over the dark water, small lamps, and voices calling. Revati's voice is among them, hoarse.
VOICES: Varun! …Varun!
NEELA: I've got him. # how: calling
// The words go from boat to boat, quieter each time.
A VOICE: She's got him.
ANOTHER VOICE: Neela's got him.
// One by one, the lamps turn for home.
>>> cue anim lamps_turn_home
>>> reach kavi_alongside
// One comes the other way: Kavi in the surprised boat, a lamp on a pole, his coat soaked through.
// He pulls alongside.
KAVI: Where was he?
NEELA: With me.
// Kavi looks at her wet hair, at the deep suit in the bottom of the skiff, at the sleeping boy in Dhruv's
// blanket. He works it out. His mouth opens.
NEELA: Kavi.
KAVI: I'm not saying anything.
// He grabs her gunwale and lets her tow him.
>>> cue anim kavi_holds_gunwale
KAVI: I've been out since Revati started shouting. Before that, nearly. Round the second king twice. Under all the bridges. The ferry woman says she did the whole west side, she did the west side of her own raft, she never—
NEELA: Kavi.
KAVI: Twice. Gopal went round once and went home for his tea.
// Neela rows. Kavi keeps going, quieter, about which bridges.
// NEW: the script has Kavi keep going about which bridges but doesn't write it.
KAVI: …and the low one by the market steps, you have to lie flat for that one. I did that one twice. # how: quieter
>>> reach revati_boat_night
// At Revati's boat he lets go. There are boats everywhere, and he's one of them. The camera doesn't follow him.
>>> cue anim kavi_lets_go
// Revati stands at the rail with a lamp. Tara is asleep in the nets behind her.
REVATI: I turned round and he was gone.
NEELA: He was with me.
// Revati looks at the sleeping boy, at the suit in the bottom of the boat, at Neela. She knows who that answer
// is for. She looks away first.
>>> cue anim revati_looks_away
>>> wait 3
REVATI: Thank you, Neela. Tell sir I'll see him in the morning. # how: very polite
// She passes a covered bowl across the gap.
>>> cue anim revati_passes_bowl
REVATI: For when he wakes. He'll say he's not hungry.
// Far off, the band runs through the festival tune one last time. It comes round to the high note, and the
// trumpet hits it. Somewhere across the water, a few people cheer. Neela, rowing, nearly laughs.
>>> cue sound trumpet_hits_note
>>> reach home_landing_night
-> s22_drying_hair


// ============================================================================
// 22. Drying his hair. Inside the house, by lamplight.
// ============================================================================
=== s22_drying_hair ===
>>> scene house_lamplight_night
>>> control look
// She carries him up the ladder. The lamp hissing, water under the stilts. No music.
// Dry his hair (move the towel). She dries his hair, hard.
>>> start dry_hair
NEELA: You don't. Ever. You hear me? You don't ever—
VARUN: Ow. # how: half awake
NEELA: Ever.
// She stops. She holds him, and doesn't let go for a long time.
>>> stop dry_hair
>>> cue anim holds_him
>>> wait 5
VARUN: The sea saved me. Like when I was a baby.
NEELA: Who told you that?
VARUN: Nobody. I remember the hum.
NEELA: Tell no one. Promise me.
VARUN: Can I tell Tara?
NEELA: No one.
VARUN: Tara's not no one.
NEELA: Varun.
VARUN: …Promise.
// Give him Revati's bowl. If the player doesn't, he takes it.
>>> do give_bowl
VARUN: I'm not hungry.
// He eats all of it, then climbs into his hammock with the reed straw still in his fist. No cut.
>>> cue anim varun_into_hammock
-> s23_did_papa_drown


// ============================================================================
// 23. "Did Papa drown?" The same room, a few minutes later. The lamp turned low.
// ============================================================================
=== s23_did_papa_drown ===
>>> scene house_hammock_night
>>> control look
// Varun in his hammock, nearly asleep. Neela sitting beside him. Close, at hammock height: his face and
// her hand. No music: the lamp, the stilts, the water.
VARUN: It wouldn't let me drown. Why did it let Papa? # how: half asleep
// A pause.
>>> wait 2
VARUN: Maa… did Papa drown? # timer: 8 # timeout: 3
// THE BIG CHOICE · ch01_papa. Timed: about eight seconds from the end of his line. The only timer is a thin
// ring of lamplight closing slowly around the two answers. No numbers. Extended timers: twice as slowly.
// Timers paused: @silent appears as text, [Say nothing], so silence stays a choice.
// Saying nothing, or letting the light close, protects him: ch01_papa_how = "silent".
// Nothing on screen says the game will remember.
* [Tell the truth]
    ~ ch01_papa = "truth"
    ~ ch01_papa_how = "spoke"
    NEELA: No. He stood up to the king's share. A man from Mahanagar killed him. On the Palm. His name is Shamsher.
    // A long quiet. (He stood on the Palm this morning, on a crate, in front of Bhairav. Let the player
    // get there at the same moment he does. No flashback.)
    >>> wait 4
    VARUN: You said the Gate.
    NEELA: I know.
    // He stays on his back, looking up at the ceiling. Then, once, to the ceiling, trying it out:
    VARUN: Shamsher. # how: to the ceiling, trying it out
    // After "Shamsher", nothing at all for two seconds.
    >>> cue sound silence
    >>> wait 2
* [Keep protecting him]
    ~ ch01_papa = "protect"
    ~ ch01_papa_how = "spoke"
    NEELA: Yes. At the Gate. The sea doesn't save everyone, little fish.
    // He turns to the wall. His eyes stay open.
    >>> cue anim varun_turns_to_wall
* [@silent]
    ~ ch01_papa = "protect"
    ~ ch01_papa_how = "silent"
    // She says nothing. She strokes his hair. He falls asleep holding her finger, with the straw in his other hand.
    >>> cue anim strokes_his_hair
-
// After each branch, hold longer than is comfortable.
>>> cue camera hold_long
>>> wait 5
// Neela goes out to the deck.
-> s24_open_hand


// ============================================================================
// 24. The open hand. The deck where they ate breakfast, late at night.
// ============================================================================
=== s24_open_hand ===
>>> scene house_deck_night
>>> control look
// The stone kings black against the stars, festival lanterns along their shoulders. The white Mahanagar ship
// glowing at the Palm. High above, one small, steady light that doesn't twinkle: Mahanagar's station.
// Wide first: Neela small on the deck under the kings. The sea, quiet. Jaladhi's theme, very low, from the
// moment she sits down.
>>> cue camera wide_deck_under_kings
>>> cue music jaladhi_theme_low
// Neela sits alone at the edge of the deck, her feet in the water.
// Lower your hand into the sea. The scene waits for the player, however long that takes.
>>> do lower_hand
// She lowers her hand into the water, open. Close on her hand in the water.
>>> cue camera close_on_hand
// For the first time since Kiran died, something holds her hand. The water closes around her open fingers,
// warm, like another hand. She doesn't pull away. The small waves around her hand go still: the lapping
// around it stops while the rest of the harbour goes on.
>>> cue anim sea_holds_hand
>>> cue sound lapping_stops
// Hold to keep her hand there, open. After about twelve to fifteen seconds the player can let go whenever
// they like; until they do, the scene lingers and the theme plays on. Letting go early: her hand comes up out
// of the water, dripping, the surface rises a little after her fingers, then settles; she can lower it again,
// and the hold picks up where it left off. With holds set to toggles, one press keeps her hand there.
>>> do hold_hand min=12
// When they let go, her fingers loosen, and the water goes on holding her hand for a moment longer before it
// lets her go. For once, someone else is holding on to her.
>>> cue anim sea_lets_go
>>> cue music fade_out
>>> wait 3
// Then silence, and black. Nothing comes after it.
>>> cue sound silence
>>> cue camera cut_to_black
-> END

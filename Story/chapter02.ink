// Chapter 2: The Choosing
// Converted from the locked production script, Docs/chapters/02-the-choosing.md (draft 3). Every spoken
// line, the scene order, the branches and the choice consequences come from it word for word. The few
// lines the script asks for but doesn't write are marked "// NEW:".
//
// Conventions are in README.md. In this file:
//   - One knot per scene, s01_festival_morning to s17_for_one_day, each opening with >>> scene and >>> control.
//   - Where the script gives a fallback time: ">>> do <action> auto=<s>" if the game finishes it for the
//     player, "nudge=<s> bark=<knot>" if it only hints. Untimed fallbacks are comments.
//   - ">>> start" / ">>> stop" for what the player keeps doing while people talk.
//   - The sea button (README, "The sea button"): ">>> do hold_sea" is a hold, and Ink never says which hand;
//     the player decides. Before scene 11 the command isn't live: a tap and a fresh press, or a full squeeze,
//     still asks, and her hand stays open.
//   - Heart values (README, "The sea's counts"): four counted stretches, each between ">>> stretch begin"
//     and ">>> stretch end". At each end the game writes sea_asks and sea_commands; the block after it adds
//     the script's step (race +1, harbour +1, spire +2, rescue +2) and clears both. Nothing else in this
//     chapter touches trust_ or fear_, so it runs from 0 to 6 each way. Nothing before the race counts.
//   - Barks named in comments (spoon_curl, rescue_nudge and so on) live in chapter02_barks.ink.
//   - Waits in no-control stretches are first-build guesses; tune them against the storyboard.
//   - Branches on Chapter 1 test the logged ch01_ variables directly (ch01_wire, ch01_dive, ch01_papa).
//     The game restores them when the chapter loads.

INCLUDE globals.ink

// Chapter-only state. Not logged.
VAR race_bet = ""     // "kavi" or "girl": the bet with Gopal before the race (2); Gopal pays out after it
VAR three_done = 0    // how many of Tara, the old fisherman and the divers are done (13); the kings open at 2

~ chapter = 2

-> s01_festival_morning


// ============================================================================
// 1. Festival morning. Day 1, early morning, golden. Neela's house, then over the rope bridges to Revati's
//    boat at the bottom of the market's water steps. The town is dressed for the Tide Festival.
// ============================================================================
=== s01_festival_morning ===
>>> scene house_deck_festival_morning
>>> control look
// In: from black, the morning after the Gate. Power: none; Neela isn't Bound yet.
// The script gives no chapter card; this one follows Chapter 1's opening.
>>> cue text chapter_card Chapter 2: The Choosing.
// No score. Festival noise building: the band tuning, a drum somewhere, frying, kids. The trumpet practises
// the high note it finally hit last night, and hits it, and hits it again, very pleased.
>>> cue sound festival_morning
>>> cue sound trumpet_practises_note
// Neela is asleep on the deck where she sat down last night, one arm still hanging over the edge. Varun is
// shaking her.
VARUN: Maa. Maa. Revati said first thing. It's first thing.
NEELA: Mm.
VARUN: Can you come? She likes you more.
// Wake up. Nothing can go wrong in this scene.
>>> do wake_up
>>> control on
// Walk Varun to Revati's: he daren't go alone. Over the rope bridges toward the market. Festival everywhere:
// paper fish lanterns on every rail, bunting of folded paper fish strung between the kings' shoulders, nearly
// every boat's eyes freshly painted, kids in their cleanest dive skins. A man balancing on a mast to hang a
// lantern, kids racing along the bridges, someone frying dough already.
>>> roam rope_bridges
-> bridges

= bridges
* [@trigger:lantern_kids]
    // A kid runs past with a lantern bigger than he is. Another one, behind him:
    ANOTHER KID: That's mine.
    // They don't stop.
    -> bridges
+ [@trigger:slipway]
    -> slipway

= slipway
// On the slipway under the market, Mohan is asleep on his stool, brush still in his hand. Every boat around
// him has new eyes, still wet. He painted all night. As they pass, he wakes and lifts the brush: not quite
// a wave.
>>> cue anim mohan_wakes_lifts_brush
{ch01_wire == "gave":
    // He gives Neela one small nod as well.
    >>> cue anim mohan_small_nod
}
// Optional, all missable. The exit is on to Revati's boat.
>>> roam slipway_morning
-> stops

= stops
* [@trigger:new_eyes]
    // Stop and look at the new eyes. Every new pair matches. Kavi's surprised boat, tied at the end, still
    // has one eye higher than the other.
    NEELA: You didn't sleep.
    MOHAN: Festival.
    // He goes back to sleep on the stool.
    >>> cue anim mohan_back_to_sleep
    -> stops
* [@trigger:gopal_boat]
    // Gopal's boat, setting up below the steps.
    GOPAL: Festival sprats! Festival price! Which is the same as the— partner, off the scales— the same as the usual price, but festive.
    -> stops
+ [@trigger:revati_boat]
    -> revati

= revati
// Revati's boat. Revati is mending. She doesn't look up.
REVATI: Sir.
VARUN: Morning, Revati.
REVATI: Sit. Explain. Then eat.
VARUN: I was with Maa.
// Revati looks at Neela.
NEELA: He was with me.
REVATI: So I hear.
REVATI: Next time, sir, you tell me first, you tell me loud, and you take a coat. # how: to Varun
VARUN: Yes, Revati.
// She puts fried bread in his hand. Tara is already on the net locker with the blue tin, taking her spoon
// without being told, pulling a face. Revati takes the tin from her, shakes it by her ear, and frowns at it.
// Then she puts it away.
>>> cue anim revati_gives_bread
>>> cue anim revati_shakes_tin
TARA: Kavi says you went to the Gate. # how: to Varun, the second Revati turns away
VARUN: Kavi talks.
TARA: Did you see it? The light? I said there was a light, I said it—
VARUN: There was a—
// He sees Neela watching him.
>>> cue camera neela_watching
VARUN: —a current.
TARA: That's your lying face.
VARUN: It's my face.
TARA: It's your lying face. You do it when you've had the last fried bread.
VARUN: It had an eye, Tara, and it was bigger than— # how: bursting
NEELA: Varun.
VARUN: —than a boat. A current. With an eye. That's a— it's a kind of fish.
TARA: That's not a fish.
// Varun shuts his mouth and eats his bread. Tara narrows her eyes at him and doesn't let it go for the rest
// of the morning.
>>> cue anim tara_narrows_eyes
// Out on the water, people are already telling last night's other story.
{ch01_dive == "crew":
    // Jaya's voice carries from a passing boat.
    JAYA: …lit up under us like a lamp in a bucket, I'm telling you, the whole… # how: carrying from a passing boat
- else:
    DHRUV: A current. That's all it was. A current. # how: poling past, to someone who's asked
}
// Out: a drum from the harbour. The young divers' race is starting.
>>> cue sound drum_harbour
-> s02_race


// ============================================================================
// 2. The race. Mid-morning, from Revati's boat and the market steps. Each racer dives from the market's water
//    steps, swims under the middle king's wrist and along the old drowned street between his two hands on one
//    breath, and comes up at the Palm's thumb. The old man from the tide board is the judge.
// ============================================================================
=== s02_race ===
>>> scene market_steps_race
>>> control on
// Power: none. Kavi's surprised boat has a lantern tied to its bow, which makes it look even more astonished.
// Festival band from up the finger. The crowd, cheering wrong names.
>>> cue music festival_band
// Racers crouch along the bottom of the market's water steps. Kavi, with the surprised boat tied up behind
// him, stands and waves both arms at Neela.
>>> cue anim kavi_waves_both_arms
{ch01_wire == "gave":
    // He holds up both hands, gloved.
    KAVI: Both gloves! I bought the right one!
- else:
    // He holds up one.
    KAVI: Still just the left!
}
// He gives her the divers' sign. Returning it (press: two fingers to her brow, then to the water) is optional
// and the game's own. Nothing is logged.
>>> cue anim kavi_divers_sign
// Watch the race from the roof of Revati's boat, or bet on it with Gopal first. Climbing onto Revati's roof
// starts it; the drum goes after about 30 seconds anyway (a first-build guess; the script gives no time).
>>> roam race_steps auto=30
-> steps

= steps
* [@trigger:bet_gopal]
    // Bet with Gopal, before the drum: talk to him at the steps. Missable, not logged.
    GOPAL: Bets! Kavi at three to one, the girl at two, the— partner, that's the slate, don't eat the slate—
    * * [Bet on Kavi]
        ~ race_bet = "kavi"
    * * [Bet on the girl]
        ~ race_bet = "girl"
    - - -> steps
+ [@trigger:revati_roof]
    -> race

= race
// The drum. They go in. Underwater, a stream of young divers along the drowned street, bubbles, fins with
// eyes painted on them. Underwater, the music drops out to bubbles and the racers' kicks.
>>> cue sound race_drum
>>> cue camera race_underwater
// Cheer (press) if you like.
>>> start cheer
>>> wait 8
// They come up at the thumb. A girl first. Kavi a hair behind.
>>> cue camera racers_surface
OLD MAN: Second.
KAVI: She was first by a hair! A hair, and my hair was in front of her hair, I was— the line moved, did anyone see the line move—
OLD MAN: Second.
// Kavi slaps the water with both hands and sinks to his nose, blowing bubbles.
>>> cue anim kavi_sinks_blowing_bubbles
>>> stop cheer
VARUN: He was second.
NEELA: He was.
{
- race_bet == "kavi":
    // Bet on Kavi: she loses two fish.
    >>> cue anim pays_gopal_two_fish
- race_bet == "girl":
    // Bet on the girl: Gopal pays in sprats, with a long face.
    >>> cue anim gopal_pays_sprats
}
// Out: a herald's horn from the king's black ship. The honoured guest is coming.
-> s03_honoured_guest


// ============================================================================
// 3. The honoured guest. Noon. The market's water steps, beside Revati's boat. The white Mahanagar ship at the
//    Palm; the king's black ship beside it, dressed for the festival, a dais on its bow. Raja Ratnakar on the
//    dais (big, showy, sea-blue armour refinished to look new, a cloak the colour of deep water), Bhairav
//    behind him.
// ============================================================================
=== s03_honoured_guest ===
>>> scene market_steps_noon
>>> control on
// Vasundhara came down from the station at dawn. Now she rows herself across the harbour from the white ship in
// a small hired boat, alone at the oars. A Mahanagar tender follows at a polite distance, soldiers in mirrored
// visors. Her head of security stands at its bow, visor down; the camera never singles him out.
// For the team: her collar stays closed all chapter, and her half of the conch is never in frame.
// No score: the harbour, the herald, the band tuning up the finger. The king's voice comes across the harbour
// carried by the water itself, close in everyone's ear, with a slight wet shimmer, as if the sea spoke for him.
>>> cue sound herald_horn
HERALD: The Chancellor of Mahanagar! Honoured guest of Raja Ratnakar, Lord of the Tides! # how: from the black ship
RATNAKAR: Chancellor! You row like a fishwife! Come aboard! # how: carried by the water, close in everyone's ear
VASUNDHARA: After I've seen your market, Majesty. # how: calling back, easy, still rowing
// The steps go quiet. Nobody tells the king "after". Ratnakar roars with laughter.
>>> cue sound ratnakar_roars_laughing
RATNAKAR: She refuses me! Somebody bring her a fish!
// She brings the little boat in alongside Revati's, neatly, with one stroke to spare.
>>> cue anim vasundhara_comes_alongside
VASUNDHARA: May I tie up here?
REVATI: You may. # how: a long look
// Vasundhara throws a line round Revati's cleat and ties it off without looking at her hands: the first knot
// every Jaladhi child learns. The camera passes it. Nobody says anything.
>>> cue camera passes_first_knot
// Varun is on the bottom step. She kneels in her boat so her face is level with his, and the camera kneels
// too, at Varun's height.
>>> cue camera kneel_to_varun
VASUNDHARA: Hello. What's your name?
VARUN: Varun.
VASUNDHARA: Vasundhara. It's too long. Everybody gets it wrong.
VARUN: Vasun— Vasunda—
VASUNDHARA: See?
// He laughs. She takes a sweet in white-and-gold paper from her coat and holds it out.
>>> cue anim holds_out_sweet
{ch01_papa == "truth":
    // Varun looks at the white-and-gold paper, then at Neela, and doesn't take it.
    >>> cue anim varun_looks_at_neela
    VASUNDHARA: Your mother can say no.
    // Neela nods. Varun takes it.
    >>> cue anim neela_nods
- else:
    // He takes it.
    >>> cue anim varun_takes_sweet
}
VARUN: What is it?
VASUNDHARA: Try it.
// He tries it. His whole face changes.
VARUN: It's like sweet tea. But you can bite it.
VASUNDHARA: That's exactly what it's like.
VARUN: Have you got boats? In Mahanagar?
VASUNDHARA: Thousands. The children race them down the water channels.
VARUN: Who wins?
VASUNDHARA: Usually whoever cheats best.
// Varun laughs so hard he has to sit down on the step. Tara has been hiding behind Revati.
>>> cue anim varun_sits_laughing
VASUNDHARA: And you? # how: to Tara
TARA: Tara.
VASUNDHARA: Tara.
// She looks up at Revati's mast.
VASUNDHARA: Your mast step's cracked.
REVATI: Ten years.
VASUNDHARA: Wedge it with something that swells. Not pine.
REVATI: Salt-oak. # how: after a moment
VASUNDHARA: Salt-oak.
// Revati looks at her differently after that.
// Pick one, not logged. If the player doesn't pick, Neela says nothing (the script gives no time).
NEELA: You know boats. # timer: 5 # timeout: 2
* [Where did you learn?]
    VASUNDHARA: Here. On this water.
* [Say nothing]
    // Neela waits.
    VASUNDHARA: I grew up on this water.
-
NEELA: Where?
VASUNDHARA: A village out on the eastern reefs.
NEELA: There's nothing on the eastern reefs.
VASUNDHARA: Not now.
// She looks across the harbour at the black ship, and lowers her voice.
VASUNDHARA: The king put it under.
NEELA: When?
VASUNDHARA: Before your first dive.
// Neela doesn't answer. Vasundhara turns back to Varun.
VASUNDHARA: Is that sweet gone already?
VARUN: No. # how: mouth full
// She holds a second sweet out past him, to the girl behind Revati.
VASUNDHARA: And one for Tara.
// Tara comes out just far enough to take it. Neela nearly smiles.
>>> cue anim tara_takes_sweet
RATNAKAR: Chancellor! The tide won't wait! # how: the water carrying it
VASUNDHARA: It will, though. That's rather the point of him. # how: to Neela, quietly
REVATI: You'll want to go to his ship.
VASUNDHARA: I'll watch from here. You see more from the steps.
// She climbs out of her boat and stays.
>>> cue anim vasundhara_climbs_out
// Optional, all missable, before the band starts. The band strikes up on its own: the game takes the exit
// after about 20 seconds (a first-build guess; the script gives no time).
>>> roam market_steps_noon auto=20
-> steps

= steps
* [@trigger:gopal_sprats]
    // Gopal tries to sell her sprats. She pays with a white note.
    >>> cue anim vasundhara_pays_white_note
    VASUNDHARA: Keep the rest.
    // Gopal opens his mouth, and for once nothing comes out of it at all.
    -> steps
* [@trigger:talk_vasundhara]
    VASUNDHARA: Is he always this loud?
    NEELA: Louder at night.
    -> steps
+ [@trigger:band_strikes_up]
    -> s04_standing_tide


// ============================================================================
// 4. The Standing Tide. Mid-afternoon, the market steps and the whole harbour. The festival's peak: the whole
//    town on boats, steps and bridges, a paper fish lantern in every hand. Neela on the steps with Vasundhara
//    beside her. Varun and Tara on Revati's boat just below, Revati holding the back of Tara's coat.
// ============================================================================
=== s04_standing_tide ===
>>> scene market_steps_standing_tide
>>> control look
// In: the band. Power: none until the end. The camera is the player's to look around until the stillness.
// Camera: keep both sides of the festival in frame, Neela on the steps and Varun on Revati's boat just below
// her. The king's death is small and far away: his silhouette at the bow, the raised fist going one beat higher
// and then folding, and his voice going out of everyone's ear. Don't cut closer.
>>> cue music festival_band
HERALD: The Standing Tide!
// On the black ship's bow, Ratnakar raises his fist.
>>> cue anim ratnakar_raises_fist
RATNAKAR: Up, my girl. Up. # how: carried by the water, close in everyone's ear
// The harbour rises. All around the Palm, the sea climbs into a ring of standing water three storeys high:
// glassy, perfectly still, sharp at the edges. Not one wave moves on it. The crowd cheers. They always cheer.
// The Standing Tide makes no sound at all: under the cheering, the sea goes silent.
>>> cue vfx standing_tide_ring
>>> cue sound crowd_cheers
// On Revati's boat, Varun puts his hands over his ears.
>>> cue anim varun_hands_over_ears
TARA: It's loud!
VARUN: Not them. Under. It's too quiet under.
// A small fishing boat has drifted too near the ring. Ratnakar flicks his fist. A tongue of water flips the
// boat over. A man and his daughter come up in the water, spluttering. Laughter from the black ship. The crowd
// laughs a beat late. Neela doesn't. Neither does Vasundhara. Neighbours haul the two of them out.
>>> cue anim king_flips_boat
>>> wait 4
// Then the king sees the band.
RATNAKAR: Trumpet!
// The trumpet player freezes.
RATNAKAR: Forty years you've played my festival. Forty years you've missed that note. Have you found it yet?
TRUMPET: Last night, Majesty! # how: shouting back, terrified and proud
RATNAKAR: Last night! Then give it to me! Give it to me now! # how: delighted
RATNAKAR: Lanterns! # how: to the harbour
// The band starts the tune. All over the harbour, people light their paper fish.
>>> cue music festival_tune
// Light yours, and let it go. Not released within about 6 seconds: the wind pulls it free of Neela's hand.
>>> do release_lantern auto=6
// On the steps, Neela's rises with the rest. Just below her, on Revati's boat, Varun's, which he folded
// himself, rises sideways. Hundreds of glowing paper fish climb into the afternoon air over the standing water.
// Far across the harbour, at the black ship's bow, the king has had his fist up since the band began, and his
// laughter comes across the water, close in everyone's ear. People around him on the dais: his guard, and a
// tall shape behind him.
>>> cue anim lanterns_rise
>>> wait 6
// The tune climbs toward its high note. The trumpet player draws a huge breath. On that breath, the king lifts
// his fist one beat higher.
>>> cue anim trumpet_inhale
>>> cue anim king_fist_one_beat_higher
// His laughter stops in everyone's ear, mid-breath, as if a door had shut. At the bow, his silhouette folds
// forward over the rail. Nobody sees why.
>>> cue sound king_laughter_cuts_out
>>> cue anim king_folds_over_rail
>>> wait 2
// For the team: Bhairav steps in close, the way a champion steadies his king, and puts a thin blade under the
// raised arm, between the plates, from behind. His cloak hides it. He takes the king's weight and lets him fold
// over the rail, the fist still closed. Chapter 6 repeats this exact gesture from the deck. This chapter never
// shows the blade.
// Then everything stops. A paper lantern hangs motionless in the air over the water. The trumpet player's
// cheeks are full, and there is no sound. The ring of standing water hangs where it is. Nobody moves. No gull,
// no wave, no breath. Every sound stops, music included: not a fade, a cut to nothing.
>>> control off
>>> cue music cut
>>> cue sound cut_to_nothing
>>> cue vfx world_still
>>> cue camera lantern_and_trumpet_cheeks
// Three seconds of complete stillness.
>>> wait 3
-> s05_held_sea


// ============================================================================
// 5. The Held Sea. The same moment, on the market steps. The harbour packed with boats; the black ship at the
//    Palm with the dead king on its bow; the ring of standing water round the Palm; the open sea beyond.
// ============================================================================
=== s05_held_sea ===
>>> scene market_steps_held_sea
>>> control off
// In: no cut from the stillness. Why so violent: the sea is flinching. Ratnakar ruled it with his fist for forty
// years and died at the height of it, fist clenched round the Standing Tide. In agony it lashes out, and pulls
// away from the hand that held it: from the black ship first, then from everything.
// Power: Neela is Bound from the first second. Her first act is instinct, with an open hand. Not counted. The
// command isn't live yet: whatever the player does with the button, her hand stays open.
// Colour floods back, brighter than before. Sound comes back as a roar.
>>> cue vfx colour_floods_back
>>> cue sound roar_returns
// The sea rises around Neela. The water at the foot of the steps climbs them, round her ankles, her knees,
// swirling up around her as if it had been looking for her. Her eyes turn deep blue. She doesn't understand
// any of it. Vasundhara, beside her, steps back, and sees her eyes.
>>> cue vfx sea_rises_round_neela
>>> cue anim vasundhara_steps_back
// Cut: the black ship's deck. Bhairav at the rail, the king's body a heap of cloak at his feet. His eyes go first
// to Revati's boat at the foot of the market steps, and the boy standing up in it. Then to the woman beside it,
// with the sea climbing around her. His knees give. He catches the rail with both hands and holds himself up.
// Held long enough to see all of it, no push-in, before the drawdown.
>>> cue camera bhairav_at_rail
>>> wait 6
// Cut back. The ring of standing water round the Palm drops with a crash. Then the sea pulls away from the black
// ship: the water round its hull drains in a widening circle, as if the sea were snatching itself back from a
// hand, and the ship settles, groaning, on the bottom. The drawdown must read as a circle opening round the
// black ship before it spreads. A long sucking hiss, loudest round the black ship, and hulls grinding on stone.
>>> cue camera back_to_steps
>>> cue vfx ring_drops
>>> cue vfx drawdown_round_black_ship
>>> cue sound drawdown_hiss
>>> wait 4
// The pull spreads across the whole harbour. Water drains away from the steps and the hulls toward the open sea,
// faster and faster. Boats slide backwards. Mooring lines snap. Lanterns and bunting tear loose. Parents grab
// children. Revati's line parts. Her boat slides out from the steps with Revati, Tara and Varun aboard.
>>> cue vfx harbour_drains
>>> cue anim revati_boat_slides_out
// Vasundhara is already moving. She picks up the girl who folds lanterns, sets her on her hip, and says one word,
// not loudly.
>>> cue anim vasundhara_lifts_lantern_girl
VASUNDHARA: Up.
// People follow her up the steps. She knows what water going out means.
>>> cue anim crowd_follows_up_steps
// Beyond the harbour mouth, the sea is rising. Out at the horizon it climbs into a wall of turquoise, and goes on
// climbing until there is no horizon at all, only water filling the sky behind the stone kings. The three kings
// look small against it. Set the wall by how tall it looks from the steps: it fills the sky behind the kings,
// and the kings and Varun's boat stay in the shot.
>>> cue vfx wall_rises
>>> wait 4
// On Revati's boat, sliding toward it, Varun looks back at her. Neela reaches out to him. Her hand is open.
>>> cue anim varun_looks_back
>>> control look
// Hold. The wall pulses: once. Twice. On the third, the sea stops. Three deep swells of sound, the third cut off
// short. Not pressed within about four seconds: Neela's hand is already out and she holds anyway. It's instinct.
>>> do hold_sea auto=4
// Everything stops moving except the light. When the sea stops, the roar stops dead.
>>> cue vfx sea_stops
>>> cue sound roar_stops_dead
// Keep holding. The camera is the player's to look around. Where the wall curves in toward the north, its near
// shoulder is thin enough to see through, and one of the drowned towers stands inside it, its broken windows
// catching the light. Beyond it, the far face of the wall is immense and opaque. Inside the water, huge schools
// of fish turn like weather. Sunlight through all that turquoise paints the whole town blue: faces, sails,
// bunting, the stone kings, blue. Under the first king's elbow, if the player looks for it, is her own house on
// its stilts, blue. No music: only the low creak of an enormous weight of water, and fish.
// Letting go early: the wall shudders and leans, with a deep groan, and the boats rock hard. Neela's hand comes
// back up on its own, and the wall steadies. The prompt pulses. Nothing falls, ever.
>>> cue sound water_weight_creak
>>> wait 6
// Neela looks at her hand. The open hand, blue light on it.
>>> cue anim neela_looks_at_hand
// Cut: Bhairav, still holding the rail. Short.
>>> cue camera bhairav_still_at_rail
>>> wait 2
// A few seconds later, the next prompt: Ease your hand down. (Keep holding and move the stick down slowly. In
// toggle mode, the hand lowers in slow steps on its own.) It can't fail. Lowering too fast: the water comes back
// with a slap, boats knock together, a few lanterns swamp. Nobody capsizes.
>>> do lower_hand
// The wall sinks back into the sea, slowly. The water comes back into the harbour under the boats, lifting them,
// setting them down. Not one overturns. The black ship lifts off the bottom. Revati's boat drifts back toward the
// steps on the returning water. A long soft rush.
>>> cue vfx wall_sinks
>>> cue sound water_returns_soft
>>> wait 5
// The lantern that hung in the air comes down and lands on the water, still alight.
>>> cue anim lantern_lands
// Only then does the music arrive: the sea god's song from the Gate, warm, with the five-note theme inside it.
>>> cue music sea_god_song_warm
-> s06_get_up


// ============================================================================
// 6. "Get up." The market steps, a minute later. Boats knocking gently together. The king's body on the black
//    ship's bow, soldiers in sea-blue around it.
// ============================================================================
=== s06_get_up ===
>>> scene market_steps_after_choosing
>>> control on
// In: the music. Power: on, nothing to use it on. The sea god's song carries on under the first lines and fades
// out. Voices start up again across the harbour, low.
// From here to the end of the day, the game plays the harbour_whisper pool now and then. Nobody knows who killed
// the king, and nobody on screen finds out.
// Revati's boat bumps the steps. Varun jumps the gap before it stops and crashes into her. Catch him (press);
// he crashes into her either way (the script gives no time).
>>> do catch_varun
VARUN: You did that! You put your hand and it—
// Neela holds on to him.
>>> cue anim neela_holds_varun
// Revati sits down hard on her net locker with Tara in her arms.
>>> cue anim revati_sits_hard
REVATI: When the old king went, the water came up two steps. Two. Then it went back. # how: to nobody
>>> cue music fade_out
// On the steps, Dhruv kneels. First down again. Others follow: a ripple of people going down on the steps and
// in the boats.
>>> cue anim dhruv_kneels_first
NEELA: Don't.
// They stay down. Tell them to get up (press). If the player doesn't, Neela says it on her own after a few
// seconds.
>>> do tell_them_up auto=5
NEELA: Get up. Dhruv. Get up.
// Dhruv looks up at her, for the first time. He stays down a moment longer. Then he gets up, slowly, and the
// others get up with him.
>>> cue anim dhruv_gets_up_slowly
KAVI: Did everyone see that? Did everyone— she just put out her— did everyone see— # how: from his boat, clinging to the steps
// Gopal stands up in his boat with the crab clamped in his hair.
>>> cue anim crab_in_gopals_hair
GOPAL: Partner. Partner, let go of— did she just— partner.
// The Mahanagar tender comes in to the steps. Vasundhara looks at Neela for a long moment.
>>> cue anim tender_comes_in
VASUNDHARA: Sit down, before you fall down.
// Neela sits. Vasundhara steps into the tender and goes.
>>> cue anim neela_sits
>>> cue anim vasundhara_leaves
// On his slipway, Mohan has his brush in his hand. He looks at Neela. He doesn't lift it.
>>> cue anim mohan_does_not_lift_brush
>>> wait 3
// Out: cut to dusk.
-> s07_broadcast


// ============================================================================
// 7. The broadcast. Dusk, Day 1. The Palm and the market's edge, crowded. The king's body has been carried
//    aboard the black ship, and its windows are dark. The white Mahanagar ship's whole flank lights up as a
//    screen. Neela at the edge of the crowd with Varun, a blanket round her shoulders that Revati put there.
// ============================================================================
=== s07_broadcast ===
>>> scene palm_broadcast_dusk
>>> control look
// Power: on, nothing to use it on. No prompts: the player can turn the camera and shift Neela a step or two in
// the crowd. Her connection to the sea is whole: the small waves at the Palm's edge lean toward her feet.
// No music under the broadcast: her voice, clear and warm, the crowd's silence, water.
>>> cue vfx waves_lean_to_neela
{ch01_papa == "truth":
    // Varun looks down at the flat stone of the Palm under his feet.
    VARUN: Was it here? # how: quietly
    NEELA: Not tonight.
    // He takes her hand.
    >>> cue anim varun_takes_her_hand
- else:
    // Varun turns the white-and-gold sweet paper over in his fingers, smoothing it flat.
    >>> cue anim varun_smooths_sweet_paper
}
// The white ship's flank lights. Vasundhara's face, large and warm. The crowd goes quiet. Camera: the ship's
// flank as a screen; no inserts of other worlds.
>>> cue light ship_flank_screen
VASUNDHARA: My name is Vasundhara. I'm the Chancellor of Mahanagar, and tonight I'm speaking to all five worlds, from Jaladhi.
VASUNDHARA: This afternoon a king died here. A minute later the sea he'd held in his fist for forty years stood up over a town full of people.
VASUNDHARA: It didn't fall. A diver put out her hand, and it stopped.
// Heads turn toward Neela. She keeps her eyes on the screen.
>>> cue anim heads_turn_to_neela
VASUNDHARA: I was there. She was very brave, and she was lucky. Every world with a god has a city under the water, or the sand, or the ice, where the luck ran out.
VASUNDHARA: We've tried bad kings. We've tried good ones. Raja Girish has kept the peace on Himavat for forty years. Ask him about the thirty before.
// Beside her on the screen, linked from his own world, in the same frame: an old man in a big Himavat suit,
// warm chambers glowing amber through it, frost-white lines across his face, his hood down.
>>> cue camera girish_beside_her
GIRISH: I am tired. Let it end.
VASUNDHARA: Mahanagar can let a god sleep. Not die. Sleep, without pain, for good. No more kings. No more Choosings. No more drowned cities. We begin here, tonight, before anyone can start a war over Jaladhi's new Bound. Then we'll offer sleep to every Heart still bound.
VASUNDHARA: And to every town on every world: if a new Bound is chosen among you, bring her to us, alive and unharmed. Mahanagar will pay you its reward, and you will never pay a king's share again.
// A sound goes through the crowd that isn't quite a word.
>>> cue sound crowd_not_a_word
A VOICE: Never again. Did she say never? # how: half under its breath
ANOTHER: Shh.
VASUNDHARA: To the woman on the steps this afternoon: nobody will hurt you. You have my word.
// The screen goes white. Then dark.
>>> cue light screen_white_then_dark
>>> wait 2
// Far to the north, a streak of white fire falls out of the sky into the sea, above where the Gate is. A column
// of spray stands up on the horizon. The boom reaches the Palm seconds later and rattles every boat. A rising
// scream of air, then a boom with a long low tail.
>>> cue anim spire_falls_north
>>> cue sound spire_scream
>>> wait 3
>>> cue sound spire_boom
>>> wait 2
VARUN: Sleep?
// Neela doesn't answer.
VARUN: It's not even sleepy.
// Revati takes Neela's arm.
REVATI: Home. Now. Both of you.
// Out: Revati takes them home; cut to night.
-> s08_hunt


// ============================================================================
// 8. The hunt. Night, Day 1. Neela's house on its stilts under the first king's elbow. The festival lanterns on
//    the kings' shoulders are unlit tonight. Black water.
// ============================================================================
=== s08_hunt ===
>>> scene house_hunt_night
>>> control on
// Power: on, and weak. A new Bound is weakest in the first days: when the player holds, the sea's rhythm comes
// slow and faint, and the hunters don't wait for it; when it does come, she has no idea how much she has asked
// for. The command isn't live yet, and none of this is counted. Nothing can fail; the player only has to last
// until Bhairav comes, and he arrives at the same point whatever the player does.
// No music. Water, the launches' engines, boots on her deck, the creak of the stilts when the swell hits. The
// sea's pulses are faint, low thuds, too far apart.
// Inside. Neela can't sit. She checks the ladder, checks the door, checks the ladder.
>>> cue anim neela_checks_ladder_door
VARUN: There's lamps. # how: at the window
// Two long launches come across the black water, one lamp each. Mirrored visors catch the light.
>>> cue anim launches_approach
NEELA: Under the floor.
// She lifts the hatch in the deck, the one Kiran cut for the nets. A dark box over the water.
>>> do lift_hatch
VARUN: Why?
NEELA: Now. Whatever you hear.
// He goes in. She shuts it. Varun never sees Shamsher's face: from inside the hatch he sees boots, water and
// lamplight through the boards.
>>> do shut_hatch
// On the deck. A weighted net flies out of the first launch. Dodge (press): it wraps a stilt instead of her.
// Not dodged: it wraps her ankle instead, and the next prompt is to cut it free; then the scene goes on.
>>> do dodge_net
// Hold. Neela reaches for the sea. Round the stilts the water pulses, faint and slow: one… two… The hunters are
// already throwing lines. Never held: Neela reaches by instinct when the net line goes taut, and the swell still
// comes on the third pulse.
>>> do hold_sea
// On the third, it comes, all at once and far too big: a swell that lifts the whole house on its stilts, throws
// the first launch sideways into the next house's pilings, swamps her landing and tears her ladder away. Under
// the floor, Varun yelps.
>>> cue vfx swell_lifts_house
>>> cue anim launch_into_pilings
>>> cue anim ladder_torn_away
>>> cue sound varun_yelps
// Hunters come up the net line anyway. Two on the deck. One gets an arm round her. Cut the line (hold to saw
// with the hook-knife) as she twists free; the net line parts and the second hunter goes over the side.
>>> do cut_line
>>> cue anim hunter_over_side
// A third boat, smaller, slides in out of the dark. A man steps onto her deck from it, unhurried. His visor is
// up. He's humming. Shamsher's face is lit by one lamp, side-on. His hum is close and soft, mixed under
// everything else: the only calm thing in the scene. Only he ever hums it.
>>> cue anim shamsher_steps_aboard
>>> cue sound shamsher_hum
// Neela knows the tune. The knife comes up in her hand, and the hand shakes.
>>> cue anim knife_hand_shakes
SHAMSHER: The striker's widow. # how: politely, as if it were her name
// Her eyes go to the hatch, and so does the camera, for one beat. She doesn't say his name.
>>> cue camera hatch_beat
SHAMSHER: Come down to the boat, please. Nobody needs to be hurt tonight.
NEELA: Get off my deck.
SHAMSHER: In a moment.
// Beside the hatch, a hunter levels a short, heavy weapon at her. Shamsher reaches over without looking and
// lowers its barrel with two fingers.
>>> cue anim shamsher_lowers_barrel
SHAMSHER: The net.
// The hunter lowers it. Two others come forward with a weighted net between them.
>>> cue anim hunters_bring_net
SHAMSHER: Nobody's going to hurt you. You heard her. # how: to Neela, and he means it
// Neela's eyes go to the boards under his boots, where her son is lying in the wet. The camera is on the boards.
>>> cue camera on_the_boards
NEELA: I heard her.
// Hold. The water round the stilts pulses, slow. One. Two. Not yet. She's alone with a knife. The answer comes
// late, after Shamsher has gone, whatever the player does.
>>> start hold_sea
>>> cue sound slow_pulses
>>> wait 3
// No control for Bhairav's four movements; the sea button stays live through it.
>>> control off
// Bhairav comes across the rope bridge from the next house: no cloak, blade already out. Four movements. Two
// hunters in the sea. One on the deck, not moving. One crawling for the launch.
>>> cue anim bhairav_four_movements
>>> wait 6
// He stops between Neela and the man with the raised visor.
>>> control on
SHAMSHER: Champion.
BHAIRAV: She's under the old law. The champion keeps the new Bound through the first days.
SHAMSHER: The first days.
BHAIRAV: The first days.
// Shamsher looks at Neela once more, and inclines his head to her. He steps back down into his boat. As it pulls
// away into the dark, he's humming again.
>>> cue anim shamsher_leaves_humming
// Bhairav rolls the still one off her deck into the nearest launch, and pushes it off with his foot.
>>> cue anim bhairav_rolls_hunter_off
// Then the sea's answer arrives, late: a slow, enormous swell that picks up both launches and the small boat and
// sets them down far out across the harbour, long after it would have helped. If the player isn't holding by
// now, Neela's hand goes out to it on its own, open, and the sea answers her anyway.
>>> stop hold_sea
>>> cue vfx late_swell
>>> wait 3
NEELA: It came too late. # how: looking at her hand
BHAIRAV: The first days, it does.
BHAIRAV: Where's the boy?
// Neela lifts the hatch. Varun is soaked and white and staring.
>>> do lift_hatch
VARUN: Who was singing?
NEELA: Nobody.
VARUN: Somebody was singing.
BHAIRAV: A soldier.
VARUN: Was that a fight? Did you win? Are you staying? # how: climbing out, to Bhairav
BHAIRAV: I'm staying. # how: to Neela
NEELA: I didn't ask you to.
BHAIRAV: It's not up to you.
// He goes down on one knee on her wet deck.
>>> cue anim bhairav_kneels
BHAIRAV: By the old law, I keep you through the first days. My life before yours.
NEELA: …Get up.
// He gets up.
>>> cue anim bhairav_gets_up
VARUN: Can you cook?
BHAIRAV: No.
// For the team: Varun never hears the name Shamsher in this chapter, and never sees his face. No flash of Kiran's
// death here. Shamsher means what he says tonight; his decision to burn the town belongs to Chapter 3.
-> s09_supper


// ============================================================================
// 9. Supper. Later that night, inside the house. Bhairav has rigged a rope where the ladder was. The lamp lit.
//    Bhairav at Neela's stove, his sleeves rolled up.
// ============================================================================
=== s09_supper ===
>>> scene house_supper_night
>>> control look
// Power: on, not used. No music. The stove spitting, the knife on wood, water under the stilts. Far out, the
// black ship's bell tolls once an hour for the dead king.
>>> cue sound black_ship_bell
// Smoke from the stove.
>>> cue vfx stove_smoke
VARUN: It's on fire.
BHAIRAV: It's cooking.
VARUN: It's on fire and cooking.
// Take the pot off before it burns down the house. Not taken off: Neela does it herself, swearing quietly
// (an effort, not a line; the script gives no time).
>>> do take_pot_off
// Supper is fish, and rice, black at the bottom. Eat: the player eats when they like.
>>> start eat
VARUN: You burned the rice.
BHAIRAV: Yes.
// Varun eats it, every bit, and holds out his bowl.
VARUN: It's good burned.
// Neela eats a mouthful, puts her spoon down, then picks it up again and eats another.
>>> cue anim neela_eats_another
>>> stop eat
// Afterwards, on the deck, Bhairav sits with his back to the wall and takes out a knife and a piece of
// driftwood: the half-carved fish he started yesterday on the king's deck. Varun sits as close as he dares.
>>> cue anim bhairav_carves
>>> cue sound knife_on_wood
VARUN: What are you making?
BHAIRAV: A fish.
VARUN: What kind?
BHAIRAV: A wooden one.
VARUN: Why?
BHAIRAV: Practice.
VARUN: For what?
// Bhairav doesn't answer.
>>> wait 2
VARUN: Have you killed people?
NEELA: Varun.
BHAIRAV: Yes.
VARUN: Today?
BHAIRAV: Yes.
VARUN: Were they bad? # how: after a moment
BHAIRAV: They were working.
// Neela looks at him.
>>> cue anim neela_looks_at_bhairav
VARUN: The thing you promised. With the shell. Did you finish it?
// The knife stops.
>>> cue anim knife_stops
// Send him to bed when you've had enough. Not sent: they stay on the deck a while longer (optional, missable),
// and she sends him herself once the questions run out. With timers paused, @silent shows as [Say nothing].
// The script gives no time.
BHAIRAV: Not yet. # timer: 6 # timeout: 2
* [Send him to bed]
* [@silent]
    // Optional: they stay on the deck a while longer.
    >>> cue anim knife_goes_on
    VARUN: Can you swim?
    BHAIRAV: Yes.
    VARUN: Can you hold your breath?
    BHAIRAV: Yes.
    VARUN: How long?
    BHAIRAV: Long enough.
    VARUN: That's what Dhruv says when he doesn't know.
    BHAIRAV: I know.
-
VARUN: How long does it—
NEELA: Bucket. Then bed.
-> s10_breath_lesson


// ============================================================================
// 10. The breath lesson. The same deck. Varun's bucket, his one last go before bed. The reed straw the sea gave
//     back to him at the Gate.
// ============================================================================
=== s10_breath_lesson ===
>>> scene house_deck_bucket_night
>>> control look
// In: "Bucket." Power: on, not used. Bubbles, the bucket, Varun's gasp. No music. Nothing can go wrong.
// Varun lies on his stomach with his head in the bucket and the straw poking out over the rim, just as he did
// yesterday morning. Bhairav leans over without getting up and pinches the straw shut. Varun comes up
// spluttering.
>>> cue anim bhairav_pinches_straw
VARUN: Hey!
BHAIRAV: That's cheating. # how: holding up the straw
VARUN: Papa never got caught.
// Bhairav looks at him for a moment.
>>> wait 2
BHAIRAV: I caught you.
// He hands the straw back.
>>> cue anim straw_handed_back
BHAIRAV: Keep it. Don't use it. Again. Slower. Longer. No tricks.
// He taps two fingers on his own wrist, slow: the way every Jaladhi child is taught to count a dive, only
// slower than anyone counts it. Nobody remarks on it. Varun goes under, no straw. Bhairav counts on his wrist.
>>> cue anim bhairav_taps_wrist_slow
// Tap along with his slow taps if you like.
>>> start tap_along
>>> wait 6
// Time cut. The lamp is lower. The pile of shavings by Bhairav's knee is bigger. His two fingers are still
// tapping the same slow beat.
>>> cue camera time_cut_lamp_lower
>>> wait 4
// Varun comes up gasping.
>>> stop tap_along
>>> cue anim varun_comes_up_gasping
BHAIRAV: Fifty-eight.
VARUN: That's less.
BHAIRAV: It's real.
VARUN: Again.
BHAIRAV: Tomorrow.
VARUN: Again.
// Bhairav looks at Neela in the doorway. She doesn't help him.
>>> cue anim bhairav_looks_at_neela
>>> wait 3
// Out: Varun drops Revati's bowl into the sea.
-> s11_open_hand


// ============================================================================
// 11. Open hand, closed fist. The deck, near midnight. The sea black and quiet around the stilts. Revati's covered
//     bowl from last night, empty, washed, on the deck edge.
// ============================================================================
=== s11_open_hand ===
>>> scene house_deck_midnight
>>> control look
// Power: on, and directed. The player learns the two hands on the one button. It's practice, and nothing here
// is counted. No music. The ask sounds alive: three soft pulses, then the chuckle of water, a faint bright
// shimmer, the sea's hum coming up. The command is a heavy thud in the controller and a crack like a sail
// filling, then a hard silence around the house. Both should feel good to do. Camera: close on her hand for
// each prompt, so the player sees it open or close.
// Varun picks up Revati's bowl, looks at his mother, and drops it off the deck into the sea.
>>> cue anim varun_drops_bowl
VARUN: Get it. With the sea.
NEELA: Get it yourself.
VARUN: With the sea.
// She looks at her hand.
>>> cue camera close_on_hand
// Ask. A prompt shows once, in the player's own input: "Hold [sea], and wait." Her hand goes out, open. Around
// the floating bowl, the water pulses in slow rings: one, two. Nothing else happens. The first do waits for the
// hold to reach its second ring; the lines play over the hold; the second waits for the third ring.
>>> do hold_sea target=bowl pulses=2
VARUN: It's not working.
NEELA: Wait.
>>> do hold_sea target=bowl
// On the third ring the water gathers. A bright little curl lifts the bowl and slides it up onto the deck, and
// keeps coming, and slaps Varun in the face with a palmful of seawater. The water round the stilts glitters.
>>> cue vfx curl_lifts_bowl
>>> cue anim seawater_slaps_varun
// Varun shrieks with laughter. He drops a spoon in.
>>> cue anim varun_drops_spoon
VARUN: Do it fast this time.
// Command. A second prompt shows once, in the player's own input: "Tap [sea], then press it again before the
// sea answers." (In toggle mode: "Press [command].") From here the command is live. It's an offer, not an
// order: nothing ever forces it, timers or not, and its prompt isn't repeated.
// A small roam. Not commanding: after about eight seconds the game plays spoon_curl (wordless: her fingers begin
// to curl, Bhairav's knife pauses in the corner of the deck, and she stops), and [Get it by hand] shows.
>>> control on
>>> roam spoon nudge=8 bark=spoon_curl
-> spoon

= spoon
+ [@trigger:spoon_command]
    // If she commands. Her fingers close. The spoon snaps out of the sea into her fist so fast it stings her
    // palm. The controller gives a heavy rumble. All round the house the water goes flat, glassy and silent,
    // every small wave stopped where it was. It's the fastest thing she has ever done. Camera: a wide shot of
    // the water around the house going flat.
    >>> cue anim fist_closes_on_spoon
    >>> cue vfx water_goes_flat
    // Varun stops laughing.
    >>> cue anim varun_stops_laughing
    // In the corner of the deck, Bhairav has stopped carving. He watches her closed hand, and goes on watching it
    // until she opens it. Kept closed: Neela opens it herself after a few seconds.
    >>> cue camera bhairav_watches_hand
    >>> do open_hand auto=5
    // Then he goes back to the fish.
    >>> cue anim bhairav_back_to_fish
    -> practice
+ [@trigger:spoon_hand]
    // If she doesn't. She takes [Get it by hand]: she leans over the edge and fishes the spoon out. His knife
    // goes on.
    >>> cue anim fishes_spoon_out
    >>> cue anim knife_goes_on
    VARUN: That's not the sea.
    NEELA: It's a spoon.
    -> practice

= practice
// Optional: practise. Missable, and not counted, with either hand. The exit is heading back to the door.
>>> roam deck_practice
-> practise

= practise
* [@trigger:lantern]
    // A lantern from the festival, floating under the next house. Bring it in.
    >>> cue anim lantern_brought_in
    -> practise
* [@trigger:skiff]
    // Gopal's skiff, the one she rents, torn off her landing by the swell and drifting under the next house.
    // Bring it back.
    >>> cue anim skiff_brought_back
    -> practise
* [@trigger:stilts]
    // The stilts. Send a little wave round them. Asked, it chuckles round and comes back. Commanded, it goes round
    // once, fast, perfect and silent.
    >>> cue vfx wave_round_stilts
    -> practise
+ [@trigger:back_to_door]
    -> bedtime

= bedtime
>>> control look
// Varun yawns, enormously, and pretends he didn't.
>>> cue anim varun_yawns
// Bhairav stands. He looks at the door, and at the deck.
>>> cue anim bhairav_looks_door_and_deck
// CHOICE · ch02_bhairav_sleeps. No timer. Nothing on screen says the game will remember.
* [Make room inside]
    ~ ch02_bhairav_sleeps = "inside"
    // Neela drags the spare sleeping mat in and puts it across the room from Varun's hammock. Bhairav lies down
    // with his blade beside him. Lamp out.
    >>> cue anim mat_across_the_room
    >>> cue light lamp_out
    VARUN: Are you asleep? # how: in the dark
    BHAIRAV: Yes.
    // A long pause.
    >>> wait 3
    VARUN: Are you still asleep?
    BHAIRAV: Yes.
    VARUN: Do champions snore?
    BHAIRAV: Go to sleep.
    // In her own corner, Neela pulls her blanket over her head.
    >>> cue anim blanket_over_head
* [Give him a blanket for the deck]
    ~ ch02_bhairav_sleeps = "deck"
    // She hands him a blanket at the door.
    >>> cue anim hands_blanket
    BHAIRAV: Thank you.
    // He sits down outside with his back against the door frame and the blade across his knees, facing the
    // water. Neela looks at the shape of him against the stars, and shuts the door.
    >>> cue anim bhairav_sits_at_door
    >>> cue light lamp_out
    VARUN: Is he outside? # how: in the dark
    NEELA: Yes.
    VARUN: Good.
-
// For the team: Bhairav's look is a seed. After the wave in Chapter 3, he watches her hands. Here it happens
// once (the long look if she commands, the pause if she doesn't), and he never says why.
>>> wait 3
// Out: lights out; cut to dawn.
-> s12_can_we


// ============================================================================
// 12. "Can we?" Dawn, Day 2. Neela's house. The sea is lapping at the stilts as if it's been waiting. The black
//     ship is still dark. A neighbour is up to his waist in the water, wading after his landing, which last
//     night's swell carried two houses down.
// ============================================================================
=== s12_can_we ===
>>> scene house_dawn_day2
>>> control look
// In: from black. Power: on. The bond has grown in the night: the sea comes when she reaches, faster than it did.
// Morning harbour. Under it, very low, the first bars of Jaladhi's theme, waiting. Nothing can go wrong.
>>> cue music jaladhi_theme_waiting
VARUN: Can we? # how: at her ear
// Wake up.
>>> do wake_up
NEELA: Can we what.
VARUN: You know what.
// She looks at the water. It laps at the stilts.
>>> cue anim water_laps_stilts
A NEIGHBOUR: My landing's two houses down! # how: wading past, to anyone
A VOICE: No horn this morning! # how: across the harbour
ANOTHER: Nobody left to blow it!
// Say yes.
>>> do say_yes
NEELA: Dive skin.
VARUN: You said nowhere deep. # how: already in it
NEELA: I said nowhere deep without me.
{ch02_bhairav_sleeps == "inside":
    // Bhairav sits up on his mat.
    >>> cue anim bhairav_sits_up_on_mat
- else:
    // Bhairav is already standing at the rail outside.
    >>> cue anim bhairav_at_rail_outside
}
BHAIRAV: I'll follow.
// He has the dead king's fast launch tied at her landing: the champion's, now.
>>> cue camera kings_launch_at_landing
// Varun climbs onto her back and locks his arms round her neck. The sea comes up the landing like a step.
>>> cue anim varun_climbs_on_back
>>> cue vfx sea_steps_up_landing
-> s13_joy_ride


// ============================================================================
// 13. The joy ride. Morning, Day 2, bright. The harbour and everything Neela can reach from it: the market's
//     water steps and the drowned street between the middle king's hands, the Palm's thumb, the three stone
//     kings, the third king's raised hand with its fingers spread to the sky, the old tower at the stone hand,
//     and the open water out to the drowned towers. No share today, no horn, nobody in charge.
// ============================================================================
=== s13_joy_ride ===
>>> scene harbour_joyride_morning
>>> control on
// In: from the landing. Power: full. Neela rides the sea with Varun on her back. The sea button works as it
// does everywhere from now on: an ask pulses ahead of her, once, twice, and on the third the sea surges,
// bright, with the sea god's song in it; a command is instant and twice as big, a heavy rumble, the water
// glassy and silent, drums and wind instead of the song. One finished ask or command is one surge. Steer with
// the stick; diving has its own input. Anywhere, with either hand: leap (let go on a crest; commanded, twice as
// high; letting go to leap clears any half-made command), ramp or arch, and lift (any boat, people and all).
// Counted: the race (stretch 1) and the open harbour (stretch 2). Nothing before the race and nothing after the
// first finger launch is scored.
// The two hands on the ride, the game's own: the first time she commands, Varun whoops. After that, each time she
// commands, he holds on a little tighter, goes a little quieter on her back, and says nothing about it.
// Jaladhi's theme with full orchestra, bright, from the first surge to the fall from the fingers. Asked, the sea
// god's song threads through it and Varun's hum is loud and happy; commanded, drums and wind take over. Both
// should feel wonderful: the difference is in the water, not in a punishment. Camera: behind and above her, low
// over the water, wide enough to show speed; wider on a commanded surge.
// Under water, Varun counts on her shoulder with two fingers, the way Bhairav showed him: slow taps. If they slow
// and falter, take him up; if not, the sea brings them up on its own. No taps while he's in a boat.
>>> start varun_breath
// Off the landing. The first surge carries them off the landing and across the harbour faster than any boat has
// ever moved, skimming. Varun screams into her ear. Neela sings.
>>> do surge
>>> cue music jaladhi_theme_full
NEELA: Haul away, haul away— # how: singing
VARUN: Don't sing.
NEELA: This one starts.
// Boats turn to watch. Kids stand up in them. On the way to the market, the prompts for the leap, the ramp and the
// lift show once each, on things that are already there: a wave to jump, a gap between two hulls, a fishing boat
// whose owner waves her over. On the first surge, a reminder shows both hands once and fades. Nothing waits for
// either, and nothing asks for a command. Ride, leap and practise as long as they like: none of it is scored.
// Wandering: Kavi calls (joyride_nudge_race).
>>> roam harbour nudge=20 bark=joyride_nudge_race
-> landing

= landing
+ [@trigger:market_steps]
    -> race

= race
// The race. Kavi is waiting at the market's water steps in the surprised boat, its lantern still on the bow.
KAVI: Neela! Race you! The steps to the thumb! No god!
NEELA: No god?
KAVI: No— fine. Some god. A bit of god. Bhairav judges! Go!
// Counted stretch 1 of 4, the race: from Kavi's "Go!" to surfacing at the Palm's thumb.
>>> stretch begin race
// Bhairav, in the launch, says nothing, which Kavi takes as a yes.
>>> cue anim bhairav_says_nothing
// Kavi rows; they dive.
>>> do dive
// Under the middle king's wrist and down the old drowned street the racers swam yesterday, and then lower than any
// racer goes: through a broken roadway into the avenue beneath it, which nobody has ever had the breath to reach.
// Broken shopfronts, a bus on its side furred with weed, lamp posts leaning, all of it lit green through the
// cracks above.
>>> reach avenue_below
// Halfway, a school of silver fish comes round a corner, thousands of them, and the sea carries Neela and Varun
// straight through it. The school parts around Varun's reaching hand and closes behind them. (Ask or command for
// speed. Commanded, the weed flattens as they pass and the school scatters instead of parting. The sea beats any
// rower either way.)
>>> reach silver_school
>>> cue anim school_parts_round_varun
>>> reach palm_thumb
>>> stretch end race
{
- sea_asks > sea_commands:
    ~ trust_jaladhi += 1
- sea_commands > sea_asks:
    ~ fear_jaladhi += 1
}
~ sea_asks = 0
~ sea_commands = 0
// Counted stretch 2 of 4, the open harbour: from surfacing at the thumb to the first finger launch.
>>> stretch begin harbour
// They come up at the Palm's thumb. Kavi arrives, rowing like a madman.
>>> cue anim kavi_arrives_rowing
KAVI: That doesn't count! You went under—
NEELA: Row faster.
BHAIRAV: The fish won.
VARUN: We won.
BHAIRAV: The fish.
// Kavi's splash. At the thumb after the race, a prompt: [Splash him]. Optional, with no auto: riding off ignores it.
>>> roam palm_thumb
-> thumb

= thumb
* [@trigger:splash_kavi]
    // One slow, perfect curl of water lands on Kavi's head. Only Kavi's. The boat stays dry, and looks more
    // surprised than ever.
    >>> cue vfx curl_on_kavis_head
    KAVI: Right. That's fine. I'm telling everyone. I'm telling everyone you did that. # how: dripping
    >>> cue anim kavi_rows_off
    -> open_harbour
+ [@trigger:ride_off]
    // Ignored: nothing happens, and Kavi rows off to tell everyone about the race instead.
    >>> cue anim kavi_rows_off
    -> open_harbour

= open_harbour
// The harbour opens. Varun points at three things at once. From here the player goes where they like: Tara, the
// old fisherman and the divers are out on the water, in any order, with everything optional around them. After
// any two of the three, Varun points at the third king's raised hand, and the kings open.
>>> cue anim varun_points_three_ways
-> harbour

= harbour
// The roam line comes again after each trigger, so the nudge follows whoever is still waiting: Tara, then the
// divers, then (after any two) Varun pointing at the fingers. After the first finger launch, no nudge.
// Tara, the fisherman and the divers use "+" with a done test: each plays once, and the area always has a way on.
{
- first_launch:
    >>> roam harbour
- three_done >= 2:
    >>> roam harbour nudge=20 bark=joyride_nudge_fingers
- not tara_turn:
    >>> roam harbour nudge=20 bark=joyride_nudge_tara
- else:
    >>> roam harbour nudge=20 bark=joyride_nudge_divers
}
+ {not tara_turn} [@trigger:tara]
    -> tara_turn
+ {not old_fisherman} [@trigger:fisherman]
    -> old_fisherman
+ {not divers} [@trigger:divers]
    -> divers
+ {three_done >= 2 && not first_launch} [@trigger:kings]
    -> kings
* [@trigger:gopal_cup]
    // Gopal's cup. Pass close by Gopal's boat. Without being asked, the sea sets a small, battered tin cup on his
    // deck, with GOPAL scratched on the side.
    >>> cue anim cup_on_gopals_deck
    GOPAL: I dropped that off the Palm when I was twelve years old.
    // He says the whole sentence. Then:
    GOPAL: Partner. Partner, look what— look at—
    -> harbour
* [@trigger:tower_atrium]
    // The old tower. Dive the tower she worked two days ago, down past the office floor she reached on one breath,
    // into floors nobody has seen in two hundred years: a drowned atrium, light falling through a broken skylight,
    // fish hanging in it like dust. No lines. It's where players measure the new power against Chapter 1's dive,
    // so keep it for the first playtest. Fires when she reaches the atrium.
    >>> cue camera atrium_fish_like_dust
    -> harbour
* [@trigger:kids_boats]
    // The kids' boats. Lift a boatful of chasing kids on a mound of water and set it down, or tow it.
    >>> cue anim kids_boat_lifted
    VARUN: Faster!
    -> harbour
+ {first_launch} [@trigger:fingers]
    // The fingers stay open, as often as the player likes. Repeats score nothing.
    >>> cue anim finger_launch_again
    -> harbour
+ {first_launch && not dhruv_hail} [@trigger:dhruv_hail]
    -> dhruv_hail
+ {dhruv_hail} [@trigger:north]
    // The player heads north to Dhruv, when they choose.
    >>> stop varun_breath
    -> s14_crate

= tara_turn
// Tara's turn. A boatful of kids comes rowing hard after them, Tara at the bow.
TARA: Me! Me next! Me!
VARUN: She's my Maa.
NEELA: One go. Get in the boat.
// Varun sulks into the kids' boat. Tara climbs on.
>>> stop varun_breath
>>> cue anim varun_sulks_into_kids_boat
NEELA: Neck. Not hair.
// For one long loop round the harbour Tara shrieks the whole way without taking a breath, and comes back
// hiccuping. The loop ends at the kids' boat, every time: Tara climbs off and Varun climbs back on.
>>> do tara_loop
>>> cue anim varun_climbs_back_on
>>> start varun_breath
~ three_done += 1
-> harbour

= old_fisherman
// The old fisherman. The old man from the tide board is rowing out against the current, slowly, and getting
// nowhere. Lift him, or send a current under him, and it carries him back to the steps.
>>> do carry_fisherman
OLD MAN: I could have rowed.
NEELA: I know.
OLD MAN: Same time tomorrow?
NEELA: Same time.
~ three_done += 1
-> harbour

= divers
// The divers. Three divers in the water off the market steps, the ones who argue about the north reef.
FIRST DIVER: Neela! Take us!
NEELA: Hold on to each other. Not me.
// She makes a current, and they catch it: a line of divers carried behind her round the harbour, whooping, one of
// them losing his fins. Commanded, the line goes twice as fast, and the whoops turn to screams, the good kind.
>>> do tow_divers
~ three_done += 1
-> harbour

= kings
// The kings. After any two, Varun points.
VARUN: Up there. Go up there.
NEELA: Hold on.
// She takes the run-up round all three kings, a wave that builds under them with every king. Each king is one
// surge: asked, the wave builds bright and singing; commanded, glassy and silent and twice as high. Kids' boats
// chase them and fall behind.
>>> reach first_king_elbow
// Past the first king's elbow and her own house on its stilts.
>>> reach middle_king_hand
// Under the middle king's cupped hand, where the whole market leans out over the rail to watch.
>>> cue anim market_leans_out
{not tara_turn:
    // Tara hasn't had her turn: her boat is at the front of the chase.
    TARA: Me next! # how: shouting, from the front of the chase
}
>>> reach third_king
-> first_launch

= first_launch
// The fingers. Hold. The sea climbs the third king's arm and up through its fingers in a fountain.
>>> do hold_sea target=third_king_fingers
// Let go on the crest, and it throws them into the air above the town. A mistimed leap lands in a splash, and
// they go again.
>>> do leap
// The first finger launch ends the scored part of the ride.
>>> stretch end harbour
{
- sea_asks > sea_commands:
    ~ trust_jaladhi += 1
- sea_commands > sea_asks:
    ~ fear_jaladhi += 1
}
~ sea_asks = 0
~ sea_commands = 0
// For a moment they hang there. The whole town is below them: the three kings, the harbour full of boats, the
// market in its stone hand, the black ship and the white one at the Palm, the drowned towers to the north, and
// beyond them the dark blue of the deep water. The camera rises with them and holds the whole town in one frame:
// the only high shot of the chapter that looks down at all of it. Varun is screaming. Neela is laughing: a proper
// laugh, helpless.
>>> cue camera whole_town_from_above
>>> cue sound neela_laughs
>>> wait 5
// They fall into the sea in a plume, and come up, and she's still laughing.
>>> cue anim plume_and_surface
VARUN: Again!
NEELA: Again.
// Whatever's left, including the third of the three, stays on the water for as long as the player wants it.
-> harbour

= dhruv_hail
// Dhruv's hail. After the first finger launch, the next time Neela is at the surface with nothing under way (not
// mid-dive, not mid-loop, not towing), the game fires this. Under water, it waits for the surface. It never
// interrupts: the player finishes what they're doing, plays on as long as they like, and heads north when they
// choose. A marker shows where.
DHRUV: Neela! When you've a minute! # how: distant, carried over the water
>>> cue vfx north_marker
-> harbour


// ============================================================================
// 14. The crate. Late morning. North of town, past the drowned towers, over the near end of the old palace: domes
//     on the slope below the towers, running on north toward the abyss and the Gate. Dhruv's winch boat is moored
//     over the nearest dome.
// ============================================================================
=== s14_crate ===
>>> scene palace_domes_late_morning
>>> control on
// In: Neela rides north to Dhruv's boat. Power: on, and here it's declined. The request is a prompt of its own,
// not the hold: an open hand. A command at the door does nothing visible: she's already riding the sea. None of
// this is counted, for or against. Jaladhi's theme carries on, softer.
// For the team: the sea's first refusal, the small no the whole game leans on in Chapter 12. Never stillness:
// still, silent water is the fist's look, and the Silence's. This no looks like play. Nobody explains it, nobody's
// angry, nothing bad follows.
>>> cue music jaladhi_theme_soft
DHRUV: Neela. The old palace. There's a crate of copper in the east hall nobody's reached since before the strike. If it's not too much trouble.
NEELA: Let's see.
// She leaves Varun on Dhruv's deck.
>>> cue anim varun_onto_dhruvs_deck
VARUN: You said with you.
NEELA: Not in there. Stay.
// She rides down. The palace domes come up out of the blue, one broken open like an egg. Below it, the east hall's
// doorway, dark.
>>> reach east_hall_door
// Prompt: [Ask it to fetch the crate]. Her hand opens toward the door.
>>> do ask_sea target=palace_crate
// The sea carries her to the doorway and swirls there, round and round her, like a dog that won't go into the
// dark. It nudges her back from the threshold, gently, the whole length of her body. A ring of bubbles comes up
// past her ear and wobbles off toward the light. A playful gurgle and the pop of the bubble ring: no sting, no
// change in the music.
>>> cue vfx sea_swirls_at_door
>>> cue sound bubble_ring_pop
// Ask again if you like. Diving goes in on her own.
>>> roam palace_door
-> door

= door
* [@trigger:ask_again]
    // It circles the broken dome, bright and playful, and doesn't go in.
    >>> cue vfx sea_circles_dome
    -> door
+ [@trigger:dive]
    -> hall

= hall
// Neela shrugs. Dive: she lets go of the sea and goes in on her own, on one breath, the way she has every day of
// her working life. From here the game runs her count from her count recordings, as in Chapter 1.
>>> cue anim neela_shrugs
NEELA: One. # how: under her breath # inner # count: 1
// The east hall, dark and enormous. Her lamp on pillars. Inside the hall, only her count and the scrape of the
// crate. Out of breath in the hall: as in Chapter 1, she breaks off and kicks for the door, the sea catches her
// at the threshold and takes her up, and she plays bark fail_palace_breath. She goes back in from the door; the
// crate stays where she left it.
>>> cue light lamp_on_pillars
>>> reach crate_under_arch
// A crate under a fallen arch, banded with old copper. She drags it out from under the arch and back toward the
// light: slow, heavy, her count climbing.
>>> do drag_crate
// As she turns at the door, her lamp swings back over the place where it stood: a clean, empty patch in the silt
// under the arch, and a long scrape across the mosaic floor, all the way to her feet. It takes a beat to see what
// it is.
>>> cue camera lamp_finds_scrape
>>> wait 3
// At the threshold the sea takes the crate out of her hands, and her with it, and lifts them both up to Dhruv's
// winch hook. They surface beside the winch boat. The winch clanks, and the crate comes up streaming, green with
// old copper.
>>> cue anim sea_lifts_crate_and_neela
>>> cue anim crate_comes_up
>>> wait 3
DHRUV: Why wouldn't it go in?
NEELA: Didn't want to.
// Dhruv considers that.
>>> wait 2
DHRUV: Fair enough.
VARUN: What's in there?
NEELA: Copper.
VARUN: What else?
NEELA: Dark.
// Varun tries it on Dhruv at once.
VARUN: What's in the crate?
DHRUV: Copper.
VARUN: What else?
DHRUV: Dark. # how: after a moment
// Varun laughs so hard he has to hold on to the winch. The scene ends on the theme, the winch and his laugh.
>>> cue anim varun_holds_winch_laughing
>>> wait 3
// Out: cut. Nothing in the next scene starts from the refusal: the spire comes in on a cut.
-> s15_spire


// ============================================================================
// 15. The spire. Around noon, Day 2. It opens at Dhruv's winch boat over the palace, then moves far to the north,
//     out over the abyss, above the Gate.
// ============================================================================
=== s15_spire ===
>>> scene winch_boat_spire_noon
>>> control on
// The spire: a white-and-gold needle standing out of the sea, its top a hundred metres up, most of its length
// below the surface. Three anchor lines hold it. Each runs from the spire's flank out across the water to a red
// Mahanagar service buoy, and from the buoy down to a clamp bolted into the ruins on the abyss's rim, where a diver
// can reach. Each buoy carries a big release shackle, easy to see. The buoys sit well outside the widest the dead
// water can ever spread. Hired Jaladhi divers set the clamps at dawn, from a floating platform on its own mooring
// at a tower stump on the rim. The ferry woman's raft is tied to the platform, waiting to take them home. Two
// Mahanagar tenders stand off, with net launchers on their bows.
// Power: full outside the dead water, nothing inside it. Counted, double: from the first volley to the light
// going out. Nothing fails.
// For the team: the spire never reaches its lock here. The charge stops short the moment the first anchor goes.
// Cut: a few minutes later, Dhruv's winch boat. Varun is sitting on the crate, eating Dhruv's lunch. A skiff comes
// up fast from the north, Jaya's brother at the oars, rowing as hard as he can.
>>> cue anim brother_rows_in
JAYA'S BROTHER: Neela! The spire! It's lit! The water's going grey round it, and Jaya's still on the platform—
// Then the sound reaches them: a long, deep note that comes up through the hull. Far to the north, out over the
// abyss, a bar of light is climbing slowly up the spire. Deep, steady, mechanical, rising as the light climbs.
>>> cue sound spire_note
>>> cue light spire_bar_climbs
NEELA: Take him to Revati.
DHRUV: I will.
VARUN: I want to—
NEELA: No.
VARUN: You said with you.
NEELA: Not this.
// Dhruv's boat turns for town, with Varun sulking at the stern. Bhairav brings the launch round, and Jaya's
// brother climbs into it.
>>> cue anim dhruv_turns_for_town
BHAIRAV: I'm coming.
// North. Neela comes in across the open water on the sea, Bhairav's launch behind her.
>>> reach spire_grey_edge
// Open on a wide shot that shows all three buoy lines tightening as the spire draws itself down, so the player
// knows where the anchors are before the nets fly.
>>> cue camera wide_buoy_lines
// Around the spire's base, the sea is going grey. Not dark: grey, flat, colourless, like something dead. No wave
// crosses it. The edge creeps slowly outward. The platform rides at the grey edge on its mooring, and the hired
// divers are hauling their gear out of the water onto it. Jaya is waving both arms. The grey makes no sound.
>>> cue vfx grey_water_spreads
JAYA: We bolted her down at dawn. She wouldn't start till we had. Double pay. # how: from the platform
// Counted stretch 3 of 4, the spire (double): from the first net volley to the spire's light going out.
>>> stretch begin spire
// The nets. Both tenders swing their launchers round at Neela. A volley of weighted capture nets comes arcing over
// the water at her. The launchers are dull thumps.
>>> cue anim tenders_swing_launchers
// Commanded, a wall of water slams up at once and swats them into the sea. Asked, the wall rises on the third
// pulse: in time if she started asking when the launchers swung round, late if she waited. A late wall catches
// most of them, and one net wraps her arm; she cuts it with the hook-knife while the launchers reload, and the
// next volley comes. After the second volley they pull back into the grey whatever happens.
>>> do beat_nets
// The tenders pull back inside the grey, where she can't touch them, and their crews turn their mirrored visors
// to watch.
>>> cue anim tenders_pull_back
// Send the sea at the spire: the player's first instinct, and the game lets them. A wave rises and rolls at the
// spire. At the edge of the grey it turns grey itself, and falls flat, and lies there dead. In the controller, the
// hold simply stops: no rumble, nothing. Neela flinches, as if she'd put her hand in cold water. Wide again when
// the wave dies at the edge, so the rule is unmistakable. Sending the sea into the grey gives at most one
// sample, whichever hand, however many tries.
>>> do send_sea_at_spire
>>> cue camera wide_wave_dies
>>> cue anim neela_flinches
// Try again if you like: the same. After the second try the game plays spire_sea_again (Jaya shouts again, and
// the camera drifts to the nearest buoy).
JAYA: It's dead in there! Like oil! We've been watching it come!
// Neela looks along the spire's flanks. Three lines, taut, each running out past the grey edge to a red buoy, and
// down from the buoy into the ruins.
>>> cue camera along_the_lines
NEELA: Lines.
// The light climbs. With every throb of the spire's note, the rumble of her hold stutters, in time with it. Round
// her legs, the water presses in close against her, like a child hiding behind her. Close on her legs, no music
// cue, no line.
>>> cue vfx water_presses_her_legs
// Free the anchors, in any order: three times. For each one, she rides to its buoy. If the clamp is still outside
// the grey, she rides the sea down along the line to it and holds: the sea wraps the clamp and wrenches it out of
// the stone (asked, three pulses while the grey creeps on; commanded, at once). If the grey has already swallowed
// the clamp, she trips the buoy's release (press), and the lower section drops away into the dead water; the
// spire's side of the line stays on the buoy, in her reach. Either way, the sea catches the freed line before it
// can whip back, and holds it. The grey can swallow all three clamps, but never a buoy. Stone cracking and a line
// singing; for a buoy, a heavy clank and the lower line hissing away.
>>> do free_anchor
// When the first anchor goes, the spire lurches, the light climbing it stutters, and the grey stops spreading. It
// doesn't shrink. It lies where it is, dead.
>>> cue anim spire_lurches
>>> cue vfx grey_stops_spreading
>>> do free_anchor
>>> do free_anchor
// The drag. With all three anchors free, the spire leans. Neela takes the three lines with the sea, all of them at
// once, from outside the grey. Hold. The biggest thing she has ever held. Letting go: the spire stops and settles
// back a little toward the Gate, and the lines stay on the surface, held by the sea; take them again. The theme at
// its heaviest, low brass and drums, the spire's note falling and stuttering under it until it cuts out. For the
// drag, pull right out: Neela a speck on the water, the spire tilting against the sky.
>>> cue music theme_heaviest
>>> cue camera pull_right_out
// The spire tilts, slowly, and slides away across the abyss, half-sunk, its top dipping toward the water. The
// Mahanagar tenders turn and run for their ship. The light on the spire's flank stutters, climbs, stutters, and
// goes out from the top down.
>>> do drag_spire
>>> cue light spire_light_goes_out
>>> stretch end spire
{
- sea_asks > sea_commands:
    ~ trust_jaladhi += 2
- sea_commands > sea_asks:
    ~ fear_jaladhi += 2
}
~ sea_asks = 0
~ sea_commands = 0
// Cut: Bhairav in the launch, watching the light go out. His hand goes to the half-conch at his chest, and stays
// there. One held shot, no push-in.
>>> cue camera bhairav_hand_on_conch
>>> wait 3
// Far out over the deep water, she lets the lines go.
>>> do let_lines_go
// The dead needle leans, and slides under, top last, down into the abyss. A long hiss and a deep, falling groan.
>>> cue anim spire_sinks
>>> wait 4
// Behind her, the grey water lies flat and dead for one breath more. Then it lets go. All that dead water comes
// back to life at once. The sea rushes in from every side to fill it, and where the grey was, a whirl opens up.
// The inrush is a roar.
>>> wait 2
>>> cue vfx dead_water_inrush
>>> cue sound inrush_roar
-> s16_both_of_them


// ============================================================================
// 16. Both of them. The same water, seconds later. Two things at once. The platform: the inrush has folded the
//     anchor platform over against the tower stump it's moored to, and Jaya and two other divers are trapped
//     beneath its frame in a pocket of air that shrinks as the wreck settles. The raft: the ferry woman's old raft,
//     torn loose, is spinning in the whirl toward the middle, its cracked hull already going under, the ferry woman
//     and two divers clinging to it; the third diver is already off it, holding on by one hand.
// ============================================================================
=== s16_both_of_them ===
>>> scene abyss_rim_rescue
>>> control off
// In: no cut from the spire. Power: full. Counted, double: from the route being set to the last person in the
// launch. Nobody can die here. Holding too briefly: the frame or the raft slips back and they try again. Nothing
// worsens until the first group is safe.
// The roar of the inrush. Under the platform, muffled: the divers' breathing and the frame groaning. In the whirl:
// the raft's timbers creaking and the slap of water over its deck.
// A wide shot, before the player has control, holding both dangers at once, the raft with the same weight as the
// platform. Bhairav brings the launch round between the two. Jaya's brother sees the platform fold, and goes over
// the side of the launch after his sister before anyone can stop him. Under the clear water, the player sees him
// reach the frame and get his shoulder under it. On the other side of the shot, at the same moment, the raft goes
// round, lower, and the loose diver's hand slips along the rope and holds.
>>> cue camera wide_both_dangers
>>> cue anim brother_goes_over_the_side
>>> wait 4
>>> cue anim brother_shoulder_under_frame
>>> cue anim diver_hand_slips_holds
>>> wait 3
BHAIRAV: Which?
// Control comes back with Neela still, between the two, facing neither, and with none of the last surge's speed.
>>> control on
// CHOICE · ch02_rescue_first. Made by doing: the first rescue action she starts at one of them (holding the sea at
// the frame, or at the raft) fires its trigger. Drifting near one doesn't, and neither does momentum. No timer: the
// danger waits. Hanging back: the game plays rescue_nudge (Jaya's shouts, the raft creaking). The route is saved
// the moment it's set, so a slipped hold and a retry never change it.
>>> roam spire_rescue nudge=10 bark=rescue_nudge
-> which

= which
+ [@trigger:platform]
    ~ ch02_rescue_first = "platform"
    // Counted stretch 4 of 4, the rescue (double): from the route being set to the last person in the launch.
    >>> stretch begin rescue
    -> platform_first
+ [@trigger:raft]
    ~ ch02_rescue_first = "raft"
    // Counted stretch 4 of 4, the rescue (double): from the route being set to the last person in the launch.
    >>> stretch begin rescue
    -> raft_first

= platform_first
// The platform. She dives under the folded frame. Four faces in a pocket of air: Jaya, two divers, and Jaya's
// brother, shoulder under the frame, holding it off his sister. The frame is settling.
>>> cue camera four_faces_in_air_pocket
// Hold: the sea gets under the frame and lifts it. Asked, it lifts on the third pulse, and the frame sinks a little
// further while the sea gathers. Commanded, it heaves at once.
>>> do hold_sea target=platform_frame
// The divers swim out. She pulls Jaya's brother clear last.
>>> cue anim divers_swim_out
>>> do pull_brother_clear
// Then the other one. It's still there, and she saves them too. By the time she reaches the whirl, the raft has
// broken up. She catches the ferry woman and the three divers in the sea and lifts them up to the launch. The raft
// goes down in pieces, into the deep water, with the divers' gear. The loss follows the order alone: the same
// however fast or slow she was, asking or commanding.
>>> reach whirl
>>> cue anim raft_breaks_up
>>> do hold_sea target=raft_survivors
>>> cue anim raft_goes_down_in_pieces
-> last_aboard

= raft_first
// The raft. She rides into the whirl. Hold: a current against the spin. Asked, it takes the three pulses, and the
// raft goes round nearer the middle and lower in the water while it does. Commanded, it holds at once.
>>> do hold_sea target=raft
// She catches the diver hanging on by one hand. The raft comes out of the whirl half under, the ferry woman still
// clinging, and Bhairav takes its line.
>>> do catch_diver
>>> cue anim bhairav_takes_raft_line
// Then the other one. It's still there, and she saves them too. By the time she lifts the frame, it has settled on
// Jaya's brother. Jaya and the two divers swim out. He held it off her the whole time, and his arm is broken. The
// loss follows the order alone: the same however fast or slow she was, asking or commanding.
>>> reach platform_frame
>>> do hold_sea target=platform_frame
>>> cue anim jaya_and_divers_swim_out
>>> cue anim brother_arm_broken
-> last_aboard

= last_aboard
// The last person is in the launch. The theme comes back, quieter than before, and carries them home.
>>> stretch end rescue
{
- sea_asks > sea_commands:
    ~ trust_jaladhi += 2
- sea_commands > sea_asks:
    ~ fear_jaladhi += 2
}
~ sea_asks = 0
~ sea_commands = 0
>>> cue music jaladhi_theme_quiet
{ch02_rescue_first == "platform":
    FERRY WOMAN: That was my raft. # how: watching it go
    // Nobody has anything to say to that.
    >>> wait 3
- else:
    JAYA: Arm'll mend. # how: holding her brother on the launch's deck
    // She looks at the arm.
    >>> wait 2
    JAYA: Takes a month. We eat every day.
}
// Either way, eight people are coughing and shaking in Bhairav's launch, and alive, and one family has lost the way
// it was going to earn tomorrow's food. Out over the deep water, where the spire went down, there's nothing but
// ordinary sea.
>>> cue camera ordinary_sea
NEELA: Home.
// She takes the launch on a current, and carries them all back toward the town.
>>> do carry_launch_home
// For the team: Jaya's brother going in after his sister quietly echoes Vasundhara's own story. Nobody on screen
// remarks on it, ever.
-> s17_for_one_day


// ============================================================================
// 17. For one day. Night, Day 2. The market's water steps, Revati's boat, the harbour around them. The festival
//     lanterns are lit on the kings' shoulders after all. Boats rafted together, cooking fires on their decks. The
//     band is playing again, up the finger. Mohan's slipway lamp is lit.
// ============================================================================
=== s17_for_one_day ===
>>> scene market_steps_celebration_night
>>> control on
// In: from the water. Power: on, nothing she needs to do with it. Nothing can go wrong.
// The festival band, playing the tune all the way through, the trumpet hitting it. Voices, laughter, cooking
// fires, water. Nothing ominous: no Mahanagar sound, no spire note, no hum from any ship, and nothing of the
// blockade gathering for tomorrow, not an engine on the horizon.
>>> cue music festival_tune_full
// Walk through the celebration. As she comes up the steps, people turn. Nobody kneels: she told them not to.
// Somebody starts clapping. It spreads across the boats.
>>> reach steps_top
>>> cue sound clapping_spreads
GOPAL: For free. For— well, for— partner, no— for free. # how: pushing a cone of sprats at her
// Neela takes the cone at arm's length, with one eye on the crab.
>>> cue anim cone_at_arms_length
// On the steps, kids are playing the Held Sea. The lantern girl stands with one hand out flat, very serious, and
// the others are the wave, rushing at her and falling over.
>>> cue anim kids_play_held_sea
// On a rafted boat, Kavi has a crowd.
>>> reach kavi_crowd
KAVI: —and she just took it, by the cables, all three, and she pulled it, I swear, a mile—
// Revati is feeding Varun.
>>> reach revati_boat
REVATI: Sit. Eat. Slower.
VARUN: I'm full. # how: mouth full
REVATI: Then eat slower.
// Tara is asleep in the nets behind them with a sprat in her hand.
>>> cue camera tara_asleep_in_nets
// Dhruv stands up in the crowd with a cup.
>>> cue anim dhruv_raises_cup
DHRUV: To Neela.
// NEW: the script has the harbour say the toast back but doesn't write it as a line.
VOICES: To Neela. # how: the whole harbour, back
// Neela shakes her head, and doesn't know where to look.
>>> cue anim neela_shakes_head
// On his slipway, Mohan is painting eyes on a lantern. When Neela looks over, he lifts his brush. Not quite a wave.
>>> cue anim mohan_lifts_brush
// Bhairav sits on a bollard a little way off, carving the fish.
>>> cue anim bhairav_carves_on_bollard
// On the way to the edge, Neela passes Kavi again.
>>> reach kavi_again
KAVI: —ten miles, and the whole time she's got Varun on her back—
NEELA: He was at Revati's.
KAVI: —spiritually on her back—
{ch02_rescue_first == "platform":
    // The ferry woman is on the steps, without a raft, telling a child. She points at Neela.
    FERRY WOMAN: Fish for a ride? I've no raft. But I know someone. # how: telling a child
    >>> cue anim ferry_woman_points_at_neela
- else:
    // The ferry woman's raft is tied at the steps, patched with somebody's door.
    FERRY WOMAN: Fish for a ride?
    // Jaya sits nearby with her brother, who is eating one-handed.
    JAYA: He eats the same with one.
}
{ch01_dive == "crew":
    JAYA: I said there was light in the silt. Nobody listened. # how: to anyone who'll listen
}
// Optional before sitting down, all missable. The exit is sitting down at the edge of the steps.
>>> roam celebration
-> stop_by

= stop_by
* [@trigger:kavi_third]
    // Kavi, a third time, if the player comes back to him.
    KAVI: —and then she threw it.
    NEELA: I didn't throw it.
    KAVI: You threw it a bit.
    -> stop_by
* [@trigger:trumpet]
    // The trumpet player, up the finger between tunes.
    TRUMPET: Every time now. Every time. I don't even have to think about it.
    // He thinks about it, and misses it.
    >>> cue sound trumpet_misses
    -> stop_by
* [@trigger:mohan]
    // He doesn't stop painting.
    MOHAN: Kavi says ten miles.
    NEELA: It wasn't.
    MOHAN: No.
    // He paints. He doesn't say anything else, and he doesn't send her away.
    -> stop_by
* [@trigger:revati]
    REVATI: Eat that, eat it sitting, and don't tell me you're not hungry. # how: handing her a bowl
    -> stop_by
* [@trigger:dhruv]
    DHRUV: The crate's in the market. Your share's with the buyer.
    NEELA: My share.
    DHRUV: Nobody's taking any of it tonight.
    // He drinks.
    >>> cue anim dhruv_drinks
    -> stop_by
* [@trigger:lower_hand]
    // The hand. At the edge, before she sits, lower your hand into the water. It takes her fingers, warm, the way
    // it did on the night of the Gate. Then it tugs them, twice, like a child pulling at a sleeve.
    >>> cue anim sea_takes_fingers
    >>> cue anim sea_tugs_twice
    -> stop_by
+ [@trigger:sit_at_edge]
    -> sit

= sit
>>> control look
// Neela sits at the edge of the steps with her feet in the water. Varun climbs into her lap and is asleep almost
// at once, the reed straw in his fist. As she sits, Jaladhi's theme comes in very softly under the band, warm, and
// stays to the fade.
>>> cue anim varun_asleep_in_lap
>>> cue music jaladhi_theme_very_soft
// She looks round at all of them. Revati. Tara in the nets. Gopal, the crab on his shoulder. Kavi, still talking.
// Mohan's lamp. Dhruv. Jaya. The ferry woman. The kids still playing the wave. The trumpet player, up the finger,
// hitting the high note every single time now and grinning about it.
>>> cue camera looks_round_at_them
>>> wait 10
// The sea is warm round her feet. A small wave comes up and taps her ankle, and goes back, and comes up and taps
// it again.
>>> cue anim wave_taps_ankle
>>> wait 4
// Her lips don't move. For once she isn't counting anything. Her last breath, with her feet in the water, is
// uncounted. Hold on her face, lit by lanterns and fire. Then the fade. Don't cut away to the white ship, the black
// ship or the horizon.
>>> cue camera close_on_face
>>> wait 6
>>> cue camera fade_out
-> END

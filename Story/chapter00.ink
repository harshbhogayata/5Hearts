// Prologue: "Only until the famine passes"
// Mahanagar, a thousand years ago, at dusk. About 2 minutes 15 seconds with titles, the same on every path.
// Converted from the locked production script, Docs/chapters/01-still-water.md (draft 3).
// Nothing is remembered and nothing can fail.
//
// Conventions are in README.md. On ">>> do", auto=<s> means the game does it for the player after s
// seconds; nudge=<s> bark=<knot> means it plays that bark from chapter00_barks.ink as a hint and keeps waiting.
// The waits are first-build guesses. If the storyboard needs it, the no-control opening may run 20 to 30
// seconds longer: spend it on the turn from the bird burning the districts because it was commanded to,
// to the bird saving the girl because it chose to. That contrast has to register.

INCLUDE globals.ink

~ chapter = 0

-> prologue

=== prologue ===
>>> scene mahanagar_plaza_dusk
>>> control off
// In: from New Game, straight to black.
// Black. One slow heartbeat, felt more than heard. It runs under everything, from the first second.
>>> cue sound heartbeat
>>> wait 3
// Fade up on the white city: temple-gate towers in white stone and gold, a vast plaza with a thin crowd,
// great domed granaries with their doors open on bare floors. On the highest tower the god-king, his eyes
// burning red. Beyond the plaza, smoke from barricades in the hungry outer districts, which have risen
// against him. Distant shouting, muffled as if underwater.
>>> cue camera white_city
>>> cue text place_card Mahanagar. A thousand years ago.
>>> wait 8
// The crowd, close. Hollow cheeks. Children too light on their mothers' hips. In the mouth of an empty
// granary an old man sweeps the floor with his hand and picks single grains out of the dust, one at a
// time, into his palm.
>>> cue camera hungry_crowd
>>> wait 10
// On the highest tower, the god-king closes his fist.
>>> cue anim god_king_fist
>>> wait 3
// The red sky ripples. Out of the clouds bursts the fire bird, wings wider than the city: the one shot
// that has to be too big for the frame. It sweeps low over the hungry districts, and they burn.
// A roar of fire, and the heartbeat speeds up.
>>> cue anim fire_bird_burns_districts
>>> wait 10
// From under the plaza rises an ancient machine: rings of bronze and glass a hundred metres across,
// around a single needle. The god-king's own engineers stand at its rim. A woman on a high platform
// turns to the crowd with her hand held open.
>>> cue anim machine_rises
>>> wait 6
WOMAN ON THE PLATFORM: Only until the famine passes!
// A ragged cheer. She lowers her hand. Hold on it.
>>> cue camera woman_lowers_hand
>>> wait 3
// The needle drives into the stone, machinery grinding. A beam of white light plunges into the planet.
// Chains of light whip up the beam and wrap the bird's wings, and the choir enters as they catch.
// A scream with no sound: a pressure in the speakers, felt in the controller.
// The bird's head turns toward her voice, and it fights harder.
>>> cue anim chains_catch_bird
>>> cue music choir_chains
>>> wait 8
// The chains drag it down through the city. A tower cracks. A stone falls toward a small girl in the
// crowd, seven or so, thin as a reed. One sweep of the bird's burning wing shatters the stone above her
// head into sparks.
>>> cue anim wing_shatters_stone
>>> wait 4
// Then the bird is pulled into the ground, on a long, falling bass note. The chains stay taut and
// straining, as if something below is still pulling. The heartbeat slows, but it doesn't stop.
>>> cue anim bird_pulled_under
>>> cue music falling_bass
>>> wait 5
// The red fades from the sky, and from the god-king's eyes. Total stillness.
>>> cue light red_fades
>>> wait 3
A VOICE IN THE CROWD: No more kings.
// The crowd erupts: the cheer, with a choir that sounds slightly wrong.
>>> cue music choir_wrong
>>> wait 2

// Control (1:15 to 1:35). Down with the girl, among the cheering legs, the camera at her height: legs,
// sparks, stone. The crowd fades as if we're inside her head, and the heartbeat comes up: slow, pained, alive.
>>> cue camera girl_height
>>> control on
// A crack in the plaza stone glows faint red a few body-lengths away. Legs part and close; she gets
// bumped and keeps going. If the player doesn't move for 20 seconds, the crowd surges and a gap opens
// right in front of her (bark crawl_stalled in chapter00_barks.ink).
>>> do crawl_to_crack nudge=20 bark=crawl_stalled
// Her palm flat on the stone (press).
>>> do palm_on_stone
// Then her ear (press). If the player doesn't press, she lays it on the stone herself.
>>> do ear_on_stone auto=10

// No control (1:35 to 2:15).
>>> control off
// Close on her ear against the stone. Red light pulses in the cracks under her hand, in time with the heartbeat.
>>> cue camera ear_on_stone
>>> cue light cracks_pulse
>>> wait 3
GIRL: Are you hurt? # how: a whisper
// The heartbeat goes on.
>>> wait 4
// The camera rises up through the cheering city, higher, until the plaza is a white coin. Cut to black.
>>> cue camera rise_to_white_coin
>>> wait 8
// Over the title, the heartbeat slowly turns into the sound of waves, and the five-note theme plays once,
// on a lone flute.
>>> cue text title FIVE HEARTS
>>> cue sound heartbeat_to_waves
>>> cue music five_note_flute
>>> wait 10
// Out: Chapter 1's card, in the bubbles (chapter01.ink).
-> END

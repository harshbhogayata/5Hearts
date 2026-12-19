// Chapter 1 barks: short lines the game plays on its own, outside the main story (chapter01.ink).
// The game runs this file as a second story and jumps to the knot for the event that happened. Each bark
// ends with -> END, and no bark sets a chNN_ variable. Lines are word for word from the locked script,
// Docs/chapters/01-still-water.md; each knot's comment says when the script plays it.

INCLUDE globals.ink

-> END


// Scene 1, the morning dive. Out of breath at about ninety: she breaks off on her own and kicks for the
// surface, with two seconds out of the player's hands as she turns, and comes up at the top of her rope
// line, gasping. Then two breaths, and she dives again from the line. Plays on every failure.
=== fail_dive_breath ===
NEELA: Greedy. # inner # how: to herself, gasping
-> END

// Scene 1. Both tanks' air wasted, she levers the slab with the pipe alone, which takes about two dives
// of breath. She says this as she surfaces.
=== fail_dive_air_wasted ===
NEELA: Hard way, then. # how: surfacing
-> END

// Scene 3, the stone kings. She bumps a wall or a boat and the skiff scrapes. Nothing else happens.
=== skiff_bump ===
NEELA: Sorry, Gopal.
-> END

// Scene 3, the harbour: calls from the boats as she rows past. The game plays this two or three times;
// the shuffle gives a different call each time until all three have played.
=== harbour_call ===
{shuffle:
-   A NEIGHBOUR: Neela! Engine?
    NEELA: Dead.
-   ANOTHER: Festival tomorrow, Neela! You dancing?
    NEELA: No.
-   FERRY WOMAN: Fish for a ride? # how: poling a raft
    NEELA: I've got a boat.
    FERRY WOMAN: You've got Gopal's boat.
}
-> END

// Scene 5, breakfast. The player doesn't hand over the fish: Varun takes it himself.
=== fish_not_handed ===
VARUN: You weren't eating it.
-> END

// Scene 8, the market gate. The player can't find Varun within about 20 seconds: Gopal says it again,
// louder, and the crab clicks at the lid.
=== varun_not_found ===
GOPAL: Third crate. # how: louder
>>> cue sound crab_click_at_lid
-> END

// Scene 10, around the market. The player lingers more than about three minutes: Varun tugs her hand
// toward the water steps.
=== market_lingered ===
>>> cue anim varun_tugs_hand
VARUN: Revati's got fried bread.
-> END

// Scene 13, Dhruv's winch boat. The player skips the carrier check: Dhruv waits, and says it again.
=== carrier_not_checked ===
DHRUV: Everyone does.
-> END

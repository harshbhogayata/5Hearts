// Chapter 2 barks: short lines the game plays on its own, outside the main story (chapter02.ink).
// The game runs this file as a second story and jumps to the knot for the event that happened. Each bark
// ends with -> END, and no bark sets a chNN_ variable. Lines are word for word from the locked script,
// Docs/chapters/02-the-choosing.md; each knot's comment says when the script plays it. The one line the
// script asks for but doesn't write is marked "// NEW:".

INCLUDE globals.ink

-> END


// Scene 6 onward: whispers in the harbour from "Get up." to the end of the day. A pool: the shuffle gives a
// different whisper each time until all have played. Nobody knows who killed the king, and nobody finds out.
=== harbour_whisper ===
{shuffle:
-   A VOICE: Who did it? # how: a whisper
    ANOTHER: Nobody saw. # how: a whisper
-   A VOICE: His heart gave out, they're saying. # how: a whisper
-   A VOICE: Mahanagar. # how: a whisper
    ANOTHER: Shut up, they'll hear you. # how: a whisper
}
-> END

// Scene 11, the spoon. The player hasn't commanded after about eight seconds. Wordless: her fingers begin to
// curl, and in the corner of the deck Bhairav's knife pauses. She stops, and [Get it by hand] shows. Camera: a
// beat on his knife pausing as her fingers curl. Nobody comments.
=== spoon_curl ===
>>> cue anim neela_fingers_curl
>>> cue anim bhairav_knife_pauses
-> END

// Scene 13, the joy ride, before the race: the player wanders instead of riding to the market's water steps,
// where Kavi is waiting.
=== joyride_nudge_race ===
KAVI: Race you! # how: calling across the water
-> END

// Scene 13, the open harbour: the player wanders while Tara is still waiting for her turn.
=== joyride_nudge_tara ===
TARA: Me next! # how: calling across the water
-> END

// Scene 13, the open harbour: the player wanders while the divers are still waiting (Tara has had her turn).
=== joyride_nudge_divers ===
FIRST DIVER: Neela! # how: calling across the water
-> END

// Scene 13: after any two of Tara, the fisherman and the divers, the player wanders instead of heading for the
// kings. Varun points at the third king's raised hand.
=== joyride_nudge_fingers ===
>>> cue anim varun_points_at_fingers
VARUN: The fingers!
-> END

// Scene 14, the crate. Out of breath in the east hall: as in Chapter 1, she breaks off and kicks for the door,
// and the sea catches her at the threshold and takes her up. She goes back in from the door; the crate stays
// where she left it.
=== fail_palace_breath ===
NEELA: Greedy. # inner # how: to herself, gasping
-> END

// Scene 15, the spire. The second time the player sends the sea into the grey: it dies at the edge again, Jaya
// shouts again, and the camera drifts to the nearest buoy.
=== spire_sea_again ===
JAYA: It's dead in there! Like oil! We've been watching it come! # how: shouting again, from the platform
>>> cue camera drift_to_nearest_buoy
-> END

// Scene 16, both of them. The player hangs back before starting a rescue (about ten seconds): Jaya's shouts and
// the raft's creaking nudge them.
=== rescue_nudge ===
>>> cue sound raft_creaks
// NEW: the script has Jaya shout from under the frame but doesn't write the words.
JAYA: Neela! Under here! # how: muffled, from under the frame
-> END

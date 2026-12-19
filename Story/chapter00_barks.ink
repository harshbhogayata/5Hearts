// Prologue barks: things the game plays on its own, outside the main story (chapter00.ink).
// The game runs this file as a second story and jumps to the knot for the event that happened. Each bark
// ends with -> END, and no bark sets a chNN_ variable. From the locked script,
// Docs/chapters/01-still-water.md.

INCLUDE globals.ink

-> END


// The girl among the cheering legs. If the player doesn't move for 20 seconds, the crowd surges and a gap
// opens right in front of her. No line: the hint is the crowd.
=== crawl_stalled ===
>>> cue anim crowd_surge_gap
-> END

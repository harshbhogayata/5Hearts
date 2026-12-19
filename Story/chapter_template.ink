// Copy this file to start a chapter, for example chapter02.ink.
// The full conventions are in README.md. In short:
//   - One knot per scene, starting with ">>> scene <id>".
//   - Spoken lines: SPEAKER NAME IN CAPITALS: the line.  # how: delivery
//   - Lines starting with ">>>" are commands to the game.
//   - Stage directions the game doesn't need are // comments.
//   - Choices starting with "@" are hidden; the game picks them.
//   - Log a meaningful choice by setting its chNN_ variable from globals.ink.
//   - Change Heart values only through the variables in globals.ink.

INCLUDE globals.ink

// Only so this template compiles on its own. In a real chapter, declare logged
// choices in globals.ink.
VAR ch00_example = ""

~ chapter = 0

-> scene_open

=== scene_open ===
>>> scene example_place_morning
>>> control on
KESSA: First line of the scene.
KESSA: The question before the choice. # timer: 6 # timeout: 2
* [First option]
    ~ ch00_example = "first"
    ~ trust_marudhara += 5
    KESSA: What she says after the first option.
* [Second option]
    ~ ch00_example = "second"
    ~ fear_marudhara += 5
    KESSA: What she says after the second option.
- -> scene_next

=== scene_next ===
>>> scene example_market_noon
>>> control on
>>> roam example_market
-> market
= market
* [@trigger:stall]
    KESSA: An optional line at a stall.
    -> market
+ [@trigger:exit]
    -> END

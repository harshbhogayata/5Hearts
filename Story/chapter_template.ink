// Copy this file to start a chapter, for example chapter01.ink.
// Conventions:
//   - One knot per scene.
//   - Speaker name in capitals, then a colon: KESSA: ...
//   - After every meaningful choice, put "# choice: <id> <option>" at the end of
//     the first line that follows it, so the game logs the choice.
//   - Change Heart values only through the variables in globals.ink.

INCLUDE globals.ink

~ chapter = 0

-> scene_open

=== scene_open ===
// Place, time of day, who is here.
KESSA: First line of the scene.
* [First option]
    ~ trust_marudhara += 5
    KESSA: What she says after the first option. # choice: ch00_example first
    -> scene_next
* [Second option]
    ~ fear_marudhara += 5
    KESSA: What she says after the second option. # choice: ch00_example second
    -> scene_next

=== scene_next ===
// Next scene.
-> END

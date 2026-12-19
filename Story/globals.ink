// Shared state for every chapter.
// These mirror UHeartStateSubsystem in Source/FiveHearts. Keep the names in sync.

VAR chapter = 1

// Trust and Fear for each Heart, 0 to 100
VAR trust_jaladhi = 0
VAR fear_jaladhi = 0
VAR trust_marudhara = 0
VAR fear_marudhara = 0
VAR trust_aranya = 0
VAR fear_aranya = 0
VAR trust_himavat = 0
VAR fear_himavat = 0
VAR trust_mahanagar = 0
VAR fear_mahanagar = 0

// Choices the game remembers, one variable per choice, named for its chapter.
// The game logs each change with RecordChoice and the chapter number, and fills
// these back in when a chapter loads. "" means the player never reached it.

// Chapter 1: Still Water
VAR ch01_wire = ""       // "gave" or "kept": the drowned-age wire, to Kavi or not
VAR ch01_share = ""      // "hid" or "declared": one piece hidden from the king's share
VAR ch01_kneel = ""      // "knelt" or "stood": when Bhairav passed
VAR ch01_rope = ""       // "told" or "brushed": the memorial rope
VAR ch01_dive = ""       // "crew" or "alone": the Gate dive
VAR ch01_papa = ""       // "truth" or "protect": "Maa... did Papa drown?"
VAR ch01_papa_how = ""   // "spoke" or "silent": how she protected him, for tuning only

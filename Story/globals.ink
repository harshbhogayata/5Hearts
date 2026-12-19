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

// Chapter 2: The Choosing
VAR ch02_bhairav_sleeps = ""   // "inside" or "deck": where Bhairav sleeps the first night
VAR ch02_rescue_first = ""     // "platform" or "raft": who Neela reaches first after the spire

// The sea's counts. After each counted stretch (each chapter's script says which), the game
// writes how many completed asks and commands it saw. Ink adds the chapter's step to trust_
// or fear_ (a tie adds neither) and sets both back to 0. To document in README.md with
// Chapter 2's Ink.
VAR sea_asks = 0
VAR sea_commands = 0

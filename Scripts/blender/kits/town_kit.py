"""Five Hearts: the Jaladhi town and market building kit (SET-06 and friends).

Builds every kit piece as its own mesh object (KIT_TOWN_<Piece>_<Variant>) in its own
collection, lays them out on kit sheets beside a 1.8 m figure, assembles two vignettes only from
kit pieces (Neela's house on stilts with its breakfast deck, and a corner of the market), renders
everything with Workbench, exports one FBX per piece and saves a .blend.

Run from the repo root:
    python3 Scripts/blender/kits/town_kit.py            # everything (renders, FBX, .blend, stats)
    python3 Scripts/blender/kits/town_kit.py --fast     # small renders, no FBX, no Cycles
    python3 Scripts/blender/kits/town_kit.py --only house   # just renders whose name has 'house'
    python3 Scripts/blender/kits/town_kit.py --cycles   # also one low-sample Cycles image

Output: Renders/blender/kits/town/ (git-ignored). Piece list, sizes and triangle counts are
written to town_kit_stats.json and .md there; Docs/build/kit-town.md explains the kit.
"""
import json
import math
import os
import random
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from fh_common import (arg, camera, collection, contact_sheet, out_dir, render, reset_scene, save_blend,  # noqa: E402
                       sun_and_sky)
from jaladhi_constants import (MARKET_FLOOR_Z, NEELA_DECK_Z, NEELA_FLOOR_Z, NEELA_HOUSE,  # noqa: E402
                               SHOULDER_Z)
import town_parts as P  # noqa: E402
from town_mesh import (MB, STONE, STONE_WET, T, box_at, ellipsoid, lin, plain_material, rod, rough_box,  # noqa: E402
                       vary)

FAST = arg("--fast")
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
SUB = "kits/town"

reset_scene()
out_dir(SUB)
if not ONLY:  # clear old renders so a renamed page doesn't leave a stale image behind
    for f in os.listdir(out_dir(SUB)):
        if f.startswith("town_") and f.endswith(".png"):
            os.remove(os.path.join(out_dir(SUB), f))

# ============================================================================ the kit registry
# (piece, variant, group for the stats tables, builder, what it is for, parameters, build-list rows)
KIT = [
    # --- stilts and frames
    ("StiltPost", "Timber14m", "stilts", lambda m, r: P.stilt_post(m, r, 14.0, "timber"),
     "One stilt: a salvaged pole on a broken-concrete footing, spliced in a rusted sleeve, lashed at the top. From the drowned roofs (about 11 m down) to a 3 m floor.",
     "L=14, kind=timber, r=0.12", "SET-06, SET-10"),
    ("StiltPost", "Pipe12m", "stilts", lambda m, r: P.stilt_post(m, r, 12.0, "pipe", r=0.11),
     "One stilt from drowned-age pipe in mismatched painted and rusted lengths, flanged at the joints.",
     "L=12, kind=pipe, r=0.11", "SET-06"),
    ("StiltFrame", "TimberW7H13m7", "stilts", lambda m, r: P.stilt_frame(m, r, 7.2, 13.7, 3, "timber", "timber"),
     "A braced bent of three stilts with walers, X-braces and knee braces: carries a 3 m floor (Neela's house) from the drowned roofs at -11 m.",
     "W=7.2, H=13.7 (post tops), 3 posts, timber braces", "SET-06, SET-10"),
    ("StiltFrame", "CableW6H11m7", "stilts", lambda m, r: P.stilt_frame(m, r, 6.0, 11.7, 3, "timber", "cable", ties=[0.8, 5.5, 11.1]),
     "The same bent cross-braced with salvaged cable and turnbuckles: carries the low breakfast deck.",
     "W=6, H=11.7, 3 posts, cable braces, ties at 0.8/5.5/11.1", "SET-06, SET-11"),
    ("Post", "Timber2m4", "stilts", lambda m, r: P.stilt_post(m, r, 2.4, "timber", r=0.075, footing=False, splice=False),
     "A porch or awning post, one storey (2.4 m).", "L=2.4, r=0.075", "SET-06"),
    ("Post", "Timber3m", "stilts", lambda m, r: P.stilt_post(m, r, 3.0, "timber", r=0.07, footing=False, splice=False),
     "A lantern pole for the market and the rails (3 m).", "L=3, r=0.07", "SET-14, SET-40"),
    ("CornerPost", "2m4", "stilts", lambda m, r: P.corner_post(m, r),
     "Covers the joint where two wall panels meet at a corner, banded with salvaged strap.", "H=2.4, 0.15 square", "SET-06"),
    ("AnchorBracket", "Bolted", "stilts", lambda m, r: P.anchor_bracket(m, r),
     "How the town fixes to the kings: a steel shoe bolted into the stone holding a lashed post stub.",
     "0.42 plate, 0.8 stub", "SET-06, SET-03"),
    # --- floors
    ("Deck", "Floor7x5", "floors", lambda m, r: P.deck(m, r, 7.4, 5.1),
     "Neela's house floor: the room, the front porch and an east walkway, in one deck.", "W=7.4, D=5.1, bearers at y=+-2.3", "SET-10"),
    ("Deck", "Hatch6x3", "floors", lambda m, r: P.deck(m, r, 6.0, 3.0, hatch=(-2.3, -1.5, 0.45, 1.15)),
     "The breakfast deck, with the net hatch Kiran cut and the dark net box below it where Varun hides in Chapter 2.",
     "W=6, D=3, hatch 0.8 x 0.7 m, box 0.68 m deep", "SET-11, SET-43"),
    ("Deck", "4x4", "floors", lambda m, r: P.deck(m, r, 4.0, 4.0), "A floor for a small house.", "W=4, D=4", "SET-06"),
    ("Deck", "2x2", "floors", lambda m, r: P.deck(m, r, 2.0, 2.0), "A porch, a landing or a platform on a stone shoulder.", "W=2, D=2", "SET-06"),
    ("Deck", "Landing2x1", "floors", lambda m, r: P.deck(m, r, 2.0, 1.4), "A boat landing just above the water.", "W=2, D=1.4", "SET-10, SET-43"),
    ("SeaStep", "3m", "floors", lambda m, r: P.sea_step(m, r, 3.0, 0.55),
     "A step hung off a deck edge, 0.55 m down: sit with your feet in the sea, or step into a boat.", "W=3, drop=0.55", "SET-11"),
    ("Railing", "Rope2m", "floors", lambda m, r: P.railing(m, r, 2.0, "rope"), "Deck edge rail with sagging rope.", "L=2, h=0.95", "SET-06"),
    ("Railing", "Plank2m", "floors", lambda m, r: P.railing(m, r, 2.0, "plank"), "Deck edge rail with a plank top (lanterns tie on here).", "L=2, h=0.95", "SET-06, SET-41"),
    # --- walls, doors and shutters
    ("WallPanel", "PlankVertA", "walls", lambda m, r: P.wall_panel(m, r, "plank_v"), "Vertical boards with gaps and battens.", "2.0 x 2.4 x 0.1", "SET-06"),
    ("WallPanel", "PlankVertB", "walls", lambda m, r: P.wall_panel(m, r, "plank_v"), "The same, different boards (so neighbours don't match).", "2.0 x 2.4 x 0.1", "SET-06"),
    ("WallPanel", "PlankHorizA", "walls", lambda m, r: P.wall_panel(m, r, "plank_h"), "Lapped horizontal boards, some whitewashed, some spliced.", "2.0 x 2.4 x 0.1", "SET-06"),
    ("WallPanel", "SheetA", "walls", lambda m, r: P.wall_panel(m, r, "sheet"), "Two corrugated sheets and a patch on a timber frame.", "2.0 x 2.4 x 0.1", "SET-06"),
    ("WallPanel", "SheetB", "walls", lambda m, r: P.wall_panel(m, r, "sheet"), "The same, different sheets.", "2.0 x 2.4 x 0.1", "SET-06"),
    ("WallPanel", "SalvageA", "walls", lambda m, r: P.wall_panel(m, r, "salvage"),
     "Rounded drowned-age panels riveted on, dark sealant in the seams, a board nailed over a crack.", "2.0 x 2.4 x 0.1", "SET-06"),
    ("WallPanel", "PortholeA", "walls", lambda m, r: P.wall_panel(m, r, "porthole"),
     "A big salvaged panel with a round drowned-age window, boards below.", "2.0 x 2.4 x 0.1, window 0.57 m", "SET-06, SET-10"),
    ("WallPanel", "WindowA", "walls", lambda m, r: P.wall_panel(m, r, "window"),
     "Boards with an open window and a top-hinged shutter propped on a stick.", "2.0 x 2.4, opening 0.84 x 0.73", "SET-06, SET-10"),
    ("WallPanel", "DoorA", "walls", lambda m, r: P.wall_panel(m, r, "door"), "Boards with a door opening and casing; hang a Door piece in it.", "2.0 x 2.4, opening 0.92 x 2.02", "SET-06, SET-10"),
    ("Door", "PlankBlue", "walls", lambda m, r: P.door_plank(m, r, paint=P.PAINT["blue_door"]),
     "Neela's blue door: ledged and braced, paint worn at the edges, a rusted kick plate.", "0.86 x 1.96, hinge-side pivot", "SET-10"),
    ("Door", "PlankBare", "walls", lambda m, r: P.door_plank(m, r), "A bare plank door for anyone else.", "0.86 x 1.96, hinge-side pivot", "SET-06"),
    ("Door", "Hatch", "walls", lambda m, r: P.door_hatch(m, r), "A drowned-age hatch reused as a door, with a porthole and a lever.", "0.8 x 1.9, hinge-side pivot", "SET-06"),
    ("Shutter", "Plank", "walls", lambda m, r: P.shutter_plank(m, r), "A plank shutter leaf.", "0.45 x 0.75, hinge-side pivot", "SET-06"),
    ("Shutter", "Sheet", "walls", lambda m, r: P.shutter_sheet(m, r), "A corrugated shutter leaf in a thin frame.", "0.45 x 0.75, hinge-side pivot", "SET-06"),
    # --- roofs and ladders
    ("Roof", "ShedNeela", "roofs", lambda m, r: P.roof_shed(m, r, 3.6, -3.3, 2.6, 6.0, (-2.85, -2.0, 2.0)),
     "Neela's tin roof: low-pitch (6 degrees) so Varun can lie on it with his bucket; covers the porch; stones and ropes hold the sheets.",
     "7.2 x 5.9, pitch 6, supports at porch/front/back", "SET-10"),
    ("Roof", "Gable5x5", "roofs", lambda m, r: P.roof_gable(m, r, 2.5, 2.5, 22.0, 2.0), "A gable tin roof for a 4 m house.", "5 x 5, pitch 22", "SET-06"),
    ("Roof", "Vault5x5", "roofs", lambda m, r: P.roof_vault(m, r, 2.5, 2.35, 1.1, 2.0),
     "Patched sailcloth over bent pipe hoops, roped down over each hoop: a 4 m house's roof.", "5 x 4.7, rise 1.1", "SET-06"),
    ("Ladder", "Timber1m5", "ladders", lambda m, r: P.ladder_timber(m, r, 1.5), "Landing to deck.", "L=1.5", "SET-10"),
    ("Ladder", "Timber2m4", "ladders", lambda m, r: P.ladder_timber(m, r, 2.4), "Deck to porch (one storey).", "L=2.4", "SET-10"),
    ("Ladder", "Timber3m6", "ladders", lambda m, r: P.ladder_timber(m, r, 3.6), "Walkway or porch up to a roof.", "L=3.6", "SET-10"),
    ("Ladder", "Bolted6m", "ladders", lambda m, r: P.ladder_bolted(m, r, 6.0),
     "Steel ladder bolted into the kings' carved stone, with stand-offs and grab hoops.", "L=6, wall at y=+0.2", "SET-06, SET-08"),
    ("Ladder", "Rope4m", "ladders", lambda m, r: P.ladder_rope(m, r, 4.0), "Rope ladder off a hull or a bridge.", "L=4, hangs from its top", "SET-06, SET-07"),
    # --- bridges
    ("RopeBridge", "8m", "bridges", lambda m, r: P.rope_bridge(m, r, 8.0, 0.35), "House to house.", "span 8, sag 0.35", "SET-06"),
    ("RopeBridge", "Washing8m", "bridges", lambda m, r: P.rope_bridge(m, r, 8.0, 0.35, washing=True),
     "House to house, hung with washing (the bridge Bhairav crosses in Chapter 2).", "span 8, sag 0.35", "SET-06, SET-43"),
    ("RopeBridge", "16m", "bridges", lambda m, r: P.rope_bridge(m, r, 16.0, 0.7), "Across a channel.", "span 16, sag 0.7", "SET-06, SET-08"),
    ("RopeBridge", "30m", "bridges", lambda m, r: P.rope_bridge(m, r, 30.0, 1.3, w=0.9), "Shoulder to shoulder on one king.", "span 30, sag 1.3", "SET-06"),
    ("RopeBridge", "85m", "bridges_long", lambda m, r: P.rope_bridge(m, r, 85.0, 3.5, w=1.0, chamfer=0.0),
     "King to king: the 85 m spans strung between the kings' shoulders.", "span 85, sag 3.5, plain planks", "SET-02, SET-06"),
    ("PlankBridge", "8m", "bridges", lambda m, r: P.plank_bridge(m, r, 8.0, bay=4.0, water=1.0, bottom=4.0),
     "A short plank bridge on two pile bents.", "L=8, deck 1 m above water, piles 4 m deeper", "SET-06"),
    ("PlankBridge", "Bay3m", "bridges", lambda m, r: P.plank_bridge(m, r, 3.0, bay=3.0, water=1.6, bottom=14.0, last_bent=False),
     "One 3 m bay of the Palm-to-market bridge; repeat 25 times for its 75 m. Piles reach the drowned street 14 m down.",
     "L=3, deck 1.6 m above water, piles to -14 m", "SET-13"),
    # --- market
    ("Stall", "AwningA", "market", lambda m, r: P.stall_awning(m, r), "Counter under a striped awning (fry stall, sweet tea, fish).", "2.4 x 1.6, awning to 2.6 m", "SET-14, PROP-27"),
    ("Stall", "LeanToB", "market", lambda m, r: P.stall_leanto(m, r), "Lean-to with shelves of lamp-oil jars and drums.", "2.0 x 1.4", "SET-14, PROP-27"),
    ("Stall", "CanopyC", "market", lambda m, r: P.stall_canopy(m, r), "Patched canopy over rice sacks, with a chalk slate.", "2.6 x 2.2", "SET-14, PROP-27"),
    ("Stall", "SalvageD", "market", lambda m, r: P.stall_salvage(m, r), "The salvage buyer: heavy table, scale, crates going up to the station.", "2.2 x 1.8", "SET-14, PROP-26"),
    ("Awning", "Ridge", "market", lambda m, r: P.awning_ridge(m, r), "Free-standing ridge awning (the divers' table under the middle finger).", "3 x 2.6, ridge 2.7 m", "SET-14, PROP-31"),
    ("WaterSteps", "Wide3m6", "market", lambda m, r: P.water_steps(m, r, 4.0, 3.6, water_z=0.6),
     "The market's water steps, cut into the stone from the bowl floor (3 m) down under the sea, with carved cheeks and mooring rings.",
     "W=4, rise 3.6 (place at z=-0.6), 18 steps of 0.2 x 0.34", "SET-13, SET-15"),
    ("WaterSteps", "Narrow2m", "market", lambda m, r: P.water_steps(m, r, 1.6, 2.0, cheek=0.4, water_z=0.5),
     "Narrow steps for a shoulder or the Palm's edge.", "W=1.6, rise 2.0", "SET-12, SET-15"),
    ("TitheTable", "Long6m", "market", lambda m, r: P.tithe_table(m, r),
     "The king's long tithe table on the Palm, with a steel strip on the front edge where coils are slapped down.", "6 x 0.9 x 0.82", "SET-12, PROP-16"),
    ("Scale", "Balance", "market", lambda m, r: P.scale_balance(m, r), "Balance scale for the tithe table and the buyer.", "0.52 wide", "PROP-16, PROP-26"),
    ("Ledger", "Stack", "market", lambda m, r: P.ledger_stack(m, r), "Tithe ledgers.", "3 books", "PROP-16"),
    # --- props and mooring
    ("Crate", "Slat", "props", lambda m, r: P.crate_slat(m, r), "Open slatted crate.", "0.6 x 0.4 x 0.35", "PROP-25, PROP-50"),
    ("Crate", "Lidded", "props", lambda m, r: P.crate_lidded(m, r), "Lidded crate with rope handles and a band for a mark decal (Gopal's crates, the share crate).", "0.8 x 0.5 x 0.45", "PROP-17, PROP-25"),
    ("Barrel", "Wood", "props", lambda m, r: P.barrel_wood(m, r), "Staved barrel with iron hoops.", "0.56 dia x 0.85", "PROP-50"),
    ("Barrel", "Drum", "props", lambda m, r: P.barrel_drum(m, r), "Drowned-age steel drum, paint going to rust.", "0.6 dia x 0.89", "PROP-50"),
    ("Sack", "Jute", "props", lambda m, r: P.sack(m, r), "Tied rice or salt sack.", "0.42 x 0.33 x 0.55", "PROP-27"),
    ("Bucket", "Tin", "props", lambda m, r: P.bucket(m, r), "Tin bucket with a wire handle (Varun's breath-contest bucket).", "0.32 dia x 0.46", "PROP-08"),
    ("Table", "Breakfast", "props", lambda m, r: P.table_breakfast(m, r),
     "Neela's battered low table, one leg a salvaged pipe; reused in the Crown ending.", "0.92 x 0.6 x 0.4", "SET-11"),
    ("Stool", "Round", "props", lambda m, r: P.stool(m, r), "Three-legged stool.", "0.33 dia x 0.45", "PROP-35, PROP-50"),
    ("Bench", "Plank", "props", lambda m, r: P.bench(m, r), "Plank bench.", "1.4 x 0.3 x 0.45", "PROP-15, PROP-31"),
    ("RopeCoil", "Flat", "props", lambda m, r: P.rope_coil(m, r), "Coiled rope with its tail.", "0.65 dia", "PROP-50"),
    ("NetRack", "AFrame", "props", lambda m, r: P.net_rack(m, r), "Net hung to dry over a pole on two A-frames, floats on the hems.", "3.1 x 1.1 x 1.95", "PROP-32, PROP-50"),
    ("NetPile", "Heap", "props", lambda m, r: P.net_pile(m, r), "Heaped nets waiting to be mended, tails trailing, floats caught in them.", "heap 1.3 x 1.0, tails to 2.1 m", "PROP-32"),
    ("WashingLine", "6m", "props", lambda m, r: P.washing_line(m, r), "A line of washing between two anchors.", "span 6, sag 0.35", "SET-06, PROP-50"),
    ("Bollard", "Stone", "props", lambda m, r: P.bollard_stone(m, r), "Carved stone bollard on a rough plinth.", "0.56 x 0.56 x 0.8", "SET-12, SET-15"),
    ("Bollard", "StoneRoped", "props", lambda m, r: P.bollard_stone(m, r, roped=True), "The same with turns of mooring line.", "0.56 x 0.56 x 0.8", "SET-12"),
    ("Bitt", "Steel", "props", lambda m, r: P.bitt_metal(m, r), "Salvaged steel double bitt.", "0.82 x 0.3 x 0.48", "SET-07, SET-12"),
    ("MooringRing", "Iron", "props", lambda m, r: P.mooring_ring(m, r), "Iron ring on a staple in a stone block (wall-face pivot).", "0.28 block, 0.24 ring", "SET-13, SET-15"),
    ("MooringPost", "Timber", "props", lambda m, r: P.mooring_post(m, r), "Timber mooring post for landings.", "0.2 dia x 1.19", "SET-10"),
    # --- festival
    ("FishLantern", "Orange", "festival", lambda m, r: P.fish_lantern(m, r, 0.5, P.PAPER_COLS[0]),
     "A folded paper fish lantern with a burner in its open belly: hangs on a string, or is lit and released to rise. Pivot at the string's top.", "L=0.5 incl. tail, string 0.25", "PROP-29"),
    ("FishLantern", "Red", "festival", lambda m, r: P.fish_lantern(m, r, 0.4, P.PAPER_COLS[1]), "A smaller red one.", "L=0.4", "PROP-29"),
    ("FishLantern", "Big", "festival", lambda m, r: P.fish_lantern(m, r, 1.3, P.PAPER_COLS[2], drop=0.2, pole=True),
     "The lantern bigger than the kid carrying it, on its carry pole (pivot at the pole's middle).", "L=1.3, pole 1.8", "PROP-29"),
    ("LanternString", "8m", "festival", lambda m, r: P.lantern_string(m, r, 8.0, 0.6, 9),
     "Nine fish lanterns on a sagging line: shoulders, rails, the market. Pivot at the start anchor.", "span 8, sag 0.6", "PROP-29, SET-40, SET-41"),
    ("LanternString", "4m", "festival", lambda m, r: P.lantern_string(m, r, 4.0, 0.3, 4),
     "Four lanterns across a lane or along a porch eave.", "span 4, sag 0.3", "PROP-29, SET-40, SET-41"),
    ("Bunting", "Fish10m", "festival", lambda m, r: P.bunting_fish(m, r, 10.0, 0.5), "Folded-paper fish bunting.", "span 10, sag 0.5", "SET-41"),
    ("LanternStack", "Basket", "festival", lambda m, r: P.lantern_stack(m, r), "Lanterns folded flat and stacked in a basket for tomorrow.", "0.8 dia basket", "PROP-29, SET-40"),
]

PAGES = {  # kit sheet pages: rows of (piece, variant) names, back row first
    "stilts": [["StiltPost_Timber14m", "StiltPost_Pipe12m", "StiltFrame_TimberW7H13m7", "StiltFrame_CableW6H11m7",
                "Ladder_Bolted6m", "Ladder_Rope4m", "Ladder_Timber3m6", "Ladder_Timber2m4", "Ladder_Timber1m5",
                "Post_Timber3m", "Post_Timber2m4", "CornerPost_2m4", "AnchorBracket_Bolted"]],
    "floors": [["Deck_Floor7x5", "Deck_Hatch6x3", "Deck_4x4"],
               ["Deck_2x2", "Deck_Landing2x1", "SeaStep_3m", "Railing_Rope2m", "Railing_Plank2m"]],
    "walls": [["WallPanel_PlankVertA", "WallPanel_PlankVertB", "WallPanel_PlankHorizA", "WallPanel_SheetA", "WallPanel_SheetB"],
              ["WallPanel_SalvageA", "WallPanel_PortholeA", "WallPanel_WindowA", "WallPanel_DoorA"],
              ["Door_PlankBlue", "Door_PlankBare", "Door_Hatch", "Shutter_Plank", "Shutter_Sheet"]],
    "roofs": [["Roof_ShedNeela", "Roof_Gable5x5", "Roof_Vault5x5"]],
    "bridges": [["RopeBridge_8m", "RopeBridge_Washing8m", "RopeBridge_16m"],
                ["RopeBridge_30m"],
                ["PlankBridge_8m", "PlankBridge_Bay3m"]],
    "bridges_long": [["RopeBridge_85m"]],
    "market": [["Stall_AwningA", "Stall_LeanToB", "Stall_CanopyC", "Stall_SalvageD", "Awning_Ridge"],
               ["WaterSteps_Wide3m6", "WaterSteps_Narrow2m", "TitheTable_Long6m", "Scale_Balance", "Ledger_Stack"]],
    "props": [["NetRack_AFrame", "NetPile_Heap", "WashingLine_6m", "Table_Breakfast", "Bench_Plank", "Stool_Round"],
              ["Crate_Slat", "Crate_Lidded", "Barrel_Wood", "Barrel_Drum", "Sack_Jute", "Bucket_Tin", "RopeCoil_Flat"],
              ["Bollard_Stone", "Bollard_StoneRoped", "Bitt_Steel", "MooringRing_Iron", "MooringPost_Timber"]],
    "festival": [["FishLantern_Orange", "FishLantern_Red", "FishLantern_Big", "LanternStack_Basket"]],
    "festival_strings": [["LanternString_8m", "LanternString_4m"], ["Bunting_Fish10m"]],
}
SHEET_Z = {"PlankBridge_8m": 1.0, "PlankBridge_Bay3m": 1.6}   # sheet ground = the water; their piles go on below it
SHEET_EL = {"bridges_long": 16, "props": 34, "festival": 24, "festival_strings": 22}

# ============================================================================ build the pieces
pieces = {}   # short name -> object
stats = []
for piece, variant, page, fn, purpose, params, rows in KIT:
    short = f"{piece}_{variant}"
    name = f"KIT_TOWN_{short}"
    rng = random.Random(zlib.crc32(name.encode()))
    mb = MB()
    fn(mb, rng)
    coll = collection(name)
    ob = mb.build(name, coll)
    lo, hi = mb.bounds()
    pieces[short] = ob
    stats.append({"name": name, "page": page, "purpose": purpose, "params": params, "rows": rows,
                  "size_m": [round(hi.x - lo.x, 2), round(hi.y - lo.y, 2), round(hi.z - lo.z, 2)],
                  "bounds_min": [round(v, 3) for v in lo], "bounds_max": [round(v, 3) for v in hi],
                  "tris": mb.tris(), "verts": len(mb.v),
                  "materials": [mm.name for mm in ob.data.materials]})
print(f"built {len(pieces)} pieces, {sum(s['tris'] for s in stats)} triangles")
_on_sheets = [s for rows in PAGES.values() for row in rows for s in row]
_missing = sorted(set(pieces) - set(_on_sheets))
_unknown = sorted(set(_on_sheets) - set(pieces))
if _missing or _unknown or len(_on_sheets) != len(set(_on_sheets)):
    raise SystemExit(f"kit sheet pages out of step with the kit: missing {_missing}, unknown {_unknown}")

# ============================================================================ helpers for sheets and scenes
_human_mat = plain_material("REF_Human", (0.55, 0.60, 0.70), 0.6)
_ground_mat = plain_material("REF_Ground", (0.82, 0.82, 0.80), 0.9)


def human(coll, loc, rot_z=0.0, name="REF_Human_1m8"):
    """A plain 1.8 m figure for scale (not part of the kit)."""
    mb = MB()
    c = (0.55, 0.60, 0.70)
    s = "REF_Human"
    for sx in (-1, 1):
        box_at(mb, s, c, (sx * 0.1, 0.03, 0.035), (0.1, 0.26, 0.07), ch=0.02)
        rod(mb, s, c, (sx * 0.1, 0, 0.07), (sx * 0.1, 0, 0.5), 0.055, n=8, r2=0.06)
        rod(mb, s, c, (sx * 0.1, 0, 0.5), (sx * 0.11, 0, 0.94), 0.065, n=8, r2=0.08)
        rod(mb, s, c, (sx * 0.2, 0, 1.47), (sx * 0.25, 0.02, 1.17), 0.045, n=8)
        rod(mb, s, c, (sx * 0.25, 0.02, 1.17), (sx * 0.27, -0.03, 0.9), 0.04, n=8, r2=0.035)
    box_at(mb, s, c, (0, 0, 1.0), (0.34, 0.2, 0.2), ch=0.05)
    box_at(mb, s, c, (0, 0, 1.3), (0.4, 0.22, 0.46), ch=0.07)
    rod(mb, s, c, (0, 0, 1.52), (0, 0, 1.6), 0.05, n=8)
    ellipsoid(mb, s, c, (0, -0.005, 1.685), (0.085, 0.1, 0.115), seg=12, rings=7)
    ob = mb.build(name, coll)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    return ob


def ground(coll, x0, x1, y0, y1, name="REF_Ground", step=1.0):
    """A 1 m checker floor so sizes read at a glance."""
    mb = MB()
    nx, ny = int(math.ceil((x1 - x0) / step)), int(math.ceil((y1 - y0) / step))
    verts, faces = [], []
    for i in range(nx):
        for j in range(ny):
            k = len(verts)
            xa, ya = x0 + i * step, y0 + j * step
            verts += [(xa, ya, 0), (xa + step, ya, 0), (xa + step, ya + step, 0), (xa, ya + step, 0)]
            faces.append([k, k + 1, k + 2, k + 3])
    mb.add(verts, faces, "REF_Ground", lambda k, c: (0.86, 0.86, 0.84) if ((k // ny) + (k % ny)) % 2 else (0.76, 0.77, 0.76))
    return mb.build(name, coll)


def fit_ortho(name, objs, az=20.0, el=28.0, aspect=16 / 9, margin=1.08, extra=()):
    """An orthographic camera that frames all objs from azimuth az (from -Y toward -X) and
    elevation el, in degrees."""
    a, e = math.radians(az), math.radians(el)
    back = Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    fwd = -back
    right = Vector((math.cos(a), -math.sin(a), 0.0))
    up = right.cross(fwd).normalized()
    us, vs, ws = [], [], []
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box] + [Vector(e) for e in extra]
    for p in pts:
        us.append(p.dot(right))
        vs.append(p.dot(up))
        ws.append(p.dot(fwd))
    cu, cv, cw = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2, (min(ws) + max(ws)) / 2
    centre = right * cu + up * cv + fwd * cw
    scale = max(max(us) - min(us), (max(vs) - min(vs)) * aspect) * margin
    return camera(name, centre + back * 1500, centre, ortho_scale=scale)


placements = []


def inst(short, loc, rot=(0, 0, 0), coll=None, scene="", scale=(1, 1, 1)):
    """Place one more copy of a kit piece (a linked duplicate: same mesh, new transform).
    scale is only used to stretch a hung string a few percent so both ends meet their anchors."""
    src = pieces[short]
    ob = bpy.data.objects.new(f"{scene}__{short}", src.data)
    coll.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(r) for r in rot)
    ob.scale = scale
    placements.append({"scene": scene, "piece": src.name, "location_m": [round(v, 3) for v in loc],
                       "rotation_deg": [round(v, 2) for v in rot], "scale": [round(v, 4) for v in scale]})
    return ob


# ============================================================================ kit sheets
SHEET_GAP = 0.8
sheet_cams, sheet_colls, sheet_labels = {}, {}, {}


def local_bounds(ob):
    vs = ob.data.vertices
    return (Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs))),
            Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs))))


for pi, (page, rows) in enumerate(PAGES.items()):
    base = Vector((0.0, 400.0 + pi * 300.0, 0.0))
    el = SHEET_EL.get(page, 30)
    aux = collection(f"SHEET_{page}")
    sheet_colls[page] = [aux.name]
    sheet_labels[page] = []
    y = 0.0
    xmax = 0.0
    objs = []
    prev_depth = None
    for row in rows:
        bnds = {s: local_bounds(pieces[s]) for s in row}
        depth = max(hi.y - lo.y for lo, hi in bnds.values())
        height = max(hi.z + SHEET_Z.get(s, -lo.z) for s, (lo, hi) in bnds.items())  # visible height above the sheet floor
        if prev_depth is not None:
            # a front row must not cover the row behind it at this camera elevation
            y -= prev_depth / 2 + depth / 2 + SHEET_GAP + 0.85 * height / math.tan(math.radians(el)) + 0.6
        x = 0.0
        for s in row:
            ob = pieces[s]
            lo, hi = bnds[s]
            gap = max(SHEET_GAP, 0.12 * (hi.x - lo.x)) if page != "bridges_long" else 3.0
            z = SHEET_Z.get(s, -lo.z)
            ob.location = base + Vector((x - lo.x, y - (lo.y + hi.y) / 2, z))
            sheet_labels[page].append((s, base + Vector((x + (hi.x - lo.x) / 2, y - depth / 2 - 0.15, max(0.0, z + lo.z)))))
            objs.append(ob)
            sheet_colls[page].append(ob.users_collection[0].name)
            x += (hi.x - lo.x) + gap
        xmax = max(xmax, x)
        prev_depth = depth
    hu = human(aux, base + Vector((-1.2, -0.3, 0)), 20, name=f"REF_Human_1m8_{page}")
    sheet_labels[page].append(("1.8 m figure", base + Vector((-1.2, -0.6, 0))))
    ground(aux, base.x - 3, base.x + xmax + 2, base.y + y - (30 if page == "bridges" else 4), base.y + 8, name=f"REF_Ground_{page}")
    bpy.context.view_layer.update()  # refresh matrix_world after moving pieces, before framing
    lab_pts = [p - Vector((0, 0.9 if page != "bridges_long" else 6.0, 0)) for _, p in sheet_labels[page]]
    sheet_cams[page] = fit_ortho(f"cam_sheet_{page}", objs + [hu], az=20, el=el, margin=1.1, extra=lab_pts)


def overlay_labels(png, cam, items, title, sub=None):
    """Write each piece's name under it on the rendered sheet (crisp 2D text, not 3D type)."""
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(png).convert("RGB")
    W, H = im.size
    dr = ImageDraw.Draw(im, "RGBA")
    fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    fs = max(9, int(W / 80))
    font = ImageFont.truetype(fp, fs) if os.path.exists(fp) else ImageFont.load_default()
    tfont = ImageFont.truetype(fp, int(fs * 1.5)) if os.path.exists(fp) else font
    boxes = []
    for text_, p in items:
        u = world_to_camera_view(sc, cam, p)
        cx, cy = u.x * W, (1 - u.y) * H + 4
        t = text_.replace("KIT_TOWN_", "")
        tw, th = dr.textbbox((0, 0), t, font=font)[2:]
        bx = [cx - tw / 2 - 3, cy, cx + tw / 2 + 3, cy + th + 3]
        for _ in range(6):  # nudge down past labels already placed
            if any(not (bx[2] < b[0] or bx[0] > b[2] or bx[3] < b[1] or bx[1] > b[3]) for b in boxes):
                bx[1] += th + 4
                bx[3] += th + 4
        boxes.append(bx)
        dr.rectangle(bx, fill=(255, 255, 255, 200))
        dr.text((bx[0] + 3, bx[1] + 1), t, fill=(20, 20, 24), font=font)
    dr.rectangle([0, 0, W, int(fs * 2.4)], fill=(30, 34, 40, 220))
    dr.text((10, int(fs * 0.4)), title, fill=(255, 255, 255), font=tfont)
    if sub:
        sw_ = dr.textbbox((0, 0), sub, font=font)[2]
        dr.rectangle([0, H - int(fs * 2.0), sw_ + 20, H], fill=(30, 34, 40, 200))
        dr.text((10, H - int(fs * 1.6)), sub, fill=(255, 255, 255), font=font)
    im.save(png)


VIG_TITLES = {
    "town_vig_house_01_from_skiff": ("Neela's house from a skiff in the harbour",
                                     "floor 3 m, breakfast deck 0.4 m (feet in the sea), landing 0.35 m; the first king's elbow behind; built only from kit pieces"),
    "town_vig_house_02_high": ("Neela's house and the next house east, from above", "rope bridge hung with washing; lanterns going up for the festival"),
    "town_vig_house_03_stilts_no_water": ("The stilts with the sea hidden", "braced frames and pipe stilts down to the drowned roofs 11 m below"),
    "town_vig_house_04_on_the_deck": ("On the breakfast deck", "the net hatch, the battered table, the ladder up to the porch and the blue door"),
    "town_vig_market_01_from_water": ("The market's water steps from a boat", "steps cut into the stone, mooring rings on the cheeks, bunting over the top"),
    "town_vig_market_02_high": ("A corner of the market in the cupped hand", "stalls packed along the walkway, lantern strings, the divers' awning by the steps"),
    "town_vig_market_03_eye_level": ("Walking into the market", "eye level, 1.65 m"),
    "town_vig_house_cycles": ("Neela's house, golden morning (Cycles, 16 samples)", "placeholder materials; the sea is see-through so the stilts read"),
}


def title_vignette(png):
    key = os.path.splitext(os.path.basename(png))[0]
    t, sub = VIG_TITLES.get(key, (key, None))
    overlay_labels(png, None, [], "Five Hearts - Jaladhi town kit - " + t, sub)


# ============================================================================ vignette 1: Neela's house
HX, HY = NEELA_HOUSE
F, DK = NEELA_FLOOR_Z, NEELA_DECK_Z
DROWNED_ROOF_Z = -11.0           # jaladhi-layout.md: the stilts go down to drowned rooftops about 11 m below
WALL_TOP = F + P.WALL_H
VH = collection("VIG_NeelaHouse")
CH = collection("CTX_NeelaHouse")
CWH = collection("CTX_Water_House")
_stone_ctx = plain_material("CTX_KingStone", STONE, 0.9)
_water_ctx = plain_material("CTX_Water", (0.10, 0.52, 0.54), 0.05, alpha=0.65)
_water_ctx.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.7


def H(x, y, z, rot=(0, 0, 0), short=None, scale=(1, 1, 1)):
    return inst(short, (HX + x, HY + y, z), rot, VH, "NeelaHouse", scale)


# floor (room + porch + east walkway) on two braced frames
FLOOR_C = (0.6, -0.4)
H(FLOOR_C[0], FLOOR_C[1], F, short="Deck_Floor7x5")
for by in (-2.3, 2.3):
    H(FLOOR_C[0], FLOOR_C[1] + by, F - P.DECK_DEPTH - 13.7, short="StiltFrame_TimberW7H13m7")
# walls: front (south, door), back (north), west, east; 2 m panels on the 6 x 4 grid
for x, s in ((-2, "WallPanel_WindowA"), (0, "WallPanel_DoorA"), (2, "WallPanel_PlankVertA")):
    H(x, -2.0, F, (0, 0, 0), s)
for x, s in ((-2, "WallPanel_SheetA"), (0, "WallPanel_PortholeA"), (2, "WallPanel_PlankHorizA")):
    H(x, 2.0, F, (0, 0, 180), s)
for y, s in ((-1, "WallPanel_SheetB"), (1, "WallPanel_PlankVertB")):
    H(-3.0, y, F, (0, 0, -90), s)
for y, s in ((-1, "WallPanel_SalvageA"), (1, "WallPanel_WindowA")):
    H(3.0, y, F, (0, 0, 90), s)
for x in (-3, 3):
    for y in (-2, 2):
        H(x, y, F, short="CornerPost_2m4")
H(-0.44, -2.015, F + 0.025, (0, 0, 32), "Door_PlankBlue")          # the blue door, ajar inward
for x in (-2.9, 2.9):
    H(x, -2.85, F, short="Post_Timber2m4")                          # porch posts under the roof's front plate
H(0, 0, WALL_TOP, short="Roof_ShedNeela")
ROOF_TOP = lambda y: WALL_TOP + 0.1 + (y + 2.85) * math.tan(math.radians(6)) + 0.176  # noqa: E731  sheet surface (roof_shed)
H(1.0, 0.5, ROOF_TOP(0.5), (6, 0, 20), "Bucket_Tin")                 # Varun's bucket on the roof
H(1.6, -2.93, F, (0, 0, 0), "Railing_Plank2m")                     # porch rail along the front edge, east of the ladder
H(4.28, 0.9, F, (0, 0, 90), "Railing_Rope2m")                       # walkway rail, clear of the roof ladder
# the breakfast deck, a hand's height above the water (NEELA_DECK_Z), so they eat with feet in the sea
H(0, -4.45, DK, short="Deck_Hatch6x3")
for by in (-1.25, 1.25):
    H(0, -4.45 + by, DK - P.DECK_DEPTH - 11.7, short="StiltFrame_CableW6H11m7")
if DK > 0.5:  # a step down to the sea only if the deck sits higher than a hand's height
    H(1.2, -5.97, DK, short="SeaStep_3m")
H(-3.0, -4.45, DK, (0, 0, -90), "Railing_Rope2m")
H(0.9, -5.2, DK, (0, 0, 8), "Table_Breakfast")
H(2.3, -3.4, DK, (0, 0, -15), "Crate_Slat")
H(-1.0, -3.4, DK, (0, 0, 0), "RopeCoil_Flat")
# ladders: deck to porch, walkway to roof, landing to deck
H(-2.2, -3.45, DK, (-14, 0, 0), "Ladder_Timber2m4")
H(4.04, -0.6, F, (0, -8, 0), "Ladder_Timber3m6")
if DK - 0.35 > 0.4:  # landing to deck: only needed when the deck stands well above the landing
    H(3.36, -4.8, 0.35, (0, -12, 0), "Ladder_Timber1m5")
# the landing just above the water, where the skiff ties up
H(4.1, -4.8, 0.35, short="Deck_Landing2x1")
for x in (3.3, 4.9):
    for y in (-0.45, 0.45):
        H(x, -4.8 + y, 0.35 - P.DECK_DEPTH - 12.0, short="StiltPost_Pipe12m")
H(4.85, -5.35, 0.35, short="MooringPost_Timber")
# the next house east, over a rope bridge hung with washing
NX_ = 14.3
H(NX_, 0.5, F, short="Deck_4x4")
for x in (-1.8, 1.8):
    for y in (-1.75, 1.75):
        H(NX_ + x, 0.5 + y, F - P.DECK_DEPTH - 14.0, short="StiltPost_Timber14m")
for x, s in ((-1, "WallPanel_DoorA"), (1, "WallPanel_SheetB")):
    H(NX_ + x, -1.5, F, (0, 0, 0), s)
for x, s in ((-1, "WallPanel_SalvageA"), (1, "WallPanel_PlankHorizA")):
    H(NX_ + x, 2.5, F, (0, 0, 180), s)
for y, s in ((-0.5, "WallPanel_PlankVertA"), (1.5, "WallPanel_WindowA")):
    H(NX_ - 2.0, y, F, (0, 0, -90), s)
for y, s in ((-0.5, "WallPanel_PortholeA"), (1.5, "WallPanel_SheetA")):
    H(NX_ + 2.0, y, F, (0, 0, 90), s)
for x in (-2, 2):
    for y in (-1.5, 2.5):
        H(NX_ + x, y, F, short="CornerPost_2m4")
H(NX_ - 1.4, -1.515, F + 0.025, (0, 0, -20), "Door_Hatch")
H(NX_, 0.5, WALL_TOP, short="Roof_Vault5x5")
H(NX_ - 1.0, -2.5, F, short="Deck_2x2")                            # the neighbour's porch
for x in (-0.8, 0.8):
    for y in (-0.75, 0.75):
        H(NX_ - 1.0 + x, -2.5 + y, F - P.DECK_DEPTH - 14.0, short="StiltPost_Timber14m")
H(4.3, -2.5, F, short="RopeBridge_Washing8m")
# festival lanterns going up for tomorrow: along the porch eave, tied to the roof's front fascia,
# and along the rope bridge's hand rope from end post to end post (8.3 m apart)
H(-2.0, -3.34, WALL_TOP + 0.1, short="LanternString_4m")
H(4.15, -3.07, F + 1.22, short="LanternString_8m", scale=(8.3 / 8.0, 1, 1))
H(NX_ - 1.0, -2.0, F, (0, 0, 0), "NetPile_Heap")


def king_arm(coll):
    """Context only: the first king's left arm, from jaladhi_layout.py (shoulder, elbow, wrist)."""
    mb = MB()
    sh, el, wr = (205, 30, SHOULDER_Z), (232, 4, 1), (214, -30, 14)

    def col(k, c):
        return vary(STONE_WET if c.z < 0.6 else STONE, random.Random(k), 0.05)
    rod(mb, "CTX_KingStone", STONE, sh, el, 11.0, n=28, r2=9.0, caps=False)
    rod(mb, "CTX_KingStone", STONE, el, wr, 9.0, n=28, r2=7.0, caps=False)
    ellipsoid(mb, "CTX_KingStone", STONE, el, (9.6, 9.6, 9.6), seg=28, rings=14)
    mb.build("CTX_KingArm", coll)


king_arm(CH)
mb = MB()
rough_box(mb, "CTX_KingStone", (0.18, 0.30, 0.30), (34, 20, 3), T(HX + 6, HY - 2, DROWNED_ROOF_Z - 1.5), div=(8, 5, 1), amp=0.3, seed=4)
mb.build("CTX_DrownedRoof", CH)
mb = MB()
mb.add([(HX - 60, HY - 60, 0), (HX + 60, HY - 60, 0), (HX + 60, HY + 60, 0), (HX - 60, HY + 60, 0)], [[0, 1, 2, 3]], "CTX_Water", (0.12, 0.55, 0.56))
mb.build("CTX_Water_House", CWH)
for i, (x, y, rz) in enumerate(((0.8, -6.6, 0), (2.4, -0.6, 0), (-1.6, -4.9, 0))):
    human(CH, (HX + x, HY + y, (F if i == 1 else DK)), [200, 250, 160][i], name=f"REF_Human_house{i}")

# ============================================================================ vignette 2: a corner of the market
MX0, MY0 = 40.0, -86.0           # near the market wrist (jaladhi_constants MARKET_WRIST), not placed exactly
MF = MARKET_FLOOR_Z
VM = collection("VIG_MarketCorner")
CM = collection("CTX_MarketCorner")
CWM = collection("CTX_Water_Market")


def Mk(x, y, z=MF, rot=(0, 0, 0), short=None, scale=(1, 1, 1)):
    return inst(short, (MX0 + x, MY0 + y, z), rot, VM, "MarketCorner", scale)


# the steps cut into the edge of the hand, down to the water (north), with bunting over the top
Mk(0, -3.49, -0.6, (0, 0, 180), "WaterSteps_Wide3m6")
Mk(-3.2, -0.7, MF, (0, 0, 30), "Bollard_StoneRoped")
Mk(3.2, -0.7, MF, (0, 0, -10), "Bollard_Stone")
for x in (-5.0, 5.0):
    Mk(x, -1.1, MF, short="Post_Timber3m")
Mk(-5.0, -1.1, MF + 2.95, (0, 0, 0), "Bunting_Fish10m")
# stalls packed along the walkway from the steps into the market, and a second row behind
for x, y, rz, s in ((-3.9, -8.7, 90, "Stall_AwningA"), (-4.2, -12.3, 90, "Stall_CanopyC"), (-3.9, -15.9, 90, "Stall_AwningA"),
                    (4.0, -8.9, -90, "Stall_SalvageD"), (4.3, -12.4, -90, "Stall_LeanToB"), (4.0, -15.9, -90, "Stall_AwningA"),
                    (-8.4, -9.0, -90, "Stall_CanopyC"), (-8.1, -13.0, -90, "Stall_LeanToB"), (8.3, -10.6, 90, "Stall_CanopyC"),
                    (0.0, -18.9, 0, "Stall_SalvageD")):
    Mk(x, y, MF, (0, 0, rz), s)
Mk(-7.4, -3.3, MF, (0, 0, 0), "Awning_Ridge")                      # the divers' table
Mk(-7.4, -2.7, MF, (0, 0, 0), "Bench_Plank")
Mk(-7.4, -4.0, MF, (0, 0, 180), "Bench_Plank")
Mk(-7.4, -3.35, MF, (0, 0, 0), "Crate_Lidded")
Mk(-9.2, -2.4, MF, (0, 0, 25), "NetPile_Heap")
Mk(7.0, -3.4, MF, (0, 0, 5), "NetRack_AFrame")
Mk(-1.6, -5.6, MF, (0, 0, 0), "LanternStack_Basket")               # kids folding lanterns for tomorrow
Mk(1.3, -6.1, MF, (0, 0, 40), "LanternStack_Basket")
Mk(-2.4, -10.6, MF, (0, 0, 10), "Crate_Slat")
Mk(-2.4, -10.6, MF + 0.35, (0, 0, -6), "Crate_Slat")
Mk(2.5, -11.0, MF, (0, 0, 0), "Barrel_Wood")
Mk(2.4, -14.0, MF, (0, 0, 0), "Barrel_Drum")
Mk(-2.6, -14.2, MF, (0, 0, 30), "Sack_Jute")
Mk(-2.3, -14.7, MF, (0, 0, -20), "Sack_Jute")
Mk(2.6, -6.8, MF, (0, 0, 70), "Crate_Lidded")
Mk(6.2, -7.0, MF, (0, 0, 0), "Barrel_Drum")
# lantern poles each side of the walkway, strings along it and across it
for x in (-1.9, 1.9):
    for y in (-6.0, -14.0):
        Mk(x, y, MF, short="Post_Timber3m")
    Mk(x, -6.0, MF + 2.95, (0, 0, -90), "LanternString_8m")
for y in (-6.0, -14.0):
    Mk(-1.9, y, MF + 2.92, (0, 0, 0), "LanternString_4m", scale=(3.8 / 4.0, 1, 1))
# context: the stone floor of the cupped hand (with a notch for the steps), a curling finger, the sea
mb = MB()
rng_ctx = random.Random(9)
for (x0, x1, y0, y1) in ((-12, -2.5, -21, 0), (2.5, 11, -21, 0), (-2.5, 2.5, -21, -6.99)):
    rough_box(mb, "CTX_KingStone", lambda k, c: vary(STONE, rng_ctx, 0.04) if c.z > 0 else vary(STONE_WET, rng_ctx, 0.05),
              (x1 - x0, y1 - y0, MF + 2.0), T(MX0 + (x0 + x1) / 2, MY0 + (y0 + y1) / 2, (MF - 2.0) / 2),
              div=(max(2, int((x1 - x0) / 1.5)), max(2, int((y1 - y0) / 1.5)), 2), amp=0.04, seed=int(x0 * 7) % 97)
mb.build("CTX_MarketFloor", CM)
mb = MB()
rod(mb, "CTX_KingStone", STONE, (MX0 + 15.5, MY0 - 22, -1), (MX0 + 15, MY0 - 10, 10), 4.0, n=24, r2=3.6, caps=False)
rod(mb, "CTX_KingStone", STONE, (MX0 + 15, MY0 - 10, 10), (MX0 + 13.5, MY0 - 6, 17), 3.6, n=24, r2=3.2, caps=False)
ellipsoid(mb, "CTX_KingStone", STONE, (MX0 + 15, MY0 - 10, 10), (3.9, 3.9, 3.9), seg=24, rings=12)
ellipsoid(mb, "CTX_KingStone", STONE, (MX0 + 13.5, MY0 - 6, 17), (3.3, 3.3, 3.6), seg=24, rings=12)
mb.build("CTX_MarketFinger", CM)
mb = MB()
mb.add([(MX0 - 60, MY0 - 30, 0), (MX0 + 60, MY0 - 30, 0), (MX0 + 60, MY0 + 60, 0), (MX0 - 60, MY0 + 60, 0)], [[0, 1, 2, 3]], "CTX_Water", (0.12, 0.55, 0.56))
mb.build("CTX_Water_Market", CWM)
for i, (x, y, z, rz) in enumerate(((0.4, -7.6, MF, 160), (-2.4, -10.2, MF, 250), (2.2, -12.8, MF, 100), (0.9, -2.55, -0.6 + 8 * 0.2, 180))):
    human(CM, (MX0 + x, MY0 + y, z), rz, name=f"REF_Human_market{i}")

# ============================================================================ render settings
sc = bpy.context.scene
world = bpy.data.worlds.new("wb_world")
sc.world = world


def workbench(bg=(0.80, 0.84, 0.88)):
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.studio_light = "outdoor.sl"   # camera-space; reads best of the built-in studio lights
    sh.color_type = "VERTEX"
    sh.show_shadows = True
    sh.shadow_intensity = 0.45
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.cavity_ridge_factor = 0.6
    sh.cavity_valley_factor = 0.8
    sh.show_specular_highlight = True
    sc.display.light_direction = (0.45, -0.55, 0.7)
    sc.display.render_aa = "8"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.15
    lt = os.environ.get("FH_LIGHT")  # for tuning: "studio.sl:120:0.3" = light, world-space rotation, exposure
    if lt:
        nm, rot, ex = lt.split(":")
        sh.studio_light = nm
        if rot != "cam":
            sh.use_world_space_lighting = True
            sh.studiolight_rotate_z = math.radians(float(rot))
        sc.view_settings.exposure = float(ex)
    world.color = lin(bg)


W_, H_ = (640, 360) if FAST else (960, 540)
rendered = []


def wb_render(cam, name, show):
    if ONLY and ONLY not in name:
        return
    p = render(cam, f"{SUB}/{name}", W_, H_, engine="BLENDER_WORKBENCH", show_only=show)
    rendered.append(p)
    if name.startswith("town_vig"):
        title_vignette(p)


if not arg("--no-render"):
    workbench((0.90, 0.90, 0.89))
    for i, page in enumerate(PAGES):
        nm = f"town_kit_sheet_{i + 1:02d}_{page}"
        wb_render(sheet_cams[page], nm, sheet_colls[page])
        if rendered and rendered[-1].endswith(nm + ".png"):
            overlay_labels(rendered[-1], sheet_cams[page], sheet_labels[page],
                           f"Five Hearts - Jaladhi town kit - {page.replace('_', ' ')} (1 m checker, 1.8 m figure)")
    workbench((0.78, 0.86, 0.92))
    house_show = [VH.name, CH.name, CWH.name]
    wb_render(camera("cam_house_harbour", (HX + 10, HY - 15.5, 1.7), (HX + 2.0, HY - 2.5, 3.2), lens=24), "town_vig_house_01_from_skiff", house_show)
    wb_render(camera("cam_house_high", (HX - 13, HY - 17, 11.5), (HX + 4.5, HY - 1.5, 2.6), lens=27), "town_vig_house_02_high", house_show)
    wb_render(camera("cam_house_deck", (HX + 2.6, HY - 7.6, 2.3), (HX - 0.6, HY - 2.6, 2.7), lens=22), "town_vig_house_04_on_the_deck", house_show)
    wb_render(camera("cam_house_stilts", (HX + 30, HY - 16, -2.0), (HX + 5, HY - 1, -3.5), lens=28), "town_vig_house_03_stilts_no_water", [VH.name, CH.name])
    market_show = [VM.name, CM.name, CWM.name]
    wb_render(camera("cam_market_water", (MX0 + 3.0, MY0 + 12, 3.4), (MX0 - 0.5, MY0 - 9, 4.4), lens=26), "town_vig_market_01_from_water", market_show)
    wb_render(camera("cam_market_stalls", (MX0 + 0.3, MY0 - 5.0, MF + 1.65), (MX0 - 1.0, MY0 - 13, MF + 1.6), lens=24), "town_vig_market_03_eye_level", market_show)
    wb_render(camera("cam_market_high", (MX0 - 15, MY0 + 8, 15), (MX0 + 0.5, MY0 - 8.5, 3.4), lens=28), "town_vig_market_02_high", market_show)

# ============================================================================ stats, placements, FBX, .blend
od = out_dir(SUB)
with open(os.path.join(od, "town_kit_stats.json"), "w") as f:
    json.dump({"pieces": stats, "total_tris": sum(s["tris"] for s in stats)}, f, indent=1)
with open(os.path.join(od, "town_kit_vignettes.json"), "w") as f:
    json.dump({"units": "metres, Z up, +Y north; rotation XYZ degrees; world positions on Jaladhi", "placements": placements}, f, indent=1)
with open(os.path.join(od, "town_kit_stats.md"), "w") as f:  # tables for Docs/build/kit-town.md
    for page in dict.fromkeys(s_["page"] for s_ in stats):
        f.write(f"\n### {page}\n\n| Piece | What it is for | Parameters | Size x, y, z (m) | Tris |\n| --- | --- | --- | --- | --- |\n")
        for s_ in stats:
            if s_["page"] == page:
                sz = s_["size_m"]
                f.write(f"| `{s_['name'].replace('KIT_TOWN_', '')}` | {s_['purpose']} | {s_['params']} | "
                        f"{sz[0]:g} x {sz[1]:g} x {sz[2]:g} | {s_['tris']:,} |\n")

if not FAST and not ONLY and not arg("--no-export"):
    fbx_dir = os.path.join(od, "fbx")
    os.makedirs(fbx_dir, exist_ok=True)
    for short, ob in pieces.items():
        keep = ob.location.copy()
        ob.location = (0, 0, 0)  # Unreal bakes the object's transform into the mesh: export at the pivot
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(fbx_dir, ob.name + ".fbx"), use_selection=True,
                                 apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                                 axis_forward="-Y", axis_up="Z", object_types={"MESH"},
                                 mesh_smooth_type="FACE", colors_type="SRGB", add_leaf_bones=False, bake_anim=False)
        ob.location = keep
    print("exported", len(pieces), "FBX files to", fbx_dir)
    save_blend(f"{SUB}/town_kit")

if arg("--cycles") and not FAST:
    # one golden-morning look at the house; the water is see-through so the stilts read
    sun_and_sky(elevation_deg=16, azimuth_deg=115)
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    sc.view_settings.exposure = -1.1
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2
    cam = camera("cam_house_cycles", (HX + 16, HY - 21, 2.2), (HX + 3.5, HY - 1.5, 3.4), lens=26)
    p = render(cam, f"{SUB}/town_vig_house_cycles", 960, 540, samples=16, engine="CYCLES", show_only=[VH.name, CH.name, CWH.name])
    title_vignette(p)
    rendered.append(p)

if rendered and not ONLY:  # every sheet and view on one page (titles are already on the images)
    contact_sheet(rendered, os.path.join(od, "town_kit_contact.png"), cols=3, label=False)
print("done")

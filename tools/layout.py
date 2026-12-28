"""Draw and check the map layout.

Run from the project folder:  py tools/layout.py

Every size and position lives in this file. The script checks the layout, then redraws
docs/sunnyvale-map.svg and the generated parts of docs/LAYOUT.md. Add "3d" to rebuild
docs/sunnyvale-3d.html as well.

Sizes are Radiant units (1 unit = 1 inch). X runs west to east, Y runs south to north,
and (0, 0) is on the lane in front of Julian's trailer.
"""
import random
import re
import sys
from collections import deque, namedtuple
from math import cos, hypot, pi, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "sunnyvale-map.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"
WALK_FILE = ROOT / "docs" / "sunnyvale-3d.html"
WALK_TEMPLATE = ROOT / "tools" / "walk.html"

Zone = namedtuple("Zone", "key name colour ground")
Box = namedtuple("Box", "name x1 y1 x2 y2 height kind turn", defaults=(0,))  # turn: the way it faces, or how far it is turned
Door = namedtuple("Door", "n a b cost x1 y1 x2 y2 only", defaults=("",))  # only: the one area it can be bought from
Spot = namedtuple("Spot", "name x y how where")
Route = namedtuple("Route", "key name zone closed points")
Item = namedtuple("Item", "name kind zone x y yaw")
Shed = namedtuple("Shed", "name x1 y1 x2 y2 door at paint")  # door: the side it is on. at: where along that side it starts
Yard = namedtuple("Yard", "x1 y1 x2 y2 back theme wall")  # a solid strip of clutter. back: the side the wall or fence is on. wall: the trailer, or the zone whose fence it is
Gun = namedtuple("Gun", "name kind piece cost zone x y yaw where")

# --- The layout ---------------------------------------------------------------------------

FLOOR = 48  # trailer floors and Julian's deck sit this far above the ground
CEILING, ROOF = 160, 168
WALL = 8

# Ground players can walk on, one list per zone. Zones only touch at doors.
ZONES = [
    Zone("start_zone", "Julian's", "#ffe9b8", [
        (-256, -384, 256, 832),      # lane and T-junction
        (-1216, 448, -256, 832),     # entrance road, near half
        (-1216, -384, -256, 128),    # Julian's lot
        (-1024, -448, -256, -384),   # back of the lot, along Jacob's
        (256, 256, 640, 576),        # yard across the lane
    ]),
    Zone("row_zone", "Trailer Row", "#d5efc4", [
        (-256, -1792, 256, -448),    # lane
        (256, -768, 1024, -448),     # gaps between the lake-side trailers
        (256, -1280, 1024, -960),
        (256, -1792, 1024, -1472),
        (1024, -1792, 1472, 256),    # path by the lake
        (640, -256, 1024, 64),       # yard behind Tyrone's
        (-1280, -960, -256, -640),   # either side of J-Roc's
        (-1280, -1472, -256, -1152),
        (-1280, -1472, -1024, -640), # behind J-Roc's
    ]),
    Zone("gate_zone", "Front Gate", "#fbd9b5", [
        (-2432, 448, -1280, 1472),
    ]),
    Zone("field_zone", "Bubbles' Field", "#bfe3a0", [
        (-2432, -1792, -1344, -320),
        (-1536, -320, -1280, 384),   # path down from the entrance road
    ]),
    Zone("office_zone", "Supervisor's Office", "#d9e4f5", [
        (-256, 896, 256, 1856),      # lane
        (-1216, 1152, -256, 1472),   # yard between the salon and the office
        (-1216, 1664, -256, 1856),   # behind the office
        (-1216, 1856, 768, 2560),    # end of the lane
    ]),
    Zone("docks_zone", "The Docks", "#c8e8ee", [
        (320, 1280, 1024, 1600),
        (1024, 320, 1536, 1856),     # shore
        (1536, 640, 1728, 1856),     # the point
        (640, 768, 1024, 1088),      # yard behind Marguerite's
        (1728, 1344, 2240, 1472),    # dock
    ]),
    Zone("dump_zone", "The Dump", "#e4dccb", [
        (-2048, -2880, 1024, -1856),
    ]),
    Zone("still_zone", "Lahey's Still", "#e6d3ee", [
        (1088, -2880, 2112, -2048),
        (1216, -2048, 1408, -1856),  # way out to the lake path
    ]),
    Zone("camp_zone", "The Campground", "#cfe0b4", [
        (-2432, 1536, -1280, 2560),
    ]),
]

DOORS = [
    Door(1, "start_zone", "row_zone", 750, -256, -448, 256, -384),
    Door(2, "start_zone", "office_zone", 750, -256, 832, 256, 896),
    Door(3, "start_zone", "gate_zone", 750, -1280, 448, -1216, 832),
    Door(4, "gate_zone", "field_zone", 1000, -1536, 384, -1280, 448),
    Door(5, "row_zone", "field_zone", 1000, -1344, -960, -1280, -640),
    Door(6, "row_zone", "dump_zone", 1000, -256, -1856, 256, -1792),
    Door(7, "field_zone", "dump_zone", 1000, -1856, -1856, -1600, -1792),
    Door(8, "office_zone", "docks_zone", 1000, 256, 1280, 320, 1600),
    Door(9, "docks_zone", "row_zone", 1000, 1024, 256, 1472, 320),
    Door(10, "gate_zone", "office_zone", 1000, -1280, 1152, -1216, 1472),
    Door(11, "dump_zone", "still_zone", 1250, 1024, -2560, 1088, -2368),
    Door(12, "gate_zone", "camp_zone", 1000, -2048, 1472, -1792, 1536),
    Door(13, "camp_zone", "office_zone", 1000, -1280, 2112, -1216, 2368),
    Door(14, "row_zone", "still_zone", 750, 1216, -1856, 1408, -1792, "still_zone"),
]

# Trailers: "open" ones can be entered.
TRAILERS = [
    Box("Julian's", -1024, 128, -256, 320, 168, "open"),
    Box("Julian's addition", -1216, -64, -1024, 320, 168, "open"),
    Box("Jacob's", -1024, -640, -256, -448, 168, "closed"),
    Box("J-Roc's", -1024, -1152, -256, -960, 168, "open"),
    Box("Donny's", -1024, -1664, -256, -1472, 168, "closed"),
    Box("Lucy and Sarah's", -1024, 960, -256, 1152, 168, "open"),
    Box("Lahey and Randy's", -1024, 1472, -256, 1664, 168, "open"),
    Box("Barb's", 256, 1600, 1024, 1792, 168, "closed"),
    Box("Marguerite's", 256, 1088, 1024, 1280, 168, "closed"),
    Box("Cory and Trevor's", 256, 576, 1024, 768, 168, "closed"),
    Box("Ray's old trailer", 256, 64, 1024, 256, 168, "burned"),
    Box("Tyrone's", 256, -448, 1024, -256, 168, "closed"),
    Box("Phil Collins'", 256, -960, 1024, -768, 168, "closed"),
    Box("Mrs. Peterson's", 256, -1472, 1024, -1280, 168, "closed"),
    Box("Sam Losco's", -1728, -320, -1536, 448, 168, "closed"),
    Box("For rent", -2112, -320, -1920, 448, 168, "closed"),
    Box("For rent too", -2496, -320, -2304, 448, 168, "closed"),
]

RAISED = [
    Box("Julian's deck", -1024, -64, -832, 128, FLOOR, "deck"),
    Box("Bar deck", -832, -64, -448, 128, FLOOR, "deck"),
    Box("Guest shed floor", -2184, -824, -1912, -616, 16, "deck"),
    Box("Mattress ring", -896, 2064, -640, 2320, FLOOR, "ring"),
]
# Steps climb six rises of 8 toward the side given. The top one is a landing as deep as whatever is left.
STEPS = [
    Box("Bar steps", -448, -32, -320, 64, FLOOR, "w"),
    Box("Julian's side steps", -960, -192, -832, -64, FLOOR, "n"),
    Box("J-Roc's front steps", -448, -960, -320, -832, FLOOR, "s"),
    Box("J-Roc's back steps", -960, -1280, -832, -1152, FLOOR, "n"),
    Box("Salon steps, lane end", -448, 1152, -320, 1280, FLOOR, "s"),
    Box("Salon steps, far end", -960, 1152, -832, 1280, FLOOR, "s"),
    Box("Office front steps", -704, 1344, -576, 1472, FLOOR, "n"),
    Box("Office back steps", -960, 1664, -832, 1792, FLOOR, "s"),
    Box("Ring steps, lane side", -640, 2144, -544, 2240, FLOOR, "w"),
    Box("Ring steps, far side", -992, 2144, -896, 2240, FLOOR, "e"),
]

PROPS = [
    Box("Ricky's car", -672, -304, -448, -208, 56, "sedan_sage"),
    Box("Tyrone's car", 160, -256, 256, -32, 66, "wagon_tan"),
    Box("Hockey net, west", -1152, 592, -1104, 688, 48, "net", 0),
    Box("Hockey net, east", -448, 592, -400, 688, 48, "net", 180),
    Box("Picnic table, yard", 448, 512, 576, 576, 32, "table"),
    Box("Phil's taxi", 160, -976, 256, -752, 63, "sedan_cab"),
    Box("Roc Pile van", -576, -1248, -368, -1152, 90, "van_brown"),
    Box("Picnic table, row", 512, -512, 640, -448, 32, "table"),
    Box("Boat on a trailer", 632, -1056, 888, -960, 70, "boat_red"),
    Box("Couch and fridge", 512, -1792, 704, -1728, 60, "couch"),
    Box("Rowboat", 1376, -1216, 1472, -992, 30, "rowboat"),
    Box("Picnic table, lake", 1344, -704, 1472, -640, 32, "table"),
    Box("Lumber pile", -896, -704, -704, -640, 40, "lumber"),
    Box("Old camper", -640, -1472, -416, -1368, 103, "camper_mint"),
    Box("Tires behind J-Roc's", -1280, -1120, -1216, -992, 40, "tires"),
    Box("Lahey's car", -2432, 600, -2208, 696, 56, "sedan_gold"),
    Box("Burger RV", -2112, 1056, -1664, 1232, 128, "burger"),
    Box("Picnic table, burger left", -2048, 960, -1920, 1024, 32, "table"),
    Box("Picnic table, burger right", -1856, 960, -1728, 1024, 32, "table"),
    Box("Grease drums", -1664, 1088, -1568, 1216, 40, "drums"),
    Box("Picnic table, gate east", -1408, 1408, -1280, 1472, 32, "table"),
    Box("Picnic table, gate west", -2432, 1408, -2304, 1472, 32, "table"),
    Box("Guest shed, west wall", -2192, -832, -2184, -608, 112, "boards"),
    Box("Guest shed, east wall", -1912, -832, -1904, -608, 112, "boards"),
    Box("Guest shed, front left", -2184, -832, -2096, -824, 112, "boards"),
    Box("Guest shed, front right", -2000, -832, -1912, -824, 112, "boards"),
    Box("Guest shed, back left", -2184, -616, -2008, -608, 112, "boards"),
    Box("Guest shed, back right", -1944, -616, -1912, -608, 112, "boards"),
    Box("Bunk bed", -2184, -656, -2104, -616, 76, "bunk"),
    Box("Shelves", -1936, -800, -1912, -704, 76, "shelves"),
    Box("Camp stove", -2184, -808, -2144, -752, 40, "stove"),
    Box("Shed number two", -1880, -832, -1784, -736, 104, "hut"),
    Box("Shed number three", -1880, -712, -1784, -616, 104, "hut"),
    Box("Bean fire", -2408, -560, -2360, -512, 24, "beans"),
    Box("Shopping carts", -2432, -1008, -2304, -912, 40, "carts"),
    Box("Tractor", -2432, -1264, -2336, -1120, 105, "tractor"),
    Box("Barb's flower bed", -224, 2016, 224, 2304, 24, "flowers"),
    Box("Barb's car", 160, 1600, 256, 1792, 53, "hatch_blue"),
    Box("Boat on the shore", 1272, 880, 1368, 1120, 53, "boat_green"),
    Box("Second boat", 1400, 928, 1496, 1168, 34, "upturned"),
    Box("Scrap cars", -2048, -2496, -1728, -2240, 110, "scrap"),
    Box("Junk pile", -704, -2496, -128, -2240, 150, "junk"),
    Box("Ray's sleeper cab", 312, -2448, 584, -2304, 168, "cab"),
    Box("Pump house", 1472, -2592, 1728, -2336, 136, "pump"),
    Box("Fuel tank", 1920, -2240, 2048, -2112, 88, "tank"),
    Box("Motorhome", -2024, 1984, -1680, 2112, 121, "rv_stripe"),
    Box("Tent", -2400, 2368, -2272, 2496, 72, "tent"),
    Box("Second tent", -1472, 2368, -1344, 2464, 72, "tent"),
    Box("Picnic table, camp", -2240, 1632, -2112, 1696, 32, "table"),
    Box("Camp fire", -2240, 2240, -2176, 2304, 24, "fire"),
    Box("Jacob's porch", -480, -448, -400, -400, FLOOR, "porch"),
    Box("Donny's porch", -376, -1472, -296, -1424, FLOOR, "porch"),
    Box("Phil Collins' porch", 560, -768, 640, -720, FLOOR, "porch"),
    Box("Mrs. Peterson's porch", 480, -1280, 560, -1232, FLOOR, "porch"),
    Box("Tyrone's porch", 896, -256, 976, -208, FLOOR, "porch"),
    Box("Barb's porch", 800, 1552, 880, 1600, FLOOR, "porch"),
    Box("Marguerite's porch", 864, 1280, 944, 1328, FLOOR, "porch"),
    Box("Sam Losco's porch", -1536, 200, -1488, 280, FLOOR, "porch"),
    *(Box(f"Power pole {n + 1}", 240, y, 256, y + 16, 320, "pole") for n, y in enumerate((-1656, -1264, -752, -24, 560, 1072, 1584))),
    Box("Sofa, start trailer", -776, 272, -640, 312, 36, "sofa"),
    Box("Kitchen, start trailer", -1016, 272, -904, 312, 40, "kitchen"),
    Box("Sofa, salon", -616, 968, -520, 1008, 36, "sofa"),
    Box("Desk, office", -608, 1616, -512, 1656, 36, "desk"),
    Box("Mixing desk, studio", -680, -1008, -584, -968, 36, "desk"),
    Box("Fridge, start trailer", -904, 272, -864, 312, 82, "fridge"),
    Box("Dresser, start trailer", -624, 136, -560, 160, 40, "dresser"),
    Box("Bed, start trailer", -320, 136, -264, 224, 48, "bed"),
    Box("Speakers, studio", -1016, -1016, -984, -968, 64, "speakers"),
    Box("Sofa, studio", -512, -1008, -416, -968, 36, "sofa"),
    Box("Bookcase, office", -320, 1632, -280, 1656, 48, "bookcase"),
    Box("Bookcase, salon", -1016, 1000, -992, 1040, 48, "bookcase"),
    Box("Drinks machine", -480, 1432, -440, 1472, 80, "vending"),
    # Yard clutter
    Box("Washing line, Julian's lot", -1200, -232, -1072, -216, 72, "laundry"),
    Box("Washing line, behind Tyrone's", 664, 24, 792, 40, 72, "laundry"),
    Box("Washing line, end of the lane", 352, 1872, 480, 1888, 72, "laundry"),
    Box("Paddling pool, Julian's lot", -1016, -440, -952, -376, 16, "pool"),
    Box("Paddling pool, by the lake", 912, -1240, 976, -1176, 16, "pool"),
    Box("Grill, Julian's lot", -1064, -360, -1040, -336, 40, "grill"),
    Box("Bar", -792, 64, -648, 128, 80, "bar"),
    Box("Weight bench", -552, 64, -464, 128, 80, "gym"),
    Box("Heavy bag", -1016, 72, -960, 128, 80, "bag"),
    Box("Grill, end of the lane", 624, 2488, 648, 2512, 40, "grill"),
    Box("Chairs, Julian's lot", -640, -440, -576, -400, 36, "chairs"),
    Box("Chairs, lake path", 1400, -320, 1464, -280, 36, "chairs"),
    Box("Chairs, shore", 1456, 480, 1520, 520, 36, "chairs"),
    Box("Chairs, camp fire", -2168, 2320, -2104, 2360, 36, "chairs"),
    Box("Chairs, office yard", -1200, 1424, -1136, 1464, 36, "chairs"),
    Box("Bins, entrance road", -448, 800, -400, 832, 40, "trash"),
    Box("Bins, salon", -640, 1152, -592, 1176, 40, "trash"),
    Box("Bins, burger truck", -1712, 968, -1664, 1000, 40, "trash"),
    Box("Bins, lake path", 1440, -960, 1472, -912, 40, "trash"),
    Box("Dumpster, yard across the lane", 584, 272, 640, 368, 56, "dumpster"),
    Box("Dumpster, behind J-Roc's", -1280, -1280, -1224, -1184, 56, "dumpster"),
    Box("Dumpster, gate", -2432, 1296, -2376, 1392, 56, "dumpster"),
    Box("Dumpster, end of the lane", -1200, 2496, -1104, 2552, 56, "dumpster"),
    Box("Golf cart", -1272, -712, -1104, -640, 72, "golfcart"),
    Box("Mailboxes", -2184, 456, -2088, 472, 56, "mailboxes"),
    Box("Flagpole", -248, 1400, -232, 1416, 288, "flagpole"),
    Box("Picnic table, end of the lane", 480, 2480, 608, 2544, 32, "table"),
    Box("Firewood, field", -2432, -1424, -2384, -1296, 40, "logs"),
    Box("Firewood, camp", -2432, 1760, -2384, 1856, 40, "logs"),
    Box("Kayaks", 1688, 1520, 1728, 1720, 40, "kayaks"),
    Box("Pallets, power yard", 1856, -2864, 1984, -2800, 48, "pallets"),
    Box("Drums, power yard", 1104, -2160, 1168, -2096, 36, "drums"),
    Box("Generator", 2032, -2112, 2096, -2064, 48, "generator"),
    Box("Old appliances", -816, -2872, -656, -2832, 40, "appliances"),
    Box("Scrap heap, east", 640, -2872, 800, -2776, 72, "scrapheap"),
    Box("Scrap heap, west", -1712, -2872, -1552, -2784, 64, "scrapheap"),
    Box("Drums, dump", -976, -1920, -880, -1864, 36, "drums"),
    Box("Tires, dump", 896, -2872, 1016, -2824, 40, "tires"),
    Box("Pickup, gate", -2424, 1064, -2328, 1288, 73, "pickup_two"),
    Box("Wreck, dump", -1048, -2872, -824, -2776, 56, "sedan_wreck"),
    Box("Little red car", -1232, -1672, -1136, -1488, 53, "hatch_red"),
    # What makes it look lived in
    *(Box(f"Streetlight {n + 1}", x, y, x + 16, y + 16, 248, "streetlight") for n, (x, y) in enumerate(((-256, -912), (-256, 1216), (-752, 816), (1456, -432), (-1296, 960), (240, 232), (-256, 1840)))),
    Box("Yard sale, first table", 448, 264, 560, 304, 40, "sale"),
    Box("Yard sale, second table", 464, 400, 568, 440, 40, "sale"),
    Box("White chairs, row", 288, -1040, 384, -976, 36, "seats"),
    Box("White chairs, behind Marguerite's", 672, 1008, 768, 1072, 36, "seats"),
    Box("White chairs, field", -1536, -1784, -1440, -1720, 36, "seats"),
    Box("Swing set", 816, -1712, 976, -1632, 92, "swings"),
    Box("Doghouse", 936, -512, 1000, -448, 44, "doghouse"),
    Box("Vegetable garden", -800, -952, -608, -904, 24, "garden"),
    Box("Bean rows", -2424, -704, -2320, -584, 60, "garden"),
    Box("Ringside chairs, back", -832, 2504, -704, 2552, 36, "row"),
    Box("Ringside chairs, front", -832, 1864, -704, 1912, 36, "row"),
    Box("Lobster traps, shore", 1240, 1784, 1400, 1848, 52, "traps"),
    Box("Lobster traps, dock", 1904, 1344, 1984, 1376, 36, "traps"),
    Box("Fish table", 1584, 1800, 1680, 1840, 40, "fish"),
    Box("Old semi-trailer", 320, -2008, 848, -1856, 222, "semi"),
    Box("Outhouse", -1344, 1760, -1288, 1816, 96, "outhouse"),
    Box("Camp kitchen", -2080, 2496, -1952, 2544, 40, "campkitchen"),
    Box("Engine on a stand", -344, -1208, -296, -1160, 48, "engine"),
    Box("Bench by the lake", 1440, 40, 1472, 128, 42, "bench"),
    Box("Bench, end of the lane", 608, 1864, 696, 1896, 42, "bench"),
    Box("Spare gas bottles", 1984, -2872, 2080, -2832, 44, "bottles"),
]

# Inside the trailers you can enter
ROOMS = [
    (-1016, 136, -264, 312), (-1208, -56, -1032, 312),
    (-1016, -1144, -264, -968),
    (-1016, 968, -264, 1144), (-1016, 1480, -264, 1656),
]
DOORWAYS = [  # 96 wide and 96 high, so two zombies fit through side by side
    ("Julian's deck door", -944, 128, -848, 136),
    ("Addition door", -1032, -32, -1024, 64),
    ("Julian's to addition", -1032, 176, -1016, 272),
    ("J-Roc's front door", -432, -968, -336, -960),
    ("J-Roc's back door", -944, -1152, -848, -1144),
    ("Salon door, lane end", -432, 1144, -336, 1152),
    ("Salon door, far end", -944, 1144, -848, 1152),
    ("Office front door", -688, 1472, -592, 1480),
    ("Office back door", -944, 1656, -848, 1664),
]
INNER_WALLS = [  # pairs, with an opening between each pair
    (-520, 136, -512, 176), (-520, 272, -512, 312),
    (-520, -1144, -512, -1136), (-520, -1040, -512, -968),
    (-776, -1144, -768, -1080), (-776, -984, -768, -968),
    (-648, 968, -640, 1008), (-648, 1104, -640, 1144),
    (-776, 1480, -768, 1520), (-776, 1616, -768, 1656),
]
RAILS = [(-1024, -64, -960, -56), (-832, -64, -448, -56), (-456, -56, -448, -32), (-456, 64, -448, 128)]
ROPES = [(-896, 2312, -640, 2320), (-896, 2064, -640, 2072), (-896, 2072, -888, 2144), (-896, 2240, -888, 2312), (-648, 2072, -640, 2144), (-648, 2240, -640, 2312)]
GLASS = [(-264, 144, -256, 304), (-784, 128, -656, 136), (-496, 128, -432, 136), (-616, 312, -536, 320), (-264, -1136, -256, -976), (-264, 976, -256, 1136), (-264, 1488, -256, 1648)]

# Boarded-up windows in trailers you can't enter. Zombies climb out of them into the yards.
# Each is a gap in the wall, 64 wide. The spawn with the same name is inside the trailer behind it
WINDOWS = {
    "W1": (-832, -456, -768, -448), "W2": (256, 128, 264, 192), "W3": (320, 576, 384, 584),
    "W4": (-672, -640, -608, -632), "W5": (-832, -1480, -768, -1472), "W6": (416, -960, 480, -952),
    "W7": (736, -1288, 800, -1280), "W8": (800, -448, 864, -440),
    "W9": (-2048, 440, -1984, 448), "W10": (-1664, -320, -1600, -312), "W11": (-1544, 32, -1536, 96),
    "W12": (256, 1152, 264, 1216), "W13": (608, 1600, 672, 1608), "W14": (800, 1088, 864, 1096),
}
SPAWNS = {
    "start_zone": [
        Spot("W1", -800, -528, "window", "Out of Jacob's, into the back of Julian's lot"),
        Spot("W2", 336, 160, "window", "Out of the burned trailer, onto the lane"),
        Spot("W3", 352, 656, "window", "Out of Cory and Trevor's, into the yard across the lane"),
        Spot("A3", -1144, -312, "ground", "West end of Julian's lawn"),
        Spot("A4", 384, 384, "ground", "Yard across the lane"),
        Spot("A5", -1144, 768, "ground", "Entrance road, by Door 3"),
        Spot("A6", 176, 704, "ground", "In front of Cory and Trevor's"),
    ],
    "row_zone": [
        Spot("W4", -640, -560, "window", "Out of the back of Jacob's"),
        Spot("W5", -800, -1552, "window", "Out of Donny's, behind J-Roc's"),
        Spot("W6", 448, -880, "window", "Out of Phil Collins'"),
        Spot("W7", 768, -1360, "window", "Out of Mrs. Peterson's"),
        Spot("W8", 832, -368, "window", "Out of the back of Tyrone's"),
        Spot("B1", 176, -1696, "ground", "South end of the lane"),
        Spot("B2", 944, -608, "ground", "Beside Tyrone's"),
        Spot("B3", 1392, 160, "ground", "North end of the lake path"),
        Spot("B4", 1424, -1696, "ground", "South end of the lake path"),
        Spot("B5", -1192, -1392, "ground", "Behind J-Roc's"),
        Spot("B6", 736, -96, "ground", "Yard behind Tyrone's"),
        Spot("B7", -528, -760, "ground", "Beside J-Roc's"),
    ],
    "gate_zone": [
        Spot("W9", -2016, 368, "window", "Out of the rental trailer"),
        Spot("C1", -2320, 896, "ground", "Beside the Sunnyvale sign"),
        Spot("C2", -1376, 912, "ground", "East side of the lot"),
        Spot("C3", -2240, 1400, "ground", "West side of the lot"),
        Spot("C4", -1568, 1376, "ground", "Behind the burger RV"),
        Spot("C5", -1824, 544, "ground", "South side of the entrance road"),
    ],
    "field_zone": [
        Spot("W10", -1632, -240, "window", "Out of the back end of Sam Losco's"),
        Spot("W11", -1616, 64, "window", "Out of the side of Sam Losco's, onto the path"),
        Spot("D1", -2336, -416, "ground", "North-west corner"),
        Spot("D2", -1440, -1696, "ground", "South-east corner"),
        Spot("D3", -2336, -1696, "ground", "South-west corner"),
        Spot("D4", -1440, -480, "ground", "North-east corner"),
        Spot("D5", -1888, -416, "ground", "Among Ricky's plants"),
        Spot("D6", -2336, -1056, "ground", "By the trees"),
        Spot("D7", -1408, 240, "ground", "On the path"),
    ],
    "office_zone": [
        Spot("W12", 336, 1184, "window", "Out of Marguerite's, onto the lane"),
        Spot("E1", -1120, 1760, "ground", "Behind the office"),
        Spot("E2", -704, 2448, "ground", "Behind the mattress ring"),
        Spot("E3", 672, 2336, "ground", "North-east corner"),
        Spot("E4", 672, 1952, "ground", "Beside Barb's"),
        Spot("E5", -1136, 1312, "ground", "Yard, by Door 10"),
        Spot("E6", 160, 1008, "ground", "South end of the lane"),
    ],
    "docks_zone": [
        Spot("W13", 640, 1680, "window", "Out of Barb's"),
        Spot("W14", 832, 1168, "window", "Out of the back of Marguerite's"),
        Spot("F1", 1440, 416, "ground", "South end of the shore"),
        Spot("F2", 704, 880, "ground", "Yard behind Marguerite's"),
        Spot("F3", 1120, 1760, "ground", "North end of the shore"),
        Spot("F4", 1648, 1760, "ground", "Water's edge"),
        Spot("F5", 448, 1440, "ground", "Between Barb's and Marguerite's"),
    ],
    "dump_zone": [
        Spot("G1", -1952, -1952, "ground", "North-west corner"),
        Spot("G2", -1952, -2784, "ground", "South-west corner"),
        Spot("G3", 928, -1952, "ground", "North-east corner"),
        Spot("G4", 928, -2784, "ground", "South-east corner"),
        Spot("G5", -416, -2784, "ground", "By the old headstones"),
        Spot("G6", -1312, -1920, "ground", "North side, by the barrels"),
        Spot("G7", 128, -2784, "ground", "South side"),
    ],
    "still_zone": [
        Spot("S1", 1184, -2784, "ground", "South-west corner"),
        Spot("S2", 2016, -2784, "ground", "South-east corner"),
        Spot("S3", 1600, -2144, "ground", "North side"),
        Spot("S4", 1600, -2784, "ground", "Behind the pump house"),
    ],
    "camp_zone": [
        Spot("H1", -2352, 2144, "ground", "West side, by the trees"),
        Spot("H2", -1360, 1936, "ground", "East side"),
        Spot("H3", -2352, 1616, "ground", "South-west corner"),
        Spot("H4", -1360, 1616, "ground", "South-east corner"),
        Spot("H5", -1856, 2464, "ground", "North side"),
    ],
}

STARTS = [Spot(f"P{i + 1}", x, -112, "", "") for i, x in enumerate((-288, -352, -416, -480))]

ROUTES = [
    Route("1", "Around Ricky's car", "start_zone", True, [(-736, -352), (-376, -352), (-376, -144), (-736, -144)]),
    Route("2", "Over the bar deck and round the lot", "start_zone", True, [(-160, 0), (-896, 0), (-896, -352), (-160, -352)]),
    Route("3", "Around Phil Collins'", "row_zone", True, [(70, -690), (1110, -690), (1110, -1130), (70, -1130)]),
    Route("4", "The long lake loop", "row_zone", True, [(70, -690), (1110, -690), (1110, -1560), (70, -1560)]),
    Route("5", "Around J-Roc's", "row_zone", True, [(-90, -800), (-1110, -800), (-1110, -1310), (-90, -1310)]),
    Route("6", "Open circle in Bubbles' Field", "field_zone", "open",
          [(round(-1880 + 390 * cos(k * pi / 8)), round(-1350 + 390 * sin(k * pi / 8))) for k in range(16)]),
    Route("7", "Around the guest shed", "field_zone", True, [(-2266, -986), (-1734, -986), (-1734, -518), (-2266, -518)]),
    Route("8", "Around the burger RV", "gate_zone", True, [(-2202, 870), (-1478, 870), (-1478, 1322), (-2202, 1322)]),
    Route("9", "Around Barb's flower bed", "office_zone", True, [(-314, 1930), (314, 1930), (314, 2392), (-314, 2392)]),
    Route("16", "Around the mattress ring", "office_zone", True, [(-1072, 1984), (-464, 1984), (-464, 2400), (-1072, 2400)]),
    Route("10", "Around the boats", "docks_zone", True, [(1160, 745), (1592, 745), (1592, 1304), (1160, 1304)]),
    Route("11", "Around the junk pile", "dump_zone", True, [(-794, -2150), (-38, -2150), (-38, -2586), (-794, -2586)]),
    Route("12", "Open circle at the Dump", "dump_zone", "open",
          [(round(-1216 + 390 * cos(k * pi / 8)), round(-2368 + 390 * sin(k * pi / 8))) for k in range(16)]),
    Route("14", "Around the pump house", "still_zone", True, [(1376, -2688), (1824, -2688), (1824, -2240), (1376, -2240)]),
    Route("15", "Around the motorhome", "camp_zone", True, [(-2112, 1888), (-1600, 1888), (-1600, 2208), (-2112, 2208)]),
    Route("13", "Through J-Roc's studio", "row_zone", False,
          [(-384, -800), (-384, -1010), (-470, -1096), (-560, -1096), (-730, -1016), (-820, -1016), (-896, -1080), (-896, -1312)]),
    Route("17", "Through the guest shed", "field_zone", False, [(-2048, -960), (-2048, -800), (-1976, -680), (-1976, -520)]),
    Route("18", "Over the mattress ring", "office_zone", False, [(-464, 2192), (-1072, 2192)]),
    Route("N", "North lap", "Julian's, Front Gate, Supervisor's Office", True, [(0, 768), (-1400, 768), (-1400, 1312), (0, 1312)]),
    Route("W", "West lap", "Julian's, Trailer Row, Bubbles' Field, Front Gate", True,
          [(0, 768), (0, -800), (-1408, -800), (-1408, 768)]),
    Route("E", "Lake lap", "Julian's, Trailer Row, The Docks, Supervisor's Office", True,
          [(0, 768), (0, -608), (1248, -608), (1120, 200), (1120, 1440), (0, 1440)]),
    Route("S", "South lap", "Trailer Row, The Dump, Bubbles' Field", True,
          [(0, -800), (0, -2048), (-1728, -2048), (-1728, -1600), (-1488, -1520), (-1488, -800)]),
    Route("C", "Campground lap", "Julian's, Front Gate, The Campground, Supervisor's Office", True,
          [(0, 768), (-1440, 768), (-1440, 1340), (-1920, 1340), (-1920, 1700), (-1540, 1700), (-1540, 2240), (-1104, 2240), (-1104, 1960), (0, 1960)]),
    Route("P", "Power lap", "Trailer Row, The Dump, Lahey's Still", True,
          [(0, -608), (0, -2048), (800, -2048), (800, -2464), (1312, -2464), (1312, -1560), (1248, -608)]),
]

ITEMS = [
    Item("Quick Revive", "perk", "start_zone", -600, 108, 270),
    Item("Mystery box, first spot", "box", "start_zone", -1144, 288, 270),
    Item("Mystery box spot", "box", "row_zone", 984, -80, 180),
    Item("Double Tap", "perk", "gate_zone", -1304, 1080, 180),
    Item("Stamin-Up", "perk", "field_zone", -2408, -776, 0),
    Item("Mystery box spot", "box", "field_zone", -1376, -1296, 180),
    Item("Mystery box spot", "box", "office_zone", -1000, 1568, 0),
    Item("Mule Kick", "perk", "office_zone", 744, 2104, 180),
    Item("Speed Cola", "perk", "docks_zone", 1048, 1184, 0),
    Item("Mystery box spot", "box", "docks_zone", 2208, 1408, 180),
    Item("Juggernog", "perk", "dump_zone", 1000, -2240, 180),
    Item("Mystery box spot", "box", "dump_zone", -1328, -2856, 90),
    Item("Pack-a-Punch", "pap", "start_zone", -388, 286, 270),
    Item("Power switch", "power", "still_zone", 1736, -2464, 0),
    Item("Second Pack-a-Punch", "pap", "still_zone", 2064, -2464, 180),
    Item("Deadshot", "perk", "camp_zone", -2408, 2048, 0),
    Item("Mystery box spot", "box", "camp_zone", -1600, 2536, 270),
]

# Guns to buy off the walls. Each spot is on the wall itself, and yaw is the way the gun faces. "piece" is
# the stock piece in the Mod Tools that draws it, and the prices are the ones in the game's weapon table
GUNS = [
    Gun("Sheiva", "Assault rifle", "ar_marksman", 500, "start_zone", 256, 672, 180, "Across the lane, on the end of Cory and Trevor's"),
    Gun("KRM-262", "Shotgun", "shotgun_pump", 750, "start_zone", -400, 128, 270, "Front of Julian's"),
    Gun("Kuda", "SMG", "smg_standard", 1250, "row_zone", -256, -544, 0, "On the end of Jacob's, just past Door 1"),
    Gun("KN-44", "Assault rifle", "ar_standard", 1400, "row_zone", 256, -1376, 180, "On the end of Mrs. Peterson's"),
    Gun("Vesper", "SMG", "smg_fastfire", 1250, "gate_zone", -1632, 448, 90, "On the end of Sam Losco's, by Door 4"),
    Gun("M8A7", "Assault rifle", "ar_longburst", 1500, "field_zone", -2016, -320, 270, "On the back end of the rental trailer"),
    Gun("VMP", "SMG", "smg_versatile", 1300, "office_zone", -400, 1472, 270, "Front of the office"),
    Gun("HVK-30", "Assault rifle", "ar_cqb", 1600, "docks_zone", 672, 1280, 90, "Back of Marguerite's"),
]

# Black Ops III scale standards, in units.
PLAYER_WIDTH, LANE, PINCH = 32, 160, 96
DOORWAY, LANDING = 96, 112  # how wide a doorway is, and how much clear ground a zombie needs outside its window

# --- Checks -------------------------------------------------------------------------------

STEP = 8
GX, GY, GW, GH = -2560, -2944, (2304 + 2560) // STEP, (2624 + 2944) // STEP
YARDS = []  # filled in below, once everything else has its place


def outline(b):
    """The corners of a thing seen from above. Cars can be parked at any angle. A net's turn only says which way it faces."""
    if not b.turn or b.kind == "net":
        return [(b.x1, b.y1), (b.x2, b.y1), (b.x2, b.y2), (b.x1, b.y2)]
    mx, my, c, s = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, cos(radians(b.turn)), sin(radians(b.turn))
    return [(round(mx + (x - mx) * c - (y - my) * s), round(my + (x - mx) * s + (y - my) * c)) for x, y in outline(b._replace(turn=0))]


def box_round(b):
    """The smallest box on the grid that holds a thing, however it is turned."""
    xs, ys = zip(*outline(b))
    return min(xs) // STEP * STEP, min(ys) // STEP * STEP, -(-max(xs) // STEP) * STEP, -(-max(ys) // STEP) * STEP


def cells_in(points):
    """Every square of the grid that a shape touches. The shape has no dents, and its corners are in order."""
    xs, ys = zip(*points)
    sides = [(points[k][1] - points[k - 1][1], points[k - 1][0] - points[k][0]) for k in range(len(points))]
    reach = [(nx, ny, *(f(nx * x + ny * y for x, y in points) for f in (min, max))) for nx, ny in sides if nx or ny]
    out = set()
    for i in range(int((min(xs) - GX) // STEP), int(-((GX - max(xs)) // STEP))):
        for j in range(int((min(ys) - GY) // STEP), int(-((GY - max(ys)) // STEP))):
            square = [(GX + STEP * (i + a), GY + STEP * (j + b)) for a in (0, 1) for b in (0, 1)]
            if all(max(nx * x + ny * y for x, y in square) > low + .02 * (abs(nx) + abs(ny)) and min(nx * x + ny * y for x, y in square) < high - .02 * (abs(nx) + abs(ny)) for nx, ny, low, high in reach):
                out.add((i, j))
    return out


def footprint(i):
    """The floor a machine takes up, or None if it is flat on a wall."""
    half = {"perk": (24, 24), "pap": (48, 24), "box": (48, 16)}.get(i.kind)
    if not half:
        return None
    a, b = half if i.yaw % 180 == 90 else half[::-1]
    low, high = (lambda v: int(v // STEP * STEP)), (lambda v: int(-(-v // STEP) * STEP))
    return low(i.x - a), low(i.y - b), high(i.x + a), high(i.y + b)


def floor_at(x, y):
    """How high the floor is here: inside a trailer, on a deck, or on the ground."""
    if any(b.kind == "open" and b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2 for b in TRAILERS):
        return FLOOR
    return max((b.height for b in RAISED if b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2), default=0)


def walk_grid(open_doors=(), machines=True, yards=True):
    """1 where there is room to stand. Trailers, props, yards, machines and everything off the map are 0."""
    grid = [bytearray(GW) for _ in range(GH)]

    def paint(rect, value):
        if any(v % STEP for v in rect):
            raise ValueError(f"{rect} is not on the {STEP}-unit grid")
        x1, y1, x2, y2 = rect
        i1, i2 = max(0, (x1 - GX) // STEP), min(GW, (x2 - GX) // STEP)
        for j in range(max(0, (y1 - GY) // STEP), min(GH, (y2 - GY) // STEP)):
            grid[j][i1:i2] = bytes([value]) * max(0, i2 - i1)

    for z in ZONES:
        for r in z.ground:
            paint(r, 1)
    for b in TRAILERS:
        paint(b[1:5], 0)
    for r in ROOMS + [d[1:] for d in DOORWAYS] + [b[1:5] for b in RAISED + STEPS]:
        paint(r, 1)
    for r in INNER_WALLS + RAILS + ROPES + [footprint(i) for i in ITEMS if machines and footprint(i)] + [y[:4] for y in YARDS if yards]:
        paint(r, 0)
    for p in PROPS:
        if p.turn:
            for i, j in cells_in(outline(p)):
                grid[j][i] = 0
        else:
            paint(p[1:5], 0)
    for d in DOORS:
        paint(d[4:8], 1 if d.n in open_doors else 0)
    return grid


def shrink(grid):
    """Keep only the places where a whole player fits, not just their middle."""
    r = PLAYER_WIDTH // 2 // STEP
    sums = [[0] * (GW + 1)]
    for row in grid:
        run, prev, line = 0, sums[-1], [0]
        for i, v in enumerate(row):
            run += v
            line.append(prev[i + 1] + run)
        sums.append(line)
    out = [bytearray(GW) for _ in range(GH)]
    for j in range(r, GH - r):
        a, b, line = sums[j - r], sums[j + r], out[j]
        for i in range(r, GW - r):
            if b[i + r] - b[i - r] - a[i + r] + a[i - r] == 4 * r * r:
                line[i] = 1
    return out


def cell(x, y):
    return int((x - GX) // STEP), int((y - GY) // STEP)


def flood(fit, x, y):
    """Every place that can be walked to from here, as a grid."""
    seen = [bytearray(GW) for _ in range(GH)]
    i, j = cell(x, y)
    if not fit[j][i]:
        return seen
    seen[j][i] = 1
    todo = deque([(i, j)])
    while todo:
        i, j = todo.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < GW and 0 <= b < GH and fit[b][a] and not seen[b][a]:
                seen[b][a] = 1
                todo.append((a, b))
    return seen


def at(seen, x, y):
    i, j = cell(x, y)
    return seen[j][i]


def clear_width(grid, x, y):
    """Open space at this spot, measured across its narrower direction."""
    i, j = cell(x, y)
    if not grid[j][i]:
        return 0
    spans = []
    for di, dj in ((1, 0), (0, 1)):
        n = 1
        for s in (1, -1):
            a, b = i + s * di, j + s * dj
            while 0 <= a < GW and 0 <= b < GH and grid[b][a]:
                n, a, b = n + 1, a + s * di, b + s * dj
        spans.append(n * STEP)
    return min(spans)


def legs(route):
    pts = route.points + ([route.points[0]] if route.closed else [])
    return list(zip(pts, pts[1:]))


def route_length(route):
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in legs(route))


def walk_along(route, every=8):
    for a, b in legs(route):
        n = max(1, int(hypot(b[0] - a[0], b[1] - a[1]) // every))
        for k in range(n + 1):
            yield a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n


def inside(route, x, y):
    hit = False
    for (x1, y1), (x2, y2) in legs(route):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def landing(name):
    """The ground a zombie climbs out onto from this window."""
    x1, y1, x2, y2 = WINDOWS[name]
    b = next(b for b in TRAILERS if b.x1 <= x1 and x2 <= b.x2 and b.y1 <= y1 and y2 <= b.y2)
    if y1 == b.y1 or y2 == b.y2:
        low = y1 - LANDING if y1 == b.y1 else y2
        area = x1 - 8, low, x2 + 8, low + LANDING
    else:
        low = x1 - LANDING if x1 == b.x1 else x2
        area = low, y1 - 8, low + LANDING, y2 + 8
    return [(x + 4, y + 4) for x in range(area[0], area[2], STEP) for y in range(area[1], area[3], STEP)]


def home_of(key):
    """A known open spot in each zone."""
    return {"start_zone": (0, 0), "row_zone": (0, -608), "gate_zone": (-1500, 768), "field_zone": (-1488, -640), "office_zone": (0, 1312),
            "docks_zone": (1120, 1440), "dump_zone": (0, -2048), "still_zone": (1280, -2464),
            "camp_zone": (-1500, 1760)}[key]


def check():
    """Return (problems, narrowest spot on each route). Problems must be empty."""
    problems, narrow = [], {}
    shut = shrink(walk_grid())
    every = [d.n for d in DOORS]
    open_grid = walk_grid(every)
    open_fit = shrink(open_grid)
    names = {z.key: z.name for z in ZONES}

    # With every door shut, each zone is on its own
    reach = {z.key: flood(shut, *home_of(z.key)) for z in ZONES}
    for z in ZONES:
        for other in ZONES:
            if z.key != other.key and at(reach[z.key], *home_of(other.key)):
                problems.append(f"{z.name} and {other.name} are joined without a door")
    # Each door joins exactly the two zones it says
    for d in DOORS:
        got = flood(shrink(walk_grid([d.n])), *home_of(d.a))
        for z in ZONES:
            if bool(at(got, *home_of(z.key))) != (z.key in (d.a, d.b)):
                problems.append(f"Door {d.n} should join {names[d.a]} and {names[d.b]}, but {names[z.key]} is wrong")
    # With every door open, nowhere is sealed off
    everywhere = flood(open_fit, *home_of("start_zone"))
    lost = sum(row.count(1) for row in open_fit) - sum(row.count(1) for row in everywhere)
    if lost:
        problems.append(f"{lost} spots can never be reached")
    # A classic map never leaves you with one way out
    for z in ZONES:
        ways = sum(z.key in (d.a, d.b) for d in DOORS)
        if ways < 2:
            problems.append(f"{z.name} has only {ways} way out")

    # You have to buy at least three doors to reach the power
    away, near = {"start_zone": 0}, ["start_zone"]
    while near:
        here = near.pop(0)
        for d in DOORS:
            for a, b in ((d.a, d.b), (d.b, d.a)):
                if a == here and b not in away and d.only in ("", a):
                    away[b] = away[a] + 1
                    near.append(b)
    power = next(i for i in ITEMS if i.kind == "power")
    if away[power.zone] < 3:
        problems.append(f"The power is only {away[power.zone]} doors from the start")

    for name, r in WINDOWS.items():
        if not any(b.kind != "open" and b.x1 <= r[0] and r[2] <= b.x2 and b.y1 <= r[1] and r[3] <= b.y2 for b in TRAILERS):
            problems.append(f"Window {name} is not in the wall of a closed trailer")
            continue
        if not all(at(open_grid, x, y) for x, y in landing(name)):
            problems.append(f"Something stands in front of window {name}, so zombies would get stuck climbing out")
    for name, *r in DOORWAYS:
        if max(r[2] - r[0], r[3] - r[1]) < DOORWAY:
            problems.append(f"{name} is too narrow, so zombies would jam in it")
    for a, b in zip(INNER_WALLS[::2], INNER_WALLS[1::2]):
        if b[1] - a[3] < DOORWAY:
            problems.append(f"The gap in the inner wall at {a[:2]} is too narrow, so zombies would jam in it")

    for s in STARTS:
        if not at(reach["start_zone"], s.x, s.y):
            problems.append(f"{s.name} is not on open ground")
    for key, spots in SPAWNS.items():
        for s in spots:
            if s.how == "ground" and not at(reach[key], s.x, s.y):
                problems.append(f"{s.name} is not on open ground in {names[key]}")
            if s.how == "window" and at(everywhere, s.x, s.y):
                problems.append(f"{s.name} should be outside the area players can reach")

    for r in ROUTES:
        tight = 1e9
        for x, y in walk_along(r):
            if not at(everywhere, x, y):
                problems.append(f"Route {r.key} ({r.name}) is blocked near ({x:.0f}, {y:.0f})")
                break
            tight = min(tight, clear_width(open_grid, x, y))
        narrow[r.key] = tight
        if r.closed and tight < PINCH:
            problems.append(f"Route {r.key} ({r.name}) is only {tight} wide at its narrowest")
        if r.closed is True:
            xs, ys = [p[0] for p in r.points], [p[1] for p in r.points]
            around = any(not at(open_grid, x, y) for x in range(min(xs), max(xs), 8) for y in range(min(ys), max(ys), 8) if inside(r, x, y))
            if not around:
                problems.append(f"Route {r.key} ({r.name}) has nothing in the middle to run around")
    for z in ZONES:
        if not any(r.closed and r.zone == z.key for r in ROUTES):
            problems.append(f"{z.name} has no loop")

    # Every gun hangs on a plain stretch of trailer wall, with room to stand in front of it
    holes = [d[1:] for d in DOORWAYS] + GLASS + list(WINDOWS.values())
    for g in GUNS:
        dx, dy = round(cos(g.yaw * pi / 180)), round(sin(g.yaw * pi / 180))
        for side in range(-24, 25, 8):
            x, y = g.x - side * dy, g.y + side * dx
            wall = [any(r[0] <= x - 4 * dx <= r[2] and r[1] <= y - 4 * dy <= r[3] for r in rects) for rects in ([b[1:5] for b in TRAILERS], holes)]
            if wall != [True, False]:
                problems.append(f"The {g.name} is not on a plain wall")
                break
            if not at(reach[g.zone], x + 24 * dx, y + 24 * dy):
                problems.append(f"There is no room to stand in front of the {g.name}")
                break

    boxes = PROPS + RAISED + STEPS
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            standing = b in RAISED and a not in RAISED and b.x1 <= a.x1 and a.x2 <= b.x2 and b.y1 <= a.y1 and a.y2 <= b.y2  # furniture on a deck
            (ax1, ay1, ax2, ay2), (bx1, by1, bx2, by2) = box_round(a), box_round(b)
            if ax1 < bx2 and bx1 < ax2 and ay1 < by2 and by1 < ay2 and not standing and (not (a.turn or b.turn) or cells_in(outline(a)) & cells_in(outline(b))):
                problems.append(f"{a.name} overlaps {b.name}")
    for y in YARDS:
        for b in boxes:
            x1, y1, x2, y2 = box_round(b)
            if y.x1 < x2 and x1 < y.x2 and y.y1 < y2 and y1 < y.y2 and cells_in(outline(b)) & cells_in([(y.x1, y.y1), (y.x2, y.y1), (y.x2, y.y2), (y.x1, y.y2)]):
                problems.append(f"The yard at {y[:4]} overlaps {b.name}")
    for b in TRAILERS:
        for z in ZONES:
            for x1, y1, x2, y2 in z.ground:
                if b.x1 < x2 and x1 < b.x2 and b.y1 < y2 and y1 < b.y2 and b.name != "Julian's addition":
                    problems.append(f"{b.name} overlaps the ground in {z.name}")
    return problems, narrow


# --- Text map and tables ------------------------------------------------------------------

CELL = 128
MX, MY, COLS, ROWS = -2560, -2944, 38, 44


def text_map():
    grid = [["  "] * COLS for _ in range(ROWS)]

    def fill(rect, code):
        """Fill every square at least half covered in both directions."""
        for j in range(ROWS):
            for i in range(COLS):
                x, y = MX + i * CELL, MY + j * CELL
                if min(rect[2], x + CELL) - max(rect[0], x) >= CELL / 2 and min(rect[3], y + CELL) - max(rect[1], y) >= CELL / 2:
                    grid[j][i] = code

    fill((1472, -1792, 2304, 320), "~~")
    fill((1536, 320, 2304, 2688), "~~")
    for z in ZONES:
        for r in z.ground:
            fill(r, "..")
    code = {"Julian's": "JJ", "Julian's addition": "JJ", "J-Roc's": "RR", "Lucy and Sarah's": "SS", "Lahey and Randy's": "LL"}
    for b in TRAILERS:
        fill(b[1:5], code.get(b.name, "##"))
    look = {"sedan_sage": "CC", "sedan_gold": "CC", "burger": "BB", "hut": "BB", "junk": "oo", "scrap": "oo", "cab": "oo", "boat_green": "oo", "flowers": "oo"}
    for b in PROPS:
        if b.kind in look:
            fill(b[1:5], look[b.kind])
    for d in DOORS:
        x1, y1, x2, y2 = d[4:8]
        if x2 - x1 < CELL:
            x1, x2 = x1 - 32, x2 + 32
        if y2 - y1 < CELL:
            y1, y2 = y1 - 32, y2 + 32
        fill((x1, y1, x2, y2), f"{d.n:>2}" if d.n > 9 else f"D{d.n}")
    for s in STARTS[1:2]:
        grid[int((s.y - MY) // CELL)][int((s.x - MX) // CELL)] = "P*"
    lines = [f"{MY + j * CELL:>6} |" + "".join(grid[j]).rstrip() for j in reversed(range(ROWS))]
    lines.append("     Y +" + "|-------" * (COLS // 4) + "|")
    lines.append("     X  " + "".join(f"{MX + 4 * CELL * k:<8}" for k in range(COLS // 4 + 1)).rstrip())
    return "\n".join(lines)


def metres(units):
    return round(units / 12 * 0.3048)


def tables(narrow):
    names = {z.key: z.name for z in ZONES}
    door = ["| Door | Joins | Cost |", "|---|---|---|"]
    for d in DOORS:
        door.append(f"| {d.n} | {names[d.a]} and {names[d.b]} | {d.cost} points{f', only from {names[d.only]}' if d.only else ''} |")
    loop = ["| Loop | Where | Length | Narrowest spot |", "|---|---|---|---|"]
    for r in ROUTES:
        n = route_length(r)
        where = names.get(r.zone, r.zone)
        name = r.name if r.closed else f"{r.name} (a shortcut, not a loop)"
        loop.append(f"| {r.key} | {name}. {where} | {round(n, -1):.0f} units, about {metres(n)} m | {narrow[r.key]} |")
    spawn = ["| Spawn | Area | Type | Where | X, Y |", "|---|---|---|---|---|"]
    for key, spots in SPAWNS.items():
        spawn += [f"| {s.name} | {names[key]} | {s.how.capitalize()} | {s.where} | {s.x}, {s.y} |" for s in spots]
    item = ["| What | Area | X, Y |", "|---|---|---|"]
    item += [f"| {i.name} | {names[i.zone]} | {i.x}, {i.y} |" for i in ITEMS]
    gun = ["| Gun | Type | Cost | Area | Where |", "|---|---|---|---|---|"]
    gun += [f"| {g.name} | {g.kind} | {g.cost} | {names[g.zone]} | {g.where} |" for g in GUNS]
    size = ["| What | X from, to | Y from, to | Size | Height |", "|---|---|---|---|---|"]
    for b in TRAILERS + RAISED + STEPS + PROPS:
        size.append(f"| {b.name} | {b.x1}, {b.x2} | {b.y1}, {b.y2} | {b.x2 - b.x1} x {b.y2 - b.y1} | {b.height} |")
    return {k: "\n".join(v) for k, v in {"doors": door, "loops": loop, "spawns": spawn, "items": item, "guns": gun, "sizes": size}.items()}


# --- Picture ------------------------------------------------------------------------------

VX, VTOP, VW, VH = -3008, 3072, 5504, 6848
INK, FONT = "#1f2933", "Segoe UI, Helvetica, Arial, sans-serif"
RED, BLUE, ORANGE, TEAL, PURPLE = "#c92a2a", "#1864ab", "#d9480f", "#0b7285", "#6741d9"


class Svg:
    def __init__(self):
        self.out = []

    def add(self, s):
        self.out.append(s)

    def rect(self, x1, y1, x2, y2, fill, stroke="none", sw=0, rx=0, more=""):
        self.add(f'<rect x="{x1 - VX}" y="{VTOP - y2}" width="{x2 - x1}" height="{y2 - y1}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {more}/>')

    def text(self, x, y, s, size=70, fill=INK, anchor="middle", weight=400, turn=0, halo=""):
        px, py = x - VX, VTOP - y
        more = f' transform="rotate({turn} {px} {py})"' if turn else ""
        if halo:
            more += f' stroke="{halo}" stroke-width="26" stroke-linejoin="round" paint-order="stroke"'
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        self.add(f'<text x="{px}" y="{py}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
                 f'dominant-baseline="central" font-weight="{weight}"{more}>{s}</text>')

    def path(self, pts, stroke, sw, closed=False, dash="", more=""):
        d = "M" + " L".join(f"{x - VX} {VTOP - y}" for x, y in pts) + (" Z" if closed else "")
        dash = f'stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" '
                 f'stroke-linecap="round" {dash} {more}/>')

    def dot(self, x, y, r, fill, label="", size=40):
        self.add(f'<circle cx="{x - VX}" cy="{VTOP - y}" r="{r}" fill="{fill}" stroke="#fff" stroke-width="8"/>')
        if label:
            self.text(x, y, label, size, "#fff", weight=700)


def land(s):
    """The ground, lake, woods and road, which both maps are drawn on."""
    left, right, low, high = -2944, 2432, -3008, 2688
    s.rect(left, low, right, high, "#8fb573")
    s.rect(1472, low, right, high, "#a9d3ea")
    s.rect(1472, 320, 1536, high, "#8fb573")
    s.rect(1536, 640, 1728, high, "#8fb573")
    for n in range(130):  # trees, wherever there is nothing else
        x, y = left + 70 + (n * 613) % 4360, low + 80 + (n * 977) % 5420
        near = [b[1:5] for b in TRAILERS] + [r for z in ZONES for r in z.ground] + [(1420, low, right, high), (left, 440, -2400, 840)]
        if all(not (a - 90 < x < c + 90 and b - 90 < y < d + 90) for a, b, c, d in near):
            s.add(f'<circle cx="{x - VX}" cy="{VTOP - y}" r="{62 + n % 4 * 9}" fill="{("#5d8a4a", "#6b9a55", "#547f43")[n % 3]}"/>')
    s.text(1900, -900, "LAKE", 110, "#3b7ea1", weight=700, turn=-90)
    s.rect(left, 448, -2432, 832, "#6f7276")
    s.text(-2688, 640, "Main road", 64, "#ffffff", weight=600, turn=-90)

    for z in ZONES:
        for r in z.ground:
            s.rect(*r, "none", "#5d6b4e", 28)
    for z in ZONES:
        for r in z.ground:
            s.rect(*r, z.colour, more='shape-rendering="crispEdges"')
    for r in ((-160, -1856, 160, 2240), (-2432, 512, -160, 768), (-736, -192, -160, 128), (-1984, -2816, 960, -1920)):
        s.rect(*r, "#c9bfae", more='opacity="0.55"')


def picture():
    s = Svg()
    s.add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" font-family="{FONT}" role="img" '
          'aria-label="Top-down map of Sunnyvale">')
    s.add('<defs><pattern id="junk" width="60" height="60" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          f'<rect width="60" height="60" fill="{ORANGE}"/><rect width="22" height="60" fill="#f08c4a"/></pattern></defs>')
    s.rect(VX, VTOP - VH, VX + VW, VTOP, "#ffffff")
    land(s)

    look = {"open": ("#ffd591", "#a65f00"), "closed": ("#7f8f9e", "#4d5a66"), "burned": ("#4a4644", "#25211f")}
    for b in TRAILERS:
        s.rect(*b[1:5], *look[b.kind], 14)
    for b in TRAILERS:
        if b.name == "Julian's addition":
            continue
        tall = b.y2 - b.y1 > b.x2 - b.x1
        label = {"For rent too": "For rent", "Lucy and Sarah's": "Lucy & Sarah's", "Lahey and Randy's": "Lahey & Randy's",
                 "Cory and Trevor's": "Cory & Trevor's"}.get(b.name, b.name)
        s.text((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, label, 76, "#4f2d00" if b.kind == "open" else "#ffffff", weight=700, turn=-90 if tall else 0)
    for b in RAISED + STEPS:
        s.rect(*b[1:5], "#cda67c", "#7a5230", 8)
    paint = {"sedan_sage": "#6f8a5c", "sedan_gold": "#b39a5a", "sedan_cab": "#e0b93c", "burger": "#2f6f73", "boards": "#7a5a3a", "hut": "#7a5a3a", "flowers": "#d66a8f", "junk": "#8a6d55",
             "scrap": "#9a6b52", "cab": "#a33b2e", "drums": "#5f6b76"}
    for b in PROPS:
        s.rect(*b[1:5], paint.get(b.kind, "#75808a"), "#2f3b45", 7, rx=14)
    for b, words, dx, dy, anchor in ((PROPS[0], "Ricky's car", 0, 0, "middle"),):
        s.text((b.x1 + b.x2) / 2 + dx, (b.y1 + b.y2) / 2 + dy, words, 50, "#fff", anchor, 700)
    for name, words in (("Motorhome", "Motorhome"), ("Pump house", "Pump house"), ("Burger RV", "Burger RV"), ("Junk pile", "Junk"), ("Ray's sleeper cab", "Ray's"),
                        ("Scrap cars", "Scrap")):
        b = next(p for p in PROPS if p.name == name)
        s.text((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, words, 66 if len(words) < 9 else 62, "#fff", weight=700)

    for r in ROUTES:
        if r.key.isdigit():
            s.path(r.points, TEAL, 14, r.closed, "4 34" if not r.closed else "46 34", 'opacity="0.8"')
    for d in DOORS:
        x1, y1, x2, y2 = d[4:8]
        s.rect(x1, y1, x2, y2, "url(#junk)" if d.cost else "#e5dbff", "#7f2d06" if d.cost else PURPLE, 10)
        s.dot((x1 + x2) / 2, (y1 + y2) / 2, 62, ORANGE if d.cost else PURPLE, str(d.n), 72)
    for spots in SPAWNS.values():
        for p in spots:
            s.dot(p.x, p.y, 26, RED)
    for p in STARTS:
        s.dot(p.x, p.y, 30, BLUE)
    for i in ITEMS:
        colour = {"perk": "#2b8a3e", "box": "#8a5a00", "power": "#b08900", "pap": PURPLE}[i.kind]
        s.dot(i.x, i.y, 40, colour, {"perk": "P", "box": "?", "power": "!", "pap": "PP"}[i.kind], 46 if i.kind != "pap" else 38)
    for g in GUNS:
        s.dot(g.x, g.y, 40, "#343a40", "G", 46)

    names = {"start_zone": (0, 330, -90), "row_zone": (90, -1130, -90), "gate_zone": (-1856, 790, 0), "field_zone": (-1888, -1350, 0),
             "office_zone": (-800, 2190, 0), "docks_zone": (1380, 1580, 0), "dump_zone": (-380, -1960, 0), "still_zone": (1600, -2760, 0), "camp_zone": (-1856, 2300, 0)}
    for z in ZONES:
        x, y, turn = names[z.key]
        s.text(x, y, z.name.upper(), {"docks_zone": 76, "office_zone": 72}.get(z.key, 86), INK, weight=800, turn=turn, halo=z.colour)
    for x, y, words in ((-2048, -720, "Guest shed"), (-768, 2192, "Ring"), (-640, 0, "Bar and gym")):
        s.text(x, y, words, 58, "#4f2d00", weight=700)
    s.text(-2380, 1010, "Sign", 54, INK, "start", 600, halo="#fbd9b5")
    s.text(-2190, 648, "Lahey's car in the gate", 50, INK, "start", 600, halo="#fbd9b5")

    s.text(VX + 64, 2958, "Sunnyvale", 150, INK, "start", 800)
    s.text(VX + 64, 2818, "The whole park from above. 1 unit = 1 inch.", 78, "#52606d", "start")
    s.path([(2260, 2768), (2260, 2958)], INK, 18)
    s.add(f'<path d="M{2260 - VX} {VTOP - 3008} l-48 84 h96 Z" fill="{INK}"/>')
    s.text(2160, 2878, "N", 100, INK, weight=800)

    top = -3120
    items = [
        [("door", ORANGE, "1", "Door you buy"), ("dash", TEAL, "", "Loop for training zombies"), ("dots", TEAL, "", "Shortcut")],
        [("dot", RED, "", "Zombies come up here"), ("dot", BLUE, "", "Players start here"), ("door", "#2b8a3e", "P", "Perk machine")],
        [("door", "#8a5a00", "?", "Mystery box spot"), ("door", "#b08900", "!", "Power switch"), ("door", PURPLE, "PP", "Pack-a-Punch"),
         ("door", "#343a40", "G", "Gun on a wall")],
        [("fill", "#ffd591", "", "Trailer you can enter"), ("fill", "#7f8f9e", "", "Closed trailer"), ("fill", "#4a4644", "", "Burned-out trailer")],
    ]
    for c, column in enumerate(items):
        x = VX + 90 + (0, 1330, 2620, 3850)[c]
        for k, (kind, colour, label, words) in enumerate(column):
            y = top - 60 - k * 140
            if kind in ("dot", "door"):
                s.dot(x + 50, y, 30 if kind == "dot" else 50, colour, label, 54 if len(label) < 2 else 44)
            elif kind == "fill":
                s.rect(x, y - 40, x + 104, y + 40, colour, "#3e4c59", 6)
            else:
                s.path([(x, y), (x + 106, y)], colour, 16, dash="4 36" if kind == "dots" else "40 30")
            s.text(x + 146, y, words, 70, INK, "start")
    y = top - 540
    s.path([(VX + 90, y + 30), (VX + 90, y), (VX + 90 + 768, y), (VX + 90 + 768, y + 30)], INK, 12)
    s.text(VX + 910, y + 10, "768 units: one trailer, 64 ft or about 20 m", 70, INK, "start")
    s.add("</svg>")
    return "\n".join(s.out) + "\n"


# --- Run ----------------------------------------------------------------------------------

def main():
    problems, narrow = check()
    for r in ROUTES:
        print(f"  {r.key:>2} {r.name}: {route_length(r):.0f} units, narrowest {narrow[r.key]}")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All checks passed.")

    SVG_FILE.write_text(picture(), encoding="utf-8", newline="\n")
    print("Wrote", SVG_FILE.relative_to(ROOT))
    if "3d" in sys.argv:  # the 3D version was for planning. The game has taken over, so it only changes when asked
        import scene  # needs this file, so it can only be loaded here
        WALK_FILE.write_text(scene.page(WALK_TEMPLATE.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print("Wrote", WALK_FILE.relative_to(ROOT))
    if DOC_FILE.exists():
        doc = DOC_FILE.read_text(encoding="utf-8")
        for key, body in {"map": "```text\n" + text_map() + "\n```", **tables(narrow)}.items():
            pattern = rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)"
            doc, n = re.subn(pattern, lambda m: m[1] + body + "\n" + m[2], doc, flags=re.S)
            if n != 1:
                sys.exit(f"docs/LAYOUT.md needs exactly one '{key}' block, found {n}")
        DOC_FILE.write_text(doc, encoding="utf-8", newline="\n")
        print("Updated", DOC_FILE.relative_to(ROOT))


if __name__ == "__main__":
    main()

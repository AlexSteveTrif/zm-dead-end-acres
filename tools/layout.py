"""Draw and check the map layout.

Run from the project folder:  py tools/layout.py

Every size and position lives in this file. The script checks the layout, then redraws
docs/sunnyvale-map.svg and the generated parts of docs/LAYOUT.md. Add "3d" to rebuild
docs/sunnyvale-3d.html as well.

Sizes are Radiant units (1 unit = 1 inch). X runs west to east, Y runs south to north,
and (0, 0) is on the lane in front of Julian's trailer.
"""
import json
import random
import re
import sys
from collections import deque, namedtuple
from itertools import combinations
from math import cos, hypot, pi, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "sunnyvale-map.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"
WALK_FILE = ROOT / "docs" / "sunnyvale-3d.html"
WALK_TEMPLATE = ROOT / "tools" / "walk.html"

Zone = namedtuple("Zone", "key name colour ground")
Box = namedtuple("Box", "name x1 y1 x2 y2 height kind turn", defaults=(0,))  # turn: the way it faces, or how far it is turned
Door = namedtuple("Door", "n a b cost x1 y1 x2 y2")
Spot = namedtuple("Spot", "name x y how where")
Route = namedtuple("Route", "key name zone closed points")
Item = namedtuple("Item", "name kind zone x y yaw")
Shed = namedtuple("Shed", "name x1 y1 x2 y2 door at paint")  # door: the side it is on. at: where along that side it starts
Hoop = namedtuple("Hoop", "x y wide fire")  # you run through it going north or south. wide: how wide the lane is there
Jump = namedtuple("Jump", "x1 y1 x2 y2 style")  # a line of poles at shin height, between two posts
Yard = namedtuple("Yard", "x1 y1 x2 y2 back theme wall")  # a solid strip of clutter. back: the side the wall or fence is on. wall: the trailer, or the zone whose fence it is
Hole = namedtuple("Hole", "name door zone x y yaw")  # dug under a shut gate, on one side of it. yaw: the way out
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
    Zone("field_zone", "Catnap Acres", "#bfe3a0", [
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
    Zone("lane_zone", "Low Rent Lane", "#e9d8c0", [
        (-2048, -2080, -704, -1856),  # north side
        (-2048, -2272, -1920, -2080), # between the trailers
        (-1152, -2272, -1024, -2080),
        (-2048, -2496, -704, -2272),  # middle
        (-1728, -2688, -1600, -2496),
        (-832, -2688, -704, -2496),
        (-2048, -2880, -704, -2688),  # along the back fence
    ]),
    Zone("dump_zone", "The Dump", "#e4dccb", [
        (-640, -2672, 1024, -1856),
        (-640, -2880, -160, -2672),  # either side of High Rent
        (224, -2880, 1024, -2672),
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
    Door(1, "start_zone", "row_zone", 750, -224, -448, -32, -384),
    Door(2, "start_zone", "office_zone", 750, 32, 832, 224, 896),
    Door(3, "start_zone", "gate_zone", 750, -1280, 544, -1216, 736),
    Door(4, "gate_zone", "field_zone", 1000, -1488, 384, -1328, 448),
    Door(5, "row_zone", "field_zone", 1000, -1344, -880, -1280, -720),
    Door(6, "row_zone", "dump_zone", 1000, 32, -1856, 224, -1792),
    Door(7, "field_zone", "lane_zone", 1000, -1824, -1856, -1664, -1792),
    Door(8, "office_zone", "docks_zone", 1000, 256, 1344, 320, 1504),
    Door(9, "docks_zone", "row_zone", 1000, 1120, 256, 1280, 320),
    Door(10, "gate_zone", "office_zone", 1000, -1280, 1232, -1216, 1392),
    Door(11, "dump_zone", "still_zone", 1250, 1024, -2560, 1088, -2368),
    Door(12, "gate_zone", "camp_zone", 1000, -2000, 1472, -1840, 1536),
    Door(13, "camp_zone", "office_zone", 1000, -1280, 2144, -1216, 2304),
    Door(14, "row_zone", "still_zone", 750, 1216, -1856, 1408, -1792),
    Door(15, "lane_zone", "dump_zone", 1000, -704, -2464, -640, -2304),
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
    Box("Marguerite's", 256, 1088, 1024, 1280, 168, "open"),
    Box("Cory and Trevor's", 256, 576, 1024, 768, 168, "closed"),
    Box("Ray's old trailer", 256, 64, 1024, 256, 168, "burned"),
    Box("Tyrone's", 256, -448, 1024, -256, 168, "open"),
    Box("Phil Collins'", 256, -960, 1024, -768, 168, "open"),
    Box("Mrs. Peterson's", 256, -1472, 1024, -1280, 168, "closed"),
    Box("Sam Losco's", -1728, -320, -1536, 448, 168, "closed"),
    Box("For rent", -2112, -320, -1920, 448, 168, "closed"),
    Box("For rent too", -2496, -320, -2304, 448, 168, "closed"),
    Box("The Ice Box", -1920, -2272, -1152, -2080, 168, "open"),
    Box("Randy's", -1024, -2272, -704, -2080, 168, "closed"),
    Box("Suds and Snacks", -1600, -2688, -832, -2496, 168, "open"),
    Box("For rent, as is", -2048, -2688, -1728, -2496, 168, "closed"),
    Box("High Rent", -160, -2864, 224, -2672, 168, "open"),
]
LIFT = {"High Rent": 64}  # this one stands on crushed cars, so everything about it is this much higher

RAISED = [
    Box("Julian's deck", -1024, -64, -832, 128, FLOOR, "deck"),
    Box("Bar deck", -832, -64, -448, 128, FLOOR, "deck"),
    Box("Guest shed floor", -2184, -824, -1912, -616, 16, "deck"),
    Box("Mattress ring", -896, 2064, -640, 2320, FLOOR, "ring"),
    Box("Ice Box landing, north", -1856, -2080, -1760, -1984, FLOOR, "deck"),
    Box("Ice Box landing, south", -1312, -2368, -1216, -2272, FLOOR, "deck"),
    Box("Suds landing, north", -1008, -2496, -912, -2400, FLOOR, "deck"),
    Box("Suds landing, south", -1520, -2784, -1424, -2688, FLOOR, "deck"),
    Box("High Rent landing, west", -256, -2816, -160, -2720, FLOOR + 64, "deck"),
    Box("High Rent landing, east", 224, -2816, 320, -2720, FLOOR + 64, "deck"),
]
# Steps climb in rises of 8, each 16 deep, toward the side given. The top one is a landing as deep as whatever is left.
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
    Box("Tyrone's front steps", 320, -576, 448, -448, FLOOR, "n"),
    Box("Tyrone's back steps", 704, -256, 832, -128, FLOOR, "s"),
    Box("Phil's back steps", 784, -768, 912, -640, FLOOR, "s"),
    Box("Phil's front steps", 336, -1088, 464, -960, FLOOR, "n"),
    Box("Marguerite's front steps", 400, 1280, 528, 1408, FLOOR, "s"),
    Box("Marguerite's back steps", 736, 960, 864, 1088, FLOOR, "n"),
    Box("Ice Box steps, north", -1760, -2080, -1664, -1984, FLOOR, "w"),
    Box("Ice Box steps, south", -1408, -2368, -1312, -2272, FLOOR, "e"),
    Box("Suds steps, north", -1104, -2496, -1008, -2400, FLOOR, "e"),
    Box("Suds steps, south", -1424, -2784, -1328, -2688, FLOOR, "w"),
    Box("High Rent stairs, west", -480, -2816, -256, -2720, FLOOR + 64, "e"),
    Box("High Rent stairs, east", 320, -2816, 544, -2720, FLOOR + 64, "w"),
]
# The cats' rooms: sheds with one open doorway, 96 wide. The guest shed, with two, is built from boxes below
SHEDS = [
    Shed("The Nap Room", -2416, -1328, -2224, -1136, "E", -1280, "boards_plum"),
    Shed("The Snack Bar", -2208, -1616, -2032, -1456, "N", -2168, "boards_yellow"),
    Shed("Zoomies", -1856, -1616, -1680, -1456, "N", -1816, "boards_pink"),
    Shed("Spa Day", -1632, -1296, -1456, -1120, "W", -1256, "boards_teal"),
    Shed("Time Out", -1728, -672, -1552, -512, "S", -1688, "boards_green"),
]
# The obstacle course. Hoops and poles stop nobody. Only the stands that hold them up are solid
HOOPS = [Hoop(-1816, -640, 176, False), Hoop(-1720, -1304, 176, False), Hoop(-2128, -1320, 192, False), Hoop(-1944, -1536, 176, True)]
CLEAR = 112  # how much of a hoop is open
JUMPS = [Jump(-1904, -752, -1768, -752, "poles"), Jump(-2320, -648, -2192, -648, "brush"), Jump(-1456, -1144, -1344, -1144, "poles"), Jump(-2120, -1792, -2120, -1616, "spread"),
         Jump(-1928, -992, -1776, -992, "spread"), Jump(-1536, -128, -1408, -128, "brush")]
TUNNEL = (-1408, -224, -1280, -32)  # 96 wide inside
ARCH_Y = 300  # the sign over the path, just inside Door 4


def course():
    """The solid parts of the course."""
    for n, h in enumerate(HOOPS):
        for side, x1, x2 in (("left", h.x - h.wide // 2, h.x - CLEAR // 2), ("right", h.x + CLEAR // 2, h.x + h.wide // 2)):
            yield Box(f"Hoop {n + 1}, {side} stand", x1, h.y - 8, x2, h.y + 8, 92, "hoop")
    for n, j in enumerate(JUMPS):
        flat = j.y1 == j.y2
        for side, a in (("first", 0), ("second", 1)):
            at = ((j.x1, j.x2 - 8) if flat else (j.y1, j.y2 - 8))[a]
            yield Box(f"Jump {n + 1}, {side} post", *((at, j.y1 - 8, at + 8, j.y1 + 8) if flat else (j.x1 - 8, at, j.x1 + 8, at + 8)), 50, "jump")
    x1, y1, x2, y2 = TUNNEL
    yield Box("Play tunnel, west side", x1, y1, x1 + 16, y2, 110, "tunnel")
    yield Box("Play tunnel, east side", x2 - 16, y1, x2, y2, 110, "tunnel")
    yield Box("Arch, west post", -1536, ARCH_Y - 4, -1528, ARCH_Y + 4, 208, "arch")
    yield Box("Arch, east post", -1288, ARCH_Y - 4, -1280, ARCH_Y + 4, 208, "arch")


def shed_walls(s):
    """The four walls of a shed, with a gap where its doorway is."""
    x1, y1, x2, y2, a, b = *s[1:5], s.at, s.at + 96
    sides = {"S": [(x1 + 8, y1, x2 - 8, y1 + 8)], "N": [(x1 + 8, y2 - 8, x2 - 8, y2)], "W": [(x1, y1, x1 + 8, y2)], "E": [(x2 - 8, y1, x2, y2)]}
    r = sides[s.door][0]
    sides[s.door] = [(r[0], r[1], a, r[3]), (b, r[1], r[2], r[3])] if s.door in "SN" else [(r[0], r[1], r[2], a), (r[0], b, r[2], r[3])]
    return [Box(f"{s.name}, {side} wall {n + 1}", *r, 104, "shedwall") for side, parts in sides.items() for n, r in enumerate(parts)]



PROPS = [
    Box("Ricky's car", -736, -352, -512, -264, 56, "duchess"),
    Box("Tyrone's car", 160, -256, 256, -32, 66, "wagon_tan"),
    Box("Hockey net, west", -1016, 504, -968, 600, 48, "net", 0),
    Box("Hockey net, east", -464, 504, -416, 600, 48, "net", 180),
    Box("Picnic table, yard", 448, 512, 576, 576, 32, "table"),
    Box("Phil's taxi", -172, -1608, 52, -1512, 63, "sedan_cab", 75),
    Box("Roc Pile van", -576, -1248, -368, -1152, 90, "van_brown"),
    Box("Picnic table, row", 552, -640, 680, -576, 32, "table"),
    Box("Boat on a trailer", 632, -1056, 888, -960, 70, "boat_red"),
    Box("Couch and fridge", 560, -1792, 752, -1728, 60, "couch"),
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
    Box("Picnic table, gate east", -1376, 1376, -1280, 1440, 32, "table"),
    Box("Picnic table, gate west", -2432, 1408, -2304, 1472, 32, "table"),
    Box("Guest shed, west wall", -2192, -832, -2184, -608, 112, "boards"),
    Box("Guest shed, east wall", -1912, -832, -1904, -608, 112, "boards"),
    Box("Guest shed, front left", -2184, -832, -2096, -824, 112, "boards"),
    Box("Guest shed, front right", -2000, -832, -1912, -824, 112, "boards"),
    Box("Guest shed, back left", -2184, -616, -2024, -608, 112, "boards"),
    Box("Guest shed, back right", -1928, -616, -1912, -608, 112, "boards"),
    Box("Bunk bed", -2184, -656, -2104, -616, 76, "bunk"),
    Box("Shelves", -1936, -800, -1912, -704, 76, "shelves"),
    Box("Camp stove", -2184, -808, -2144, -752, 40, "stove"),
    Box("Barb's flower bed", -224, 2016, 224, 2304, 24, "flowers"),
    Box("Boat on the shore", 1272, 880, 1368, 1120, 53, "boat_green"),
    Box("Second boat", 1400, 928, 1496, 1168, 34, "upturned"),
    Box("Crushed cars, corner", -640, -2880, -528, -2640, 110, "carstack"),
    Box("Garbage mountain", -352, -2520, 400, -2152, 300, "mountain"),
    Box("The Long Nap", 592, -2368, 784, -2256, 132, "sleeper"),
    Box("Pump house", 1472, -2592, 1728, -2336, 136, "pump"),
    Box("Fuel tank", 1920, -2240, 2048, -2112, 88, "tank"),
    Box("Motorhome", -2024, 1984, -1680, 2112, 121, "rv_stripe"),
    Box("Tent", -2400, 2368, -2272, 2496, 72, "tent"),
    Box("Second tent", -1472, 2368, -1344, 2464, 72, "tent"),
    Box("Picnic table, camp", -2240, 1632, -2112, 1696, 32, "table"),
    Box("Camp fire", -2240, 2240, -2176, 2304, 24, "fire"),
    Box("Jacob's porch", -360, -448, -280, -400, FLOOR, "porch"),
    Box("Donny's porch", -376, -1472, -296, -1424, FLOOR, "porch"),
    Box("Mrs. Peterson's porch", 480, -1280, 560, -1232, FLOOR, "porch"),
    Box("Barb's porch", 800, 1552, 880, 1600, FLOOR, "porch"),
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
    Box("Sofa, Julian's addition", -1200, 272, -1104, 312, 36, "sofa"),
    # Low tables in front of the couches, for movies and novels. Each box goes up to the couch, and leaves 96 or more to run past
    Box("Coffee table, start trailer", -744, 248, -672, 272, 20, "coffee"), Box("Coffee table, Julian's addition", -1184, 248, -1120, 272, 20, "coffee"), Box("TV table, Julian's addition", -1168, -32, -1104, -8, 20, "coffee"),
    Box("Coffee table, studio", -368, -1104, -312, -1080, 20, "coffee"), Box("Coffee table, salon", -600, 1008, -536, 1032, 20, "coffee"), Box("Coffee table, Marguerite's", 720, 1208, 768, 1232, 20, "coffee"),
    Box("Coffee table, Tyrone's", 512, -320, 584, -304, 20, "coffee"), Box("Coffee table, Phil's", 512, -832, 584, -816, 20, "coffee"),
    Box("Bookcase, Julian's addition", -1208, 104, -1184, 144, 48, "bookcase"),
    Box("Television, Julian's addition", -1176, -56, -1096, -32, 60, "television"),
    Box("Speakers, studio", -1016, -1016, -984, -968, 64, "speakers"),
    Box("Sofa, studio", -400, -1144, -304, -1104, 36, "sofa"),
    Box("Bookcase, office", -320, 1632, -280, 1656, 48, "bookcase"),
    Box("Bookcase, salon", -1016, 1000, -992, 1040, 48, "bookcase"),
    Box("Drinks machine", -480, 1432, -440, 1472, 80, "vending"),
    # Yard clutter
    Box("Washing line, Julian's lot", -1200, -232, -1072, -216, 72, "laundry"),
    Box("Washing line, behind Tyrone's", 664, 24, 792, 40, 72, "laundry"),
    Box("Washing line, end of the lane", 352, 1872, 480, 1888, 72, "laundry"),
    Box("Paddling pool, Julian's lot", -1016, -440, -952, -376, 16, "pool"),
    Box("Paddling pool, by the lake", 912, -1240, 976, -1176, 16, "pool"),
    Box("Grill, Julian's lot", -1160, -376, -1136, -352, 40, "grill"),
    Box("Bar", -792, 64, -648, 128, 80, "bar"),
    Box("Weight bench", -552, 64, -464, 128, 80, "gym"),
    Box("Heavy bag", -1016, 72, -960, 128, 80, "bag"),
    Box("Grill, end of the lane", 624, 2488, 648, 2512, 40, "grill"),
    Box("Chairs, Julian's lot", -1208, -96, -1144, -56, 36, "chairs"),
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
    Box("Firewood, camp", -2432, 1760, -2384, 1856, 40, "logs"),
    Box("Kayaks", 1688, 1520, 1728, 1720, 40, "kayaks"),
    Box("Pallets, power yard", 1856, -2864, 1984, -2800, 48, "pallets"),
    Box("Drums, power yard", 1104, -2160, 1168, -2096, 36, "drums"),
    Box("Generator", 2032, -2112, 2096, -2064, 48, "generator"),
    Box("Scrap heap, east", 864, -2000, 1016, -1864, 72, "scrapheap"),
    Box("Crushed cars, west", -640, -2256, -528, -2016, 110, "carstack"),
    Box("Pickup, gate", -2424, 1064, -2328, 1288, 73, "pickup_two"),
    Box("Little red car", -1232, -1672, -1136, -1488, 53, "hatch_red"),
    # What makes it look lived in
    *(Box(f"Streetlight {n + 1}", x, y, x + 16, y + 16, 248, "streetlight") for n, (x, y) in enumerate(((-256, -736), (-256, 1216), (-608, 816), (1456, -432), (-1296, 1104), (240, 232), (-256, 1840), (-1168, -2064), (-720, -2720)))),
    Box("Yard sale, first table", 448, 264, 560, 304, 40, "sale"),
    Box("Yard sale, second table", 464, 400, 568, 440, 40, "sale"),
    Box("White chairs, row", 512, -1040, 608, -976, 36, "seats"),
    Box("White chairs, behind Marguerite's", 656, 784, 752, 848, 36, "seats"),
    Box("Swing set", 816, -1712, 976, -1632, 92, "swings"),
    Box("Vegetable garden", -800, -952, -608, -904, 24, "garden"),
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
    # What blocks the road, so you have to go round a trailer or through one
    Box("Half a house", -256, -1056, 256, -896, 176, "halfhouse"),
    Box("Fallen spruce", -256, 1600, 256, 1728, 150, "spruce"),
    # Traffic. The turned ones never finished their three-point turn
    Box("Black coupe", -736, -256, -512, -168, 58, "coupe_mean"),
    Box("Bathtub kart", -1104, -344, -992, -288, 44, "kart_tub"),
    Box("Covered car by the bar", -256, 144, -160, 368, 67, "covered_car"),
    Box("Bread van", -140, 568, 68, 664, 90, "van_white", 24),
    Box("Yellow hatchback", -76, 416, 116, 512, 53, "hatch_yellow", 100),
    Box("Red convertible, entrance road", -872, 736, -648, 832, 44, "roadster_red"),
    Box("Burning pickup, row", -42, -698, 182, -602, 72, "flipped", -35),
    Box("Crates, row", 160, -1736, 240, -1608, 56, "stack"),
    Box("Green wagon, office lane", -172, 1032, 52, 1128, 66, "wagon_green", 60),
    Box("Skip, office lane", 32, 1344, 160, 1472, 60, "skip"),
    Box("Camper van, gate", -2064, 736, -1856, 832, 112, "camper_van"),
    Box("Wagon, gate", -1744, 736, -1520, 832, 66, "wagon_green"),
    Box("Roadblock, gate", -1888, 576, -1760, 640, 40, "roadblock"),
    Box("Steel pickup, gate", -1376, 864, -1280, 1088, 82, "steel_pickup"),
    Box("Smoker, gate", -1760, 1360, -1568, 1472, 64, "smoker"),
    Box("Yellow hatchback, lane", -1360, -1952, -1168, -1856, 53, "hatch_yellow"),
    Box("Dead sedan, lane", -1136, -2880, -912, -2792, 56, "sedan_wreck"),
    # Along the lake
    Box("Boat on a cradle", 1102, -108, 1358, -12, 60, "boat_green", 70),
    Box("Net rack, path", 1168, -576, 1296, -448, 84, "netrack"),
    Box("Dinghy trailer", 1128, -908, 1352, -812, 60, "boat_red", -60),
    Box("Driftwood", 1184, -1392, 1344, -1296, 48, "driftwood"),
    Box("Traps, path", 1120, -1688, 1248, -1592, 52, "traps"),
    Box("Boat ribs, shore", 1168, 480, 1328, 608, 84, "boatribs"),
    Box("Net rack, shore", 1120, 1360, 1248, 1488, 84, "netrack"),
    Box("Traps, point", 1376, 1488, 1504, 1584, 52, "traps"),
    Box("Bait stand, docks", 656, 1392, 784, 1456, 84, "baitstand"),
    # The end of the lane
    Box("Announcer's table", -416, 2144, -320, 2240, 60, "announcer"),
    Box("Bleachers", -896, 2448, -640, 2504, 56, "bleachers"),
    Box("Gazebo", -96, 2448, 96, 2560, 120, "gazebo"),
    Box("Snack camper", -600, 2440, -376, 2544, 103, "camper_mint"),
    Box("Trampoline", 336, 2336, 480, 2480, 44, "trampoline"),
    Box("Potting bench", 712, 2080, 768, 2240, 60, "pottingbench"),
    Box("Lawn ornament stand", 400, 2064, 560, 2224, 60, "ornaments"),
    # Catnap Acres
    *(w for s in SHEDS for w in shed_walls(s)),
    *course(),
    Box("Giant can of cat food", -2032, -1336, -1808, -1128, 200, "catcan"),  # with its bowl beside it
    Box("Ramps", -2072, -1016, -1928, -968, 92, "aframe"),
    Box("The Sandbox", -1776, -1008, -1632, -864, 104, "litter"),
    Box("Check-in desk", -1392, -680, -1344, -560, 124, "checkin"),
    Box("Weave poles", -1456, -1048, -1440, -920, 54, "weave"),
    Box("Giant ball of yarn", -1576, -1480, -1496, -1400, 116, "bigyarn"),
    Box("Giant mouse", -2240, -496, -2144, -440, 68, "bigmouse"),
    Box("Catnip patch", -2432, -704, -2320, -584, 60, "catnip"),
    Box("Cat Bus", -2432, -912, -2304, -816, 54, "catcarts"),
    Box("Tractor", -2432, -1088, -2336, -944, 105, "cattractor"),
    Box("The High-Rise", -2432, -1528, -2336, -1384, 180, "cattower"),
    Box("Cat stands", -2432, -1760, -2376, -1528, 100, "catstand"),
    Box("Yarn pile", -2432, -560, -2360, -488, 90, "yarnpile"),
    Box("Winners' podium", -1992, -1792, -1896, -1752, 60, "podium"),
    Box("Judges' table", -1536, -1792, -1440, -1728, 60, "judges"),
    Box("Cat bunks", -2408, -1320, -2320, -1280, 40, "catbeds"),
    Box("Snack counter", -2200, -1608, -2112, -1568, 60, "snackbar"),
    Box("Cat wheel", -1848, -1608, -1808, -1520, 84, "catwheel"),
    Box("Toy bin", -1728, -1608, -1688, -1520, 40, "toybin"),
    Box("Tin bath", -1504, -1288, -1464, -1200, 40, "washtub"),
    Box("Naughty step", -1720, -560, -1632, -520, 44, "timeout"),
    # The Back Forty
    Box("Back Forty fence, north left", 640, -2600, 768, -2584, 72, "yardfence"),
    Box("Back Forty fence, north right", 896, -2600, 1024, -2584, 72, "yardfence"),
    Box("Bar shack", 880, -2872, 1008, -2808, 100, "barshack"),
    Box("Truck seat sofa", 688, -2872, 816, -2824, 40, "truckseat"),
    Box("Burn barrel", 792, -2736, 824, -2704, 40, "burnbarrel"),
    # Dumped cars and bags, packed round the edges of the Dump
    Box("Car on its nose", 560, -2456, 784, -2368, 96, "bags"),
    Box("Bags by the sleeper", 784, -2384, 848, -2256, 60, "bags"),
    Box("Steel pickup, dump", 592, -2256, 816, -2160, 82, "steel_pickup"),
    Box("Bags, behind High Rent west", -480, -2880, -160, -2816, 64, "bags"),
    Box("Bags, behind High Rent east", 224, -2880, 544, -2816, 64, "bags"),
    Box("Crushed cars, north", -496, -1968, -256, -1856, 110, "carstack"),
    Box("Bags, west gate", -640, -2624, -560, -2480, 56, "bags"),
    # Low Rent Lane and the power yard
    Box("Randy's porch", -904, -2320, -824, -2272, FLOOR, "porch"),
    Box("Copper still", 1440, -2880, 1664, -2768, 110, "copperstill"),
    Box("Crates, power yard", 1232, -2368, 1360, -2240, 72, "stack"),
    # The camp
    Box("Log wall", -1760, 1712, -1568, 1776, 60, "logwall"),
    *(Box(f"Camp tree {n + 1}", x, y, x + 24, y + 24, 320, "tree") for n, (x, y) in enumerate(((-2136, 1816), (-1520, 1904), (-2208, 2112), (-1848, 2256), (-1632, 2384), (-1448, 1632)))),
    # Inside the trailers that opened up
    Box("Goal, Ice Box", -1912, -2208, -1880, -2144, 44, "net", 0),
    Box("Washing machines", -1560, -2536, -1240, -2504, 48, "washers"),
    Box("Dryers", -1312, -2680, -1056, -2648, 72, "dryers"),
    Box("Snack machine, Suds", -880, -2680, -840, -2640, 80, "vending"),
    Box("Pop machine, Suds", -880, -2632, -840, -2592, 80, "vending"),
    Box("Gum machine, Suds", -880, -2584, -840, -2544, 80, "vending"),
    Box("Hammock chair, High Rent", 144, -2856, 208, -2824, 50, "readingnook"),
    Box("Paint cans, High Rent", -120, -2856, -56, -2832, 40, "paintshelf"),
    Box("Sofa, Tyrone's", 480, -304, 616, -264, 36, "sofa"),
    Box("Television, Tyrone's", 504, -440, 584, -416, 60, "television"),
    Box("Bed, Tyrone's", 960, -368, 1016, -280, 48, "bed"),
    Box("Kitchen, Tyrone's", 840, -440, 952, -400, 40, "kitchen"),
    Box("Snack machine, Tyrone's", 280, -304, 320, -264, 80, "vending"),
    Box("Sofa, Phil's", 480, -816, 616, -776, 36, "sofa"),
    Box("Kitchen, Phil's", 640, -952, 752, -912, 40, "kitchen"),
    Box("Fridge, Phil's", 752, -952, 792, -912, 82, "fridge"),
    Box("Television, Phil's", 504, -952, 584, -928, 60, "television"),
    Box("Sofa, Marguerite's", 632, 1232, 768, 1272, 36, "sofa"),
    Box("Bookcase, Marguerite's", 616, 1096, 680, 1120, 48, "bookcase"),  # it slides to the inner wall when all the novels are found, so its box goes that far
    Box("Bed, Marguerite's", 960, 1136, 1016, 1224, 48, "bed"),
    Box("Pop machine, Marguerite's", 560, 1232, 600, 1272, 80, "vending"),
]

# Inside the trailers you can enter
ROOMS = [
    (-1016, 136, -264, 312), (-1208, -56, -1032, 312),
    (-1016, -1144, -264, -968),
    (-1016, 968, -264, 1144), (-1016, 1480, -264, 1656),
    (264, -440, 1016, -264), (264, -952, 1016, -776), (264, 1096, 1016, 1272),
    (-1912, -2264, -1160, -2088), (-1592, -2680, -840, -2504),
    (-152, -2856, 216, -2680),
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
    ("Tyrone's front door", 336, -448, 432, -440), ("Tyrone's back door", 720, -264, 816, -256),
    ("Phil's back door", 800, -776, 896, -768), ("Phil's front door", 352, -960, 448, -952),
    ("Marguerite's front door", 416, 1272, 512, 1280), ("Marguerite's back door", 752, 1088, 848, 1096),
    ("Ice Box door, north", -1856, -2088, -1760, -2080), ("Ice Box door, south", -1312, -2272, -1216, -2264),
    ("Suds door, north", -1008, -2504, -912, -2496), ("Suds door, south", -1520, -2688, -1424, -2680),
    ("High Rent door, west", -160, -2816, -152, -2720), ("High Rent door, east", 216, -2816, 224, -2720),
]
INNER_WALLS = [  # pairs, with an opening between each pair
    (-520, 136, -512, 176), (-520, 272, -512, 312),
    (-520, -1144, -512, -1136), (-520, -1040, -512, -968),
    (-776, -1144, -768, -1080), (-776, -984, -768, -968),
    (-648, 968, -640, 1008), (-648, 1104, -640, 1144),
    (-776, 1480, -768, 1520), (-776, 1616, -768, 1656),
    (656, -440, 664, -400), (656, -304, 664, -264),
    (624, -952, 632, -912), (624, -816, 632, -776),
    (608, 1096, 616, 1136), (608, 1232, 616, 1272),
]
RAILS = [(-1024, -64, -960, -56), (-832, -64, -448, -56), (-456, -56, -448, -32), (-456, 64, -448, 128),
         (-1864, -2080, -1856, -1976), (-1856, -1984, -1760, -1976), (-1216, -2376, -1208, -2272), (-1312, -2376, -1216, -2368),  # round the landings on Low Rent Lane
         (-912, -2496, -904, -2392), (-1008, -2400, -912, -2392), (-1528, -2784, -1520, -2688),
         (-256, -2720, -160, -2712, FLOOR + 64), (224, -2720, 320, -2712, FLOOR + 64)]  # a fifth number is how high it stands, if that isn't 48
ROPES = [(-896, 2312, -640, 2320), (-896, 2064, -640, 2072), (-896, 2072, -888, 2144), (-896, 2240, -888, 2312), (-648, 2072, -640, 2144), (-648, 2240, -640, 2312)]
GLASS = [(-264, 144, -256, 304), (-784, 128, -656, 136), (-496, 128, -432, 136), (-616, 312, -536, 320), (-1096, 312, -1040, 320), (-264, -1136, -256, -1072), (-264, 976, -256, 1136), (-264, 1488, -256, 1584),
         (256, -432, 264, -272), (1016, -432, 1024, -272), (256, -880, 264, -784), (256, 1104, 264, 1264), (-1520, -2504, -1440, -2496),
         (-112, -2680, -32, -2672), (96, -2680, 176, -2672)]

# Boarded-up windows in trailers you can't enter. Zombies climb out of them into the yards.
# Each is a gap in the wall, 64 wide. The spawn with the same name is inside the trailer behind it
WINDOWS = {
    "W1": (-832, -456, -768, -448), "W2": (256, 128, 264, 192), "W3": (320, 576, 384, 584),
    "W4": (-672, -640, -608, -632), "W5": (-832, -1480, -768, -1472), "W7": (736, -1288, 800, -1280),
    "W9": (-2048, 440, -1984, 448), "W10": (-1664, -320, -1600, -312), "W11": (-1544, 32, -1536, 96),
    "W13": (608, 1600, 672, 1608), "W15": (-2000, -2504, -1936, -2496), "W16": (-1840, -2688, -1776, -2680),
}
SPAWNS = {
    "start_zone": [
        Spot("W1", -800, -528, "window", "Out of Jacob's, into the back of Julian's lot"),
        Spot("W2", 336, 160, "window", "Out of the burned trailer, onto the lane"),
        Spot("W3", 352, 656, "window", "Out of Cory and Trevor's, into the yard across the lane"),
        Spot("A3", -1144, -312, "ground", "West end of Julian's lawn"),
        Spot("A4", 384, 384, "ground", "Yard across the lane"),
        Spot("A5", -1072, 720, "ground", "Entrance road, by Door 3"),
        Spot("A6", 176, 736, "ground", "In front of Cory and Trevor's"),
        Spot("A7", -1184, -128, "ground", "Corner of the lawn, by the addition"),
        Spot("A8", -616, 784, "ground", "Halfway down the entrance road"),
        Spot("A9", -424, 184, "floor", "Up through the floor of Julian's, by the bed"),
        Spot("A10", -1152, 104, "floor", "Up through the floor of Julian's addition"),
    ],
    "row_zone": [
        Spot("W4", -640, -560, "window", "Out of the back of Jacob's"),
        Spot("W5", -800, -1552, "window", "Out of Donny's, behind J-Roc's"),
        Spot("W7", 768, -1360, "window", "Out of Mrs. Peterson's"),
        Spot("B1", -176, -1720, "ground", "South end of the lane"),
        Spot("B2", 944, -544, "ground", "Beside Tyrone's"),
        Spot("B3", 1392, 144, "ground", "North end of the lake path"),
        Spot("B4", 1328, -1696, "ground", "South end of the lake path"),
        Spot("B5", -1192, -1392, "ground", "Behind J-Roc's"),
        Spot("B6", 896, -64, "ground", "Yard behind Tyrone's"),
        Spot("B7", -528, -760, "ground", "Beside J-Roc's"),
        Spot("B8", 176, -1160, "ground", "Behind the half house"),
        Spot("B9", 912, -1120, "ground", "Behind Phil Collins'"),
        Spot("B10", 1400, -800, "ground", "Water's edge, on the lake path"),
        Spot("B11", 352, -600, "ground", "Between Tyrone's and Phil Collins'"),
        Spot("B12", 672, -40, "ground", "West end of the yard behind Tyrone's"),
        Spot("B13", 712, -1528, "ground", "Behind Mrs. Peterson's"),
    ],
    "gate_zone": [
        Spot("W9", -2016, 368, "window", "Out of the rental trailer"),
        Spot("C1", -2320, 912, "ground", "Beside the Sunnyvale sign"),
        Spot("C2", -1440, 832, "ground", "East side of the lot"),
        Spot("C3", -2240, 1400, "ground", "West side of the lot"),
        Spot("C4", -1472, 1280, "ground", "Behind the burger RV"),
        Spot("C5", -1824, 512, "ground", "South side of the entrance road"),
        Spot("C6", -2368, 488, "ground", "South-west corner, in front of the other rental"),
    ],
    "field_zone": [
        Spot("W10", -1632, -240, "window", "Out of the back end of Sam Losco's"),
        Spot("W11", -1616, 64, "window", "Out of the side of Sam Losco's, onto the path"),
        Spot("D1", -2336, -416, "ground", "North-west corner"),
        Spot("D2", -1440, -1664, "ground", "South-east corner"),
        Spot("D3", -2320, -1696, "ground", "South-west corner"),
        Spot("D4", -1424, -480, "ground", "North-east corner"),
        Spot("D5", -1840, -448, "ground", "Behind the guest shed"),
        Spot("D6", -2256, -1040, "ground", "By the tractor"),
        Spot("D7", -1408, 240, "ground", "On the path"),
        Spot("D8", -1408, -1232, "ground", "Behind Spa Day"),
        Spot("D9", -2376, -1240, "ground", "Nook in the west fence"),
    ],
    "office_zone": [
        Spot("E1", -1120, 1760, "ground", "Behind the office"),
        Spot("E2", -768, 2384, "ground", "Behind the mattress ring"),
        Spot("E3", 672, 2368, "ground", "North-east corner"),
        Spot("E4", 672, 1968, "ground", "Beside Barb's"),
        Spot("E5", -1136, 1216, "ground", "Yard, west end"),
        Spot("E6", 176, 992, "ground", "South end of the lane"),
        Spot("E7", 0, 1792, "ground", "Behind the fallen spruce"),
        Spot("E8", -192, 1520, "ground", "In front of the fallen spruce"),
        Spot("E9", -1136, 2464, "ground", "Corner behind the mattress ring"),
        Spot("E10", 400, 2520, "ground", "Back fence, behind Barb's flower bed"),
        Spot("E11", -680, 2528, "ground", "Back fence, behind the mattress ring"),
        Spot("E12", 728, 2520, "ground", "Far corner, behind Barb's"),
    ],
    "docks_zone": [
        Spot("W13", 640, 1680, "window", "Out of Barb's"),
        Spot("F1", 1440, 416, "ground", "South end of the shore"),
        Spot("F2", 928, 832, "ground", "Yard behind Marguerite's"),
        Spot("F3", 1120, 1760, "ground", "North end of the shore"),
        Spot("F4", 1648, 1712, "ground", "Water's edge"),
        Spot("F5", 960, 1440, "ground", "Between Barb's and Marguerite's"),
        Spot("F6", 1648, 832, "ground", "The point"),
        Spot("F7", 2136, 1400, "ground", "End of the dock"),
    ],
    "lane_zone": [
        Spot("W15", -1968, -2576, "window", "Out of the trailer for rent, into the middle of the lane"),
        Spot("W16", -1808, -2608, "window", "Out of the trailer for rent, onto the back lane"),
        Spot("L1", -1984, -1968, "ground", "North-west corner"),
        Spot("L2", -768, -1936, "ground", "North-east corner"),
        Spot("L3", -1664, -2592, "ground", "Between the trailers"),
        Spot("L4", -1088, -2176, "ground", "Between the Ice Box and Randy's"),
        Spot("L5", -768, -2832, "ground", "South-east corner"),
        Spot("L6", -1960, -2848, "ground", "West end of the back fence"),
        Spot("L7", -1504, -2848, "ground", "Back fence, behind Suds and Snacks"),
        Spot("L8", -744, -2056, "ground", "Corner in front of Randy's"),
        Spot("L9", -1960, -1904, "ground", "North fence, in front of the Ice Box"),
    ],
    "dump_zone": [
        Spot("G1", -416, -2432, "ground", "West side, by the gate to the lane"),
        Spot("G2", -96, -2584, "ground", "Below High Rent"),
        Spot("G3", 928, -2080, "ground", "North-east corner"),
        Spot("G4", 944, -2272, "ground", "Behind the sleeper"),
        Spot("G5", 480, -2560, "ground", "South-east side of the mountain"),
        Spot("G6", -384, -2064, "ground", "North-west side of the mountain"),
        Spot("G7", 704, -2688, "ground", "Inside the Back Forty"),
        Spot("G8", 464, -2096, "ground", "Below the semi-trailer"),
        Spot("G9", -512, -2784, "ground", "Corner west of High Rent"),
        Spot("G10", 952, -2776, "ground", "Corner behind the Back Forty"),
        Spot("G11", -608, -1912, "ground", "North-west corner"),
        Spot("G12", 288, -2688, "ground", "Beside High Rent, on the east side"),
    ],
    "still_zone": [
        Spot("S1", 1376, -2656, "ground", "Beside the landing pad"),
        Spot("S2", 1920, -2720, "ground", "South-east corner"),
        Spot("S3", 1600, -2144, "ground", "North side"),
        Spot("S4", 1760, -2704, "ground", "Behind the pump house"),
        Spot("S5", 1176, -2352, "ground", "West side, by the crates"),
        Spot("S6", 2080, -2144, "ground", "North-east corner"),
        Spot("S7", 1160, -2808, "ground", "Behind the landing pad"),
        Spot("S8", 2048, -2808, "ground", "South fence, behind the pump house"),
    ],
    "camp_zone": [
        Spot("H1", -2352, 2144, "ground", "West side, by the trees"),
        Spot("H2", -1360, 1936, "ground", "East side"),
        Spot("H3", -2352, 1616, "ground", "South-west corner"),
        Spot("H4", -1320, 1568, "ground", "South-east corner"),
        Spot("H5", -1840, 2448, "ground", "North side"),
        Spot("H6", -2360, 2528, "ground", "North-west corner"),
        Spot("H7", -1320, 2520, "ground", "North-east corner"),
    ],
}

# A shut gate makes a dead end, and nobody should be able to sit in one with their back safe. So zombies dig their way in under
# every gate, on both sides, for as long as it's shut. The script closes the holes when the gate is bought
DIG = 24  # how far in front of the gate's invisible wall they come up


def holes_under(d):
    x, y, across = (d.x1 + d.x2) // 2, (d.y1 + d.y2) // 2, d.x2 - d.x1 > d.y2 - d.y1
    ends = ((x, d.y1 - DIG, 270), (x, d.y2 + DIG, 90)) if across else ((d.x1 - DIG, y, 180), (d.x2 + DIG, y, 0))
    here = lambda x, y: next(z.key for z in ZONES for r in z.ground if r[0] <= x < r[2] and r[1] <= y < r[3])
    return [Hole(f"T{d.n}{side}", d.n, here(a, b), a, b, yaw) for side, (a, b, yaw) in zip("ab", ends)]


GATE_SPAWNS = [h for d in DOORS for h in holes_under(d)]

STARTS = [Spot(f"P{i + 1}", x, -112, "", "") for i, x in enumerate((-288, -352, -416, -480))]

ROUTES = [  # found by tools/routes.py: every one is at least 96 wide
    Route("1", "Around the parked cars", "start_zone", True, [(-784, -256), (-776, -400), (-552, -400), (-464, -384), (-448, -160), (-520, -120), (-744, -120), (-784, -144)]),
    Route("19", "Around the pile-up", "start_zone", True, [(-200, 560), (-192, 664), (16, 744), (96, 728), (152, 488), (112, 320), (-64, 320)]),
    Route("2", "Over the bar deck and round the lot", "start_zone", True, [(-640, -112), (-800, -144), (-840, -184), (-880, -64), (-864, -8), (-624, 0), (-384, 8), (-336, -32), (-440, -120)]),
    Route("3", "Around Phil's, and through it", "row_zone", True, [(640, -1104), (968, -1096), (1080, -1008), (1056, -704), (904, -656), (840, -776), (824, -832), (504, -872), (400, -928), (416, -1040), (488, -1104)]),
    Route("20", "Around Tyrone's, and through it", "row_zone", True, [(896, -528), (528, -536), (440, -568), (384, -464), (400, -392), (728, -336), (760, -280), (808, -160), (824, -144), (1064, -224), (1112, -424), (1088, -504), (992, -536)]),
    Route("4", "Around Mrs. Peterson's", "row_zone", True, [(208, -1376), (192, -1216), (672, -1144), (1016, -1144), (1112, -1328), (1080, -1520), (960, -1568), (480, -1600), (200, -1536)]),
    Route("5", "Around J-Roc's, and through it", "row_zone", True, [(-1104, -1000), (-1096, -1184), (-960, -1272), (-896, -1152), (-880, -1096), (-792, -1040), (-480, -1088), (-392, -992), (-416, -880), (-496, -816), (-872, -816), (-1088, -904)]),
    Route("6", "Around the giant can", "field_zone", True, [(-1768, -1208), (-1776, -1088), (-2016, -1080), (-2096, -1112), (-2120, -1352), (-2072, -1400), (-1832, -1400), (-1736, -1352), (-1752, -1224)]),
    Route("21", "Around Zoomies, and through the ring of fire", "field_zone", True, [(-1768, -1664), (-1904, -1656), (-1936, -1536), (-1896, -1416), (-1696, -1400), (-1632, -1440), (-1632, -1640), (-1672, -1664)]),
    Route("7", "Around the guest shed", "field_zone", True, [(-2048, -568), (-2240, -576), (-2256, -848), (-2176, -904), (-1904, -904), (-1840, -816), (-1840, -592), (-1936, -560)]),
    Route("8", "Around the burger RV", "gate_zone", True, [(-2160, 1144), (-2152, 1272), (-1800, 1296), (-1520, 1240), (-1544, 1008), (-1680, 896), (-2032, 896), (-2120, 944), (-2168, 1072)]),
    Route("9", "Around Barb's flower bed", "office_zone", True, [(-272, 2160), (-264, 1968), (96, 1936), (272, 1984), (256, 2344), (-104, 2368), (-272, 2336)]),
    Route("16", "Around the mattress ring", "office_zone", True, [(-768, 2016), (-504, 2024), (-512, 2360), (-856, 2376), (-1040, 2352), (-1032, 2016)]),
    Route("10", "Around the boats", "docks_zone", True, [(1224, 1024), (1232, 1160), (1472, 1224), (1560, 1176), (1560, 928), (1448, 816), (1224, 840)]),
    Route("11", "Around the garbage mountain", "dump_zone", True, [(-400, -2304), (-392, -2568), (120, -2600), (440, -2560), (432, -2112), (-80, -2064), (-408, -2128)]),
    Route("12", "Around the sleeper", "dump_zone", True, [(544, -2304), (552, -2120), (824, -2096), (912, -2264), (872, -2448), (776, -2520), (512, -2496), (520, -2328)]),
    Route("22", "Up through High Rent", "dump_zone", True, [(32, -2632), (432, -2640), (528, -2728), (272, -2768), (-128, -2768), (-320, -2760), (-472, -2728), (-288, -2624)]),
    Route("23", "Around the Ice Box, and through it", "lane_zone", True, [(-1240, -2040), (-1184, -2008), (-1104, -2024), (-1128, -2376), (-1208, -2432), (-1360, -2416), (-1400, -2368), (-1328, -2328), (-1272, -2304), (-1280, -2224), (-1712, -2176), (-1808, -2120), (-1800, -2040), (-1384, -2000)]),
    Route("24", "Around Suds and Snacks, and through it", "lane_zone", True, [(-1200, -2456), (-968, -2464), (-984, -2560), (-1400, -2608), (-1472, -2656), (-1464, -2736), (-1344, -2784), (-1352, -2792), (-1552, -2832), (-1664, -2712), (-1632, -2432), (-1352, -2432)]),
    Route("14", "Around the pump house", "still_zone", True, [(1424, -2464), (1432, -2296), (1696, -2264), (1784, -2328), (1784, -2592), (1728, -2672), (1464, -2672), (1416, -2600)]),
    Route("15", "Around the motorhome", "camp_zone", True, [(-2072, 2048), (-2064, 2152), (-1816, 2176), (-1632, 2136), (-1648, 1936), (-1896, 1896), (-2072, 1952)]),
    Route("N", "North lap", "Julian's, Front Gate, Supervisor's Office", True, [(-200, 688), (80, 800), (80, 1208), (-248, 1312), (-1224, 1312), (-1448, 1216), (-1424, 744), (-1224, 640), (-248, 688)]),
    Route("W", "West lap", "Julian's, Trailer Row, Catnap Acres, Front Gate", True, [(-200, 600), (-152, 456), (-56, 240), (-200, -120), (-168, -808), (-1392, -776), (-1472, -640), (-1456, 48), (-1360, 640), (-296, 648)]),
    Route("E", "Lake lap", "Julian's, Supervisor's Office, The Docks, Trailer Row", True, [(-200, 688), (72, 792), (144, 1272), (200, 1312), (224, 1392), (520, 1408), (656, 1336), (1056, 1328), (1160, 1168), (1168, 704), (1120, 616), (1120, 440), (1200, 232), (1072, -200), (1112, -472), (880, -648), (760, -656), (680, -688), (488, -680), (24, -504), (-88, -480), (-200, -80), (-32, 288), (-224, 584)]),
    Route("S", "South lap", "Trailer Row, The Dump, Low Rent Lane, Catnap Acres", True, [(128, -1824), (8, -1992), (-408, -2128), (-544, -2384), (-760, -2440), (-784, -2720), (-920, -2744), (-1448, -2752), (-1472, -2696), (-1456, -2632), (-968, -2544), (-976, -2456), (-1072, -2432), (-1096, -2408), (-1112, -2008), (-1640, -1976), (-1744, -1872), (-1680, -1680), (-1448, -1512), (-1400, -1096), (-1392, -848), (-1176, -848), (-1080, -1312), (-152, -1336), (64, -1432)]),
    Route("C", "Campground lap", "Julian's, Supervisor's Office, The Campground, Front Gate", True, [(-200, 688), (72, 792), (96, 1192), (-200, 1312), (-640, 1328), (-656, 1544), (-880, 1592), (-1040, 2056), (-1248, 2224), (-1648, 2168), (-1640, 1944), (-1832, 1784), (-1920, 1416), (-1760, 1296), (-1488, 1248), (-1384, 656)]),
    Route("28", "Round the obstacle course", "field_zone", True, [(-1952, -552), (-1816, -600), (-1824, -1048), (-1720, -1168), (-1744, -1392), (-2128, -1376), (-2256, -752), (-2240, -568)]),
    Route("29", "Round the campground", "camp_zone", True, [(-1392, 2208), (-1504, 1680), (-1968, 1632), (-2048, 1720), (-2080, 2208), (-1808, 2352)]),
    Route("30", "Round the still", "still_zone", True, [(1376, -2464), (1464, -2232), (1936, -2344), (1936, -2720), (1464, -2696), (1392, -2520)]),
    Route("P", "Power lap", "Trailer Row, The Dump, Lahey's Still", True, [(128, -1824), (264, -2056), (816, -2088), (912, -2240), (952, -2464), (1392, -2416), (1392, -2200), (1328, -1984), (1304, -1576), (1192, -1528), (288, -1568), (112, -1576), (112, -1808)]),
    Route("13", "Through J-Roc's studio", "row_zone", False, [(-384, -792), (-392, -1064), (-576, -1088), (-792, -1040), (-896, -1112), (-896, -1336)]),
    Route("17", "Through the guest shed", "field_zone", False, [(-2048, -880), (-1864, -872), (-1824, -608), (-1944, -544), (-1976, -544)]),
    Route("18", "Over the mattress ring", "office_zone", False, [(-480, 2192), (-1064, 2192)]),
    Route("25", "Through the office", "office_zone", False, [(-640, 1304), (-656, 1544), (-872, 1584), (-896, 1656), (-896, 1824)]),
    Route("26", "Through Marguerite's", "docks_zone", False, [(464, 1440), (472, 1192), (800, 1144), (800, 920)]),
    Route("27", "Through the Back Forty", "dump_zone", False, [(832, -2480), (792, -2656), (616, -2752), (600, -2768)]),
]

ITEMS = [
    Item("Quick Revive", "perk", "start_zone", -600, 108, 270),
    Item("Mystery box, later", "box", "row_zone", 984, -80, 180),
    Item("Double Tap", "perk", "row_zone", 984, -864, 180),
    Item("Stamin-Up", "perk", "field_zone", -2160, -704, 0),
    Item("Mystery box, can start here", "box", "field_zone", -1376, -1520, 180),
    Item("Mystery box, later", "box", "office_zone", -1000, 1568, 0),
    Item("Mule Kick", "perk", "office_zone", -440, 1632, 270),
    Item("Speed Cola", "perk", "docks_zone", 288, 1184, 0),
    Item("Mystery box, can start here", "box", "docks_zone", 2208, 1408, 180),
    Item("Juggernog", "perk", "lane_zone", -1184, -2176, 180),
    Item("Mystery box, can start here", "box", "lane_zone", -2032, -2784, 0),
    Item("Mystery box, can start here", "box", "dump_zone", 32, -2840, 90),
    Item("Pack-a-Punch", "pap", "start_zone", -388, 286, 270),
    Item("Second Pack-a-Punch", "pap", "still_zone", 2064, -2464, 180),
    Item("Third Pack-a-Punch", "pap", "camp_zone", -2136, 2536, 270),
    Item("Deadshot", "perk", "camp_zone", -2408, 2048, 0),
    Item("Mystery box, can start here", "box", "camp_zone", -1600, 2536, 270),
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

# The rink. The ice fills the Ice Box from wall to wall, with round corners like a real one, and all of it is slippery except
# the mats inside the two doors
RINK, ROUND = (-1912, -2264, -1160, -2088), 56
MATS = [(-1856, -2120, -1760, -2088), (-1312, -2264, -1216, -2232)]


def corners_of(r, q):
    """A stack of small blocks that fills each corner of a rectangle up to a curve of radius q."""
    out = []
    for k in range(q // STEP):
        up = STEP * k + STEP / 2
        wide = round((q - (q * q - (q - up) ** 2) ** .5) / STEP) * STEP
        if wide:
            for x in (r[0], r[2] - wide):
                for y in (r[1] + STEP * k, r[3] - STEP * (k + 1)):
                    out.append((x, y, x + wide, y + STEP))
    return out


BEHIND_BOARDS = corners_of(RINK, ROUND)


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


def zone_at(x, y):
    """The area a spot is in."""
    return next((z.key for z in ZONES for r in z.ground if r[0] <= x < r[2] and r[1] <= y < r[3]), "")


def floor_at(x, y):
    """How high the floor is here: inside a trailer, on a deck, or on the ground."""
    for b in TRAILERS:
        if b.kind == "open" and b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2:
            return FLOOR + LIFT.get(b.name, 0)
    return max((b.height for b in RAISED if b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2), default=0)


def level_at(x, y):
    """The same, but counting each step on the way up."""
    for b in STEPS:
        if b.x1 <= x < b.x2 and b.y1 <= y < b.y2:
            up = {"w": b.x2 - x, "e": x - b.x1, "n": y - b.y1, "s": b.y2 - y}[b.kind]
            return 8 * min(b.height // 8 - 1, int(up // 16)) + 8
    return floor_at(x, y)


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
    for r in INNER_WALLS + [r[:4] for r in RAILS] + ROPES + BEHIND_BOARDS + [footprint(i) for i in ITEMS if machines and footprint(i)] + [y[:4] for y in YARDS if yards]:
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
    return {"start_zone": (0, 0), "row_zone": (-160, -720), "gate_zone": (-1408, 640), "field_zone": (-1464, -640), "office_zone": (0, 1280),
            "docks_zone": (1144, 1240), "dump_zone": (128, -1984), "still_zone": (1152, -2464), "lane_zone": (-1088, -2016),
            "camp_zone": (-1500, 1760)}[key]


# --- Yards: solid strips of clutter along the walls and fences -----------------------------
# They make every path narrower without moving an edge. Anything taller than a knee stands in one, so nothing can be walked through

Trap = namedtuple("Trap", "key kind x1 y1 x2 y2 flag switches where")  # flag: the door that has to be open first. switches: (x, y, the way it faces)
TRAPS = [
    Trap("trap_a", "electric", -224, -448, -32, -384, "door_1_open", ((-8, -384, 90), (-8, -448, 270)), "In the gate to Trailer Row"),
    Trap("trap_b", "electric", 256, 1344, 320, 1504, "door_8_open", ((256, 1528, 180), (320, 1528, 0)), "In the gate to the docks"),
    Trap("trap_c", "electric", -824, -1144, -728, -968, "door_1_open", ((-696, -1144, 90), (-984, -1144, 90)), "In the middle of J-Roc's studio"),
    Trap("trap_d", "electric", -704, -2464, -640, -2304, "door_15_open", ((-704, -2488, 180), (-640, -2280, 0)), "In the gate from Low Rent Lane to the Dump"),
    Trap("trap_e", "fire", -1720, 1232, -1608, 1360, "door_3_open", ((-1740, 1360, 270), (-1960, 1232, 90)), "A grease fire behind the burger RV"),
    Trap("trap_f", "fire", -1320, -2648, -1232, -2536, "door_7_open", ((-1212, -2504, 270), (-1352, -2680, 90)), "The lint trap at Suds and Snacks"),
]
Burger = namedtuple("Burger", "x y z zone where")
BURGERS = [  # four of these get used in each game, never two in one area
    Burger(-512, 84, 66, "start_zone", "On the weight bench"), Burger(472, 416, 30, "start_zone", "On a yard sale table"),
    Burger(880, -418, 85, "row_zone", "On the counter in Tyrone's"), Burger(-120, -1040, 35, "row_zone", "On the floor of the half house, by the edge"),
    Burger(-2000, 976, 32, "gate_zone", "On a picnic table by the burger RV"), Burger(-1748, 1384, 31, "gate_zone", "On the smoker's table"),
    Burger(-2136, -1590, 24, "field_zone", "On the counter in the Snack Bar"), Burger(-1376, -620, 43, "field_zone", "On the check-in desk"),
    Burger(-548, 1626, 81, "office_zone", "On the desk in the office"), Burger(-704, 2456, 19, "office_zone", "On the bleachers"),
    Burger(1612, 1810, 36, "docks_zone", "On the fish table"), Burger(696, 1402, 41, "docks_zone", "On the bait stand"),
    Burger(916, -2816, 43, "dump_zone", "On the bar in the Back Forty"), Burger(600, -2296, 17, "dump_zone", "On the sleeper's porch"),
    Burger(-1120, -2658, 106, "lane_zone", "On top of a dryer"), Burger(-1000, -2518, 49, "lane_zone", "On the laundromat floor, by the door"),
    Burger(-1664, 1722, 50, "camp_zone", "On the log wall"), Burger(-2008, 2504, 29, "camp_zone", "In the camp kitchen"),
    Burger(1500, -2776, 17, "still_zone", "On the bricks round the still"), Burger(1296, -2256, 40, "still_zone", "On the crates in the power yard"),
]
SNACKS = [(-908, -2660), (-908, -2612), (300, -332), (580, 1204), (-460, 1400)]  # the spot in front of each machine
RANDY = -872, -2336  # where you stand to talk to him through the door
AREAS = {"start_zone": "Julian's", "row_zone": "Trailer Row", "gate_zone": "the front gate", "field_zone": "Catnap Acres", "office_zone": "the supervisor's office", "docks_zone": "the docks",
         "lane_zone": "Low Rent Lane", "dump_zone": "the Dump", "still_zone": "Lahey's still", "camp_zone": "the campground"}  # what the hints call each one
BOX_DOORS = 2, 3  # how many doors away the mystery box is when a game starts. It's somewhere else every time, and never in Julian's
MOST_DOORS = 5  # as many as you ever have to buy to find all four burgers and take them to Randy


def doors_away():
    """How many doors you have to buy to get into each area, going the shortest way."""
    away, near = {"start_zone": 0}, ["start_zone"]
    while near:
        here = near.pop(0)
        for d in DOORS:
            for a, b in ((d.a, d.b), (d.b, d.a)):
                if a == here and b not in away:
                    away[b] = away[a] + 1
                    near.append(b)
    return away


def box_starts():
    """The spots where the mystery box can be when a game starts. Later on it moves between all of them."""
    away = doors_away()
    return [i for i in ITEMS if i.kind == "box" and BOX_DOORS[0] <= away[i.zone] <= BOX_DOORS[1]]


def doors_for(areas):
    """The fewest doors that get you from the start into every one of these areas."""
    want, joined = {*areas, "start_zone"}, {frozenset((d.a, d.b)) for d in DOORS}
    others = [z.key for z in ZONES if z.key not in want]
    for n in range(len(others) + 1):
        for more in combinations(others, n):  # areas you only pass through
            here, seen, todo = want | set(more), {"start_zone"}, ["start_zone"]
            while todo:
                a = todo.pop()
                for b in here - seen:
                    if frozenset((a, b)) in joined:
                        seen.add(b)
                        todo.append(b)
            if seen == here:
                return len(here) - 1


PLANS = [c for c in combinations(sorted({b.zone for b in BURGERS}), 4) if doors_for({*c, zone_at(*RANDY)}) <= MOST_DOORS]

ROOMY = 136  # how much clear path is left in front of a yard
PADS = [("camp_zone", -1584, 2144, -1424, 2304), ("still_zone", 1152, -2800, 1312, -2640)]  # where the lander sets down
BARE = [(-160, -2672, 224, -2560)]  # the back of the path round the garbage mountain, which needs its full width
HOME = ("patio", "garden", "bikes", "firewood", "crates", "propane", "toys", "flamingos", "planters", "trash", "tires", "lumber", "appliances", "workshop")
FENCE = ("weeds", "firewood", "tires", "lumber", "trash", "shrubs", "drums", "appliances", "crates")
SCRAP = ("scrap", "tires", "drums", "pipes", "carparts", "trash", "appliances", "scrap")
SHORE = ("reeds", "traps", "rocks", "nets", "reeds", "driftpile")
WOODS = ("weeds", "rocks", "firewood", "shrubs", "ferns", "stumps")
FIELD = ("scratchers", "wool", "boxes", "bowls", "nip", "toybox")


def themes(zone, wall, x, y):
    """What kind of clutter suits this wall."""
    if x > 1440 and y > -1984:
        return SHORE
    if zone in ("dump_zone", "still_zone") or (zone == "lane_zone" and not wall):
        return SCRAP
    if wall:
        return HOME
    return {"camp_zone": WOODS, "field_zone": FIELD, "docks_zone": SHORE + FENCE}.get(zone, FENCE)


ISLES = {  # what stands out in the open, to run round
    "start_zone": ("picnic", "spool", "shade tree", "grill", "lounge"), "row_zone": ("rotary line", "picnic", "spool", "shade tree", "sandbox", "flower boat", "lounge"),
    "gate_zone": ("picnic", "shade tree", "tire garden", "spool", "grill", "barrels"), "field_zone": ("cat tree", "cat fort", "shade tree"),
    "office_zone": ("shade tree", "tire garden", "picnic", "rotary line", "lounge", "sandbox"), "docks_zone": ("flower boat", "trap heap", "spool", "barrels", "shade tree"),
    "lane_zone": ("lounge", "bag heap", "tire tower", "rotary line", "fridges"), "dump_zone": ("bag heap", "tire tower", "fridges", "barrels", "junk heap"),
    "still_zone": ("barrels", "tire tower", "junk heap"), "camp_zone": ("shade tree", "woodpile", "boulders", "shade tree", "spool"),
}


ISLE_FITS = {"lounge": 40, "grill": 44, "picnic": 32, "spool": 32, "sandbox": 32, "tire garden": 40, "flower boat": 44, "boulders": 32, "tire tower": 40, "fridges": 40, "junk heap": 32}  # half as wide as each needs at least. The rest fit in 24


def stay_clear():
    """Every square that has to stay open: the way through doors, up steps, out of windows, and up to everything you can use."""
    keep = set()
    square = lambda x1, y1, x2, y2: ((i, j) for i in range(int((x1 - GX) // STEP), int(-((GX - x2) // STEP))) for j in range(int((y1 - GY) // STEP), int(-((GY - y2) // STEP))))
    for d in DOORS:
        keep.update(square(d.x1 - 8, d.y1 - 112, d.x2 + 8, d.y2 + 112) if d.x2 - d.x1 > d.y2 - d.y1 else square(d.x1 - 112, d.y1 - 8, d.x2 + 112, d.y2 + 8))
    for b in STEPS:
        x1, y1, x2, y2 = b[1:5]
        keep.update(square(*{"w": (x2, y1 - 8, x2 + 104, y2 + 8), "e": (x1 - 104, y1 - 8, x1, y2 + 8), "n": (x1 - 8, y1 - 104, x2 + 8, y1), "s": (x1 - 8, y2, x2 + 8, y2 + 104)}[b.kind]))
    for s in SHEDS:
        a, b = s.at - 8, s.at + 104
        keep.update(square(*{"W": (s.x1 - 104, a, s.x1, b), "E": (s.x2, a, s.x2 + 104, b), "S": (a, s.y1 - 104, b, s.y1), "N": (a, s.y2, b, s.y2 + 104)}[s.door]))
    for name in WINDOWS:
        keep.update(cell(x, y) for x, y in landing(name))
    for t in TRAPS:
        for x, y, yaw in t.switches:
            dx, dy = round(cos(yaw * pi / 180)), round(sin(yaw * pi / 180))
            keep.update(square(min(x, x + 96 * dx) - 20 * abs(dy), min(y, y + 96 * dy) - 20 * abs(dx), max(x, x + 96 * dx) + 20 * abs(dy), max(y, y + 96 * dy) + 20 * abs(dx)))
    for x, y in [RANDY] + [q[:2] for q in BURGERS]:
        keep.update(square(x - 56, y - 56, x + 56, y + 56))
    for g in GUNS + ITEMS:
        dx, dy = round(cos(g.yaw * pi / 180)), round(sin(g.yaw * pi / 180))
        keep.update(square(min(g.x, g.x + 104 * dx) - 48 * abs(dy), min(g.y, g.y + 104 * dy) - 48 * abs(dx), max(g.x, g.x + 104 * dx) + 48 * abs(dy), max(g.y, g.y + 104 * dy) + 48 * abs(dx)))
    for b in PROPS:
        if b.kind == "porch":
            keep.update(square(b.x1 - 16, b.y1 - 40, b.x2 + 56, b.y2 + 40))
    spots = [(s.x, s.y, 48) for group in SPAWNS.values() for s in group if s.how == "ground"] + [(s.x, s.y, 80) for s in STARTS] + [(*home_of(z.key), 80) for z in ZONES]
    for x, y, r in spots:
        keep.update(square(x - r, y - r, x + r, y + r))
    for r in [q[1:] for q in PADS] + BARE:
        keep.update(square(*r))
    return keep


def grow_islands(only):
    """Wherever you could stand a long way from everything in one area, put something there, and leave a path right round it."""
    rng, keep, out, last = random.Random("islands " + only), stay_clear(), [], {}
    grid = walk_grid([d.n for d in DOORS])
    whose = {}
    for z in ZONES:
        for x1, y1, x2, y2 in z.ground if z.key == only else ():
            whose.update((((x - GX) // STEP, (y - GY) // STEP), z.key) for x in range(x1, x2, STEP) for y in range(y1, y2, STEP))
    for b in RAISED + STEPS + [t for t in TRAILERS if t.kind == "open"]:
        for i in range((b.x1 - GX) // STEP, (b.x2 - GX) // STEP):
            for j in range((b.y1 - GY) // STEP, (b.y2 - GY) // STEP):
                grid[j][i] = 0
    far = [[0] * GW for _ in range(GH)]  # squares from here to the nearest solid thing, in any direction
    for j in range(1, GH - 1):
        for i in range(1, GW - 1):
            if grid[j][i]:
                far[j][i] = 1 + min(far[j - 1][i - 1], far[j - 1][i], far[j - 1][i + 1], far[j][i - 1])
    for j in range(GH - 2, 0, -1):
        for i in range(GW - 2, 0, -1):
            if grid[j][i]:
                far[j][i] = min(far[j][i], 1 + min(far[j + 1][i + 1], far[j + 1][i], far[j + 1][i - 1], far[j][i + 1]))
    path, small = 17, 3  # 136 units of path on every side, round something at least 48 across
    spots = sorted((c for c in whose if far[c[1]][c[0]] >= path + small), key=lambda c: (-far[c[1]][c[0]], rng.random()))
    while spots:
        i, j = max(spots, key=lambda c: far[c[1]][c[0]])
        half = min(far[j][i] - path, rng.choice((5, 6, 7)))
        spots.remove((i, j))
        if half < small:
            break
        while half >= small and any((a, b) in keep for a in range(i - half, i + half) for b in range(j - half, j + half)):
            half -= 1
        if half < small:
            continue
        zone = whose[i, j]
        kind = rng.choice([k for k in ISLES[zone] if k != last.get(zone) and ISLE_FITS.get(k, 24) <= STEP * half] or [k for k in ISLES[zone] if ISLE_FITS.get(k, 24) <= STEP * half])
        last[zone] = kind
        out.append(Yard(GX + STEP * (i - half), GY + STEP * (j - half), GX + STEP * (i + half), GY + STEP * (j + half), "O", kind, zone))
        reach = 60
        for b in range(max(0, j - half - reach), min(GH, j + half + reach)):
            for a in range(max(0, i - half - reach), min(GW, i + half + reach)):
                n = max(i - half - a, a - (i + half - 1), j - half - b, b - (j + half - 1), 0)
                if n < far[b][a]:
                    far[b][a] = n
        spots = [c for c in spots if far[c[1]][c[0]] >= path + small]
    return out


def grow_yards(only):
    """Walk along every wall and fence of one area, and put a yard wherever there is room for one and nothing has to stay clear."""
    rng, grid = random.Random("yards " + only), walk_grid([d.n for d in DOORS], yards=False)
    whose, body, out = {}, {}, []
    square = lambda x1, y1, x2, y2: ((i, j) for i in range(int((x1 - GX) // STEP), int(-((GX - x2) // STEP))) for j in range(int((y1 - GY) // STEP), int(-((GY - y2) // STEP))))
    for z in ZONES:
        for r in z.ground if z.key == only else ():
            whose.update((c, z.key) for c in square(*r))
    for b in TRAILERS:
        body.update((c, b.name) for c in square(*b[1:5]))
    for b in RAISED + STEPS + [t for t in TRAILERS if t.kind == "open"]:  # nothing grows on a raised floor, or under one
        for i, j in square(*b[1:5]):
            grid[j][i] = 0
    keep = stay_clear()
    free = lambda c: 0 <= c[0] < GW and 0 <= c[1] < GH and grid[c[1]][c[0]]
    last = None
    for back, (dx, dy) in (("S", (0, 1)), ("N", (0, -1)), ("W", (1, 0)), ("E", (-1, 0))):
        edge = sorted((c for c in whose if (c[0] - dx, c[1] - dy) not in whose and free(c)), key=(lambda c: (c[1], c[0])) if dy else (lambda c: (c[0], c[1])))
        runs, before = [], None
        for c in edge:  # squares side by side along the same wall make a run
            wall, along = body.get((c[0] - dx, c[1] - dy), ""), (c[0], c[1]) if dy else (c[1], c[0])
            if before and along == (before[0] + 1, before[1]) and wall == runs[-1][0]:
                runs[-1][1].append(c)
            else:
                runs.append((wall, [c]))
            before = along
        for wall, run in runs:
            def clear(c):
                n = 0
                while n < 40 and free((c[0] + dx * n, c[1] + dy * n)):
                    n += 1
                return n

            def room(c):
                """How deep a yard could be here."""
                n = clear(c)
                deep = n if n == 40 else n - ROOMY // STEP
                return min([deep] + [k for k in range(7) if (c[0] + dx * k, c[1] + dy * k) in keep][:1])
            deep, at = [room(c) for c in run], rng.randrange(3)
            while at < len(run):
                if deep[at] < 3:
                    at += 1
                    continue
                end = at
                while end < len(run) and deep[end] >= 3:
                    end += 1
                long = min(end - at, rng.randint(9, 26))
                # A tight spot at either end has to stay wide enough to run through as well
                beside = [(run[at][0] - k * abs(dy), run[at][1] - k * abs(dx)) for k in range(1, 13)] + [(run[at + long - 1][0] + k * abs(dy), run[at + long - 1][1] + k * abs(dx)) for k in range(1, 13)]
                thick = min([rng.choice((3, 4, 5, 5, 6)), *deep[at:at + long], *(clear(c) - PINCH // STEP for c in beside if free(c) and clear(c) > 5)])
                if long >= 8 and thick >= 3:
                    (i1, j1), (i2, j2) = run[at], (run[at + long - 1][0] + dx * (thick - 1), run[at + long - 1][1] + dy * (thick - 1))
                    x1, y1, x2, y2 = GX + STEP * min(i1, i2), GY + STEP * min(j1, j2), GX + STEP * (max(i1, i2) + 1), GY + STEP * (max(j1, j2) + 1)
                    zone = whose[run[at]]
                    theme = rng.choice([k for k in themes(zone, wall, x2, y1) if k != last])
                    last = theme
                    out.append(Yard(x1, y1, x2, y2, back, theme, wall or zone))
                    for i, j in square(x1, y1, x2, y2):
                        grid[j][i] = 0
                at += max(long, 1) + (rng.randint(0, 2) if rng.random() < .62 else rng.randint(9, 22))
    return out


def fill_pockets():
    """Weeds for the odd corners that nobody can get to any more, so nothing is left bare or falls between two things."""
    fit = shrink(walk_grid([d.n for d in DOORS]))
    seen, out = flood(fit, *home_of("start_zone")), []
    lost = {(i, j) for j, row in enumerate(fit) for i, v in enumerate(row) if v and not seen[j][i]}
    zone = lambda x, y: next(z.key for z in ZONES for r in z.ground if r[0] <= x < r[2] and r[1] <= y < r[3])
    while lost:
        i, j = min(lost)
        w = h = 1
        while (i + w, j) in lost:
            w += 1
        while all((i + a, j + h) in lost for a in range(w)):
            h += 1
        lost -= {(i + a, j + b) for a in range(w) for b in range(h)}
        x, y = GX + STEP * i, GY + STEP * j
        out.append(Yard(x, y, x + STEP * w, y + STEP * h, "S", "weeds", zone(x + 4, y + 4)))
    return out


# What grew where is kept in a file, so changing one area doesn't move the junk in all the others.
# py tools/layout.py grow field_zone  clears an area and grows it again
YARD_FILE = ROOT / "tools" / "yards.json"


def grow(areas):
    YARDS[:] = [y for y in YARDS if zone_at((y.x1 + y.x2) / 2, (y.y1 + y.y2) / 2) not in areas]
    for key in areas:
        YARDS.extend(grow_yards(key))
        YARDS.extend(grow_islands(key))
    YARDS.extend(fill_pockets())
    YARD_FILE.write_text("[\n" + ",\n".join(json.dumps(list(y)) for y in YARDS) + "\n]\n", encoding="utf-8", newline="\n")


YARDS += [Yard(*y) for y in json.loads(YARD_FILE.read_text(encoding="utf-8"))]
if "grow" in sys.argv:
    grow(sys.argv[sys.argv.index("grow") + 1:])


def in_reach(seen, x, y, how):
    """Can somebody stand within this distance?"""
    n = how // STEP
    i, j = cell(x, y)
    return any(0 <= i + a < GW and 0 <= j + b < GH and seen[j + b][i + a] and hypot(a, b) * STEP <= how for a in range(-n, n + 1) for b in range(-n, n + 1))


def indoors(x, y):
    """The trailer you can enter that this spot is in, if any."""
    return next((b.name for b in TRAILERS if b.kind == "open" and b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2), None)


def beside(x, y, seen=None, how=56):
    """The closest spot where somebody fits, on the same side of the wall. What you use hangs in the air over it."""
    seen = seen or flood(shrink(walk_grid([d.n for d in DOORS])), *home_of("start_zone"))
    n, (i, j) = how // STEP + 1, cell(x, y)
    spots = [(GX + STEP * a, GY + STEP * b) for a in range(i - n, i + n + 1) for b in range(j - n, j + n + 1) if 0 <= a < GW and 0 <= b < GH and seen[b][a]]
    spots = [(hypot(a - x, b - y), a, b) for a, b in spots if hypot(a - x, b - y) <= how and indoors(a, b) == indoors(x, y)]
    return min(spots)[1:] if spots else None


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

    # You have to buy at least three doors to reach Randy, who turns the power on
    away = doors_away()
    if away[zone_at(*RANDY)] < 3:
        problems.append(f"Randy is only {away[zone_at(*RANDY)]} doors from the start")
    if len(box_starts()) < 4 or any(i.kind == "box" and not away[i.zone] for i in ITEMS):
        problems.append("The mystery box needs at least four places to start, and none of its spots can be in the first area")
    for i in ITEMS:
        if i.kind == "box" and (i in box_starts()) != ("start" in i.name):
            problems.append(f"The mystery box spot in {names[i.zone]} has the wrong name: it is {away[i.zone]} doors from the start")
    if len(PLANS) < 20 or {k for c in PLANS for k in c} != {z.key for z in ZONES}:
        problems.append(f"Only {len(PLANS)} sets of areas work for the burgers, or some area never gets one")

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
            if s.how == "ground" and level_at(s.x, s.y):
                problems.append(f"{s.name} is up on something in {names[key]}, and zombies climb out of the ground")
            if s.how == "floor" and not (at(reach[key], s.x, s.y) and indoors(s.x, s.y)):
                problems.append(f"{s.name} should be on open floor inside a trailer in {names[key]}")
            if s.how == "window" and at(everywhere, s.x, s.y):
                problems.append(f"{s.name} should be outside the area players can reach")

    for h in GATE_SPAWNS:
        if not at(reach[h.zone], h.x, h.y):
            problems.append(f"The hole under gate {h.door} on the side of {names[h.zone]} is blocked")
    for z in ZONES:
        spots = [(s.x, s.y) for s in SPAWNS[z.key]] + [(h.x, h.y) for h in GATE_SPAWNS if h.zone == z.key]
        for a, b in combinations(spots, 2):
            if hypot(a[0] - b[0], a[1] - b[1]) < 64:
                problems.append(f"Two zombies would come out of the same spot in {z.name}, at {a} and {b}")

    for r in ROUTES:
        tight, before = 1e9, None
        for x, y in walk_along(r):
            here = level_at(x, y)
            if before is not None and abs(here - before) > 18:
                problems.append(f"Route {r.key} ({r.name}) climbs the side of something near ({x:.0f}, {y:.0f})")
                break
            before = here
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

    for b in BURGERS:
        spot = beside(b.x, b.y, everywhere)
        if not spot or not -4 <= b.z - level_at(*spot) <= 60:
            problems.append(f"Nobody can reach the burger {b.where[0].lower() + b.where[1:]}")
        if not any(x1 <= b.x < x2 and y1 <= b.y < y2 for z in ZONES if z.key == b.zone for x1, y1, x2, y2 in z.ground) and not any(t.kind == "open" and t.x1 <= b.x <= t.x2 and t.y1 <= b.y <= t.y2 for t in TRAILERS):
            problems.append(f"The burger {b.where[0].lower() + b.where[1:]} is not in {names[b.zone]}")
    if len({b.zone for b in BURGERS}) < 6:
        problems.append("The burgers should be spread over more areas")
    for x, y in [*SNACKS, RANDY]:
        if not in_reach(everywhere, x, y, 24):
            problems.append(f"Nobody can stand at ({x}, {y}) to use what is there")
    for t in TRAPS:
        if not any(at(everywhere, x, y) for x in range(t.x1 + 4, t.x2, 8) for y in range(t.y1 + 4, t.y2, 8)):
            problems.append(f"Nothing can walk through {t.key}")
        for x, y, yaw in t.switches:
            if not at(everywhere, x + 28 * round(cos(yaw * pi / 180)), y + 28 * round(sin(yaw * pi / 180))):
                problems.append(f"There is no room to stand in front of the switch for {t.key} at ({x}, {y})")
    for zone, x1, y1, x2, y2 in PADS:
        if not all(at(everywhere, x, y) for x in range(x1 + 20, x2 - 16, 8) for y in range(y1 + 20, y2 - 16, 8)):
            problems.append(f"Something stands on the landing pad in {names[zone]}")

    boxes = PROPS + RAISED + STEPS
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            standing = b in RAISED and a not in RAISED and b.x1 <= a.x1 and a.x2 <= b.x2 and b.y1 <= a.y1 and a.y2 <= b.y2  # furniture on a deck
            (ax1, ay1, ax2, ay2), (bx1, by1, bx2, by2) = box_round(a), box_round(b)
            if ax1 < bx2 and bx1 < ax2 and ay1 < by2 and by1 < ay2 and not standing and (not (a.turn or b.turn) or cells_in(outline(a)) & cells_in(outline(b))):
                problems.append(f"{a.name} overlaps {b.name}")
    for y in YARDS:
        for b in [t for t in TRAILERS if t.kind == "open"] + RAISED + STEPS:
            if y.x1 < b.x2 and b.x1 < y.x2 and y.y1 < b.y2 and b.y1 < y.y2:
                problems.append(f"The {y.theme} yard at {y[:4]} is inside {b.name}, where it would be an invisible wall")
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
    for y in YARDS:
        fill(y[:4], "%%")
    code = {"Julian's": "JJ", "Julian's addition": "JJ", "J-Roc's": "RR", "Lucy and Sarah's": "SS", "Lahey and Randy's": "LL"}
    for b in TRAILERS:
        fill(b[1:5], code.get(b.name, "##"))
    look = {"burger": "BB", "catcan": "BB", "mountain": "oo", "carstack": "oo", "sleeper": "oo", "flowers": "oo", "halfhouse": "XX", "spruce": "XX", **{k: "CC" for k in ("duchess", "sedan_gold", "coupe_mean", "van_white", "wagon_tan")}}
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
        door.append(f"| {d.n} | {names[d.a]} and {names[d.b]} | {d.cost} points |")
    loop = ["| Loop | Where | Length | Narrowest spot |", "|---|---|---|---|"]
    for r in ROUTES:
        n = route_length(r)
        where = names.get(r.zone, r.zone)
        name = r.name if r.closed else f"{r.name} (a shortcut, not a loop)"
        loop.append(f"| {r.key} | {name}. {where} | {round(n, -1):.0f} units, about {metres(n)} m | {narrow[r.key]} |")
    spawn = ["| Spawn | Area | Type | Where | X, Y |", "|---|---|---|---|---|"]
    for key, spots in SPAWNS.items():
        spawn += [f"| {s.name} | {names[key]} | {s.how.capitalize()} | {s.where} | {s.x}, {s.y} |" for s in spots]
        spawn += [f"| {h.name} | {names[key]} | Hole | Under gate {h.door}, while it's shut | {h.x}, {h.y} |" for h in GATE_SPAWNS if h.zone == key]
    item = ["| What | Area | X, Y |", "|---|---|---|"]
    item += [f"| {i.name} | {names[i.zone]} | {i.x}, {i.y} |" for i in ITEMS]
    gun = ["| Gun | Type | Cost | Area | Where |", "|---|---|---|---|---|"]
    gun += [f"| {g.name} | {g.kind} | {g.cost} | {names[g.zone]} | {g.where} |" for g in GUNS]
    size = ["| What | X from, to | Y from, to | Size | Height |", "|---|---|---|---|---|"]
    for b in TRAILERS + RAISED + STEPS + PROPS:
        size.append(f"| {b.name} | {b.x1}, {b.x2} | {b.y1}, {b.y2} | {b.x2 - b.x1} x {b.y2 - b.y1} | {b.height} |")
    trap = ["| Trap | Type | Works once this door is open |", "|---|---|---|"]
    trap += [f"| {t.where} | {'Electric' if t.kind == 'electric' else 'Fire'} | {t.flag.split('_')[1]} |" for t in TRAPS]
    burger = ["| Area | Where |", "|---|---|"] + [f"| {names[b.zone]} | {b.where} |" for b in BURGERS]
    return {k: "\n".join(v) for k, v in {"doors": door, "loops": loop, "spawns": spawn, "items": item, "guns": gun, "traps": trap, "burgers": burger, "sizes": size}.items()}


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

    def shape(self, pts, fill, stroke, sw):
        self.add('<path d="M' + " L".join(f"{x - VX} {VTOP - y}" for x, y in pts) + f' Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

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
    for r in ((-160, -1856, 160, 2240), (-2432, 512, -160, 768), (-736, -192, -160, 128), (-1984, -2816, -768, -1920), (-576, -2816, 960, -1920)):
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
    for _, *r in PADS:
        s.rect(*r, "#c9c3b4", "#5b5b5b", 8, rx=70)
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
    paint = {"duchess": "#4a3a30", "sedan_gold": "#b39a5a", "sedan_cab": "#e0b93c", "burger": "#2f6f73", "boards": "#7a5a3a", "hut": "#7a5a3a", "flowers": "#d66a8f", "junk": "#8a6d55",
             "carstack": "#9a6b52", "sleeper": "#4f8a83", "drums": "#5f6b76", "mountain": "#6f5b48", "halfhouse": "#b9a98a", "spruce": "#2f5d3a", "beancan": "#c2542c", "bags": "#3f4a41", "shedwall": "#7a5a3a"}
    for y in YARDS:
        s.rect(*y[:4], "#7c9a5e", "#4c6339", 5, rx=10)
    for b in PROPS:
        s.shape(outline(b), paint.get(b.kind, "#75808a"), "#2f3b45", 7)
    for b, words, dx, dy, anchor in ((PROPS[0], "Ricky's car", 0, 0, "middle"),):
        s.text((b.x1 + b.x2) / 2 + dx, (b.y1 + b.y2) / 2 + dy, words, 50, "#fff", anchor, 700)
    for name, words in (("Motorhome", "Motorhome"), ("Pump house", "Pump house"), ("Burger RV", "Burger RV"), ("Garbage mountain", "Garbage mountain"), ("The Long Nap", "Sleeper"),
                        ("Half a house", "Half a house"), ("Fallen spruce", "Fallen spruce"), ("Giant can of cat food", "Giant can")):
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

    names = {"start_zone": (0, 200, -90), "row_zone": (0, -1300, -90), "gate_zone": (-1856, 500, 0), "field_zone": (-1888, -400, 0), "lane_zone": (-1376, -2030, 0),
             "office_zone": (0, 2400, 0), "docks_zone": (1300, 1230, 0), "dump_zone": (100, -2070, 0), "still_zone": (1600, -2700, 0), "camp_zone": (-1856, 2300, 0)}
    for z in ZONES:
        x, y, turn = names[z.key]
        s.text(x, y, z.name.upper(), {"docks_zone": 76, "office_zone": 72}.get(z.key, 86), INK, weight=800, turn=turn, halo=z.colour)
    for x, y, words in ((-2048, -720, "Guest shed"), (-768, 2192, "Ring"), (-640, 0, "Bar and gym"), (-1504, 2224, "Pad"), (1232, -2720, "Pad")):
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
        [("door", "#8a5a00", "?", "Mystery box spot"), ("door", "#b08900", "!", "Randy, who turns the power on"), ("door", PURPLE, "PP", "Pack-a-Punch"),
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

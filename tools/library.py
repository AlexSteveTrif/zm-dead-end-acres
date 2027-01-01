"""Bootleg movies and thick novels in the trailers, and where the 20 novels of the hidden quest can be.

Every title and every cover is our own. The covers were made with Higgsfield and are in free-models/higgsfield: 18 movies in
covers and 20 novels in novels. tools/paint.html puts them on two big pictures, tools/models.py makes the cases and the books,
and this file says where they lie. None of them is solid.

The movies, and the piles and rows of novels, are always there and only for show. A novel lying by itself is always part of the
quest: usermap/scripts/zm/dea_novels.gsc puts all 20 in other hiding places every game, at least one in each area. To see every
hiding place with a book in it, for checking heights with floating.py or taking pictures with shots.py:

    NOVELS=1 py tools/greybox.py        and afterwards, always:    py tools/greybox.py

tools/looks.py calls extras() near the end, with a shuffle of its own, so nothing else in the park moves when this changes.
"""
import os
import random
from collections import namedtuple

import layout as L

NORTH, SOUTH, WEST, EAST = 270, 90, 0, 180  # which wall something lies against, so that you can read it from the room

# On top of things: the trailer, what, where, how high above the floor, and the wall behind it
PUT = [
    ("Julian's", "dvd_pile_1", -986, 284, 37, NORTH), ("Julian's", "dvd_01", -690, 285, 24.2, NORTH),
    ("Julian's addition", "novel_pile_3", -1196, 115, 48.4, WEST), ("Julian's addition", "dvd_12", -1150, 288, 18.6, NORTH),
    ("J-Roc's", "dvd_06", -352, -1120, 18.6, SOUTH), ("Lucy and Sarah's", "novel_row_1", -1005, 1020, 48.4, WEST),
    ("Lahey and Randy's", "dvd_14", -528, 1630, 33, NORTH), ("Lahey and Randy's", "novel_row_2", -300, 1645, 48.4, NORTH),
    ("Lahey and Randy's", "dvd_15", -830, 1487, 44, SOUTH), ("Lahey and Randy's", "dvd_11", -786, 1487, 44, SOUTH),  # on the filing cabinets
    ("Tyrone's", "dvd_09", 548, -288, 24, NORTH), ("Tyrone's", "dvd_pile_2", 870, -413, 37, SOUTH), ("Tyrone's", "dvd_05", 988, -324, 18, EAST),
    ("Phil Collins'", "dvd_08", 548, -800, 24.6, NORTH), ("Phil Collins'", "dvd_pile_3", 726, -925, 37, SOUTH),
    ("The Ice Box", "dvd_07", -1180, -2256, 35, SOUTH), ("The Ice Box", "dvd_10", -1180, -2096, 35, NORTH), ("Suds and Snacks", "dvd_16", -1544, -2524, 40.8, NORTH),
]
# On the low tables in front of the couches and the televisions, from left to right. A "book" is a place where a novel can lie.
# tools/layout.py has where the tables stand, and tools/homes.py draws them
TABLES = {
    "Coffee table, start trailer": ("dvd_18", "can_red", "dvd_open", "book", "dvd_04", "dvd_back"), "Coffee table, Julian's addition": ("dvd_02", "book", "dvd_pile_3", "can_green"),
    "TV table, Julian's addition": ("dvd_open", "dvd_pile_1", "dvd_03"), "Coffee table, studio": ("dvd_13", "can_red", "book", "dvd_open"), "Coffee table, salon": ("novel_pile_2", "book", "dvd_17", "book"),
    "Coffee table, Marguerite's": ("book", "dvd_05", "book"), "Coffee table, Tyrone's": ("dvd_16", "dvd_open", "book", "dvd_01", "dvd_back"), "Coffee table, Phil's": ("book", "dvd_12", "can_green", "dvd_open", "dvd_18"),
}
TAKES = {"can": 3.4, "dvd": 6.2, "book": 6.6, "pile": 8.6, "open": 12.6}  # how much of a table each one needs

# The other hiding places: the area, where, how high, and which way the book is turned
Hide = namedtuple("Hide", "area x y z turn where")
HIDING = [
    Hide("start_zone", -944, 284, 85, 262, "On the kitchen counter in Julian's"), Hide("start_zone", -292, 160, 66, 187, "On the bed in Julian's"),
    Hide("start_zone", -541, -299, 38.6, 101, "On the Duchess"), Hide("start_zone", 529, 293, 29.6, 358, "On the first yard sale table"), Hide("start_zone", 475, 552, 30.8, 222, "On the picnic table across the lane"),
    Hide("start_zone", -437, 812, 30.4, 155, "On a garbage can on the entrance road"), Hide("start_zone", -89, -150, 20.3, 225, "On a folding chair in the lane"), Hide("start_zone", -326, -410, 46, 55, "On Jacob's porch"),
    Hide("row_zone", 926, -413, 85, 84, "On the counter in Tyrone's"), Hide("row_zone", 672, -925, 85, 97, "On the counter in Phil's"),
    Hide("row_zone", -349, -1455, 46, 215, "On Donny's porch"), Hide("row_zone", 660, -1757, 25.7, 154, "On the couch by the fridge"), Hide("row_zone", 1457, 93, 17.6, 302, "On the bench by the lake"), Hide("row_zone", 574, -610, 30.8, 179, "On the picnic table"),
    Hide("row_zone", -1255, -1161, 16, 229, "On a crate behind J-Roc's"), Hide("row_zone", 319, -975, 30.4, 4, "On a garbage can by Phil's"), Hide("row_zone", -1245, -681, 29, 124, "In the golf cart"), Hide("row_zone", 1030, -1329, 20.3, 0, "On an old air conditioner"),
    Hide("gate_zone", -1796, 1000, 30.8, 151, "On a picnic table by the burger RV"), Hide("gate_zone", -2360, 1429, 30.8, 138, "On the picnic table in the corner"), Hide("gate_zone", -1553, 775, 36.4, 104, "On the green wagon"), Hide("gate_zone", -1300, 1183, 40.4, 279, "On a red barrel"),
    Hide("gate_zone", -1778, 1464, 30.2, 54, "On a small fridge"), Hide("gate_zone", -1314, 502, 16.1, 183, "On a crate"), Hide("gate_zone", -2404, 812, .3, 99, "In a milk crate"),
    Hide("field_zone", -1715, -1598, 9.6, 125, "In the toy bin"), Hide("field_zone", -2366, -1289, 28.6, 141, "On a cat's bunk"), Hide("field_zone", -1916, -1765, 12, 186, "On third place"), Hide("field_zone", -1483, -1742, 31.6, 321, "On the judges' table"),
    Hide("field_zone", -1646, -537, 28.6, 16, "On the naughty step"), Hide("field_zone", -2320, -864, 21, 99, "In the Cat Bus"), Hide("field_zone", -2144, -639, 39.5, 145, "On the bunk bed in the guest shed"), Hide("field_zone", -1516, -292, 30.2, 300, "On a small fridge"),
    Hide("office_zone", -933, 974.6, 85, 96, "On the first shelf in the salon"), Hide("office_zone", -843, 974.6, 85, 84, "On the second shelf in the salon"), Hide("office_zone", -753, 974.6, 85, 92, "On the third shelf in the salon"),
    Hide("office_zone", -595, 1630, 81, 276, "On the desk in the office"), Hide("office_zone", -808, 1487, 100, 90, "On a filing cabinet"),
    Hide("office_zone", 666, 1878, 17.9, 73, "On the bench at the end of the lane"), Hide("office_zone", -749, 1891, 18, 117, "On a ringside chair"), Hide("office_zone", -376, 2207, 30.7, 245, "On the announcer's table"), Hide("office_zone", -868, 2476, 34.4, 358, "On the bleachers"), Hide("office_zone", -1001, 1453, 15.7, 199, "On a crate in the office yard"),
    Hide("docks_zone", 700, 1246, 72.6, 264, "On the couch at Marguerite's"), Hide("docks_zone", 988, 1180, 66, 176, "On the bed at Marguerite's"),
    Hide("docks_zone", 835, 1587, 46, 131, "On Barb's porch"), Hide("docks_zone", 1057, 376, 16, 241, "On a crate by the lake path"), Hide("docks_zone", 1034, 1200, 16.1, 226, "On a small table behind Marguerite's"), Hide("docks_zone", 1304, 987, 24.5, 54, "In the boat on the shore"),
    Hide("docks_zone", 1461, 1570, 0, 108, "In the grass by the traps"), Hide("docks_zone", 2216, 1456, 14, 20, "At the end of the dock"),
    Hide("lane_zone", -1384, -2524, 88.8, 268, "On a washing machine"), Hide("lane_zone", -2036, -2368, 30.8, 98, "On a garbage can"), Hide("lane_zone", -1547, -2477, 37.1, 1, "On a workbench"), Hide("lane_zone", -955, -1868, 40.4, 258, "On another workbench"),
    Hide("lane_zone", -1446, -1881, 42.4, 134, "On a cable spool"), Hide("lane_zone", -2024, -2710, 0, 179, "In the grass in the corner"), Hide("lane_zone", -1422, -2763, 48, 162, "On the landing behind the laundromat"),
    Hide("dump_zone", 161, -2839, 130.6, 4, "On the good chair in High Rent"), Hide("dump_zone", 778, -2843, 19, 131, "On the truck seat in the Back Forty"), Hide("dump_zone", -572, -1872, 34.3, 358, "On a cable spool"), Hide("dump_zone", 302, -1871, 30.8, 294, "On a garbage can"),
    Hide("dump_zone", 1005, -2286, 34.3, 194, "On another cable spool"), Hide("dump_zone", -226, -1876, 33.1, 210, "On a small fridge"), Hide("dump_zone", 93, -2660, 0, 36, "In the grass under High Rent"),
    Hide("still_zone", 1873, -2481, 40.8, 177, "On a red barrel"), Hide("still_zone", 1693, -2069, 40.5, 226, "On a blue barrel"), Hide("still_zone", 2046, -2087, 48, 27, "On the generator"), Hide("still_zone", 1743, -2562, 0, 137, "In the grass by the pump house"),
    Hide("still_zone", 1379, -2865, 40.5, 359, "On a yellow barrel"), Hide("still_zone", 1237, -2394, 0, 156, "In the grass behind the crates"),
    Hide("camp_zone", -2124, 1657, 30.8, 193, "On the picnic table"), Hide("camp_zone", -1720, 1706, 0, 126, "Behind the log wall"), Hide("camp_zone", -1360, 2454, 0, 244, "By the second tent"), Hide("camp_zone", -1891, 1773, 0, 355, "In the grass by the trees"),
    Hide("camp_zone", -1848, 1910, 0, 235, "In the grass by the motorhome"), Hide("camp_zone", -2262, 2400, 0, 70, "By the first tent"), Hide("camp_zone", -2372, 1808, 0, 15, "By the firewood"),
]
AREA = {"Coffee table, start trailer": "start_zone", "Coffee table, Julian's addition": "start_zone", "Coffee table, studio": "row_zone", "Coffee table, Tyrone's": "row_zone", "Coffee table, Phil's": "row_zone",
        "Coffee table, salon": "office_zone", "Coffee table, Marguerite's": "docks_zone"}
# Marguerite's bookcase. When all 20 are found it slides 24 to the west, and the Ray Gun hangs where its east end was
BOOKCASE, PILE, PRIZE, REACH = (660, 1108, 48, 180), ("dea_novel_pile_1", 660, 1107, 96.4, 184), (673, 1099, 80, 180), (668, 1146, 48)


def table(b):
    """Which wall the couch or the television behind a low table stands against, and where the table top begins and ends. Its
    box goes all the way to the couch, and the table stands on the open side of it."""
    room = next(r for r in L.ROOMS if r[0] <= b.x1 and b.x2 <= r[2] and r[1] <= b.y1 and b.y2 <= r[3])
    deep = 17 if b.y2 - b.y1 > 20 else 13.5
    return (NORTH, b.y1, b.y1 + deep) if room[3] - b.y2 < b.y1 - room[1] else (SOUTH, b.y2 - deep, b.y2)


def laid():
    """Everything in the trailers, as (what, x, y, z, turn, the table it's on). What is "book" is a hiding place."""
    rng, out = random.Random("overdue since 2004"), []

    def put(kind, x, y, z, wall, skew, on=""):
        turn = wall + 90 * (kind.startswith("novel_row") or "pile" in kind)  # those show their spines
        out.append((kind, x, y, z, turn + rng.uniform(-skew, skew), on))
    for name, kind, x, y, up, wall in PUT:
        assert L.indoors(x, y) == name, (kind, name)
        put(kind, x, y, L.floor_at(x, y) + up, wall, 0 if "row" in kind else 9)
    for b in L.PROPS:
        if b.kind != "coffee":
            continue
        (wall, y1, y2), kinds = table(b), TABLES[b.name]
        wide = [next(v for k, v in reversed(TAKES.items()) if k in kind) for kind in kinds]
        gap, x = (b.x2 - b.x1 - sum(wide)) / (len(kinds) + 1), b.x1
        assert gap > 1, f"too much on {b.name}"
        y = (y1 + y2) / 2
        for kind, w in zip(kinds, wide):
            x += gap
            put(kind, x + w / 2 + rng.uniform(-.35, .35) * gap, y + rng.uniform(-.1, .1) * (y2 - y1 - 9), L.floor_at(x, y) + b.height, wall, min(9, gap), b.name)
            x += w
    return out


def hiding():
    """Every place where a novel can lie."""
    return HIDING + [Hide(AREA[on], round(x, 1), round(y, 1), z, round(turn % 360), f"On the {on[0].lower()}{on[1:]}") for kind, x, y, z, turn, on in laid() if kind == "book"]


def extras(s):
    for kind, x, y, z, turn, _ in laid():
        if kind != "book":
            s.prop("dea_" + kind, x, y, z, turn)
    if os.environ.get("NOVELS"):
        for n, h in enumerate(hiding()):
            s.prop(f"dea_novel_{n % 20 + 1:02}", h.x, h.y, h.z, h.turn, 1.15)


def check(seen):
    """What's wrong with the hiding places. seen is everywhere somebody can stand. Must be empty."""
    bad, places = [], hiding()
    for h in places:
        spot = L.beside(h.x, h.y, seen, 52)
        if not spot or not -6 <= h.z - L.level_at(*spot) <= 56:
            bad.append(f"Nobody can reach the novel {h.where[0].lower()}{h.where[1:]}")
        elif not L.indoors(h.x, h.y) and L.zone_at(*spot) != h.area:
            bad.append(f"The novel {h.where[0].lower()}{h.where[1:]} is in {L.zone_at(*spot)}, not in {h.area}")
    for z in L.ZONES:
        if sum(h.area == z.key for h in places) < 4:
            bad.append(f"{z.name} has fewer than four hiding places for a novel")
    return bad

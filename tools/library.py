"""Bootleg movies and thick novels, left lying about in the trailers you can walk into.

Every title and every cover is our own. The covers were made with Higgsfield and are in free-models/higgsfield: 18 movies in
covers and 20 novels in novels. tools/paint.html puts them on two big pictures, tools/models.py makes the cases and the books,
and this file says where they lie: on tables, couches, beds and shelves, and never on the floor. None of them is solid.

tools/looks.py calls this near the end, with a shuffle of its own, so nothing else in the park moves when this changes.
"""
import random

import layout as L

NORTH, SOUTH, WEST, EAST = 270, 90, 0, 180  # which wall something lies against, so that you can read it from the room

# On top of things: the trailer, what, where, how high above the floor, and the wall behind it
PUT = [
    ("Julian's", "dvd_pile_1", -986, 284, 37, NORTH), ("Julian's", "novel_05", -944, 284, 37, NORTH), ("Julian's", "dvd_01", -690, 285, 24.2, NORTH), ("Julian's", "novel_12", -292, 160, 18, EAST),
    ("Julian's addition", "novel_pile_3", -1196, 115, 48.4, WEST), ("Julian's addition", "dvd_12", -1150, 288, 18.6, NORTH),
    ("J-Roc's", "dvd_06", -352, -1120, 18.6, SOUTH),
    ("Lucy and Sarah's", "novel_01", -933, 974.6, 37, SOUTH), ("Lucy and Sarah's", "novel_03", -843, 974.6, 37, SOUTH), ("Lucy and Sarah's", "novel_09", -753, 974.6, 37, SOUTH),
    ("Lucy and Sarah's", "novel_row_1", -1005, 1020, 48.4, WEST), ("Lucy and Sarah's", "novel_07", -568, 992, 18.6, SOUTH),
    ("Lahey and Randy's", "novel_14", -595, 1630, 33, NORTH), ("Lahey and Randy's", "dvd_14", -528, 1630, 33, NORTH), ("Lahey and Randy's", "novel_row_2", -300, 1645, 48.4, NORTH),
    ("Lahey and Randy's", "dvd_15", -830, 1487, 44, SOUTH), ("Lahey and Randy's", "novel_17", -808, 1487, 52, SOUTH), ("Lahey and Randy's", "dvd_11", -786, 1487, 44, SOUTH),  # on the filing cabinets
    ("Marguerite's", "novel_pile_1", 660, 1107, 48.4, SOUTH), ("Marguerite's", "novel_13", 700, 1246, 24.6, NORTH), ("Marguerite's", "novel_19", 988, 1180, 18, EAST),
    ("Tyrone's", "dvd_09", 548, -288, 24, NORTH), ("Tyrone's", "dvd_pile_2", 870, -413, 37, SOUTH), ("Tyrone's", "novel_02", 926, -413, 37, SOUTH), ("Tyrone's", "dvd_05", 988, -324, 18, EAST),
    ("Phil Collins'", "dvd_08", 548, -800, 24.6, NORTH), ("Phil Collins'", "novel_04", 672, -925, 37, SOUTH), ("Phil Collins'", "dvd_pile_3", 726, -925, 37, SOUTH),
    ("The Ice Box", "dvd_07", -1180, -2256, 35, SOUTH), ("The Ice Box", "dvd_10", -1180, -2096, 35, NORTH),
    ("Suds and Snacks", "novel_08", -1384, -2524, 40.8, NORTH), ("Suds and Snacks", "dvd_16", -1544, -2524, 40.8, NORTH),  # on folded blankets
    ("High Rent", "novel_15", 161, -2839, 18.6, WEST),  # on the good chair
]
# On the low tables in front of the couches and the televisions, from left to right. tools/layout.py has where they stand, and tools/homes.py draws them
TABLES = {
    "Coffee table, start trailer": ("dvd_18", "can_red", "dvd_open", "novel_20", "dvd_04", "dvd_back"), "Coffee table, Julian's addition": ("dvd_02", "novel_11", "dvd_pile_3", "can_green"),
    "TV table, Julian's addition": ("dvd_open", "dvd_pile_1", "dvd_03"), "Coffee table, studio": ("dvd_13", "can_red", "novel_16", "dvd_open"), "Coffee table, salon": ("novel_pile_2", "novel_18", "dvd_17", "novel_06"),
    "Coffee table, Marguerite's": ("novel_10", "novel_06", "dvd_05"), "Coffee table, Tyrone's": ("dvd_16", "dvd_open", "novel_12", "dvd_01", "dvd_back"), "Coffee table, Phil's": ("novel_18", "dvd_12", "can_green", "dvd_open", "dvd_18"),
}
TAKES = {"can": 3.4, "dvd": 6.2, "novel": 5.6, "pile": 8.6, "open": 12.6}  # how much of a table each one needs


def table(b):
    """Which wall the couch or the television behind a low table stands against, and where the table top begins and ends. Its
    box goes all the way to the couch, and the table stands on the open side of it."""
    room = next(r for r in L.ROOMS if r[0] <= b.x1 and b.x2 <= r[2] and r[1] <= b.y1 and b.y2 <= r[3])
    deep = 17 if b.y2 - b.y1 > 20 else 13.5
    return (NORTH, b.y1, b.y1 + deep) if room[3] - b.y2 < b.y1 - room[1] else (SOUTH, b.y2 - deep, b.y2)


def extras(s):
    rng = random.Random("overdue since 2004")

    def put(kind, x, y, z, wall, skew):
        turn = wall + 90 * (kind.startswith("novel_row") or "pile" in kind)  # those show their spines
        s.prop("dea_" + kind, x, y, z, turn + rng.uniform(-skew, skew))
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
            put(kind, x + w / 2 + rng.uniform(-.35, .35) * gap, y + rng.uniform(-.1, .1) * (y2 - y1 - 9), L.floor_at(x, y) + b.height, wall, min(9, gap))
            x += w

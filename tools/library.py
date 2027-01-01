"""Bootleg movies and thick novels, left lying about in the trailers you can walk into.

Every title and every cover is our own. The covers were made with Higgsfield and are in free-models/higgsfield: 18 movies in
covers and 20 novels in novels. tools/paint.html puts them on two big pictures, tools/models.py makes the cases and the books,
and this file says where they lie. They're small, flat and never solid, so nobody gets stuck on them.

tools/looks.py calls this near the end, with a shuffle of its own, so nothing else in the park moves when this changes.
"""
import random
import re

import layout as L

NORTH, SOUTH, WEST, EAST = 270, 90, 0, 180  # which wall something lies against, so that you can read it from the room

# On top of things: the trailer, what, where, how high above the floor, and the wall behind it
PUT = [
    ("Julian's", "dvd_pile_1", -986, 284, 37, NORTH), ("Julian's", "novel_05", -944, 284, 37, NORTH), ("Julian's", "dvd_01", -690, 285, 24.2, NORTH), ("Julian's", "novel_12", -292, 160, 18, EAST),
    ("Julian's addition", "novel_pile_3", -1196, 115, 48.4, WEST), ("Julian's addition", "dvd_12", -1150, 288, 18.6, NORTH), ("Julian's addition", "dvd_open", -1136, -20, .2, SOUTH),
    ("J-Roc's", "dvd_06", -352, -1120, 18.6, SOUTH),
    ("Lucy and Sarah's", "novel_01", -933, 974.6, 37, SOUTH), ("Lucy and Sarah's", "novel_03", -843, 974.6, 37, SOUTH), ("Lucy and Sarah's", "novel_09", -753, 974.6, 37, SOUTH),
    ("Lucy and Sarah's", "novel_row_1", -1005, 1020, 48.4, WEST), ("Lucy and Sarah's", "novel_07", -568, 992, 18.6, SOUTH),
    ("Lahey and Randy's", "novel_14", -595, 1630, 33, NORTH), ("Lahey and Randy's", "dvd_14", -528, 1630, 33, NORTH), ("Lahey and Randy's", "novel_row_2", -300, 1645, 48.4, NORTH),
    ("Marguerite's", "novel_pile_1", 660, 1107, 48.4, SOUTH), ("Marguerite's", "novel_13", 700, 1246, 24.6, NORTH), ("Marguerite's", "novel_19", 988, 1180, 18, EAST),
    ("Tyrone's", "dvd_09", 548, -288, 24, NORTH), ("Tyrone's", "dvd_pile_2", 870, -413, 37, SOUTH), ("Tyrone's", "novel_02", 926, -413, 37, SOUTH), ("Tyrone's", "dvd_05", 988, -324, 18, EAST),
    ("Phil Collins'", "dvd_08", 548, -800, 24.6, NORTH), ("Phil Collins'", "novel_04", 672, -925, 37, SOUTH), ("Phil Collins'", "dvd_pile_3", 726, -925, 37, SOUTH),
    ("The Ice Box", "dvd_07", -1180, -2256, 35, SOUTH), ("The Ice Box", "dvd_10", -1180, -2096, 35, NORTH),
    ("Suds and Snacks", "novel_08", -1384, -2524, 40.8, NORTH),  # on a folded blanket
]
# On the floor, wherever there's room along a wall or next to the furniture
FLOOR = {
    "Julian's": ("dvd_18", "dvd_04", "novel_20", "dvd_back"), "Julian's addition": ("dvd_02", "novel_11"), "J-Roc's": ("dvd_13", "dvd_open", "dvd_03", "novel_16"),
    "Lucy and Sarah's": ("dvd_17", "novel_pile_2"), "Lahey and Randy's": ("novel_17", "dvd_15", "dvd_11"), "Marguerite's": ("novel_06", "novel_10", "dvd_05"),
    "Tyrone's": ("dvd_open", "dvd_01", "novel_12", "dvd_back"), "Phil Collins'": ("dvd_open", "dvd_12", "dvd_18", "novel_18"), "Suds and Snacks": ("dvd_16", "novel_10"),
    "High Rent": ("novel_15", "novel_18", "dvd_03"),
}
HOLES = [(q.x, q.y) for spots in L.SPAWNS.values() for q in spots if q.how == "floor"]  # in the floor of Julian's, where zombies come up
RUGS = [(444, -388, 580, -312, .7), (474, -896, 608, -828, .7), (640, 1120, 780, 1248, None)]  # how thick they are. Nothing lies on Marguerite's good one


def rug_at(x, y, r=7):
    """How much higher the floor is here, or nothing at the edge of a rug, where things would lie crooked."""
    for x1, y1, x2, y2, up in RUGS:
        if x1 - r < x < x2 + r and y1 - r < y < y2 + r:
            return up if x1 + r < x < x2 - r and y1 + r < y < y2 - r else None
    return 0


def extras(s):
    rng, free = random.Random("overdue since 2004"), L.walk_grid([d.n for d in L.DOORS])
    taken = [tuple(map(float, m.groups())) for t in s.things for m in re.finditer(r'"origin" "(\S+) (\S+) (\S+)"', t) if '"misc_model"' in t]

    def clear(x, y, r):
        return all(L.at(free, x + a, y + b) for a in (-r, 0, r) for b in (-r, 0, r))

    def put(kind, x, y, z, turn):
        s.prop("dea_" + kind, x, y, z, turn)
        taken.append((x, y, z))
    for name, kind, x, y, up, wall in PUT:
        assert L.indoors(x, y) == name, (kind, name)
        turn = wall + 90 * (kind.startswith("novel_row") or "pile" in kind)  # those show their spines
        put(kind, x, y, L.floor_at(x, y) + up, turn + rng.uniform(-9, 9) * (0 if "row" in kind else 1))
    for name, kinds in FLOOR.items():
        rooms = [r for r in L.ROOMS if L.indoors((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) == name]
        for kind in kinds:
            for _ in range(4000):
                x1, y1, x2, y2 = rng.choice(rooms)
                x, y = rng.uniform(x1 + 9, x2 - 9), rng.uniform(y1 + 9, y2 - 9)
                z, up = L.floor_at(x, y), rug_at(x, y)
                # Clear of furniture but close to it, out of the doorways and off the holes, and not on top of something else
                if (up is not None and clear(x, y, 8) and not clear(x, y, 26) and not any(d[1] - 20 < x < d[3] + 20 and d[2] - 20 < y < d[4] + 20 for d in L.DOORWAYS)
                        and not any(abs(x - a) < 60 and abs(y - b) < 60 for a, b in HOLES) and not any(abs(x - a) < 19 and abs(y - b) < 19 and abs(z - c) < 24 for a, b, c in taken)):
                    put(kind, x, y, z + up + .1, rng.uniform(0, 360))
                    break
            else:
                raise ValueError(f"no room for {kind} in {name}")


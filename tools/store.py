"""The Inconvenience Store: Cory and Trevor's shop. It's a shed against the end of their own trailer, by the lake path, and it
sells cigarettes and copied movies. Nobody is in, because they went out for smokes. tools/yards.py puts it on the map.

The name, the signs, every movie and every brand are our own. tools/paint.html has what's on them.
"""
import random
from math import atan, cos, degrees, pi, sin

from looks import DARK, DARK_WOOD, OLD_PLANKS, PLANKS, PLYWOOD, RUST, Wall, own
from places import lamp, string_lights
from shed import patchwork
from yards import Unseen

LOW, HIGH, OUT = 108, 125, 52  # the roof: how high it is at the front and at the wall, and how far it comes out
TEAL = own("boards_teal")


def store(p):
    """It fills its whole yard, so nobody can climb on it. The hatch is on the left and the door on the right."""
    s, (x, y1, _, y2) = p.s, p.y[:4]
    q = Unseen(s, random.Random("the inconvenience store"))
    top = lambda v: HIGH - (HIGH - LOW) * v / OUT

    # The shed itself, on two old beams
    for u in (8, 82):
        p.box(u, u + 6, 3, 43, 0, 2, DARK_WOOD)
    p.box(2, 94, 2.6, 43.4, 2, 4.4, OLD_PLANKS)
    p.box(3.4, 92.6, 2.6, 4, 4.4, top(4) - .3, PLYWOOD)
    for a, b in ((y1 + 2, y1 + 3.4), (y2 - 3.4, y2 - 2)):
        s.prism([(x + 2.6, 4.4), (x + 42, 4.4), (x + 42, top(42) - .3), (x + 2.6, top(2.6) - .3)], "y", a, b, OLD_PLANKS, True)
    for u in (2, 32.4, 91.4):
        p.box(u, u + 2.6, 41, 44, 4.4, top(44) - .3, DARK_WOOD)
    p.box(35, 60, 42, 43.2, 4.4, 44, TEAL)
    p.box(60, 77, 42, 43.6, 4.4, 44, PLYWOOD)
    p.box(77, 91.4, 42, 43.2, 4.4, 44, TEAL)
    p.box(35, 91.4, 42, 43.2, 92, top(43.2) - .3, TEAL)
    p.box(33.6, 94, 36, 48, 44, 46, PLANKS)

    # The door, with a price list on it. It's locked, because of the milk
    p.box(4.6, 32.4, 42, 43, 4.4, top(43) - .3, OLD_PLANKS)
    p.box(7.6, 29.6, 43, 44.4, 5, 86, own("boards_yellow"))
    for z in (17, 74):
        p.box(8.4, 28.8, 44.4, 45.2, z, z + 5, DARK_WOOD, False)
    p.box(8.4, 12, 44.4, 45.4, 42, 45, DARK, False)
    p.box(9.2, 11.4, 45.4, 46.6, 38.4, 42, own("paint_sun"), False)
    front = Wall((x, y1, x + 44.4, y2), "E")
    s.picture("sign_prices", front, 96 - 28.2, 96 - 9.8, 49, 49 + 18.4 * s.shape_of("sign_prices") / 100, 1.0)
    edge = Wall((x, y1, x + 48, y2), "E")
    s.picture("sign_smokes", edge, 96 - 84, 96 - 58, 31.6, 31.6 + 26 * s.shape_of("sign_smokes") / 100, .5, None)

    # Odd pieces on the two sides, and what's on this week
    south, north = (Wall((x, y1 + 2, x + 44, y2 - 2), side) for side in "SN")
    for w in (south, north):
        patchwork(s, q.rng, w, 3, 42, 4.4, 106)
    s.picture("sign_moose", south, 9, 36, 42, 42 + 27 * s.shape_of("sign_moose") / 100, 2.4)
    s.picture("sign_drift", north, 7, 38, 52, 52 + 31 * s.shape_of("sign_drift") / 100, 2.4)

    # The roof, and what keeps it down
    s.prism([(x + .2, HIGH), (x + OUT, LOW), (x + OUT, LOW + 1.4), (x + .2, HIGH + 1.4)], "y", y1 - 1, y2 + 1, RUST, True)
    slope = lambda a, b, v0, v1, paint: s.prism([(x + v0, top(v0) + 1.4), (x + v1, top(v1) + 1.4), (x + v1, top(v1) + 2.4), (x + v0, top(v0) + 2.4)], "y", a, b, paint)
    slope(y1 + 6, y1 + 38, 4, 40, own("siding_mint"))
    slope(y2 - 34, y2 - 4, 14, OUT + 1, own("rust_red"))
    tip = degrees(atan((HIGH - LOW) / OUT))
    for v, y in ((20, y1 + 20), (30, y2 - 22)):
        s.prop("tire_rubber_worn", x + v + 2.6 * sin(pi * tip / 180), y, top(v) + 2.4 + 1.2 + 2.9 * cos(pi * tip / 180), (tip - 90, 0, 0), .86)

    # The board on top. Somebody has been at it with a spray can
    low, tall = LOW + 4, 88 * s.shape_of("sign_store") / 100
    for y in (y1 + 14, y2 - 17):
        s.box((x + 43.6, y, LOW - 3, x + 46.6, y + 3, low + tall + .8), DARK_WOOD)
    s.box((x + 46.6, y1 + 4, low, x + 48, y2 - 4, low + tall), PLYWOOD)
    s.picture("sign_store", Wall((x + 46.6, y1 + 4, x + 48, y2 - 4), "E"), 0, 88, low, low + tall, .5)

    # An awning cut from a beach umbrella, and party lights that stay on all day
    for k in range(8):
        a, b = 93.4 - 7.3 * k, 93.4 - 7.3 * (k + 1)
        s.prism([(x + 43.2, 91.4), (x + 58, 98), (x + 58, 98.8), (x + 43.2, 92.4)], "y", y2 - a, y2 - b, own("paint_red" if k % 2 else "paint_cream"))
    for u in (36.4, 92):
        s.pole((*p.at(u, 46.6), 46), (*p.at(u, 57), 97.8), .6, DARK_WOOD)
    string_lights(q, (x + OUT - .4, y2 - 1, LOW + .4), (x + OUT - .4, y1 + 1, LOW + .4), 5)

    # What they sell
    p.prop("dea_movies", 70, 10.4, 49.4, 0, 1, False)
    p.prop("dea_smokes", 41, 8, 50, 0, 1, False)
    for k in range(5):
        p.prop("cigarette_carton_0%d" % (1 + k % 2), 41 + q.rng.uniform(-.6, .6), 7.2, 75.2 + 2.05 * k, 90 + q.rng.uniform(-7, 7), 1.1, False)
    for k, (u, v, turn) in enumerate(((64, 41, 20), (67.4, 43.4, -35), (61, 44, 75))):
        p.prop("cigarette_pack_0%d" % (1 + k % 2), u, v, 46, turn, 1.1, False)
    p.prop("cash_register_vintage", 84, 41.4, 46, 0, .5, False)
    p.prop("magazine_flat_hunting_01", 51, 42, 46, 78, .9, False)
    lamp(s, *p.at(62, 29), 82, 120, "1 0.82 0.58", 11.4)

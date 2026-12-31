"""The holes zombies come out of: dug under the gates, and broken through the floor of Julian's trailer. Used by tools/looks.py.

Where they are comes from GATE_SPAWNS and SPAWNS in tools/layout.py. They stay flat enough to walk over, because once a gate is
bought everybody runs across them.
"""
import random
from math import cos, pi, radians, sin

import layout as L
from clutter import soft
from looks import DARK_WOOD, OLD_PLANKS, PLYWOOD, own
from yards import Unseen

LOOSE, DAMP, PIT = "t7_dirt_fertile_blend", "t7_dirt_fertile_dark_wet_blend", own("pit")
CLOD = "fxp_debris_dirt_clod_01_brown"
UNDER = 32  # from where the ground starts, back to the middle of the gate


def dig(s, h):
    """Loose earth thrown out in front, and a dark pit that goes in under the bottom rail."""
    rng = s.rng
    dx, dy = round(cos(radians(h.yaw))), round(sin(radians(h.yaw)))
    at = lambda out, side: (h.x + dx * out - dy * side, h.y + dy * out + dx * side)
    for out, side, r in ((14, 0, 62), (2, -26, 40), (4, 27, 42)):
        soft(s, LOOSE, *at(out + rng.uniform(-4, 4), side + rng.uniform(-4, 4)), r, .95)
    for n, (out, r) in enumerate(((-L.DIG - UNDER + 16, 30), (-L.DIG - 6, 33), (-L.DIG + 12, 34), (-4, 30))):  # one long pit, from the gate out to where they come up
        soft(s, DAMP, *at(out, rng.uniform(-3, 3)), r + 9, 1.05 + .05 * n, 255)
        soft(s, PIT, *at(out, rng.uniform(-3, 3)), r, 1.3 + .05 * n, 255)
    for k in range(16):  # what they threw out, in a ring that's open toward the gate, with the biggest lumps closest
        turn, far = radians(rng.uniform(-125, 125)), rng.uniform(30, 60)
        s.prop(CLOD, *at(far * cos(turn) - 2, far * sin(turn)), 0, rng.uniform(0, 360), rng.uniform(1.8, 5) * (1.25 - far / 120))


def broken_floor(s, spot):
    """Floorboards that gave way, each one snapped off somewhere else, with nothing but dark and dirt underneath."""
    rng, z = s.rng, L.floor_at(spot.x, spot.y)
    wide, n = 9, 6
    for k in range(n):
        y = spot.y + (k - n / 2) * wide
        far = 31 * (1 - abs(k - (n - 1) / 2) / n)  # longest in the middle
        a, b = spot.x - far - rng.uniform(-3, 8), spot.x + far + rng.uniform(-3, 8)
        s.box((a - rng.uniform(4, 9), y - .6, z, b + rng.uniform(4, 9), y + wide + .6, z + .25 + .02 * (k % 2)), PLYWOOD)  # bare wood where the rest tore off
        s.box((a, y + .4, z, b, y + wide - .4, z + .5), own("vinyl"))
        for end, side in ((a, -1), (b, 1)):  # splinters that still stick out over the gap
            for c in (rng.uniform(.8, 2.4), rng.uniform(4.6, 6.4)):
                long = rng.uniform(3, 9)
                s.box((min(end, end - side * long), y + c, z, max(end, end - side * long), y + c + rng.uniform(.8, 1.8), z + .7), rng.choice((OLD_PLANKS, DARK_WOOD)))
    soft(s, PIT, spot.x, spot.y, 22, z + .75, 255)
    soft(s, LOOSE, spot.x + rng.uniform(-14, 14), spot.y - 24, 24, z + .85, 200)
    for k, (dx, dy, turn) in enumerate(((-24, 35, 9), (27, 34, -14), (-38, -29, 38), (-20, 37, -21))):  # and boards that got pushed out of the way, flat enough to walk over
        c, d, long, half = cos(radians(turn)), sin(radians(turn)), rng.uniform(12, 17), rng.uniform(2.2, 3)
        low = z + (1.2 if k == 3 else 0)  # the last one lies across the first
        s.prism([(spot.x + dx + u * long * c - v * half * d, spot.y + dy + u * long * d + v * half * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "z", low, low + 1.1, (OLD_PLANKS, DARK_WOOD)[k % 2])
    for k in range(9):
        turn, far = rng.uniform(0, 2 * pi), rng.uniform(26, 42)
        s.prop(CLOD, spot.x + far * cos(turn), spot.y + far * .8 * sin(turn), z, rng.uniform(0, 360), rng.uniform(1.2, 3))


def extras(s):
    for h in L.GATE_SPAWNS:
        dig(Unseen(s, random.Random(f"hole {h.name}")), h)
    for spots in L.SPAWNS.values():
        for spot in spots:
            if spot.how == "floor":
                broken_floor(Unseen(s, random.Random(f"hole {spot.name}")), spot)

"""The holes zombies dig under the gates. Used by tools/looks.py.

Where they are comes from GATE_SPAWNS in tools/layout.py. They stay flat enough to walk over, because once the gate is bought
everybody runs across them.
"""
import random
from math import cos, pi, radians, sin

import layout as L
from clutter import soft
from looks import own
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


def extras(s):
    for h in L.GATE_SPAWNS:
        dig(Unseen(s, random.Random(f"hole {h.name}")), h)

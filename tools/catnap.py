"""Catnap Acres: a cat daycare with its own obstacle course, in the field behind the rental trailers.

The place, its name, its signs, its cats and everything in it are our own designs. You run the course the way the cats do:
through the hoops, over the poles and down the tunnel. The hoops and poles stop nobody. Whatever is solid sits inside an
invisible block from tools/layout.py, and the cats only sit where nobody can walk.
"""
from math import cos, hypot, pi, radians, sin

import layout as L
import looks
import yards
from looks import (CONCRETE, DARK, DARK_WOOD, DIRT_OVER, GREY, OLD_PLANKS, PLANKS, PLYWOOD, POOL, RUBBER, SHINGLES, SOIL, WHITE, Local, Wall, letters_long, on_ellipse, own, patch)
from places import BRASS, ROPE, STEEL, gable, lamp, string_lights, tractor, wire
from yards import FLOWERS, GRASSES, Plot

PLUM, SUN, CORAL, MINT, CREAM, TEAL = (own("paint_" + n) for n in ("plum", "sun", "coral", "mint", "cream", "teal"))
PLUSH = [own("plush_" + n) for n in ("coral", "teal", "cream")]
SAND = ("t7_rock_sand_crumbled_medium", 64)
COATS = {"sit": ("orange", "tux", "grey"), "loaf": ("night", "toast", "ginger"), "stand": ("smoke", "milk"), "flop": ("custard", "marmalade")}
# The twelve cats there are now. Which one it is comes from the spot, so the shuffle still uses the names above and nothing else moves
for _pose, _now in {"sit": ("orange", "tux", "grey", "calico"), "loaf": ("night", "toast", "point"), "stand": ("smoke", "milk", "tortie"), "flop": ("custard", "curl")}.items():
    looks.MIXED.update({f"dea_cat_{old}": tuple(f"dea_cat_{n}" for n in _now) for old in COATS[_pose]})
RING, MIDDLE = 62, 56  # how far a hoop's rim is from its middle, and how high that middle is


# --- Small parts --------------------------------------------------------------------------

def cat(s, x, y, z, turn, pose="sit", size=.9):
    """One cat, looking the way it is turned. None of them are helping."""
    turn = (turn[0], turn[1] + s.rng.uniform(-12, 12), turn[2]) if isinstance(turn, tuple) else turn + s.rng.uniform(-14, 14)
    s.prop("dea_cat_" + s.rng.choice(COATS[pose]), x, y, z, turn, size * s.rng.uniform(.94, 1.06))


def cat_in(p, u, v, z, turn=0, pose="sit", size=.9):
    """The same, in a yard. A turn of 0 looks out over the path."""
    cat(p.s, *p.at(u, v), z, turn + p.out, pose, size)


def against(s, b, back):
    """A box that stands against the fence on one side of the field, drawn from that fence outwards."""
    return Plot(s, L.Yard(*b[1:5], back, b.kind, "field_zone"))


def board(p, name, u0, u1, v, low, d=.4, frame=DARK_WOOD, backing=PLYWOOD):
    """One of our signs in a yard, facing out."""
    (xa, ya), (xb, yb) = p.at(u0, v), p.at(u1, v)
    w = Wall((min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)), {"S": "N", "N": "S", "W": "E", "E": "W"}[p.y.back])
    tall = w.long * p.s.shape_of(name) / 100
    if backing:
        p.box(u0, u1, v - 1.4, v, low, low + tall, backing)
    p.s.picture(name, w, 0, w.long, low, low + tall, d, frame)


def standing(s, name, x, y, facing, wide, low, legs=True, back=None):
    """A sign on legs, out in the open. back is another picture for its other side."""
    tall, flat = wide * s.shape_of(name) / 100, facing in "SN"
    rect = (x - wide / 2, y - 1, x + wide / 2, y + 1) if flat else (x - 1, y - wide / 2, x + 1, y + wide / 2)
    s.box((*rect[:2], low - 1.5, *rect[2:], low + tall + 1.5), PLUM)
    s.picture(name, Wall(rect, facing), 0, wide, low, low + tall, .3, None)
    if back:
        s.picture(back, Wall(rect, {"S": "N", "N": "S", "E": "W", "W": "E"}[facing]), 0, wide, low, low + wide * s.shape_of(back) / 100, .3, None)
    if legs:
        for e in (-.36, .36):
            px, py = (x + e * wide, y) if flat else (x, y + e * wide)
            s.box((px - 1.6, py - 1.6, 0, px + 1.6, py + 1.6, low - 1), DARK_WOOD, True)


SITTING = [(.10, 0), (.66, 0), (.67, .05), (.59, .09), (.58, .42), (.64, .53), (.76, .57), (.82, .65), (.79, .76), (.73, .84), (.74, .99), (.63, .89), (.54, .89), (.45, .99), (.44, .80), (.45, .66), (.33, .52), (.17, .36), (.08, .18)]


def cutout(s, x, y, facing, tall, paint, z=0.0, flip=False):
    """A cat cut out of plywood, painted on one side. facing is the way its flat side looks."""
    flat = facing in "SN"
    shape = [(((.4 - a) if flip else (a - .4)) * tall, z + c * tall) for a, c in SITTING]
    at, across = (y, x) if flat else (x, y)
    s.prism([(across + a, c) for a, c in shape], "y" if flat else "x", at - .8, at + .8, paint)


def striped(s, axis, at, low, high, r, paint, other=CREAM, step=15):
    """A pole in two colours, lying along x or y."""
    n = max(2, round((high - low) / step))
    for k in range(n):
        s.beam(axis, at, low + (high - low) * k / n, low + (high - low) * (k + 1) / n, r, (paint, other)[k % 2], 8)


def fish_line(s, p, q, sag=12):
    """Wooden fish on a string, instead of flags. The string has to run straight along x or y."""
    wire(s, p, q, sag, .3, CREAM)
    axis = 0 if abs(q[0] - p[0]) > abs(q[1] - p[1]) else 1
    long = abs(q[axis] - p[axis])
    n = max(3, round(long / 26))
    lo = p if p[axis] < q[axis] else q
    hi = q if lo is p else p
    for k in range(n):
        t = (k + .5) / n
        a, side = lo[axis] + long * t, lo[1 - axis]
        z = lo[2] + (hi[2] - lo[2]) * t - sag * 4 * t * (1 - t) - 2.4 - s.rng.uniform(0, 1.4) * .5  # the string runs through its back
        way = 1 if k % 2 else -1
        paint = (CORAL, SUN, MINT, TEAL)[k % 4]
        for shape in (on_ellipse(a, z, 6.6, 3.5, 10), [(a - way * 5, z), (a - way * 10.4, z + 3.8), (a - way * 10.4, z - 3.8)]):
            s.prism(shape, "y" if axis == 0 else "x", side - .45, side + .45, paint)


def slab(s, x, y, turn):
    """A stepping stone with somebody's paw in it."""
    c, d = cos(turn), sin(turn)
    at = lambda a, b: (x + a * c - b * d, y + a * d + b * c)
    s.prism([at(*q) for q in ((-12, -12), (12, -12), (12, 12), (-12, 12))], "z", 0, 1.5, CONCRETE)
    s.whole("dea_paw_stone", [[(*at(a * 11.6, b * 11.6), 1.62, 255, (1 + a) / 2, (1 - b) / 2) for b in (-1, 1)] for a in (-1, 1)])


# --- The course ---------------------------------------------------------------------------

def hoop(s, n, h):
    """A hoop big enough for a person. It stands on the ground, so you can run straight through."""
    x, y, r = h.x, h.y, RING
    ring = [(x + r * cos(2 * pi * k / 28), y, MIDDLE + r * sin(2 * pi * k / 28)) for k in range(28)]
    for k, p in enumerate(ring):
        q = ring[(k + 1) % 28]
        if max(p[2], q[2]) > 0:
            s.pole(p, q, 2.7, (PLUM if h.fire else CORAL, CREAM)[k % 2])
    for e in (-1, 1):  # a stand on each side holds it up
        inner, outer = x + e * 60, x + e * (h.wide / 2 - 2)
        lo, hi = min(inner, outer), max(inner, outer)
        s.box((lo, y - 7, 0, hi, y + 7, 9), PLUM, True)
        s.box((x + e * 64 - 2, y - 2, 9, x + e * 64 + 2, y + 2, 92), DARK_WOOD, True)
        s.pole((x + e * (h.wide / 2 - 5), y, 9), (x + e * 65, y, 62), 1.5, DARK_WOOD, True)
        cutout(s, x + e * (62 + (h.wide / 2 - 62) / 2), y - 5.6, "S", 27, (SUN, MINT)[e > 0], 9, e < 0)
    # Its number, on both sides
    s.box((x - 11, y - 1.4, MIDDLE + r - 1, x + 11, y + 1.4, MIDDLE + r + 21), SUN)
    for side in "SN":
        s.words(Wall((x - 11, y - 1.4, x + 11, y + 1.4), side), str(n), 11, MIDDLE + r + 3, 14, .4)
    if h.fire:  # flames, cut out of felt
        for k in range(21):
            t = radians(-24 + 228 * k / 20)
            long, wide = s.rng.uniform(12, 21), s.rng.uniform(4.4, 6.4)
            lean = t + s.rng.uniform(-.12, .12)
            base = [(x + (r + 1.5) * cos(t) + e * wide * sin(t), MIDDLE + (r + 1.5) * sin(t) - e * wide * cos(t)) for e in (-1, 1)]
            tip = (x + (r + 1.5 + long) * cos(lean), MIDDLE + (r + 1.5 + long) * sin(lean))
            if min(base[0][1], base[1][1]) > 6:
                s.prism([*base, tip], "y", y - .7 + .5 * (k % 2), y + .3 + .5 * (k % 2), (CORAL, SUN, own("paint_orange"))[k % 3])


def jump(s, k, j):
    """Poles at shin height between two stands, the way a horse show does it. Low enough to step over."""
    flat = j.y1 == j.y2
    axis, line, lo, hi = ("x", j.y1, j.x1, j.x2) if flat else ("y", j.x1, j.y1, j.y2)
    paint = (CORAL, TEAL, PLUM, SUN)[k % 4]
    put = lambda a0, a1, c0, c1, z0, z1, what, solid=False: s.box((a0, line + c0, z0, a1, line + c1, z1) if flat else (line + c0, a0, z0, line + c1, a1, z1), what, solid)
    for a, way in ((lo, 1), (hi - 8, -1)):  # the stands: a post, a foot and a ladder of pegs
        put(a + 1, a + 7, -8, 8, 0, 3, DARK_WOOD, True)
        put(a + 2, a + 6, -2, 2, 3, 46, CREAM, True)
        for z in (12, 24, 36):
            put(a + 1.6, a + 6.4, -2.4, 2.4, z, z + 5, paint)
        s.tube(*((a + 4, line) if flat else (line, a + 4)), 46, 49, 3.4, SUN, 8)
    for z, off in ((8, 0), (15.4, 0)) if j.style != "spread" else ((6, -9), (11, 0), (15.6, 9)):
        striped(s, axis, (line + off, z), lo + 5, hi - 5, 2, paint)
        if off:  # this one hangs on an arm from each post
            for a in (lo + 4, hi - 6):
                put(a, a + 2, min(off, 0), max(off, 0), z - 1.4, z + 1.4, DARK_WOOD)
    if j.style == "brush":  # a strip of long grass under the poles
        for n in range(round((hi - lo - 20) / 9)):
            a = lo + 13 + 9 * n
            s.prop(s.rng.choice(GRASSES[:3]), *((a, line + s.rng.uniform(-3, 3)) if flat else (line + s.rng.uniform(-3, 3), a)), -1, s.rng.uniform(0, 360), s.rng.uniform(.26, .36))


def tunnel(s):
    """The play tunnel, big enough for people. The way in is a cat's open mouth, at both ends."""
    x1, y1, x2, y2 = L.TUNNEL
    x, r, mid = (x1 + x2) / 2, 57, 50
    arc = [radians(-62 + 304 * k / 20) for k in range(21)]
    n = 6
    for k in range(n):  # one stripe of cloth at a time, seen from outside and inside
        a, b, paint = y1 + (y2 - y1) * k / n, y1 + (y2 - y1) * (k + 1) / n, (CORAL, SUN, MINT)[k % 3]
        for q, way in ((r, 1), (r - .5, -1)):
            rows = [[(x + q * cos(t), y, mid + q * sin(t), 255, y, q * t) for y in (a, b)] for t in arc]
            s.sheet(paint, rows[::way])
    for k in range(n + 1):
        y = y1 + (y2 - y1) * k / n
        ring = [(x + (r + .6) * cos(t), y, mid + (r + .6) * sin(t)) for t in arc[::2]]
        for p, q in zip(ring, ring[1:]):
            s.pole(p, q, 1.3, PLUM)
    for y, side in ((y1, "S"), (y2, "N")):  # a face over each end
        out = -1 if side == "S" else 1
        face = [(x - 62, 98), (x + 62, 98), (x + 66, 118), (x + 63, 152), (x + 36, 137), (x - 36, 137), (x - 63, 152), (x - 66, 118)]
        a, b = sorted((y + out * 1.5, y + out * 4))
        s.prism(face, "y", a, b, own("paint_orange"))
        front = y + out * 4
        flat = lambda shape, deep, what: s.prism(shape, "y", *sorted((front, front + out * deep)), what)
        for e in (-1, 1):
            flat([(x + e * 58, 144), (x + e * 60, 126), (x + e * 45, 135)], .5, own("plastic_pink"))
            flat(on_ellipse(x + e * 26, 120, 9.6, 8, 14), .6, own("cat_eye"))
            flat(on_ellipse(x + e * 26, 120, 2.6, 7.4, 10), 1.0, DARK)
            for z0, z1 in ((108, 113), (105, 105), (102, 97)):
                s.pole((x + e * 16, front + out * .6, z0), (x + e * 60, front + out * 2, z1), .4, CREAM)
        flat([(x - 6, 110), (x + 6, 110), (x, 103)], 1.0, own("plastic_pink"))
        for e in (-1, 1):  # cheeks, down to the ground
            s.box((x + e * 56 - 8, *(sorted((y, y + out * 3))[0:1]), 0, x + e * 56 + 8, sorted((y, y + out * 3))[1], 98), own("paint_orange"), True)
    cat(s, x - 12, (y1 + y2) / 2 + 30, mid + r - .4, 90, "loaf")
    cat(s, x + 10, (y1 + y2) / 2 - 44, mid + r - .6, 250, "sit")
    standing(s, "sign_tail", x1 + 9, y2 + 9, "N", 26, 40)


def arch(s):
    """The way in, right after the gate from the entrance road."""
    y, x1, x2 = L.ARCH_Y, -1536, -1280
    for x in (x1 + 4, x2 - 4):
        s.box((x - 4, y - 4, 0, x + 4, y + 4, 208), PLUM, True)
        for z in (30, 60, 90, 120, 150, 180):
            s.box((x - 4.5, y - 4.5, z, x + 4.5, y + 4.5, z + 7), SUN)
    for z in (118, 204):
        s.box((x1 + 8, y - 2, z, x2 - 8, y + 2, z + 5), PLUM)
    wide, low = 186, 124
    tall, x = wide * s.shape_of("sign_catnap") / 100, (x1 + x2) / 2
    s.box((x - wide / 2 - 3, y - 2.2, low - 1, x + wide / 2 + 3, y + 2.2, low + tall + 1), PLUM)
    s.picture("sign_catnap", Wall((x - wide / 2, y - 2.2, x + wide / 2, y + 2.2), "N"), 0, wide, low, low + tall, .3, None)
    s.picture("sign_back", Wall((x - 62, y - 2.2, x + 62, y + 2.2), "S"), 0, 124, low + 12, low + 12 + 124 * s.shape_of("sign_back") / 100, .3, None)
    for e in (-1, 1):  # ears
        for shape, deep, what in (([(x + e * 40, 209), (x + e * 92, 209), (x + e * 80, 250)], 2, PLUM), ([(x + e * 50, 210), (x + e * 84, 210), (x + e * 77, 238)], 2.7, CORAL)):
            s.prism(shape, "y", y - deep, y + deep, what)
        lamp(s, x + e * 50, y + 34, low + tall + 6, 150)
    string_lights(s, (x1 + 8, y + 3, 120), (x2 - 8, y + 3, 120), 7)
    cat(s, x, y, 209, 90, "sit", 1.05)


def weave(s, b):
    """Weave poles. The record is one cat, once, by accident."""
    x = (b.x1 + b.x2) / 2
    s.box((x - 3, b.y1 + 2, 0, x + 3, b.y2 - 2, 1.6), PLUM, True)
    for k in range(6):
        y = b.y1 + 9 + (b.y2 - b.y1 - 18) * k / 5
        for n in range(5):
            s.tube(x, y, 1.6 + 10 * n, 11.6 + 10 * n, 1.7, (CREAM, (CORAL, TEAL)[k % 2])[n % 2], 8, True)
        s.tube(x, y, 51.6, 54, 2.8, SUN, 8)
    cat(s, x, b.y1 + 20.5, 1.6, 90, "sit", .7)
    cat(s, x, b.y2 - 20.5, 1.6, 270, "loaf", .7)


def aframe(s, b):
    """Two ramps leaning on each other. Up one side, down the other, or just sit on top."""
    p = Local(s, b)
    n, w, top = p.long, p.wide, 84
    for flip in (0, 1):
        side = lambda a: n - a if flip else a
        at = lambda t, d=0.0: (side(2 + (n / 2 - 3) * t - d * .76), top * t + d * .64)
        for t0, t1, what in ((0, .34, SUN), (.34, 1, (CORAL, TEAL)[flip])):
            p.side([at(t0), at(t1), at(t1, 5), at(t0, 5)], 3, w - 3, what)
        for k in range(7):  # strips to hold on to
            t = .10 + .125 * k
            p.side([at(t, 5), at(t + .022, 5), at(t + .022, 6.6), at(t, 6.6)], 4, w - 4, CREAM)
        for c in (5, w - 8):
            p.side([at(.52), at(.58), (side(n / 2 - 14), 0), (side(n / 2 - 19), 0)], c, c + 3, DARK_WOOD)
    p.box(26, n - 26, w / 2 - 1.5, w / 2 + 1.5, 25, 28, DARK_WOOD)
    cat(s, *p.at(n / 2, w / 2 - 1), top + 2.8, 90 + p.turn, "loaf")
    cat(s, *p.at(35, w / 2 + 2), 44, (-48, p.turn, 0), "stand", .85)
    cat(s, *p.at(n / 2 + 4, w / 2 + 6), 0, 40, "flop")


def litter(s, b):
    """The Sandbox. Twelve feet across, raked every morning, and the cats know exactly what it's for."""
    x1, y1, x2, y2 = b[1:5]
    rng = s.rng
    for r in ((x1 + 2, y1 + 2, x2 - 2, y1 + 10), (x1 + 2, y2 - 10, x2 - 2, y2 - 2), (x1 + 2, y1 + 10, x1 + 10, y2 - 10), (x2 - 10, y1 + 10, x2 - 2, y2 - 10)):
        s.box((*r[:2], 0, *r[2:], 21), TEAL, True)
        s.box((r[0] - 1.4, r[1] - 1.4, 21, r[2] + 1.4, r[3] + 1.4, 23.4), CREAM, True)
    s.box((x1 + 10, y1 + 10, 0, x2 - 10, y2 - 10, 14), SAND, True)
    for k in range(9):  # rake lines
        y = y1 + 20 + 11.6 * k
        s.prism([(y - 3, 14), (y + 3, 14), (y, 16.2)], "x", x1 + 14 + 26 * (k > 5), x2 - 14, SAND)
    for x, y, r in ((x1 + 36, y2 - 34, 8), (x2 - 46, y1 + 40, 6), (x1 + 66, y1 + 30, 5)):  # evidence
        for z, q in ((14, 1), (17, .74), (19.4, .4)):
            s.tube(x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), z, z + 3, r * q, SAND, 9)
    # A scoop, for whoever draws the short straw
    x, y = x2 - 34, y2 - 38
    s.pole((x, y, 18), (x + 15, y + 9, 104), 2.6, own("paint_blue"), True)
    s.tube(x + 15.4, y + 9.2, 102, 106, 4.4, own("paint_blue"), 8)
    for k in range(6):
        s.box((x - 15 + 5.4 * k, y - 3, 6, x - 12 + 5.4 * k, y - 1, 34), own("paint_blue"), True)
    for z in (8, 31):
        s.box((x - 15, y - 3.4, z, x + 15, y - .6, z + 3.4), own("paint_blue"), True)
    # Some of them like a bit of privacy
    for (ax, ay), (bx, by) in (((x1 + 14, y2 - 16), (x1 + 34, y2 - 24)), ((x1 + 34, y2 - 24), (x1 + 52, y2 - 14))):
        long = hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / long, (bx - ax) / long
        s.prism([(ax, ay), (bx, by), (bx + nx * 1.4, by + ny * 1.4), (ax + nx * 1.4, ay + ny * 1.4)], "z", 14, 31, PLUM, True)
    cat(s, x1 + 33, y2 - 15, 14, 250, "sit", .92)
    cat(s, x1 + 52, y1 + 44, 15, 320, "stand")
    cat(s, x2 - 7, y1 + 60, 23, 0, "loaf")
    cat(s, x1 + 80, y1 + 7, 23, 270, "sit")
    cat(s, x2 - 52, y1 + 66, 15, 130, "flop")
    standing(s, "sign_sandbox", x1 + 40, y1 + 6, "S", 44, 34, False)
    for x in (x1 + 24, x1 + 56):
        s.box((x - 1.4, y1 + 4.6, 20, x + 1.4, y1 + 7.4, 34), DARK_WOOD)


# --- The big can, and what stands along the fences ----------------------------------------

def catcan(s, b):
    """The World's Second Largest Can of Cat Food. Somebody opened it, and nobody has finished it."""
    x, y, rng = (b.x1 + b.x2) / 2 + 14, (b.y1 + b.y2) / 2, s.rng
    r, low, high, n = 60, 18, 176, 40
    for k in range(4):  # it stands on a crib of railway ties
        for off in (-52, -18, 16, 50):
            box = (x - 66, y + off - 6, x + 66, y + off + 6) if k % 2 == 0 else (x + off - 6, y - 66, x + off + 6, y + 66)
            s.box((*box[:2], 4.4 * k, *box[2:], 4.4 * k + 4.4), DARK_WOOD if k % 2 else OLD_PLANKS, True)
    s.tube(x, y, low, high - 10, r - 1, STEEL, 28, True)
    # Its open top hangs just clear of the can, behind a band. If they touched, their corners would be added to the can's own,
    # and the build stops when one shape has too many
    outer, inner = on_ellipse(x, y, r - 1, r - 1, 28), on_ellipse(x, y, r - 3.6, r - 3.6, 28)
    for k in range(28):
        s.prism([outer[k], outer[(k + 1) % 28], inner[(k + 1) % 28], inner[k]], "z", high - 9.8, high, STEEL)
    for z, q in ((low, r + 1.6), (low + 5, r + .6), (low + 24, r + .9), (high - 26, r + .9), (high - 11.2, r + .6)):
        s.tube(x, y, z, z + 2.4, q, STEEL, 28)
    z0, z1 = low + 28, high - 28
    for half in (0, 1):  # the label goes all the way round, in two pieces
        rows = []
        for i in range(n // 2 + 1):
            t = -pi / 2 - pi * 2 * (i + half * n / 2) / n
            rows.append([(x + (r + .4) * cos(t), y + (r + .4) * sin(t), z, 255, 1 - (i / (n / 2) + half) / 2, v) for z, v in ((z0, 1), (z1, 0))])
        s.whole("dea_label_cat", rows[::-1])
    # The lid is peeled back. The top is still good
    s.tube(x, y, high - 9.8, high - 5, r - 3.9, own("tuna"), 28)
    for _ in range(46):
        t, q = rng.uniform(0, 2 * pi), (r - 10) * rng.random() ** .5
        s.prism(on_ellipse(x + q * cos(t), y + q * sin(t), rng.uniform(5, 9), rng.uniform(3, 6), 7, t), "z", high - 5, high - 3.4 + rng.uniform(0, 3), own("tuna"))
    for face, off in ((1, 0), (-1, .6)):  # a round lid, bent up from its hinge
        q, rows = r - 3, []
        for k in range(13):
            t = -1 + 2 * k / 12
            half, rise = q * max(0, 1 - t * t) ** .5, (t + 1) / 2
            rows.append([(x + q * .72 + 26 * rise ** 1.6 + off, y + half * (j / 4 - 1), high - 4 + 2 * q * rise * .94, 255, q * t, half * (j / 4 - 1)) for j in range(9)])
        s.sheet(STEEL, rows[::face])
    for dx, dy, turn, pose in ((-40, -30, 200, "stand"), (-22, 34, 160, "sit"), (6, -12, 230, "flop")):
        cat(s, x + dx, y + dy, high - 3.4, turn, pose)
    # A bowl to match, filled by ladder
    bx, by, q = b.x1 + 42, y, 37
    for z, wide in ((0, q), (7, q - 2.5), (14, q - 5)):
        s.tube(bx, by, z, z + 7, wide, CORAL, 22, True)
    s.tube(bx, by, 21, 23, q - 4, CREAM, 22, True)
    s.tube(bx, by, 22, 24.4, q - 8, own("kibble"), 20, True)
    for _ in range(54):
        t, d = rng.uniform(0, 2 * pi), (q - 10) * rng.random() ** .5
        z = 24 + 7 * (1 - d / q) + rng.uniform(-1, 1)
        s.prism(on_ellipse(bx + d * cos(t), by + d * sin(t), rng.uniform(2.4, 3.4), rng.uniform(1.8, 2.6), 6, t), "z", 23, z, own("kibble"))
    for t, pose in ((100, "stand"), (155, "sit"), (205, "stand"), (262, "loaf")):  # dinner time
        cx, cy = bx + (q + 9) * cos(radians(t)) * .92, by + (q + 11) * sin(radians(t))
        cat(s, max(cx, b.x1 + 9), cy, 0, t + 180, pose)
    standing(s, "sign_can", b.x1 + 40, b.y1 + 8, "S", 66, 24)
    s.pole((bx + 26, by - 34, 0), (x - r + 4, by - 26, high + 8), 1.5, OLD_PLANKS, True)  # the ladder
    s.pole((bx + 26, by - 20, 0), (x - r + 4, by - 12, high + 8), 1.5, OLD_PLANKS, True)
    for k in range(11):
        t = (k + .6) / 11.6
        a = (bx + 26 + (x - r + 4 - bx - 26) * t, (high + 8) * t)
        s.pole((a[0], by - 34 + 8 * t, a[1]), (a[0], by - 20 + 8 * t, a[1]), .9, OLD_PLANKS)
    fish_line(s, (b.x1 + 4, b.y2 - 5, 92), (b.x1 + 4, b.y1 + 5, 92), 9)
    for py in (b.y1 + 5, b.y2 - 5):
        s.tube(b.x1 + 4, py, 0, 94, 1.8, PLUM, 6, True)


def checkin(s, b):
    """Where people hand over their cats, and get handed the rules."""
    p = against(s, b, "E")
    n, rng = p.long, s.rng
    p.box(2, n - 2, 5.6, 7.6, 0, 94, PLUM)  # just clear of the fence posts
    wide = (n - 10) / 5  # pigeonholes, full of cats
    for low in (46, 70):
        p.box(4, n - 4, 7.6, 22, low - 1.6, low, CREAM)
    p.box(4, n - 4, 7.6, 22, 92, 93.6, CREAM)
    for k in range(6):
        p.box(4 + wide * k, 5.6 + wide * k, 7.6, 22, 46, 92, CREAM)
    for k in range(10):
        u, z = 5 + wide * (k % 5 + .5), (46, 70)[k // 5]
        if k in (2, 6, 9):
            p.prop(rng.choice(("sin_wool_blanket_folded_01_blue", "sin_wool_blanket_folded_01_red", "bed_pillow_barrack_folded")), u, 14, z, 90, .5)
        else:
            cat_in(p, u, 14, z, 0, rng.choice(("loaf", "sit") if k // 5 else ("loaf", "loaf", "sit")), .74)
    p.box(4, n - 4, 40, 43, 0, 39.6, TEAL)  # the counter
    for u in range(8, int(n) - 8, 14):
        p.box(u, u + 1.6, 43, 43.6, 2, 38, CREAM)
    for u in (4, n - 7):
        p.box(u, u + 3, 26, 40, 0, 39.6, TEAL)
    p.box(1, n - 1, 23, 46, 39.6, 42.6, PLANKS)
    p.tube(20, 38, 42.6, 44, 2.6, BRASS, 12)
    p.tube(20, 38, 44, 45.4, .7, DARK, 6)
    p.prop("nt_2020_books_row02", 34, 29, 42.6, 270, .7)
    p.prop("food_jar_jam_lrg_02", 84, 30, 42.6, 0, .9)
    cat_in(p, 98, 33, 42.6, 20, "flop", .9)
    board(p, "sign_catrates", 74, 110, 43.8, 3, .3, None, None)
    for u in (3, n - 6):  # an awning on two posts and the back wall, and the sign on top of it
        p.box(u, u + 3, 42, 45, 42.6, 110, PLUM)
        p.box(u, u + 3, 5.6, 7.6, 94, 108, PLUM)
    for k in range(12):
        u0, u1 = (n + 8) * k / 12 - 4, (n + 8) * (k + 1) / 12 - 4
        (xa, ya), (xb, yb) = p.at(u0, 0), p.at(u1, 50)
        s.prism([(xa, 109), (xb, 98), (xb, 99.6), (xa, 110.6)], "y", *sorted((ya, yb)), (CORAL, CREAM)[k % 2])
        p.box(u0, u1, 49.4, 50.2, 92 + 1.4 * (k % 2), 99, (CORAL, CREAM)[k % 2], False)
    board(p, "sign_checkin", 6, n - 6, 46, 104)
    lamp(s, *p.at(n / 2, 30), 84, 190)


def cattower(s, b):
    """The High-Rise. Every floor is taken, and the penthouse has a waiting list."""
    p = against(s, b, "W")
    n, d = p.long, p.deep
    p.box(3, n - 3, 3, d - 4, 0, 5, PLUSH[1])
    floors = [(30, 26, 20, 148, 0), (30, 26, 15, 84, 2), (74, 32, 24, 100, 1), (116, 26, 20, 126, 2), (116, 26, 17, 66, 0), (52, 68, 18, 54, 2), (102, 70, 20, 40, 1)]
    for u, v, top in ((30, 26, 148), (74, 32, 100), (116, 26, 126), (52, 68, 54), (102, 70, 40)):
        p.s.tube(*p.at(u, v), 5, top, 5.4, ROPE, 10, True)
    for k, (u, v, r, z, c) in enumerate(floors):
        p.box(u - r, u + r, v - r, v + r, z, z + 4, PLUSH[c])
        p.box(u - r - .8, u + r + .8, v - r - .8, v + r + .8, z - 1.4, z, CREAM)
        cat_in(p, u + (0 if z not in (84, 66) else 9), v + 2, z + 4, s.rng.uniform(-50, 50), ("sit", "flop", "loaf", "stand", "loaf", "sit", "flop")[k], .88)
    # A little house halfway up, with somebody's eyes in it
    p.box(58, 92, 16, 48, 58, 60, CREAM)
    for r in ((58, 60, 16, 48), (90, 92, 16, 48), (60, 90, 16, 18)):
        p.box(*r, 60, 92, PLUSH[0])
    p.box(58, 92, 16, 48, 92, 94, PLUSH[0])
    (xa, ya), (xb, yb) = p.at(75, 48), p.at(75, 49)
    s.box((min(xa, xb), ya - 15, 60, max(xa, xb), ya + 15, 92), PLUSH[0], True)
    s.beam("x", (ya, 76), *sorted((xb, xb + .6)), 10.6, DARK, 16)
    for e in (-3.4, 3.4):
        s.beam("x", (ya + e, 78), *sorted((xb + .6, xb + 1.0)), 1.3, own("cat_eye"), 8)
    # A ramp up from the ground, and things to hit
    p.s.pole((*p.at(134, d - 12), 6), (*p.at(110, 76), 42), 5, ROPE, True)
    for u, v, z, toy, k in ((14, 48, 148, "dea_yarn_blue", .34), (134, 44, 126, "dea_mouse_pink", .7), (74, 60, 100, "dea_yarn_yellow", .3)):
        s.pole((*p.at(u, v - 14), z + 1), (*p.at(u, v), z + 1), .6, DARK_WOOD)
        s.tube(*p.at(u, v), z - 26, z + 1, .25, CREAM, 4)
        p.prop(toy, u, v, z - 26 - 18 * k * ("yarn" in toy) - 9 * k * ("mouse" in toy), 40, k, False)
    string_lights(s, (*p.at(30, 26), 176), (*p.at(116, 26), 154), 6)
    s.tube(*p.at(30, 26), 152, 180, .9, PLUM, 6)
    s.tube(*p.at(116, 26), 130, 158, .9, PLUM, 6)


def catcarts(s, b):
    """The Cat Bus. Three shopping carts, three blankets, no driver."""
    p = Local(s, b)
    n, w = p.long, p.wide
    for k in range(3):
        a = 14 + k * (n - 44) / 2
        p.box(a, a + 30, 20, w - 24, 14, 16, GREY)
        for c in (20, w - 26):
            p.side([(a, 16), (a + 30, 16), (a + 34, 38), (a - 2, 38)], c, c + 1, ("t7_metal_chainlink_worn", 32), False)
            p.box(a - 2, a + 34, c - .4, c + 1.4, 37, 38.6, GREY)
        for q in (a + 2, a + 26):
            for c in (22, w - 30):
                p.wheel(q, c, 4, 3)
                for d in (-1.4, 3.6):  # the fork that holds the wheel
                    p.box(q - 1, q + 1, c + d, c + d + .8, 3, 14, GREY, False)
        p.box(a + 1, a + 29, 22, w - 27, 16, 21 + k % 2, PLUSH[k], True)
        for j in range(2):
            cat(s, *p.at(a + 15, 34 + 25 * j), 21.6, p.turn + s.rng.choice((0, 180)), s.rng.choice(("sit", "loaf", "sit", "stand")), .86)
        if k < 2:  # hitched together with a leash
            s.pole((*p.at(a + 32, w / 2 - 6), 18), (*p.at(14 + (k + 1) * (n - 44) / 2, w / 2 - 6), 18), .7, CORAL)
    x, y = p.at(8, w / 2 - 4)
    s.box((x - .8, y - 22, 30, x + .8, y + 22, 44), SUN)  # its front
    for e in (-1, 1):
        s.beam("x", (y + e * 13, 37), x + .8, x + 1.6, 4, CREAM, 12)
        s.prism([(y + e * 8, 44), (y + e * 21, 44), (y + e * 17, 54)], "x", x - .8, x + .8, SUN)
    s.box((x - .6, y - 1.4, 0, x + .6, y + 1.4, 30), DARK_WOOD, True)


def cattractor(s, b):
    """It stopped in 1994. The cats took a vote, and it's a climbing frame now."""
    tractor(s, b)
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    for dx, dy, z, turn, pose in ((0, 54, 57, 90, "sit"), (1, 6, 72, 60, "loaf"), (38, -42, 58, 0, "loaf"), (-38, -40, 58, 180, "sit"), (0, -50, 60, 280, "flop")):
        cat(s, x + dx, y + dy, z, turn, pose)
    s.prop("dea_yarn_green", x + 34, y + 60, 0, 60, .8, True)


def catnip(s, b):
    """The catnip patch. It used to be beans."""
    p = against(s, b, "W")
    n, d, rng = p.long, p.deep, s.rng
    for r in ((2, n - 2, 1, 4), (2, n - 2, d - 5, d - 2), (2, 5, 4, d - 5), (n - 5, n - 2, 4, d - 5)):
        p.box(*r, 0, 13, PLUM)
    p.box(5, n - 5, 4, d - 5, 0, 9, SOIL)
    for row in range(6):
        v = 10 + 13.4 * row
        for _, u in p.spots(12, 11, .3):
            p.prop(rng.choice(("foliage_plant_lion_ear_flower_medium", GRASSES[0], "foliage_plant_lion_ear_flower_medium", FLOWERS[0])), u, v + rng.uniform(-3, 3), 8, rng.uniform(0, 360), rng.uniform(.5, .82) * (1.15 - .06 * row), False)
    for u, v, turn, pose in ((22, d - 14, 60, "flop"), (58, d - 11, 200, "flop"), (94, d - 16, 10, "flop"), (80, 40, 30, "sit"), (36, 34, -20, "stand")):
        cat_in(p, u, v, 9, turn, pose)
    board(p, "sign_catnip", n / 2 - 24, n / 2 + 24, 7, 44)
    for u in (n / 2 - 18, n / 2 + 16):
        p.box(u, u + 2.4, 4, 6, 9, 44, DARK_WOOD)


def yarnpile(s, b):
    """Every ball of yarn that ever went missing in the park."""
    p = against(s, b, "W")
    n, d, rng = p.long, p.deep, s.rng
    colours = ("pink", "blue", "yellow", "green")
    spots = [(18, 18, 0, 1.6), (50, 16, 0, 1.4), (20, 50, 0, 1.35), (51, 48, 0, 1.6), (35, 33, 22, 1.5), (34, 34, 48, 1.05), (64, 64, 0, .7), (8, 66, 0, .6)]
    for k, (u, v, z, size) in enumerate(spots):
        p.prop("dea_yarn_" + colours[k % 4], u, v, z, rng.uniform(0, 360) if size > .8 else 180, size)
    for a, c in (((6, 12, 4), (58, 44, 92)), ((66, 10, 4), (14, 50, 96))):  # needles to match
        s.pole((*p.at(a[0], a[1]), a[2]), (*p.at(c[0], c[1]), c[2]), 1.1, OLD_PLANKS, True)
        s.tube(*p.at(c[0], c[1]), c[2] - 1, c[2] + 5, 2.9, CORAL, 8)
    cat_in(p, 36, 34, 69, 20, "loaf", .8)
    cat_in(p, 34, d - 9, 0, 160, "stand", .8)


def catstand(s, b):
    """The stands. The crowd is hard to please."""
    p = against(s, b, "W")
    n, rng = p.long, s.rng
    rows = ((p.deep - 14, 12), (p.deep - 30, 27), (p.deep - 46, 42))
    for k, (v, z) in enumerate(rows):
        p.box(3, n - 3, v, v + 13, z, z + 2.4, (CORAL, CREAM, TEAL)[k])
        for j in range(5):
            u = 10 + (n - 20) * j / 4
            p.box(u - 4, u + 4, v + 2, v + 11, 0, z, OLD_PLANKS if (j + k) % 2 else DARK_WOOD)
        for _, u in p.spots(27, 16, .22):
            if rng.random() < .86:
                cat_in(p, u, v + 6, z + 2.4, rng.uniform(-24, 24), rng.choice(("sit", "sit", "loaf", "sit", "flop", "loaf")), .82)
    board(p, "sign_gary", n / 2 - 46, n / 2 + 46, 9, 70)
    for u in (n / 2 - 40, n / 2 + 38):
        p.box(u, u + 2.4, 5.4, 7.6, 0, 90, DARK_WOOD)


def judges(s, b):
    """Three judges, two tens and Kevin."""
    p = against(s, b, "S")
    n, rng = p.long, s.rng
    p.box(4, n - 4, 34, 54, 29, 31.6, PLANKS)
    p.box(4, n - 4, 54, 55, 6, 31.6, PLUM)
    for u in (6, n - 9):
        p.box(u, u + 3, 36, 52, 0, 29, DARK_WOOD)
    board(p, "sign_judges", 16, n - 16, 55.2, 9, .3, None, None)
    for k, card in enumerate(("card_ten", "card_ten", "card_three")):
        u = 19 + 29 * k
        p.tube(u, 19, 0, 27, 8.6, OLD_PLANKS, 12)
        p.box(u - 8, u + 8, 11, 27, 27, 30, PLUSH[k])
        cat_in(p, u, 19, 30, rng.uniform(-8, 8), "sit", .98)
        p.tube(u - 9, 42, 31.6, 46, .6, DARK_WOOD, 5)
        board(p, card, u - 16, u - 2, 43, 42, .3, None, CREAM)
    p.prop("dea_dog_bowl", n - 14, 46, 31.6, 0, .7)


def podium(s, b):
    """First, second and third."""
    p = against(s, b, "S")
    n, d = p.long, p.deep
    for u0, u1, z, place in ((n / 2 - 16, n / 2 + 16, 30, "1"), (3, n / 2 - 16, 20, "2"), (n / 2 + 16, n - 3, 12, "3")):
        p.box(u0, u1, 4, d - 4, 0, z, (SUN, CREAM, CORAL)[int(place) - 1])
        (xa, y), (xb, _) = p.at(u0, d - 4), p.at(u1, d - 4)
        w = Wall((min(xa, xb), y - 1, max(xa, xb), y), "N")
        s.words(w, place, w.long / 2, z / 2 - min(9, z * .4), min(18, z * .8), .3)
    cat_in(p, n / 2, 18, 30, 0, "sit", 1.05)
    cat_in(p, n / 2 - 30, 18, 20, 14, "loaf", .95)
    p.prop("dea_gnome", n / 2 + 30, 18, 12, -10, 1.2)
    p.tube(n / 2 + 9, 30, 30, 32, 3, DARK_WOOD, 8)  # the cup
    p.tube(n / 2 + 9, 30, 32, 36, .8, BRASS, 6)
    p.tube(n / 2 + 9, 30, 36, 42, 3, BRASS, 10)


def bigmouse(s, b):
    """A wind-up mouse the size of a couch. It has never been wound, and that's for the best."""
    s.prop("dea_mouse_grey", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 0, 0, 5.4, True)


def bigyarn(s, b):
    """One ball of yarn, 80 inches across. Nobody knows what it was going to be."""
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop("dea_yarn_pink", x, y, -2, 200, 3.9, True)
    for a, c in (((-30, -26, 0), (24, 14, 116)), ((-22, 32, 0), (18, -22, 112))):
        s.pole((x + a[0], y + a[1], a[2]), (x + c[0], y + c[1], c[2]), 1.8, OLD_PLANKS, True)
        s.tube(x + c[0], y + c[1], c[2] - 2, c[2] + 6, 4.4, SUN, 10)
    cat(s, x - 4, y + 4, 75, 160, "loaf", 1)


# --- The five cat rooms -------------------------------------------------------------------

ROOMS = {  # rug, wall picture, and what hangs from the ceiling
    "The Nap Room": ("sin_wool_blanket_flat_01_blue", "art_fish", "cai_lantern_round_a_copper"), "The Snack Bar": ("sin_wool_blanket_flat_01_red", "art_menu", "cai_lantern_round_b_gold"),
    "Zoomies": ("sin_wool_blanket_flat_01_green", "art_hours", "cai_lantern_round_d_copper"), "Spa Day": ("sin_wool_blanket_flat_01_blue", "art_spa", "cai_lantern_round_c_copper"),
    "Time Out": ("debris_cardboard_flat_05", "art_lines", None),
}


def catroom(s, k, h):
    """One shed: board walls, a door hooked open, and a front that looks like a cat, with the doorway for its mouth."""
    paint, inn, high, rng = own(h.paint), ("t7_wood_plywood_dirty", 128), 104, s.rng
    x1, y1, x2, y2 = h[1:5]
    mid = (x1 + x2) / 2, (y1 + y2) / 2
    for b in L.shed_walls(h):
        face = b.name.split(", ")[1][0]
        looks_in = {"S": 3, "N": 1, "W": 2, "E": 4}[face]  # which of top, south, east, north, west, bottom is indoors
        s.box((*b[1:3], 0, *b[3:5], high), tuple(inn if n == looks_in else paint for n in range(6)), True)
    s.box((x1 + 8, y1 + 8, 0, x2 - 8, y2 - 8, .6), PLANKS)
    w = Wall((x1, y1, x2, y2), h.door)
    a0 = h.at - (x1 if h.door in "SN" else y1)
    a1 = a0 + 96
    s.box(w.box(a0, a1, 92, high, -8, 0), paint, True)
    for q in ((a0 - 5, a0, 0, 97), (a1, a1 + 5, 0, 97), (a0 - 5, a1 + 5, 92, 98)):
        s.box(w.box(*q, 0, 1.6), WHITE)
    s.box(w.box(a0, a1, 0, 1.2, -8, 6), CONCRETE)
    for lo, hi in ((max(2, a0 - 46), a0 - 6), (a1 + 6, min(w.long - 2, a1 + 46))):  # the doors are folded right back, so nobody has to open them
        if hi - lo > 14:
            s.claim(w, "shed door", lo, hi, 0, 92)
            s.box(w.box(lo, hi, 3, 90, .4, 2.6), OLD_PLANKS)
            for z in (14, 70):
                s.box(w.box(lo + 1, hi - 1, z, z + 6, 2.6, 3.6), WHITE)
    for side in "SENW":
        v = Wall((x1, y1, x2, y2), side)
        for a in (-1.2, v.long - 4):
            s.box(v.box(a, a + 5.2, 0, high, 0, 1.4), WHITE)
        for a in range(18, int(v.long) - 12, 20):  # strips over the joins
            if side != h.door or not a0 - 52 < a < a1 + 50:
                s.box(v.box(a, a + 2.2, 2, high - 1, 0, .8), paint)
        if side != h.door and v.long > 150 and s.free(v, v.long / 2 - 24, v.long / 2 + 24, 44, 84):  # a window, with somebody in it
            m = v.long / 2
            s.claim(v, "window", m - 24, m + 24, 40, 86)
            s.box(v.box(m - 18, m + 18, 50, 80, 0, .9), "dea_glass_dark")
            for q in ((m - 21, m - 18, 47, 83), (m + 18, m + 21, 47, 83), (m - 18, m + 18, 80, 83), (m - 1, m + 1, 50, 80)):
                s.box(v.box(*q, 0, 1.9), WHITE)
            s.box(v.box(m - 23, m + 23, 45, 50, 0, 11), PLUM)
            pose = rng.choice(("sit", "loaf"))  # along the wall with its tail in, so nobody runs into it
            s.prop("dea_cat_" + rng.choice(COATS[pose]), *v.spot(m + rng.choice((-7, 7)), 0, 5)[:2], 50, v.yaw + 90, .8)
    ridge = "y" if h.door in "SN" else "x"
    gable(s, x1, y1, x2, y2, high, 40, ridge, paint, (own("roof_plum"), SHINGLES)[k % 2], 9, 4)
    # The face: ears on the roof, eyes under it, and whiskers either side of the name
    m, out = w.long / 2, Wall((x1, y1, x2, y2), h.door)
    lie = "y" if h.door in "SN" else "x"
    low = x1 if h.door in "SN" else y1
    front = {"S": y1, "N": y2, "W": x1, "E": x2}[h.door]
    away = 1 if h.door in "NE" else -1
    flat = lambda shape, d0, d1, what: s.prism([(low + a, z) for a, z in shape], lie, *sorted((front + away * d0, front + away * d1)), what)
    for e in (-1, 1):
        flat([(m + e * 24, 133), (m + e * 66, 114), (m + e * 58, 166)], 6, 10, paint)
        flat([(m + e * 33, 133), (m + e * 59, 121), (m + e * 55, 155)], 10, 10.8, own("plastic_pink"))
        flat(on_ellipse(m + e * 20, 125.4, 8, 6.4, 14), 0, 1, own("cat_eye"))
        flat(on_ellipse(m + e * 20, 125.4, 2.2, 5.8, 10), 1, 1.6, DARK)
        half = letters_long(h.name.upper().replace("THE ", ""), 8.4) / 2
        for n in range(2):
            flat([(m + e * (half + 6), 107.4 + 4 * n), (m + e * (half + 22), 105.6 + 6 * n), (m + e * (half + 22), 106.6 + 6 * n), (m + e * (half + 6), 108.4 + 4 * n)], 0, .9, CREAM)
    flat([(m - 4, 122), (m + 4, 122), (m, 117.6)], 0, 1.2, own("plastic_pink"))
    s.words(out, h.name.upper().replace("THE ", ""), m, 106, 8.4, 1.2)
    mx, my, _ = w.spot((a0 + a1) / 2, 0, 20)
    s.prop("door_mat_coir_0" + str(1 + k % 3), mx, my, .5, w.yaw, 1.1)
    # Somebody asleep on the roof
    along = rng.uniform(-30, 30)
    cat(s, *((mid[0], mid[1] + along) if ridge == "y" else (mid[0] + along, mid[1])), high + 43, 90 * (ridge == "y"), rng.choice(("loaf", "flop", "loaf")), .95)
    # Inside
    rug, art, light = ROOMS[h.name]
    s.prop(rug, *mid, .4, 90 * k + 8, 1.05)
    if light:
        s.prop(light, *mid, high - 12, 0, 1.2)
        s.tube(*mid, high - 3, high + 39, .3, DARK, 5)  # all the way up to the ridge of the roof
    else:
        s.prop("light_led_bulb_on", *mid, high - 8, 0, 1)
        s.tube(*mid, high - 8.6, high + 39, .3, DARK, 5)
    lamp(s, *mid, high - 24, 170, "1 0.76 0.50", 11.8)
    back = {"S": "N", "N": "S", "E": "W", "W": "E"}[h.door]
    inner = {"N": (x1 + 8, y2 - 8, x2 - 8, y2), "S": (x1 + 8, y1, x2 - 8, y1 + 8), "E": (x2 - 8, y1 + 8, x2, y2 - 8), "W": (x1, y1 + 8, x1 + 8, y2 - 8)}[back]
    v = Wall(inner, h.door)
    s.picture(art, v, v.long / 2 - 16, v.long / 2 + 16, 48, 48 + 32 * s.shape_of(art) / 100, .5)
    for z in (8, 92):
        s.box(v.box(0, v.long, z, z + 3, 0, 1.6), DARK_WOOD)


def catbeds(s, b):
    """Bunks. Six beds, six cats, four of them in the wrong one."""
    p = Local(s, b, .6)
    n, w = p.long, p.wide
    for k in range(4):
        a = (n - 2) * k / 3
        p.box(a, a + 2, 1, w - 1, 0, 40, CREAM)
    for low in (3, 23):
        p.box(2, n - 2, 1, w - 1, low, low + 2, CREAM)
        for k in range(3):
            a = 2 + (n - 2) * k / 3
            p.box(a + 1, a + (n - 2) / 3 - 3, 3, w - 3, low + 2, low + 5, PLUSH[(k + (low > 9)) % 3])
            if (k, low) != (1, 23):
                cat(s, *p.at(a + 13, w / 2), .6 + low + 5, p.turn + s.rng.choice((90, 270)), s.rng.choice(("loaf", "flop", "loaf")), .8)


def snackbar(s, b):
    """A counter at just the right height, if you're a cat."""
    p = Local(s, b, .6)
    n, w = p.long, p.wide
    p.box(1, n - 1, 1, w - 4, 0, 21, SUN)
    p.box(0, n, 0, w - 1, 21, 23.4, PLANKS)
    for a in range(6, int(n) - 6, 13):
        p.box(a, a + 1.6, w - 4, w - 3, 2, 20, CREAM)
    for k, a in enumerate((9, 24, 39)):
        p.prop("dea_dog_bowl", a, w - 10, 23.4, 0, .86)
        x, y = p.at(a, w - 10)
        s.tube(x, y, 24.4, 25.8, 2.6, own("kibble"), 9)
    x, y = p.at(14, 13)  # the feeder: a hopper that never quite jams
    s.tube(x, y, 24, 34, 7, GREY, 12, True)
    s.tube(x, y, 34, 58, 10, own("plastic_film"), 14, True)
    s.tube(x, y, 34.4, 50, 9.6, own("kibble"), 14)
    s.tube(x, y, 58, 61, 11, CORAL, 14, True)
    cat(s, *p.at(38, 15), 24, p.turn + 60, "sit", .88)
    cat(s, *p.at(80, 11), 24, p.turn + 130, "loaf", .8)


def catwheel(s, b):
    """A wheel to run in. It's connected to nothing."""
    x, y, r = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 37
    at = lambda t, q: (y + q * cos(t), 42 + q * sin(t))
    for k in range(20):
        t0, t1 = 2 * pi * k / 20, 2 * pi * (k + 1) / 20
        s.prism([at(t0, r), at(t1, r), at(t1, r - 2.4), at(t0, r - 2.4)], "x", x - 12, x + 12, (PLUM, CORAL)[k % 2], True)
        s.prism([at(t0, r - 2.4), at(t1, r - 2.4), at(t1, r - 3.4), at(t0, r - 3.4)], "x", x - 11, x + 11, PLUSH[2])
    for e in (-1, 1):
        for foot in (-26, 26):
            s.pole((x + e * 15, y + foot, 0), (x + e * 15, y, 42), 1.8, DARK_WOOD, True)
        s.beam("x", (y, 42), *sorted((x + e * 12, x + e * 17)), 4, GREY, 10)
        for t in (.3, 1.35, 2.4):
            c = at(t, r - 2), at(t + pi, r - 2)
            s.pole((x + e * 12.6, *c[0]), (x + e * 12.6, *c[1]), .7, GREY)
    cat(s, x, y + 2, 42 - r + 3.6, 90, "stand", .92)


def toybin(s, b):
    """Every toy they own, and the box, which is the one they like."""
    p = Local(s, b, .6)
    n, w, rng = p.long, p.wide, s.rng
    for r in ((1, n - 1, 1, 4), (1, n - 1, w - 4, w - 1), (1, 4, 4, w - 4), (n - 4, n - 1, 4, w - 4)):
        p.box(*r, 0, 21, MINT)
    p.box(4, n - 4, 4, w - 4, 0, 9, OLD_PLANKS)
    for k in range(15):
        a, c = rng.uniform(12, n - 12), rng.uniform(11, w - 11)
        kind, size = rng.choice((("dea_yarn_pink", .52), ("dea_yarn_blue", .5), ("dea_yarn_yellow", .46), ("dea_yarn_green", .54), ("dea_mouse_grey", .9), ("dea_mouse_pink", .9), ("ball_rubber_gym_01_small_red", .26)))
        p.prop(kind, a, c, rng.uniform(7, 13) + (5 if "ball" in kind else 0), (rng.uniform(-30, 30), rng.uniform(0, 360), rng.uniform(-30, 30)), size)
    cat(s, *p.at(n * .3, w / 2), 19, p.turn + 60, "sit", .85)
    cat(s, *p.at(n * .74, w / 2), 18, p.turn + 200, "loaf", .85)


def washtub(s, b):
    """A tin bath. Nobody goes in twice."""
    p = Local(s, b, .6)
    n, w = p.long, p.wide
    x, y = p.at(n * .42, w / 2)
    a, c = (30, 16) if p.along else (16, 30)
    outer, inner = on_ellipse(x, y, a, c, 22), on_ellipse(x, y, a - 1.8, c - 1.8, 22)
    s.prism(outer, "z", .6, 3, STEEL, True)
    for k in range(22):
        q = (k + 1) % 22
        s.prism([outer[k], outer[q], inner[q], inner[k]], "z", 3, 21, STEEL, True)
    s.prism(inner, "z", 14, 15, own("paint_sea"))
    for k in range(26):  # suds
        t, d = s.rng.uniform(0, 2 * pi), s.rng.random() ** .5
        s.tube(x + (a - 5) * d * cos(t), y + (c - 5) * d * sin(t), 14, 16.5 + s.rng.uniform(0, 3.4), s.rng.uniform(1.6, 3.6), own("plastic_white"), 8)
    cat(s, x, y, 5, p.turn + 90, "sit", .98)
    for k in range(6):  # towels, for when it's over
        p.prop("sin_wool_blanket_folded_01_" + ("tan", "blue", "red")[k % 3], n - 13, w / 2, 2.6 * k, 90 + 4 * (k % 3), .62)
    cat(s, *p.at(n - 13, w / 2), .6 + 2.6 * 6, p.turn + 170, "loaf", .82)
    p.prop("bucket_plastic_small_blue_dirty", n * .74, 8, 0, 0, .7)


def timeout(s, b):
    """The naughty step. He knows what he did, and he'd do it again."""
    p = Local(s, b, .6)
    n, w = p.long, p.wide
    p.box(30, 56, 8, 32, 0, 15, PLUM)
    p.box(28, 58, 6, 34, 15, 17.4, PLUSH[2])
    face = {"N": 90, "S": 270, "E": 0, "W": 180}[next(side for side, r in (("N", b.y2), ("S", b.y1), ("E", b.x2), ("W", b.x1)) for h in L.SHEDS if h.name == "Time Out" and abs({"N": h.y2, "S": h.y1, "E": h.x2, "W": h.x1}[side] - r) <= 8)]
    s.prop("dea_cat_orange", *p.at(43, 20), 18, face, .98)
    p.box(n - 24, n - 2, 6, 34, 26, 28, PLANKS)  # the table it used to be on
    for c in (8, 30):
        p.box(n - 14, n - 11, c, c + 3, 0, 26, DARK_WOOD)
    p.prop("food_jar_jam_lrg_01", n - 20, 12, 28, 0, .9)
    p.prop("p6_bar_beer_glass", n - 24.5, 26, 27.4, (0, 0, 24), 1)
    for a, c, turn in ((n - 32, 30, 80), (n - 29, 12, 20), (20, 28, 140), (14, 14, 200)):
        p.prop(s.rng.choice(("p6_bar_beer_glass", "bottle_glass_whiskey_broken_02", "food_jar_pepper_01_closed")), a, c, 2, (88, turn, 0), .9)


# --- What grows along the fences, and in the middle of things -----------------------------

def scratchers(p):
    """A row of scratching posts. The good chair is next to them, in ribbons."""
    p.box(2, p.long - 2, 2, p.deep - 5, 0, 1.6, PLUSH[1])
    for k, u in p.spots(30, 16, .1):
        tall, v = p.rng.uniform(34, 74), p.deep * .42 + p.rng.uniform(-3, 3)
        if k % 4 == 2 and p.deep > 34:
            p.prop("recliner_leather", u, p.deep * .5, 1.6, p.rng.uniform(-20, 20), .7)
            continue
        p.box(u - 9, u + 9, v - 9, v + 9, 1.6, 4, PLUSH[k % 3])
        p.tube(u, v, 4, tall, 4.4, ROPE, 10)
        r = p.rng.uniform(8, 11)
        p.box(u - r, u + r, v - r, v + r, tall, tall + 3.4, PLUSH[(k + 1) % 3])
        if p.rng.random() < .8:
            cat_in(p, u, v, tall + 3.4, p.rng.uniform(-60, 60), p.rng.choice(("sit", "loaf", "stand", "loaf")), .84)


def wool(p):
    colours = ("pink", "blue", "yellow", "green")
    for k, u in p.spots(26, 15, .14):
        size = p.rng.uniform(.8, 1.3) * min(1, p.deep / 30)
        p.prop("dea_yarn_" + colours[(k + p.rng.randrange(2)) % 4], u, 11 * size + 2, 0, p.rng.uniform(150, 210), size)
        if k % 2:
            p.prop("dea_yarn_" + p.rng.choice(colours), u - 12, 9, 15 * size, p.rng.uniform(150, 210), size * .7)
        elif p.rng.random() < .6 and p.deep > 30:
            cat_in(p, u, p.deep - 11, 0, p.rng.uniform(120, 240), p.rng.choice(("flop", "stand", "sit")), .84)
    yards.edging(p)


def boxes(p):
    """A fort. They were delivered with something in them, once."""
    at = 6
    while at < p.long - 26:
        wide, deep, tall = p.rng.uniform(22, 34), min(p.deep - 10, p.rng.uniform(20, 28)), p.rng.uniform(16, 24)
        for z in range(p.rng.choice((1, 2, 2))):
            k = 1 - .16 * z
            u0, u1, low = at + wide * (1 - k) / 2, at + wide * (1 + k) / 2, tall * z
            for r in ((u0, u1, 4, 5), (u0, u1, 4 + deep * k - 1, 4 + deep * k), (u0, u0 + 1, 5, 3 + deep * k), (u1 - 1, u1, 5, 3 + deep * k)):
                p.box(*r, low, low + tall * k, own("cardboard"))
            p.box(u0 + 1, u1 - 1, 5, 3 + deep * k, low, low + 1, own("cardboard"))
            last, up = (u0 + u1) / 2, low + 1.2
            if z == 0:  # a door with a paw's worth of effort in it
                p.box(last - 6, last + 6, 4 + deep * k, 4 + deep * k + .3, 0, 11, DARK, False)
        p.box(u0 + 1.4, u1 - 1.4, 5.4, 2.6 + deep * k, up - .2, up + tall * k - 13, PLUSH[2], False)  # a cushion, so they can see out
        cat_in(p, last, 4 + deep * k / 2, up + tall * k - 13, p.rng.uniform(-40, 40), "sit", .8)
        if p.rng.random() < .5 and p.deep > 36:
            cat_in(p, at + wide / 2, p.deep - 9, 0, p.rng.uniform(-60, 60), p.rng.choice(("loaf", "sit", "flop")), .82)
        at += wide + p.rng.uniform(1, 9)


def bowls(p):
    """Dinner, laid out by somebody who knows all their names."""
    p.box(3, p.long - 3, 3, p.deep - 6, 0, 1.4, PLANKS)
    p.box(3, p.long - 3, 2, 4, 0, 26, MINT)
    for k, u in p.spots(21, 14, .05):
        v = min(p.deep - 13, 17)
        p.prop("dea_dog_bowl", u, v, 1.4, 0, 1)
        p.tube(u, v, 2.4, 4, 2.9, own("kibble"), 9)
        p.box(u - 6, u + 6, 4, 4.6, 14, 21, CREAM)
        for n in range(3):  # a name nobody could read from here
            p.box(u - 4.6 + 3.2 * n, u - 2.4 + 3.2 * n, 4.6, 4.9, 16, 19, DARK, False)
        if k % 3 != 1 and p.deep > 30:
            cat_in(p, u, p.deep - 9, 1.4, 180, p.rng.choice(("stand", "sit", "loaf")), .84)


def nip(p):
    """Catnip, planted wherever there was room."""
    yards.flowers(p)
    for _, u in p.spots(34, 18, .3):
        cat_in(p, u, p.deep * .55, 1, p.rng.uniform(0, 360), p.rng.choice(("flop", "flop", "sit")), .86)


def toybox(p):
    for _ in range(max(5, round(p.long * p.deep / 330))):
        kind, size = p.rng.choice((("dea_yarn_pink", .7), ("dea_yarn_blue", .64), ("dea_yarn_yellow", .74), ("dea_mouse_grey", 1.5), ("dea_mouse_pink", 1.3), ("ball_rubber_gym_01_small_red", .5), ("tire_rubber_worn", .8)))
        p.prop(kind, p.rng.uniform(13, p.long - 13), p.rng.uniform(12, p.deep - 13), 9 if "gym" in kind else 3.4 if "tire" in kind else 0, (90, 0, 0) if "tire" in kind else p.rng.uniform(150, 210), size)
    for _, u in p.spots(52, 24, .2):  # wands with feathers on, stuck in the ground
        s, (x, y) = p.s, p.at(u, 8)
        top = (*p.at(u + p.rng.uniform(-14, 14), 20), p.rng.uniform(60, 76))
        s.pole((x, y, 0), top, .7, PLUM, True)
        s.tube(*top[:2], top[2] - 17, top[2], .25, CREAM, 4)
        for n in range(3):
            s.pole((*top[:2], top[2] - 17), (top[0] + 4 * cos(2.1 * n), top[1] + 4 * sin(2.1 * n), top[2] - 25), .8, (CORAL, SUN, MINT)[n])
        cat_in(p, u + 9, p.deep - 12, 0, 150, p.rng.choice(("stand", "sit")), .86)


def tree(q):
    """A cat tree out in the open."""
    n = q.r - 5
    q.plank(-n, n, -n, n, 0, 4, PLUSH[1])
    tall = 118 if q.r > 34 else 96
    for a, c, top in ((0, 0, tall), (-n * .55, n * .5, tall * .5), (n * .55, -n * .5, tall * .66)):
        q.s.tube(*q.at(a, c), 4, top, 4.8, ROPE, 10, True)
    for k, (a, c, z, r) in enumerate(((0, 0, tall, 15), (-n * .5, n * .45, tall * .5, 13), (n * .5, -n * .45, tall * .66, 13), (n * .2, n * .2, tall * .3, 14))):
        q.plank(a - r, a + r, c - r, c + r, z, z + 3.4, PLUSH[k % 3])
        q.s.prop("dea_cat_" + q.rng.choice(COATS[("sit", "loaf", "stand", "flop")[k]]), *q.at(a, c), z + 3.4, q.rng.uniform(0, 360), .86)
    q.prop("dea_yarn_blue", n - 9, n - 9, 4, 200, .6)


def fort(q):
    """A bigger fort, with a lookout."""
    n = q.r - 6
    for z, k in ((0, 1), (24, .66), (44, .4)):
        m = n * k
        for a0, a1, c0, c1 in ((-m, m, -m, -m + 1.4), (-m, m, m - 1.4, m), (-m, -m + 1.4, -m, m), (m - 1.4, m, -m, m)):
            q.plank(a0, a1, c0, c1, z, z + (24 if z == 0 else 20), own("cardboard"))
        q.plank(-m, m, -m, m, z + (22 if z == 0 else 18), z + (23.4 if z == 0 else 19.4), own("cardboard"))
    for a, c, z, pose, turn in ((0, 0, 63.4, "sit", 40), (n * .8, n * .2, 23.4, "loaf", 0), (-n * .8, -n * .3, 23.4, "sit", 180), (n * .1, -n * .82, 23.4, "flop", 270)):
        q.s.prop("dea_cat_" + q.rng.choice(COATS[pose]), *q.at(a, c), z, q.turn + turn, .84)
    q.s.tube(*q.at(0, n * .3), 62, 96, .8, DARK_WOOD, 6)
    x, y = q.at(0, n * .3)
    q.s.prism([(x, 95), (x + 17, 90), (x, 85)], "y", y - .5, y + .5, CORAL)


KINDS = {
    "aframe": aframe, "litter": litter, "weave": weave, "catcan": catcan, "checkin": checkin, "cattower": cattower, "catcarts": catcarts, "cattractor": cattractor, "catnip": catnip, "yarnpile": yarnpile, "catstand": catstand,
    "judges": judges, "podium": podium, "bigmouse": bigmouse, "bigyarn": bigyarn, "catbeds": catbeds, "snackbar": snackbar, "catwheel": catwheel, "toybin": toybin, "washtub": washtub, "timeout": timeout,
    **{k: lambda s, b: None for k in ("hoop", "jump", "tunnel", "arch")},  # park() draws these, because each one is held up by two blocks
}
yards.THEMES.update({"scratchers": scratchers, "wool": wool, "boxes": boxes, "bowls": bowls, "nip": nip, "toybox": toybox})
yards.ISLES.update({"cat tree": tree, "cat fort": fort})
yards.CLEAN = (*yards.CLEAN, "scratchers", "bowls", "nip")


# --- All of it ----------------------------------------------------------------------------

PATHS = [((-1408, 150), (-1408, -20)), ((-1440, -250), (-1470, -420)), ((-1420, -800), (-1560, -780)), ((-1816, -560), (-1816, -480)), ((-1816, -690), (-1816, -930)), ((-1840, -1060), (-1730, -1180)), ((-1720, -1350), (-1800, -1420)),
         ((-1944, -1420), (-1944, -1500)), ((-1944, -1580), (-1944, -1710)), ((-2050, -1396), (-2110, -1396)), ((-2128, -1290), (-2140, -1080)), ((-2252, -960), (-2256, -790)), ((-2256, -600), (-2110, -540))]


def extras(s):
    # The name again, where you see it from the south gate. It goes up first, so the window behind it doesn't
    w = Wall(next(h for h in L.SHEDS if h.name == "Zoomies")[1:5], "S")
    s.picture("sign_catnap", w, w.long / 2 - 66, w.long / 2 + 66, 30, 30 + 132 * s.shape_of("sign_catnap") / 100, 1.6, PLUM)
    for k, h in enumerate(L.SHEDS):
        catroom(s, k, h)
    for k, h in enumerate(L.HOOPS):
        hoop(s, k + 1, h)
    for k, j in enumerate(L.JUMPS):
        jump(s, k, j)
    tunnel(s)
    arch(s)
    for (xa, ya), (xb, yb) in PATHS:  # stepping stones round the course
        long = hypot(xb - xa, yb - ya)
        for k in range(max(1, round(long / 34))):
            t = (k + .5) / max(1, round(long / 34))
            side = 7 if k % 2 else -7
            slab(s, xa + (xb - xa) * t - (yb - ya) / long * side, ya + (yb - ya) * t + (xb - xa) / long * side, s.rng.uniform(-.3, .3))
    # And over the roof by the check-in desk
    quiet = next(h for h in L.SHEDS if h.name == "Time Out")
    x, y = quiet.x2 - 12, (quiet.y1 + quiet.y2) / 2
    standing(s, "sign_catnap", x, y, "E", 132, 124, False)
    for e in (-44, 44):
        s.box((x - 5, y + e - 2, 104, x - 1, y + e + 2, 176), DARK_WOOD)
        s.pole((x - 4, y + e, 168), (x - 46, y + e, 134), 1.4, DARK_WOOD)
    # Start and finish, over the lane between the two sheds at the north end
    y = -552
    standing(s, "sign_start", -1816, y, "N", 108, 104, False, "sign_finish")
    guest = next(b for b in L.PROPS if b.name == "Guest shed, east wall")
    for x, yy, way in ((guest.x2 - 1, guest.y2 - 4, -1), (quiet.x1 + 1, y, 1)):  # tied to the corner of one and the wall of the other
        s.pole((x, yy, 94), (-1816 + 54 * way, y, 106), .7, ROPE)
        s.pole((x, yy, 100), (-1816 + 54 * way, y, 126), .7, ROPE)
        s.tie((x, yy, 94), (x, yy, 100))
    # A signpost, and the rules
    x, y = -1690, -1052
    s.tube(x, y, 0, 100, 2.4, DARK_WOOD, 8)
    for k, (text, paint) in enumerate((("NAPS", SUN), ("SNACKS", CORAL), ("HOOPS", MINT), ("WAY OUT", CREAM))):
        z, side = 88 - 13 * k, 1 if k % 2 else -1
        w = Wall((min(x, x + side * 40), y - 3.4, max(x, x + side * 40), y - 2.2), "S")
        s.box((w.rect[0], y - 3.4, z - 1.4, w.rect[2], y - 2.2, z + 9), paint)
        s.words(w, text, 20, z + .6, 6.4, .3)
    tin = next(b for b in L.PROPS if b.kind == "catcan")
    tx, ty = (tin.x1 + tin.x2) / 2 + 14, (tin.y1 + tin.y2) / 2  # the middle of the can, which is 60 wide each way
    for p, q in (((-1904, -700, 108), (-1728, -700, 100)), ((-2032, -1470, 102), (-1856, -1470, 102)), ((-1808, -1150, 128), (-1632, -1150, 104)), ((-2224, -1150, 104), (-2032, -1150, 128))):
        fish_line(s, p, q)
        for x, y, z in (p, q):
            if z == 128:  # the can is round, so the last bit of string goes on to its side
                far = hypot(x - tx, y - ty)
                wire(s, (x, y, z), (tx + (x - tx) * 60 / far, ty + (y - ty) * 60 / far, 134), 0, .3, CREAM)
    for a, b in (((-1700, -520, 96), (-1540, -319, 100)), ((-2190, -616, 104), (-2420, -319, 96))):  # from the sheds to the trailers behind them
        string_lights(s, a, b, 14)
    for x, y in ((-2010, -872), (-2166, -1108), (-1700, -1100), (-1900, -1430), (-1560, -906)):
        s.tube(x, y, 0, 6, 3.4, DARK_WOOD, 8)
        s.prop("cai_lantern_round_e_copper", x, y, 6, s.rng.uniform(0, 360), 1.4)
    for x, y, r in ((-1816, -640, 60), (-1720, -1304, 60), (-2128, -1320, 60), (-1944, -1536, 60), (-1704, -936, 110), (-2000, -992, 90)):  # worn grass under the busiest bits
        patch(s, DIRT_OVER, x, y, r, .22)

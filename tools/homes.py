"""What is inside the trailers you can walk into: the Ice Box, Suds and Snacks, High Rent, and the three that opened up.

Furniture sits in invisible blocks from tools/layout.py. Everything else here hangs on a wall, lies flat, or is overhead.
"""
from math import cos, hypot, pi, radians, sin

import layout as L
import library
import mapfile as M
import sound
from looks import (BLACK, CONCRETE, DARK, DARK_WOOD, GREY, HUBCAPS, OLD_PLANKS, PLANKS, PLYWOOD, RUST, RUSTY, SIZE, WHITE, Local, Wall, on_ellipse, own, turned)
from places import BRASS, STEEL, bunting, lamp, string_lights, wire
from yards import BAGS


def room_of(name):
    """The inside of a trailer, and how high its floor is."""
    b = next(t for t in L.TRAILERS if t.name == name)
    r = next(r for r in L.ROOMS if b.x1 <= r[0] and r[2] <= b.x2 and b.y1 <= r[1] and r[3] <= b.y2)
    return r, L.FLOOR + L.LIFT.get(name, 0)


class Room:
    """Hangs things on the inside of a room. side is the wall they hang on, and a runs along it from its low end."""
    def __init__(self, s, name):
        self.s, (self.r, self.z) = s, room_of(name)
        self.x1, self.y1, self.x2, self.y2 = self.r

    def wall(self, side):
        return Wall(self.r, side)

    def spot(self, side, a, up, d=0.0):
        """A spot on a wall, d inches into the room."""
        return self.wall(side).spot(a, self.z + up, -d)

    def hang(self, side, a, wide, low, high, deep, paint, frame=None, solid=False):
        w = self.wall(side)
        if frame:
            self.s.box(w.box(a - 1.8, a + wide + 1.8, self.z + low - 1.8, self.z + high + 1.8, -deep, 0), frame)
        self.s.box(w.box(a, a + wide, self.z + low, self.z + high, -deep - .4, 0), paint, solid)

    def art(self, name, side, a, wide, low, frame=DARK_WOOD):
        """One of our signs on the inside of a wall."""
        x1, y1, x2, y2 = self.r
        rect, face = {"N": ((x1, y2, x2, y2 + 1), "S"), "S": ((x1, y1 - 1, x2, y1), "N"), "W": ((x1 - 1, y1, x1, y2), "E"), "E": ((x2, y1, x2 + 1, y2), "W")}[side]
        self.s.picture(name, Wall(rect, face), a, a + wide, self.z + low, self.z + low + wide * self.s.shape_of(name) / 100, .8, frame)

    def words(self, text, side, a, up, tall, dark=True):
        x1, y1, x2, y2 = self.r
        rect, face = {"N": ((x1, y2, x2, y2 + 1), "S"), "S": ((x1, y1 - 1, x2, y1), "N"), "W": ((x1 - 1, y1, x1, y2), "E"), "E": ((x2, y1, x2 + 1, y2), "W")}[side]
        self.s.words(Wall(rect, face), text, a, self.z + up, tall, .8, dark)

    def skirting(self, paint=WHITE):
        for side in "SENW":
            w = self.wall(side)
            for a, b in free_runs(self, side):
                self.s.box(w.box(a, b, self.z, self.z + 4, -.8, 0), paint)


def free_runs(room, side):
    """The stretches of a wall with no doorway in them."""
    flat = {"S": room.y1, "N": room.y2, "W": room.x1, "E": room.x2}[side]
    start, end = (room.x1, room.x2) if side in "SN" else (room.y1, room.y2)
    gaps = []
    for _, x1, y1, x2, y2 in L.DOORWAYS:
        lo, hi, a, b = (y1, y2, x1, x2) if side in "SN" else (x1, x2, y1, y2)
        if lo - 9 <= flat <= hi + 9 and a < end and b > start:
            gaps.append((a, b))
    out, at = [], start
    for a, b in sorted(gaps):
        out.append((at - start, a - start))
        at = b
    return [(a, b) for a, b in out + [(at - start, end - start)] if b - a > 2]


# --- The Ice Box --------------------------------------------------------------------------

def round_rim(r, q, inset, n=8):
    """The outline of a rink: a rectangle with corners of radius q, pulled in by inset. Always the same number of points."""
    x1, y1, x2, y2 = r
    out = []
    for cx, cy, start in ((x2 - q, y1 + q, -90), (x2 - q, y2 - q, 0), (x1 + q, y2 - q, 90), (x1 + q, y1 + q, 180)):
        out += [(cx + (q - inset) * cos(radians(start + 90 * k / n)), cy + (q - inset) * sin(radians(start + 90 * k / n))) for k in range(n + 1)]
    return out


def ice_box(s):
    """Somebody flooded a trailer in January and never let it thaw. There are fish in the ice, and nobody asks how."""
    r = Room(s, "The Ice Box")
    x1, y1, x2, y2, z, rng = r.x1, r.y1, r.x2, r.y2, r.z, s.rng
    # The ice, with its lines and everything that froze into it, is one long painted sheet. It lies just over the slippery clip
    n = 12
    s.whole("dea_ice_rink", [[(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * j / 4, z + 1.15, 255, i / n, 1 - j / 4) for j in range(5)] for i in range(n + 1)])
    gates = [(m[0], m[2], (m[1] + m[3]) / 2 > (y1 + y2) / 2) for m in L.MATS]  # from, to, and whether it is on the north side

    def rim(inside, outside, low, high, paint, solid=False):
        """One layer of the boards, all the way round, with gaps where the doors are."""
        a, b = round_rim(L.RINK, L.ROUND, outside), round_rim(L.RINK, L.ROUND, inside)
        for k in range(len(a)):
            q = (k + 1) % len(a)
            pieces = [(0, 1)]
            if abs(a[k][1] - a[q][1]) < .01 and abs(a[k][0] - a[q][0]) > 100:  # a long side: cut the gates out of it
                north, lo, hi = a[k][1] > (y1 + y2) / 2, min(a[k][0], a[q][0]), max(a[k][0], a[q][0])
                at, pieces = lo, []
                for g0, g1, side in sorted(gates):
                    if side == north:
                        pieces.append((at, g0))
                        at = g1
                pieces = [((p - a[k][0]) / (a[q][0] - a[k][0]), (e - a[k][0]) / (a[q][0] - a[k][0])) for p, e in [*pieces, (at, hi)] if e - p > 2]
            on = lambda u, v, f: (u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f)
            for f0, f1 in pieces:
                f0, f1 = min(f0, f1), max(f0, f1)
                s.prism([on(a[k], a[q], f0), on(a[k], a[q], f1), on(b[k], b[q], f1), on(b[k], b[q], f0)], "z", z + low, z + high, paint, solid)
    rim(3.4, 0, 0, 7, own("boards_yellow"))   # kick plate, boards, cap rail, and the rail over the glass
    rim(3, 0, 7, 34, WHITE)
    rim(4.2, 0, 34, 37, own("paint_blue"))
    rim(2.6, 1, 73, 75, STEEL)
    line = round_rim(L.RINK, L.ROUND, 1.8)
    posts = []
    for k in range(len(line)):
        (ax, ay), (bx, by) = line[k], line[(k + 1) % len(line)]
        m = max(1, round(hypot(bx - ax, by - ay) / 52))
        posts += [(ax + (bx - ax) * j / m, ay + (by - ay) * j / m) for j in range(m)] if m > 1 else [(ax, ay)] if k % 3 == 0 else []
    for x, y in posts:
        if not any(g0 - 3 < x < g1 + 3 and (y > (y1 + y2) / 2) == north for g0, g1, north in gates):
            s.tube(x, y, z + 37, z + 74, .8, STEEL, 6)
    # The corners behind the boards are boxed in and used as shelves
    keep = iter((("food_sack_short_burlap", 0), ("water_cooler_box", 1), ("tire_rubber_worn", 2), ("bucket_plastic_small_blue_dirty", 3)))
    for cx, cy, sx, sy in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x2, y2, -1, -1), (x1, y2, 1, -1)):
        q = L.ROUND
        arc = [(cx + sx * (q - q * cos(radians(90 * k / 6))), cy + sy * (q - q * sin(radians(90 * k / 6)))) for k in range(7)]
        for u, v in zip(arc, arc[1:]):  # in wedges, because a block can't have a dent in it
            s.prism([(cx, cy), u, v], "z", z, z + 33.6, own("boards_teal"), True)
            s.prism([(cx, cy), u, v], "z", z + 33.6, z + 35, PLANKS, True)
        kind, _ = next(keep)
        s.prop(kind, cx + sx * 9, cy + sy * 9, z + (36.6 if "tire" in kind else 35), (90, 20, 0) if "tire" in kind else 30, .5)
    for m in L.MATS:  # the only dry places in here
        for k in range(3):
            a0, a1 = m[0] + 32 * k, m[0] + 32 * (k + 1)
            s.box((a0 + .5, m[1] + 1, z + .4, a1 - .5, m[3] - 1, z + 1.7), own("rubber"))
            for v in range(4):
                s.box((a0 + 2, m[1] + 4 + 7 * v, z + 1.7, a1 - 2, m[1] + 5.4 + 7 * v, z + 2.1), DARK)
    r.words("SLIPPERY", "S", 104, 88, 9)
    r.words("OBVIOUSLY", "S", 104, 76.5, 9)
    for k, (side, name) in enumerate((("N", "ad_glove"), ("N", "ad_beans"), ("N", "ad_tow"), ("N", "ad_glove"), ("S", "ad_tow"), ("S", "ad_beans"), ("S", "ad_glove"), ("S", "ad_beans"))):
        wide = 62
        a = {"N": 160, "S": 56}[side] + 134 * (k % 4 + .5) - wide / 2  # evenly spread between the door and the corner
        rect, face = {"N": ((x1, y2 - 3, x2, y2), "S"), "S": ((x1, y1, x2, y1 + 3), "N")}[side]
        s.picture(name, Wall(rect, face), a, a + wide, z + 8.6, z + 8.6 + wide * s.shape_of(name) / 100, .3, None)
    # Frost creeping up the walls, and icicles along the top
    for side in "SENW":
        w = r.wall(side)
        for _ in range(round(w.long / 9)):
            a = rng.uniform(3, w.long - 3)
            x, y, _ = w.spot(a, 0, -rng.uniform(2, 5))
            long, icicle = rng.uniform(4, 15), on_ellipse(x, y, rng.uniform(.7, 1.5), rng.uniform(.7, 1.5), 5)
            if not (side == "N" and 286 < a < 364):  # not in front of the sign
                s.prism(icicle, "z", z + 112 - long, z + 112, own("ice"))
    # The scoreboard, a rack of sticks up on the wall, and two lamps in cages
    s.box((x1, (y1 + y2) / 2 - 36, z + 78, x1 + 4, (y1 + y2) / 2 + 36, z + 108), BLACK)
    r.words("HOME 2", "W", 88, 96, 8, False)
    r.words("AWAY 31", "W", 88, 82, 8, False)
    for k in range(7):
        a = 500 + 9 * k
        p, q = r.spot("N", a, 40, 5), r.spot("N", a + rng.uniform(-3, 5), 92, 1.6)
        s.pole(p, q, .8, own(("boards_yellow", "paint_red", "boards_teal", "paint_cream")[k % 4]))
        s.pole(r.spot("N", a, 40, 5), r.spot("N", a - 8, 38, 6.4), .9, DARK)
    r.hang("N", 494, 66, 77, 80, 3, OLD_PLANKS)
    r.art("sign_ice", "N", 290, 70, 80)
    for k in range(5):
        s.prop("ball_rubber_gym_01_small_red" if k == 0 else "dea_can_flat", x1 + 120 + 96 * k, y1 + rng.uniform(34, y2 - y1 - 34), z + (4 if k == 0 else 1.4), 0, .28 if k == 0 else 1)
    for x in (x1 + 190, x1 + 420, x1 + 630):
        s.box((x - 24, (y1 + y2) / 2 - 5, z + 107, x + 24, (y1 + y2) / 2 + 5, z + 112), GREY)
        s.box((x - 22, (y1 + y2) / 2 - 3.4, z + 106, x + 22, (y1 + y2) / 2 + 3.4, z + 107), "t7_plastic_base_clean")
        lamp(s, x, (y1 + y2) / 2, z + 92, 250, "0.74 0.9 1", 12.5)
    # A big old air conditioner on the roof, on a frame that makes up for the slope, and the hum it makes outside and in
    ax, ay = x1 + 440, (y1 + y2) / 2 + 40  # near the lane, so you see it from down there
    s.box((ax - 42, ay - 27, 174, ax + 42, ay + 27, 196), RUSTY)
    s.prop("ac_unit_large", ax, ay + 4.7, 196, 0, 1.15)
    s.box((ax + 40, ay - 6, 174, ax + 58, ay + 6, 208), GREY)  # the duct that goes in through the roof
    s.tube(ax - 52, ay + 14, 170, 210, 1.4, GREY, 6)
    s.beam("x", (ay + 14, 209), ax - 53, ax - 38, 1.4, GREY, 6)
    sound.looper(s, "dea_icebox_hum", ax, ay, 220)
    ay = (y1 + y2) / 2
    s.box((ax - 26, ay - 14, z + 109, ax + 26, ay + 14, z + 112), GREY)  # where the cold comes in
    for k in range(6):
        s.box((ax - 24, ay - 12 + 4.4 * k, z + 107.6, ax + 24, ay - 10.6 + 4.4 * k, z + 109), DARK)
    sound.looper(s, "dea_icebox_hum", ax, ay, z + 100)
    bunting(s, (x1 + 1, y1 + 20, z + 106), (x2 - 1, y2 - 20, z + 106), [own(c) for c in ("paint_blue", "paint_cream", "paint_red")], 11, 37)


# --- Suds and Snacks ----------------------------------------------------------------------

def washers(s, b):
    """Ten washing machines, three of which work, and one that is still full from March."""
    p, rng, z = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4)), s.rng, 0
    n = int(p.long // 32)
    for k in range(n):
        a = 16 + 32 * k
        p.prop(("washing_machine_dirty", "washing_machine", "washing_machine_dirty")[k % 3], a, p.wide / 2, 0, 0, .97)  # their backs to the wall
        if k in (2, 7):  # out of order
            p.box(a - 6, a + 6, -.7, 0, 25, 33, own("paint_cream"), False)
            p.box(a - 4, a + 4, -1, -.7, 28, 30, own("paint_red"), False)
        elif k in (0, 5):
            p.prop(rng.choice(("sin_wool_blanket_folded_01_tan", "sin_wool_blanket_folded_01_blue")), a, p.wide / 2 - 4, 38.6, rng.uniform(0, 360), .6)  # wide enough to lie over the hole in the top
        elif k == 4:  # this one has been running since Tuesday
            for _ in range(16):
                x, y = p.at(a + rng.uniform(-13, 13), rng.uniform(-6, p.wide / 2))
                foot = p.base + (38.4 if rng.random() < .5 and y > p.b.y1 + 1 else 0)
                s.prism(on_ellipse(x, y, rng.uniform(3, 6), rng.uniform(3, 6), 8), "z", foot, foot + rng.uniform(2, 6), "t7_plastic_base_clean")
    p.prop("debris_clothing_piles_01", 16 + 32 * 8, p.wide / 2 - 3, 38.4, 20, .6)


def dryers(s, b):
    p = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4))
    for k in range(int(p.long // 32)):
        p.prop("washer_metal_combo_green" if k % 3 == 1 else "washer_metal_combo", 16 + 32 * k, p.wide / 2, 0, 180, .97)
    p.box(4, p.long - 4, 0, 2, 58, 61, OLD_PLANKS)


def suds(s):
    """Wash, dry, eat something out of a machine, regret it."""
    r = Room(s, "Suds and Snacks")
    rng = s.rng
    r.skirting(own("paint_cream"))
    r.art("sign_suds", "S", 480, 96, 67)
    r.art("sign_lint", "N", 420, 40, 44)
    r.words("NO DYE", "N", 260, 84, 9)
    r.words("NO MUD", "N", 130, 84, 9)
    for a in (28, 120, 212):  # pipes behind the machines
        x, y, _ = r.spot("N", a, 0, 2)
        s.tube(x, y, r.z + 40, r.z + 112, 1.4, GREY, 6)
    x, y, _ = r.spot("N", 176, 0, 4)
    s.beam("x", (y, r.z + 100), r.x1 + 20, r.x1 + 360, 2, GREY, 8)
    s.beam("x", (y - 9, r.z + 97.3), r.x1 + 30, r.x1 + 266, .35, WHITE, 6)  # a line on three hooks
    for a in (32, 148, 264):
        s.pole((r.x1 + a, y, r.z + 100), (r.x1 + a, y - 9, r.z + 97.3), .5, GREY)
    for k in range(6):  # what's left on the line
        s.prop("clothes_hanging_02_clothesline_" + ("tshirt", "tank", "sweater", "sheet", "tshirt", "tank")[k], r.x1 + 60 + 26 * k + (36 if k > 3 else 0), y - 9, r.z + 97, 0, .74)
    for k in range(9):
        s.prop(("debris_trash_paper_06", "debris_trash_food_box_01", "debris_trash_wrapper_01", "dea_can_flat")[k % 4], rng.uniform(r.x1 + 20, r.x2 - 60), rng.choice((r.y1 + 40, r.y2 - 42)) + rng.uniform(-6, 6), r.z + .2, rng.uniform(0, 360))


def vending(s, b):
    """Snack, pop and gum machines. The buttons light up, which doesn't mean anything."""
    p = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4))
    wall = near_wall(b)
    turn = {"N": 0, "S": 180, "E": 270, "W": 90}[wall] if wall else 0
    kind = "vending_machine_soda_emis" if b.name.startswith("Pop") else "machine_vending_food"
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop(kind, x, y, p.base, turn, .96, True)
    out = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0), None: (0, -1)}[wall]
    lamp(s, x + 34 * out[0], y + 34 * out[1], p.base + 52, 110, "0.8 0.95 1" if b.name.startswith("Pop") else "1 0.9 0.7", 10.8)


def near_wall(b):
    """Which wall of its room a thing stands against."""
    r = next((r for r in L.ROOMS if r[0] <= b.x1 and b.x2 <= r[2] and r[1] <= b.y1 and b.y2 <= r[3]), None)
    if r:
        return min((("W", b.x1 - r[0]), ("E", r[2] - b.x2), ("S", b.y1 - r[1]), ("N", r[3] - b.y2)), key=lambda q: q[1])[0]


# The glass of the old set, before it gets its size on the map: from one side to the other, and from the bottom up
GLASS_X = (-10.12, -8.45, -6.77, -5.09, -3.41, -1.74, -.06, 1.62, 3.3, 4.98)
GLASS_Z = (4.49, 5.76, 7.03, 8.3, 9.57, 10.84, 12.11, 13.38, 14.65, 15.91)


def on_air(s, x, y, z, turn):
    """A picture on the glass of an old set that stands here. It shows the video that usermap/scripts/zm/dea_tv.gsc plays, and that
    finds the set by the spot this leaves in front of it."""
    bulge = lambda a, c: 7.68 + .8 * max(0, 1 - ((a + 2.57) / 7.55) ** 2) * max(0, 1 - ((c - 10.2) / 5.71) ** 2) + .3  # the glass, and a little in front of it
    at = lambda p: tuple(round(v * SIZE["dea_old_tv"] + o, 3) for v, o in zip(turned(turn, p), (x, y, z)))
    wide, tall = GLASS_X[-1] - GLASS_X[0], GLASS_Z[-1] - GLASS_Z[0]
    s.whole("dea_tv_screen", [[(*at((bulge(a, c), a, c)), 255, (a - GLASS_X[0]) / wide, 1 - (c - GLASS_Z[0]) / tall) for c in GLASS_Z] for a in GLASS_X])
    s.things.append(M.entity(s.name("tv set"), {"classname": "script_struct", "origin": "{:g} {:g} {:g}".format(*at((16, -2.57, 10.2))), "targetname": "tv_set"}))


def television(s, b):
    """An old set on a sideboard, with an aerial somebody made. The set is one of the free models."""
    p, base = Local(s, b), L.floor_at(b.x1 + 4, b.y1 + 4)
    wall = near_wall(b)
    x1, y1, x2, y2 = b[1:5]
    face = {"S": "N", "N": "S", "E": "W", "W": "E"}[wall]
    s.box((x1 + 2, y1 + 1, base, x2 - 2, y2 - 2, base + 18), DARK_WOOD, True)
    s.rng.random()  # the old set chose its picture with this. It keeps the rest of the park where it was
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    s.prop("dea_old_tv", mx, my, base + 18, {"E": 0, "N": 90, "W": 180, "S": 270}[face], 1, True)
    if b.name == "Television, Julian's addition":
        on_air(s, mx, my, base + 18, {"E": 0, "N": 90, "W": 180, "S": 270}[face])
    for side in (-1, 1):
        s.pole((mx + side * 2, my, base + 39), (mx + side * 17, my, base + 58), .35, STEEL)
    for k, kind in enumerate(("newspaper_vintage_folded_stack", "nt_2020_books_row03")):
        s.prop(kind, x1 + (17 if k == 0 else x2 - x1 - 13), my, base + (20.4 if k == 0 else 18), 80, .8)
    s.prop("dea_can_red", x1 + 6, my, base + 18, 0)


# --- High Rent and the three that opened up -----------------------------------------------

def high_rent(s):
    """Bare boards, a hammock, a telescope, and a view that costs extra."""
    r = Room(s, "High Rent")
    rng = s.rng
    r.art("sign_out", "N", 164, 40, 50)
    r.art("sign_rent", "S", 208, 48, 46)
    r.hang("S", 24, 72, 40, 42.6, 9, OLD_PLANKS)
    for k, kind in enumerate(("food_jar_jam_lrg_01", "dea_bean_tin", "nt_2020_books_row03", "light_lamp_vintage_02")):
        x, y, z = r.spot("S", 32 + 18 * k, 42.6, 5)
        s.prop(kind, x, y, z, 90, .85)
    for side, a in (("N", 30), ("S", 280)):  # daylight between the boards
        for k in range(3):
            r.hang(side, a + 9 * k, 1.2, 20, 96, .3, "t7_plastic_base_clean")
    for k in range(8):
        s.prop(rng.choice(("dea_can_red", "debris_trash_paper_06", "debris_trash_food_box_02", "dea_can_flat")), rng.uniform(r.x1 + 12, r.x2 - 12), rng.choice((r.y1 + 12, r.y2 - 12)), r.z + .2, rng.uniform(0, 360))
    string_lights(s, (r.x1, r.y1 + 20, r.z + 104), (r.x2, r.y2 - 20, r.z + 104), 10)


def addition(s):
    """Julian's addition. He'll finish the walls when he has a weekend. He has had a lot of weekends."""
    r = Room(s, "Julian's addition")
    w, high = r.wall("W"), L.CEILING - L.FLOOR
    n = 15
    step = (w.long - 2) / n
    for k in range(n + 1):
        a = 1 + step * k
        behind = 152 < a < 208  # the bookcase stands here
        if not behind:
            s.box(w.box(a - 1, a + 1, r.z, r.z + high, -3.2, 0), PLANKS)
        if k == n or behind or 152 < a + step < 208:
            continue
        if k in (2, 11):  # one sheet of plywood up, and a few more leaning on it since spring
            s.box(w.box(a + 1, a + step - 1, r.z, r.z + (high if k == 2 else 62), -3.9, 0), PLYWOOD)
        elif k != 13:
            low = r.z + (26 if k == 4 else 1)
            s.box(w.box(a + 1.2, a + step - 1.2, low, r.z + high - 1, -2.3 - .3 * (k % 3), 0), own("insulation"))
            for up in range(22, int(high), 30):  # string that keeps it from falling out
                s.box(w.box(a + 1, a + step - 1, r.z + up, r.z + up + .5, -3, -2.6), WHITE)
    s.box(w.box(1, w.long - 1, r.z + high - 4, r.z + high, -3.3, 0), PLANKS)
    s.prop("light_lamp_vintage_02", r.x1 + 13, r.y1 + 190, r.z + 48.4, (5, 40, 6), 1.1)  # on the bookcase, not quite straight
    wire(s, (r.x1 + 5, r.y1 + 150, r.z + .7), (r.x1 + 60, r.y1 + 40, r.z + .7), 0, .4, own("paint_orange"))
    wire(s, (r.x1 + 60, r.y1 + 40, r.z + .7), (r.x1 + 70, r.y1 + 12, r.z + .7), 0, .4, own("paint_orange"))


def tyrones(s):
    """Tidy, for a room zombies run through."""
    r = Room(s, "Tyrone's")
    r.skirting()
    for k, (side, a, wide, low, paint) in enumerate((("S", 300, 26, 52, "paint_teal"), ("S", 334, 18, 56, "paint_orange"), ("N", 380, 34, 50, "paint_maroon"), ("N", 620, 22, 54, "paint_sea"))):
        r.hang(side, a, wide, low, low + wide * .8, 1, own(paint), DARK_WOOD)
    r.art("sign_band", "S", 420, 26, 46)
    s.box((r.x1 + 180, r.y1 + 52, r.z, r.x1 + 316, r.y1 + 128, r.z + .7), "dea_carpet_red")


def phils(s):
    """The walls have more pictures of cars than of people."""
    r = Room(s, "Phil Collins'")
    r.skirting(DARK_WOOD)
    for k, a in enumerate((150, 182, 214, 300, 330)):
        r.hang("N" if k < 3 else "S", a, 22, 52 + 5 * (k % 2), 68 + 5 * (k % 2), 1, own(("paint_teal", "paint_cream", "paint_orange", "paint_sea", "paint_maroon")[k]), DARK_WOOD)
    for k in range(6):  # hub caps he found
        x, y, z = r.spot("N", 396 + 23 * k, 66 + 9 * (k % 2), 0)  # between the inner wall and the back door
        s.prop(HUBCAPS[k % 3], x, y - .1, z, (29 * k, 0, 0), 1.05)
    r.words("TAXI", "S", 590, 78, 11)
    s.box((r.x1 + 210, r.y1 + 56, r.z, r.x1 + 344, r.y1 + 124, r.z + .7), "t7_cloth_carpet_cairo_01_tan")


def marguerites(s):
    """Doilies, china plates, and one very heavy cat door."""
    r = Room(s, "Marguerite's")
    r.skirting()
    for k in range(7):  # plates along a rail
        x, y, z = r.spot("S", 80 + 25 * k, 74, 0)
        s.beam("y", (x, z), y, y + 1.1, 8.4, (WHITE, own("wall_lilac"), own("paint_cream"))[k % 3], 16)
        s.beam("y", (x, z), y + 1.1, y + 1.4, 5.4, own(("paint_sea", "paint_maroon", "paint_blue")[k % 3]), 16)
    r.hang("S", 68, 178, 62, 64, 3, DARK_WOOD)
    r.hang("N", 560, 50, 48, 84, 1, STEEL, own("paint_cream"))
    r.art("sign_dog", "E", 24, 24, 48)
    for a in (430, 520):
        x, y, z = r.spot("N", a, 40, 7)
        s.box((x - 11, y - 5, z, x + 11, y + 7, z + 1.4), OLD_PLANKS)
        s.prop("foliage_flower_bouquet_jar_dead", x, y, z + 1.4, 0, .7)
    s.prop("rug_cloth_persian_64x128_01", r.x1 + 446, (r.y1 + r.y2) / 2, r.z + .1, 90, .96)


def readingnook(s, b):
    """The good chair, a stack of books, and a telescope pointed at somebody else's barbecue."""
    z, x, y = L.floor_at(b.x1 + 4, b.y1 + 4), (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop("chair_wing_back_red", b.x1 + 17, y + 1, z, 60, .92, True)
    for k in range(4):
        s.prop("nt_2020_books_row0" + str(2 + k % 2), b.x2 - 13, y - 3, z + (0, 8.1, 14.6, 22.7)[k], 90 * k + 10, .8, True)
    s.prop("light_lamp_desk_vintage_01", b.x2 - 13, y - 2, z + 29.2, 200, 1)
    lamp(s, b.x2 - 16, y + 14, z + 54, 150, "1 0.74 0.45", 11.6)


def paintshelf(s, b):
    z, rng = L.floor_at(b.x1 + 4, b.y1 + 4), s.rng
    for up in (0, 18, 36):
        s.box((b.x1 + 1, b.y1 + 1, z + up, b.x2 - 1, b.y2 - 3, z + up + 1.6), OLD_PLANKS, True)
    for x in (b.x1 + 1, b.x2 - 4):
        s.box((x, b.y1 + 1, z, x + 3, b.y2 - 3, z + 38), DARK_WOOD, True)
    for k in range(11):
        x, up = b.x1 + 10 + 11 * (k % 5), (1.6, 19.6, 37.6)[k // 5 if k < 10 else 2]
        s.tube(x, b.y1 + 11, z + up, z + up + 9, 4.4, (STEEL, own("paint_cream"), own("paint_teal"), own("paint_orange"))[k % 4], 12, True)


def coffee(s, b):
    """A low table, as far from the couch as its box goes. Nobody here bought one in a shop, except the people who keep things tidy."""
    p = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4))
    n, top, name = p.long, b.height, b.name.split(", ")[1]
    c0, c1 = (y - b.y1 for y in library.table(b)[1:])
    deep = c1 - c0
    box = lambda a, e, c, d, z0, z1, paint: p.box(a, e, c, d, z0, z1, paint, False)
    if name in ("Tyrone's", "Marguerite's", "salon"):  # a real one, with a shelf under it
        box(0, n, c0, c1, top - 1.8, top, DARK_WOOD)
        box(2, n - 2, c0 + 1, c1 - 1, top - 5, top - 1.8, DARK_WOOD)
        box(2, n - 2, c0 + 1, c1 - 1, 5, 6.2, DARK_WOOD)
        for a in (1, n - 4):
            for c in (c0 + .6, c1 - 3.6):
                box(a, a + 3, c, c + 3, 0, top - 1.8, DARK_WOOD)
    elif b.name == "Coffee table, Julian's addition" or name == "Phil's":  # boards on milk crates
        size = min(1, (deep - .6) / 16)
        for k, a in enumerate((11, n - 11)):
            s.prop("crate_milk_plastic_" + ("red", "green")[k], *p.at(a, (c0 + c1) / 2), p.base, 4 - 7 * k, size)
            box(a - 5, a + 5, c0 + 1, c1 - 1, 13 * size, top - 1.6, PLANKS)  # a few blocks to make up the height
        for k in range(3):
            step = deep / 3
            box(.8 * (k % 2), n - .6 * k, c0 + step * k + .1, c0 + step * (k + 1) - .1, top - 1.6, top, OLD_PLANKS)
    else:  # somebody's door, on cinder blocks
        for a in (6, n - 14):
            for k in range(2):
                box(a + .8 * k, a + 8 + .8 * k, c0 + 1, c1 - 1, 9.1 * k, 9.1 * (k + 1), "t7_concrete_bare_weathered_01")
        box(0, n, c0, c1, 18.2, top, own("boards_teal" if "TV" in b.name else "boards_yellow"))


KINDS = {"coffee": coffee, "readingnook": readingnook, "paintshelf": paintshelf, "washers": washers, "dryers": dryers, "vending": vending, "television": television}


def extras(s):
    for room in (ice_box, suds, high_rent, addition, tyrones, phils, marguerites):
        room(s)


def outside(s):
    """The signs on the outside of these trailers. They go up before the windows, so the windows fit round them."""
    boxes = {b.name: b[1:5] for b in L.TRAILERS}
    for name, side, sign, a, wide, low in (("The Ice Box", "N", "sign_ice", 320, 128, 84), ("The Ice Box", "S", "sign_ice", 320, 128, 84), ("Suds and Snacks", "N", "sign_suds", 328, 112, 78), ("Suds and Snacks", "S", "sign_suds", 328, 112, 78),
                                            ("High Rent", "N", "sign_high", 134, 116, 84), ("Randy's", "S", "sign_randy", 204, 88, 74), ("Randy's", "N", "sign_randy", 116, 88, 74)):
        s.lift = L.LIFT.get(name, 0)
        s.picture(sign, Wall(boxes[name], side), a, a + wide, low, low + wide * s.shape_of(sign) / 100, 1.6, DARK_WOOD)
        s.lift = 0
    # The park's breaker box. It used to be on the pump house, until Randy took it home to keep an eye on it
    w = Wall(boxes["Randy's"], "S")
    s.claim(w, "breaker box", 56, 100, 36, 92)
    s.claim(w, "pipes", 66, 90, 118, 158)
    s.box(w.box(62, 94, 44, 88, 0, 7), GREY)
    s.box(w.box(64, 92, 46, 86, 7, 7.8), own("paint_green"))
    for k in range(4):
        s.box(w.box(68, 76, 54 + 7 * k, 58 + 7 * k, 7.8, 8.6), BLACK)
        s.box(w.box(80, 88, 54 + 7 * k, 58 + 7 * k, 7.8, 8.6), own("paint_red") if k == 3 else BLACK)
    s.box(w.box(96, 99, 58, 74, 2, 5), own("paint_red"))  # the big lever
    s.box(w.box(94, 97, 58, 61, 1, 6), STEEL)
    for a in (70, 78, 86):
        x, y, _ = w.spot(a, 0, 3)
        s.tube(x, y, 88, 156, 1.4, GREY, 6)
    s.picture("sign_zap", w, 68, 88, 94, 94 + 20 * s.shape_of("sign_zap") / 100, 4.6, None)

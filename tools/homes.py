"""What is inside the trailers you can walk into: the Ice Box, Suds and Snacks, High Rent, and the three that opened up.

Furniture sits in invisible blocks from tools/layout.py. Everything else here hangs on a wall, lies flat, or is overhead.
"""
from math import cos, pi, sin

import layout as L
from looks import (BLACK, CONCRETE, DARK, DARK_WOOD, GREY, OLD_PLANKS, PLANKS, PLYWOOD, RUST, RUSTY, WHITE, Local, Wall, on_ellipse, own)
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

def ice_box(s):
    """Somebody flooded a trailer in January and never let it thaw. There are fish in the ice, and nobody asks how."""
    r = Room(s, "The Ice Box")
    x1, y1, x2, y2, z, rng = r.x1, r.y1, r.x2, r.y2, r.z, s.rng
    # The ice, with its lines and everything that froze into it, is one long painted sheet
    n = 12
    s.sheet("dea_ice_rink", [[(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * j / 4, z + .35, 255, 128 * i / n, 32 * (1 - j / 4)) for j in range(5)] for i in range(n + 1)])
    for side in "SN":  # boards, kick plates and glass along both sides
        w = r.wall(side)
        for a, b in free_runs(r, side):
            s.box(w.box(a, b, z, z + 34, -2.4, 0), WHITE)
            s.box(w.box(a, b, z, z + 7, -2.9, -2.4), own("boards_yellow"))
            s.box(w.box(a, b, z + 34, z + 37, -3.4, 0), own("paint_blue"))
            for q in range(int(a) + 40, int(b) - 10, 56):
                s.box(w.box(q, q + 1.4, z + 37, z + 74, -1.8, -.4), STEEL)
    for low, high in ((y1 + 3.2, y1 + 35), (y2 - 35, y2 - 3.2)):  # mats along both sides. They grip, and the ice doesn't
        for k in range(12):
            a, b = x1 + 34 + (x2 - x1 - 40) * k / 12, x1 + 34 + (x2 - x1 - 40) * (k + 1) / 12
            s.box((a + .4, low + rng.uniform(-.6, .6), z + .3, b - .4, high + rng.uniform(-.6, .6), z + 1), own("rubber"))
            for q in range(5):
                s.box((a + 2, low + 3.4 + 6 * q, z + 1, b - 2, low + 4.6 + 6 * q, z + 1.35), DARK)
    r.words("SLIPPERY", "S", 104, 66, 9)
    r.words("OBVIOUSLY", "S", 104, 54, 9)
    for side, a, wide, name in (("N", 210, 62, "ad_glove"), ("N", 330, 62, "ad_beans"), ("N", 452, 62, "ad_tow"), ("S", 116, 62, "ad_tow"), ("S", 300, 62, "ad_glove"), ("S", 420, 62, "ad_beans")):
        w = r.wall(side)
        if s.free(w, a, a + wide, z + 8, z + 33):
            rect, face = {"N": ((x1, y2 - 2.4, x2, y2), "S"), "S": ((x1, y1, x2, y1 + 2.4), "N")}[side]
            s.picture(name, Wall(rect, face), a, a + wide, z + 8.4, z + 8.4 + wide * s.shape_of(name) / 100, .3, None)
    # Frost creeping up the walls, and icicles along the top
    for side in "SENW":
        w = r.wall(side)
        for _ in range(round(w.long / 9)):
            a = rng.uniform(3, w.long - 3)
            x, y, _ = w.spot(a, 0, -rng.uniform(2, 5))
            long = rng.uniform(4, 15)
            s.prism(on_ellipse(x, y, rng.uniform(.7, 1.5), rng.uniform(.7, 1.5), 5), "z", z + 112 - long, z + 112, own("ice"))
    # The scoreboard, two lamps in cages, sticks in a rack and a row of skates
    s.box((x1, (y1 + y2) / 2 - 36, z + 66, x1 + 4, (y1 + y2) / 2 + 36, z + 98), BLACK)
    r.words("HOME 2", "W", 88, 86, 8, False)
    r.words("AWAY 31", "W", 88, 72, 8, False)
    for k in range(7):
        a = 500 + 9 * k
        p, q = r.spot("N", a, 40, 3.6), r.spot("N", a + rng.uniform(-3, 5), 92, 1.6)
        s.pole(p, q, .8, own(("boards_yellow", "paint_red", "boards_teal", "paint_cream")[k % 4]))
        s.pole(r.spot("N", a, 40, 3.6), r.spot("N", a - 8, 38, 5), .9, DARK)
    r.hang("N", 494, 66, 76, 79, 3, OLD_PLANKS)
    r.art("sign_ice", "E", 36, 104, 50)
    for k in range(5):
        s.prop("ball_rubber_gym_01_small_red" if k == 0 else "dea_can_flat", x1 + 120 + 96 * k, y1 + rng.uniform(20, y2 - y1 - 20), z + (3 if k == 0 else .4), 0, .28 if k == 0 else 1)
    for x in (x1 + 190, x1 + 420, x1 + 630):
        s.box((x - 24, (y1 + y2) / 2 - 5, z + 107, x + 24, (y1 + y2) / 2 + 5, z + 112), GREY)
        s.box((x - 22, (y1 + y2) / 2 - 3.4, z + 106, x + 22, (y1 + y2) / 2 + 3.4, z + 107), "t7_plastic_base_clean")
        lamp(s, x, (y1 + y2) / 2, z + 92, 250, "0.74 0.9 1", 6.9)
    bunting(s, (x1 + 60, y1 + 20, z + 104), (x2 - 60, y2 - 20, z + 104), [own(c) for c in ("paint_blue", "paint_cream", "paint_red")], 9)


# --- Suds and Snacks ----------------------------------------------------------------------

def washers(s, b):
    """Ten washing machines, three of which work, and one that is still full from March."""
    p, rng, z = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4)), s.rng, 0
    n = int(p.long // 32)
    for k in range(n):
        a = 16 + 32 * k
        p.prop(("washing_machine_dirty", "washing_machine", "washing_machine_dirty")[k % 3], a, p.wide / 2, 0, 270, .97)
        if k in (2, 7):  # out of order
            p.box(a - 6, a + 6, -.7, 0, 25, 33, own("paint_cream"), False)
            p.box(a - 4, a + 4, -1, -.7, 28, 30, own("paint_red"), False)
        elif k in (0, 5):
            p.prop(rng.choice(("debris_trash_detergent", "bucket_plastic_small_blue_dirty")), a + 4, p.wide / 2, 46, rng.uniform(0, 360), .9)
        elif k == 4:  # this one has been running since Tuesday
            for _ in range(16):
                x, y = p.at(a + rng.uniform(-13, 13), rng.uniform(-6, p.wide / 2))
                foot = p.base + (46 if rng.random() < .5 else 0)
                s.prism(on_ellipse(x, y, rng.uniform(3, 6), rng.uniform(3, 6), 8), "z", foot, foot + rng.uniform(2, 6), "t7_plastic_base_clean")
    p.prop("debris_clothing_piles_01", 16 + 32 * 8, p.wide / 2, 46, 20, .6)


def dryers(s, b):
    p = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4))
    for k in range(int(p.long // 32)):
        p.prop("washer_metal_combo_green" if k % 3 == 1 else "washer_metal_combo", 16 + 32 * k, p.wide / 2, 0, 90, .97)
    p.box(4, p.long - 4, 0, 2, 58, 61, OLD_PLANKS)


def suds(s):
    """Wash, dry, eat something out of a machine, regret it."""
    r = Room(s, "Suds and Snacks")
    rng = s.rng
    r.skirting(own("paint_cream"))
    r.art("sign_suds", "S", 480, 96, 50)
    r.art("sign_lint", "N", 420, 40, 44)
    r.words("NO DYE", "N", 260, 84, 9)
    r.words("NO MUD", "N", 130, 84, 9)
    for a in (28, 120, 212):  # pipes behind the machines
        x, y, _ = r.spot("N", a, 0, 2)
        s.tube(x, y, r.z + 40, r.z + 112, 1.4, GREY, 6)
    x, y, _ = r.spot("N", 176, 0, 4)
    s.beam("x", (y, r.z + 100), r.x1 + 20, r.x1 + 360, 2, GREY, 8)
    for k in range(6):  # what's left on the line
        s.prop("clothes_hanging_02_clothesline_" + ("tshirt", "tank", "sweater", "sheet", "tshirt", "tank")[k], r.x1 + 60 + 26 * k + (36 if k > 3 else 0), y - 9, r.z + 97, 0, .74)
    for k in range(9):
        s.prop(("debris_trash_paper_06", "debris_trash_snack_bag_07", "debris_trash_wrapper_01", "dea_can_flat")[k % 4], rng.uniform(r.x1 + 20, r.x2 - 60), rng.choice((r.y1 + 40, r.y2 - 42)) + rng.uniform(-6, 6), r.z + .2, rng.uniform(0, 360))


def vending(s, b):
    """Snack, pop and gum machines. The buttons light up, which doesn't mean anything."""
    p = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4))
    wall = near_wall(b)
    turn = {"N": 0, "S": 180, "E": 270, "W": 90}[wall] if wall else 0
    kind = "vending_machine_soda_emis" if b.name.startswith("Pop") else "machine_vending_food"
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop(kind, x, y, p.base, turn, .96, True)
    out = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0), None: (0, -1)}[wall]
    lamp(s, x + 34 * out[0], y + 34 * out[1], p.base + 52, 110, "0.8 0.95 1" if b.name.startswith("Pop") else "1 0.9 0.7", 5.2)


def near_wall(b):
    """Which wall of its room a thing stands against."""
    r = next((r for r in L.ROOMS if r[0] <= b.x1 and b.x2 <= r[2] and r[1] <= b.y1 and b.y2 <= r[3]), None)
    if r:
        return min((("W", b.x1 - r[0]), ("E", r[2] - b.x2), ("S", b.y1 - r[1]), ("N", r[3] - b.y2)), key=lambda q: q[1])[0]


def television(s, b):
    """A set from when they still came in furniture."""
    p, base = Local(s, b), L.floor_at(b.x1 + 4, b.y1 + 4)
    wall = near_wall(b)
    x1, y1, x2, y2 = b[1:5]
    face = {"S": "N", "N": "S", "E": "W", "W": "E"}[wall]
    s.box((x1 + 2, y1 + 1, base, x2 - 2, y2 - 2, base + 18), DARK_WOOD, True)
    s.box((x1 + 14, y1 + 1, base + 18, x2 - 14, y2 - 1, base + 48), "t7_wood_panel_01", True)
    w = Wall((x1 + 14, y1 + 1, x2 - 14, y2 - 1), face)
    s.box(w.box(4, w.long - 15, base + 22, base + 44, 0, 1.4), BLACK)
    s.box(w.box(5.4, w.long - 16.4, base + 23.4, base + 42.6, 1.4, 1.7), "t7_plastic_base_clean" if s.rng.random() < .5 else "dea_glass_dark")
    for z in (40, 34):
        s.box(w.box(w.long - 9.4, w.long - 4.6, base + z - 2.4, base + z + 2.4, 0, 1.6), BRASS)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    for side in (-1, 1):
        s.pole((mx + side * 2, my, base + 48), (mx + side * 17, my, base + 68), .35, STEEL)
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
    string_lights(s, (r.x1 + 6, r.y1 + 20, r.z + 104), (r.x2 - 6, r.y2 - 20, r.z + 104), 10)


def tyrones(s):
    """Tidy, for a room zombies run through."""
    r = Room(s, "Tyrone's")
    r.skirting()
    for k, (side, a, wide, low, paint) in enumerate((("S", 300, 26, 52, "paint_teal"), ("S", 334, 18, 56, "paint_orange"), ("N", 380, 34, 50, "paint_maroon"), ("N", 620, 22, 54, "paint_sea"))):
        r.hang(side, a, wide, low, low + wide * .8, 1, own(paint), DARK_WOOD)
    r.art("sign_band", "E", 118, 26, 46)
    s.box((r.x1 + 180, r.y1 + 52, r.z, r.x1 + 316, r.y1 + 128, r.z + .7), "dea_carpet_red")


def phils(s):
    """The walls have more pictures of cars than of people."""
    r = Room(s, "Phil Collins'")
    r.skirting(DARK_WOOD)
    for k, a in enumerate((150, 182, 214, 300, 330)):
        r.hang("N" if k < 3 else "S", a, 22, 52 + 5 * (k % 2), 68 + 5 * (k % 2), 1, own(("paint_teal", "paint_cream", "paint_orange", "paint_sea", "paint_maroon")[k]), DARK_WOOD)
    for k in range(6):  # hub caps he found
        x, y, z = r.spot("N", 560 + 26 * k if k < 2 else 430 + 24 * k, 66 + 9 * (k % 2), 0)
        s.beam("y", (x, z), y - 1.2, y, 7.4, STEEL, 16)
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
        s.prop("nt_2020_books_row0" + str(2 + k % 2), b.x2 - 13, y - 3, z + 8 * k, 90 * k + 10, .8, True)
    s.prop("light_lamp_desk_vintage_01", b.x2 - 13, y - 2, z + 32, 200, 1)
    lamp(s, b.x2 - 16, y + 14, z + 54, 150, "1 0.74 0.45", 6)


def paintshelf(s, b):
    z, rng = L.floor_at(b.x1 + 4, b.y1 + 4), s.rng
    for up in (0, 18, 36):
        s.box((b.x1 + 1, b.y1 + 1, z + up, b.x2 - 1, b.y2 - 3, z + up + 1.6), OLD_PLANKS, True)
    for x in (b.x1 + 1, b.x2 - 4):
        s.box((x, b.y1 + 1, z, x + 3, b.y2 - 3, z + 38), DARK_WOOD, True)
    for k in range(11):
        x, up = b.x1 + 10 + 11 * (k % 5), (1.6, 19.6, 37.6)[k // 5 if k < 10 else 2]
        s.tube(x, b.y1 + 11, z + up, z + up + 9, 4.4, (STEEL, own("paint_cream"), own("paint_teal"), own("paint_orange"))[k % 4], 12, True)


KINDS = {"readingnook": readingnook, "paintshelf": paintshelf, "washers": washers, "dryers": dryers, "vending": vending, "television": television}


def extras(s):
    for room in (ice_box, suds, high_rent, tyrones, phils, marguerites):
        room(s)


def outside(s):
    """The signs on the outside of these trailers. They go up before the windows, so the windows fit round them."""
    boxes = {b.name: b[1:5] for b in L.TRAILERS}
    for name, side, sign, a, wide, low in (("The Ice Box", "N", "sign_ice", 330, 128, 84), ("The Ice Box", "S", "sign_ice", 300, 128, 84), ("Suds and Snacks", "N", "sign_suds", 392, 112, 78), ("Suds and Snacks", "S", "sign_suds", 420, 112, 78),
                                            ("High Rent", "N", "sign_high", 134, 116, 84), ("Wattie's", "S", "sign_fuse", 214, 88, 74), ("Wattie's", "N", "sign_fuse", 116, 88, 74)):
        s.lift = L.LIFT.get(name, 0)
        s.picture(sign, Wall(boxes[name], side), a, a + wide, low, low + wide * s.shape_of(sign) / 100, 1.6, DARK_WOOD)
        s.lift = 0

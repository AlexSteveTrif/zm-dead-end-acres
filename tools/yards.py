"""What fills the yards: the solid strips along walls and fences that tools/layout.py lays out.

Each theme is drawn from the wall outwards, with the tall things at the back. Nobody can walk into a yard, so these can be
as crowded as they like. tools/looks.py calls dress() once for the whole park.
"""
import copy
import random
from collections import Counter
from math import asin, cos, degrees, pi, sin

import layout as L
import mapfile as M
from looks import (CONCRETE, DARK, DARK_WOOD, DIRT_OVER, GREY, OLD_PLANKS, PLANKS, PLYWOOD, RUBBER, RUST, RUSTY, SOIL, WHITE, hides_the_board, lying, on_ellipse, own, patch)

STEEL = "t7_metal_bare_chrome_brushed"

BAGS = ("dea_bag_black", "dea_bag_slump", "dea_bag_lean", "trash_bag_large_04_green", "dea_bag_wide", "trash_bag_large_02_green", "trash_bag_large_03_green")
GRASSES = ("foliage_grass_tall_cluster_sml", "foliage_grass_tussock_green_2", "foliage_grass_tall_cluster_sml", "3arc_park_grass", "foliage_fern_sword_medium")
FLOWERS = ("foliage_grass_flowers", "foliage_plant_lion_ear_flower_medium", "foliage_grass_flowers")
TILE, POT = "t7_brick_worn_dirty_red", "wall_peach"


class Plot:
    """One yard, seen from the wall behind it. u runs along the wall, v comes out from it, and a turn of 0 faces out."""
    def __init__(self, s, y):
        self.s, self.y, self.rng = s, y, s.rng
        x1, y1, x2, y2 = y[:4]
        self.flat = y.back in "SN"
        self.long, self.deep = (x2 - x1, y2 - y1) if self.flat else (y2 - y1, x2 - x1)
        self.out = {"S": 90, "N": 270, "W": 0, "E": 180}[y.back]

    def at(self, u, v):
        x1, y1, x2, y2 = self.y[:4]
        return {"S": (x1 + u, y1 + v), "N": (x2 - u, y2 - v), "W": (x1 + v, y2 - u), "E": (x2 - v, y1 + u)}[self.y.back]

    def prop(self, kind, u, v, z=0.0, turn=0.0, scale=1.0, solid=True):
        t = (turn[0], turn[1] + self.out, turn[2]) if isinstance(turn, tuple) else turn + self.out
        self.s.prop(kind, *self.at(u, v), z, t, scale, solid)

    def box(self, u0, u1, v0, v1, z0, z1, paint, solid=True):
        (xa, ya), (xb, yb) = self.at(u0, v0), self.at(u1, v1)
        self.s.box((min(xa, xb), min(ya, yb), z0, max(xa, xb), max(ya, yb), z1), paint, solid)

    def tube(self, u, v, z0, z1, r, paint, sides=8, solid=True):
        self.s.tube(*self.at(u, v), z0, z1, r, paint, sides, solid)

    def beam(self, u0, u1, v, z, r, paint, sides=8):
        """A pipe or pole lying along the wall."""
        (xa, ya), (xb, yb) = self.at(u0, v), self.at(u1, v)
        self.s.beam("x" if self.flat else "y", (ya if self.flat else xa, z), *sorted((xa, xb) if self.flat else (ya, yb)), r, paint, sides, True)

    def spots(self, apart, edge=12, wobble=.18):
        """Evenly spread places along the yard, a little uneven."""
        n = max(1, round((self.long - 2 * edge) / apart) + 1)
        for k in range(n):
            u = self.long / 2 if n == 1 else edge + (self.long - 2 * edge) * k / (n - 1)
            yield k, u + (self.rng.uniform(-wobble, wobble) * apart if 0 < k < n - 1 else 0)


# --- Edgings and small sets ---------------------------------------------------------------

def toolbox(s, x, y, z, turn, paint):
    """A small tin toolbox with a lid and a handle. Treyarch's own points at a physics setting that doesn't exist."""
    c, d = cos(pi * turn / 180), sin(pi * turn / 180)
    slab = lambda a, b, low, high, what: s.prism([(x + u * c - v * d, y + u * d + v * c) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))], "z", z + low, z + high, what)
    slab(8.5, 3.6, 0, 5, own(paint))
    slab(8.8, 3.9, 5, 6.2, DARK)
    slab(7.4, 2.4, 6.2, 7.4, own(paint))
    slab(3.4, .5, 8.8, 9.5, DARK)
    for e in (-3, 3):
        s.prism([(x + (e + u) * c - v * d, y + (e + u) * d + v * c) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], "z", z + 7.4, z + 8.8, DARK)


def edging(p):
    """Whatever keeps the grass out: pickets, bricks, stones, or tires sunk halfway into the ground."""
    kind, v = p.rng.choice(("pickets", "bricks", "tires", "stones")), p.deep - 3
    if kind == "pickets":
        n = max(4, round(p.long / 7))
        for k in range(n):
            u = 3 + (p.long - 6) * k / (n - 1)
            tall = 15 + p.rng.uniform(-1.4, 1.4)
            p.box(u - 1.7, u + 1.7, v - .5, v + .5, 0, tall, WHITE)
            p.box(u - .9, u + .9, v - .5, v + .5, tall, tall + 1.7, WHITE)
        for z in (4, 10.4):
            p.box(2, p.long - 2, v - 1.3, v - .5, z, z + 1.7, WHITE)
    elif kind == "bricks":
        n = max(3, round(p.long / 8.6))
        for k in range(n):
            u = 4 + (p.long - 8) * k / (n - 1)
            p.box(u - 3.8, u + 3.8, v - 1.8 + p.rng.uniform(-.5, .5), v + 1.8, -1, 3 + p.rng.uniform(-.8, 1.2), (TILE, 16))
    elif kind == "tires":
        for _, u in p.spots(23, 13, .04):
            p.prop("tire_rubber_worn", u, v - 2, -1.4, (0, 0, 0), .92)
    else:
        for _, u in p.spots(13, 6):
            p.prop("boulder_rock_0" + str(p.rng.randint(1, 5)), u, v - 2, 1.4, p.rng.uniform(0, 360), p.rng.uniform(.55, .95))


def bags(p, u, v, n, spread=20, high=True):
    """A heap of garbage bags. The ones on top sit in the dips between the ones below."""
    rng = p.rng
    for k in range(n):
        up = high and k >= n * .62
        z = rng.uniform(15, 19) if up else rng.uniform(-1.5, 0)
        r = spread * (.45 if up else 1)
        p.prop(rng.choice(BAGS), min(max(u + rng.uniform(-r, r), 12), p.long - 12), min(max(v + rng.uniform(-r, r) * .6, 9), max(9, p.deep - 12)), z, (rng.uniform(-16, 16), rng.uniform(0, 360), rng.uniform(-16, 16)), rng.uniform(.78, 1.1))


def litter(p, n):
    rng = p.rng
    for _ in range(n):
        kind = rng.choice(("dea_can_red", "dea_can_green", "dea_can_flat", "dea_bean_tin", "debris_trash_food_box_01", "debris_trash_paper_06", "debris_trash_wrapper_01", "debris_trash_cup_red_01", "bottle_plastic_16oz_crushed_clear", "bottle_plastic_2litre_crushed_green"))
        p.prop(kind, rng.uniform(4, p.long - 4), rng.uniform(p.deep * .4, p.deep + 5), .2, rng.uniform(0, 360), 1, False)


def cinder(p, u, v, z=0.0, turn=False):
    a, b = (8, 4) if not turn else (4, 8)
    p.box(u - a, u + a, v - b, v + b, z, z + 7.8, CONCRETE)


def tires_up(p, u, v, n, r=1.0):
    for k in range(n):
        p.prop("tire_rubber_worn", u + p.rng.uniform(-1.4, 1.4), v + p.rng.uniform(-1.4, 1.4), 3.6 * r + 6.7 * r * k, (90, p.rng.uniform(0, 360), 0), r)


# --- Yards by a trailer -------------------------------------------------------------------

def patio(p):
    rng, mid = p.rng, p.deep / 2
    p.box(2, p.long - 2, 1, p.deep - 7, 0, 1.4, rng.choice(((TILE, 32), CONCRETE, PLANKS)))
    for k, u in p.spots(38, 19):
        if k % 3 == 1:
            p.prop("box_wood_01_lrg" if rng.random() < .5 else "coffee_table_square_wood_02_worn", u, mid, 1.4, rng.uniform(-14, 14), .82)
            top = 1.4 + 18 * .82
            for kind, du, dv in (("p6_bar_beer_glass", -4, 3), ("dea_can_red", 5, -2), ("dea_can_green", 1, 5), ("debris_trash_food_box_02", 0, -5)):
                p.prop(kind, u + du, mid + dv, top, rng.uniform(0, 360), 1, False)
        else:
            p.prop(rng.choice(("dea_chair_white", "dea_chair_green", "dea_chair_white", "patio_sofa_chair_white_dirty", "chair_folding_wood_worn")), u, mid - 2, 1.4, rng.uniform(-26, 26))
    u = rng.uniform(14, p.long - 14)
    p.prop("cai_umbrella_large_striped_closed_01", u, 7, 1, (4, 0, 0), .98)
    p.tube(u, 7, 1, 5, 9, CONCRETE, 10)
    edging(p)


def garden(p):
    rng = p.rng
    for v0, v1 in ((1, 3.4), (p.deep - 5.4, p.deep - 3)):
        p.box(1, p.long - 1, v0, v1, 0, 10, OLD_PLANKS)
    for u in (1, p.long - 3.4):
        p.box(u, u + 2.4, 3.4, p.deep - 5.4, 0, 10, OLD_PLANKS)
    p.box(3.4, p.long - 3.4, 3.4, p.deep - 5.4, 0, 7, SOIL)
    # Beans up a trellis at the back, then rows of something leafy
    for _, u in p.spots(18, 8, .05):
        p.tube(u, 6, 5, 62 + rng.uniform(-6, 4), .7, DARK_WOOD, 5)
    for z in (24, 42, 58):
        p.box(5, p.long - 5, 5.6, 6.6, z, z + .7, DARK_WOOD)
    for _, u in p.spots(13, 9):
        p.prop("foliage_plant_lion_ear_flower_medium", u, 7, 5 + rng.uniform(0, 26), rng.uniform(0, 360), rng.uniform(.6, .95), False)
    v = 13
    while v < p.deep - 8:
        for _, u in p.spots(12, 9):
            p.prop(rng.choice(("foliage_fern_sword_small", "foliage_plant_lion_ear_flower_medium", "foliage_grass_flowers")), u, v, 6, rng.uniform(0, 360), rng.uniform(.34, .55), False)
        v += 11
    p.prop("dea_gnome", rng.choice((9, p.long - 9)), p.deep - 9, 7, rng.uniform(-30, 30), 1.1)
    p.prop("farm_tools_wateringcan", p.long / 2, p.deep - 1, 0, rng.uniform(0, 360), .85, False)


def bikes(p):
    rng, kinds = p.rng, ["bicycle_red_dirty", "bicycle_blue_dirty", "bicycle_yellow_dirty"]
    rng.shuffle(kinds)
    for k, u in p.spots(58, 34, .06):
        p.prop(kinds[k % 3], u, 10, 0, (0, 90 + rng.choice((0, 180)), 7), .95)
        if p.deep > 30:
            p.prop(kinds[(k + 1) % 3], u + rng.uniform(-9, 9), 21, 0, (0, 90 + rng.choice((0, 180)), rng.uniform(4, 9)), .92)
    toolbox(p.s, *p.at(rng.uniform(14, p.long - 14), p.deep - 9), 0, rng.uniform(0, 360), "paint_red")
    p.prop("tire_rubber_worn", rng.uniform(16, p.long - 16), p.deep - 12, 3.4, (90, 0, 0), .8)
    p.prop("farm_tools_wrench", rng.uniform(16, p.long - 16), p.deep - 6, .4, 60, 1, False)


def firewood(p):
    rng, back = p.rng, 15
    for k, u in p.spots(33, 18, .03):
        for z in range(2 if p.deep < 34 else 3):
            p.prop(rng.choice(("log_wood_pile_01", "log_wood_pile_02")), u + rng.uniform(-3, 3), back + rng.uniform(-1, 1), z * 19.5, rng.choice((0, 180)), 1)
    top = (2 if p.deep < 34 else 3) * 19.5 + 3
    for k in range(max(1, round(p.long / 90))):
        p.prop("corrugated_sheet_metal_rust_06", (k + .5) * p.long / max(1, round(p.long / 90)), min(back, p.deep / 2), top - .9, (0, 90, 84), min(1, p.long / 92, p.deep / 50))
    if p.deep > 34:
        u = rng.uniform(20, p.long - 20)
        p.prop("foliage_tree_ponderosa_pine_stump", u, p.deep - 14, -3, rng.uniform(0, 360), .55)
        p.prop("log_wood_small_01", u + 22 if u < p.long / 2 else u - 22, p.deep - 9, 0, rng.uniform(0, 360), .8)
        p.prop("farm_tools_saw", u, p.deep - 14, 14.4, 50, .9, False)


def crates(p):
    rng = p.rng
    for k, u in p.spots(24, 13):
        for z in range(rng.randint(2, 4)):
            p.prop(f"crate_milk_plastic_{rng.choice(('red', 'green', 'grey'))}", u, 10, 13 * z, rng.uniform(-9, 9))
        if p.deep > 28:
            kind = rng.choice(("barrel_keg_beer_metal_rusty", "box_wood_01_lrg", "barrel_keg_beer_metal_small_rusty", "crate_milk_plastic_red", "box_cardboard_d_open02"))
            p.prop(kind, u + rng.uniform(-4, 4), p.deep - 12, 0, rng.uniform(0, 360), .92)
    for _ in range(4):
        p.prop("p6_wine_bottle", rng.uniform(8, p.long - 8), p.deep - 3, 0, 0, .9, False)


def propane(p):
    rng = p.rng
    for k, u in p.spots(30, 14):
        if k == 1:  # the grill, in the middle of it all, which explains the eyebrows
            v = p.deep - 14
            for a in on_ellipse(u, v, 7, 7, 3, .5):
                p.tube(*a, 0, 24, .9, GREY, 6)
            p.tube(u, v, 22, 30, 11, "dea_glass_dark", 14)
            p.tube(u, v, 30, 35, 9.6, "dea_glass_dark", 14)
            p.tube(u, v, 35, 38, 1.8, DARK_WOOD, 6)
        for n in range(rng.randint(1, 2)):
            uu = u + 16 * n - 6
            if 8 < uu < p.long - 8:
                tall = rng.choice((30, 36))
                p.tube(uu, 9, 0, 3, 6, DARK, 10)
                p.tube(uu, 9, 3, tall, 7, rng.choice((WHITE, own("paint_cream"), WHITE, own("paint_teal"))), 12)
                p.tube(uu, 9, tall, tall + 4, 4.4, WHITE, 10)
                p.tube(uu, 9, tall + 4, tall + 7, 2, GREY, 8)
        if p.deep > 30 and k % 2 == 0:
            p.prop("tank_propane_metal", u, p.deep - 11, 0, rng.uniform(0, 360), 1)


def toys(p):
    rng = p.rng
    # A paddling pool on its edge, a hoop, and everything else a kid ever dropped
    u = min(p.long - 33, 34)
    if p.long > 66:
        for r, v0, v1, paint in ((30, 3, 9, own("paint_blue")), (26.5, 9, 9.6, own("paint_teal"))):
            x, y = p.at(u, v0)
            x2, y2 = p.at(u, v1)
            c = (x, 30) if p.flat else (y, 30)
            p.s.beam("y" if p.flat else "x", c, *sorted((y, y2) if p.flat else (x, x2)), r, paint, 18, True)
    for kind, scale, z in (("ball_rubber_gym_01_small_red", .8, 6), ("ball_rubber_gym_01_small", .7, 5), ("bucket_plastic_small_blue_dirty", .8, 0), ("bucket_plastic_small_white_dirty", .8, 0), ("box_cardboard_b_open01", .9, 0), ("dea_chair_green", .62, 0), ("barrel_traffic_plastic_01", .7, 0), ("crate_milk_plastic_green", 1, 0)):
        p.prop(kind, rng.uniform(10, p.long - 10), rng.uniform(p.deep * .45, p.deep - 9), z, rng.uniform(0, 360), scale)
    p.prop("bicycle_red_dirty", p.long - 26, 12, 0, (0, 90, 8), .66)


def flamingos(p):
    rng = p.rng
    for _ in range(max(4, round(p.long * p.deep / 420))):
        p.prop("dea_flamingo", rng.uniform(9, p.long - 9), rng.uniform(8, p.deep - 9), rng.uniform(-3, 0), (rng.uniform(-7, 7), rng.uniform(0, 360), 0), rng.uniform(.8, 1.1), False)
    u, v = p.long / 2, p.deep / 2  # a bird bath
    p.tube(u, v, 0, 3, 9, CONCRETE, 10)
    p.tube(u, v, 3, 23, 4, CONCRETE, 10)
    p.tube(u, v, 23, 27, 12.6, CONCRETE, 14)
    p.s.prism(on_ellipse(*p.at(u, v), 10.6, 10.6, 14), "z", 27, 27.3, own("paint_teal"))
    for _, u in p.spots(12, 6):
        p.prop(rng.choice(FLOWERS), u, rng.uniform(5, p.deep - 6), 0, rng.uniform(0, 360), rng.uniform(.4, .62), False)
    edging(p)


def planters(p):
    rng = p.rng
    for k, u in p.spots(27, 14):
        kind = rng.randrange(3)
        if kind == 0:
            p.prop("barrel_vintage_wood_curvy", u, p.deep / 2 - 2, 0, rng.uniform(0, 360), .72)
            top = 23
        elif kind == 1:
            tires_up(p, u, p.deep / 2 - 2, 2, 1.05)
            p.tube(u, p.deep / 2 - 2, 0, 13, 9, SOIL, 10)
            top = 13
        else:
            p.tube(u, p.deep / 2 - 2, 0, 14, 9.5, own(POT), 12)
            p.tube(u, p.deep / 2 - 2, 14, 17, 11, own(POT), 12)
            top = 16
        for _ in range(3):
            p.prop(rng.choice(FLOWERS), u + rng.uniform(-4, 4), p.deep / 2 - 2 + rng.uniform(-4, 4), top - 2, rng.uniform(0, 360), rng.uniform(.5, .75), False)
    for _, u in p.spots(16, 7):
        p.prop(rng.choice(GRASSES[:3]), u, 5, 0, rng.uniform(0, 360), rng.uniform(.5, .8), False)
    if rng.random() < .5:
        p.prop("dea_gnome", rng.uniform(10, p.long - 10), p.deep - 7, 0, rng.uniform(-40, 40), rng.uniform(.9, 1.2))


def can(s, x, y, full=False, size=.86):
    """A rusty garbage can, with its lid on or with more in it than fits. Which way it's turned depends on where it stands."""
    turn = (x * 7 + y * 13) % 360
    s.prop("trashcan_street_metal_open", x, y, 0, turn, size, True)
    if full:
        s.prop("trashcan_street_metal_trash1", x, y, 31.4 * size, turn + 40, size * .96)
        s.prop(BAGS[int(x + y) % 3], x + 1, y - 1, 30 * size, turn + 90, .62)
        s.prop("trashcan_street_metal_lid_01", x + 13, y - 9, 11.6, (0, turn, 74), size * .9)  # it slid off and leans on the can
    else:
        s.prop("trashcan_street_metal_lid_01", x, y, 33.4 * size, (3, turn, 2), size)


def trash(p):
    rng = p.rng
    for k, u in p.spots(46, 22):
        if k % 3 == 0:  # dented metal cans, one with its lid off
            for du in (-11, 11):
                if 10 < u + du < p.long - 10:
                    can(p.s, *p.at(u + du, 12), full=du > 0)
            bags(p, u, p.deep - 13, 3, 13, False)
        else:
            bags(p, u, p.deep * .46, rng.randint(6, 9) if p.deep > 30 else 4, 21)
    p.prop(rng.choice(("box_cardboard_a_open01", "box_cardboard_b_open02", "debris_cardboard_flat_05")), rng.uniform(20, p.long - 20), p.deep - 14, 0, rng.uniform(0, 360), .7)
    litter(p, 7)


def tires(p):
    rng = p.rng
    for k, u in p.spots(29, 15, .06):
        tires_up(p, u, 14, rng.randint(3, 8))
        if p.deep > 34 and rng.random() < .75:
            tires_up(p, u + 13 if u < p.long - 30 else u, p.deep - 15, rng.randint(1, 4), .96)
    for _ in range(2):
        p.prop("tire_rubber_worn", rng.uniform(15, p.long - 15), p.deep - 8, 12.4, (-20, rng.uniform(-14, 14), 0))


def lumber(p):
    rng = p.rng
    size, across = min(1.5, (p.long - 6) / 100), 2 if p.deep < 34 else 3
    for z in range(4 if p.deep > 28 else 3):  # sticks under every layer, so the wood can dry
        for u in (-32, 32):
            p.box(p.long / 2 + u * size - 1.5, p.long / 2 + u * size + 1.5, 4, 4 + 12.5 * across, 3 + 4.4 * (z - 1) + size if z else 0, 3 + 4.4 * z - size, DARK_WOOD, False)
        for k in range(across):
            p.prop("wood_plank_rustic01_2x12x96", p.long / 2 + rng.uniform(-10, 10), 9 + 12.5 * k, 3 + z * 4.4, 90 + rng.uniform(-3, 3), size)  # along the wall. Without the 90 they went right through it
    n = max(2, round(p.long / 44))
    for k in range(n):
        for j in range(3):
            p.prop("debris_wood_board_2x8x128", 16 + (p.long - 32) * k / max(1, n - 1) + 9 * j, 7, 34, (72, 0, rng.uniform(-4, 4)), .58)
    for k in range(3):
        cinder(p, 14 + 18 * k, p.deep - 8, 0)
    cinder(p, 23, p.deep - 8, 7.8)
    p.prop("bucket_plastic_small_white_dirty", p.long - 14, p.deep - 9, 0, 0)


def appliances(p):
    rng = p.rng
    stock = ["furniture_refrigerator_open_dirty", "washing_machine_dirty", "water_heater", "washer_metal_combo_green", "furniture_refrigerator_closed_dirty", "ac_unit_metal_med", "inf_toilet_vintage_bowl", "sin_bio_ice_cream_freezer", "refrigerator_mini_01"]
    rng.shuffle(stock)
    room, u, k = p.deep, 4, 0
    size = {"ac_unit_metal_med": 34, "inf_toilet_vintage_bowl": 26, "furniture_refrigerator_open_dirty": 48, "furniture_refrigerator_closed_dirty": 48, "sin_bio_ice_cream_freezer": 68}
    while u < p.long - 26 and k < 9:
        kind = stock[k % len(stock)]
        wide = size.get(kind, 36)
        k += 1
        if u + wide > p.long - 2 or (room < 34 and wide > 44):
            continue
        p.prop(kind, u + wide / 2, min(room / 2, 20), 0, rng.uniform(-7, 7), .84 if room < 34 else .92)
        if kind == "washing_machine_dirty":  # something on its lid, clear of the panel with the knobs
            what, turn = rng.choice(("microwave_oven_stainless_01", "box_cardboard_d_closed", "tire_rubber_worn")), 0 if rng.random() < .2 else rng.uniform(0, 30)
            lid = 39.6 * (.84 if room < 34 else .92)
            p.prop(what, u + wide / 2 + 4, min(room / 2, 20), lid + 2.6 if "tire" in what else lid, (90, turn, 0) if "tire" in what else turn, .8, False)
        u += wide + rng.uniform(1, 5)
    if p.deep > 34:
        bags(p, rng.uniform(20, p.long - 20), p.deep - 10, 2, 10, False)


def workshop(p):
    """Somebody is halfway through fixing something, and has been since spring."""
    rng, u = p.rng, min(p.long / 2, 40)
    if p.deep >= 32 and p.long > 74:
        p.prop("workbench_wood_rolling_shell", u, 16, 0, 0, .9)
        toolbox(p.s, *p.at(u - 16, 16), 36.4, p.out + rng.uniform(-30, 30), "paint_blue")
        for kind, du in (("farm_tools_saw", 2), ("farm_tools_wrench", 14), ("dea_can_green", 22)):
            p.prop(kind, u + du, 16, 36.4, rng.uniform(60, 120), .9, False)
        p.prop("tool_box_rolling", u + 42, 14, 0, 0, .95)
    else:
        p.prop("tool_box_rolling", 14, 12, 0, 0, .95)
        p.prop("ac_unit_metal_sml_01", 40, 13, 0, 10, 1.1)
    p.prop("stepladder_lrg_closed", p.long - 18, 8, 0, (0, 90 - 90, 0), .82)
    e = p.long - 34  # an engine on blocks
    if e > u + 54:
        for d in (-9, 9):
            cinder(p, e + d, p.deep - 14, 0, True)
        p.box(e - 13, e + 13, p.deep - 21, p.deep - 7, 7.8, 20, DARK)
        p.box(e - 11, e + 11, p.deep - 19, p.deep - 9, 20, 24, RUSTY)
        for k in range(4):
            p.tube(e - 8 + 5.4 * k, p.deep - 14, 24, 27, 1.7, "t7_metal_bare_chrome_brushed", 8)
    p.prop("barrel_metal_55gal_green_drk", rng.uniform(16, p.long - 16), 13, 0, rng.uniform(0, 360), .9)
    p.prop("bucket_plastic_small_blue_dirty", rng.uniform(16, p.long - 16), p.deep - 8, 0, 0)


# --- Yards by a fence ---------------------------------------------------------------------

def weeds(p):
    rng = p.rng
    for _ in range(max(5, round(p.long * p.deep / 150))):
        v = rng.uniform(3, p.deep - 3)
        p.prop(rng.choice(GRASSES), rng.uniform(5, max(6, p.long - 5)), v, -1, rng.uniform(0, 360), rng.uniform(.7, 1.25) * (1.1 - .4 * v / p.deep), False)
    if p.long > 90 and p.y.wall not in ("dump_zone", "lane_zone", "still_zone"):
        sapling(p, rng.uniform(20, p.long - 20))
    if p.long > 60:
        odd = rng.choice(("tire", "bike", "pot", "chair" if p.deep > 44 else "rock", "rock"))
        u = rng.uniform(24, p.long - 24)
        if odd == "tire":
            p.prop("tire_rubber_worn", u, p.deep / 2, 10, (-24, rng.uniform(0, 360), 10))
        elif odd == "bike":
            over = min(80, degrees(asin(min(.98, (p.deep - 6) / 41))))
            p.prop("bicycle_blue_dirty", u, 5, .3 + max(0, over - 60) * .28, (0, 90, over), .9)  # fallen over, as far as there is room
        elif odd == "pot":
            p.prop("inf_toilet_vintage_bowl", u, p.deep / 2, 0, rng.uniform(-40, 40))
            p.prop(FLOWERS[0], u, p.deep / 2 + 4, 16, 0, .5, False)
        elif odd == "chair":
            p.prop("dea_chair_white", u, p.deep / 2, 9, (0, rng.uniform(0, 360), 82))
        else:
            p.prop("cai_rock_park_01", u, p.deep / 2, -16, rng.uniform(0, 360), .55)


def sapling(p, u):
    """A tree at the back of a yard, reaching over the path."""
    kind, low, high, deep = p.rng.choice((("foliage_tree_birch_sml_green", .8, 1.15, 6), ("foliage_tree_birch_med_green", .5, .7, 40), ("foliage_tree_spruce_norway_medium", .8, 1.2, 14)))
    scale, turn, v = p.rng.uniform(low, high), p.rng.uniform(0, 360), min(12, p.deep * .4)
    if not hides_the_board(*p.at(u, v)):
        p.prop(kind, u, v, -deep * scale, turn, scale)


def shrubs(p):
    rng = p.rng
    for _, u in p.spots(38, 20):
        p.prop("foliage_hedge_box_128_48_60_vibrant", u, p.deep * .42, -5, rng.uniform(0, 360), rng.uniform(.34, .52) * min(1.2, p.deep / 34), False)
    for _, u in p.spots(17, 7):
        p.prop(rng.choice(GRASSES + FLOWERS), u, p.deep - 7, 0, rng.uniform(0, 360), rng.uniform(.5, .85), False)
    if p.long > 100:
        sapling(p, rng.uniform(30, p.long - 30))


def ferns(p):
    rng = p.rng
    for _ in range(max(5, round(p.long * p.deep / 210))):
        p.prop("foliage_fern_sword_medium", rng.uniform(8, p.long - 8), rng.uniform(5, p.deep - 5), -1, rng.uniform(0, 360), rng.uniform(.8, 1.4), False)
    p.prop("foliage_tree_spruce_norway_sapling", rng.uniform(18, p.long - 18), p.deep * .4, -3, rng.uniform(0, 360), rng.uniform(1.6, 2.6), False)
    if p.long > 80:
        sapling(p, rng.uniform(22, p.long - 22))
    p.prop("cai_rock_park_01", rng.uniform(26, max(27, p.long - 26)), p.deep / 2, -24, rng.uniform(0, 360), .5)


def flowers(p):
    rng = p.rng
    for _ in range(max(8, round(p.long * p.deep / 120))):
        p.prop(rng.choice(FLOWERS), rng.uniform(5, p.long - 5), rng.uniform(5, p.deep - 6), 0, rng.uniform(0, 360), rng.uniform(.5, .9), False)
    edging(p)


def hay(p):
    straw = "mtl_p7_hay_bale_straw"
    for k, u in p.spots(42, 22, .03):
        for z in range(2 + (k % 2)):
            d = p.rng.uniform(-3, 3)
            p.box(u - 19 + d, u + 19 + d, 3, min(p.deep - 3, 25), 18 * z, 18 * z + 17.4, (straw, 48))
            for e in (-8, 8):
                p.box(u + e + d - .4, u + e + d + .4, 2.7, min(p.deep - 3, 25) + .3, 18 * z, 18 * z + 17.8, own("paint_orange"), False)
    weeds(p)


def stumps(p):
    for k, u in p.spots(44, 22):
        p.prop("foliage_tree_ponderosa_pine_stump", u, p.deep * .5, -4, p.rng.uniform(0, 360), p.rng.uniform(.7, 1))
    ferns(p)


def rocks(p):
    rng = p.rng
    for _, u in p.spots(30, 17):
        s = min(1.0, p.deep / 48) * rng.uniform(.5, .74)
        p.prop("cai_rock_park_01", u, p.deep * .44, -30 * s, rng.uniform(0, 360), s)
    for _, u in p.spots(14, 6):
        p.prop(rng.choice(("boulder_rock_01", "boulder_rock_04", "boulder_rock_05")), u, p.deep - 7, 1, rng.uniform(0, 360), rng.uniform(.6, 1.1))
        if rng.random() < .55:
            p.prop(rng.choice(GRASSES), u + 5, rng.uniform(4, p.deep - 6), -1, rng.uniform(0, 360), rng.uniform(.6, .95), False)


def drums(p):
    rng = p.rng
    colours = ("barrel_metal_55gal_blue", "barrel_metal_55gal_green_drk", "barrel_metal_55gal_blue_lt", "barrel_metal_55gal", "barrel_plastic_yellow", "barrel_plastic_blue", "barrel_plastic_red")
    for k, u in p.spots(26, 14, .05):
        p.prop(rng.choice(colours), u, 13, 0, rng.uniform(0, 360), .94)
        if p.deep > 36:
            if rng.random() < .22:  # on its side
                p.prop("barrel_metal_55gal_blue", max(36, min(u, p.long - 4)), p.deep - 13, 11.4, (90, 90, 0), .94)
            elif rng.random() < .75:
                p.prop(rng.choice(colours[:4]), u + rng.uniform(-3, 3), p.deep - 13, 0, rng.uniform(0, 360), .94)
        if rng.random() < .24:
            p.prop(rng.choice(colours[:4]), u, 13, 32, rng.uniform(0, 360), .94)


def scrap(p):
    rng = p.rng
    for k, u in p.spots(62, 34):
        p.prop(rng.choice(("debris_junkyard_scrap_pile_01", "debris_junkyard_scrap_pile_03", "debris_junkyard_scrap_pile_01")), u, p.deep * .45, -4, rng.choice((0, 180)) + rng.uniform(-14, 14) + (90 if k % 2 else 0), min(.8, p.deep / 74))
    for _ in range(max(3, round(p.long / 26))):
        kind = rng.choice(("debris_junkyard_scrap_bit_01", "debris_junkyard_scrap_bit_03", "debris_junkyard_scrap_bit_09", "debris_junkyard_scrap_bit_12", "tire_rubber_worn", "barrel_plastic_crushed", "debris_wood_board_cluster_01"))
        p.prop(kind, rng.uniform(18, p.long - 18), rng.uniform(12, p.deep - 13), rng.uniform(4, 26), (rng.uniform(-30, 30), rng.uniform(0, 360), rng.uniform(-30, 30)), rng.uniform(.5, .72) * min(1, p.deep / 40))
    for _ in range(max(1, round(p.long / 60))):
        p.prop("corrugated_sheet_metal_rust_02", rng.uniform(24, p.long - 24), 8, 36, (0, 90, rng.uniform(8, 15)), .8)
    bags(p, rng.uniform(20, p.long - 20), p.deep - 12, 3, 14, False)


def pipes(p):
    rng, r = p.rng, 4.6
    paints = (RUSTY, GREY, RUSTY, own("paint_teal"), DARK)
    n = max(2, int((p.deep - 8) // (2 * r)))
    for row in range(min(n, 4)):
        for k in range(n - row):
            off = rng.uniform(0, 7)
            p.beam(4 + off, p.long - 11 + off, 6 + r + k * 2 * r + row * r, r + row * r * 1.74, r, rng.choice(paints), 10)
    for u in (14, p.long - 16):
        for v in (3.4, 6 + n * 2 * r):
            p.box(u, u + 3, v, v + 3, 0, 26, DARK_WOOD)
    if p.long > 90:
        p.prop("spool_wire_metal_cable_01_blue", p.long / 2, 6 + n * r, 2 * r + (min(n, 4) - 1) * r * 1.74 - .3, rng.uniform(0, 360), .62)


def carparts(p):
    rng = p.rng
    for k, u in p.spots(48, 24):
        kind = (k + rng.randrange(2)) % 4
        if kind == 0:
            tires_up(p, u, 14, rng.randint(3, 5))
        elif kind == 1:  # a back seat
            p.box(u - 24, u + 24, 6, min(26, p.deep - 4), 5, 14, "dea_vinyl")
            p.box(u - 24, u + 24, 3, 9, 12, 33, "dea_vinyl")
            for d in (-18, 14):
                p.box(u + d, u + d + 4, 8, 22, 0, 5, DARK)
        elif kind == 2:  # doors and a bonnet, leaned up
            for j, paint in enumerate(("paint_maroon", "paint_teal", "paint_cream")):
                p.s.world.append(M.prism(p.s.name("prism"), lean(p, 5 + 5 * j, 42 - 5 * j), "x" if p.flat else "y", *sorted(c[0 if p.flat else 1] for c in (p.at(u - 20 + 3 * j, 0), p.at(u + 18 + 3 * j, 0))), own(paint), ghost=False))
        else:
            p.box(u - 14, u + 14, 8, 24, 3, 17, DARK)
            p.box(u - 11, u + 11, 10, 22, 17, 22, RUSTY)
            p.prop("dea_can_flat", u, p.deep - 4, 0, 0, 1, False)
    for _ in range(2):
        p.beam(rng.uniform(6, p.long / 2 - 10), rng.uniform(p.long / 2 + 10, p.long - 6), p.deep - rng.uniform(5, 11), 2.2, 1.9, RUSTY, 8)


def lean(p, foot, tall):
    """The side view of a sheet leaned against the wall: (across, up) points for Mapfile's prism."""
    c = lambda v: p.at(0, v)[1 if p.flat else 0]
    return [(c(foot + 7), 0), (c(foot + 8.6), 0), (c(foot - 2.4), tall), (c(foot - 4), tall)]


# --- Yards by the water -------------------------------------------------------------------

def reeds(p):
    rng = p.rng
    for _ in range(max(6, round(p.long * p.deep / 130))):
        p.prop(rng.choice(("foliage_grass_tall_cluster_med", "foliage_grass_tall_cluster_sml", "3arc_park_grass_tall")), rng.uniform(5, max(6, p.long - 5)), rng.uniform(3, p.deep - 3), -2, rng.uniform(0, 360), rng.uniform(.6, 1), False)
    for _, u in p.spots(48, 16):
        p.prop("boulder_rock_0" + str(rng.randint(1, 5)), u, p.deep - 7, 1.5, rng.uniform(0, 360), rng.uniform(.9, 1.5))


def traps(p):
    rng = p.rng
    for k, u in p.spots(39, 21, .04):
        for z in range(rng.randint(2, 4)):
            p.prop("dea_lobster_trap", u + rng.uniform(-2, 2), 13 + rng.uniform(-1, 1), 15 * z, 90 + rng.choice((0, 180)) + rng.uniform(-4, 4))
        if p.deep > 34 and rng.random() < .7:
            p.prop("dea_lobster_trap", u, p.deep - 13, 0, 90 + rng.uniform(-14, 14))
    for _ in range(5):
        p.prop(rng.choice(("dea_buoy_orange", "dea_buoy_green")), rng.uniform(10, p.long - 10), p.deep - 6, lying(84), (84, rng.uniform(0, 360), 0), 1, False)


def nets(p):
    rng = p.rng
    n = max(2, round(p.long / 62) + 1)
    for k in range(n):
        p.tube(5 + (p.long - 10) * k / (n - 1), 7, 0, 74, 2.2, DARK_WOOD, 6)
    p.beam(3, p.long - 3, 7, 72, 1.6, DARK_WOOD, 6)
    for face in (1, -1):  # an old net over the rail
        rows = [[(*p.at(5 + (p.long - 10) * k / 12, 9 + 1.2 * sin(k * 1.3) + 5 * j), 71 - 22 * j + 3 * sin(k * 2.1 + j) * (j > 0), 255, 9 * k, 22 * j) for j in range(4)] for k in range(13)]
        p.s.sheet(own("netting_brown"), rows[::face], .7)
    for k, u in p.spots(22, 14):
        p.prop(rng.choice(("dea_buoy_orange", "dea_buoy_green", "dea_buoy_orange")), u, 12, 40 + 6 * sin(k), (rng.uniform(150, 200), rng.uniform(0, 360), 0), .9, False)
        p.s.pole((*p.at(u, 8.4), 73), (*p.at(u, 12), 39 + 6 * sin(k)), .35, "t7_cloth_carpet_backing")  # the string it hangs on
    p.prop("fishing_nets_pile", p.long / 2, p.deep / 2 + 2, 0, rng.uniform(-20, 20), min(.4, p.deep / 116))


def driftpile(p):
    rng = p.rng
    for k in range(4):
        p.prop("log_wood_01", p.long / 2 + rng.uniform(-8, 8), 10 + 7 * k if 10 + 7 * k < p.deep - 7 else p.deep / 2, 0 if k < 3 else 13, (rng.uniform(-3, 3), rng.uniform(-6, 6), rng.uniform(0, 360)), min(.92, (p.long - 6) / 200))
    for _, u in p.spots(30, 12):
        p.prop(rng.choice(GRASSES), u, rng.uniform(5, p.deep - 5), -1, rng.uniform(0, 360), rng.uniform(.6, 1), False)
    p.prop("dea_buoy_orange", rng.uniform(14, p.long - 14), p.deep - 8, lying(80), (80, 40, 0), 1, False)


# --- One of a kind ------------------------------------------------------------------------

def pickets(p, u0, u1, v, size=.8, paint=None):
    """White picket fence from u0 to u1, v out from the wall, in pieces about 4 feet long."""
    n = max(1, round((u1 - u0) / (48 * size)))
    wide = (u1 - u0) / n / 48
    for k in range(n):
        broken = n > 1 and k == (int(u0 + u1 + p.long) % n)  # one of them has had an accident
        p.prop("dea_picket_broken" if broken else "dea_picket", u0 + (u1 - u0) * (k + .5) / n, v, 0, 90, wide, False)
    for k in range(n + 1):  # posts, just behind it
        u = min(max(u0 + (u1 - u0) * k / n, u0 + 1.4), u1 - 1.4)
        p.box(u - 1.4, u + 1.4, v - 3.6 * wide, v - 1.0 * wide, 0, 33 * wide, own("boards_white"), False)


def throne(p, u, v, turn, kind=0, flowers=True):
    """A toilet on the lawn, with flowers in it. The good one still has its tank."""
    if kind:
        p.prop("inf_toilet_vintage_bowl", u, v, 0, turn + 90, 1)
        top = 18
    else:
        p.prop("toilet_bathroom_open", u, v, 0, turn - 90, .96)
        top = 13
    if flowers:
        for k in range(3):
            p.prop(FLOWERS[k], u + (7 if not kind else 0) * sin(pi * turn / 180) + 2.4 * (k - 1), v + (7 if not kind else 0) * cos(pi * turn / 180) + 1.5 * (k % 2), top, 70 * k, .42 - .05 * k, False)


def front_lawn(p):
    """The nicest front yard on the lane, if you ask the people who live there. Two toilets, both in bloom."""
    pickets(p, 3, p.long - 3, p.deep - 4)
    p.box(5, p.long - 5, 3, p.deep - 9, 0, 1.6, SOIL, False)
    throne(p, p.long * .27, 16, 8)
    throne(p, p.long * .69, 17, -14, 1)
    for k in range(int(p.long / 7)):  # a flower bed that has seen better years
        u = 8 + (p.long - 16) * k / int(p.long / 7)
        p.prop((GRASSES[0], FLOWERS[0], GRASSES[1], FLOWERS[1])[k % 4], u, p.deep - 13 + 2.5 * sin(k * 2.3), .6, 61 * k, .42 + .06 * (k % 3), False)
    p.prop("dea_gnome", p.long * .47, 22, 1.4, 12, .9, False)
    p.prop("dea_flamingo", p.long * .9, 14, 1, -20, .9, False)
    p.prop("cleaning_paper_toilet", p.long * .27 + 19, 20, 1.6, 0, 1, False)
    p.prop("newspaper_vintage_folded_stack", p.long * .69 - 19, 21, 3, 30, .7, False)


def picket_garden(p):
    """The one yard where somebody still waters the plants."""
    pickets(p, 3, p.long - 3, p.deep - 4)
    p.box(5, p.long - 5, 4, p.deep - 9, 0, 3, SOIL, False)
    rows = max(1, int((p.deep - 14) / 9))
    for row in range(rows):
        for k in range(int(p.long / 10)):
            u = 10 + (p.long - 20) * (k + .5 * (row % 2)) / int(p.long / 10)
            kind = ("foliage_plant_lion_ear_flower_medium", FLOWERS[0], FLOWERS[2], GRASSES[4])[(k + 2 * row) % 4]
            p.prop(kind, min(u, p.long - 9), 9 + 9 * row, 2, 47 * k + 90 * row, .5 + .07 * ((k * 3 + row) % 4), False)
    p.prop("farm_tools_wateringcan", p.long * .3, p.deep - 14, 3, 200, .8, False)
    p.prop("dea_gnome", p.long * .74, p.deep - 14, 2.6, -10, .9, False)
    crook(p, p.long * .2, 9)
    crook(p, p.long * .8, 9, -1)
    n = max(1, round(p.long / 62))
    for k in range(n):  # lattice along the wall, for something to climb on one day
        p.prop("dea_lattice", p.long * (k + .5) / n, 2.4, 3, 90, .95, False)


def living_room(p):
    """Everything you need for an evening in, except the walls."""
    mid = 55
    p.box(4, p.long - 4, 2, p.deep - 2, 0, .5, "t7_cloth_carpet_cairo_01_tan", False)
    p.prop("couch_modern_leather_dirty", mid, 20, .5, 90, .8)
    p.prop("lamp_floor_01", 109, 8, .5, 30, .9)
    p.prop("recliner_leather", 125, 21, .5, -14, .8)
    p.prop("zm_der_radio_receiver", 110, 27, .5, 20, .8, False)
    for k, (kind, u, v) in enumerate((("dea_can_red", mid - 20, p.deep - 4), ("dea_can_green", mid + 6, p.deep - 5), ("debris_trash_food_box_01", mid + 28, p.deep - 5), ("dea_can_flat", mid - 34, p.deep - 3))):
        p.prop(kind, u, v, .5, 70 * k, 1, False)


def pallet_fence(p):
    """Pallets on end, with a good rug thrown over them to dry. It has been drying since April."""
    n = max(1, round((p.long - 6) / 46))
    wide = (p.long - 6) / n
    size = min(1.0, (wide - 4) / 40.2)
    for k in range(n):
        u = 3 + wide * (k + .5)
        p.prop("pallet_wood_damaged", u, 8.5, 24 * size, (90, 180, 0) if k % 2 else (90, 0, 0), size)
        p.box(u - wide / 2 - 1.6, u - wide / 2 + 1.6, 6, 13 - 2 * (k % 2), 0, 52 - 7 * (k % 2), DARK_WOOD, False)
    p.box(p.long - 6, p.long - 3, 6, 14, 0, 52, DARK_WOOD, False)
    top, u0, u1 = 48 * size + 1, p.long * .16, p.long * .16 + min(54, p.long * .55)
    line = [(4.4, top - 24), (4.2, top - 8), (5.4, top + .6), (11.4, top + .8), (13.6, top - 6), (14.6, top - 22), (15.2, top - 36)]  # over the top and down both sides
    rows = [[(*p.at(u0 + (u1 - u0) * i / 6, v + (.7 * sin(i * 1.8 + j) if j > 3 else 0)), z + (.9 * sin(i * 1.3) if j in (0, 6) else 0), 255, 54 * i / 6, 10 * j) for j, (v, z) in enumerate(line)] for i in range(7)]
    for face in (1, -1):
        p.s.sheet("dea_carpet_red", rows[::face])
    p.prop("rug_cloth_rolled_med_01", p.long - 13, 19, 0, 20, .7, False)
    p.prop("bucket_plastic_small_blue_dirty", 12, 19, 0, 0, .9, False)


def wreckage(p):
    """What's left of somebody's living room after a very long weekend. Part of it is still on fire."""
    from setpieces import effect
    from clutter import soft
    mid = p.long / 2
    x, y = p.at(mid, p.deep * .5)
    soft(Unseen(p.s, random.Random("scorched")), "t7_decal_grunge_charred_stain_02", x, y, 60)
    p.prop("bookcase_wood_3_shelves_brown", 52, 12, 16.6, (90, 93, 0), 1)  # on its side, open to the front
    p.prop("dea_mattress_flower", p.long - 34, 6, 21.4, (0, 90, 78), .8)  # leaning on the wall
    p.prop("chair_dining_french_worn", 95, 20, 11.6, (90, 84, 0), .8)  # on its back
    p.prop("dea_old_tv", p.long - 15, 20, 12, (0, 100, 90), .9)
    for k, (kind, u, v, size) in enumerate((("dea_bag_slump", 47, 12, 1), ("dea_bag_wide", 90, 11, 1.05), ("trash_bag_large_empty_green", 84, 23, 1), ("dea_bag_lean", 10, 24, .9), ("debris_clothing_piles_01", 38, 25, .7), ("box_cardboard_a_open02", 104, 22, .62), ("dea_bag_black", p.long - 9, 22, .9))):
        p.prop(kind, u * p.long / 128, v, 0, 83 * k, size, "bag" in kind)
    for k in range(16):
        p.prop(("debris_trash_paper_06", "debris_newspaper_02", "debris_trash_paper_06", "debris_trash_food_box_01", "book_vintage_open_02", "debris_trash_wrapper_01")[k % 6], 6 + (p.long - 12) * ((k * 37) % 100) / 100, 6 + (p.deep - 10) * ((k * 61) % 100) / 100, .3, 97 * k, .9, False)
    still = Unseen(p.s, random.Random("still burning"))
    for u, v, name in ((.46, .5, "fire/fx_fire_ground_rubble_sm_50x50"), (.8, .55, "fire/fx_fire_line_xxsm_evb"), (.5, .45, "smoke/fx_smk_ground_rubble_50x50")):
        x, y = p.at(p.long * u, p.deep * v)
        effect(still, name, x, y, 6)
    from places import lamp
    x, y = p.at(p.long * .5, p.deep + 6)
    lamp(p.s, x, y, 30, 130, "1 0.5 0.18", 10.6)


def crook(p, u, v, lean=1):
    """A basket of flowers on a bent pole."""
    x, y = p.at(u, v)
    c, d = p.at(u + 12 * lean, v)
    p.s.tube(x, y, 0, 82, .8, DARK, 6)
    p.s.pole((x, y, 82), (x + (c - x) * .5, y + (d - y) * .5, 88), .7, DARK)
    p.s.pole((x + (c - x) * .5, y + (d - y) * .5, 88), (c, d, 84), .7, DARK)
    p.prop("dea_basket", u + 12 * lean, v, 84, 30, 1, False)
    for k in range(4):
        p.prop(FLOWERS[k % 3], u + 12 * lean + 3.6 * cos(1.57 * k), v + 3.6 * sin(1.57 * k), 62.6, 83 * k, .34 + .03 * k, False)


def board(p, u, v, low, wide, lines, legs=True):
    """A plank sign with stencil letters, on two posts or on two arms from the wall. lines are (words, how tall)."""
    from looks import Wall
    (xa, ya), (xb, yb) = p.at(u - wide / 2, v), p.at(u + wide / 2, v)
    facing = {"S": "N", "N": "S", "W": "E", "E": "W"}[p.y.back]
    w = Wall((min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)), facing)
    tall = sum(t + 4 for _, t in lines) + 4
    p.box(u - wide / 2, u + wide / 2, v - 1.6, v, low, low + tall, own("boards_yellow"), False)
    for e in (-1, 1):
        a = u + e * wide * .38
        p.box(a - 1.4, a + 1.4, v - 4.4 if legs else 0, v - 1.6, 0 if legs else low + tall - 9, low + tall - (3 if legs else 6), DARK_WOOD, False)
    top = low + tall - 4
    for words, t in lines:
        p.s.words(w, words, wide / 2, top - t, t, .4)
        top -= t + 4


def barbecues(p):
    """Grills that work, or will as soon as you've paid. Everything here was somebody else's last week."""
    p.box(3, p.long - 3, 4, p.deep - 4, 0, .9, PLYWOOD, False)
    for kind, u, turn in (("grill_barrel", 31, 3), ("grill_gas", 88, -4), ("grill_kettle", 134, 24)):
        p.prop("dea_" + kind, u, 24, .9, turn, 1)
    for u, v in ((60, 12), (118, 11), (147, 42)):
        p.prop("tank_propane_metal", u, v, .9, 50 * v, .95)
    board(p, 49, 19, 64, 90, (("GRILLS", 13), ("MOSTLY FIXED", 7)), False)  # out past the air conditioner in the window


def grill_parts(p):
    """Where barbecues go when they can't be saved, and come back from in pieces."""
    for kind, u, v, z, turn, size in (("grill_dead", 20, 20, 0, 70, 1), ("grill_bare", 60, 19, 0, 97, 1), ("lid_red", 92, 14, 0, 110, 1), ("lid_rust", 96, 13, 13, 60, .96), ("lid_blue", 122, 24, 13, (0, 80, 180), 1), ("grill_gutted", 145, 16, 0, 84, 1), ("kettle_orange", 167, 24, 11.4, (0, 200, 84), .9)):
        p.prop("dea_" + kind, u, v, z, turn, size)
    for k, (u, v) in enumerate(((40, 10), (78, 8), (82, 27), (128, 8))):
        p.prop("tank_propane_metal", u, v, 0 if k % 3 else 7.4, 40 * k if k % 3 else (90, 40, 0), .95)
    for k in range(5):  # legs, in a pile nobody dares to touch
        p.prop("farm_tools_wrench" if k == 4 else "debris_metal_pipe_03", 108 + 2 * k, 30 - 2 * k, .8 + .7 * k, 80 + 17 * k, .28 if k < 4 else 1, False)
    board(p, 120, 5, 58, 84, (("PARTS", 12), ("LIDS SOLD ALONE", 6)))


def welding(p):
    """The repair shop. The sparks are normal. The smell isn't."""
    from places import lamp, wire
    from setpieces import effect
    p.prop("tank_welding_dolly_full", 12, 15, 0, 20, 1)
    p.prop("workbench_wood_rolling_shell", 50, 18, 0, 0, 1)
    p.prop("dea_grill_gutted", 44, 18, 40.4, 92, .92)
    p.prop("dea_lid_rust", 82, 17, 0, 30, 1)
    p.prop("bucket_plastic_small_blue_dirty", 86, 31, 0, 0, .8, False)
    p.prop("farm_tools_wrench", 55, 28, 40.6, 70, 1, False)
    p.prop("dea_welding_mask", 66, 18, 40.4, 16, 1, False)
    x, y = p.at(40, 24)
    effect(Unseen(p.s, random.Random("sparks")), "electric/fx_elec_sparks_bounce_sm_orange", x, y, 52)
    lamp(p.s, x, y, 62, 110, "0.72 0.85 1", 10.8)
    wire(p.s, (*p.at(13, 19), 34), (*p.at(34, 22), 50), 9, .5, DARK)  # the hose


def cart_corner(p):
    """Carts, fixed while you wait, by somebody whose cats are helping."""
    from catnap import cat
    for u in (4, 62):  # shelves of things that will work again one day
        for v in (3, 19):
            p.box(u, u + 2, v, v + 2, 0, 66, own("paint_red"), False)
    for z in (12, 32, 52):
        p.box(4, 64, 3, 21, z, z + 1.4, own("paint_red"), False)
    for kind, u, v, z, turn, size in (("microwave_oven_stainless_01", 20, 12, 13.4, 90, .6), ("dea_old_tv", 48, 12, 13.4, -8, .7), ("zm_der_radio_receiver", 17, 12, 33.4, 10, .9), ("zm_der_radio_receiver", 17, 12, 41.4, -6, .84), ("gramophone", 42, 12, 33.4, 80, .4),
                                      ("fan_electric_floor", 57, 12, 33.4, 0, .36), ("box_cardboard_d_closed", 15, 12, 53.4, 88, .7), ("light_lamp_vintage_02", 34, 12, 53.4, 0, .9), ("zm_zod_phone_vintage", 50, 12, 53.4, 96, 1)):
        p.prop(kind, u, v, z, turn, size, False)
    p.prop("shopping_cart_aluminum", 80, 15, 0, 6, .9)
    p.prop("shopping_cart_plastic", 101, 15, 0, -9, .9)
    p.prop("dea_cooler", 38, 28, 0, 4, 1, False)
    p.prop("dea_pet_carrier", 57, 30, 0, -14, 1, False)
    for k, kind in enumerate(("rod_red", "rod_sea", "rod_red")):
        p.prop("dea_" + kind, 67 + 3 * k, 5, .4, (0, 90, 4 - 3 * k), 1, False)
    q = Unseen(p.s, random.Random("cart cats"))
    cat(q, *p.at(80, 15), 20, p.out + 6, "sit", .66)
    cat(q, *p.at(14, 26), 0, p.out + 20, "loaf", .84)


def mown(p):
    """The only lawnmower in the park, resting. The grass round it has nothing to worry about."""
    mid = p.long / 2
    p.prop("dea_lawnmower", mid, min(p.deep / 2, 24), 0, 92, 1)
    p.prop("crate_milk_plastic_grey", mid + 29.6, min(p.deep / 2, 24) + 1, 29.6, 92, 1.3, False)  # behind the seat, for cans
    p.prop("dea_can_red", mid + 27, min(p.deep / 2, 24) + 3, 30.4, 0, 1, False)
    p.prop("farm_tools_rake_01", p.long - 5 if p.long < 90 else p.long - 7, 4, 37, (0, 90, -84), .9, False)
    p.prop("dea_tool_mailbox", 6, p.deep - 4, 0, 88, .9, False)


def corner_store(p):
    """Cory and Trevor's shop. tools/store.py has all of it."""
    from store import store
    store(p)


class Unseen:
    """Draws on the same map with a shuffle of its own, so what it makes never moves anything else in the park."""
    def __init__(self, s, rng):
        self.s, self.rng = s, rng

    def __getattr__(self, name):
        return getattr(self.s, name)


def pretend(s):
    """A copy of the map that nobody will see, with the same shuffle. What a yard used to be is still drawn here, so the rest
    of the park stays exactly where it was."""
    out = copy.copy(s)
    out.world, out.things, out.count, out.walls, out.ties = [], [], Counter(), {}, []
    return out


# Yards that became something special, by their south-west corner. The layout still knows them by their old names, because all it
# needs to know is that they're solid
SPECIAL = {(216, -360): front_lawn, (216, 1096): picket_garden, (-608, -960): living_room, (-840, 448): pallet_fence, (-600, -672): wreckage,
           (-1008, -2080): barbecues, (-1168, -1896): grill_parts, (-976, -1896): welding, (-2432, -816): cart_corner, (-952, 784): mown, (256, 1856): mown, (1024, 608): corner_store}


# --- Islands: things out in the open to run round -----------------------------------------

class Isle:
    """Something with a path all the way round it. r is how far it reaches from its middle."""
    def __init__(self, s, y):
        self.s, self.rng, self.zone = s, s.rng, y.wall
        self.x, self.y, self.r = (y.x1 + y.x2) / 2, (y.y1 + y.y2) / 2, (y.x2 - y.x1) / 2
        self.turn = s.rng.choice((0, 90, 180, 270)) + s.rng.uniform(-9, 9)

    def at(self, a, c):
        t = pi * self.turn / 180
        return self.x + a * cos(t) - c * sin(t), self.y + a * sin(t) + c * cos(t)

    def prop(self, kind, a, c, z=0.0, turn=0.0, scale=1.0, solid=True):
        t = (turn[0], turn[1] + self.turn, turn[2]) if isinstance(turn, tuple) else turn + self.turn
        self.s.prop(kind, *self.at(a, c), z, t, scale, solid)

    def plank(self, a0, a1, c0, c1, z0, z1, paint):
        self.s.prism([self.at(a, c) for a, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))], "z", z0, z1, paint, True)

    def ring(self, n, r):
        return [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n)) for k in range(n)]


def picnic(q):
    """A table with benches, a big umbrella and what's left of lunch."""
    n = min(46, q.r - 5)
    for c in (-10, 0, 10):
        q.plank(-n, n, c - 4.6, c + 4.6, 28, 30, PLANKS)
    for c in (-27, 27):
        q.plank(-n, n, c - 5, c + 5, 16, 18, PLANKS)
    for a in (-n * .66, n * .66):
        q.plank(a - 2, a + 2, -29, 29, 12, 15, DARK_WOOD)
        for c in (-19, 19):
            q.s.pole((*q.at(a, c * 1.25), 0), (*q.at(a, c * .4), 28), 2, DARK_WOOD, True)
    q.s.tube(q.x, q.y, 28, 92, 1.4, WHITE, 8, True)
    for k in range(8):  # the umbrella, one gore at a time
        a, b = q.ring(8, min(54, q.r + 8))[k], q.ring(8, min(54, q.r + 8))[(k + 1) % 8]
        for z0, z1, f in ((74, 80, 1), (80, 88, .62), (88, 95, .3)):
            q.s.prism([q.at(*a) if f == 1 else q.at(a[0] * f, a[1] * f), q.at(b[0] * f, b[1] * f), (q.x, q.y)], "z", z0 + 2, z1, own(("paint_orange", "paint_cream")[k % 2]))
    for kind, a, c in (("p6_bar_beer_glass", -n * .5, 6), ("dea_can_red", n * .3, -7), ("debris_trash_food_box_02", n * .55, 4), ("diner_table_ketchup", -4, 11), ("diner_table_mustard", 3, 12), ("dea_can_green", -n * .7, -8)):
        q.prop(kind, a, c, 30, q.rng.uniform(0, 360))


def spool(q):
    """A cable drum for a table, and nothing that matches round it."""
    q.prop("wire_spool_lrg_bare", 0, 0, 14, (90, 0, 0), .46)
    q.s.tube(q.x, q.y, 0, 3, 19, OLD_PLANKS, 14, True)
    q.s.tube(q.x, q.y, 3, 25, 8, DARK_WOOD, 12, True)
    q.s.tube(q.x, q.y, 25, 28, 19, OLD_PLANKS, 14, True)
    kinds = ["dea_chair_white", "chair_folding_wood_worn", "dea_chair_green", "cai_chair_wood", "chair_folding"]
    q.rng.shuffle(kinds)
    n = 4 if q.r > 38 else 3
    for k, (a, c) in enumerate(q.ring(n, min(q.r - 10, 34))):
        q.prop(kinds[k], a, c, 0, 180 + 360 * k / n + q.rng.uniform(-22, 22), .95)
    for kind, a, c in (("playing_cards_dealer_pile_04", 0, 3), ("p6_bar_beer_glass", 9, -6), ("dea_can_red", -9, -7), ("p6_wine_bottle", 4, 11), ("light_lamp_vintage_02", -6, 8)):
        q.prop(kind, a, c, 28, q.rng.uniform(0, 360), .9)


SWINGS = {(-288, -216): 205, (1208, -1144): 150}  # the trees with a tire swing, by their middle, and which way it hangs


def shade_tree(q):
    """A tree in a ring of painted stones, with a tire swing or a bench if there is room."""
    kind, deep, low, high = q.rng.choice((("foliage_tree_birch_med_green", 46, .72, .95), ("foliage_tree_spruce_norway_tall", 46, .8, 1.15), ("foliage_tree_birch_med_green", 46, .66, .9), ("foliage_tree_ponderosa_pine_tall", 46, .6, .82)))
    if hides_the_board(q.x, q.y):  # nothing with branches down to the ground, so you can read it past the trunk
        kind, deep, low, high = "foliage_tree_birch_med_green", 46, .85, .95
    swing = (q.x, q.y) in SWINGS
    if swing:  # it needs a bare trunk too
        kind, deep, low, high = "foliage_tree_birch_med_green", 46, .85, .95
    scale = q.rng.uniform(low, high)
    q.s.prop(kind, q.x, q.y, -deep * scale, q.rng.uniform(0, 360), scale, True)
    r = q.r - 5
    q.s.prism(on_ellipse(q.x, q.y, r, r, 14), "z", 0, 3, SOIL, True)
    for k, (a, c) in enumerate(q.ring(max(9, round(r / 3)), r - 2)):
        q.prop("boulder_rock_0" + str(1 + k % 5), a, c, 3, q.rng.uniform(0, 360), q.rng.uniform(.8, 1.05))
    for _ in range(9):
        t, d = q.rng.uniform(0, 2 * pi), q.rng.uniform(14, max(15, r - 7))
        q.prop(q.rng.choice(FLOWERS + GRASSES[:2]), d * cos(t), d * sin(t), 2, q.rng.uniform(0, 360), q.rng.uniform(.4, .66), False)
    if swing:  # a tire on a rope, close enough to the trunk that nobody walks into it
        way = SWINGS[q.x, q.y] * pi / 180
        c, d = cos(way), sin(way)
        q.s.pole((q.x + 3 * c, q.y + 3 * d, 112), (q.x + 34 * c, q.y + 34 * d, 124), 2.2, "t7_wood_white_birch_worn")
        q.s.prop("dea_tire_swing", q.x + 17.4 * c, q.y + 17.4 * d, 0, SWINGS[q.x, q.y] + 90, 1)
        q.s.tube(q.x + 17.4 * c, q.y + 17.4 * d, 95, 118, .6, "t7_cloth_carpet_backing", 6)
    if q.r > 44:
        for k in range(6):  # a bench built right round the trunk
            a, b = q.ring(6, 30)[k], q.ring(6, 30)[(k + 1) % 6]
            c, d = q.ring(6, 19)[(k + 1) % 6], q.ring(6, 19)[k]
            q.s.prism([q.at(*v) for v in (a, b, c, d)], "z", 16, 18, PLANKS, True)
            q.s.tube(*q.at(a[0] * .92, a[1] * .92), 2, 16, 2, DARK_WOOD, 6, True)


def grill(q):
    """Half a barrel, three opinions and a bag of charcoal."""
    q.s.beam("x", (q.y, 30), q.x - 22, q.x + 22, 13, DARK, 16, True)
    for a in (-17, 17):
        for c in (-9, 9):
            q.s.pole((q.x + a, q.y + c * 1.4, 0), (q.x + a, q.y + c * .6, 24), 1.2, GREY, True)
    q.s.box((q.x + 24, q.y - 12, 28, q.x + 42, q.y + 12, 30), PLANKS, True)
    q.s.tube(q.x + 38, q.y, 0, 28, 1.4, GREY, 6, True)
    for kind, x, y, z in (("diner_table_ketchup", 28, 4, 30), ("diner_table_mustard", 33, -3, 30), ("dea_can_green", 37, 6, 30)):
        q.s.prop(kind, q.x + x, q.y + y, z, 0)
    q.s.prop("food_sack_short_burlap", q.x - 30, q.y + 12, 0, 40, .8, True)
    q.s.prop("water_cooler_box", q.x - 26, q.y - 22, 0, 20, 1.15, True)
    q.s.prop("dea_chair_green", q.x + 4, q.y - q.r + 14, 0, 80, .95, True)
    q.s.prop("dea_chair_white", q.x - 14, q.y + q.r - 14, 0, 280, .95, True)


def lounge(q):
    """The living room, outside, where it's cooler."""
    n = q.r
    q.plank(-n + 6, n - 6, -n + 10, n - 10, 0, .8, "dea_carpet_red")
    couch, turn, scale = q.rng.choice((("couch_modern_leather_dirty", 180, .8), ("couch_victorian_velvet_01_green_worn", 90, .86))) if n > 52 else ("patio_sofa_loveseat_grey_dirty", 90, 1)
    q.prop(couch, 0, -n + 26, .8, turn, scale)
    if n > 52:
        q.prop("coffee_table_round_wood_01_worn", 0, 9, .8, 0, .9)
        for kind, a, c in (("dea_can_red", -5, 11), ("debris_trash_food_box_02", 4, 6), ("dea_can_green", 8, 14)):
            q.prop(kind, a, c, 18.8, q.rng.uniform(0, 360))
    else:
        q.prop("dea_can_red", n - 12, 4, 0, 30)
        q.prop("dea_can_flat", -n + 14, 7, 0, 70)
    q.plank(-17, 17, n - 26, n - 8, 0, 16, OLD_PLANKS)
    q.plank(-14, 14, n - 25, n - 10, 16, 38, "t7_wood_panel_01")
    q.plank(-11, 6, n - 25.8, n - 25, 19, 35, "dea_glass_dark")
    for e in (-1, 1):
        q.s.pole((*q.at(e * 2, n - 17), 38), (*q.at(e * 15, n - 17), 58), .35, STEEL)
    q.prop("lamp_floor_01", -n + 14, -n + 22, .8, 0, .96)
    if n > 50:
        q.prop("recliner_leather", n - 20, 2, .8, 170, .84)
        q.prop("dea_lawn_chair", -n + 19, 5, .8, -6)
        q.prop("dea_cooler", n - 21, n - 20, .8, 214)


def rotary_line(q):
    """A clothes line that spins, when there's wind, and when somebody has a go on it."""
    q.s.tube(q.x, q.y, 0, 6, 9, CONCRETE, 10, True)
    q.s.tube(q.x, q.y, 6, 86, 1.8, STEEL, 8, True)
    arms, r = q.ring(4, q.r), q.r
    for a, c in arms:
        q.s.pole((q.x, q.y, 70), (*q.at(a, c), 84), .9, STEEL, True)
    for f in (.45, .72, .98):
        for k in range(4):
            (a, c), (b, d) = arms[k], arms[(k + 1) % 4]
            q.s.pole((*q.at(a * f, c * f), 72 + 12 * f), (*q.at(b * f, d * f), 72 + 12 * f), .25, WHITE)
    for k in range(4):
        (a, c), (b, d) = arms[k], arms[(k + 1) % 4]
        for j, item in enumerate(q.rng.sample(("tshirt", "sweater", "tank", "tshirt", "sheet"), 2)):
            f, t = .98 - .26 * j, .5
            q.prop(f"clothes_hanging_02_clothesline_{item}", (a + (b - a) * t) * f, (c + (d - c) * t) * f, 72 + 12 * f, 135 + 90 * k, .9 if item != "sheet" else .5, False)
    q.prop("cart_laundry" if q.r > 44 else "bucket_plastic_small_blue_dirty", 12, -12, 0, 40, .7 if q.r > 44 else 1.1)
    for _ in range(5):
        q.prop(GRASSES[0], q.rng.uniform(-14, 14), q.rng.uniform(-14, 14), 0, q.rng.uniform(0, 360), .5, False)


def sandbox(q):
    n = q.r - 6
    for a0, a1, c0, c1 in ((-n, n, -n, -n + 6), (-n, n, n - 6, n), (-n, -n + 6, -n, n), (n - 6, n, -n, n)):
        q.plank(a0, a1, c0, c1, 0, 11, PLANKS)
    q.plank(-n + 6, n - 6, -n + 6, n - 6, 0, 7, ("t7_rock_sand_crumbled_medium", 64))
    for k in range(3):  # a castle, mostly
        q.s.tube(*q.at(-10 + 12 * k, 8 - 5 * k), 7, 15 + 5 * k, 6.5 - k, ("t7_rock_sand_crumbled_medium", 64), 9, True)
    for kind, a, c, t, k in (("bucket_plastic_small_blue_dirty", 14, -12, (90, 40, 0), .8), ("ball_rubber_gym_01_small_red", -16, -14, 0, .6), ("dea_flamingo", 18, 14, 200, 1.05), ("dea_gnome", -18, 16, 300, 1.1), ("dea_chair_white", -n * .3, -n * .5, 60, .62)):
        q.prop(kind, a, c, 10 if "bucket" in kind else 11 if "ball" in kind else 6, t, k)
    q.s.tube(*q.at(n - 3, -n + 3), 0, 76, 1.2, WHITE, 6, True)
    q.prop("barrel_traffic_plastic_01", -n + 4, n - 4, 0, 0, .7)


def tire_garden(q):
    """Old tires, planted. The big one came off something that isn't missing it yet."""
    q.s.prism(on_ellipse(q.x, q.y, q.r - 5, q.r - 5, 16), "z", 0, 2.4, SOIL, True)
    big = min(1.9, q.r / 26)
    for z in (0, 1):
        q.prop("tire_rubber_worn", 0, 0, 4.4 * big + 7 * big * z, (90, 30 * z, 0), big)
    q.s.tube(q.x, q.y, 0, 13 * big, 8 * big, SOIL, 12, True)
    for _ in range(9):
        q.prop(q.rng.choice(FLOWERS), q.rng.uniform(-8, 8) * big, q.rng.uniform(-8, 8) * big, 12 * big, q.rng.uniform(0, 360), q.rng.uniform(.6, .9), False)
    for k, (a, c) in enumerate(q.ring(7 if q.r > 44 else 5, q.r - 15)):
        q.prop("tire_rubber_worn", a, c, 3.7, (90, 40 * k, 0), .84)
        q.s.tube(*q.at(a, c), 0, 6, 7, SOIL, 8, True)
        q.prop(FLOWERS[k % 3], a, c, 5, q.rng.uniform(0, 360), .55, False)
    q.s.tube(q.x, q.y, 13 * big, 74, .8, DARK_WOOD, 6)  # a windmill on a stick
    for k in range(6):
        t = 2 * pi * k / 6
        q.s.prism([(q.x + 1.2, 74 + 0), (q.x + 9 * cos(t), 74 + 9 * sin(t)), (q.x + 9 * cos(t + .6), 74 + 9 * sin(t + .6))], "y", q.y - 1.2, q.y - .8, own(("paint_red", "paint_cream", "paint_orange")[k % 3]))


def flower_boat(q):
    """It doesn't float. It does this."""
    scale = 2 * q.r / 186  # nose to stern, just inside the block
    q.prop("boat_small_01", 0, 0, -1, 0, scale)
    long, wide = 104 * scale, 17 * scale
    for _ in range(26):
        q.prop(q.rng.choice(FLOWERS), q.rng.uniform(-long / 2, long / 2), q.rng.uniform(-wide, wide), 20 * scale + q.rng.uniform(0, 4), q.rng.uniform(0, 360), q.rng.uniform(.5, .8), False)
    q.prop("dea_gnome", long * .42, 0, 30 * scale, 0, 1.4)
    q.prop("dea_buoy_orange", q.r * .6, -q.r * .4, lying(70, 1.1), (70, 30, 0), 1.1)
    q.prop("boat_life_preserver_dirty", -q.r * .54, q.r * .1, 14, (0, 90, 14), .9)
    for _ in range(9):
        t = q.rng.uniform(0, 2 * pi)
        q.prop(q.rng.choice(GRASSES[:3]), (q.r - 8) * cos(t), (q.r - 8) * sin(t), -1, q.rng.uniform(0, 360), q.rng.uniform(.5, .85), False)


def haystack(q):
    straw, n = ("mtl_p7_hay_bale_straw", 48), q.r - 4
    for z, m in ((0, 1.0), (18, .72), (36, .4)):
        k = max(1, round(2 * n * m / 38))
        for i in range(k):
            for j in range(max(1, round(2 * n * m / 21))):
                a, c = -n * m + 2 * n * m * (i + .5) / k, -n * m + 2 * n * m * (j + .5) / max(1, round(2 * n * m / 21))
                d = q.rng.uniform(-1.4, 1.4)
                q.plank(a - n * m / k + .5 + d, a + n * m / k - .5 + d, c - 10, c + 10, z, z + 17.5, straw)
    q.prop("hand_truck_vertical_dirty", n * .9, -n * .5, 0, 40, .95, False)
    for _ in range(10):
        t = q.rng.uniform(0, 2 * pi)
        q.prop(q.rng.choice(GRASSES), (q.r - 3) * cos(t), (q.r - 3) * sin(t), -1, q.rng.uniform(0, 360), q.rng.uniform(.5, .8), False)


def woodpile(q):
    for z, (rows, off) in enumerate(((3, 0), (2, 0), (1, 0))):
        for k in range(rows):
            for a in (-17, 17) if q.r > 36 else (0,):
                q.prop(q.rng.choice(("log_wood_pile_01", "log_wood_pile_02")), a, (k - (rows - 1) / 2) * 25 * min(1, q.r / 44), 19.5 * z, q.rng.choice((0, 180)), min(1, q.r / 42))
    q.prop("foliage_tree_ponderosa_pine_stump", q.r - 17, -q.r + 18, -4, 20, .62)
    q.prop("farm_tools_saw", q.r - 17, -q.r + 18, 15, 60, .9, False)
    q.prop("rolled_tarp_green", 0, 0, 57, 6, min(.7, q.r / 80))


def boulders(q):
    for k, (a, c) in enumerate(q.ring(5, q.r * .52)):
        q.prop("cai_rock_park_01", a, c, -32 * q.r / 56, 72 * k + 20, q.r / 78)
    q.prop("cai_rock_park_01", 0, 0, -10, 40, q.r / 58)
    q.prop("foliage_tree_spruce_norway_sapling", q.r * .3, q.r * .3, 0, 0, 2.2, False)
    for _ in range(12):
        t = q.rng.uniform(0, 2 * pi)
        q.prop(q.rng.choice(GRASSES), (q.r - 6) * cos(t), (q.r - 6) * sin(t), -1, q.rng.uniform(0, 360), q.rng.uniform(.6, 1), False)


def bag_heap(q):
    n = round(q.r * q.r / 62)
    for k in range(n):
        layer = 0 if k < n * .56 else 1 if k < n * .86 else 2
        t, d = q.rng.uniform(0, 2 * pi), (q.r - 11) * (1, .62, .3)[layer] * q.rng.random() ** .5
        q.prop(q.rng.choice(BAGS), d * cos(t), d * sin(t), (-1, 15, 30)[layer] + q.rng.uniform(-1, 3), (q.rng.uniform(-18, 18), q.rng.uniform(0, 360), q.rng.uniform(-18, 18)), q.rng.uniform(.88, 1.16))
    near = max(4, q.r - 34)
    for kind, z in (("?appliance", 12), ("?odd", 38), ("?bathroom", 30), ("?seat", 44)):
        if q.rng.random() < .6:
            q.prop(kind, q.rng.uniform(-near, near), q.rng.uniform(-near, near), z, (q.rng.uniform(-40, 40), q.rng.uniform(0, 360), q.rng.uniform(-40, 40)), .9)


def tire_tower(q):
    for k, (a, c) in enumerate([(0, 0)] + q.ring(5, max(27.5, q.r - 14.5))):  # a ring of stacks that just touch the middle one
        for z in range(11 if k == 0 else q.rng.randint(3, 7)):
            q.prop("tire_rubber_worn", a + q.rng.uniform(-1.4, 1.4), c + q.rng.uniform(-1.4, 1.4), 3.7 + 6.8 * z, (90, q.rng.uniform(0, 360), 0), 1.04)
    q.s.tube(q.x, q.y, 60, 104, .9, DARK_WOOD, 6)
    q.prop("dea_flamingo", 3, 0, 72, 30, 1.1)


def fridges(q):
    kinds = ["furniture_refrigerator_open_dirty", "furniture_refrigerator_closed_dirty", "stove_metal_used", "water_heater", "sin_bio_ice_cream_freezer"]
    q.rng.shuffle(kinds)
    for k, (a, c) in enumerate(q.ring(4 if q.r > 42 else 3, q.r - 25 if q.r > 42 else q.r - 21)):
        q.prop(kinds[k], a, c, 0, 360 * k / (4 if q.r > 42 else 3), .9)
    q.prop("tire_rubber_worn", 4, -3, 78 if q.r <= 42 else 40, (80, 20, 0), 1)
    for _ in range(7):
        t = q.rng.uniform(0, 2 * pi)
        q.prop(q.rng.choice(BAGS), (q.r - 12) * cos(t), (q.r - 12) * sin(t), -1, q.rng.uniform(0, 360), q.rng.uniform(.8, 1))


def barrels(q):
    colours = ("barrel_metal_55gal_blue", "barrel_metal_55gal_green_drk", "barrel_plastic_yellow", "drum_chemical_plastic_worn_55", "barrel_plastic_red", "barrel_vintage_wood_rusty")
    around = q.ring(6, q.r - 13) if q.r > 38 else q.ring(4, q.r - 13) if q.r > 28 else q.ring(3, 12.6)
    for k, (a, c) in enumerate(around + ([(0, 0)] if q.r > 38 else [])):
        q.prop(q.rng.choice(colours), a, c, 0, q.rng.uniform(0, 360), .95)
        if k == 2:
            q.prop(q.rng.choice(colours[:2]), a * .5, c * .5, 33, q.rng.uniform(0, 360), .95)
    if q.r > 38:
        q.prop("pallet_wood_damaged", q.r * .2, -q.r * .2, 36, (18, 40, 8), .8)


def trap_heap(q):
    n = max(1, round((q.r - 6) / 20))
    for z in range(4):
        for i in range(-n + 1, n):
            for j in range(-n + 1, n):
                if z < 2 or q.rng.random() < .6 - .2 * (z - 2):
                    q.prop("dea_lobster_trap", 36 * i * .9, 23 * j * 1.5, 15 * z, q.rng.choice((0, 180)) + q.rng.uniform(-6, 6))
    for k, (a, c) in enumerate(q.ring(7, q.r - 9)):
        q.prop(("dea_buoy_orange", "dea_buoy_green")[k % 2], a, c, lying(82, 1.05), (82, 50 * k, 0), 1.05, False)
    q.prop("fishing_nets_pile", 0, 0, 44, 30, .36)


def junk_heap(q):
    q.prop("debris_junkyard_scrap_pile_01", 0, 0, 0, q.rng.uniform(0, 360), q.r / 62)
    q.prop("debris_junkyard_scrap_pile_03", 4, -4, 14, q.rng.uniform(0, 360), q.r / 82)
    bag_heap(q)


ISLES = {"picnic": picnic, "spool": spool, "shade tree": shade_tree, "grill": grill, "lounge": lounge, "rotary line": rotary_line, "sandbox": sandbox, "tire garden": tire_garden, "flower boat": flower_boat, "haystack": haystack,
         "woodpile": woodpile, "boulders": boulders, "bag heap": bag_heap, "tire tower": tire_tower, "fridges": fridges, "barrels": barrels, "trap heap": trap_heap, "junk heap": junk_heap}

THEMES = {"patio": patio, "garden": garden, "bikes": bikes, "firewood": firewood, "crates": crates, "propane": propane, "toys": toys, "flamingos": flamingos, "planters": planters, "trash": trash, "tires": tires,
          "lumber": lumber, "appliances": appliances, "workshop": workshop, "weeds": weeds, "shrubs": shrubs, "ferns": ferns, "flowers": flowers, "hay": hay, "stumps": stumps, "rocks": rocks, "drums": drums,
          "scrap": scrap, "pipes": pipes, "carparts": carparts, "reeds": reeds, "traps": traps, "nets": nets, "driftpile": driftpile}
CLEAN = ("patio", "garden", "reeds", "weeds", "ferns", "rocks", "flowers")  # these bring their own ground, or none


def dress(s):
    rng = s.rng
    dusty = {"dump_zone", "still_zone", "lane_zone"}
    for y in L.YARDS:
        if y.back == "O":
            q = Isle(s, y)
            ISLES[y.theme](q)
            patch(s, DIRT_OVER, q.x, q.y, q.r * 1.7, .23)
            for k in range(round(q.r / 5)):
                a, c = q.ring(round(q.r / 5), q.r + rng.uniform(-3, 4))[k]
                if rng.random() < (.3 if y.wall in dusty else .8):
                    q.prop(rng.choice(GRASSES[:3]), a, c, -.6, rng.uniform(0, 360), rng.uniform(.34, .6), False)
            continue
        p = Plot(s, y)
        if y.theme not in CLEAN:  # worn earth under everything else
            x, yy = p.at(p.long / 2, p.deep / 2)
            for k in range(max(1, round(p.long / 70))):
                a, b = p.at((k + .5) * p.long / max(1, round(p.long / 70)), p.deep * .55)
                patch(s, DIRT_OVER, a, b, rng.uniform(40, 54), .24)
        special = SPECIAL.get((y.x1, y.y1))
        THEMES[y.theme](Plot(pretend(s), y) if special else p)
        if special:
            special(p)
        for _, u in p.spots(24 if y.wall not in dusty else 58, 5, .4):  # grass that nobody trims, along the front and ends
            p.prop(rng.choice(GRASSES[:3]), u, p.deep + rng.uniform(-4, 3), -.6, rng.uniform(0, 360), rng.uniform(.34, .62), False)

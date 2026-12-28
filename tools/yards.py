"""What fills the yards: the solid strips along walls and fences that tools/layout.py lays out.

Each theme is drawn from the wall outwards, with the tall things at the back. Nobody can walk into a yard, so these can be
as crowded as they like. tools/looks.py calls dress() once for the whole park.
"""
from math import cos, pi, sin

import layout as L
import mapfile as M
from looks import (CONCRETE, DARK, DARK_WOOD, DIRT_OVER, GREY, OLD_PLANKS, PLANKS, PLYWOOD, RUBBER, RUST, RUSTY, SOIL, WHITE, on_ellipse, own, patch)

BAGS = ("dea_bag_black", "dea_bag_slump", "dea_bag_black", "dea_bag_green", "dea_bag_slump", "trash_bag_large_02_green", "trash_bag_large_03_green")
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
        p.prop(rng.choice(BAGS), min(max(u + rng.uniform(-r, r), 10), p.long - 10), min(max(v + rng.uniform(-r, r) * .6, 9), p.deep - 9), z, (rng.uniform(-16, 16), rng.uniform(0, 360), rng.uniform(-16, 16)), rng.uniform(.78, 1.1))


def litter(p, n):
    rng = p.rng
    for _ in range(n):
        kind = rng.choice(("dea_can_red", "dea_can_green", "dea_can_flat", "dea_bean_tin", "debris_trash_food_box_01", "debris_trash_paper_06", "debris_trash_snack_bag_07", "debris_trash_cup_red_01", "bottle_plastic_16oz_crushed_clear", "bottle_plastic_2litre_crushed_green"))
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
    p.prop("toolbox_handheld_small_red", rng.uniform(14, p.long - 14), p.deep - 9, 0, rng.uniform(0, 360), 1)
    p.prop("tire_rubber_worn", rng.uniform(16, p.long - 16), p.deep - 12, 3.4, (90, 0, 0), .8)
    p.prop("farm_tools_wrench", rng.uniform(16, p.long - 16), p.deep - 6, .4, 60, 1, False)


def firewood(p):
    rng, back = p.rng, 15
    for k, u in p.spots(33, 18, .03):
        for z in range(2 if p.deep < 34 else 3):
            p.prop(rng.choice(("log_wood_pile_01", "log_wood_pile_02")), u + rng.uniform(-3, 3), back + rng.uniform(-1, 1), z * 19.5, rng.choice((0, 180)), 1)
    top = (2 if p.deep < 34 else 3) * 19.5 + 3
    for k in range(max(1, round(p.long / 90))):
        p.prop("corrugated_sheet_metal_rust_06", (k + .5) * p.long / max(1, round(p.long / 90)), min(back, p.deep / 2), top + 1, (0, 90, 84), min(1, p.long / 92, p.deep / 50))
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


def trash(p):
    rng = p.rng
    for k, u in p.spots(46, 22):
        if k % 3 == 0:  # dented metal cans, one with its lid off
            for du in (-11, 11):
                if 10 < u + du < p.long - 10:
                    p.tube(u + du, 12, 0, 29, 9.6, GREY, 14)
                    p.tube(u + du, 12, 29, 31.6, 10.6, GREY, 14)
                    p.tube(u + du, 12, 31.6, 33.4, 2.4, DARK, 8)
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
    for z in range(4 if p.deep > 28 else 3):
        for k in range(2 if p.deep < 34 else 3):
            p.prop("wood_plank_rustic01_2x12x96", p.long / 2 + rng.uniform(-10, 10), 9 + 12.5 * k, 3 + z * 4.4, (0, rng.uniform(-3, 3) + 90 - 90, 0), min(1.5, (p.long - 6) / 100))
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
        if kind == "washing_machine_dirty":
            p.prop(rng.choice(("microwave_oven_stainless_01", "box_cardboard_d_closed", "tire_rubber_worn")), u + wide / 2, min(room / 2, 20), 40 if room < 34 else 46, (90, 0, 0) if rng.random() < .2 else rng.uniform(0, 30), .8, False)
        u += wide + rng.uniform(1, 5)
    if p.deep > 34:
        bags(p, rng.uniform(20, p.long - 20), p.deep - 10, 2, 10, False)


def workshop(p):
    """Somebody is halfway through fixing something, and has been since spring."""
    rng, u = p.rng, min(p.long / 2, 40)
    if p.deep >= 32 and p.long > 74:
        p.prop("workbench_wood_rolling_shell", u, 16, 0, 0, .9)
        for kind, du in (("toolbox_handheld_small_blue", -16), ("farm_tools_saw", 2), ("farm_tools_wrench", 14), ("dea_can_green", 22)):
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
        odd = rng.choice(("tire", "bike", "pot", "chair", "rock"))
        u = rng.uniform(24, p.long - 24)
        if odd == "tire":
            p.prop("tire_rubber_worn", u, p.deep / 2, 10, (-24, rng.uniform(0, 360), 10))
        elif odd == "bike":
            p.prop("bicycle_blue_dirty", u, p.deep / 2, 6, (0, 90, 74), .9)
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
    scale = p.rng.uniform(low, high)
    p.prop(kind, u, min(12, p.deep * .4), -deep * scale, p.rng.uniform(0, 360), scale)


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
                p.prop("barrel_metal_55gal_blue", min(u, p.long - 34), p.deep - 13, 11.4, (90, 90, 0), .94)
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
        p.prop(kind, rng.uniform(18, p.long - 18), rng.uniform(12, p.deep - 13), rng.uniform(4, 26), (rng.uniform(-30, 30), rng.uniform(0, 360), rng.uniform(-30, 30)), rng.uniform(.5, .72))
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
        p.prop("spool_wire_metal_cable_01_blue", p.long / 2, p.deep / 2, 34, rng.uniform(0, 360), .62)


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
        p.prop(rng.choice(("dea_buoy_orange", "dea_buoy_green")), rng.uniform(10, p.long - 10), p.deep - 6, 3.4, (84, rng.uniform(0, 360), 0), 1, False)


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
    p.prop("fishing_nets_pile", p.long / 2, p.deep / 2 + 2, 0, rng.uniform(-20, 20), min(.4, p.deep / 116))


def driftpile(p):
    rng = p.rng
    for k in range(4):
        p.prop("log_wood_01", p.long / 2 + rng.uniform(-8, 8), 10 + 7 * k if 10 + 7 * k < p.deep - 7 else p.deep / 2, 0 if k < 3 else 13, (rng.uniform(-3, 3), rng.uniform(-6, 6), rng.uniform(0, 360)), min(.92, (p.long - 6) / 200))
    for _, u in p.spots(30, 12):
        p.prop(rng.choice(GRASSES), u, rng.uniform(5, p.deep - 5), -1, rng.uniform(0, 360), rng.uniform(.6, 1), False)
    p.prop("dea_buoy_orange", rng.uniform(14, p.long - 14), p.deep - 8, 4, (80, 40, 0), 1, False)


THEMES = {"patio": patio, "garden": garden, "bikes": bikes, "firewood": firewood, "crates": crates, "propane": propane, "toys": toys, "flamingos": flamingos, "planters": planters, "trash": trash, "tires": tires,
          "lumber": lumber, "appliances": appliances, "workshop": workshop, "weeds": weeds, "shrubs": shrubs, "ferns": ferns, "flowers": flowers, "hay": hay, "stumps": stumps, "rocks": rocks, "drums": drums,
          "scrap": scrap, "pipes": pipes, "carparts": carparts, "reeds": reeds, "traps": traps, "nets": nets, "driftpile": driftpile}
CLEAN = ("patio", "garden", "reeds", "weeds", "ferns", "rocks", "flowers")  # these bring their own ground, or none


def dress(s):
    rng = s.rng
    dusty = {"dump_zone", "still_zone", "lane_zone"}
    for y in L.YARDS:
        p = Plot(s, y)
        if y.theme not in CLEAN:  # worn earth under everything else
            x, yy = p.at(p.long / 2, p.deep / 2)
            for k in range(max(1, round(p.long / 70))):
                a, b = p.at((k + .5) * p.long / max(1, round(p.long / 70)), p.deep * .55)
                patch(s, DIRT_OVER, a, b, rng.uniform(40, 54), .24)
        THEMES[y.theme](p)
        for _, u in p.spots(24 if y.wall not in dusty else 58, 5, .4):  # grass that nobody trims, along the front and ends
            p.prop(rng.choice(GRASSES[:3]), u, p.deep + rng.uniform(-4, 3), -.6, rng.uniform(0, 360), rng.uniform(.34, .62), False)

"""The big things to run round and the ones in your way: the garbage mountain, stacked cars, the sleeper, half a house, a fallen
spruce, the resort, the Back Forty and what stands by the lake. All of it is our own design, with its own names and signs,
and a good deal of the junk in it is Treyarch's.

Everything here sits inside invisible blocks from tools/layout.py, so it can be as detailed as it likes without changing how the map plays.
"""
import random
from math import atan2, cos, degrees, hypot, pi, radians, sin

import layout as L
import mapfile as M
import models
from clutter import decal, soft
from looks import (CONCRETE, DARK, DARK_WOOD, DIRT_OVER, GREY, OLD_PLANKS, PLANKS, PLYWOOD, POOL, RUBBER, RUST, RUSTY, SHINGLES, SOIL, WHITE, Local, Wall, hull, on_ellipse, own, patch, turned)
from places import BRASS, CANVAS, GLOW, ROPE, STEEL, bunting, gable, lamp, post_sign, string_lights, wire
from yards import BAGS, FLOWERS, GRASSES

COPPER = "t7_metal_bare_chrome_brushed_2_yellow"
SCRAP = ("debris_junkyard_scrap_bit_01", "debris_junkyard_scrap_bit_02", "debris_junkyard_scrap_bit_03", "debris_junkyard_scrap_bit_06", "debris_junkyard_scrap_bit_08", "debris_junkyard_scrap_bit_09", "debris_junkyard_scrap_bit_12")
BURNT = "veh_t7_civ_truck_pickup_dead", "veh_t7_civ_sedan_midsize_dead_black"  # Treyarch's own burnt-out wrecks: a pickup, 71 high, and a car, 52 high
WRECKS = ("dea_sedan_wreck", BURNT[0], BURNT[1], BURNT[0], "dea_sedan_rust", "dea_wagon_tan", "dea_hatch_red", "dea_hatch_yellow", "dea_sedan_blue", "dea_pickup_rust")


def effect(s, name, x, y, z, turn=0):
    """One of Treyarch's looping effects, set up the way their own maps do it."""
    pitch, yaw, roll = turn if isinstance(turn, tuple) else (0, turn, 0)
    s.things.append(M.entity(s.name("effect"), {"classname": "fx", "angles": f"{pitch:g} {yaw:g} {roll:g}", "delay": -s.rng.randrange(100, 30000), "fxdef": name, "fxstate1": 1, "fxstate2": 1, "fxstate3": 1, "fxstate4": 1,
                                                "origin": f"{x:g} {y:g} {z:g}", "primaryLightFraction": 1, "timescale": 1}))


def on_car(name, x, y, turn):
    """Two functions for putting things on one of our cars: where a spot on it is on the map, and how high the car is there. A spot
    is a forward along the car and c to its left, the way the model is made."""
    faces = [corners for _, _, corners, _, _ in models.Ready(name).tris]
    c0, s0 = cos(radians(turn)), sin(radians(turn))

    def top(a, c):
        best = 0
        for (ax, ay, az), (bx, by, bz), (cx, cy, cz) in faces:
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) > 1e-6:
                u, v = ((by - cy) * (a - cx) + (cx - bx) * (c - cy)) / d, ((cy - ay) * (a - cx) + (ax - cx) * (c - cy)) / d
                if u >= 0 and v >= 0 and u + v <= 1:
                    best = max(best, u * az + v * bz + (1 - u - v) * cz)
        return best
    return lambda a, c: (x + a * c0 - c * s0, y + a * s0 + c * c0), top


def spoiler(s, x, y, turn):
    """The black coupe's spoiler is a hockey stick. It's a left."""
    at, top = on_car("coupe_mean", x, y, turn)
    s.prop("dea_stick", *at(STICK, 0), min(top(STICK, c) for c in (-19, 19)), turn, 1, False)


def lived_in(s, x, y, turn):
    """What you keep on a car when you live in it: a mattress on the roof, breakfast on the hood, a radio on the trunk, and a
    doormat where the door was."""
    at, top = on_car("duchess", x, y, turn)

    def put(kind, a, c, way=0, size=1.0, up=0.0):
        s.prop(kind, *at(a, c), top(a, c) + up, turn + way, size, False)
    put("mattress_cloth_queen_folded", *ON_ROOF, 90, .78)
    put("zm_der_radio_receiver", *ON_TRUNK, 172, .9)
    put("cup_coffee_mug_01", ON_HOOD[0], ON_HOOD[1], 40, 1.1)
    put("dea_dog_bowl", ON_HOOD[0] + 9, ON_HOOD[1] + 11, 0, .8)
    s.prop("3arc_park_doormat", *at(*DOORMAT), 1, turn + 90, .8, False)
    s.prop("boots_safehouse_01", *at(DOORMAT[0] - 24, DOORMAT[1] + 13), 0, turn + 200, .8, False)


ON_ROOF, ON_TRUNK, ON_HOOD, DOORMAT = (-14, 0), (-84, 8), (66, 14), (14, -52)  # on the car somebody lives in: how far forward, and how far to its left
STICK = -87  # and on the black coupe
ON_CARS = {"duchess": lived_in, "coupe_mean": spoiler}


def tilt(s, wide=30):
    return s.rng.uniform(-wide, wide), s.rng.uniform(0, 360), s.rng.uniform(-wide, wide)


# --- The Dump -----------------------------------------------------------------------------

def height_of(b, x, y):
    """How high the garbage is piled at this spot. Two peaks and a saddle, steep at the edges, and lumpy all over."""
    u, v = (x - (b.x1 + b.x2) / 2) / ((b.x2 - b.x1) / 2), (y - (b.y1 + b.y2) / 2) / ((b.y2 - b.y1) / 2)
    edge = 1 - (abs(u) ** 3.2 + abs(v) ** 3.2) ** (1 / 3.2)
    if edge <= 0:
        return 0
    top = max(236 * (1 - .92 * hypot((u + .34) / 1.05, (v - .06) / 1.0)), 186 * (1 - .95 * hypot((u - .46) / .8, (v + .12) / .95)), 62)
    return min(1, edge * 3.0) ** .72 * top * (1 + .10 * sin(x / 31 + 1.3) * cos(y / 27) + .06 * sin(x / 13 - y / 17))


# What the garbage mountain is dealt besides the usual, one of each before any comes round again
BIG = ("stove_metal_used", "piano_vintage_wood_worn", "water_heater_tank", "dea_old_tv", "sink_ceramic_old_01", "stove_gas_range_01", "dresser_wood_vintage_tall_02", "toilet_bathroom_open", "cart_laundry", "file_cab_metal_02_rusty",
       "fan_floor_01", "spool_wire_metal_01", "dresser_wood_vintage_short_02", "dea_old_tv", "sink_kitchen_stainless_modern_01", "drum_chemical_plastic_worn_55")
SOFT = ("dea_sofa_brown", "chair_highback_velvet_worn", "sofa_leather_loveseat_studded", "mattress_cloth_queen", "chair_dining_french_worn", "couch_victorian_velvet_01_purple_worn", "chair_office_modern_worn", "trophy_taxidermy_wildcat", "gramophone",
        "furniture_couch_small", "bed_boxspring_queen_02", "cai_birdcage_wood_ornate_wood_large", "chair_highback_velvet_worn", "wire_spool_lrg")
METAL = ("debris_junkyard_scrap_bit_04", "debris_metal_beam_01", "debris_junkyard_scrap_bit_10", "debris_metal_pipe_03", "debris_junkyard_scrap_bit_05", "debris_metal_strip_01", "debris_metal_scrap_05", "debris_junkyard_scrap_bit_07", "debris_metal_pipe_01",
         "debris_junkyard_scrap_bit_11", "debris_metal_beam_03", "debris_metal_strip_02")
CARTS = ("bucket_janitor_plastic_rolling", "trophy_taxidermy_boarhead", "fan_electric_floor", "cart_janitor_plastic", "mannequin_bust_vintage_01", "dolly_moving_metal", "cai_birdcage_wood_ornate_wood_small", "light_lamp_vintage_02", "phone_vintage_wood_01", "rolled_tarp")
WOOD = ("pallet_wood_destroyed", "debris_wood_plank_old_96_splintered", "debris_wood_board_cluster_02", "corrugated_sheet_metal_rust_dmg_01", "debris_wood_board_cluster_04", "rebar_bundle", "corrugated_sheet_metal_rust_dmg_05")
SMALL = ("box_cardboard_a_open02", "backpack_canvas_damaged", "newspaper_vintage_folded_stack_tied", "luggage_hardshell_handle_down_red", "bag_duffel_military", "box_cardboard_d_open01", "bag_sleeping_packed_01", "luggage_soft_large_roller_blue", "cable_electric_pile_01", "file_cab_metal_02_drawer_01_rusty")
AMONG = ("box_cardboard_b_open02", "trash_bag_small_01_white", "debris_clothing_tshirts_01", "crate_milk_plastic_red", "trash_bag_large_empty_green", "luggage_soft_large_roller_blue", "debris_clothing_piles_01", "trash_bag_small_02_blue", "box_cardboard_d_open02", "bag_duffel_military",
         "tire_rubber_worn", "newspaper_vintage_folded_stack_tied", "trash_bag_small_03_white", "backpack_canvas_damaged", "debris_trash_paperbag_01", "bed_pillow_barrack", "trash_bag_small_04_blue", "box_cardboard_a_open02")


def mountain(s, b):
    """Forty years of garbage. It is built up in layers: earth, then wrecked cars, then big scrap, then hundreds of bags and all the small stuff."""
    rng, mx, my = s.rng, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    up = lambda x, y: height_of(b, x, y)
    # The mound itself, as a skin of trodden dirt and rubbish
    # It runs in rings, from the middle out to a foot that goes into the ground, so it has no edge
    def spot(r, t):
        c, d = cos(t), sin(t)
        q = r / (abs(c) ** 3.2 + abs(d) ** 3.2) ** (1 / 3.2)
        return mx + (b.x2 - b.x1) / 2 * q * c, my + (b.y2 - b.y1) / 2 * q * d
    rings, half = [.004, .1, .2, .3, .4, .5, .6, .7, .78, .85, .905, .945, .97, .985, 1], 20
    for side in (0, 1):
        rows = [[(x, y, up(x, y) * .86 - 7 if r < 1 else -9, 255, x, -y) for x, y in (spot(r, pi * (side + k / half)) for k in range(half + 1))] for r in rings]
        s.sheet(SOIL, rows)
        s.sheet("t7_decal_grunge_trash_01_blend", [[(x, y, z + .7, 0 if r > .96 else 235, x, -y) for x, y, z, *_ in row] for r, row in zip(rings, rows)])
    luck = random.Random("the foot of the mountain")  # so none of this moves anything else in the park
    for k in range(26):  # where it slides down onto the road: earth, and whatever came with it
        x, y = spot(luck.uniform(.95, 1.0), 2 * pi * (k + luck.uniform(-.3, .3)) / 26)
        s.prop("debris_asphalt_and_dirt_pile_dark", x, y, luck.uniform(-7, -3), luck.uniform(0, 360), luck.uniform(.7, 1.15))
    for k in range(34):
        x, y = spot(luck.uniform(1.0, 1.2), 2 * pi * (k + luck.uniform(-.4, .4)) / 34)
        s.prop(f"debris_newspaper_0{luck.randint(1, 8)}" if k % 3 == 0 else ("debris_trash_paper_06", "debris_trash_food_box_01")[k % 2], x, y, .5, luck.uniform(0, 360), luck.uniform(.7, 1) if k % 3 == 0 else 1)
    # Bare, black earth all round the foot of it, thinning out where people walk
    wide, deep = (b.x2 - b.x1) / 2, (b.y2 - b.y1) / 2
    for texture, reach, z, most in ((DIRT_OVER, 74, 1.1, 250), ("t7_decal_grunge_trash_01_blend", 46, 1.25, 210)):
        across = [-1 + 2 * k / 30 for k in range(31)], [-1 + 2 * k / 22 for k in range(23)]
        fade = lambda x, y: max(0, min(1, 1 - (max(abs(x) - wide, abs(y) - deep, 0) + rng.uniform(-9, 5)) / reach * 1.25))
        s.sheet(texture, [[(mx + u * (wide + reach), my + v * (deep + reach), z, 0 if abs(u) == 1 or abs(v) == 1 else most * fade(u * (wide + reach), v * (deep + reach)), mx + u * (wide + reach), -(my + v * (deep + reach))) for v in across[1]] for u in across[0]])
    for inset, low, high in ((34, 0, 40), (88, 40, 92), (134, 92, 128)):  # something solid inside, so bullets stop
        ring = [(mx + ((b.x2 - b.x1) / 2 - inset) * cos(t) - (30 if low else 0), my + ((b.y2 - b.y1) / 2 - inset) * sin(t)) for t in (2 * pi * k / 12 for k in range(12))]
        s.prism(ring, "z", low, high * .8, SOIL, True)

    def lay(kind, x, y, sink, turn, scale=1.0, solid=True):
        s.prop(kind, x, y, max(0, up(x, y) * .86 - 7) - sink, turn, scale, solid)

    def inside(x, y, long, wide, yaw):
        """The nearest place where something this big stays over the garbage, whichever way it is turned."""
        c, d = abs(cos(radians(yaw))), abs(sin(radians(yaw)))
        hx, hy = long / 2 * c + wide / 2 * d + 2, long / 2 * d + wide / 2 * c + 2
        return min(max(x, b.x1 + hx), b.x2 - hx), min(max(y, b.y1 + hy), b.y2 - hy)

    def slope(x, y):
        """Which way is downhill, and how steep it is."""
        gx, gy = (up(x + 14, y) - up(x - 14, y)) / 28, (up(x, y + 14) - up(x, y - 14)) / 28
        return degrees(atan2(-gy, -gx)), min(38, degrees(atan2(hypot(gx, gy), 1)))
    # Wrecks poking out at every angle: some whole, some flattened, two on their noses
    cars = [(-280, -100, 0, 6), (-170, 118, 4, 2), (30, -128, 5, 8), (226, -96, 8, 0), (284, 74, 1, 4), (112, 124, 6, 6), (-310, 60, 9, 2), (-60, 20, 2, -4), (-138, -60, 7, 0), (166, 10, 3, 2), (-30, 122, 0, 6), (320, -30, 4, 3)]
    for k, (dx, dy, car, sink) in enumerate(cars):
        x, y = mx + dx, my + dy
        way, steep = slope(x, y)
        yaw, roll = way + (90 if k % 4 == 1 else rng.uniform(-24, 24)), rng.uniform(-13, 13)
        x, y = inside(x, y, 210, 82, yaw)
        lay(WRECKS[car], x, y, 2 + sink + (22 if WRECKS[car] in BURNT else 0), (steep * .8 * (1 if k % 3 else .4), yaw, roll + (steep * .7 if k % 4 == 1 else 0)), 1)
    lay("dea_hatch_red", mx - 88, my - 4, 40, (-68, 24, 8), 1)
    lay("dea_boat_green", mx + 116, my - 34, 6, (14, 206, -12), .92)
    for dx, dy, kind, sink in ((-198, 20, "02", 10), (-60, 86, "02", 12), (84, -62, "02", 10), (212, 0, "02", 14), (-20, -90, "03", 8), (150, 92, "01", 4), (-250, -20, "01", 6), (-110, -128, "03", 8), (270, -40, "03", 8), (40, 60, "02", 12)):
        x, y = mx + dx, my + dy
        way, steep = slope(x, y)
        x, y = inside(x, y, 210 if kind == "02" else 118, 126, way)
        lay(f"debris_junkyard_scrap_pile_{kind}", x, y, sink, (steep * .7, way, rng.uniform(-9, 9)), rng.uniform(.86, 1))

    def scatter(count, kinds, low, high, sink, wide, scale, solid=True, more=(), every=2):
        """Drop things on the slope. low and high are how far out from the middle, from 0 to 1. Every second one, or third or
        so on, is the next thing from more instead."""
        for k in range(count):
            t, r = rng.uniform(0, 2 * pi), rng.uniform(low, high)
            q = 1 / max(1e-6, (abs(cos(t)) ** 3.2 + abs(sin(t)) ** 3.2) ** (1 / 3.2))
            x, y = mx + ((b.x2 - b.x1) / 2 - 17) * r * q * cos(t), my + ((b.y2 - b.y1) / 2 - 17) * r * q * sin(t)
            way, steep = slope(x, y)
            kind = rng.choice(kinds)
            kind = more[k // every % len(more)] if more and k % every == every - 1 else kind
            lay(kind, x, y, rng.uniform(*sink), (steep * .55 + rng.uniform(-wide, wide), rng.uniform(0, 360) if wide > 12 else way + rng.uniform(-60, 60), rng.uniform(-wide, wide)), rng.uniform(*scale), solid)
    scatter(32, ("furniture_refrigerator_open_dirty", "washing_machine_dirty", "bathtub_clawfoot_01", "washer_metal_combo", "water_heater", "sin_bio_ice_cream_freezer", "furniture_refrigerator_closed_dirty", "inf_toilet_vintage_bowl", "refrigerator_mini_01"), .30, .84, (4, 16), 40, (.88, 1), more=BIG)
    scatter(27, ("couch_modern_leather_dirty", "sofa_leather_chair_brown_dirty", "recliner_leather", "chair_wing_back", "chair_wing_back_red", "bed_mattress_barrack", "mattress_cloth_queen_folded", "patio_sofa_loveseat_grey_dirty", "desk_metal_old_01_body_rusty", "bookcase_wood_3_shelves"), .25, .80, (3, 12), 34, (.9, 1), more=SOFT)
    scatter(9, ("dea_mattress_stripe", "dea_mattress_plain", "dea_mattress_flower"), .3, .92, (-1, 3), 20, (1, 1))
    scatter(56, SCRAP, .1, .82, (0, 12), 40, (.6, 1), more=METAL)
    scatter(74, ("tire_rubber_worn",), .15, .97, (-3, 3), 60, (.9, 1.15), more=("tire_rubber_worn_large", "veh_t7_civ_truck_med_wheel_back_attch_dead"), every=6)
    scatter(20, ("shopping_cart_aluminum", "bicycle_blue_dirty", "bicycle_red_dirty", "wheel_barrow_street_vendor", "dea_lobster_trap", "stepladder_lrg_closed", "shopping_cart_plastic", "ac_unit_metal_med"), .3, .95, (0, 8), 50, (.85, 1), False, CARTS)
    scatter(26, ("barrel_metal_55gal_blue", "barrel_plastic_crushed_blue", "barrel_plastic_crushed", "barrel_metal_55gal_green_drk", "barrel_plastic_crushed_yellow", "barrel_keg_beer_metal_rusty"), .2, .95, (0, 10), 55, (.9, 1), more=("drum_chemical_plastic_worn_55", "barrel_vintage_wood_rusty"), every=3)
    scatter(40, ("debris_wood_board_cluster_01", "debris_wood_board_2x8x128", "corrugated_sheet_metal_rust_04", "debris_wood_board_cluster_03", "wood_plank_rustic01_2x12x96", "pallet_wood_damaged", "corrugated_sheet_metal_rust_02"), .1, .95, (-4, 4), 34, (.7, 1), False, WOOD)
    scatter(24, ("box_cardboard_a_open01", "box_cardboard_b_open02", "debris_cardboard_flat_05", "debris_cardboard_flat_03", "debris_clothing_piles_01", "chair_folding", "dea_chair_white", "microwave_oven_stainless_01"), .2, .97, (-1, 4), 40, (.8, 1), False, SMALL)
    # Bags: a deep skirt round the foot, then more wherever they rolled to
    scatter(232, BAGS, .90, 1.0, (0, 3), 14, (.9, 1.18), more=AMONG, every=5)
    scatter(116, BAGS, .78, .94, (-15, -9), 18, (.9, 1.16), more=AMONG[::-1], every=7)
    scatter(178, BAGS, .30, .90, (-6, 0), 22, (.84, 1.12), more=AMONG[5:], every=6)
    scatter(46, ("trash_bag_small_01_white", "trash_bag_small_02_white"), .5, 1.0, (-3, 1), 24, (.8, 1.1), False)
    scatter(80, ("dea_can_red", "dea_can_flat", "dea_bean_tin", "debris_trash_paper_06", "debris_trash_food_box_02", "debris_trash_detergent", "bottle_plastic_2litre_crushed_green"), .7, 1.0, (-2, -1), 30, (1, 1.3), False)
    # On the tallest peak, somebody's favourite chair with a view of the whole park
    x, y = mx - 108, my + 12
    z = up(x, y) * .86 - 7
    s.prop("pallet_wood_damaged", x, y, z + 1, 12, 1.2, True)
    s.prop("recliner_leather", x, y, z + 6, 250, 1, True)
    s.prop("cai_umbrella_large_solid_closed_01", x + 30, y + 14, z - 4, (5, 40, 4), 1.1, True)
    s.prop("water_cooler_box_dirty", x - 26, y - 12, z + 4, 30, 1.1, True)
    s.prop("dea_can_red", x - 24, y - 8, z + 21, 0)
    s.prop("lamp_floor_01", x + 4, y + 32, z + 2, 0, 1, True)
    s.prop("dea_flamingo", x + 44, y - 22, z - 6, 200, 1.1)
    for name, dx, dy, dz in (("animals/fx_bio_fly_multicolor_200x200", -140, -110, 60), ("animals/fx_bio_fly_multicolor_200x200", 170, 100, 50), ("animals/fx_bio_fly_dark_100x100", 40, -150, 40), ("smoke/fx_smk_ground_rubble_thick_50x50", 210, 40, 96),
                             ("debris/fx_debris_paper_ground_rattle", -250, -150, 10), ("steam/fx_steam_sm_leak_spire", -40, 96, 100)):
        effect(s, name, mx + dx, my + dy, up(mx + dx, my + dy) * .6 + dz * .4)
    effect(s, "animals/fx_bio_birds_flock", mx, my, 420)
    for k in range(16):  # the ground round it is black with whatever leaks out
        t = 2 * pi * k / 16
        soft(s, "t7_decal_grunge_trash_01_blend" if k % 2 else DIRT_OVER, mx + 356 * cos(t), my + 224 * sin(t), rng.uniform(58, 88), .34, 215)


def carstack(s, b):
    """Dead cars, stacked crosswise until somebody ran out of forklift."""
    rng, mx, my = s.rng, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    along = 0 if b.x2 - b.x1 > b.y2 - b.y1 else 90
    under = [(BURNT[0], 57), (BURNT[1], 40), (BURNT[0], 57)]  # each one, and how high the next car sits on it
    rng.shuffle(under)
    z = 0
    for k, (car, high) in enumerate(under[:2]):
        x, y, way = mx + rng.uniform(-3, 3), my + rng.uniform(-3, 3), along + rng.choice((0, 180)) + rng.uniform(-3, 3)
        if k == 0:
            s.prop(car, x, y, -5, way, 1, True)  # on its axles
            z = high - 5
        else:  # torn sheet metal, caught between the two
            s.prop("debris_junkyard_scrap_bit_06", x, y, z + 2, (4, way + 90, 6), .9)
    # The one on top still has its paint, and hangs over the end
    top = rng.choice(("dea_sedan_wreck", "dea_hatch_yellow", "dea_wagon_tan", "dea_sedan_rust", "dea_hatch_red", "dea_sedan_blue"))
    s.prop(top, mx, my, z - 1, (rng.uniform(-7, 7), along + rng.choice((0, 180)) + rng.uniform(-9, 9), rng.uniform(-6, 6)), 1, True)
    p = Local(s, b)
    for a in (12, p.long - 12):
        for c in (10, p.wide - 10):
            for n in range(rng.randint(1, 3)):
                p.prop(rng.choice(BAGS), a + rng.uniform(-6, 6), c + rng.uniform(-4, 4), 14 * n - 1, tilt(s, 14), rng.uniform(.8, 1))
    for _ in range(5):
        p.prop("tire_rubber_worn", rng.uniform(16, p.long - 16), rng.choice((9, p.wide - 9)), 3.4, (90, 0, 0), .95)


def bags(s, b):
    """A bank of garbage bags, chest high in the middle, with the odd thing thrown on top."""
    p, rng = Local(s, b), s.rng
    n, w = p.long, p.wide
    if "nose" in b.name:  # one car tipped up on its nose against the sleeper's island
        s.prop("dea_sedan_wreck", *p.at(n * .5, w * .5), 16, (-9, 2, 4), 1, True)
        s.prop("dea_hatch_yellow", *p.at(n * .56, w * .52), 52, (12, 187, -7), 1, True)
    for layer, (z, share) in enumerate(((-1, 1.0), (15, .72), (29, .42))):
        for _ in range(round(n * w / 330 * share)):
            edge = 9 + layer * 9
            p.prop(rng.choice(BAGS), rng.uniform(edge, max(edge + 1, n - edge)), rng.uniform(min(edge, w / 2 - 1), max(w - edge, w / 2 + 1)), z + rng.uniform(-1.5, 2.5), tilt(s, 18), rng.uniform(.86, 1.14))
    for kind, z in (("?appliance", 6), ("?seat", 34), ("tire_rubber_worn", 36), ("?box", 30), ("?odd", 34), ("?bathroom", 22), ("?drum", 14)):
        if rng.random() < .62:
            p.prop(kind, rng.uniform(26, n - 26), w / 2 + rng.uniform(-w * .2, w * .2), z, tilt(s, 34), .92)
    effect(s, "animals/fx_bio_fly_dark_100x100", *p.at(n / 2, w / 2), 46)


def sleeper(s, b):
    """The Long Nap: the bed off the back of a long-haul truck, set down on ties and lived in ever since.
    It opens to the west, where the cab used to be. There is a plywood porch, an awning, a stove and a mailbox."""
    x1, y1, x2, y2 = b.x1 + 78, b.y1 + 6, b.x2 - 4, b.y2 - 6
    mid, rng, low = (y1 + y2) / 2, s.rng, 22
    cream, sea, tan = own("paint_cream"), own("paint_sea"), own("wall_peach")
    for x in (x1 + 6, (x1 + x2) / 2 - 5, x2 - 16):  # railway ties, two deep
        s.box((x, y1 - 4, 0, x + 11, y2 + 4, 11), DARK_WOOD, True)
        s.box((x - 2, y1 + 6, 11, x + 13, y1 + 17, 22), OLD_PLANKS, True)
        s.box((x - 2, y2 - 17, 11, x + 13, y2 - 6, 22), OLD_PLANKS, True)
    # Floor, sides and back: sea green up to the belt, cream above it, with an orange band between
    s.box((x1, y1, low, x2, y2, low + 5), DARK, True)
    for y0, y3 in ((y1, y1 + 3), (y2 - 3, y2)):
        s.box((x1, y0, low + 5, x2, y3, 60), sea, True)
        s.box((x1, y0, 60, x2, y3, 104), cream, True)
    s.box((x2 - 3, y1 + 3, low + 5, x2, y2 - 3, 60), sea, True)
    s.box((x2 - 3, y1 + 3, 60, x2, y2 - 3, 104), cream, True)
    for y0, y3 in ((y1 - .5, y1), (y2, y2 + .5)):
        s.box((x1, y0, 57, x2, y3, 63), own("paint_orange"))
        for k in range(9):  # rivets
            x = x1 + 6 + (x2 - x1 - 12) * k / 8
            s.box((x - .6, y0 - (.4 if y0 < mid else -.4), 98, x + .6, y3 - (.4 if y0 < mid else -.4), 99.2), STEEL)
    # A round-shouldered roof that sweeps up to a peak, the way they do it to cheat the wind
    sweep = [(x2, 104), (x2, 108), (x2 - 14, 121), (x2 - 44, 130), (x1 + 22, 127), (x1 + 3, 117), (x1, 104)]
    s.prism(sweep, "y", y1 + 2, y2 - 2, cream, True)
    s.prism([(x, z + .6) for x, z in sweep[1:-1]] + [(x1 + 3, 114), (x2 - 14, 116)], "y", mid - 9, mid + 9, own("paint_orange"))
    for y in (y1 + 14, y2 - 14):  # little marker lights along the brow
        s.box((x1 - .8, y - 3, 106, x1 + .8, y + 3, 109), own("paint_orange"))
    # A porthole each side, and a square hatch propped open on the south
    for y, away, x, z in ((y1, -1, x2 - 30, 82), (y2, 1, x1 + 27, 89)):  # the one on the north is next to the sign
        s.beam("y", (x, z), *sorted((y, y + away * 1.6)), 10.6, STEEL, 16)
        s.beam("y", (x, z), *sorted((y, y + away * 2.0)), 8.6, "dea_glass_dark", 16)
    # Inside: a bunk made up with a quilt, shelves, a lamp that's always on, and everything he owns
    s.box((x2 - 44, y1 + 3, low + 5, x2 - 3, y2 - 3, 44), OLD_PLANKS, True)
    s.prop("dea_mattress_flower", x2 - 24, mid, 44, 90, .92, True)
    s.prop("bed_pillow_barrack", x2 - 22, y2 - 19, 55, 20, .8, True)
    s.prop("sin_wool_blanket_flat_01_red", x2 - 24, mid - 8, 51.6, 4, .72)
    for face in (1, -1):
        s.sheet(own("curtain_blue"), [[(x1 + 1.5 + .9 * sin(k * 1.7), y1 + 3 + 26 * k / 8, z, 255, 26 * k / 8, -z) for z in (32, 66, 102)] for k in range(9)][::face])
    s.box((x1 + 14, y2 - 12, 66, x2 - 46, y2 - 3, 67.4), OLD_PLANKS)
    s.box((x1 + 14, y2 - 12, 84, x2 - 46, y2 - 3, 85.4), OLD_PLANKS)
    for kind, x, z in (("nt_2020_books_row03", x1 + 26, 67.4), ("food_jar_jam_lrg_01", x1 + 42, 67.4), ("dea_bean_tin", x1 + 50, 67.4), ("zm_der_handheld_radio", x1 + 20, 85.4), ("food_jar_pepper_01_closed", x1 + 34, 85.4), ("p6_bar_beer_glass", x1 + 46, 85.4)):
        s.prop(kind, x, y2 - 8, z, 270, .8)
    s.prop("light_lamp_vintage_02", x1 + 20, y1 + 12, 45, 30, 1)
    s.box((x1 + 11, y1 + 4, low + 5, x1 + 29, y1 + 20, 45), OLD_PLANKS, True)
    lamp(s, x1 + 22, mid, 88, 190, "1 0.72 0.42", 12.2)
    # The porch: plywood on milk crates, with an awning cut from a truck tarp
    px = b.x1 + 4
    s.box((px, y1 + 4, 13, x1, y2 - 4, 16), PLYWOOD, True)
    for x in (px + 9, px + 34, x1 - 14):
        for y in (y1 + 14, mid, y2 - 14):
            s.prop("crate_milk_plastic_" + rng.choice(("red", "green", "grey")), x, y, 0, rng.uniform(-6, 6), 1, True)
    s.box((px - 10, mid - 16, 0, px, mid + 16, 8), CONCRETE, True)
    for y in (y1 + 5, y2 - 7):
        s.pole((px + 3, y, 16), (px + 1, y, 92), 1.2, STEEL)
    n = 9
    for k in range(n):
        y0, y3 = y1 + 2 + (y2 - y1 - 4) * k / n, y1 + 2 + (y2 - y1 - 4) * (k + 1) / n
        s.prism([(x1, 106), (px - 5, 90), (px - 5, 91), (x1, 107.2)], "y", y0, y3, sea if k % 2 else cream, True)
    s.prop("recliner_leather", px + 22, y2 - 28, 16, 200, .86, True)
    s.prop("box_wood_01_lrg", px + 20, y1 + 24, 16, 20, .9, True)
    for kind, dx, dy in (("camp_fire_pit_kettle_large", 0, 0), ("dea_can_green", 9, 6), ("playing_cards_dealer_pile_04", -7, 5)):
        s.prop(kind, px + 20 + dx, y1 + 24 + dy, 32.4, 30)
    s.tube(x2 - 18, y2 - 12, 118, 150, 2.6, DARK, 8)  # stove pipe with a hat on it
    s.tube(x2 - 18, y2 - 12, 150, 153, 4.8, DARK, 8)
    effect(s, "smoke/fx_smk_barrel_30x30", x2 - 18, y2 - 12, 152)
    s.prop("civ_sat_dish", x2 - 40, y1 + 18, 124, 210, .5)
    string_lights(s, (px + 1, y1 + 5, 88), (px + 1, y2 - 6, 88), 6)
    w = Wall((x1, y1, x2, y2), "N")
    s.picture("sign_nap", w, w.long - 58, w.long - 8, 76.5, 76.5 + 50 * s.shape_of("sign_nap") / 100, .8)  # over the roof of the car beside it
    s.prop("nt_2020_mailbox", px + 2, y1 - 3, 0, 180, .8)
    s.prop("dea_flamingo", px + 12, y2 + 2, 0, 160, 1)


def high_rent(s):
    """What holds High Rent up: dead cars, railway ties and hope. Then the lattice under its stairs, and its sign."""
    b, up, rng = next(t for t in L.TRAILERS if t.name == "High Rent"), L.LIFT["High Rent"], s.rng
    mx, my = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    for dx in (-92, 0, 92):
        for z in (0, 1):  # a burnt-out car, and bent sheet metal on its roof to fill the gap
            x, y, way = mx + dx + rng.uniform(-3, 3), my + rng.uniform(-6, 6), 90 + rng.choice((0, 180)) + rng.uniform(-3, 3)
            s.prop(BURNT[1] if z == 0 else "debris_junkyard_scrap_bit_06", x, y, -1 if z == 0 else 44, way, 1 if z == 0 else .8, True)
    for x in range(b.x1 + 10, b.x2 - 10, 61):
        for y in (b.y1 + 8, b.y2 - 20):
            for z in range(5):  # stacks of ties, laid like a log cabin
                s.box((x - 1 + z % 2, y - z % 2 * 2, 12.6 * z, x + (13 if z % 2 else 25), y + (12 if z % 2 == 0 else 16), 12.6 * z + 12), DARK_WOOD if z % 2 else OLD_PLANKS, True)
    for y in (b.y1 + 4, b.y2 - 8):  # the steel rails it was towed in on
        s.box((b.x1, y, up - 6, b.x2, y + 4, up), RUSTY, True)
    for _ in range(16):
        s.prop(rng.choice(BAGS), rng.uniform(b.x1 + 14, b.x2 - 14), b.y2 - rng.uniform(4, 13), 0, tilt(s, 12), rng.uniform(.8, 1.05))
    for r in L.RAISED + L.STEPS:  # cross-boards down the open side of the landings and stairs
        if r.name.startswith("High Rent"):
            y = r.y2 + .2
            if r in L.RAISED:
                for k in range(5):
                    s.box((r.x1, y, 8 + 21 * k, r.x2, y + 1.6, 15 + 21 * k), OLD_PLANKS)
                for x in (r.x1, r.x2 - 6):
                    s.box((x, y, 0, x + 6, y + 2.4, r.height), DARK_WOOD)
            else:
                lo, hi = (r.x1, r.x2) if r.kind == "e" else (r.x2, r.x1)
                s.pole((lo, y + 1, 34), (hi, y + 1, r.height + 34), 1.7, DARK_WOOD)
                for k in range(6):
                    t = (k + .5) / 6
                    s.box((lo + (hi - lo) * t - 1.4, y, r.height * t - 2, lo + (hi - lo) * t + 1.4, y + 2, r.height * t + 35), PLANKS)


# How high Treyarch's three piles of scrap really are: spots on each one, as across, deep and up
PILES = {
    1: ((0, -31, 17), (30, -31, 37), (30, -16, 45), (-16, 0, 12), (0, 0, 22), (15, 0, 14), (30, 0, 38), (-31, 15, 40), (0, 15, 34), (15, 15, 42), (30, 15, 9), (-31, 31, 50)),
    2: ((-22, -53, 34), (-93, -34, 24), (-69, -34, 26), (-22, -34, 24), (26, -34, 21), (49, -34, 20), (-93, -16, 24), (-69, -16, 33), (-45, -16, 40), (-22, -16, 38), (2, -16, 35), (26, -16, 36), (49, -16, 43), (73, -16, 37), (-93, 3, 22),
        (-45, 3, 27), (-22, 3, 54), (2, 3, 42), (26, 3, 20), (49, 3, 39), (73, 3, 14), (97, 3, 14), (-69, 22, 33), (2, 22, 25), (26, 22, 36), (49, 22, 20), (73, 22, 22), (-45, 41, 17), (2, 41, 27), (26, 41, 14), (2, 59, 26)),
    3: ((0, -53, 13), (12, -36, 16), (0, -18, 36), (24, -18, 28), (0, -1, 29), (12, -1, 33), (24, -1, 15), (-25, 17, 57), (-12, 17, 31), (0, 17, 29), (12, 17, 22), (24, 17, 47), (36, 17, 36), (-25, 34, 23), (-12, 34, 23), (12, 34, 17), (24, 34, 55), (-12, 52, 18), (0, 52, 42)),
}


def backdrop(s):
    """Heaps outside the Dump's fence, so it looks as if it goes on for miles."""
    rng = s.rng
    fences = min(y1 for z in L.ZONES if z.key in ("dump_zone", "lane_zone") for _, y1, _, _ in z.ground) - 18, min(x1 for z in L.ZONES if z.key == "lane_zone" for x1, *_ in z.ground) - 18
    spots = [(-560, -3010, 1.0), (-300, -3040, 1.3), (-20, -3060, 1.5), (300, -3040, 1.2), (620, -3030, 1.4), (900, -3010, 1.0), (-900, -3010, .9), (-1300, -3040, 1.2), (-1700, -3010, 1.0), (-2190, -2700, 1.1), (-2200, -2300, 1.3), (-2190, -1990, .9)]

    piles = []

    def heap(kind, x, y, z, size, long, wide, loose=False):
        """Lay something roughly along the fence, and far enough back that none of it comes through. Loose things lie on the piles."""
        south, yaw = y < -2900, rng.uniform(-24, 24) + rng.choice((0, 180))
        half = (long / 2 * abs(sin(radians(yaw))) + wide / 2 * abs(cos(radians(yaw)))) * size + 9
        x, y = (x, min(y, fences[0] - half)) if south else (min(x, fences[1] - half), y)
        if loose:  # no higher than the scrap under it, or on the ground when there's none
            z = max(-1, min(z, max((up - 3 for px, py, up in piles if hypot(px - x, py - y) < 10), default=-1)))
        turn = rng.uniform(-14, 14), yaw + (0 if south else 90), rng.uniform(-14, 14)
        if "pile" in kind:
            piles.extend((x + px, y + py, z + up) for px, py, up in (turned(turn, [v * size for v in p]) for p in PILES[int(kind[-1])]))
        s.prop(kind, x, y, z, turn, size)
    for x, y, big in spots:
        piles.clear()
        for k in range(3):
            heap(f"debris_junkyard_scrap_pile_0{k % 3 + 1}", x + rng.uniform(-90, 90), y + rng.uniform(-34, 26), rng.uniform(-8, 34) * big, 1.25 * big, 214 if k == 1 else 122, 128)
        for k in range(2):
            heap(rng.choice(WRECKS), x + rng.uniform(-100, 100), y + rng.uniform(-30, 20), 22 + 40 * big * k, 1, 218, 92)
        for _ in range(16):
            heap(rng.choice(BAGS + ("tire_rubber_worn",)), x + rng.uniform(-110, 110), y + rng.uniform(-10, 60), rng.uniform(20, 78) * big, rng.uniform(.9, 1.3), 34, 34, True)


# --- The Back Forty -----------------------------------------------------------------------

def yardfence(s, b):
    """Pallets on end, with number plates, hub caps and whatever else had a hole in it."""
    p, rng = Local(s, b), s.rng
    n = max(1, round(p.long / 48))
    for k in range(n):
        a = p.long * (k + .5) / n
        size = min(1.05, (p.long / n - 3.5) / 40.2)  # it stands on its short end, between two posts
        p.prop("pallet_wood_damaged", a + 2, p.wide / 2 - 2.55 * size, 24 * size, (90, 90 + rng.uniform(-2, 2), 0), size)
        p.box(a - p.long / n / 2, a - p.long / n / 2 + 4, 4, p.wide - 4, 0, 62 + rng.uniform(-4, 8), DARK_WOOD)
    p.box(p.long - 4, p.long, 4, p.wide - 4, 0, 64, DARK_WOOD)
    p.box(0, p.long, 5, p.wide - 5, 52, 55, OLD_PLANKS)
    for side in ("S", "N"):
        w = Wall(b[1:5], side)
        for k in range(max(2, round(p.long / 38))):
            a, z = rng.uniform(10, p.long - 18), rng.uniform(16, 44)
            if s.free(w, a, a + 12, z, z + 8):
                s.claim(w, "plate", a, a + 12, z, z + 8)
                s.box(w.box(a, a + 12, z, z + 6, -5, -4), rng.choice((WHITE, own("paint_blue"), own("paint_cream"), own("paint_orange"))))


def barshack(s, b):
    """A bar built out of doors, roofed with road signs."""
    rng, z = s.rng, 0
    x1, y1, x2, y2 = b[1:5]
    for k, paint in enumerate(("paint_teal", "paint_cream", "paint_maroon", "paint_green")):  # four old doors make the front
        s.box((x1 + 2 + 31 * k, y2 - 14, 2, x1 + 32 + 31 * k, y2 - 11, 40), own(paint), True)
        s.box((x1 + 7 + 31 * k, y2 - 11, 8, x1 + 27 + 31 * k, y2 - 10.4, 21), DARK_WOOD)
        s.box((x1 + 7 + 31 * k, y2 - 11, 25, x1 + 27 + 31 * k, y2 - 10.4, 36), DARK_WOOD)
    s.box((x1 - 2, y2 - 20, 40, x2 + 2, y2 - 3, 42.6), PLANKS, True)
    for x in (x1 + 2, x2 - 5):
        s.box((x, y1 + 2, 0, x + 3, y1 + 5, 92), DARK_WOOD, True)
        s.box((x, y2 - 14, 0, x + 3, y2 - 11, 84), DARK_WOOD, True)
    s.box((x1 + 4, y1 + 1, 0, x2 - 4, y1 + 3, 88), RUST, True)
    for zz in (44, 62):
        s.box((x1 + 8, y1 + 3, zz, x2 - 8, y1 + 13, zz + 1.4), OLD_PLANKS, True)
    for k in range(15):
        s.prop(rng.choice(("p6_wine_bottle", "food_jar_jam_lrg_01", "glassware_whiskey_01", "dea_can_red", "food_jar_jam_lrg_03", "dea_can_green")), x1 + 14 + (x2 - x1 - 28) * (k % 8) / 7, y1 + 8, 45.4 if k < 8 else 63.4, rng.uniform(0, 360), .9)
    for k in range(5):
        s.prism([(y1 - 6, 94 + k % 2), (y2 + 2, 82 + k % 2), (y2 + 2, 83 + k % 2), (y1 - 6, 95 + k % 2)], "x", x1 - 6 + 28 * k, x1 + 23 + 28 * k, (own("paint_orange"), WHITE, own("paint_sea"), RUST, own("paint_cream"))[k], True)
    for x in (x1 + 26, x1 + 64, x1 + 102):
        s.prop("barstool_modern_02_red", x, y2 - 1, 0, rng.uniform(0, 360), .92, True)
    for kind, x in (("p6_bar_beer_glass", 30), ("dea_can_red", 47), ("p6_wine_bottle", 80), ("playing_cards_dealer_pile_04", 98)):
        s.prop(kind, x1 + x, y2 - 11, 42.6, 0)
    s.picture("sign_forty", Wall((x1 + 14, y2 + 2, x2 - 14, y2 + 3), "N"), 0, x2 - x1 - 28, 84, 84 + (x2 - x1 - 28) * s.shape_of("sign_forty") / 100, .6)
    lamp(s, (x1 + x2) / 2, (y1 + y2) / 2, 74, 170)


def truckseat(s, b):
    p = Local(s, b)
    for a in (16, p.long - 32):
        p.box(a, a + 16, 12, 34, 0, 9, CONCRETE)
    p.box(4, p.long - 4, 8, 42, 9, 19, "dea_vinyl")
    p.box(4, p.long - 4, 4, 13, 17, 42, "dea_vinyl")
    for a in (4, p.long / 2 - 1, p.long - 6):
        p.box(a, a + 2, 13, 42, 19, 19.6, own("paint_orange"), False)
    p.prop("sin_wool_blanket_folded_01_tan", p.long * .26, 26, 19, 14, .8)
    p.prop("dea_can_green", p.long * .5, 30, 19.6, 0)
    p.prop("bed_pillow_barrack_folded", p.long * .82, 22, 20, 80, .8)


def flipped(s, b):
    """A pickup on its roof in the middle of the lane, still burning. Everybody was asleep, and nobody saw a thing."""
    from yards import Unseen
    x, y, turn = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.turn
    c, d = cos(radians(turn)), sin(radians(turn))
    at = lambda a, side=0: (x + a * c - side * d, y + a * d + side * c)
    up = lambda a: 58 - .25 * a  # how high its underside is, this far towards its nose. It lies on its cab and its hood
    still = Unseen(s, random.Random("pickup on its roof"))
    s.rng.choice((0, 180)), s.rng.uniform(-1.2, 1.2)  # what a parked car would have used up, so the rest of the park stays where it is
    s.prop(BURNT[0], x, y, 72, (14.4, turn, 180), 1, True)
    soft(still, "t7_decal_grunge_charred_stain_02", *at(20), 150, .5)
    decal(still, "t7_decal_grunge_oil_stain_01", *at(66, -10), 92, 92, 1.1, .56)
    for name, a, side, z in (("fire/fx_fire_vehicle_sector", 62, 0, up(62) + 2), ("fire/fx_fire_vehicle_sector", 6, -8, up(6) + 2), ("fire/fx_fire_line_xsm_evb", -62, 6, up(-62) + 2), ("fire/fx_fire_ground_rubble_sm_50x50", 78, 40, 2),
                             ("smoke/fx_smk_vehicle_sector", 40, 0, up(40) + 14), ("fire/fx_fire_embers_debris_sm", 30, 0, up(30) + 6)):
        effect(still, name, *at(a, side), z, turn)
    lamp(s, *at(74, -62), 46, 240, "1 0.46 0.14", 11.4)
    lamp(s, *at(-10, 66), 54, 200, "1 0.50 0.16", 10.8)
    s.prop("tire_rubber_worn", *at(-92, 34), 3.2, (90, 20, 0), 1)  # the one that rolled away, but not far
    for k, (kind, a, side) in enumerate((("debris_junkyard_scrap_bit_02", -84, -34), ("debris_trash_paper_06", -40, 44), ("dea_can_flat", 20, 46), ("debris_junkyard_scrap_bit_06", 96, -30), ("debris_newspaper_02", -100, 4))):
        s.prop(kind, *at(a, side), .4 if "bit" not in kind else 1.5, 77 * k, .7 if "bit" in kind else 1)


def burnbarrel(s, b):
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop("barrel_metal_55gal_burned_interior", x, y, 0, 0, 1, True)
    s.prop("barrel_metal_55gal", x, y, 0, 40, 1, True)
    effect(s, "fire/fx_fire_barrel_30x30", x, y, 30)
    effect(s, "smoke/fx_smk_barrel_30x30", x, y, 44)
    lamp(s, x, y, 58, 260, "1 0.52 0.2", 12.4)


def back_forty(s):
    """What isn't one solid thing: the tarp overhead, a horseshoe pit, a bottle wall and lights."""
    rng = s.rng
    posts = [(648, -2612), (1012, -2612), (1012, -2796), (660, -2816)]
    for x, y in posts:
        s.tube(x, y, 0, 132, 2.4, DARK_WOOD, 8)
    for face in (1, -1):  # a patched tarp, sagging in the middle and full of old rain
        s.sheet(own("tarp_blue"), [[(660 + 340 * i / 8, -2800 + 176 * j / 6, 129 - 22 * sin(pi * i / 8) * sin(pi * j / 6) + 2 * sin(i * 2 + j), 255, 340 * i / 8, 176 * j / 6) for j in range(7)] for i in range(9)][::face])
    for (x, y), corner in zip(posts, ((660, -2624), (1000, -2624), (1000, -2800), (660, -2800))):
        s.pole((x, y, 130), (*corner, 129), .5, ROPE)
    for a, b in zip(posts, posts[1:] + posts[:1]):
        string_lights(s, (*a, 124), (*b, 124), 9)
    for x in (668, 844):  # the horseshoe pit
        s.box((x - 1, -2766, 0, x + 1, -2764, 13), STEEL)
        s.sheet("t7_rock_sand_crumbled_medium", [[(x - 26 + 52 * i, -2791 + 52 * j, .5, 255, 52 * i, 52 * j) for j in (0, 1)] for i in (0, 1)])


# --- What blocks the road -----------------------------------------------------------------

def halfhouse(s, b):
    """Half of a double-wide, stuck across the lane since the truck gave up. The south side is where the other half should be,
    so you look straight into the rooms through what's left of the plastic."""
    rng = s.rng
    x1, x2, y1, y2 = b.x1 + 5, b.x2 - 5, b.y1 + 10, b.y2 - 8
    low, top, out, trim = 34, 146, own("siding_harvest"), own("paint_brown")
    for y in (y1 + 34, y2 - 38):  # the frame, its axles and a lot of flat tires
        s.box((x1, y, 20, x2, y + 7, low - 4), RUSTY, True)
    for x in range(int(x1) + 20, int(x2) - 8, 54):
        s.box((x, y1 + 4, low - 7, x + 4, y2 - 4, low - 3), DARK, True)
    for x in (-34, 2, 38):
        s.beam("y", (x + 110, 13), y1 + 20, y2 - 20, 2.4, RUSTY, 8, True)
        for y in (y1 + 14, y2 - 24):
            s.beam("y", (x + 110, 12.4), y, y + 10, 13, RUBBER, 16, True)
            s.beam("y", (x + 110, 12.4), y - .6, y + 10.6, 6.4, GREY, 12, True)
    for x in (x1 + 30, x1 + 160, x2 - 40):
        for y in (y1 + 14, y2 - 22):
            for k in range(2):
                s.box((x, y, 8 * k, x + 16, y + 8, 8 * k + 7.7), CONCRETE, True)
    s.box((x1, y1, low - 3, x2, y2, low), OLD_PLANKS, True)
    # Long north wall with windows and a front door that opens onto nothing
    n = Wall((x1, y2 - 6, x2, y2), "N")
    holes = [(58, 104, 78, 118), (196, 240, low, 122), (300, 352, 70, 118), (420, 462, 82, 118)]
    at = 0
    for a0, a1, z0, z1 in holes + [(n.long, n.long, 0, 0)]:
        s.box((x1 + at, y2 - 6, low, x1 + a0, y2, top), (own("wall_mint"), out, out, out, out, out), True)
        if a1 > a0:
            if z0 > low:
                s.box((x1 + a0, y2 - 6, low, x1 + a1, y2, z0), (out, own("wall_mint"), out, out, out, out), True)
            s.box((x1 + a0, y2 - 6, z1, x1 + a1, y2, top), (out, own("wall_mint"), out, out, out, out), True)
            for q in ((a0 - 4, a0, z0 - (4 if z0 > low else 0), z1 + 4), (a1, a1 + 4, z0 - (4 if z0 > low else 0), z1 + 4), (a0, a1, z1, z1 + 4), *([(a0, a1, z0 - 4, z0)] if z0 > low else [])):
                s.box(n.box(*q, 0, 1.8), trim)
        at = a1
    for x, face in ((x1, "W"), (x2 - 6, "E")):
        s.box((x, y1, low, x + 6, y2 - 6, top), out, True)
    s.box((x1 + 196, y2, low + 1, x1 + 198, y2 + 7, 120), own("paint_maroon"))
    s.words(Wall((x1, y2 - 1, x2, y2), "N"), "UNIT B", 152, 128, 9, 1.2)
    s.picture("sign_wide", Wall((x1, y2 - 1, x2, y2), "N"), 356 + 10, 414 - 2, 86, 86 + 46 * s.shape_of("sign_wide") / 100, 1.2)
    # A roof that slopes one way, because the other half has the rest
    s.prism([(y2 + 9, top - 2), (y1 - 2, top + 30), (y1 - 2, top + 35), (y2 + 9, top + 3)], "x", x1 - 1, x2 + 1, [trim, trim, SHINGLES, trim, trim, trim], True)
    s.prism([(y2 - 6, top), (y1, top), (y1, top + 29)], "x", x1, x1 + 5, out, True)
    s.prism([(y2 - 6, top), (y1, top), (y1, top + 29)], "x", x2 - 5, x2, out, True)
    s.box((x1 + 6, y1, top - 1.4, x2 - 6, y2 - 6, top), PLYWOOD, True)
    # Three rooms, open to the south: a kitchen, a bathroom and a bedroom
    walls = (x1 + 206, x1 + 306)
    for x in walls:
        s.box((x, y1 + 5, low, x + 4, y2 - 6, top - 1.4), own("wall_peach"), True)
    s.box((x1 + 6, y1 + 1, low, x1 + 206, y2 - 6, low + .6), "t7_linoleum_floor_tile_square")
    s.box((x1 + 210, y1 + 1, low, x1 + 306, y2 - 6, low + .6), "t7_linoleum_floor_tile_square")
    s.box((x1 + 310, y1 + 1, low, x2 - 6, y2 - 6, low + .8), "dea_carpet_red")
    z = low + .6
    for k in range(4):
        s.box((x1 + 14 + 25 * k, y2 - 30, z, x1 + 37 + 25 * k, y2 - 6, z + 34), own("paint_cream"), True)
        s.box((x1 + 16 + 25 * k, y2 - 31, z + 5, x1 + 35 + 25 * k, y2 - 30, z + 30), WHITE)
    s.box((x1 + 12, y2 - 32, z + 34, x1 + 116, y2 - 6, z + 36.6), DARK_WOOD, True)
    for k in range(2):
        s.box((x1 + 116 + 24 * k, y2 - 20, z + 58, x1 + 138 + 24 * k, y2 - 6, z + 86), own("paint_cream"), True)
    s.prop("microwave_oven_stainless_01", x1 + 84, y2 - 18, z + 36.6, 170, .85, True)
    s.prop("furniture_refrigerator_open_dirty", x1 + 150, y2 - 26, z, 262, .86, True)
    s.prop("nt_kitchen_table", x1 + 92, y1 + 48, z, 12, .84, True)
    for dx, dy, t in ((56, 44, 200), (126, 58, 30), (92, 22, 96)):
        s.prop("cai_chair_wood", x1 + dx, y1 + dy, z, t, .95, True)
    s.prop("p6_bar_beer_glass", x1 + 88, y1 + 46, z + 29, 0)
    s.prop("bathtub_clawfoot_01", x1 + 232, y2 - 52, z, 0, .92, True)
    s.prop("inf_toilet_vintage_bowl", x1 + 284, y2 - 22, z, 270, 1, True)
    s.box((x1 + 256, y2 - 20, z + 26, x1 + 274, y2 - 6, z + 32), WHITE, True)
    s.box((x1 + 254, y2 - 7, z + 44, x1 + 276, y2 - 6, z + 72), STEEL)
    s.prop("bed_frame_wood_queen_02", x1 + 396, y2 - 54, z, 0, .9, True)
    s.prop("dresser_wood_vintage_short_01_red", x2 - 26, y1 + 52, z, 180, .9, True)
    s.prop("light_lamp_vintage_02", x2 - 40, y1 + 52, z + 31, 0, 1)
    for x, paint in ((x1 + 340, "paint_teal"), (x1 + 180, "paint_orange")):
        s.box((x, y2 - 7.4, z + 52, x + 20, y2 - 6, z + 76), own(paint))
    lamp(s, x1 + 100, (y1 + y2) / 2, 120, 210)
    lamp(s, x1 + 400, (y1 + y2) / 2, 120, 200, "1 0.7 0.5")
    # The plastic: hanging in strips, rolled up in places, stapled along the top
    s.box((x1, y1 - 2, top - 4, x2, y1, top), OLD_PLANKS)
    for a, wide, long in ((4, 44, 104), (52, 26, 60), (150, 40, 88), (198, 18, 40), (244, 62, 108), (320, 22, 52), (384, 34, 74), (440, 58, 106)):
        for face in (1, -1):
            s.sheet(own("plastic_film"), [[(x1 + a + wide * i / 5 + 2 * sin(j * 1.3 + a), y1 - 3 - 4 * (j / 4) * sin(i * 1.4 + a) - 1.6 * j, top - 2 - long * j / 4, 255, wide * i / 5, long * j / 4) for j in range(5)] for i in range(6)][::face])
    # Round the outside: straps, cones, and the cart it ran over
    for x in (-150, -20, 190):
        s.prop("barrel_traffic_plastic_01", x, b.y2 - 2 if x != -20 else b.y1 + 4, 0, 0, .74)
    s.prop("shopping_cart_aluminum", 60, y2 - 14, 4, (24, 100, 80), .9, True)
    for x in (x1 + 20, x2 - 60):
        wire(s, (x, y2, top - 6), (x + 18, y2 + 7, 0), 2, .5, own("paint_orange"))


def spruce(s, b):
    """It came down in the last big wind, across the road and somebody's little car."""
    rng, y = s.rng, (b.y1 + b.y2) / 2
    s.prop("dea_hatch_blue", 66, y + 2, -5, (2, 4, -3), 1, True)
    # The trunk lies from a torn-up root plate in the west to a thin top in the east, propped on the car
    n = 9
    line = [(b.x1 + 34 + (b.x2 - b.x1 - 40) * k / n, y + 5 * sin(k * .7), 17 + 34 * sin(pi * min(1, k / n * 1.35) / 2) ** 2, 15 - 11 * k / n) for k in range(n + 1)]
    for (xa, ya, za, ra), (xb, yb, zb, rb) in zip(line, line[1:]):
        s.pole((xa - 2, ya, za), (xb + 2, yb, zb), (ra + rb) / 2, DARK_WOOD, True)
    s.prism([(b.x1 + 14 + 6 * cos(t) , 30 + 36 * sin(t)) for t in (2 * pi * k / 12 for k in range(12))], "y", y - 46, y + 46, SOIL, True)
    for k in range(16):  # roots
        t = 2 * pi * k / 16
        s.pole((b.x1 + 18, y + 30 * cos(t), 32 + 24 * sin(t)), (b.x1 + rng.uniform(2, 10), y + rng.uniform(48, 60) * cos(t), 32 + rng.uniform(36, 46) * sin(t)), rng.uniform(1, 2.2), DARK_WOOD)
    # Two stock spruces laid down along it give it its branches
    s.prop("foliage_tree_spruce_norway_thicktall", b.x1 + 70, y + 4, 30, (90, 2, 0), .74)
    s.prop("foliage_tree_spruce_norway_medium", b.x1 + 170, y - 6, 34, (90, -4, 60), 1.15)
    s.prop("foliage_tree_spruce_norway_medium", b.x1 + 300, y + 8, 40, (90, 5, 140), .95)
    for _ in range(30):
        s.prop(rng.choice(("foliage_tree_spruce_norway_sapling", "foliage_fern_sword_medium", "foliage_tree_spruce_norway_sapling")), rng.uniform(b.x1 + 70, b.x2 - 16), y + rng.uniform(-52, 52), rng.uniform(-4, 34), tilt(s, 70), rng.uniform(1.4, 2.6))
    for x in (-206, 208):  # tape, which has done about as much as you'd expect
        s.box((x, b.y1 + 4, 0, x + 3, b.y1 + 7, 40), DARK_WOOD)
    wire(s, (-205, b.y1 + 5, 36), (209, b.y1 + 5, 34), 9, 1.5, own("paint_orange"))
    s.prop("stepladder_lrg_closed", 180, b.y2 - 10, 5, (0, 0, 84), .9)
    effect(s, "foliage/fx_fol_needles_fall_redwood", 0, y, 150)


KINDS = {"mountain": mountain, "carstack": carstack, "bags": bags, "sleeper": sleeper, "yardfence": yardfence, "barshack": barshack, "truckseat": truckseat, "flipped": flipped, "burnbarrel": burnbarrel, "halfhouse": halfhouse, "spruce": spruce}


def air(s):
    """The small moving things that make it a summer afternoon: butterflies over the flowers, leaves drifting down, and dust in the light indoors."""
    bed, stand = (next(b for b in L.PROPS if b.kind == k) for k in ("flowers", "ornaments"))
    spots = [(bed.x1 + 90, bed.y1 + 90), (bed.x2 - 110, bed.y2 - 70), ((stand.x1 + stand.x2) / 2, (stand.y1 + stand.y2) / 2)]
    spots += [((y.x1 + y.x2) / 2, (y.y1 + y.y2) / 2) for y in L.YARDS if y.theme in ("flowers", "garden", "tire garden", "flower boat")][:6]
    for x, y in spots:
        effect(s, "animals/fx_bio_butterfly_freerun", x, y, 34, s.rng.uniform(0, 360))
    for y in L.YARDS:
        if y.theme == "shade tree":
            effect(s, "foliage/fx_fol_leaves_tree_fall_sm", (y.x1 + y.x2) / 2, (y.y1 + y.y2) / 2, 230)
    for b in L.TRAILERS:
        if b.kind == "open" and b.x2 - b.x1 > 300 and b.name not in ("The Ice Box", "Suds and Snacks"):
            effect(s, "dirt/fx_dust_motes_hot_50x50", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, L.LIFT.get(b.name, 0) + L.FLOOR + 50)


def extras(s):
    """The parts that don't belong to one box."""
    air(s)
    high_rent(s)
    backdrop(s)
    back_forty(s)

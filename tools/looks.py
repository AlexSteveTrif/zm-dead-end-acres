"""What the park looks like: textures, siding colours, roofs, windows, fences, trees, weeds and junk.

tools/greybox.py builds everything you can bump into, then hands over to build() here. Nothing in this file
changes how the map plays: what it adds can be walked through, is out of reach, or sits inside an invisible
block that was already there. The trailers, vehicles and signs are our own designs.
"""
import random
import re
import sys
import zlib
from collections import Counter, namedtuple
from math import cos, dist, hypot, pi, radians, sin

import layout as L
import library
import light
import mapfile as M
import models

# --- Textures -----------------------------------------------------------------------------
# A paint is a texture's name, or (name, inches one copy covers, turn)

GRASS = "t7_grass_lawn_medium_small_green_vibrant"
SOIL, SAND = "t7_dirt_rocky_02", ("t7_rock_sand_crumbled_medium", 128)
DECK = PLANKS = "t7_wood_planks_rustic"
SOFT = "t7_cloth_carpet_backing"  # under the mattresses, so footsteps sound soft
OLD_PLANKS, DARK_WOOD, PLYWOOD = "t7_wood_planks_worn", "t7_wood_worn_darker_brown", ("t7_wood_plywood_dirty", 128)
GLOOM = "t7_wood_panel_01_stain_brown_drk"  # inside the trailers you can't enter
ROOFING, SHINGLES = ("t7_rubber_roof_helipad_grey", 128), ("t7_rubber_roof_granular", 128)
RUST, RUSTY = "t7_metal_corrugated_rust", "t7_metal_paint_rust_brown"
WHITE, GREY, DARK = "t7_metal_paint_worn_white", "t7_metal_paint_worn_grey_dk", "t7_metal_bare_iron_matte"
BLACK, RUBBER = "dea_glass_dark", "dea_rubber"
CONCRETE, BRICK = ("t7_concrete_bare_weathered_01", 128), "t7_brick_worn_dirty_red"
LINK = ("t7_metal_chainlink_worn", 32)
GRAVEL_OVER, DIRT_OVER = "dea_gravel_over", "t7_dirt_rocky_01_blend"
RUTS, OIL = "dea_ruts", "t7_decal_grunge_oil_stain_01"
# Stains that run down a wall: the texture, and how wide and tall one is in inches
STREAKS = (("t7_decal_grunge_leaking_02", 32, 64), ("t7_decal_grunge_leakage_01", 64, 32), ("t7_decal_grunge_rust_01", 64, 32), ("t7_decal_grunge_leaking_01", 64, 16))
LAKE, POOL = "t7_water_pond", "dea_pool_water"  # the lake ripples and flows. Both splash when they are shot
NETTING = "dea_netting"
LETTERS, NUMBERS = "t7_decal_signage_letters_upper_stencil", "t7_decal_signage_numbers_stencil"

# Signs we painted ourselves: dots across and down, and how tall it is for every 100 across. tools/paint.html has what is on each one
PAINTED = {"sign_bar": (2048, 512, 25), "sign_gym": (512, 512, 104), "sign_tab": (512, 512, 100), "sign_beans": (1024, 512, 42), "sign_burger": (1024, 512, 50), "sign_menu": (512, 512, 114), "sign_ring": (1024, 512, 58),
           "sign_park": (1024, 512, 52), "sign_out": (1024, 512, 50), "sign_slow": (512, 512, 100), "sign_sale": (512, 256, 58), "sign_lake": (512, 256, 60), "sign_lot": (512, 512, 78), "sign_dog": (512, 512, 124),
           "sign_band": (512, 512, 124), "sign_cut": (512, 256, 50), "pool_floor": (512, 512, 100), "ice_rink": (2048, 512, 25), "label_cat": (2048, 512, 25),
           "sign_nap": (512, 256, 50), "sign_zap": (256, 256, 90), "sign_grease": (256, 256, 90), "sign_high": (1024, 512, 42), "sign_forty": (1024, 512, 34), "sign_wide": (512, 256, 50), "sign_can": (512, 256, 56),            "sign_closed": (512, 256, 46), "sign_bait": (1024, 256, 26), "sign_lander": (512, 512, 96), "sign_ice": (1024, 512, 40), "sign_suds": (1024, 512, 42), "sign_lint": (512, 512, 100),
           "sign_rent": (512, 512, 92), "sign_catnap": (2048, 1024, 44), "sign_back": (1024, 256, 25), "sign_tail": (512, 512, 96), "sign_sandbox": (512, 256, 50), "sign_checkin": (1024, 256, 19), "sign_catrates": (512, 512, 100), "sign_catnip": (512, 256, 46),
           "sign_gary": (1024, 256, 24), "sign_judges": (512, 128, 24), "card_ten": (128, 128, 100), "card_three": (128, 128, 100), "sign_start": (1024, 256, 22), "sign_finish": (1024, 256, 22), "paw_stone": (256, 256, 100),
           "art_fish": (256, 256, 100), "art_menu": (256, 256, 108), "art_hours": (256, 256, 100), "art_spa": (256, 256, 100), "art_lines": (256, 256, 100),
           "sign_randy": (1024, 512, 46), "sign_ask": (512, 256, 50), "ad_glove": (512, 256, 38), "ad_beans": (512, 256, 38), "ad_tow": (512, 256, 38),
           "sign_store": (2048, 512, 25), "sign_smokes": (512, 256, 46), "sign_prices": (512, 512, 104), "sign_moose": (512, 512, 128), "sign_drift": (512, 256, 50), "shelf_goods": (1024, 256, 23.575), "shelf_movies": (2048, 2048, 100), "book_covers": (2048, 2048, 100),
           "roc_mural": (2048, 1024, 40), "gold_record": (256, 256, 118), "sign_record": (512, 128, 24), "poster_roc": (512, 512, 132), "poster_bass": (512, 512, 126)}

# Our own colours of Treyarch's textures. tools/art.py turns them into something the Mod Tools can read
LAP, UPRIGHT, PAINT = "t7_metal_wall_corrugated_panel_hor", "t7_metal_wall_corrugated", "t7_metal_painted_clean_white"
TINTS = {
    "siding_mint": (LAP, .50, .70, .58), "siding_butter": (LAP, .84, .72, .42), "siding_sky": (LAP, .42, .60, .76),
    "siding_rose": (LAP, .78, .50, .47), "siding_cream": (LAP, .84, .78, .62), "siding_tan": (LAP, .56, .45, .32),
    "siding_olive": (LAP, .42, .47, .28), "siding_slate": (LAP, .30, .37, .44), "siding_lilac": (LAP, .58, .53, .70),
    "siding_ice": (LAP, .66, .82, .88), "siding_coral": (LAP, .84, .44, .32), "siding_plum": (LAP, .40, .24, .36),
    "wall_sage": ("t7_plaster_smooth_light_01", .52, .60, .46), "wall_lilac": ("t7_plaster_smooth_light_01", .66, .58, .74), "wall_ice": ("t7_plaster_smooth_light_01", .74, .86, .92), "wall_mint": ("t7_plaster_smooth_light_01", .56, .78, .70),
    "tv_screen": ("cinematic_mp4_3d", 1, 1, 1),  # Treyarch's own video screen, as bright as it set it. It shows whatever usermap/scripts/zm/dea_tv.gsc plays
    "ice": ("t7_plastic_base_clean", .74, .86, .92), "boards_green": ("t7_wood_worn_painted_white", .30, .46, .28), "boards_pink": ("t7_wood_worn_painted_white", .82, .46, .50), "boards_teal": ("t7_wood_worn_painted_white", .18, .46, .46),
    "siding_brick": (LAP, .46, .19, .15), "siding_white": (LAP, .82, .82, .79), "siding_burnt": (LAP, .055, .05, .045),
    "paint_red": (PAINT, .50, .07, .05), "paint_blue": (PAINT, .10, .22, .42), "paint_green": (PAINT, .13, .27, .15),
    "paint_cream": (PAINT, .82, .74, .55), "paint_brown": (PAINT, .24, .14, .08), "paint_orange": (PAINT, .80, .30, .05),
    "paint_teal": (PAINT, .10, .38, .38), "paint_sea": (PAINT, .30, .56, .48), "beans": ("t7_plastic_base_clean", .46, .12, .035), "siding_harvest": (LAP, .74, .58, .36), "tarp_blue": ("t7_plastic_tarp_flat", .10, .24, .46), "plastic_film": ("t7_plastic_tarp_flat", .80, .85, .86), "paint_maroon": (PAINT, .27, .05, .07), "wall_peach": ("t7_plaster_smooth_light_01", .86, .60, .46),
    "letters_dark": (LETTERS, .05, .05, .05), "numbers_dark": (NUMBERS, .05, .05, .05),
    "glass_dark": ("t7_plastic_base_clean_glossy_black", .015, .02, .025), "rubber": ("t7_plastic_base_clean_black", .018, .018, .018),
    "gravel_over": ("t7_rock_sand_crumbled_medium_blend", .40, .37, .33), "carpet_red": ("t7_cloth_carpet_cairo_01", .42, .16, .12),
    "curtain_green": ("t7_cloth_cotton_01_grey", .42, .50, .26), "curtain_blue": ("t7_cloth_cotton_01_grey", .30, .42, .55),
    "plastic_white": ("t7_plastic_base_clean", .70, .68, .62), "plastic_green": ("t7_plastic_base_clean", .10, .26, .16), "plastic_pink": ("t7_plastic_base_clean", .84, .30, .38),
    "boards_yellow": ("t7_wood_worn_painted_white", .78, .56, .24), "boards_red": ("t7_wood_worn_painted_white", .50, .13, .10), "boards_white": ("t7_wood_worn_painted_white", .97, .97, .94), "shakes": ("p7_vld_wood_shingle_white", .60, .46, .33), "insulation": ("t7_plaster_smooth_light_01", .92, .70, .69),
    "pit": ("t7_dirt_fertile_dark_blend", .34, .28, .24),
    "bag_black": ("mtl_p7_trash_bag_green", .052, .052, .056),
    **{f"fur_{n}": ("t7_cloth_cotton_01_grey", *c) for n, c in {"orange": (1, .42, .10), "black": (.045, .045, .05), "grey": (.42, .45, .50), "brown": (.42, .26, .15)}.items()},
    "fur_white": ("t7_plaster_smooth_light_01", .93, .90, .84), "fur_cream": ("t7_plaster_smooth_light_01", .90, .70, .46),
    **{f"wool_{n}": ("t7_cloth_cotton_01_grey", *c) for n, c in {"pink": (1, .30, .48), "pink_2": (1, .46, .60), "blue": (.16, .46, .86), "blue_2": (.28, .60, .96), "yellow": (1, .70, .10), "yellow_2": (1, .80, .30), "green": (.26, .66, .24), "green_2": (.42, .78, .36)}.items()},
    "cat_eye": ("t7_plastic_base_clean", .62, .74, .10), "plush_coral": ("t7_cloth_carpet_wool_thick", .84, .30, .24), "plush_teal": ("t7_cloth_carpet_wool_thick", .16, .46, .46), "plush_cream": ("t7_cloth_carpet_wool_thick", .88, .76, .54),
    "paint_plum": (PAINT, .30, .13, .29), "paint_sun": (PAINT, .92, .62, .10), "paint_coral": (PAINT, .86, .28, .20), "paint_mint": (PAINT, .40, .72, .56), "boards_plum": ("t7_wood_worn_painted_white", .40, .24, .40), "roof_plum": ("t7_rubber_roof_granular", .34, .20, .33),
    "tuna": (PAINT, .58, .34, .26), "kibble": (PAINT, .34, .19, .09), "cardboard": ("t7_plaster_smooth_light_01", .62, .44, .26),
    "bun": (PAINT, .74, .42, .15), "patty": (PAINT, .13, .06, .03), "cheese": (PAINT, .95, .60, .07), "lettuce": (PAINT, .26, .50, .12),
    "vinyl": ("t7_cloth_leather_black", .035, .032, .03), "plastic_sheet": ("t7_plastic_tarp_flat", .52, .56, .56), "rust_red": ("t7_metal_corrugated_01", .75, .55, .48), "ruts": ("t7_decal_tire_marks_03_sand_blend", .30, .25, .19), "pool_water": ("t7_water_sector_opacity_40", .74, .92, 1), "netting": ("t7_metal_chainlink_worn", 1, 1, .95), "netting_brown": ("t7_metal_chainlink_worn", .46, .36, .24),
}
# Other settings to change in a few of them. Treyarch's pool water shines like polished metal, so all you see in it is the sky
CHANGES = {"tv_screen": dict(tilingWidth=1024, tilingHeight=1024), "pool_water": dict(specColorTint="0.05 0.05 0.05 1", glossRangeMin=4, glossRangeMax=12, reflectionProbeAmount=.2)}


def shown(name):
    """One of our colours, the way the game needs it. The game counts them like a paint program does, and the dark ones here were
    chosen as amounts of light, so they came out almost black. This brings those back up. The sidings were right already."""
    base, *rgb = TINTS[name]
    grey = .3 * rgb[0] + .6 * rgb[1] + .1 * rgb[2]
    if base != LAP and not base.endswith("_blend"):
        power = .625 + .375 * min(1, max(0, (grey - .25) / .35))
        rgb = [v ** power for v in rgb]
    return [min(1, v * max(1, .157 / max(max(rgb), 1e-6))) for v in rgb]  # nothing is darker than Treyarch's own black


def own(name):
    assert name in TINTS, name
    return "dea_" + name


Style = namedtuple("Style", "siding trim roof skirt")
Room = namedtuple("Room", "floor wall ceiling")
STYLES = {
    "Julian's": Style(own("siding_mint"), WHITE, ROOFING, UPRIGHT), "Julian's addition": Style(PLYWOOD, DARK_WOOD, RUST, PLYWOOD),
    "Jacob's": Style(own("siding_butter"), WHITE, ROOFING, UPRIGHT), "J-Roc's": Style(own("siding_cream"), own("paint_brown"), SHINGLES, PLYWOOD),
    "Donny's": Style(own("siding_sky"), WHITE, RUST, UPRIGHT), "Lucy and Sarah's": Style(own("siding_rose"), WHITE, ROOFING, UPRIGHT),
    "Lahey and Randy's": Style(own("siding_white"), own("paint_green"), SHINGLES, BRICK), "Barb's": Style(own("siding_tan"), own("paint_cream"), ROOFING, UPRIGHT),
    "Marguerite's": Style(own("siding_lilac"), WHITE, ROOFING, UPRIGHT), "Cory and Trevor's": Style(own("siding_brick"), own("paint_cream"), RUST, PLYWOOD),
    "Ray's old trailer": Style(own("siding_burnt"), "t7_wood_burned", RUST, "t7_wood_burned"), "Tyrone's": Style(own("siding_slate"), WHITE, ROOFING, UPRIGHT),
    "Phil Collins'": Style(own("siding_olive"), own("paint_cream"), SHINGLES, PLYWOOD), "Mrs. Peterson's": Style(own("siding_rose"), WHITE, ROOFING, BRICK),
    "Sam Losco's": Style(own("siding_tan"), DARK_WOOD, RUST, PLYWOOD), "For rent": Style(("t7_metal_panel_horizontal_painted", 128), GREY, RUST, UPRIGHT),
    "For rent too": Style(own("siding_sky"), GREY, ROOFING, UPRIGHT),
    "The Ice Box": Style(own("siding_ice"), own("paint_blue"), ROOFING, UPRIGHT), "Randy's": Style(own("siding_butter"), own("paint_maroon"), RUST, BRICK),
    "Suds and Snacks": Style(own("siding_coral"), WHITE, SHINGLES, UPRIGHT), "For rent, as is": Style(own("siding_olive"), GREY, RUST, PLYWOOD),
    "High Rent": Style(own("siding_plum"), own("paint_cream"), RUST, PLYWOOD),
}
INSIDE = {
    "Julian's": Room("t7_cloth_carpet_cairo_01_tan", "t7_wood_panel_01", "t7_drywall_painted_white_01"), "Julian's addition": Room(PLYWOOD, ("t7_wood_plywood_bare", 128), PLYWOOD),
    "J-Roc's": Room("dea_carpet_red", GLOOM, "t7_drywall_painted_white_01"), "Lucy and Sarah's": Room("t7_linoleum_floor_tile_square", own("wall_peach"), "t7_drywall_painted_white_01"),
    "Lahey and Randy's": Room("t7_linoleum_floor_tile_square", "t7_wood_panel_01", "t7_drywall_painted_beige_01"),
    "Tyrone's": Room("t7_cloth_carpet_cairo_01_tan", own("wall_sage"), "t7_drywall_painted_white_01"), "Phil Collins'": Room("t7_linoleum_floor_tile_square", "t7_wood_panel_01", "t7_drywall_painted_beige_01"),
    "Marguerite's": Room("dea_carpet_red", own("wall_lilac"), "t7_drywall_painted_white_01"), "The Ice Box": Room("dea_ice", own("wall_ice"), "t7_drywall_painted_white_01"),
    "Suds and Snacks": Room("t7_linoleum_floor_tile_square", own("wall_mint"), "t7_drywall_painted_white_01"), "High Rent": Room(OLD_PLANKS, own("wall_peach"), PLYWOOD),
}
SEE_THROUGH = [(-1216, 416, -256, 448)]  # wire fence here, so you can shoot over the road from the start trailer
NOSE = {"Black coupe": 180, "Red convertible, entrance road": 180, "Bathtub kart": 0, "Covered car by the bar": 0, "Ricky's car": 0, "Lahey's car": 0, "Roc Pile van": 0, "Old camper": 0, "Boat on a trailer": 180, "Motorhome": 180, "Pickup, gate": 180, "Boat on the shore": 0}  # which way each one points
JOINED = {("Julian's", "W"), ("Julian's addition", "E")}  # the start trailer and its addition touch here
FENCES = {"start_zone": "wood", "row_zone": "wood", "gate_zone": "chain", "field_zone": "wood", "office_zone": "wood", "docks_zone": "chain",
          "dump_zone": "metal", "lane_zone": "metal", "still_zone": "metal", "camp_zone": "hedge"}
FENCE_PAINT = {"wood": PLANKS, "metal": ("dea_rust_red", 64, 90)}  # the others are see-through or made of bushes, so their blocks are invisible

MAGIC_BOX = {  # the same settings Treyarch's own boxes have
    "type": "zmcore_MagicBox", "barrieranimtime": 0, "showalternatemodel": 0, "showupgradedmodel": 0, "zbarriernumboards": 5,
    **{f"zbarrierboardmodel{n + 1}": v for n, v in enumerate(("p6_anim_zm_magic_box_fake", "p6_anim_zm_magic_box", "p6_anim_zm_magic_box", "tag_origin", "tag_origin"))},
    **{f"zbarrierboardanim{n + 1}": f"o_zombie_magic_box_{v}" for n, v in enumerate(("fake_idle_twitch_a", "leave", "close", "teddy_rise", "teddy_rise"))},
    **{f"zbarriertearanim{n + 1}": f"o_zombie_magic_box_{v}" for n, v in enumerate(("fake_idle_twitch_b", "arrive", "open", "weapon_rise", "weapon_dual_rise"))},
}


def siding(name):
    return STYLES[name].siding


# --- The land and the lake ----------------------------------------------------------------

WORLD = (-4096, -4480, 3840, 4160)  # as far as anything goes
LAND = [(-4096, -4480, 1504, 4160), (1504, 256, 1568, 1920), (1568, 608, 1760, 1920), (1504, -4480, 2176, -1984)]
FAR_SHORE = [(2176, -4480, 3840, -2496), (3328, -2496, 3840, 4160)]
PIER = (1760, 1344, 2256, 1472)


def on_the_lake(x, y):
    """The side of the map that looks out over the water."""
    return x > 1472 and y > -1984


# --- Small helpers ------------------------------------------------------------------------

class Wall:
    """One side of a box, to hang things on. a runs along it from its low end, z is height, d is how far it sticks out."""
    def __init__(self, rect, side):
        self.rect, self.side = rect, side
        x1, y1, x2, y2 = rect
        self.long = x2 - x1 if side in "SN" else y2 - y1
        self.yaw = {"E": 0, "N": 90, "W": 180, "S": 270}[side]

    def spot(self, a, z, d):
        x1, y1, x2, y2 = self.rect
        return {"S": (x1 + a, y1 - d, z), "N": (x1 + a, y2 + d, z), "W": (x1 - d, y1 + a, z), "E": (x2 + d, y1 + a, z)}[self.side]

    def box(self, a0, a1, z0, z1, d0, d1):
        p, q = self.spot(a0, z0, d0), self.spot(a1, z1, d1)
        return (*(min(p[k], q[k]) for k in range(3)), *(max(p[k], q[k]) for k in range(3)))


# Some stock props are held by a corner or an edge. This is where the middle of each one is, from its handle
MIDDLE = {
    "boat_small_01": (25, -193), "furniture_refrigerator_closed_dirty": (17, 0), "furniture_refrigerator_open_dirty": (15, 0), "inf_toilet_vintage_bowl": (0, -22),
    "ac_unit_metal_sml_01": (10, -5), "ac_unit_metal_med": (15, -9), "bookcase_wood_3_shelves": (0, -7), "microwave_oven_stainless_01": (0, -12), "nt_2020_mailbox": (-2, 0),
    "gym_equipment_bench_01": (-101, 0), "gym_equipment_plate_25": (-16, 0), "gym_equipment_plate_35_rubber_red": (-23, 0), "gym_equipment_plate_45": (-30, 0), "gym_equipment_plate_45_rubber_red": (-30, 0),
    "nt_2020_books_row02": (-49, 0), "nt_2020_books_row03": (-26, 0), "couch_victorian_velvet_01_green_worn": (-9, 0), "boat_kayak_set_mix1": (0, -5), "boat_kayak_set_green": (0, -5), "boat_kayak_set_orange": (0, -5), "cai_dumpster_small_blue": (0, -3),
    "cai_dumpster_small": (0, -3), "bicycle_red_dirty": (3, 0), "bicycle_blue_dirty": (3, 0), "bicycle_yellow_dirty": (3, 0), "couch_cloth_modern_01": (0, 3), "kitchen_cabinets_modern": (84, 83),
    "washer_metal_combo": (0, -16), "washer_metal_combo_green": (0, -16), "vending_machine_soda": (0, 19), "vending_machine_soda_emis": (0, 19), "fridge_metal_2_door": (0, -15), "bookcase_wood_3_shelves_brown": (0, -7),
    "hand_truck_vertical_dirty": (9, 0), "mattress_cloth_queen_folded": (-2, -18), "dea_kart_tub": (-6, 0),
    "veh_t6_civ_18wheeler_trailer": (-104, 0), "veh_t7_civ_truck_semi_cab_dead": (68, 0), "veh_t7_civ_van_dest": (-13, 0), "veh_t7_civ_truck_med_wheel_back_attch_dead": (-80, 41),
    "stove_gas_range_01": (0, -20), "water_heater_tank": (5, 0), "sink_ceramic_old_01": (0, -12), "sink_kitchen_stainless_modern_01": (0, -12), "toilet_bathroom_open": (0, 18), "backpack_canvas_damaged": (0, -36),
    "couch_victorian_velvet_01_purple_worn": (-9, 0), "phone_vintage_wood_01": (0, -5), "cart_janitor_plastic": (-6, 0), "trophy_taxidermy_boarhead": (15, 0), "trophy_taxidermy_wildcat": (-19, -20), "rebar_bundle": (-29, 0),
    "debris_wood_board_cluster_02": (19, 0), "debris_wood_board_cluster_04": (-10, 14), "pallet_wood_destroyed": (6, 6),
}


def turned(turn, p):
    """Where a point on a prop ends up once the prop is turned. turn is one angle, or (pitch, yaw, roll)."""
    pitch, yaw, roll = (radians(v) for v in (turn if isinstance(turn, tuple) else (0, turn, 0)))
    cp, sp, cy, sy, cr, sr = cos(pitch), sin(pitch), cos(yaw), sin(yaw), cos(roll), sin(roll)
    x, y, z = p
    return (cp * cy * x + (sr * sp * cy - cr * sy) * y + (cr * sp * cy + sr * sy) * z, cp * sy * x + (sr * sp * sy + cr * cy) * y + (cr * sp * sy - sr * cy) * z, -sp * x + sr * cp * y + cr * cp * z)


# One name here stands for many things, so no two heaps look the same. Which one turns up depends only on the spot, so a new
# kind on one of these lists never moves anything else in the park. The names with a ? are only for heaps of junk
PAPER = tuple(f"debris_trash_paper_{k:02}" for k in range(1, 11))
MIXED = {
    "debris_trash_paper_06": PAPER + ("debris_trash_wrapper_02",), "debris_trash_wrapper_01": ("debris_trash_wrapper_01", "debris_trash_wrapper_02", "debris_trash_snack_bag_01"),
    "debris_trash_food_box_01": ("debris_trash_food_box_01", "debris_trash_food_box_02", "debris_trash_food_box_03", "debris_trash_paperbag_01", "debris_trash_paperbag_01_brown", "debris_trash_paperbag_02", "debris_trash_snack_bag_01"),
    "debris_trash_food_box_02": ("debris_trash_food_box_02", "debris_trash_paperbag_02", "debris_trash_food_box_03", "debris_trash_paperbag_01", "debris_trash_snack_bag_01"),
    "debris_trash_cup_red_01": ("debris_trash_cup_red_01", "debris_trash_bottle_water_01", "debris_trash_bottle_water_02"),
    "bottle_plastic_2litre_crushed_green": ("bottle_plastic_2litre_crushed_green", "bottle_plastic_2litre_crushed_blue", "bottle_plastic_2litre_crushed_clear", "debris_trash_bottle_water_02"),
    "bottle_plastic_16oz_crushed_clear": ("bottle_plastic_16oz_crushed_clear", "bottle_plastic_16oz_crushed_green", "bottle_plastic_16oz_crushed_blue"),
    "debris_trash_detergent": ("debris_trash_detergent", "debris_trash_fabsoft_01", "bottle_plastic_cleaner_toilet"),
    "debris_clothing_piles_01": ("debris_clothing_piles_01", "debris_clothing_pants_02", "debris_clothing_tshirts_01", "debris_clothing_tshirts_02", "debris_clothing_dress_01", "clothes_womens_crumpled_02_pants"),
    "?appliance": ("washing_machine_dirty", "stove_metal_used", "water_heater_tank", "stove_gas_range_01", "washer_metal_combo", "cart_laundry"),
    "?seat": ("chair_folding", "chair_dining_french_worn", "chair_highback_velvet_worn", "chair_office_modern_worn", "dea_chair_white", "dea_chair_green", "barstool_modern_02_red"),
    "?bathroom": ("inf_toilet_vintage_bowl", "toilet_bathroom_open", "sink_ceramic_old_01", "sink_kitchen_stainless_modern_01"),
    "?drum": ("barrel_plastic_crushed_green", "drum_chemical_plastic_worn_55", "barrel_vintage_wood_rusty", "barrel_keg_beer_metal_rusty", "barrel_metal_55gal_green_drk"),
    "?box": ("box_cardboard_b_open01", "box_cardboard_a_open02", "box_cardboard_b_open02", "box_cardboard_d_open01", "box_cardboard_d_open02", "newspaper_vintage_folded_stack_tied", "luggage_hardshell_handle_down_red", "luggage_soft_large_roller_blue"),
    "?odd": ("bicycle_yellow_dirty", "bicycle_red_dirty", "shopping_cart_aluminum", "fan_floor_01", "gramophone", "cai_birdcage_wood_ornate_wood_small", "trophy_taxidermy_boarhead", "dea_old_tv", "bucket_janitor_plastic_rolling", "fan_electric_floor"),
}
# Things that are placed bigger or smaller than they are. Treyarch's garbage bags are smaller than the ones we used to have
SIZE = {"dea_bag_black": 1.12, "dea_bag_lean": 1.16, "dea_bag_wide": 1.14, "dea_bag_slump": 1.2, "water_heater_tank": .64, "stove_gas_range_01": .8, "cart_laundry": .78, "newspaper_vintage_folded_stack_tied": 1.35, "dea_old_tv": 1.2,
        "rolled_tarp": .6, "mannequin_bust_vintage_01": 1.5, "sink_kitchen_stainless_modern_01": .9}


HUBCAPS = ("dea_hubcap_spokes", "dea_hubcap_fins", "dea_hubcap_arms")


def pick(kinds, *spot):
    """One of these, always the same one for the same spot."""
    return kinds[zlib.crc32(" ".join(f"{v:.0f}" for v in spot).encode()) % len(kinds)]


# Stock props that point at a physics setting or a picture the Mod Tools don't have. The build complains about each one
BROKEN = {"p7_" + n for n in ("crate_milk_plastic_blue", "ashtray_01", "clipboard_01_wpaper", "can_metal_01", "can_metal_01_small", "can_metal_open_beans", "can_metal_open_dented", "basket_wicker_01", "bottle_glass_wine_open_01", "bowl_ceramic_dog_large",
                             "box_cardboard_c_closed", "kitchen_knives_set_cleaver", *(f"debris_trash_snack_bag_0{k}" for k in range(2, 8)), "debris_trash_cup_coffee_01", "world_globe_vintage_01", "debris_metal_scrap_02", "debris_metal_twisted_a_sml", "photo_frame_metal_4x6_h_01b", "toolbox_handheld_small_red", "toolbox_handheld_small_blue")}


def lying(tip, scale=1.0):
    """How high to hold a buoy so that it lies on the ground, tipped over by this many degrees."""
    a = radians(tip)
    return -scale * min(h * cos(a) - r * sin(a) for h, r in ((0, .8), (7, 3.2), (10, 3.45), (14, 3.45), (17, 3.1), (27, .8)))  # how wide it is, going up


def on_ellipse(cx, cy, rx, ry, n, start=0.0):
    return [(cx + rx * cos(start + 2 * pi * k / n), cy + ry * sin(start + 2 * pi * k / n)) for k in range(n)]


# Where each letter is in Treyarch's stencil sheets, in sixteenths: left, right, top, bottom
GLYPHS = {}
for _row, _top in (("A.1 3 B3.5 6.1 C6.7 9.4 D10.1 12.7 E13.4 15.8", .15), ("F.3 2.5 G3.2 6.1 H6.9 9.5 J10.1 12.2 K13.1 16", 3.3),
                   ("L.3 2.5 M3 6 N6.7 9.3 O9.9 12.8 P13.4 15.9 I.36 1", 6.42), ("Q.2 3.2 R3.8 6.6 S7 9.6 T10 12.5 U13.1 15.7", 9.52),
                   ("V.1 2.8 W3.1 7.1 X7.3 10.1 Y10.3 13.1 Z13.4 16", 12.68)):
    _bits = _row.split()
    for _a, _b in zip(_bits[::2], _bits[1::2]):
        GLYPHS[_a[0]] = LETTERS, float(_a[1:]), float(_b), _top, _top + (2.9 if _a[0] != "I" else 2.2)
for _row, _top in (("1.6 2.8 24.1 7.4 38.1 11.4 412 15.6", .2), ("5.2 3.6 64.2 7.5 78.2 11.4 812.1 15.4", 5.6), ("9.2 3.5 04.2 7.4", 11.1)):
    _bits = _row.split()
    for _a, _b in zip(_bits[::2], _bits[1::2]):
        GLYPHS[_a[0]] = NUMBERS, float(_a[1:]), float(_b), _top, _top + 4.75
WORDS = {LETTERS: own("letters_dark"), NUMBERS: own("numbers_dark")}


class Scene:
    """Collects everything looks.map will hold."""
    def __init__(self):
        self.world, self.things, self.rng, self.count = [], [], random.Random("park"), Counter()
        self.lift = 0  # added to every height, while a raised trailer is being drawn
        self.walls = {}  # what hangs on each wall, so nothing ends up on top of something else
        self.ties = []  # both ends of every string and wire

    def name(self, what):
        self.count[what] += 1
        return f"looks {what} {self.count[what]}"

    def tie(self, *ends):
        """Note where a string is tied. tools/preview/floating.py checks that there's something there to tie it to."""
        self.ties += [(x, y, z + self.lift) for x, y, z in ends]

    def claim(self, wall, what, a0, a1, z0, z1):
        """Note that something takes up this part of a wall. Building stops if two of these overlap."""
        self.walls.setdefault((wall.rect, wall.side), []).append((what, a0, a1, z0, z1))

    def free(self, wall, a0, a1, z0, z1):
        return not any(a0 < q1 and p0 < a1 and z0 < s1 and r0 < z1 for _, p0, q1, r0, s1 in self.walls.get((wall.rect, wall.side), []))

    def overlaps(self):
        """Every pair of things that share a piece of wall. Must be empty."""
        return [f"On the {side} side of {rect}: the {a[0]} and the {b[0]} overlap" for (rect, side), on in self.walls.items() for n, a in enumerate(on) for b in on[n + 1:]
                if a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]]

    def box(self, box, paint, solid=False):
        x1, y1, z1, x2, y2, z2 = box
        if min(x2 - x1, y2 - y1, z2 - z1) > 0:
            self.world.append(M.block(self.name("box"), (x1, y1, z1 + self.lift, x2, y2, z2 + self.lift), paint, ghost=not solid))

    def prism(self, outline, axis, low, high, paint, solid=False):
        if axis == "z":
            low, high = low + self.lift, high + self.lift
        elif self.lift:
            outline = [(a, z + self.lift) for a, z in outline]
        for ring in M.whole_pieces(outline):
            n, paints = len(outline), paint
            if isinstance(paint, list) and len(ring) < n:  # the sides where it was cut are never seen
                paints = [paint[a] if (a + 1) % n == b else paint[b] if (b + 1) % n == a else "caulk" for a, b in zip(ring, ring[1:] + ring[:1])] + paint[n:]
            self.world.append(M.prism(self.name("prism"), [outline[k] for k in ring], axis, low, high, paints, ghost=not solid))

    def tube(self, x, y, z1, z2, r, paint, sides=8, solid=False):
        self.prism(on_ellipse(x, y, r, r, sides, pi / sides), "z", z1, z2, paint, solid)

    def beam(self, axis, at, low, high, r, paint, sides=8, solid=False):
        """A pipe or log lying along x or y. at is the other two coordinates, sideways then up."""
        self.prism(on_ellipse(*at, r, r, sides, pi / sides), axis, low, high, paint, solid)

    def pole(self, p, q, r, paint, solid=False):
        """A square pole at any slant."""
        p, q = ((*c[:2], c[2] + self.lift) for c in (p, q))
        self.world.append(M.pole(self.name("pole"), p, q, r, paint, not solid))

    def sheet(self, texture, rows, scale=1):
        if self.lift:
            rows = [[(x, y, z + self.lift, *more) for x, y, z, *more in row] for row in rows]
        self.world.append(M.sheet(self.name("sheet"), texture, rows, scale))

    def whole(self, texture, rows):
        """A sheet with one whole picture on it, from edge to edge. Across and down go from 0 to 1 here."""
        self.sheet(texture, M.whole(rows))

    def water(self, texture, rows, scale=1):
        """Water that bullets hit, set up the way Treyarch's maps do it. The game adds the splash and the ripples."""
        self.world.append(M.sheet(self.name("water"), texture, rows, scale, "umbraTarget"))

    def prop(self, kind, x, y, z=0, turn=0, scale=1, solid=False):
        kind = pick(MIXED[kind], x, y, z) if kind in MIXED else kind
        scale *= SIZE.get(kind, 1)
        if kind in MIDDLE:
            x, y, z = (v - scale * m for v, m in zip((x, y, z), turned(turn, (*MIDDLE[kind], 0))))
        kind = kind if kind.startswith(("veh_", "vehicle_", "p6_", "nt_", "dea_", "aml_")) else "p7_" + kind
        assert kind not in BROKEN, kind
        assert kind != "dea_cheeseburger", "the only burgers in the park are the four you can pick up"
        self.things.append(M.model(self.name("prop"), kind, (x, y, z + self.lift), turn, scale, solid))

    @staticmethod
    def shape_of(name):
        """How tall one of our signs is, for every 100 across."""
        return PAINTED[name][2]

    def picture(self, name, wall, a0, a1, z0, z1, d=1.2, frame=DARK_WOOD):
        """One of our own signs, flat on a wall."""
        self.claim(wall, name, a0, a1, z0, z1)
        if frame:
            self.box(wall.box(a0 - 1.6, a1 + 1.6, z0 - 1.6, z1 + 1.6, 0, d - .15), frame)
        ends = ((a1, 0), (a0, 1)) if wall.side in "NW" else ((a0, 0), (a1, 1))
        self.whole("dea_" + name, [[(*wall.spot(a, z, d), 255, u, v) for z, v in ((z0, 1), (z1, 0))] for a, u in ends])

    def words(self, wall, text, a, z, tall, d=2.0, dark=True):
        """Stencil letters on a wall. a is the middle of the line and z the bottom."""
        half = letters_long(text, tall) / 2
        self.claim(wall, f"words {text}", a - half, a + half, z, z + tall)
        self.world += stencil(self.name("words"), wall, text, a, z + self.lift, tall, d, dark)


def letter_wide(c, tall):
    return (GLYPHS[c][2] - GLYPHS[c][1]) * tall / (GLYPHS[c][4] - GLYPHS[c][3]) if c in GLYPHS else tall * .45


def letters_long(text, tall):
    return sum(letter_wide(c, tall) + tall * .14 for c in text) - tall * .14


def stencil(name, wall, text, a, z, tall, d, dark=True):
    size, gap, long = (lambda c: letter_wide(c, tall)), tall * .14, letters_long(text, tall)
    back = -1 if wall.side in "NW" else 1  # these walls run right to left when you face them
    at, out = a - back * long / 2, []
    for n, c in enumerate(text):
        if c in GLYPHS:
            texture, left, right, top, bottom = GLYPHS[c]
            p, q = at, at + back * size(c)
            rows = [[(*wall.spot(e, z, d), 255, u * 4, bottom * 4), (*wall.spot(e, z + tall, d), 255, u * 4, top * 4)] for e, u in ((p, left), (q, right))]
            out.append(M.sheet(f"{name} {n}", WORDS[texture] if dark else texture, rows))
        at += back * (size(c) + gap)
    return out


def trap_points(t):
    """Where a trap's sparks or flames come from: a line of points across the way zombies walk."""
    across = t.x2 - t.x1 >= t.y2 - t.y1
    long = t.x2 - t.x1 if across else t.y2 - t.y1
    n = max(2, round(long / 38))
    line = [(t.x1 if across else t.y1) + long * (k + .5) / n for k in range(n)]
    return [(a, (t.y1 + t.y2) / 2) if across else ((t.x1 + t.x2) / 2, a) for a in line]


def name_on_wall(g):
    """A gun's name in white stencil letters, where its chalk outline would be."""
    b, side = next((b, side) for b in L.TRAILERS for side in "SENW" if Wall(b[1:5], side).yaw == g.yaw and b.x1 <= g.x <= b.x2 and b.y1 <= g.y <= b.y2)
    wall = Wall(b[1:5], side)
    return stencil(f"gun {g.name}", wall, g.name, g.x - b.x1 if side in "SN" else g.y - b.y1, 48, 14, 1.5, dark=False)


# --- Doors --------------------------------------------------------------------------------

PRICE = 30  # how tall the numbers on a gate are
# A gap to look through, under the top rail. The game only sells you a gate if you can see the middle of its button, so the
# button's middle hangs in this gap, where you see it from both sides. Never put anything solid in it
SLOT = 66, 84


def gate(d):
    """A bright yellow gate with its price on a board in the middle of both sides, so nobody mistakes it for a fence, and a gap
    under its top rail to look through."""
    across = d.x2 - d.x1 > d.y2 - d.y1
    long, middle = (d.x2 - d.x1, (d.y1 + d.y2) / 2) if across else (d.y2 - d.y1, (d.x1 + d.x2) / 2)
    put = lambda a0, a1, z0, z1, half: ((d.x1 + a0, middle - half, z0, d.x1 + a1, middle + half, z1) if across else (middle - half, d.y1 + a0, z0, middle + half, d.y1 + a1, z1))
    name, out = f"gate {d.n}", []
    add = lambda what, box, paint: out.append(M.block(f"{name} {what}", box, paint))
    (low, high), middle_of_board = SLOT, 35
    add("panel", put(12, long - 12, 8, low - 4, 3), ("t7_metal_panels_painted_2x1_yellow", 128))
    for k, a in enumerate((0, long - 12)):
        add(f"post {k}", put(a, a + 12, 0, 100, 8), DARK)
    add("top rail", put(12, long - 12, high, 92, 5), DARK)
    add("middle rail", put(12, long - 12, low - 4, low, 5), DARK)
    add("bottom rail", put(12, long - 12, 2, 8, 5), DARK)
    braces = max(1, round(long / 128))
    for k in range(1, braces):
        add(f"brace {k}", put(long * k / braces - 4, long * k / braces + 4, 8, low - 4, 5), DARK)
    rect = (d.x1, middle - 3, d.x2, middle + 3) if across else (middle - 3, d.y1, middle + 3, d.y2)
    for side in ("SN" if across else "WE"):
        wall = Wall(rect, side)
        half = letters_long(str(d.cost), PRICE) / 2 + 9  # the board covers the brace, if there is one behind it
        out.append(M.block(f"{name} board edge {side}", wall.box(long / 2 - half - 2.5, long / 2 + half + 2.5, middle_of_board - PRICE / 2 - 9.5, middle_of_board + PRICE / 2 + 9.5, 0, 3), DARK))
        out.append(M.block(f"{name} board {side}", wall.box(long / 2 - half, long / 2 + half, middle_of_board - PRICE / 2 - 7, middle_of_board + PRICE / 2 + 7, 3, 4), own("paint_cream")))
        out += stencil(f"{name} price {side}", wall, str(d.cost), long / 2, middle_of_board - PRICE / 2, PRICE, 4.2)
    return out


# --- Trailers -----------------------------------------------------------------------------

def porch_door(b):
    """The trailer a porch belongs to, the side it is on, and how far along that side it starts."""
    home = next(t for t in L.TRAILERS if b.y2 == t.y1 and t.x1 <= b.x1 < t.x2 or b.y1 == t.y2 and t.x1 <= b.x1 < t.x2 or b.x1 == t.x2 and t.y1 <= b.y1 < t.y2)
    side = "S" if b.y2 == home.y1 else "N" if b.y1 == home.y2 else "E"
    return home, side, b.x1 - home.x1 if side in "SN" else b.y1 - home.y1


def busy_walls(s):
    """Note every door, window and gun that is already on a trailer, and everything tall that stands against one.
    Returns the stretches of each side where junk can't lean."""
    busy = {}

    def mark(what, x1, y1, x2, y2, room, low=0, high=L.ROOF, real=False):
        """real heights are from the ground. The rest are from the bottom of the trailer, wherever that is."""
        tops = low, high
        for b in L.TRAILERS:
            low, high = (v - (L.LIFT.get(b.name, 0) if real else 0) for v in tops)
            for side in "SENW":
                w = Wall(b[1:5], side)
                flat = {"S": b.y1, "N": b.y2, "W": b.x1, "E": b.x2}[side]
                lo, hi = (y1, y2) if side in "SN" else (x1, x2)
                a0, a1 = (x1 - b.x1, x2 - b.x1) if side in "SN" else (y1 - b.y1, y2 - b.y1)
                if lo - 2 <= flat <= hi + 2 and a1 > 0 and a0 < w.long and (b.name, side) not in JOINED:
                    busy.setdefault((b.name, side), []).append((a0 - room, a1 + room))
                    s.claim(w, what, a0 - room, a1 + room, low, high)
    for name, r in L.WINDOWS.items():
        mark(f"zombie window {name}", *r, 10, 26, 114)
    for name, *r in L.DOORWAYS:
        mark(name, *r, 6, L.FLOOR, L.FLOOR + 98)
    for r in L.GLASS:
        mark("open window", *r, 6, L.FLOOR + 26, L.FLOOR + 102)
    for g in L.GUNS:
        away = [round(v) for v in (cos(radians(g.yaw)), sin(radians(g.yaw)))]
        mark(g.name, g.x - 32 * abs(away[1]), g.y - 32 * abs(away[0]), g.x + 32 * abs(away[1]), g.y + 32 * abs(away[0]), 0, 36, 74)
    for b in L.PROPS:
        if b.kind == "porch":
            home, side, a = porch_door(b)
            s.claim(Wall(home[1:5], side), f"door of {b.name}", a - 3, a + 47, 0, 134)
            busy.setdefault((home.name, side), []).append((a - 3, a + 80))
        elif b.height > 80 and b.kind != "pole":
            mark(b.name, *L.box_round(b), 0, 0, b.height, True)
    for b in L.STEPS + L.RAISED:
        mark(b.name, *b[1:5], 0, 0, b.height, True)
    busy[("Julian's", "W")] = busy[("Julian's addition", "E")] = [(0, 999)]  # where these two join
    return busy


def gaps(s, w, low, high, wide, edge=14, apart=150):
    """Where to put windows this wide: spread evenly along every stretch of the wall that has nothing on it."""
    taken = sorted((a0, a1) for _, a0, a1, z0, z1 in s.walls.get((w.rect, w.side), []) if z0 < high and low < z1)
    out, at = [], edge
    for a0, a1 in [*taken, (w.long - edge, w.long)]:
        room = a0 - at
        n = min(int(room // (wide + 24)), max(1, round(room / apart)))
        out += [at + room * (k + .5) / n - wide / 2 for k in range(n)]
        at = max(at, a1)
    return out


def trailer(s, b, busy):
    """Everything on the outside of a trailer: skirting, corners, windows, a roof and what's on the roof."""
    look, rect, rng = STYLES[b.name], b[1:5], s.rng
    s.lift = L.LIFT.get(b.name, 0)
    burned = b.kind == "burned"
    for side in "SENW":
        w = Wall(rect, side)
        if (b.name, side) in JOINED:
            continue
        s.box(w.box(0, w.long, 0, 26, 0, .6), look.skirt)
        s.box(w.box(-1, w.long + 1, 26, 30, 0, 1.6), look.trim)
        for a in (0, w.long - 4):
            s.box(w.box(a, a + 4, 30, 168, 0, 1.6), look.trim)
        s.box(w.box(-2, w.long + 2, 158, 168, 0, 3), look.trim)
        for a in gaps(s, w, 78, 126, 44):
            s.claim(w, "window", a - 4, a + 48, 78, 126)
            window(s, w, a, 44, 82, 122, look.trim, "burned" if burned else rng.choice(("blinds", "blinds", "dark", "curtain", "curtain", "boards")))
            if not burned and rng.random() < .2 and s.free(w, a + 2, a + 42, 48, 77) and b.kind != "open":  # its back would show indoors
                s.claim(w, "air conditioner", a + 2, a + 42, 48, 77)
                s.prop("ac_unit_wall_mount_01", *w.spot(a + 22, 62, -15), turn=w.yaw + 90)  # most of it is inside the wall
        for _ in range(round(w.long / 70)):
            texture, wide_, tall = rng.choice(STREAKS)
            big, a = rng.uniform(.9, 1.5), rng.uniform(6, max(7, w.long - 80))
            low = max(32, 158 - tall * big)
            if a + wide_ * big < w.long - 5 and s.free(w, a, a + wide_ * big, low, 158):
                rows = [[(*w.spot(e, z, .9), 255, u, v) for z, v in ((low, 1), (158, 0))] for e, u in ((a + wide_ * big, 0), (a, 1))]
                s.whole(texture, rows[:: -1 if side in "NW" else 1])
        for r in L.WINDOWS.values():  # a rough frame round the ones zombies climb out of
            x1, y1, _, x2, y2, _ = w.box(0, w.long, 0, 1, -8, 0)
            if x1 <= r[0] and y1 <= r[1] and x2 >= r[2] and y2 >= r[3]:
                a = (r[0] - rect[0]) if side in "SN" else (r[1] - rect[1])
                for box in ((a - 6, a, 29, 112), (a + 64, a + 70, 29, 112), (a - 9, a + 73, 106, 113), (a - 9, a + 73, 28, 35)):
                    s.box(w.box(*box, 0, 3), DARK_WOOD)
    # A low roof with a ridge along the long way
    x1, y1, x2, y2 = rect
    along = x2 - x1 >= y2 - y1
    lo, hi, c0, c1 = (x1, x2, y1, y2) if along else (y1, y2, x1, x2)
    ends = [0 if b.name == "Julian's" else 8, 8]
    outline = [(c0 - 8, 168), (c1 + 8, 168), (c1 + 8, 171), ((c0 + c1) / 2, 188), (c0 - 8, 171)]
    s.prism(outline, "x" if along else "y", lo - ends[0], hi + ends[1], [look.trim, look.trim, look.roof, look.roof, look.trim, look.trim, look.trim])
    top = lambda a, c: 171 + 17 * (1 - abs(c - (c0 + c1) / 2) / ((c1 - c0) / 2 + 8))
    place = lambda a, c, up=0: ((a, c, top(a, c) + up) if along else (c, a, top(a, c) + up))
    for _ in range(rng.randint(2, 6)):  # old tires stop a roof rattling in the wind
        s.prop("tire_rubber_worn", *place(rng.uniform(lo + 30, hi - 30), rng.uniform(c0 + 24, c1 - 24), 4), turn=(90, rng.uniform(0, 360), 0))
    if burned:
        s.lift = 0
        return
    if rng.random() < .7:
        s.prop("civ_sat_dish", *place(rng.uniform(lo + 60, hi - 60), rng.uniform(c0 + 40, c1 - 40), -4), turn=rng.uniform(150, 240), scale=.7)
    if rng.random() < .5:
        s.prop("p6_antenna_rooftop", *place(rng.uniform(lo + 60, hi - 60), rng.uniform(c0 + 40, c1 - 40), -4), turn=rng.uniform(0, 360), scale=.8)
    a, c = rng.uniform(lo + 80, hi - 80), (c0 + c1) / 2 + rng.choice((-40, 40))
    x, y, z = place(a, c)
    s.tube(x, y, z - 6, z + 26, 5, GREY)
    s.tube(x, y, z + 26, z + 31, 8, DARK)
    s.lift = 0


def window(s, w, a, wide, low, high, trim, kind):
    s.box(w.box(a, a + wide, low, high, 0, .7), {"boards": PLYWOOD, "burned": BLACK, "curtain": BLACK}.get(kind, BLACK))
    for box in ((a - 4, a + wide + 4, low - 4, low), (a - 4, a + wide + 4, high, high + 4), (a - 4, a, low, high), (a + wide, a + wide + 4, low, high)):
        s.box(w.box(*box, 0, 2.4), trim)
    mid = a + wide / 2
    if kind == "blinds":
        s.prop("blinds_01_wide_closed", *w.spot(mid, (low + high) / 2, 1.3), turn=w.yaw + 90, scale=wide / 80)
    elif kind == "curtain":
        for k in (0, 1):
            s.box(w.box(a + k * wide * .62, a + wide * (.38 + k * .62), low, high, .7, 1.3), s.rng.choice((own("curtain_green"), own("wall_peach"), own("curtain_blue"), "t7_cloth_blinds_striped_01_opaque")))
    elif kind == "boards":
        for z in (low + 6, low + 22):
            s.box(w.box(a - 5, a + wide + 5, z, z + 9, 2.4, 3.6), OLD_PLANKS)
    if kind in ("blinds", "dark"):
        s.box(w.box(mid - 1, mid + 1, low, high, .7, 2), trim)


def open_window(s, r):
    """A window you can look and shoot out of. The glass is in a flap that is propped open above it, and nothing
    is left in the hole but Treyarch's invisible clip, which stops people and zombies but not bullets."""
    home, side = next((b, side) for b in L.TRAILERS for side in "SENW" if (b.name, side) not in JOINED
                      and {"S": r[1] == b.y1, "N": r[3] == b.y2, "W": r[0] == b.x1, "E": r[2] == b.x2}[side] and b.x1 <= r[0] and r[2] <= b.x2 and b.y1 <= r[1] and r[3] <= b.y2)
    w, trim = Wall(home[1:5], side), STYLES[home.name].trim
    s.lift = L.LIFT.get(home.name, 0)
    a0, a1 = (r[0] - home.x1, r[2] - home.x1) if side in "SN" else (r[1] - home.y1, r[3] - home.y1)
    low, high = L.FLOOR + 32, L.FLOOR + 96
    for box in ((a0 - 5, a0, low - 5, high + 5), (a1, a1 + 5, low - 5, high + 5), (a0, a1, high, high + 5)):  # the frame, outside then inside
        s.box(w.box(*box, 0, 2.4), trim)
        s.box(w.box(*box, -9.4, -8), DARK_WOOD)
    s.box(w.box(a0 - 7, a1 + 7, low - 4, low, -11, 5), trim)
    for box in ((a0, a0 + 1, low, high), (a1 - 1, a1, low, high), (a0, a1, high - 1, high)):
        s.box(w.box(*box, -8, 0), trim)
    # The flap leans out from its hinge at the top
    lean, long = radians(66), 58
    out, down = long * sin(lean), long * cos(lean)
    flat = w.side in "SN"
    base = {"S": home.y1, "N": home.y2, "W": home.x1, "E": home.x2}[side]
    away = 1 if side in "NE" else -1
    start = home.x1 if flat else home.y1

    def slab(p0, p1, q0, q1, thick, paint):
        """Part of the flap: from p0 to p1 along the wall, and from q0 to q1 of the way down it."""
        d0, z0, d1, z1 = 3 + out * q0, high + 3 - down * q0, 3 + out * q1, high + 3 - down * q1
        s.prism([(base + away * d0, z0), (base + away * d1, z1), (base + away * d1, z1 + thick), (base + away * d0, z0 + thick)], "x" if flat else "y", start + p0, start + p1, paint)
    if r == places.HATCH:  # the bar has an awning here instead
        s.lift = 0
        return
    slab(a0 + 3, a1 - 3, .06, .94, .5, "t7_glass_dirty_streaks_02")
    for box in ((a0, a1, 0, .06), (a0, a1, .94, 1), (a0, a0 + 3, .06, .94), (a1 - 3, a1, .06, .94)):
        slab(*box, 1.8, trim)
    for a in (a0 + 1, a1 - 2.5):  # two sticks hold it up
        d1, z1 = 3 + out * .8, high + 3 - down * .8
        s.prism([(base + away * 3, low + 14), (base + away * 4.4, low + 13), (base + away * (d1 + 1), z1), (base + away * d1, z1 + .6)], "x" if flat else "y", start + a, start + a + 1.5, GREY)
    # Curtains pushed to each side, on a rail
    cloth = s.rng.choice((own("curtain_green"), own("wall_peach"), own("curtain_blue"), own("paint_maroon")))
    left, right = max(9, a0 - 16), min(w.long - 9, a1 + 16)  # but not through the wall of the next room
    s.box(w.box(left, right, high + 7, high + 8.5, -12.5, -11), GREY)
    chests = [i for i in L.ITEMS if i.kind == "box"]
    for a, to in ((left + 2, a0 + 5), (a1 - 5, right - 2)):
        x, y, _ = w.spot((a + to) / 2, 0, -12)
        if any(hypot(x - i.x, y - i.y) < 72 for i in chests):
            continue  # it would hang in the mystery box
        for k in range(5):
            p = a + (to - a) * k / 5
            s.box(w.box(p, p + (to - a) / 5, low - 12, high + 7, -12.6 - k % 2 * 1.2, -11.4 - k % 2 * 1.2), cloth)
    s.lift = 0


def railing(s, r, z=L.FLOOR):
    """An open deck railing, so you can see and shoot between the bars."""
    x1, y1, x2, y2 = r
    across = x2 - x1 >= y2 - y1
    long, mid = (x2 - x1, (y1 + y2) / 2) if across else (y2 - y1, (x1 + x2) / 2)
    put = lambda a0, a1, z0, z1, half: s.box((x1 + a0, mid - half, z + z0, x1 + a1, mid + half, z + z1) if across else (mid - half, y1 + a0, z + z0, mid + half, y1 + a1, z + z1), DARK_WOOD if half > 1.4 else PLANKS, True)
    posts = max(1, round(long / 58))
    for k in range(posts + 1):
        a = min(max(0, long * k / posts - 2), long - 4)
        put(a, a + 4, 0, 34, 2)
    put(0, long, 32, 34.5, 3)
    put(0, long, 4, 6.5, 1.5)
    n = max(1, round(long / 7.5))
    for k in range(1, n):
        put(long * k / n - .8, long * k / n + .8, 6.5, 32, .8)


def porch(s, b):
    """A little landing with steps down one side, and a front door behind it that doesn't open."""
    home, side, a = porch_door(b)
    look, w = STYLES[home.name], Wall(home[1:5], side)
    deep = b.y2 - b.y1 if side in "SN" else b.x2 - b.x1
    s.box(w.box(a, a + 44, 42, 46, 0, deep), DECK, solid=True)
    for p, q in ((1, 2), (39, 2), (1, deep - 6), (39, deep - 6)):
        s.box(w.box(a + p, a + p + 4, 0, 42, q, q + 4), DARK_WOOD)
    for p in (1, 39):
        s.box(w.box(a + p, a + p + 3, 46, 82, deep - 5, deep - 2), DARK_WOOD)
    s.box(w.box(a, a + 44, 80, 83, deep - 6, deep - 1), DARK_WOOD)
    x, y, _ = w.spot(a + 22, 0, deep - 1)  # lattice round the bottom, along the front and the end without steps
    s.prop("dea_lattice", x, y, .3, w.yaw + 90, 44 / 48)
    x, y, _ = w.spot(a + .4, 0, deep / 2)
    s.prop("dea_lattice", x, y, .3, w.yaw, min(1.02, deep / 48))
    for k in range(3):
        s.box(w.box(a + 44 + 12 * k, a + 56 + 12 * k, 0, 34 - 12 * k, 2, deep - 2), CONCRETE, solid=True)
    s.box(w.box(a + 4, a + 40, 48, 126, 0, 1.4), own(s.rng.choice(("paint_red", "paint_blue", "paint_green", "paint_brown", "paint_teal"))))
    for box in ((a, a + 4, 46, 130), (a + 40, a + 44, 46, 130), (a, a + 44, 126, 131)):
        s.box(w.box(*box, 0, 2.6), look.trim)
    s.box(w.box(a + 12, a + 32, 96, 116, 1.4, 2), BLACK)
    s.box(w.box(a + 34, a + 37, 84, 87, 1.4, 4), DARK)


# --- Fences and what grows ----------------------------------------------------------------

def fence(s, kind, r):
    x1, y1, x2, y2 = r
    along = x2 - x1 >= y2 - y1
    long, mid = (x2 - x1, (y1 + y2) / 2) if along else (y2 - y1, (x1 + x2) / 2)
    at = lambda a, c=0.0: ((x1 + a, mid + c) if along else (mid + c, y1 + a))
    if kind == "hedge":
        n = max(1, round(long / 104))
        for k in range(n):
            x, y = at(long * (k + .5) / n, s.rng.uniform(-4, 4))
            s.prop("foliage_hedge_box_128_48_60_vibrant", x, y, -4, (0 if along else 90) + s.rng.uniform(-3, 3) + s.rng.choice((0, 180)), min(1.15, long / n / 118 + .12) * s.rng.uniform(.95, 1.25))
        return
    posts = max(1, round(long / 96))
    for k in range(posts + 1):
        x, y = at(long * k / posts)
        if kind == "chain":
            s.tube(x, y, 0, 100, 1.6, GREY, 6)
        elif kind == "wood":
            for c in (-10, 10):
                x, y = at(min(max(long * k / posts, 3), long - 3), c)
                s.box((x - 3, y - 3, 0, x + 3, y + 3, 100), DARK_WOOD)
        else:
            for c in (-9.5, 9.5):
                x, y = at(min(max(long * k / posts, 3), long - 3), c)
                s.box((x - 2, y - 2, 0, x + 2, y + 2, 104), RUSTY)
    lines = {"chain": ((97, 99, 1),), "wood": ((20, 25, 10), (74, 79, 10), (96, 98, 10)), "metal": ((30, 33, 9.4), (82, 85, 9.4))}[kind]
    for low, high, half in lines:
        (xa, ya), (xb, yb) = at(0, -half), at(long, half)
        s.box((xa, ya, low, xb, yb, high), GREY if kind == "chain" else RUSTY if kind == "metal" else DARK_WOOD)
    if kind == "chain":
        for facing in (1, -1):
            n = max(1, round(long / 256))
            rows = [[(*at(long * k / n, facing * .2), z, 255, long * k / n, -z) for z in (0, 97)] for k in (range(n + 1) if (facing > 0) == along else range(n, -1, -1))]
            s.sheet(LINK[0], rows)


def plants(s, scene):
    """Weeds along every wall and fence, and tufts out on the grass, but never on a path or in front of something you use."""
    ground, rng = scene["open_ground"], s.rng
    clear = [(i.x, i.y, 80) for i in L.ITEMS] + [(g.x, g.y, 64) for g in L.GUNS]
    clear += [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 72) for r in [*L.WINDOWS.values(), *(d[1:] for d in L.DOORWAYS)]]
    solid = L.TRAILERS + [b._replace(**dict(zip(("x1", "y1", "x2", "y2"), L.box_round(b)))) for b in L.PROPS] + L.RAISED + L.STEPS + L.SHEDS + [y for y in L.YARDS]
    for d in L.DOORS:
        clear += [((d.x1 + d.x2) / 2 + a, (d.y1 + d.y2) / 2 + b, 90) for a in range((d.x1 - d.x2) // 2, (d.x2 - d.x1) // 2 + 1, 64) for b in range((d.y1 - d.y2) // 2, (d.y2 - d.y1) // 2 + 1, 64)]
    free = lambda x, y: not any(hypot(x - a, y - b) < r for a, b, r in clear) and not any(b.x1 - 12 < x < b.x2 + 12 and b.y1 - 12 < y < b.y2 + 12 for b in L.SHEDS) and not any(b.x1 - 4 < x < b.x2 + 4 and b.y1 - 4 < y < b.y2 + 4 for b in solid) and not (PIER[0] - 40 < x and PIER[1] - 20 < y < PIER[3] + 20)
    middle = lambda c: (L.GX + 8 * c[0] + 4, L.GY + 8 * c[1] + 4)
    dusty = scene["ground"]["dump_zone"] | scene["ground"]["still_zone"] | scene["ground"]["lane_zone"]
    kinds = ("foliage_grass_tall_cluster_sml", "foliage_grass_tussock_green_2", "3arc_park_grass", "foliage_grass_tall_cluster_sml", "foliage_fern_sword_medium", "foliage_grass_flowers")
    for c in sorted(ground):
        i, j = c
        near = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) not in ground]
        x, y = middle(c)
        if near and rng.random() < (.05 if c in dusty else .13) and free(x, y):
            a, b = near[0]
            kind = rng.choice(kinds if c not in dusty else kinds[:2])
            s.prop(kind, x + a * rng.uniform(-6, 5) + rng.uniform(-4, 4), y + b * rng.uniform(-6, 5) + rng.uniform(-4, 4), 0, rng.uniform(0, 360), rng.uniform(.55, 1.05))
        elif not near and c not in dusty and rng.random() < .0035 and free(x, y) and not any(q[0] - 10 < x < q[2] + 10 and q[1] - 10 < y < q[3] + 10 for q in ROADS):
            kind = rng.choice(("foliage_grass_tussock_green_2", "3arc_park_grass", "foliage_grass_flowers", "foliage_plant_clover_patch_01", "foliage_plant_clover_patch_01"))
            if "clover" not in kind or not any(b.x1 - 46 < x < b.x2 + 46 and b.y1 - 46 < y < b.y2 + 46 for b in L.SHEDS):  # clover spreads, and would come up through the floor
                s.prop(kind, x, y, 0, rng.uniform(0, 360), rng.uniform(.5, .95) if "clover" not in kind else rng.uniform(.8, 1.5))


ROADS = [(-176, -1872, 176, 2432), (-2432, 512, -160, 768), (-736, -240, -160, 96), (-2016, -2848, 992, -1888), (1104, -2864, 2096, -2064),
         (1232, -2064, 1392, -1808), (1104, -1792, 1392, 224), (1104, 352, 1472, 1824), (-1488, -336, -1328, 512), (-2032, 1392, -1808, 1888), (-1712, 2160, -400, 2320)]


def ground_cover(s):
    """Gravel where people drive and walk, worn into the grass with soft edges."""
    rng = s.rng
    for n, (x1, y1, x2, y2) in enumerate(ROADS):
        nx, ny = max(4, round((x2 - x1) / 56)), max(4, round((y2 - y1) / 56))
        soft = 72
        edge = lambda x, y: min(x - x1, x2 - x, y - y1, y2 - y)
        rows = [[(x, y, .3 + n * .02, 255 * min(1, max(0, (edge(x, y) + (rng.uniform(-22, 14) if 0 < edge(x, y) < soft else 0)) / soft * 1.25)), x, -y)
                 for y in (y1 + (y2 - y1) * k / ny for k in range(ny + 1))] for x in (x1 + (x2 - x1) * k / nx for k in range(nx + 1))]
        for a in range(0, nx, 12):  # Treyarch keeps sheets under about 1,600 corners
            for b in range(0, ny, 60):
                s.sheet(GRAVEL_OVER, [r[b:b + 61] for r in rows[a:a + 13]], .55)
    for (x1, y1, x2, y2), along in ((ROADS[0], "y"), (ROADS[1], "x"), (ROADS[4], "x"), (ROADS[8], "y")):
        middle, lo, hi = ((x1 + x2) / 2, y1 + 60, y2 - 60) if along == "y" else ((y1 + y2) / 2, x1 + 60, x2 - 60)
        n = round((hi - lo) / 64)
        for off in (-34, 34):
            line = [(lo + (hi - lo) * k / n, middle + off + 14 * sin(k * .55) + rng.uniform(-2, 2)) for k in range(n + 1)]
            solid = lambda k, side: 0 if k in (0, n) or abs(side) > 9 else 130
            tread = lambda side: M.COPY * (.5 + side / 26.7)  # the picture is one tire wide, so one copy goes across each track
            if along == "y":
                rows = [[(m + side, a, .55, solid(k, side), tread(side), -a, side, -a) for k, (a, m) in enumerate(line)] for side in (-15, -7, 7, 15)]
            else:
                rows = [[(a, m + side, .55, solid(k, side), tread(side), a, side, a) for side in (-15, -7, 7, 15)] for k, (a, m) in enumerate(line)]
            s.sheet(RUTS, rows)
    for b in L.PROPS:
        if (b.kind in models.LOOKS or b.kind == "flipped") and b.kind not in ("boat_red", "boat_green", "camper_mint"):
            x, y, r = (b.x1 + b.x2) / 2 + rng.uniform(-30, 30), (b.y1 + b.y2) / 2 + rng.uniform(-20, 20), rng.uniform(40, 62)
            s.whole(OIL, [[(x + a * r, y + c * r, .6, 255, (1 + a) / 2, (1 - c) / 2) for c in (-1, 1)] for a in (-1, 1)])
    # Bare dirt round the steps, porches, tables and machines, and here and there on the grass
    worn = [((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 110) for b in L.STEPS + [p for p in L.PROPS if p.kind in ("porch", "table", "fire", "beans", "hut", "burger", "flipped", *models.LOOKS)]]
    worn += [(i.x, i.y, 80) for i in L.ITEMS if i.kind == "perk"] + [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 90) for r in L.WINDOWS.values()]
    worn += [(rng.uniform(-2300, 1400), rng.uniform(-1700, 2450), rng.uniform(60, 130)) for _ in range(46)]
    for x, y, r in worn:
        if not on_the_lake(x + r, y):
            patch(s, DIRT_OVER, x, y, r)


def rounded(points, closed, times=2):
    """The same path with its corners worn off, the way feet do it."""
    for _ in range(times):
        out = [] if closed else [points[0]]
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1] if closed else points[1:]):
            out += [(ax * .75 + bx * .25, ay * .75 + by * .25), (ax * .25 + bx * .75, ay * .25 + by * .75)]
        points = out if closed else out + [points[-1]]
    return points


def trails(s, scene):
    """Paths trodden into the ground along every loop, so you can see where to run."""
    rng, ground = s.rng, scene["open_ground"]
    level = lambda x, y: L.cell(x, y) in ground and L.floor_at(x, y) == 0
    roads = [(x1 + 40, y1 + 40, x2 - 40, y2 - 40) for x1, y1, x2, y2 in ROADS]
    for n, route in enumerate(L.ROUTES):
        path, line = rounded(list(route.points), route.closed), []
        for (ax, ay), (bx, by) in zip(path, path[1:] + path[:1] if route.closed else path[1:]):
            steps = max(1, round(hypot(bx - ax, by - ay) / 30))
            line += [(ax + (bx - ax) * k / steps, ay + (by - ay) * k / steps) for k in range(steps)]
        if route.closed:
            line.append(line[0])
        half, wander, faint = rng.uniform(25, 31), rng.uniform(0, 6), []
        rows = []
        for k, (x, y) in enumerate(line):
            (ax, ay), (bx, by) = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
            long = hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / long, (bx - ax) / long
            wide = half * (1 + .16 * sin(k * .7 + wander) + rng.uniform(-.07, .07))
            sure = level(x, y) and all(level(x + nx * v, y + ny * v) for v in (-wide, wide))
            on_road = any(x1 < x < x2 and y1 < y < y2 for x1, y1, x2, y2 in roads)
            strong = (0 if not sure or not route.closed and k in (0, len(line) - 1) else 96 if on_road else 196) * (.84 + .16 * sin(k * .37 + 2 * wander))
            rows.append([(x + nx * wide * v, y + ny * wide * v, .62 + .011 * n, strong * a, (x + nx * wide * v), -(y + ny * wide * v)) for v, a in ((-1, 0), (-.62, .8), (0, 1), (.62, .8), (1, 0))])  # right to left, so it faces up
        for a in range(0, len(rows) - 1, 60):
            if any(p[3] for row in rows[a:a + 61] for p in row):
                s.sheet(DIRT_OVER, rows[a:a + 61])


def patch(s, texture, x, y, r, z=.2):
    n, rng = 6, s.rng
    wobble = [rng.uniform(.75, 1.1) for _ in range(8)]
    rows = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            a, b = (i / n * 2 - 1), (j / n * 2 - 1)
            far = hypot(a, b) / wobble[(i * 3 + j) % 8]
            row.append((x + a * r, y + b * r, z, 235 * max(0, min(1, (1 - far) * 1.8)) if 0 < i < n and 0 < j < n else 0, x + a * r, -(y + b * r)))
        rows.append(row)
    s.sheet(texture, rows)


WOOD = [("foliage_tree_spruce_norway_thicktall", 1, 1.7), ("foliage_tree_spruce_norway_tall", 1, 1.6), ("foliage_tree_spruce_norway_thicktall", 1.2, 1.9), ("foliage_tree_birch_med_green", .55, .8),
        ("foliage_tree_birch_sml_green", .85, 1.3), ("foliage_tree_ponderosa_pine_tall", .75, 1.1)]


def outside(s, scene):
    """Beyond the fence: a wood all round, the lake, and the far shore."""
    rng, near = s.rng, scene["open_ground"]
    for n, r in enumerate(FAR_SHORE):
        s.box((*r[:2], -16, *r[2:], 0), (GRASS, *(SOIL,) * 4, SOIL), solid=True)
    for x1, y1, x2, y2 in ((1504, -1984, 3328, 4160), (2176, -2496, 3328, -1984)):
        nx, ny = round((x2 - x1) / 192), round((y2 - y1) / 192)
        s.water(LAKE, [[(x, y, -12, 255, x, -y) for y in (y1 + (y2 - y1) * k / ny for k in range(ny + 1))] for x in (x1 + (x2 - x1) * k / nx for k in range(nx + 1))], 24)
        s.box((x1, y1, -52, x2, y2, -12.5), "clip_water", solid=True)
        s.box((x1, y1, -60, x2, y2, -52), SOIL, solid=True)
    # The bank slopes down into the water
    for (x1, y1, x2, y2) in ((1504, -1984, 1504, 256), (1568, 256, 1568, 608), (1760, 608, 1760, 1344), (1760, 1472, 1760, 1920), (1504, 1920, 1504, 4160)):
        s.prism([(x1, 0), (x1 + 72, -52), (x1, -52)], "y", y1, y2, SAND, solid=True)
    s.prism([(256, 0), (208, -52), (256, -52)], "x", 1504, 1568, SAND, solid=True)
    s.prism([(608, 0), (560, -52), (608, -52)], "x", 1568, 1760, SAND, solid=True)
    s.prism([(1920, 0), (1968, -52), (1920, -52)], "x", 1504, 1760, SAND, solid=True)
    s.prism([(-1984, 0), (-1920, -52), (-1984, -52)], "x", 1504, 2176, SAND, solid=True)
    s.prism([(2176, 0), (2248, -52), (2176, -52)], "y", -2496, -1984, SAND, solid=True)
    s.prism([(-2496, 0), (-2424, -52), (-2496, -52)], "x", 2176, 3328, SAND, solid=True)
    s.prism([(3328, 0), (3248, -52), (3328, -52)], "y", -2496, 4160, SAND, solid=True)
    for _ in range(90):  # reeds and stones at the water's edge
        y = rng.uniform(-1900, 1900)
        x = 1488 if y < 256 else 1552 if y < 608 else 1744
        if not (PIER[1] - 60 < y < PIER[3] + 60):
            kind, off, z = rng.choice(("foliage_grass_tall_cluster_med", "foliage_grass_tall_cluster_sml", "3arc_park_grass_tall")), rng.uniform(4, 40), rng.uniform(-16, -4)
            s.prop(kind, x + off, y, min(z, -.72 * (off - 16)), rng.uniform(0, 360), rng.uniform(.6, 1))  # no higher than the slope it grows on
    for _ in range(26):
        y = rng.uniform(-1900, 1300)
        x = 1488 if y < 256 else 1552 if y < 608 else 1744
        s.prop("cai_rock_park_01", x + rng.uniform(20, 60), y, rng.uniform(-60, -44), rng.uniform(0, 360), rng.uniform(.4, .75))
    # Posts and a rail on the dock
    x1, y1, x2, y2 = PIER
    for k in range(6):
        x = x1 + 24 + k * (x2 - x1 - 40) / 5
        for y in (y1 - 5, y2 + 5):
            s.tube(x, y, -52, 34, 5, DARK_WOOD)
    # Trees: thick just past the fence, thinner further out, and a line along the far shore
    spots = []

    def tree(x, y, gap, kind, low, high):
        if all(hypot(x - a, y - b) > gap for a, b in spots):
            spots.append((x, y))
            s.prop(kind, x, y, -6, rng.uniform(0, 360), rng.uniform(low, high))
    cell = lambda x, y: (int((x - L.GX) // 8), int((y - L.GY) // 8))
    crowded = {(i // 8, j // 8) for i, j in near}
    clear_of_park = lambda x, y, n: not any((cell(x, y)[0] // 8 + a, cell(x, y)[1] // 8 + b) in crowded for a in range(-n, n + 1) for b in range(-n, n + 1))
    homes = [b[1:5] for b in L.TRAILERS]
    roomy = lambda x, y, by: not any(r[0] - by < x < r[2] + by and r[1] - by < y < r[3] + by for r in homes)
    for _ in range(5200):
        x, y = rng.uniform(-3950, 1440), rng.uniform(-4300, 3980)
        if clear_of_park(x, y, 2) and roomy(x, y, 130):
            far = min(abs(x - max(-2560, min(1500, x))) + abs(y - max(-2944, min(2620, y))), 1400)
            tree(x, y, 150 + far * .16, *rng.choice(WOOD))
    for _ in range(1600):  # smaller ones fill the gaps lower down
        x, y = rng.uniform(-3000, 1440), rng.uniform(-3300, 3000)
        if clear_of_park(x, y, 1) and roomy(x, y, 50):
            tree(x, y, 92, *rng.choice((("foliage_tree_spruce_norway_medium", .7, 1.2), ("foliage_tree_spruce_norway_sapling", 1.4, 3), ("foliage_fern_sword_medium", 1, 1.7), ("foliage_tree_birch_sml_green", .55, .8))))
    for k in range(34):
        tree(3420 + rng.uniform(0, 330), -2400 + k * 190 + rng.uniform(-60, 60), 100, *rng.choice(WOOD))
    for k in range(16):
        tree(2260 + k * 96 + rng.uniform(-30, 30), -2700 + rng.uniform(-500, 60), 130, *rng.choice(WOOD))


# --- Things inside the invisible blocks ---------------------------------------------------

class Local:
    """Draws inside a prop's box: u runs along its longer side from 0 to 1, v across it, and z is up."""
    def __init__(self, s, b, base=0):
        self.s, self.b, self.base = s, b, base
        self.along = b.x2 - b.x1 >= b.y2 - b.y1
        self.long, self.wide = max(b.x2 - b.x1, b.y2 - b.y1), min(b.x2 - b.x1, b.y2 - b.y1)
        self.turn = 0 if self.along else 90

    def at(self, a, c):
        """a and c are inches from the low corner, along and across."""
        return (self.b.x1 + a, self.b.y1 + c) if self.along else (self.b.x1 + c, self.b.y1 + a)

    def box(self, a0, a1, c0, c1, z0, z1, paint, solid=True):
        (xa, ya), (xb, yb) = self.at(a0, c0), self.at(a1, c1)
        self.s.box((min(xa, xb), min(ya, yb), self.base + z0, max(xa, xb), max(ya, yb), self.base + z1), paint, solid)

    def side(self, outline, c0, c1, paint, solid=True):
        """An outline seen from the side, (along, up), as thick as c0 to c1."""
        lo = self.b.x1 if self.along else self.b.y1
        off = self.b.y1 if self.along else self.b.x1
        self.s.prism([(lo + a, self.base + z) for a, z in outline], "y" if self.along else "x", off + c0, off + c1, paint, solid)

    def wheel(self, a, c, r=13, thick=9):
        lo, off = (self.b.x1, self.b.y1) if self.along else (self.b.y1, self.b.x1)
        self.s.beam("y" if self.along else "x", (lo + a, self.base + r), off + c, off + c + thick, r, RUBBER, 12, solid=True)
        self.s.beam("y" if self.along else "x", (lo + a, self.base + r), off + c - .6, off + c + thick + .6, r * .5, GREY, 10, solid=True)

    def prop(self, kind, a, c, z=0, turn=0, scale=1, solid=True):
        t = (turn[0], turn[1] + self.turn, turn[2]) if isinstance(turn, tuple) else turn + self.turn
        self.s.prop(kind, *self.at(a, c), self.base + z, t, scale, solid)

    def wall(self, side):
        return Wall(self.b[1:5], side)


def net(s, x, y, z, yaw, wide, deep, tall):
    """A hockey net. yaw is the way its mouth faces."""
    dx, dy, half, shelf = cos(radians(yaw)), sin(radians(yaw)), wide / 2, deep * .42
    at = lambda back, side, up: (x + dx * (deep / 2 - back) - dy * side, y + dy * (deep / 2 - back) + dx * side, z + up)
    red, r = own("paint_red"), 1.3
    frame = [((1.5, -half, tall - r), (1.5, half, tall - r)), ((shelf, -half, tall - r), (shelf, half, tall - r)), ((deep - 1, -half * .9, r), (deep - 1, half * .9, r)), ((1.5, 0, tall - r), (deep - 1, 0, r))]
    for e in (-half, half):
        frame += [((1.5, e, 0), (1.5, e, tall)), ((1.5, e, tall - r), (shelf, e, tall - r)), ((1.5, e, r), (deep - 1, e * .9, r)), ((shelf, e, tall - r), (deep - 1, e * .9, r))]
    for n, (p, q) in enumerate(frame):
        s.pole(at(*p), at(*q), r if n != 3 else .8, red)
    n = 6
    panels = [[[(shelf, half * e, tall - 2), (deep * .8, half * e * (.95 + .02 * abs(e)), tall * .42), (deep - 2, half * e * .9, 1)] for e in (k / n * 2 - 1 for k in range(n + 1))],  # the back sags
              [[(2, half * e, tall - 2), (shelf, half * e, tall - 2)] for e in (-1, 1)]]
    panels += [[[(back, e * (1 - .1 * back / deep), 0), (back, e * (1 - .1 * back / deep), top)] for back, top in ((2, tall - 2), (shelf, tall - 2), (deep * .8, tall * .42), (deep - 2, 1))] for e in (-half, half)]
    for rows in panels:
        rows = [[(*at(*p), 255, p[1] + p[0], -p[2] - p[0]) for p in row] for row in rows]
        s.sheet(NETTING, rows, .4)
        s.sheet(NETTING, rows[::-1], .4)


def table(p):
    n, w = p.long, p.wide
    for c in (w * .5 - 14, w * .5 - 4.5, w * .5 + 5):
        p.box(4, n - 4, c, c + 9, 29, 31, PLANKS)
    for c in (2, w - 12):
        p.box(4, n - 4, c, c + 10, 16, 18, PLANKS)
    for a in (18, n - 22):
        p.box(a, a + 4, 2, w - 2, 12, 15, DARK_WOOD)
        for lean in (0, 1):
            x0, x1 = (w * .5 - 24, w * .5 - 6) if lean == 0 else (w * .5 + 20, w * .5 + 2)
            p.box(a, a + 4, min(x0, x1), min(x0, x1) + 5, 0, 29, DARK_WOOD)
            p.box(a, a + 4, max(x0, x1), max(x0, x1) + 4, 12, 29, DARK_WOOD)


def shed(p, paint, roof, trim, sign=""):
    n, w, h = p.long, p.wide, p.b.height
    p.box(4, n - 4, 4, w - 4, 0, h - 22, paint)
    lo, off = (p.b.x1, p.b.y1) if p.along else (p.b.y1, p.b.x1)
    p.s.prism([(off - 2, h - 24), (off + w + 2, h - 24), (off + w + 2, h - 20), (off + w / 2, h), (off - 2, h - 20)], "x" if p.along else "y", lo - 2, lo + n + 2, [trim, trim, roof, roof, trim, paint, paint], True)
    for a in (3, n - 7):
        for c in (3, w - 7):
            p.box(a, a + 4, c, c + 4, 0, h - 22, trim)


def dress_prop(s, b):
    indoors = any(t.kind == "open" and t.x1 <= b.x1 and b.x2 <= t.x2 and t.y1 <= b.y1 and b.y2 <= t.y2 for t in L.TRAILERS)
    p, rng, kind = Local(s, b, L.floor_at(b.x1 + 4, b.y1 + 4) if indoors else 0), s.rng, b.kind
    n, w, h = p.long, p.wide, b.height
    if kind in models.LOOKS:
        turn = NOSE.get(b.name, rng.choice((0, 180))) + b.turn + rng.uniform(-1.2, 1.2)
        p.prop("dea_" + kind, n * .5, w * .5, 0, turn)
        if kind in setpieces.ON_CARS:
            setpieces.ON_CARS[kind](s, *p.at(n * .5, w * .5), turn)
    elif kind in places.PLACES:
        places.PLACES[kind](s, b)
    elif kind in clutter.KINDS:
        clutter.KINDS[kind](s, b)
    elif kind in SETS:
        SETS[kind](s, b)
    elif kind == "shedwall":
        pass  # tools/grounds.py draws each shed at once
    elif kind == "boards":
        pass  # tools/places.py draws the whole guest shed at once
    elif kind == "rowboat":
        p.prop("boat_small_01", n * .5, w * .5, 0, 4, 1.1)
    elif kind == "table":
        p.prop("dea_picnic", n * .5, w * .5, 0, 0, n / 128)
    elif kind == "net":
        net(s, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 0, b.turn, n - 4, w - 4, h)
    elif kind == "couch":
        p.prop("couch_modern_leather_dirty", 70, w * .5, 0, 180)
        p.box(n - 42, n - 6, 14, w - 14, 0, h, WHITE)
        p.box(n - 41, n - 7, 12, 14, 24, h - 2, own("paint_cream"))
        p.box(n - 41, n - 7, 12, 14, 3, 22, own("paint_cream"))
    elif kind == "lumber":
        for z in range(4):
            for c in range(4):
                p.prop("wood_plank_rustic01_2x12x96", n * .5 + rng.uniform(-14, 14), 9 + c * 14.5, 3 + z * 7, rng.uniform(-2, 2), 1.6)
        for a in (30, n - 34):
            p.box(a, a + 5, 2, w - 2, 0, 2, DARK_WOOD)
            for z in range(3):  # sticks between the layers, so the wood can dry
                p.box(a, a + 3, 3, w - 3, 4.6 + z * 7, 8.4 + z * 7, OLD_PLANKS, False)
        p.box(12, n - 12, 4, w - 4, 26, 28, ("t7_wood_plywood_bare", 128))
    elif kind == "tires":
        for k in range(max(2, round(n / 34))):
            a, c = 18 + k * (n - 36) / max(1, round(n / 34) - 1), w * .5 + rng.uniform(-10, 10)
            for z in range(rng.randint(3, 6)):
                p.prop("tire_rubber_worn", a + rng.uniform(-2, 2), c + rng.uniform(-2, 2), 4 + z * 6.6, (90, rng.uniform(0, 360), 0), 1.1)
    elif kind == "drums":
        for k in range(max(3, round(n * w / 1500))):
            a, c = rng.uniform(14, n - 14), rng.uniform(14, w - 14)
            p.prop(rng.choice(("barrel_metal_55gal_blue", "barrel_metal_55gal_green_drk", "barrel_metal_55gal_blue_lt")), 14 + (k * 27) % (n - 28), 16 + (k * 41) % (w - 32), 0, rng.uniform(0, 360))
    elif kind == "carts":
        for k in range(3):
            a = 16 + k * (n - 40) / 2
            p.box(a, a + 30, 20, w - 24, 14, 16, GREY)
            for c in (20, w - 26):
                p.side([(a, 16), (a + 30, 16), (a + 34, 38), (a - 2, 38)], c, c + 1, LINK, False)
            for q in (a + 2, a + 26):
                p.wheel(q, 22, 4, 3)
                p.wheel(q, w - 30, 4, 3)
    elif kind == "flowers":
        for box in ((0, n, 0, 6), (0, n, w - 6, w), (0, 6, 6, w - 6), (n - 6, n, 6, w - 6)):
            p.box(*box, 0, h, PLANKS)
        p.box(6, n - 6, 6, w - 6, 0, h - 5, SOIL)
        for _ in range(110):
            p.prop(rng.choice(("foliage_grass_flowers", "foliage_plant_lion_ear_flower_medium", "foliage_grass_flowers")), rng.uniform(20, n - 20), rng.uniform(20, w - 20), h - 6, rng.uniform(0, 360), rng.uniform(.7, 1.1), False)
        p.prop("cai_rock_park_01", n * .5, w * .5, h - 8, 30, .8)
    elif kind == "scrap":  # flattened cars, stacked the way a scrapyard does
        for k, stack in enumerate((("sedan_flat", "wagon_flat", "hatch_flat", "sedan_flat"), ("wagon_flat", "hatch_flat", "sedan_flat"), ("hatch_flat", "sedan_flat", "wagon_flat", "hatch_flat"))):
            for z, car in enumerate(stack):
                s.prop("dea_" + car, b.x1 + 56 + k * 104 + rng.uniform(-3, 3), (b.y1 + b.y2) / 2 + rng.uniform(-9, 9), z * 23.5, rng.choice((90, 270)) + rng.uniform(-5, 5), 1, True)
    elif kind == "junk":
        junk(p, 210)
    elif kind == "cab":
        p.prop("veh_t7_civ_truck_semi_cab_dead", n * .5, w * .5, 0, 180)
    elif kind == "pump":
        shed(p, "t7_brick_worn_dirty_tan", RUST, RUSTY)
        south, east = p.wall("S"), p.wall("E")
        s.box(south.box(100, 148, 0, 92, -4, -2), own("paint_green"))
        s.words(south, "PUMP HOUSE", 128, 96, 12, -3.4, dark=False)
        s.box(east.box(70, 186, 2, 108, -4, -2.4), DARK)
        for y in (84, 172):
            x, yy, _ = east.spot(y, 0, 2)
            s.tube(x, yy, 0, 112, 3, GREY)
        s.words(east, "POWER", 128, 98, 9, -2.2, dark=False)
        for k, y in enumerate((112, 121, 133, 142)):  # wires that used to go somewhere
            x, yy, _ = east.spot(y, 0, -1.6)
            s.pole((x, yy, 88), (x + 3 + k % 2 * 2, yy + (-1) ** k * 3, 70 - 4 * k), .5, own(("paint_red", "paint_green", "paint_blue", "paint_orange")[k]))
        s.picture("sign_ask", east, 96, 160, 22, 22 + 64 * s.shape_of("sign_ask") / 100, -2.2, None)
    elif kind == "tank":
        lo, off = (b.x1, b.y1) if p.along else (b.y1, b.x1)
        s.beam("x" if p.along else "y", (off + w / 2, 54), lo + 4, lo + n - 4, 34, WHITE, 14, True)
        for a in (24, n - 34):
            p.box(a, a + 10, w * .2, w * .8, 0, 30, CONCRETE)
        s.words(Wall((b.x1, b.y1 + w / 2 - 33.2, b.x2, b.y2), "S"), "FUEL", n / 2, 48, 13, .4)
    elif kind == "tent":
        p.prop("cai_tent_camping_02_worn", n * .5, w * .5, 0, rng.choice((0, 90, 180)), min(1, w / 126))
        p.prop("bag_sleeping_packed_01_orange", n * .5, 8, 9, 10, .8, False)
    elif kind == "fire":
        p.prop("camp_fire_pit_bricks", n * .5, w * .5, 0, 40)
        p.prop("camp_fire_pit_burnt_logs", n * .5, w * .5, 2, 0, 1.2)
    elif kind == "porch":
        porch(s, b)
    elif kind == "pole":
        s.tube(b.x1 + 8, b.y1 + 8, 0, 320, 6, DARK_WOOD, 8, True)
        s.box((b.x1 + 5, b.y1 - 36, 292, b.x1 + 11, b.y1 + 52, 299), DARK_WOOD)
        for y in (b.y1 - 30, b.y1 + 8, b.y1 + 46):
            s.tube(b.x1 + 8, y, 299, 306, 2, own("paint_teal"), 6)
        if rng.random() < .5:
            s.tube(b.x1 + 8, b.y1 - 6, 240, 276, 8, GREY)
    elif kind == "sofa":
        turn = {"N": 180, "S": 0}.get(homes.near_wall(b), 0) + 180
        if b.name in ("Sofa, start trailer", "Sofa, Phil's", "Sofa, Marguerite's"):
            p.prop("dea_sofa_brown", n * .5, w * .5 + 1, 0, turn + 270, 1.1)
        else:
            p.prop("couch_modern_leather_dirty", n * .5, w * .5 + 1, 0, turn, min(.96, n / 130))
    elif kind == "kitchen":
        turned_round = homes.near_wall(b) in ("S", "W")  # it always has its back to the wall
        put = lambda a0, a1, c0, c1, *more: p.box(a0, a1, *((w - c1, w - c0) if turned_round else (c0, c1)), *more)
        put(0, n, 4, w, 0, 34, own("paint_cream"))
        put(0, n, 2, w, 34, 37, DARK_WOOD)
        for a in range(4, int(n) - 20, 27):
            put(a, a + 23, 3, 4, 4, 31, WHITE)
        put(0, n, w - 14, w, 62, 92, own("paint_cream"))
    elif kind == "laundry":
        for a in (3, n - 3):
            x, y = p.at(a, w / 2)
            s.tube(x, y, 0, h + 4, 2, DARK_WOOD, 6, True)
        p.box(3, n - 3, w / 2 - .4, w / 2 + .4, h - 2, h - 1.2, WHITE, False)
        a = 14
        for item, wide in rng.sample((("sheet", 65), ("tshirt", 22), ("sweater", 21), ("tank", 14), ("tshirt", 22), ("sheet", 65)), 6):
            if a + wide < n - 8:
                p.prop(f"clothes_hanging_02_clothesline_{item}", a + wide / 2, w / 2, h - 1, rng.choice((0, 180)) + rng.uniform(-6, 6), .95, False)
                a += wide + 3
    elif kind == "pool":
        x, y = b.x1 + n / 2, b.y1 + w / 2
        rim, bed = on_ellipse(x, y, 31, 31, 16), on_ellipse(x, y, 28, 28, 16)
        for k in range(16):
            q = (k + 1) % 16
            s.prism([rim[k], rim[q], bed[q], bed[k]], "z", 0, 13 + k % 2 * .6, own("paint_blue"), True)
        s.prism(on_ellipse(x, y, 28, 28, 16), "z", 2, 5, own("paint_teal"), True)
        disc = lambda r, z, across, down: [[(x + side * (r * r - (r * k / 6) ** 2) ** .5, y + r * k / 6, z, 255, across * (1 + side * (1 - (k / 6) ** 2) ** .5) / 2, down * (1 - k / 6) / 2) for k in range(-6, 7)] for side in (-1, 1)]
        s.whole("dea_pool_floor", disc(28.3, 5.3, 1, 1))  # a printed floor, close under the water, so you can see how shallow it is
        s.water(POOL, disc(28.5, 10, 56, 56))
        s.prop("ball_rubber_gym_01_small_red", x + 9, y - 7, 16, 0, .5)
    elif kind == "grill":
        x, y = b.x1 + n / 2, b.y1 + w / 2
        for k in range(3):
            q = on_ellipse(x, y, 8, 8, 3, .4)[k]
            s.tube(*q, 0, 24, 1, GREY, 6)
        s.tube(x, y, 22, 31, 11, BLACK, 12, True)
        s.tube(x, y, 31, 36, 9.5, BLACK, 12, True)
        s.tube(x, y, 36, 39, 2, DARK_WOOD, 6)
    elif kind == "chairs":
        p.prop("chair_folding_wood_worn", 14, w * .5, 0, rng.uniform(-25, 25))
        p.prop("chair_folding_wood_worn", n - 14, w * .5, 0, rng.uniform(-25, 25))
        p.prop("crate_milk_plastic_red", n * .5, w * .5, 0, rng.uniform(-20, 20))
        p.prop("bucket_plastic_small_white_dirty", n * .5, w * .5 + 12, 0, 40, 1, False)
    elif kind == "trash":
        for a in (11, n - 12):
            yards.can(s, *p.at(a, w * .5), full=a > 11)
        p.prop("debris_trash_food_box_01", n * .5, 4, 0, 30, 1, False)
        p.prop("bucket_plastic_small_blue_dirty", n * .5, w * .5, 0, 80, 1, False)
    elif kind == "dumpster":
        p.prop("cai_dumpster_small_blue" if rng.random() < .5 else "cai_dumpster_small", n * .5, w * .5, 0, rng.choice((0, 180)), 1.25)
        p.prop("debris_clothing_piles_01", n * .5, w * .5, 40, 30, 1.2, False)
        p.prop("crate_wood_01_short", n * .3, w * .5, 34, (14, 40, 8), .8, False)
    elif kind == "golfcart":
        p.prop("cart_utility_electric_01", n * .5 - 3, w * .5, -6.3, 0, .98)  # its wheels start this far up
        for a in (n * .36, n * .62):
            for c in (12, w - 14):
                p.box(a, a + 2, c, c + 2, 27, h, GREY)
        p.box(n * .33, n * .66, 9, w - 9, h, h + 3, own("paint_cream"))
    elif kind == "mailboxes":
        for k in range(4):
            p.prop("nt_2020_mailbox", 12 + k * (n - 24) / 3, w * .5, 0, 90 + rng.uniform(-6, 6), .78)
    elif kind == "flagpole":
        x, y = b.x1 + 8, b.y1 + 8
        s.tube(x, y, 0, h, 2.5, WHITE, 8, True)
        s.tube(x, y, h, h + 5, 4, GREY, 8)
        for k, colour in enumerate(("paint_red", None, "paint_red")):  # red, white, red
            lo, hi = ((0, 20), (20, 60), (60, 80))[k]
            for turn in (1, -1):
                rows = [[(x + 3 + a, y + 3 * sin(a / 12), z, 255, a, -z) for z in (h - 46, h - 6)] for a in range(lo, hi + 1, 5)]
                s.sheet(own(colour) if colour else WHITE, rows[::turn])
    elif kind == "logs":
        for k in range(round(n / 32)):
            p.prop(rng.choice(("log_wood_pile_01", "log_wood_pile_02")), 17 + k * (n - 34) / (round(n / 32) - 1), w * .5, 0, rng.choice((0, 180)), 1.05)
            if k:
                p.prop("log_wood_pile_02", k * (n - 34) / (round(n / 32) - 1), w * .5, 19, rng.choice((0, 180)), .9)
    elif kind == "kayaks":
        for k, colour in enumerate(("mix1", "green")):
            p.prop(f"boat_kayak_set_{colour}", n * .5, w * .5, k * 19, -90, .98)
    elif kind == "pallets":
        for a in (27, n - 27):
            for z in range(rng.randint(4, 8)):
                p.prop("pallet_wood_damaged", a + rng.uniform(-3, 3), w * .5 + rng.uniform(-3, 3), z * 5.2, rng.uniform(-5, 5))
    elif kind == "generator":
        p.box(0, n, 4, w - 4, 6, h - 6, own("paint_orange"))
        p.box(2, n - 2, 6, w - 6, h - 6, h, DARK)
        p.box(6, n - 6, 8, w - 8, 0, 6, DARK)
        p.prop("ac_unit_metal_sml_01", n * .5, 8, 14, 0, 1.2, False)
        s.tube(*p.at(n * .8, w * .5), h, h + 18, 3, RUSTY, 8)
    elif kind == "appliances":
        p.prop("furniture_refrigerator_open_dirty", 24, w * .5, 0, 90, .98)
        p.prop("bathtub_clawfoot_01", 88, w * .5, 0, 90, .95)
        p.prop("inf_toilet_vintage_bowl", 132, w * .5, 0, 180)
        p.prop("microwave_oven_stainless_01", 132, 10, 24, 170, .8, False)
    elif kind == "scrapheap":
        p.prop("debris_junkyard_scrap_pile_02", n * .5, w * .5, 6, rng.choice((0, 180)), .74)
        p.prop("debris_junkyard_scrap_pile_01", n * .3, w * .5, 16, 70, .7)
        p.prop("debris_junkyard_scrap_bit_01", n * .74, w * .45, 34, (10, 200, 14), .9, False)
        p.prop("tire_rubber_worn", n * .2, w * .2, 12, (20, 40, 0), 1.1, False)
    elif kind == "fridge":
        p.prop("furniture_refrigerator_closed_dirty", n * .5, w * .5, 0, 270 - p.turn, .94)
    elif kind == "dresser":
        p.prop("dresser_wood_vintage_short_01_blue", n * .5, w * .5, 0, 180)
        p.box(n * .5 - 13, n * .5 + 13, 3, w - 3, 35, 55, DARK)
        p.box(n * .5 - 10, n * .5 + 10, w - 3, w - 2, 38, 53, BLACK)
    elif kind == "bed":
        p.prop("bed_frame_wood_queen_02", n * .5, w * .5, 0, 90 - p.turn + 90, .96)
    elif kind == "speakers":
        roc.stage(s, b)
    elif b.name == "Bookcase, Marguerite's":
        pass  # this one can move, so tools/greybox.py makes it
    elif kind == "bookcase":
        p.prop("bookcase_wood_3_shelves", n * .5, w * .5, 0, (180 if b.y2 % 64 else 0) if p.along else 180)
    elif kind == "desk":
        p.box(0, n, 0, w, 30, 33, DARK_WOOD)
        for a in (2, n - 24):
            p.box(a, a + 22, 3, w - 3, 0, 30, DARK_WOOD)
        if b.name == "Mixing desk, studio":
            roc.desk(s, b)
        else:
            p.box(n * .35, n * .65, w * .3, w * .8, 33, 52, DARK)


def junk(p, count):
    """A heap: things piled higher towards the middle."""
    n, w, h, rng = p.long, p.wide, p.b.height, p.s.rng
    lo, off = (p.b.x1, p.b.y1) if p.along else (p.b.y1, p.b.x1)
    for k in range(9):  # big heaps of scrap make the shape, over a low mound of dirt
        t = 2 * pi * k / 7
        a, c = (n / 2 + n * .29 * cos(t), w / 2 + w * .24 * sin(t)) if k < 7 else (n * (.42 if k == 7 else .6), w / 2)
        p.prop("debris_junkyard_scrap_pile_02" if k % 2 == 0 else "debris_junkyard_scrap_pile_01", a, c, 8 if k < 7 else h * .34, rng.uniform(0, 360), rng.uniform(1.05, 1.35) * (1 if k % 2 == 0 else 1.5))
    for k, (inset, top) in enumerate(((20, .10), (70, .26), (130, .42))):
        ring = [(lo + n / 2 + (n / 2 - inset) * cos(t) * rng.uniform(.86, 1), off + w / 2 + (w / 2 - min(inset, w * .36)) * sin(t) * rng.uniform(.86, 1)) for t in (2 * pi * i / 10 for i in range(10))]
        ring = [q if p.along else q[::-1] for q in ring]
        p.s.prism(hull(ring), "z", 0 if k == 0 else h * (.10, .26)[k - 1] - 2, h * top, [SOIL] * (len(hull(ring)) + 2), True)
    kinds = ("tire_rubber_worn", "corrugated_sheet_metal_rust_04", "pallet_wood_damaged", "barrel_metal_55gal_blue", "barrel_plastic_crushed", "crate_wood_01", "debris_junkyard_scrap_bit_01",
             "debris_clothing_piles_01", "bed_mattress_barrack", "wood_plank_rustic01_2x12x96", "corrugated_sheet_metal_rust_02", "?box", "wheel_barrow_street_vendor", "debris_junkyard_scrap_bit_02",
             "?appliance", "debris_junkyard_scrap_bit_08", "bathtub_clawfoot_01", "?odd", "?drum", "crate_milk_plastic_red", "?seat", "furniture_refrigerator_closed_dirty")
    for _ in range(count):
        t, r = rng.uniform(0, 2 * pi), rng.uniform(.1, .96) ** .7
        a, c = n / 2 + (n / 2 - 24) * r * cos(t), w / 2 + (w / 2 - 24) * r * sin(t)
        p.prop(rng.choice(kinds), a, c, h * max(.04, .86 - r * .82), (rng.uniform(-35, 35), rng.uniform(0, 360), rng.uniform(-35, 35)), rng.uniform(.8, 1.15), False)


def hull(points):
    """The outline round some points, without dents."""
    pts = sorted(set(points))

    def half(seq):
        out = []
        for q in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 1e-6:
                out.pop()
            out.append(q)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def wires(s):
    """Power lines between the poles, hanging a little."""
    poles = sorted((b for b in L.PROPS if b.kind == "pole"), key=lambda b: b.y1)
    for p, q in zip(poles, poles[1:]):
        for dy in (-30, 8, 46):
            y1, y2, x = p.y1 + dy, q.y1 + dy, p.x1 + 8
            n = 8
            line = [(y1 + (y2 - y1) * k / n, 306 - 34 * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
            s.sheet(RUBBER, [[(x - .8, y, z, 255, 0, y), (x + .8, y, z, 255, 1, y)] for y, z in line][::-1])
            s.sheet(RUBBER, [[(x - .8, y, z, 255, 0, y), (x + .8, y, z, 255, 1, y)] for y, z in line])


def inside(s):
    """Lights and windows for the trailers you can enter."""
    for x1, y1, x2, y2 in L.ROOMS:
        size = f"{(x2 - x1) / 2:g} {(y2 - y1) / 2:g} {(L.CEILING - L.FLOOR) / 2:g}"  # tells the game how light bounces in here
        up = L.floor_at((x1 + x2) / 2, (y1 + y2) / 2) - L.FLOOR
        s.things.append(M.entity(s.name("probe"), {**light.PROBE, **light.INDOORS, "origin": f"{(x1 + x2) / 2:g} {(y1 + y2) / 2:g} {up + (L.FLOOR + L.CEILING) / 2:g}", "size_min": size, "size_max": size}))
        n = max(1, round((x2 - x1) / 260))
        for k in range(n):
            x, y = x1 + (x2 - x1) * (k + .5) / n, (y1 + y2) / 2
            s.box((x - 14, y - 4, up + L.CEILING - 4, x + 14, y + 4, up + L.CEILING), "t7_plastic_base_clean")
            s.things.append(M.entity(s.name("light"), {**light.LIGHT, "origin": f"{x:g} {y:g} {up + L.CEILING - 14}"}))
    for r in L.GLASS:
        open_window(s, r)


def rooms(s):
    """Things on the walls indoors. All of it is shallow enough to walk past."""
    rng, floor = s.rng, L.FLOOR
    at = lambda r, side, x: (Wall(r, side), x - r[0])
    home, _, studio, salon, office = L.ROOMS[:5]

    def hang(r, side, x, wide, low, high, deep, paint, frame=None):
        """side is the wall it hangs on. x is where its left end is."""
        w, a = at(r, side, x)
        if frame:
            s.box(w.box(a - 2, a + wide + 2, floor + low - 2, floor + high + 2, -deep, 0), frame)
        s.box(w.box(a, a + wide, floor + low, floor + high, -deep - .4, 0), paint)
    for k, x in enumerate((-980, -640, -590, -470)):  # pictures at home
        hang(home, "S" if k in (1, 2) else "N", x, 14 + 4 * (k % 2), 58, 76, 1, own(("paint_teal", "paint_orange", "wall_peach", "paint_green")[k]), DARK_WOOD)
    for x in (-940, -850, -760):  # three places to sit at the salon
        hang(salon, "S", x, 34, 44, 84, 1, "t7_metal_bare_chrome_brushed", own("paint_cream"))
        hang(salon, "S", x - 2, 38, 34, 37, 13, WHITE)
        hang(salon, "S", x, 34, 0, 34, 10, own("paint_teal"))
        w, a = at(salon, "S", x)
        s.prop("bucket_plastic_small_blue_dirty", *w.spot(a + 28, floor + 37, -7), scale=.5)
    hang(salon, "N", -640, 60, 50, 80, 1, own("paint_cream"), own("paint_maroon"))
    s.words(Wall((salon[0], salon[3], salon[2], salon[3] + 1), "S"), "HAIR", -610 - salon[0], floor + 60, 12, 2)
    for k, x in enumerate((-840, -818, -796)):  # filing cabinets and a notice board in the office
        hang(office, "S", x, 20, 0, 44 + 8 * (k % 2), 14, own("paint_green"))
        for z in (6, 20, 34):
            hang(office, "S", x + 7, 6, z, z + 2, 15, GREY)
    hang(office, "N", -500, 64, 44, 82, 1, PLYWOOD, DARK_WOOD)
    for _ in range(9):
        hang(office, "N", -496 + rng.uniform(0, 48), 8, *(lambda z: (z, z + 10))(rng.uniform(46, 70)), 1.4 + rng.uniform(0, .5), rng.choice((WHITE, own("paint_cream"), own("wall_peach"))))
    for k in range(7):  # foam squares in the studio
        hang(studio, "S", -500 + 30 * k, 26, 44 + 4 * (k % 2), 70 + 4 * (k % 2), 2, own("rubber") if k % 2 else own("paint_maroon"))
    roc.walls(s)
    # Which trailer is which, over the doors
    names = {b.name: b[1:5] for b in L.TRAILERS}
    for name, side, x, text in (("Lahey and Randy's", "S", -640, "OFFICE"), ("Lucy and Sarah's", "N", -384, "SALON"), ("J-Roc's", "N", -384, "STUDIO")):
        w, a = at(names[name], side, x)
        s.words(w, text, a, 146, 11, 1.2)


ENTRANCE = -2424, 868, 1048  # the board at the front gate: where its back is, and its two ends


def hides_the_board(x, y):
    """Whether something tall here would stand in front of the board at the front gate."""
    back, y1, y2 = ENTRANCE
    return back - 20 < x < back + 330 and y1 - 110 < y < y2 + 110


def signs(s):
    """The board at the entrance."""
    x, y1, y2 = ENTRANCE
    low, high = 56, 56 + (y2 - y1) * s.shape_of("sign_park") / 100
    for y in (y1 + 8, y2 - 20):
        s.box((x, y, 0, x + 6, y + 12, high + 6), DARK_WOOD)  # no further forward than the board, or they would hide part of it
    s.box((x + 1, y1, low, x + 7, y2, high), PLYWOOD)
    s.picture("sign_park", Wall((x + 1, y1, x + 7, y2), "E"), 0, y2 - y1, low, high, .4)


PIECES = {"dea_label_cat": 2}  # pictures that go round something, in this many parts


def cut_off(text):
    """Our own pictures, and the stains we use, that the game wouldn't show whole and the right way round. Reads the finished
    map the way the game does. Must be empty."""
    shapes = {**{"dea_" + n: v[2] for n, v in PAINTED.items()}, **{n: 100 * tall / wide for n, wide, tall in STREAKS}, OIL: 100}
    bad = []
    for name, rows in M.sheets_of(text):
        if name not in shapes:
            continue
        points, n = [p for row in rows for p in row], PIECES.get(name, 1)
        (left, right), (top, bottom) = ((min(p[k] for p in points), max(p[k] for p in points)) for k in (3, 4))
        long = lambda line: sum(dist(p[:3], q[:3]) for p, q in zip(line, line[1:]))
        wide, tall = n * max(map(long, zip(*rows))), max(dist(row[0][:3], row[-1][:3]) for row in rows)
        i, j = (len(rows) - 1) // 2, (len(rows[0]) - 1) // 2
        p, q, r = rows[i][j], rows[i + 1][j], rows[i][j + 1]
        wrong = [f"{(right - left) * n:.2g} x {bottom - top:.2g} copies of it instead of one"] if abs((right - left) * n - 1) > .01 or abs(bottom - top - 1) > .01 else []
        wrong += ["part of it starts in the wrong place"] if not wrong and (abs(left * n - round(left * n)) > .01 or abs(top) > .01) else []
        wrong += [f"it is {100 * tall / wide:.0f} tall for every 100 across, and the picture is {shapes[name]:.0f}"] if abs(100 * tall / wide / shapes[name] - 1) > .1 else []  # less than that, nobody can tell
        wrong += ["it is back to front"] if name.startswith("dea_") and (q[3] - p[3]) * (r[4] - p[4]) - (q[4] - p[4]) * (r[3] - p[3]) > 0 else []  # nobody can tell with a stain
        bad += [f"{name} at {tuple(round(sum(p[k] for p in points) / len(points)) for k in range(3))}: {' and '.join(wrong)}"] if wrong else []
    return bad


UNSEEN = re.compile(r"clip|trigger|traverse|volume|fog|litfog_volume|lut_volume|caulk|sky|portal|sun_")  # blocks the game doesn't draw


def covered(looks, blocks):
    """Our signs with something right in front of them, such as a fence post, with nothing behind them, or in an open window. Reads
    both finished maps. Must be empty. It only knows blocks, not props: tools/preview/signs.py shows you those."""
    lift = lambda r: next((L.LIFT.get(b.name, 0) for b in L.TRAILERS if b.x1 <= r[0] and r[2] <= b.x2 and b.y1 <= r[1] and r[3] <= b.y2), 0)
    holes = [(*r, L.FLOOR + lift(r) + low, L.FLOOR + lift(r) + high) for group, low, high in ((L.GLASS, 32, 96), ([d[1:] for d in L.DOORWAYS], 0, 98), (L.WINDOWS.values(), -22, 66)) for r in group]
    signs = []
    for name, rows in M.sheets_of(looks):
        if name[4:] in PAINTED and name != "dea_paw_stone" and len(rows) == len(rows[0]) == 2:
            (p, r), (q, _) = ([c[:3] for c in row] for row in rows)
            out = M.cross(M.minus(q, p), M.minus(r, p))
            out = tuple(v / M.dot(out, out) ** .5 for v in out)
            at = lambda u, v: tuple(p[k] + (q[k] - p[k]) * u + (r[k] - p[k]) * v for k in range(3))
            signs.append((name, at(.5, .5), out, [at(.02 + .08 * i, .03 + .1175 * j) for i in range(13) for j in range(9)], dist(q, r) / 2 + 14, set(), set()))
    for planes, textures in [*M.sides_of(looks), *M.sides_of(blocks)]:
        if all(map(UNSEEN.match, textures)):
            continue
        planes = [(tuple(v / size for v in out), far / size) for out, far in planes for size in [M.dot(out, out) ** .5]]
        for _, middle, out, spots, reach, front, back in signs:
            if all(M.dot(way, middle) - far < reach for way, far in planes):
                front.update(k for k, p in enumerate(spots) if M.goes_through(planes, p, out, .03, 14))
                back.update(k for k, p in enumerate(spots) if M.goes_through(planes, p, out, -6, 0))
    bad = []
    for name, middle, out, spots, _, front, back in signs:
        behind = [tuple(v - 4 * w for v, w in zip(p, out)) for p in spots]
        wrong = [f"something in front of it hides {len(front) / len(spots):.0%}"] if front else []
        wrong += [f"there is nothing behind {1 - len(back) / len(spots):.0%} of it"] if len(back) < .8 * len(spots) else []
        wrong += ["it hangs in a window or a doorway"] if any(x1 < x < x2 and y1 < y < y2 and low < z < high for x, y, z in behind for x1, y1, x2, y2, low, high in holes) else []
        bad += [f"{name} at {tuple(map(round, middle))}: {' and '.join(wrong)}"] if wrong else []
    return bad


def build(scene):
    """The text of looks.map, and a line saying what is in it."""
    s = Scene()
    busy = busy_walls(s)
    ground_cover(s)
    trails(s, scene)
    first = [b for b in L.PROPS if b.kind in ("bar", "gym", "bag")]  # these hang things on a trailer, so they choose their spots before the windows do
    for b in first:
        dress_prop(s, b)
    homes.outside(s)
    for b in L.TRAILERS:
        trailer(s, b, busy)
    for kind, r in scene["fences"]:
        fence(s, kind, r)
    for b in L.PROPS:
        if b not in first:
            dress_prop(s, b)
    wires(s)
    inside(s)
    rooms(s)
    for pen in scene["pens"]:  # floors for the little rooms zombies climb up in
        s.box((*pen.room[:2], 0, *pen.room[2:], .5), PLYWOOD)
    signs(s)
    for r in L.RAILS:
        railing(s, r[:4], r[4] if len(r) > 4 else L.FLOOR)
    places.extras(s)
    for part in (setpieces, grounds, homes, catnap):
        part.extras(s)
    for i in L.ITEMS:  # a stand for the mystery box: two crates and some boards
        if i.kind == "box":
            x1, y1, x2, y2 = L.footprint(i)
            z = L.floor_at(i.x, i.y)
            s.box((x1, y1, z + 11, x2, y2, z + 14), PLANKS)
            wide = x2 - x1 > y2 - y1
            for k in (0, 1):
                low = (x1 + 4 + k * 64) if wide else (y1 + 4 + k * 64)
                s.box((low, y1 + 3, z, low + 24, y2 - 3, z + 11) if wide else (x1 + 3, low, z, x2 - 3, low + 24, z + 11), DARK_WOOD)
    yards.dress(s)
    clutter.dress(s, scene, busy, ROADS)
    plants(s, scene)
    outside(s, scene)
    digs.extras(s)
    library.extras(s)
    light.extras(s, WORLD)
    first = M.entity("looks world", {"classname": "worldspawn", "fsi": "default", "gravity": 800, "lutmaterial": "luts_t7_default"}, s.world)
    text = M.document([first, *s.things])
    problems = s.overlaps() + cut_off(text)
    if problems:
        sys.exit("PROBLEMS, so nothing was written:\n  " + "\n  ".join(problems))
    return text, ", ".join(f"{v} {k}s" if not k.endswith("s") else f"{v} {k}" for k, v in s.count.items())


import places  # noqa: E402  these need what is above, so they come last
import clutter  # noqa: E402
import yards  # noqa: E402
import setpieces  # noqa: E402
import studio as roc  # noqa: E402
import grounds  # noqa: E402
import homes  # noqa: E402
import catnap  # noqa: E402
import digs  # noqa: E402

SETS = {**setpieces.KINDS, **grounds.KINDS, **homes.KINDS, **catnap.KINDS}
for _kind in {**places.PLACES, **clutter.KINDS, **SETS}:  # a model with the same name would be drawn in its place
    assert _kind not in models.LOOKS, f"{_kind} is the name of a model and of something bigger"

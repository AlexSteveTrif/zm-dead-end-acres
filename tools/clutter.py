"""Everything that makes the park look lived in: litter, puddles, patched fences, porch lights, lawn ornaments, washing,
wires and junk in every yard. tools/looks.py calls this last.

Small things here can be walked through and sit close to walls and fences. The big ones stand inside invisible blocks
that tools/layout.py already has, so none of it changes how the map plays.
"""
from math import cos, hypot, pi, radians, sin

import layout as L
from looks import CONCRETE, DARK, DARK_WOOD, GREY, OLD_PLANKS, PLANKS, PLYWOOD, RUST, RUSTY, SHINGLES, SOIL, WHITE, Local, Wall, on_ellipse, own
from places import BRASS, CANVAS, ROPE, STEEL, bunting, gable, lamp, post_sign, string_lights, tire_stack, wire

LINE = [own(c) for c in ("paint_red", "paint_cream", "paint_blue", "paint_orange")]


# --- The big pieces, one for each new kind of box -----------------------------------------

def streetlight(s, b):
    s.prop("eth_streetlight_metal_01_emissive", b.x1 + 8, b.y1 + 8, 0, 90 if b.x1 < 0 else 270, .98, True)


def sale(s, b):
    """A folding table of things nobody wants, one of ours for a dollar."""
    p, rng = Local(s, b), s.rng
    p.box(2, p.long - 2, 4, p.wide - 4, 28, 29.6, PLYWOOD)
    for a in (8, p.long - 11):
        for c in (7, p.wide - 10):
            p.box(a, a + 2.4, c, c + 2.4, 0, 28, GREY)
    for a in (2, p.long - 2.4):
        p.box(a, a + .4, 4, p.wide - 4, 14, 29, CANVAS, False)
    stuff = ["light_lamp_vintage_02", "nt_2020_books_row03", "light_lamp_desk_vintage_01", "boxing_ball", "basket_wicker_03", "food_jar_jam_lrg_02", "farm_tools_wateringcan", "diner_table_napkin", "camp_fire_pit_kettle_large", "dea_dog_bowl", "nt_2020_books_row02"]
    rng.shuffle(stuff)
    n = round(p.long / 17)
    for k in range(n):
        kind = stuff[k % len(stuff)]
        p.prop(kind, 12 + (p.long - 24) * k / max(1, n - 1), p.wide / 2 + rng.uniform(-6, 6), 29.6 + (9 * .8 if "boxing_ball" in kind else 0), rng.uniform(0, 360), .8)
    for k, kind in enumerate(("box_cardboard_a_open01", "box_cardboard_d_open02", "box_cardboard_b_open02")):
        if 30 + 36 * k < p.long - 16:
            p.prop(kind, 24 + 36 * k, p.wide / 2, 0, rng.uniform(-20, 20) + 90, .72)
    if "first" in b.name:
        post_sign(s, "sign_sale", b.x1 - 30, b.y1 + 4, "W", 40, 26)


def seats(s, b):
    p, rng = Local(s, b), s.rng
    for k, a in enumerate((16, p.long - 16)):
        p.prop("dea_chair_white" if rng.random() < .7 else "dea_chair_green", a, p.wide * .55, 0, (60, 130)[k] + rng.uniform(-14, 14))
    p.prop("crate_milk_plastic_red", p.long / 2, p.wide * .32, 0, rng.uniform(0, 90), 1)
    p.prop("p6_bar_beer_glass", p.long / 2 - 3, p.wide * .32, 13, 0)
    p.prop("p6_wine_bottle", p.long / 2 + 4, p.wide * .32, 13, 0, .8)


def row(s, b):
    """Seats for the wrestling: whatever people brought from home."""
    p, rng = Local(s, b), s.rng
    face = 270 if b.y1 > 2200 else 90
    kinds = ["dea_chair_white", "chair_folding", "dea_chair_green", "chair_folding_wood_worn", "dea_chair_white"]
    for k in range(4):
        kind = kinds[(k + (b.y1 > 2200) * 2) % 5]
        p.prop(kind, 17 + (p.long - 34) * k / 3, p.wide / 2 + rng.uniform(-4, 4), 0, face + rng.uniform(-14, 14))
    for k in range(5):
        p.prop("dea_can_red", rng.uniform(8, p.long - 8), rng.uniform(4, p.wide - 4), 0, rng.uniform(0, 360), 1, False)


def swings(s, b):
    p, h = Local(s, b), b.height
    across = "y" if p.along else "x"
    mid, lo = (b.y1 + b.y2) / 2 if p.along else (b.x1 + b.x2) / 2, b.x1 if p.along else b.y1
    s.beam("x" if p.along else "y", (mid, h - 4), lo + 6, lo + p.long - 6, 2, own("paint_blue"), 8, True)
    for a in (8, p.long - 8):
        for side in (-1, 1):  # legs in an A
            s.prism([(mid + side * 1.4, h - 3), (mid - side * 1.4, h - 3), (mid + side * (p.wide / 2 - 5), 0), (mid + side * (p.wide / 2 - 1), 0)], "x" if p.along else "y", lo + a - 1.4, lo + a + 1.4, own("paint_red"), True)
    for k, a in enumerate((p.long * .30, p.long * .55, p.long * .8)):
        swing = (3, -7, 0)[k]
        if k == 1:  # one seat hangs by a single chain
            x, y = p.at(a, p.wide / 2)
            s.tube(x, y, 24, h - 5, .5, GREY, 5)
            p.box(a - 1, a + 1, p.wide / 2 - 9, p.wide / 2 + 7, 8, 26, own("rubber"))
            continue
        for e in (-8, 8):
            x, y = p.at(a + e, p.wide / 2 + swing * .5)
            s.tube(x, y, 20, h - 5, .5, GREY, 5)
        p.box(a - 9, a + 9, p.wide / 2 + swing - 4, p.wide / 2 + swing + 4, 19, 20.4, own("rubber"))
    s.sheet("dea_ruts", [[(*p.at(p.long * u, p.wide * v), .5, 0 if u in (0, 1) or v in (0, 1) else 190, p.long * u, p.wide * v) for v in (0, .4, .6, 1)] for u in (0, .25, .5, .75, 1)][:: 1 if p.along else -1])


def doghouse(s, b):
    x1, y1, x2, y2 = b.x1 + 10, b.y1 + 8, b.x2 - 10, b.y2 - 6
    s.box((x1, y1, 2, x2, y2, 26), own("boards_red"), True)
    gable(s, x1, y1, x2, y2, 26, 14, "y", own("boards_red"), SHINGLES, 4, 2)
    w = Wall((x1, y1, x2, y2), "S")
    s.box(w.box(w.long / 2 - 9, w.long / 2 + 9, 2, 20, 0, .8), "dea_glass_dark")
    s.prism([(p, q) for p, q in ((x1 + w.long / 2 + 9 * cos(pi * k / 8), 20 + 7 * sin(pi * k / 8)) for k in range(9))], "y", y1 - .8, y1, "dea_glass_dark")
    s.prop("dea_dog_bowl", x2 - 4, y1 - 9, 0, 0)
    wire(s, (x1 - 5, y1 - 5, 1.2), (x1 - 44, y1 - 34, 1), .2, .5, "t7_metal_paint_worn_grey_dk")


def garden(s, b):
    """A bed of something edible, with string, sticks and a gnome on guard."""
    p, rng, n, w = Local(s, b), s.rng, None, None
    n, w = p.long, p.wide
    for box in ((0, n, 0, 4), (0, n, w - 4, w), (0, 4, 4, w - 4), (n - 4, n, 4, w - 4)):
        p.box(*box, 0, 9, OLD_PLANKS)
    p.box(4, n - 4, 4, w - 4, 0, 6, SOIL)
    rows = max(2, round(w / 22))
    for k in range(rows):
        c = 14 + (w - 28) * k / max(1, rows - 1)
        s.prism([(p.at(0, c - 8)[1] if p.along else p.at(0, c - 8)[0], 5), (p.at(0, c + 8)[1] if p.along else p.at(0, c + 8)[0], 5), (p.at(0, c)[1] if p.along else p.at(0, c)[0], 10)], "x" if p.along else "y", (b.x1 if p.along else b.y1) + 8, (b.x1 if p.along else b.y1) + n - 8, SOIL)
        for a in range(16, int(n) - 12, 17):
            kind = ("foliage_plant_lion_ear_flower_medium", "foliage_fern_sword_small", "eth_foliage_grass_small_wild")[k % 3]
            p.prop(kind, a + rng.uniform(-3, 3), c + rng.uniform(-2, 2), 8, rng.uniform(0, 360), rng.uniform(.45, .7), False)
            if b.height > 30 and a % 2 == 0:
                x, y = p.at(a, c)
                s.tube(x, y, 6, rng.uniform(44, 58), .6, DARK_WOOD, 5)
        if b.height > 30:
            for z in (26, 42):
                wire(s, (*p.at(14, c), z), (*p.at(n - 14, c), z), 1.5, .2, ROPE[0])
    s.prop("dea_gnome", *p.at(n - 12, 10), 9, rng.uniform(200, 300), 1.1, True)
    if b.height > 30:  # a scarecrow, which has never worked on the ones you want it to
        x, y = p.at(n / 2, w / 2)
        s.tube(x, y, 0, 66, 1.6, DARK_WOOD, 6)
        s.beam("y", (x, 50), y - 26, y + 26, 1.2, DARK_WOOD, 6)
        s.prop("clothes_hanging_02_clothesline_sweater", x, y, 53, 90, 1.3)
        s.prism(on_ellipse(x, y, 6, 6, 8), "z", 55, 66, CANVAS)
        s.prism(on_ellipse(x, y, 12, 12, 10), "z", 65, 66.4, own("wall_peach"))
        s.prism(on_ellipse(x, y, 6.6, 6.6, 10), "z", 66, 72, own("wall_peach"))


def traps(s, b):
    """Lobster traps, stacked for the season, with their buoys."""
    p, rng = Local(s, b), s.rng
    across = max(1, int(p.long // 40))
    deep = 1 if p.wide < 45 else 2
    high = 3 if b.height > 40 else 2
    for k in range(across):
        for j in range(deep):
            for z in range(high - (rng.random() < .3)):
                p.prop("dea_lobster_trap", 20 + (p.long - 40) * k / max(1, across - 1) + rng.uniform(-2, 2), p.wide / 2 + (j - (deep - 1) / 2) * 25 + rng.uniform(-1.5, 1.5), z * 15, rng.choice((0, 180)) + rng.uniform(-4, 4))
    for k in range(4):
        p.prop(rng.choice(("dea_buoy_orange", "dea_buoy_green")), 14 + (p.long - 28) * k / 3, -5, 4, (rng.uniform(60, 80), rng.uniform(0, 360), 0), 1, False)
    p.prop("boat_life_preserver_dirty", p.long * .3, -3, 14, 0, .8, False)


def fish(s, b):
    """A bench for cleaning the catch."""
    p, rng = Local(s, b), s.rng
    p.box(0, p.long, 4, p.wide - 4, 33, 35.4, PLANKS)
    for a in (4, p.long - 8):
        for c in (6, p.wide - 10):
            p.box(a, a + 4, c, c + 4, 0, 33, DARK_WOOD)
    p.box(6, p.long - 6, 8, p.wide - 8, 8, 10, OLD_PLANKS)
    p.prop("bartop_metal_sink", p.long * .78, p.wide / 2, 1, 90, .8, False)
    p.prop("bucket_plastic_small_blue_dirty", 20, p.wide / 2, 10, 0)
    p.prop("bucket_plastic_small_white_dirty", 42, p.wide / 2, 10, 0)
    p.prop("farm_tools_saw", 24, p.wide / 2 + 2, 35.6, 80, .8, False)
    p.prop("fishing_nets_float_03", p.long * .5, p.wide - 2, 35, 0, .5, False)
    for k in range(3):
        p.box(34 + 11 * k, 42 + 11 * k, 12, 16, 35.4, 36.8, STEEL, False)


def semi(s, b):
    s.prop("veh_t6_civ_18wheeler_trailer", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 0, 0, 1, True)


def outhouse(s, b):
    x1, y1, x2, y2 = b.x1 + 5, b.y1 + 5, b.x2 - 5, b.y2 - 5
    s.box((x1, y1, 2, x2, y2, 80), OLD_PLANKS, True)
    s.prism([(y1 - 5, 78), (y2 + 5, 88), (y2 + 5, 90), (y1 - 5, 80)], "x", x1 - 5, x2 + 5, RUST, True)
    w = Wall((x1, y1, x2, y2), "W")
    s.box(w.box(8, w.long - 8, 4, 74, 0, 1.4), own("boards_yellow"))
    s.box(w.box(w.long - 13, w.long - 11, 36, 41, 1.4, 3), DARK)
    x, y, _ = w.spot(w.long / 2, 0, 1.5)  # a moon cut in the door: a dark circle, with most of it covered up again
    s.prism(on_ellipse(y, 62, 6, 6, 14), "x", x - .2, x, "dea_glass_dark")
    s.prism(on_ellipse(y + 3, 63, 5, 5, 14), "x", x - .4, x - .1, own("boards_yellow"))
    s.words(w, "WC", w.long / 2, 44, 8, 1.6)
    s.prop("bucket_plastic_small_white_dirty", x1 - 4, y2 - 6, 0, 30)


def campkitchen(s, b):
    p = Local(s, b)
    p.box(6, p.long - 6, 8, p.wide - 8, 27, 28.6, PLYWOOD)
    for a in (10, p.long - 14):
        for c in (10, p.wide - 14):
            p.box(a, a + 3, c, c + 3, 0, 27, DARK_WOOD)
    for kind, a, c, z in (("camp_fire_pit_hanging_pot", 26, 24, 28.6), ("camp_fire_pit_kettle_large", 48, 26, 28.6), ("dea_bean_tin", 62, 20, 28.6), ("dea_bean_tin", 67, 24, 28.6), ("dea_can_green", 74, 22, 28.6), ("food_bread_twist", 88, 24, 28.6), ("p6_bar_beer_glass", 102, 20, 28.6),
                          ("food_sack_short_burlap", 30, 24, 0), ("crate_milk_plastic_green", 60, 24, 0), ("bottle_plastic_2litre_cola", 82, 26, 0), ("trash_bag_small_01_white", 100, 24, 0)):
        p.prop(kind, a, c, z, 25 * a)


def engine(s, b):
    """Somebody's going to fix that."""
    p = Local(s, b)
    for a in (8, 36):
        p.box(a, a + 4, 8, 40, 0, 4, DARK_WOOD)
        p.box(a, a + 4, 22, 26, 4, 22, DARK_WOOD)
    p.box(8, 40, 13, 35, 22, 34, DARK)
    p.box(12, 36, 8, 16, 32, 41, RUSTY)
    p.box(12, 36, 32, 40, 32, 41, own("paint_blue"))
    for k in range(4):
        x, y = p.at(15 + 6 * k, 24)
        s.tube(x, y, 34, 38, 2, STEEL, 8, True)
    x, y = p.at(24, 24)
    s.tube(x, y, 38, 44, 8, DARK, 12, True)
    p.prop("bucket_plastic_small_blue_dirty", 24, 24, 4, 0, .8)
    p.prop("farm_tools_wrench", 14, 40, 41, 40, 1, False)


def bench(s, b):
    p = Local(s, b)
    away = 180 if b.x1 > 1400 else 0
    p.prop("bench_wood_curveback", p.long / 2, p.wide / 2, 0, away if p.along else 180, .98)


def bottles(s, b):
    p, rng = Local(s, b), s.rng
    for k in range(7):
        x, y = p.at(10 + (p.long - 20) * k / 6, p.wide / 2 + (k % 2) * 13 - 6)
        paint = own("paint_cream") if k % 3 else own("paint_maroon")
        s.tube(x, y, 1, 34, 6, paint, 10, True)
        s.tube(x, y, 34, 40, 2.6, GREY, 8, True)


KINDS = {"streetlight": streetlight, "sale": sale, "seats": seats, "row": row, "swings": swings, "doghouse": doghouse, "garden": garden, "traps": traps, "fish": fish, "semi": semi, "outhouse": outhouse,
         "campkitchen": campkitchen, "engine": engine, "bench": bench, "bottles": bottles}


# --- The ground ---------------------------------------------------------------------------

class Ground:
    """Where small things can go: on open ground, clear of doors, machines and anything solid."""
    def __init__(self, scene, roads):
        self.cells, self.roads = scene["open_ground"], roads
        self.dusty = scene["ground"]["dump_zone"] | scene["ground"]["still_zone"]
        self.solid = [b[1:5] for b in L.TRAILERS + L.PROPS + L.RAISED + L.STEPS]
        self.keep = [(i.x, i.y, 70) for i in L.ITEMS] + [(g.x, g.y, 60) for g in L.GUNS]
        self.keep += [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 66) for r in [*L.WINDOWS.values(), *(d[1:] for d in L.DOORWAYS)]]

    def open(self, x, y, room=6):
        c = L.cell(x, y)
        return c in self.cells and not any(r[0] - room < x < r[2] + room and r[1] - room < y < r[3] + room for r in self.solid) and not any(hypot(x - a, y - b) < r for a, b, r in self.keep)

    def on_road(self, x, y, by=0):
        return any(r[0] - by < x < r[2] + by and r[1] - by < y < r[3] + by for r in self.roads)

    def edge(self, x, y):
        """The way to the nearest wall or fence, if there is one within reach."""
        i, j = L.cell(x, y)
        for n in (1, 2):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + a * n, j + b * n) not in self.cells:
                    return a, b


def decal(s, name, x, y, wide, deep, turn, z=.62, whole=64):
    """A flat picture on the ground, such as a puddle."""
    c, d = cos(turn), sin(turn)
    at = lambda u, v: (x + u * wide / 2 * c - v * deep / 2 * d, y + u * wide / 2 * d + v * deep / 2 * c)
    s.sheet(name, [[(*at(u, v), z, 255, (u + 1) / 2 * whole, (1 - v) / 2 * whole) for v in (-1, 1)] for u in (-1, 1)])


def soft(s, name, x, y, r, z=.45, strength=235):
    """The same, for textures that fade out where they are told to."""
    n, rng = 5, s.rng
    wobble = [rng.uniform(.72, 1.1) for _ in range(9)]
    rows = [[(x + a * r, y + b * r, z, strength * max(0, min(1, (1 - hypot(a, b) / wobble[(i * 4 + j) % 9]) * 2)) if 0 < i < n and 0 < j < n else 0, x + a * r, -(y + b * r)) for j, b in enumerate(k / n * 2 - 1 for k in range(n + 1))] for i, a in enumerate(k / n * 2 - 1 for k in range(n + 1))]
    s.sheet(name, rows)


def ground(s, g):
    rng = s.rng
    spots = sorted(g.cells)
    middle = lambda c: (L.GX + 8 * c[0] + rng.uniform(0, 8), L.GY + 8 * c[1] + rng.uniform(0, 8))
    # Lawns: short grass that breaks up the flat green, longer and wilder away from the lane
    for c in spots:
        if c in g.dusty or rng.random() > .0125:
            continue
        x, y = middle(c)
        if g.open(x, y, 4) and not g.on_road(x, y, -30):
            wild = rng.random() < .4
            s.prop("eth_foliage_grass_small_wild" if wild else "eth_foliage_grass_small_vibrant", x, y, -.6, rng.uniform(0, 360), rng.uniform(.55, 1.05))
    # Puddles and potholes where people drive, and leaves and paper where the wind leaves them
    for x1, y1, x2, y2 in g.roads:
        for _ in range(max(1, round((x2 - x1) * (y2 - y1) / 260000))):
            x, y = rng.uniform(x1 + 50, x2 - 50), rng.uniform(y1 + 50, y2 - 50)
            if g.open(x, y, 30):
                soft(s, "t7_decal_grunge_water_puddle_blend", x, y, rng.uniform(26, 54), .7)
    for c in spots:
        if rng.random() < .004:
            x, y = middle(c)
            if g.open(x, y, 10) and g.edge(x, y):
                soft(s, rng.choice(("t7_decal_foliage_leaves_dead_blend", "t7_decal_foliage_leaves_birch_dead_blend", "t7_decal_grunge_trash_01_blend")), x, y, rng.uniform(26, 48), .5)
    bits = ("dea_can_green", "dea_can_red", "bottle_plastic_16oz_crushed_clear", "bottle_plastic_2litre_crushed_green", "bottle_glass_wine_broken_01", "debris_trash_food_box_01", "dea_can_flat", "bottle_plastic_16oz_crushed_blue",
            "trash_bag_small_empty_blue", "bottle_glass_whiskey_broken_02", "debris_brick_chunk_hlf_01", "dea_bean_tin", "3arc_park_leaves_grp_sm_2", "3arc_park_leaves_grp_1", "bottle_glass_bourbon_broken_02")
    for c in spots:
        near = g.edge(*middle(c))
        if rng.random() < (.022 if near else .0009):
            x, y = middle(c)
            if g.open(x, y, 3):
                kind = rng.choice(bits)
                flat = kind in ("dea_can_red", "dea_can_green", "dea_bean_tin") and rng.random() < .7
                s.prop(kind, x, y, 1.6 if flat else 0, (90, rng.uniform(0, 360), 0) if flat else rng.uniform(0, 360))
    # Old wrecks leave parts of themselves around the dump
    for c in sorted(g.dusty):
        if rng.random() < .0042:
            x, y = middle(c)
            if g.open(x, y, 8) and (g.edge(x, y) or rng.random() < .16):
                kind = rng.choice(("debris_junkyard_scrap_bit_01", "debris_junkyard_scrap_bit_02", "debris_junkyard_scrap_bit_03", "debris_junkyard_scrap_bit_08", "tire_rubber_worn", "debris_brick_pile_01_sml_red", "debris_cardboard_flat_05", "corrugated_sheet_metal_rust_02"))
                flat = "tire" in kind or "sheet" in kind  # these are made standing up, so lay them down
                s.prop(kind, x, y, 3.5 if "tire" in kind else .8, (90, rng.uniform(0, 360), 0) if flat else rng.uniform(0, 360), rng.uniform(.5, .85))


# --- Fences -------------------------------------------------------------------------------

def fences(s, scene, g):
    """Patch the fences with whatever was lying around, and lean things against them."""
    rng = s.rng
    patches = [own("siding_sky"), own("siding_cream"), own("siding_rose"), own("boards_yellow"), own("boards_red"), "t7_wood_worn_painted_blue", PLYWOOD, RUST, OLD_PLANKS, "t7_metal_corrugated_rust", own("paint_teal")]
    signs = ["sign_out", "sign_dog", "sign_band", "sign_lot", "sign_slow", "sign_dog"]
    for kind, r in scene["fences"]:
        if kind not in ("wood", "metal"):
            continue
        x1, y1, x2, y2 = r
        across = x2 - x1 >= y2 - y1
        long = x2 - x1 if across else y2 - y1
        for side in ("SN" if across else "WE"):
            w = Wall(r, side)
            mid = w.spot(long / 2, 0, 14)
            if L.cell(mid[0], mid[1]) not in g.cells or long < 60:
                continue
            a = rng.uniform(6, 60)
            while a < long - 40:
                x, y, _ = w.spot(a + 20, 0, 12)
                use, wide = rng.random(), rng.uniform(26, 62)
                if a + wide > long - 6 or not g.open(x, y, 2):
                    a += 40
                    continue
                if use < .34:  # a patch
                    low = rng.choice((2, 2, 18))
                    high = rng.uniform(52, 90)
                    s.claim(w, "patch", a, a + wide, low, high)
                    s.box(w.box(a, a + wide, low, high, -5.4, .5 if kind == "wood" else 1.2), rng.choice(patches), True)
                    for q in (a + 3, a + wide - 5):
                        s.box(w.box(q, q + 2, low + 3, high - 3, .5, 1.6), DARK_WOOD if rng.random() < .6 else RUSTY)
                elif use < .44 and s.free(w, a, a + 40, 40, 80):  # a sign or a poster
                    name = rng.choice(signs)
                    wide = 40 if name in ("sign_out", "sign_lot") else 24 if name == "sign_slow" else 17
                    tall = wide * s.shape_of(name) / 100
                    s.picture(name, w, a, a + wide, 44, 44 + tall, 1.6 if kind == "wood" else 2.4, None)
                elif use < .56:  # something leaning
                    what = rng.choice(("pallet_wood_damaged", "corrugated_sheet_metal_rust_02", "bed_mattress_barrack", "tires", "table_folding_vintage_folded", "wheel", "chair_folding_folded", "hub"))
                    lean = w.spot(a + 24, 0, 13)
                    if what == "tires":
                        tire_stack(s, lean[0], lean[1], rng.randint(2, 4))
                    elif what in ("wheel", "hub"):
                        s.prop("tire_rubber_worn", lean[0], lean[1], 12.6, (-16, w.yaw + rng.uniform(-8, 8), 0))
                    elif what == "bed_mattress_barrack":
                        s.prop(rng.choice(("dea_mattress_stripe", "dea_mattress_plain", "dea_mattress_flower")), *w.spot(a + 24, 21, 13)[:3], (0, w.yaw + 90, 76))
                    elif what == "pallet_wood_damaged":
                        s.prop(what, *w.spot(a + 24, 20, 11), (0, w.yaw + 90, 78))
                    elif what == "corrugated_sheet_metal_rust_02":
                        s.prop(what, *w.spot(a + 24, 25, 9), (0, w.yaw + 90, 80), .6)
                    else:
                        s.prop(what, *w.spot(a + 20, 0, 6), w.yaw + 180 if "chair" in what else w.yaw)
                    wide = max(wide, 48)
                elif use < .62 and kind == "wood":  # hub caps and number plates, nailed up in a row
                    for k in range(rng.randint(2, 4)):
                        c = w.spot(a + 8 + 15 * k, rng.uniform(52, 66), 0)
                        s.beam("y" if across else "x", (c[0], c[2]) if across else (c[1], c[2]), (c[1] if across else c[0]) - 1.4, (c[1] if across else c[0]) + 1.4, 6, STEEL, 12)
                a += wide + rng.uniform(18, 120)


# --- Trailers -----------------------------------------------------------------------------

def trailers(s, busy, g):
    """Lights, meters, pipes, awnings, patches and flower boxes on every trailer."""
    rng = s.rng
    for b in L.TRAILERS:
        if b.kind == "burned":
            continue
        for side in "SENW":
            if (b.name, side) in (("Julian's", "W"), ("Julian's addition", "E")):
                continue
            w = Wall(b[1:5], side)
            walk = lambda a: L.cell(*w.spot(a, 0, 20)[:2]) in g.cells
            on = list(s.walls.get((w.rect, w.side), []))
            for what, a0, a1, z0, z1 in on:
                if what == "window" and rng.random() < .30 and s.free(w, a0 - 3, a1 + 3, z1 + 1, z1 + 16):  # a little awning
                    s.claim(w, "awning", a0 - 3, a1 + 3, z1 + 1, z1 + 16)
                    paint = rng.choice((own("paint_maroon"), own("paint_green"), own("paint_teal"), own("paint_cream")))
                    base = {"S": b.y1, "N": b.y2, "W": b.x1, "E": b.x2}[side]
                    away, start = (1 if side in "NE" else -1), (b.x1 if side in "SN" else b.y1)
                    for k in range(8):
                        p0, p1 = a0 - 3 + (a1 - a0 + 6) * k / 8, a0 - 3 + (a1 - a0 + 6) * (k + 1) / 8
                        s.prism([(base, z1 + 14), (base + away * 20, z1 + 1), (base + away * 20, z1 + 2), (base, z1 + 15.4)], "x" if side in "SN" else "y", start + p0, start + p1, paint if k % 2 else WHITE)
                elif what == "window" and rng.random() < .34 and s.free(w, a0, a1, z0 - 11, z0 - 1):  # or a flower box
                    s.claim(w, "flower box", a0, a1, z0 - 11, z0 - 1)
                    s.box(w.box(a0 + 2, a1 - 2, z0 - 10, z0 - 2, 0, 8), OLD_PLANKS)
                    for k in range(4):
                        s.prop("foliage_grass_flowers", *w.spot(a0 + 8 + (a1 - a0 - 16) * k / 3, z0 - 4, 4.5), rng.uniform(0, 360), .34)
                elif what.startswith("door of") and s.free(w, a1 + 1, a1 + 9, 104, 122):  # a porch light and a number
                    s.claim(w, "porch light", a1 + 1, a1 + 9, 104, 122)
                    s.box(w.box(a1 + 3, a1 + 7, 106, 112, 0, 3), DARK)
                    s.box(w.box(a1 + 2.6, a1 + 7.4, 112, 118, 1, 5), "t7_plastic_base_clean")
                    s.words(w, str(sum(map(ord, b.name)) % 80 + 11), (a0 + a1) / 2, 135, 9, 1.2)
            # An electric meter with its pipe, a tap with a hose, a vent and a patch
            for thing in rng.sample(("meter", "hose", "vent", "patch", "patch", "stain", "dish"), 4):
                a = rng.uniform(16, w.long - 60)
                if thing == "meter" and s.free(w, a, a + 14, 40, 158):
                    s.claim(w, "meter", a, a + 14, 40, 158)
                    s.box(w.box(a, a + 13, 60, 80, 0, 5), GREY)
                    c = w.spot(a + 6.5, 72, 0)
                    s.beam("y" if side in "SN" else "x", (c[0], c[2]) if side in "SN" else (c[1], c[2]), *sorted(((c[1] if side in "SN" else c[0]), (w.spot(0, 0, 8)[1] if side in "SN" else w.spot(0, 0, 8)[0]))), 4.6, "dea_glass_dark", 12)
                    x, y, _ = w.spot(a + 6.5, 0, 2)
                    s.tube(x, y, 80, 160, 1.5, GREY, 6)
                    s.tube(x, y, 0, 60, 1.2, GREY, 6)
                elif thing == "hose" and walk(a + 14) and s.free(w, a, a + 26, 26, 52):
                    s.claim(w, "hose", a, a + 26, 26, 52)
                    hand = -1 if side in "NW" else 1
                    for k in range(4):  # coils, each one flat band
                        r, rows = 9.8 - k * 1.3, []
                        for j in range(15):
                            t = 2 * pi * j / 14
                            rows.append([(*w.spot(a + 13 + hand * q * cos(t), 40 + q * sin(t), 1.6 + (k % 2) * .5), 255, q, t * 9) for q in (r - .55, r + .55)])
                        s.sheet(own("paint_green"), rows[::-1])
                elif thing == "vent" and s.free(w, a, a + 16, 132, 146):
                    s.claim(w, "vent", a, a + 16, 132, 146)
                    s.box(w.box(a, a + 16, 132, 146, 0, 1), GREY)
                    for k in range(5):
                        s.box(w.box(a + 1.4, a + 14.6, 133.6 + 2.5 * k, 134.6 + 2.5 * k, 1, 2), DARK)
                elif thing == "patch":
                    wide, tall = rng.uniform(22, 46), rng.uniform(16, 34)
                    z = rng.uniform(34, 60)
                    if s.free(w, a, a + wide, z, z + tall):
                        s.claim(w, "patch", a, a + wide, z, z + tall)
                        s.box(w.box(a, a + wide, z, z + tall, 0, 1.1), rng.choice((PLYWOOD, own("siding_white"), own("siding_tan"), RUST, own("siding_slate"), GREY)))
                elif thing == "dish" and s.free(w, a, a + 20, 128, 156):
                    s.claim(w, "dish", a, a + 20, 128, 156)
                    s.prop("civ_sat_dish", *w.spot(a + 10, 136, 6), 200 + rng.uniform(-20, 20), .55)
        # The steel tongue it was towed in on, still sticking out of one end
        side = "W" if b.x2 - b.x1 > b.y2 - b.y1 else "S"
        w = Wall(b[1:5], side)
        tip = w.spot(w.long / 2, 0, 46)
        if not any(r[0] - 30 < tip[0] < r[2] + 30 and r[1] - 30 < tip[1] < r[3] + 30 for r in g.solid if r != b[1:5]) and (L.cell(*tip[:2]) not in g.cells):
            for e in (-1, 1):
                s.pole(w.spot(w.long / 2 + e * 34, 16, 0), w.spot(w.long / 2 + e * 3, 16, 44), 2.4, RUSTY)
        # A blue sheet over whatever leaks
        if rng.random() < .4:
            x1, y1, x2, y2 = b[1:5]
            along = x2 - x1 >= y2 - y1
            lo, hi, c0, c1 = (x1, x2, y1, y2) if along else (y1, y2, x1, x2)
            a, half, side = rng.uniform(lo + 90, hi - 170), (c1 - c0) / 2, rng.choice((-1, 1))
            mid, rows = (c0 + c1) / 2, []
            for k in range(6):
                t = k / 5
                line = []
                for j in range(5):
                    u = j / 4
                    c = mid + side * (half + 8) * (.06 + .9 * u)
                    z = 171 + 17 * (1 - abs(c - mid) / (half + 8)) + 1.2 + .9 * sin(5 * t + 4 * u)
                    p = a + 86 * t + 5 * sin(3 * u)
                    line.append(((p, c) if along else (c, p)) + (z, 255, 86 * t, 90 * u))
                rows.append(line)
            flip = (side > 0) == along
            s.sheet(own("paint_blue"), rows if flip else rows[::-1])
            for t, u in ((.05, .1), (.95, .1), (.05, .9), (.95, .9), (.5, .5)):
                c, p = mid + side * (half + 8) * (.06 + .9 * u), a + 86 * t
                s.prop("tire_rubber_worn", *((p, c) if along else (c, p)), 171 + 17 * (1 - abs(c - mid) / (half + 8)) + 5, (90, rng.uniform(0, 360), 0), .9)


# --- Yards --------------------------------------------------------------------------------

def yards(s, busy, g):
    """Lawn ornaments, planters, chairs and rubbish bags, kept close to the trailers."""
    rng = s.rng
    for b in L.TRAILERS:
        if b.kind == "burned":
            continue
        for side in "SENW":
            w = Wall(b[1:5], side)
            a = rng.uniform(10, 60)
            while a < w.long - 24:
                d = rng.uniform(16, 34)
                x, y, _ = w.spot(a, 0, d)
                blocked = any(g0 - 24 < a < g1 + 24 for g0, g1 in busy.get((b.name, side), []))
                if not blocked and g.open(x, y, 14):
                    ornament(s, x, y, w.yaw, rng)
                a += rng.uniform(44, 120)


def ornament(s, x, y, yaw, rng):
    kind = rng.choice(("flamingo", "flamingos", "gnome", "chair", "chairs", "planter", "tire planter", "bags", "bricks", "watering", "bike", "cans", "rug", "toys", "boxes"))
    turn = lambda by=30: yaw + rng.uniform(-by, by)
    if kind == "flamingo":
        s.prop("dea_flamingo", x, y, 0, rng.uniform(0, 360), rng.uniform(.9, 1.05))
    elif kind == "flamingos":
        for k in range(3):
            s.prop("dea_flamingo", x + rng.uniform(-14, 14), y + rng.uniform(-14, 14), rng.uniform(-3, 0), (rng.uniform(-9, 9), rng.uniform(0, 360), 0), rng.uniform(.8, 1.05))
    elif kind == "gnome":
        s.prop("dea_gnome", x, y, 0, turn(), rng.uniform(.8, 1.1))
    elif kind == "chair":
        s.prop(rng.choice(("dea_chair_white", "dea_chair_green", "dea_chair_white")), x, y, 0, turn(40))
        s.prop("dea_can_red", x + 14, y + 6, 0, 0)
    elif kind == "chairs":  # stacked, or one on its side
        if rng.random() < .5:
            for k in range(3):
                s.prop("dea_chair_white", x - k * .8, y, k * 4.4, turn(4))
        else:
            s.prop("dea_chair_white", x, y, 11, (0, rng.uniform(0, 360), 88))
    elif kind == "planter":
        s.prop("barrel_vintage_wood_curvy", x, y, 0, rng.uniform(0, 360), .52)
        s.prop("foliage_grass_flowers", x, y, 15, rng.uniform(0, 360), .55)
    elif kind == "tire planter":
        s.prop("tire_rubber_worn", x, y, 3.8, (90, rng.uniform(0, 360), 0), 1.05)
        s.prism(on_ellipse(x, y, 8.4, 8.4, 10), "z", 0, 5, SOIL)
        s.prop("foliage_plant_lion_ear_flower_medium" if rng.random() < .5 else "foliage_grass_flowers", x, y, 4, rng.uniform(0, 360), .55)
    elif kind == "bags":
        for k in range(rng.randint(2, 4)):
            s.prop(rng.choice(("trash_bag_large_01_green", "trash_bag_large_02_green", "trash_bag_large_03_green", "trash_bag_small_01_white", "trash_bag_small_02_white")), x + rng.uniform(-15, 15), y + rng.uniform(-10, 10), 0, rng.uniform(0, 360), rng.uniform(.75, 1))
    elif kind == "bricks":
        s.prop(rng.choice(("debris_brick_pile_01_sml_red", "debris_brick_pile_01_sml_tan")), x, y, -1, rng.uniform(0, 360), .55)
    elif kind == "watering":
        s.prop("farm_tools_wateringcan", x, y, 0, rng.uniform(0, 360), .85)
        s.prop("bucket_plastic_small_blue_dirty", x + 14, y + 4, 0, 0)
    elif kind == "bike":
        s.prop(rng.choice(("bicycle_red_dirty", "bicycle_blue_dirty", "bicycle_yellow_dirty")), x, y, 7, (0, rng.uniform(0, 360), 80), .85)  # dropped on its side
    elif kind == "cans":
        s.prop("crate_milk_plastic_grey", x, y, 0, turn())
        for k in range(6):
            s.prop("dea_can_red", x + rng.uniform(-12, 12), y + rng.uniform(-12, 12), 13 if k < 2 else 0, 0)
    elif kind == "rug":
        s.box((x - 15, y - 10, 0, x + 15, y + 10, .7), rng.choice(("t7_cloth_carpet_backing", "dea_carpet_red")))
        s.prop("box_cardboard_food_01", x, y, .7, turn(), .6)
    elif kind == "toys":
        s.prop("ball_rubber_gym_01_small_red", x, y, 5, 0, .6)
        s.prop("ball_rubber_gym_01_small", x + 15, y - 6, 4, 0, .5)
        s.prop("bucket_plastic_small_blue_dirty", x - 12, y + 5, 5, (90, 40, 0), .6)
    elif kind == "boxes":
        s.prop("box_cardboard_a_open01", x, y, 0, turn(), .7)
        s.prop("box_cardboard_d_closed", x + 18, y + 3, 0, turn(), .8)


# --- Overhead, and a few set-piece corners ------------------------------------------------

def overhead(s):
    """A wire from each pole to the trailers either side of it, and flags across the lane."""
    poles = [b for b in L.PROPS if b.kind == "pole"]
    for b in L.TRAILERS:
        if b.kind == "burned":
            continue
        ends = [(b.x2, (b.y1 + b.y2) / 2 + 30), (b.x1, (b.y1 + b.y2) / 2 + 30)]
        pole = min(poles, key=lambda p: min(hypot(p.x1 - x, p.y1 - y) for x, y in ends))
        end = min(ends, key=lambda e: hypot(pole.x1 - e[0], pole.y1 - e[1]))
        if hypot(pole.x1 - end[0], pole.y1 - end[1]) < 720:
            s.tube(*end, 168, 196, 1.6, GREY, 6)
            wire(s, (pole.x1 + 8, pole.y1 + 8, 288), (*end, 195), 16, .6)
    for y, z in ((400, 184), (-700, 184), (1120, 184)):
        bunting(s, (-256, y, z), (248, y + 60, z + 6), LINE, 26)
    string_lights(s, (-256, 560, 178), (248, 660, 184), 26)
    string_lights(s, (-256, 1560, 178), (248, 1500, 184), 26)


def corners(s):
    """Signs on sticks where people come and go, and what floats on the lake."""
    post_sign(s, "sign_slow", -236, -1500, "E", 26, 34)
    post_sign(s, "sign_slow", -1204, 824, "S", 26, 34)
    post_sign(s, "sign_lake", 1486, -560, "W", 46, 30)
    post_sign(s, "sign_lake", 1716, 1300, "W", 46, 30)
    post_sign(s, "sign_lot", -1932, 456, "N", 40, 22)
    post_sign(s, "sign_band", -240, 1300, "E", 18, 34)
    rng = s.rng
    for x, y in ((1640, -900), (1720, -300), (1900, 300), (1980, 900), (2380, 1240), (2420, 1640), (1900, 2100), (2700, 600), (2100, -1500)):
        s.prop(rng.choice(("dea_buoy_orange", "dea_buoy_green")), x, y, -21, (rng.uniform(-14, 14), rng.uniform(0, 360), rng.uniform(-14, 14)), 1.2)
    # A swimming raft on oil drums, and a car nobody owns up to
    x, y = 1900, -1000
    s.box((x - 60, y - 48, -6, x + 60, y + 48, -2), PLANKS, True)
    for dx in (-44, 44):
        for dy in (-30, 30):
            s.beam("x", (y + dy, -15), x + dx - 17, x + dx + 17, 11, own("paint_blue"), 10, True)
    s.prop("dea_chair_white", x + 20, y + 10, -2, 200)
    s.prop("boat_life_preserver_dirty", x - 30, y - 20, 0, (90, 30, 0), 1)
    s.prop("dea_sedan_wreck", 1840, 60, -44, (24, 20, 6), 1, True)
    # On the dock: life rings on the posts, nets, floats and rope
    from looks import PIER
    for k in (1, 3):
        s.prop("boat_life_preserver_dirty", PIER[0] + 24 + k * (PIER[2] - PIER[0] - 40) / 5, PIER[3] + 1, 20, 0, .85)
    s.prop("fishing_nets_pile", 1440, 1660, 0, 20, .42)
    s.prop("fishing_nets_float_02", 1764, 1350, 76, 0, .8)
    for x, y in ((1786, 1462), (1892, 1460)):
        for k in range(4):
            s.prism(on_ellipse(x, y, 10 - k * 1.2, 10 - k * 1.2, 12), "z", k * 1.5, k * 1.5 + 1.5, ROPE)
    for x, y, z in ((-1200, -40, 74), (-1000, 420, 60), (-2300, -540, 84)):
        s.prop("clothes_hanging_02_clothesline_tshirt", x, y, z, 90, .9) if False else None


def dress(s, scene, busy, roads):
    g = Ground(scene, roads)
    trailers(s, busy, g)
    fences(s, scene, g)
    yards(s, busy, g)
    overhead(s)
    corners(s)
    ground(s, g)

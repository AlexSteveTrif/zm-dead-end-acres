"""The rest of the park's set pieces: the Bed & Beans resort, the roadside, ringside, the shore, the camp and the power yard.
Our own designs, with their own names and signs. Each one sits inside an invisible block from tools/layout.py.
"""
from math import cos, hypot, pi, sin

import layout as L
from clutter import soft
from looks import (CONCRETE, DARK, DARK_WOOD, DIRT_OVER, GREY, OLD_PLANKS, PLANKS, PLYWOOD, POOL, RUBBER, RUST, RUSTY, SHINGLES, SOIL, WHITE, Local, Wall, on_ellipse, own, patch, trap_points)
from places import BRASS, CANVAS, ROPE, STEEL, bunting, gable, lamp, post_sign, string_lights, wire
from setpieces import COPPER, SCRAP, effect, tilt
from yards import BAGS, FLOWERS, GRASSES, toolbox


# --- Bed & Beans --------------------------------------------------------------------------

THEMES = {  # rug, wall picture, what hangs over the bed, and what the sign calls it
    "The Penthouse": ("sin_wool_blanket_flat_01_red", "sign_band", "cai_lantern_round_b_gold"), "The Economy": ("debris_cardboard_flat_05", "sign_out", None),
    "The Honeymoon": ("sin_wool_blanket_flat_01_red", "sign_dog", "cai_lantern_round_d_copper"), "The Lake View": ("sin_wool_blanket_flat_01_blue", "sign_lake", "cai_lantern_round_a_copper"),
    "The Quiet One": ("sin_wool_blanket_flat_01_green", "sign_slow", "cai_lantern_round_c_copper"),
}


def shed(s, k, h):
    """One guest shed: board walls, a pitched roof, its door hooked open, and a room somebody made an effort with."""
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
    # The doors are folded right back against the wall, so nobody has to open them
    for lo, hi in ((max(2, a0 - 46), a0 - 6), (a1 + 6, min(w.long - 2, a1 + 46))):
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
        if side not in (h.door,) and v.long > 150 and s.free(v, v.long / 2 - 24, v.long / 2 + 24, 44, 84):  # a window with a box of flowers
            m = v.long / 2
            s.claim(v, "window", m - 24, m + 24, 40, 86)
            s.box(v.box(m - 18, m + 18, 50, 80, 0, .9), "dea_glass_dark")
            for q in ((m - 21, m - 18, 47, 83), (m + 18, m + 21, 47, 83), (m - 18, m + 18, 47, 50), (m - 18, m + 18, 80, 83), (m - 1, m + 1, 50, 80)):
                s.box(v.box(*q, 0, 1.9), WHITE)
    gable(s, x1, y1, x2, y2, high, 40, "y" if h.door in "SN" else "x", paint, (RUST, SHINGLES)[k % 2], 9, 4)
    # Its name over the door, a lamp beside it, and a mat
    s.words(w, h.name.upper().replace("THE ", ""), (a0 + a1) / 2, 100 + 6, 8.4, 1.2)
    lx, ly, _ = w.spot(a1 + 3, 0, 5)
    s.prop("lamp_old_wall_pan_01_on", *w.spot((a0 + a1) / 2, 0, 0)[:2], 128, w.yaw, .7)
    mx, my, _ = w.spot((a0 + a1) / 2, 0, 20)
    s.prop("door_mat_coir_0" + str(1 + k % 3), mx, my, .5, w.yaw, 1.1)
    # Inside: a rug, a lantern, a picture, a crate by the bed and a towel folded into something that was meant to be a swan
    rug, art, light = THEMES[h.name]
    s.prop(rug, *mid, .4, 90 * k + 8, 1.05)
    if light:
        s.prop(light, *mid, high - 12, 0, 1.2)
        s.tube(*mid, high - 3, high + 22, .3, DARK, 5)
    else:
        s.prop("light_led_bulb_on", *mid, high - 8, 0, 1)
    lamp(s, *mid, high - 24, 170, "1 0.74 0.45", 6.2)
    back = {"S": "N", "N": "S", "E": "W", "W": "E"}[h.door]
    inner = {"N": (x1 + 8, y2 - 8, x2 - 8, y2), "S": (x1 + 8, y1, x2 - 8, y1 + 8), "E": (x2 - 8, y1 + 8, x2, y2 - 8), "W": (x1, y1 + 8, x1 + 8, y2 - 8)}[back]
    v = Wall(inner, h.door)
    m = v.long / 2
    s.picture(art, v, m + 8, m + 32, 46, 46 + 24 * s.shape_of(art) / 100, .5)
    for z in range(8, int(high), 48):
        s.box(v.box(0, v.long, z, z + 3, 0, 1.6), DARK_WOOD)


def cot(s, b):
    """A narrow bed: a frame, one of our mattresses, a pillow and a folded blanket."""
    p, rng = Local(s, b, .6), s.rng
    n, w = p.long, p.wide
    for a in (1, n - 4):
        for c in (2, w - 5):
            p.box(a, a + 3, c, c + 3, 0, 22 if a > 4 else 30, DARK_WOOD)
        p.box(a, a + 2, 4, w - 4, 10, 20 if a > 4 else 29, OLD_PLANKS)
    p.box(3, n - 3, 3, w - 3, 11, 13.6, OLD_PLANKS)
    p.prop("dea_mattress_" + rng.choice(("stripe", "plain")), n / 2, w / 2, 13.4, 0, min(.96, (n - 6) / 76))
    p.prop("bed_pillow_barrack", 14, w / 2, 24, 90, .74)
    p.prop("sin_wool_blanket_folded_01_" + rng.choice(("blue", "red", "tan")), n - 18, w / 2, 21.4, 90, .8)


def beancan(s, b):
    """The World's Second Largest Can of Beans. The largest is in another province, and nobody here will say its name."""
    x, y, rng = (b.x1 + b.x2) / 2 + 14, (b.y1 + b.y2) / 2, s.rng
    r, low, high = 60, 18, 176
    for k in range(4):  # it stands on a crib of railway ties
        for off in (-52, -18, 16, 50):
            box = (x - 66, y + off - 6, x + 66, y + off + 6) if k % 2 == 0 else (x + off - 6, y - 66, x + off + 6, y + 66)
            s.box((*box[:2], 4.4 * k, *box[2:], 4.4 * k + 4.4), DARK_WOOD if k % 2 else OLD_PLANKS, True)
    s.tube(x, y, low, high, r - 1, STEEL, 28, True)
    n = 40
    for zz, rr in ((low, r + 1.6), (low + 5, r + .6), (low + 24, r + .9), (low + 30, r + .9), (high - 32, r + .9), (high - 26, r + .9), (high - 6, r + .6), (high - 1, r + 1.6)):
        s.tube(x, y, zz, zz + 2.4, rr, STEEL, 28)
    z0, z1 = low + 33, high - 33
    for half in (0, 1):  # the label goes all the way round, in two pieces
        rows = []
        for i in range(n // 2 + 1):
            t = -pi / 2 - pi * 2 * (i + half * n / 2) / n
            rows.append([(x + (r + .4) * cos(t), y + (r + .4) * sin(t), z, 255, (1 - i / (n / 2)) * 64 + 64 * (1 - half), v) for z, v in ((z0, 32), (z1, 0))])
        s.sheet("dea_label_beans", rows[::-1])
    # The lid is peeled back, and something red and lumpy has set hard inside
    s.tube(x, y, high - 9, high - 4, r - 3, own("beans"), 28, True)
    for _ in range(46):
        t, q = rng.uniform(0, 2 * pi), (r - 10) * rng.random() ** .5
        s.prism(on_ellipse(x + q * cos(t), y + q * sin(t), rng.uniform(4, 6), rng.uniform(3, 4), 8, t), "z", high - 5, high - 3 + rng.uniform(0, 2.4), own("beans"))
    for face, off in ((1, 0), (-1, .6)):  # a round lid, bent up from its hinge
        q = r - 3
        rows = []
        for k in range(13):
            t = -1 + 2 * k / 12
            half, rise = q * max(0, 1 - t * t) ** .5, (t + 1) / 2
            rows.append([(x + q * .72 + 26 * rise ** 1.6 + off, y + half * (j / 4 - 1), high - 4 + 2 * q * rise * .94, 255, q * t, half * (j / 4 - 1)) for j in range(9)])
        s.sheet(STEEL, rows[::face])
    # Its plaque, and the fire people sit round at night
    post_sign(s, "sign_can", b.x1 + 58, b.y1 + 9, "S", 64, 20)
    fx, fy = b.x1 + 34, y + 6
    s.prop("camp_fire_pit_bricks", fx, fy, 0, 20, .92, True)
    s.prop("camp_fire_pit_burnt_logs", fx, fy, 2, 0, 1)
    effect(s, "fire/fx_fire_line_xxsm_evb", fx, fy, 8)
    effect(s, "smoke/fx_smk_tendril_md_gray_lt_os", fx, fy, 24)
    lamp(s, fx, fy, 34, 230, "1 0.5 0.18", 6.6)
    for lx, ly, turn in ((b.x1 + 34, b.y1 + 34, 0), (b.x1 + 34, b.y2 - 22, 0)):
        s.beam("x", (ly, 13), lx - 26, lx + 26, 7.4, DARK_WOOD, 10, True)
        s.beam("x", (ly, 6), lx - 16, lx - 8, 5, OLD_PLANKS, 8, True)
        s.beam("x", (ly, 6), lx + 8, lx + 16, 5, OLD_PLANKS, 8, True)
    for px, py in ((b.x1 + 8, b.y1 + 60), (b.x1 + 9, b.y2 - 54)):
        s.prop("dea_chair_green", px + 6, py, 0, 0, .95, True)
    string_lights(s, (x - 20, y - r, high), (b.x1 + 6, b.y1 + 6, 74), 8)
    string_lights(s, (x - 20, y + r, high), (b.x1 + 6, b.y2 - 6, 74), 8)
    for py in (b.y1 + 6, b.y2 - 6):
        s.tube(b.x1 + 6, py, 0, 78, 1.8, DARK_WOOD, 6, True)


def hottub(s, b):
    """The Spa: a cattle trough on a deck, with a wood stove to warm it and strict rules."""
    x, y, rng = (b.x1 + b.x2) / 2 + 8, (b.y1 + b.y2) / 2, s.rng
    s.box((b.x1 + 2, b.y1 + 2, 0, b.x2 - 2, b.y2 - 2, 9), PLANKS, True)
    r = 49
    s.tube(x, y, 9, 12, r + .6, STEEL, 26, True)
    rim, bed = on_ellipse(x, y, r, r, 26), on_ellipse(x, y, r - 2.6, r - 2.6, 26)
    for k in range(26):
        q = (k + 1) % 26
        s.prism([rim[k], rim[q], bed[q], bed[k]], "z", 9, 39, STEEL, True)
    disc = lambda q, z: [[(x + side * (q * q - (q * k / 7) ** 2) ** .5, y + q * k / 7, z, 255, 40 * side, -40 * k / 7) for k in range(-7, 8)] for side in (-1, 1)]
    s.sheet(own("paint_teal"), disc(r - 3, 24))
    s.water(POOL, disc(r - 2.8, 34))
    effect(s, "steam/fx_steam_sm_leak_spire", x, y, 35)
    effect(s, "dlc0/factory/fx_fog_ground_light_md_factory", x, y, 36)
    s.box((b.x1 + 6, b.y1 + 8, 9, b.x1 + 26, b.y1 + 34, 34), DARK, True)  # the stove
    s.tube(b.x1 + 16, b.y1 + 20, 34, 92, 3, DARK, 8)
    s.tube(b.x1 + 16, b.y1 + 20, 92, 95, 5, DARK, 8)
    effect(s, "smoke/fx_smk_barrel_30x30", b.x1 + 16, b.y1 + 20, 94)
    s.box((b.x1 + 15, y - 16, 9, b.x1 + 27, y + 16, 20), OLD_PLANKS, True)  # a step up
    s.prop("bucket_plastic_small_blue_dirty", b.x2 - 12, b.y1 + 12, 9, 0, 1, True)
    s.prop("ball_rubber_gym_01_small_red", x + 22, y - 16, 38, 0, .5)
    s.prop("sin_wool_blanket_folded_01_tan", b.x1 + 16, b.y2 - 16, 9, 20, .7, True)
    s.prop("dea_flamingo", b.x2 - 8, b.y2 - 9, 9, 220, 1)
    post_sign(s, "sign_spa", b.x2 - 26, b.y2 - 4, "N", 38, 24)


def frontdesk(s, b):
    """Reception: a counter, a bell nobody answers, a rack of keys that all open the same lock."""
    x1, y1, x2, y2 = b[1:5]
    rng = s.rng
    s.box((x1 + 2, y1 + 4, 0, x2 - 2, y1 + 8, 40), own("boards_teal"), True)
    s.box((x1 + 2, y1 + 1, 40, x2 - 2, y1 + 18, 42.6), PLANKS, True)
    for x in (x1 + 2, x2 - 6):
        s.box((x, y1 + 4, 0, x + 4, y1 + 8, 86), WHITE, True)
        s.box((x, y2 - 6, 0, x + 4, y2 - 2, 94), WHITE, True)
    s.box((x1 + 6, y2 - 5, 0, x2 - 6, y2 - 3, 92), OLD_PLANKS, True)
    s.prism([(y1 - 6, 84), (y2 + 2, 95), (y2 + 2, 98), (y1 - 6, 87)], "x", x1 - 6, x2 + 6, RUST, True)
    w = Wall((x1 + 6, y2 - 5, x2 - 6, y2 - 3), "S")
    s.box(w.box(8, 44, 50, 76, 0, 1.4), DARK_WOOD)
    for k in range(10):
        s.box(w.box(12 + 7 * (k % 5), 13.4 + 7 * (k % 5), 56 + 10 * (k // 5), 61 + 10 * (k // 5), 1.4, 2.2), BRASS)
    s.picture("sign_rates", w, 52, 92, 44, 44 + 40 * s.shape_of("sign_rates") / 100, .6)
    s.tube(x1 + 22, y1 + 9, 42.6, 44, 2.6, BRASS, 12)
    s.tube(x1 + 22, y1 + 9, 44, 45.4, .7, DARK, 6)
    for kind, x, z, t in (("nt_2020_books_row02", 66, 42.6, 270), ("foliage_flower_bouquet_jar_dead", 90, 42.6, 0), ("dea_bean_tin", 40, 42.6, 0), ("dea_bean_tin", 45, 42.6, 60)):
        s.prop(kind, x1 + x, y1 + 10, z, t, .8)
    s.prop("barstool_modern_02_red", x1 + 56, y2 - 16, 0, 20, .9, True)
    s.picture("sign_desk", Wall((x1 + 14, y1 - 6, x2 - 14, y1 - 5), "S"), 0, x2 - x1 - 28, 70, 70 + (x2 - x1 - 28) * s.shape_of("sign_desk") / 100, .5)
    lamp(s, (x1 + x2) / 2, y1 + 24, 76, 170)


def resort(s):
    """The sheds themselves, and everything that joins them up: a path of planks, lanterns, signposts and a hammock."""
    rng = s.rng
    for k, h in enumerate(L.SHEDS):
        shed(s, k, h)
    paths = [((-1976, -1040), (-1976, -850)), ((-2100, -1090), (-2222, -1230)), ((-1990, -1360), (-2116, -1450)), ((-1830, -1360), (-1770, -1450)), ((-1790, -1210), (-1636, -1210)), ((-1840, -900), (-1650, -690)), ((-1420, -800), (-1620, -1000))]
    for (xa, ya), (xb, yb) in paths:  # duckboards, laid straight on the grass
        long = hypot(xb - xa, yb - ya)
        dx, dy = (xb - xa) / long, (yb - ya) / long
        for k in range(int(long // 13)):
            cx, cy = xa + dx * (13 * k + 6) + rng.uniform(-2, 2), ya + dy * (13 * k + 6) + rng.uniform(-2, 2)
            wide, deep = 24 + rng.uniform(-3, 3), 4.8
            turn = rng.uniform(-.06, .06)
            ax, ay = dx * cos(turn) - dy * sin(turn), dx * sin(turn) + dy * cos(turn)
            s.prism([(cx + ax * e * deep - ay * f * wide, cy + ay * e * deep + ax * f * wide) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "z", 0, 1.3 + rng.uniform(0, .5), rng.choice((OLD_PLANKS, PLANKS, OLD_PLANKS)))
    for x, y in ((-2010, -872), (-2166, -1108), (-1700, -1100), (-1680, -960), (-1900, -1420), (-1560, -906)):
        s.tube(x, y, 0, 6, 3.4, DARK_WOOD, 8)
        s.prop("cai_lantern_round_e_copper", x, y, 6, rng.uniform(0, 360), 1.4)
    # A signpost that points at everything at once
    x, y = -1690, -1052
    s.tube(x, y, 0, 96, 2.4, DARK_WOOD, 8)
    for k, (text, paint) in enumerate((("SPA", "paint_sea"), ("BEANS", "paint_orange"), ("BED", "paint_cream"), ("EXIT", "paint_maroon"))):
        z, side = 84 - 13 * k, 1 if k % 2 else -1
        w = Wall((min(x, x + side * 38), y - 3.4, max(x, x + side * 38), y - 2.2), "S")
        s.box((w.rect[0], y - 3.4, z - 1.4, w.rect[2], y - 2.2, z + 9), own(paint))
        s.words(w, text, 19, z + .6, 6.4, .3)
    for a, b in (((-1700, -520, 96), (-1540, -330, 100)), ((-2190, -616, 104), (-2420, -430, 96)), ((-1904, -720, 108), (-1728, -640, 100))):
        string_lights(s, a, b, 14)


# --- The roadside -------------------------------------------------------------------------

def stack(s, b):
    """Pallets, boxes and barrels under half a tarp."""
    p, rng = Local(s, b), s.rng
    for a in (p.long * .27, p.long * .73):
        for z in range(3):
            p.prop("pallet_wood_damaged", a, p.wide / 2, 5.2 * z, rng.uniform(-3, 3), min(1.2, p.long / 104))
    top = 16
    for a, c, kind, scale in ((.24, .32, "box_wood_01_lrg", 1.2), (.26, .72, "box_cardboard_a_closed", .84), (.56, .4, "cardboard_box_pallet_wrapping_02", .74), (.80, .3, "box_wood_01_lrg", 1.1), (.80, .72, "barrel_metal_55gal_green_drk", .9), (.52, .84, "box_wood_01_long", 1)):
        p.prop(kind, p.long * a, p.wide * c, top, rng.uniform(-12, 12), scale)
    for a, c, kind in ((.26, .34, "crate_milk_plastic_red"), (.27, .7, "box_cardboard_b_closed"), (.78, .3, "box_wood_01_sm")):
        p.prop(kind, p.long * a, p.wide * c, top + 23, rng.uniform(-20, 20), 1)
    p.prop("plastic_tarp_cover_torn_blue_03", p.long * .5, p.wide * .5, 12, rng.choice((0, 90)), min(.86, p.wide / 104), False)
    p.prop("tire_rubber_worn", 13, 8, 12.4, (-14, 180, 0), 1)


def skip(s, b):
    """A steel skip, overdue for collection by about a year."""
    x1, y1, x2, y2 = b.x1 + 6, b.y1 + 8, b.x2 - 6, b.y2 - 8
    rng, paint = s.rng, own("paint_sea")
    for y in (y1, y2 - 3):
        s.prism([(x1 + 16, 4), (x2 - 16, 4), (x2, 52), (x1, 52)], "y", y, y + 3, paint, True)
    for a, c in (((x1 + 16, 4), (x1, 52)), ((x2 - 16, 4), (x2, 52))):
        s.prism([a, (a[0] + 3 * (1 if a[0] < (x1 + x2) / 2 else -1), 4), (c[0] + 3 * (1 if a[0] < (x1 + x2) / 2 else -1), 52), c], "y", y1, y2, paint, True)
    s.box((x1 + 12, y1, 2, x2 - 12, y2, 5), paint, True)
    s.box((x1 - 1, y1 - 1.4, 50, x2 + 1, y1 + 3, 54), RUSTY, True)
    s.box((x1 - 1, y2 - 3, 50, x2 + 1, y2 + 1.4, 54), RUSTY, True)
    s.box((x1 + 4, y1 + 3, 5, x2 - 4, y2 - 3, 36), SOIL, True)
    for _ in range(26):
        s.prop(rng.choice(BAGS + ("debris_junkyard_scrap_bit_12", "washing_machine_dirty", "tire_rubber_worn")), rng.uniform(x1 + 18, x2 - 18), rng.uniform(y1 + 14, y2 - 14), rng.uniform(34, 46), tilt(s, 26), rng.uniform(.66, 1))
    for kind, z in (("bed_mattress_barrack", 58), ("couch_victorian_velvet_01_green_worn", 40), ("bicycle_red_dirty", 52), ("debris_wood_board_cluster_01", 56)):
        s.prop(kind, (x1 + x2) / 2 + rng.uniform(-14, 14), (y1 + y2) / 2 + rng.uniform(-14, 14), z, tilt(s, 24), .82)
    s.words(Wall((x1, y1, x2, y2), "S"), "NO COUCHES", (x2 - x1) / 2, 24, 11, .8)


def roadblock(s, b):
    """ROAD CLOSED, MOSTLY."""
    x, y, rng = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, s.rng
    for k, px in enumerate((b.x1 + 14, b.x2 - 14, b.x1 + 46)):
        s.prop("barrel_traffic_plastic_01", px, y + (0, 0, -18)[k], 0, rng.uniform(0, 360), .9, True)
    for z in (18, 32):  # a striped sawhorse
        for k in range(10):
            s.box((x - 40 + 8 * k, y - 1, z, x - 32 + 8 * k, y + 1, z + 9), own("paint_orange") if k % 2 else WHITE, True)
    for px in (x - 34, x + 32):
        s.pole((px, y - 13, 0), (px, y, 42), 1.3, DARK_WOOD)
        s.pole((px, y + 13, 0), (px, y, 42), 1.3, DARK_WOOD)
    for px in (x - 34, x + 32):
        s.box((px - 3, y - 2, 41, px + 3, y + 2, 48), own("paint_orange"))
    s.picture("sign_closed", Wall((x - 22, y - 2, x + 22, y - 1), "S"), 0, 44, 12, 12 + 44 * s.shape_of("sign_closed") / 100, .4)
    s.prop("tire_rubber_worn", b.x2 - 18, b.y1 + 14, 3.4, (90, 0, 0), 1.1, True)


def smoker(s, b):
    """The barrel smoker behind the burger RV, on its own trailer, with a woodpile and a table."""
    x, y, rng = b.x1 + 74, b.y2 - 38, s.rng
    s.beam("x", (y, 41), x - 50, x + 46, 18, DARK, 18, True)
    s.beam("x", (y, 41), x - 51, x - 49, 15, RUSTY, 18)
    s.box((x + 46, y - 14, 20, x + 72, y + 14, 44), DARK, True)
    s.tube(x - 36, y, 56, 108, 4.4, DARK, 10)
    s.tube(x - 36, y, 108, 112, 6.8, DARK, 10)
    effect(s, "smoke/fx_smk_barrel_30x30", x - 36, y, 112)
    s.box((x - 38, y - 26, 38, x + 34, y - 17, 40), PLANKS, True)
    for dx in (-22, 14):
        s.box((x + dx, y - 20, 46, x + dx + 10, y - 18, 48), BRASS)
    for px in (x - 30, x + 26):
        for side in (-1, 1):
            s.beam("y", (px, 11), *sorted((y + side * 17, y + side * 24)), 11, RUBBER, 14, True)
        s.box((px - 2, y - 18, 10, px + 2, y + 18, 24), RUSTY, True)
    for k in range(3):
        s.prop(rng.choice(("log_wood_pile_01", "log_wood_pile_02")), b.x2 - 24, b.y1 + 20 + 30 * k, 0, 90, 1, True)
        if k < 2:
            s.prop("log_wood_pile_01", b.x2 - 24, b.y1 + 36 + 30 * k, 19, 90, .95, True)
    s.box((b.x1 + 10, b.y1 + 8, 28, b.x1 + 100, b.y1 + 34, 30.4), PLYWOOD, True)
    for px in (b.x1 + 13, b.x1 + 93):
        for py in (b.y1 + 11, b.y1 + 28):
            s.box((px, py, 0, px + 3, py + 3, 28), DARK_WOOD, True)
    for kind, dx, t in (("farm_tools_wrench", 20, 90), ("food_sack_potato_01", 44, 80), ("bucket_plastic_small_white_dirty", 66, 0), ("diner_table_ketchup", 82, 0), ("diner_table_mustard", 87, 0)):
        s.prop(kind, b.x1 + 10 + dx, b.y1 + 21, 30.4, t, .8, True)


# --- The end of the lane ------------------------------------------------------------------

def announcer(s, b):
    """A card table, a microphone made from a flashlight, and two speakers out of somebody's van."""
    x, y, rng = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, s.rng
    s.box((x - 16, y - 30, 28, x + 16, y + 30, 30), PLYWOOD, True)
    for dx in (-14, 11):
        for dy in (-28, 25):
            s.box((x + dx, y + dy, 0, x + dx + 3, y + dy + 3, 28), GREY, True)
    for face in (1, -1):
        s.sheet(own("curtain_green"), [[(x - 16.4 - .8 * sin(k), y - 30 + 6 * k, z, 255, 6 * k, -z) for z in (4, 29)] for k in range(11)][::face])
    for dy in (-34, 34):
        s.box((x - 12, y + dy - 11, 0, x + 12, y + dy + 11, 44), DARK, True)
        for z, r in ((13, 8), (32, 6)):
            s.beam("x", (y + dy, z), x - 13, x - 12, r, GREY, 14)
    s.tube(x - 6, y, 30, 44, .6, STEEL, 6)
    s.prop("dea_can_green", x - 6, y, 43, (70, 180, 0), .9)
    s.tube(x + 6, y - 18, 30, 36, 5, BRASS, 14)
    for kind, dx, dy in (("nt_2020_books_row02", 6, 14), ("p6_bar_beer_glass", -4, 18), ("playing_cards_single_as", 0, -8), ("boxing_gloves_lt", 8, 2)):
        s.prop(kind, x + dx, y + dy, 30.4, rng.uniform(0, 360), .8)
    for dy in (-14, 14):
        s.prop("dea_chair_white", x + 30, y + dy, 0, 180 + rng.uniform(-14, 14), .95, True)


def bleachers(s, b):
    """Three rows of planks on whatever was the right height."""
    rng = s.rng
    n = round((b.x2 - b.x1) / 52)
    for row, z in enumerate((16, 32, 48)):
        y = b.y1 + 4 + 17 * row
        s.box((b.x1 + 4, y, z, b.x2 - 4, y + 13, z + 2.4), PLANKS, True)
        for k in range(n + 1):
            x = b.x1 + 14 + (b.x2 - b.x1 - 28) * k / n
            if row == 0:
                for j in range(2):
                    s.box((x - 8, y + 2, 8 * j, x + 8, y + 10, 8 * j + 7.8), CONCRETE, True)
            else:
                s.box((x - 5, y + 2, 0, x + 5, y + 11, z), OLD_PLANKS if (k + row) % 2 else DARK_WOOD, True)
    for _ in range(14):
        row = rng.randrange(3)
        s.prop(rng.choice(("dea_can_red", "debris_trash_food_box_02", "debris_trash_cup_red_01", "dea_can_green", "debris_trash_paperbag_01_brown")), rng.uniform(b.x1 + 16, b.x2 - 16), b.y1 + 10 + 17 * row, 18.4 + 16 * row, rng.uniform(0, 360))
    s.prop("sin_wool_blanket_folded_01_blue", b.x1 + 60, b.y1 + 27, 34.4, 10, .8)
    s.prop("bed_pillow_barrack_folded", b.x1 + 190, b.y1 + 44, 51, 80, .8)


def gazebo(s, b):
    """White, eight-sided, and the only thing on the lane that was built from plans."""
    x, y, rng = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, s.rng
    ring = on_ellipse(x, y, 88, 50, 8, pi / 8)
    s.prism(ring, "z", 0, 9, PLANKS, True)
    for k, (px, py) in enumerate(ring):
        qx, qy = ring[(k + 1) % 8]
        s.box((px - 2.4, py - 2.4, 9, px + 2.4, py + 2.4, 98), WHITE, True)
        for z in (34, 92):
            s.pole((px, py, z), (qx, qy, z), 1.6, WHITE)
        if k not in (4, 5):
            long = max(2, round(hypot(qx - px, qy - py) / 8))
            for j in range(1, long):
                s.box((px + (qx - px) * j / long - .7, py + (qy - py) * j / long - .7, 9, px + (qx - px) * j / long + .7, py + (qy - py) * j / long + .7, 34), WHITE)
        for z in (12,):
            s.prop(rng.choice(FLOWERS), px + (px - x) * .06, py + (py - y) * .08, 0, rng.uniform(0, 360), .8)
        s.prism([(px + (px - x) * .12, py + (py - y) * .12), (qx + (qx - x) * .12, qy + (qy - y) * .12), (x, y)], "z", 98, 100, WHITE)
    for n in range(5):  # the roof, in rings
        f = 1.12 - .24 * n
        s.prism(on_ellipse(x, y, 88 * f, 50 * f, 8, pi / 8), "z", 100 + 8 * n, 108.4 + 8 * n, own("paint_sea") if n % 2 == 0 else own("paint_cream"), True)
    s.tube(x, y, 140, 152, 1.4, BRASS, 8)
    s.prop("patio_sofa_loveseat_grey_dirty", x - 30, y, 9, 0, .94, True)
    s.prop("coffee_table_round_wood_01_worn", x + 12, y, 9, 0, .9, True)
    s.prop("foliage_flower_bouquet_jar_dead", x + 12, y, 27, 0, .8)
    string_lights(s, ring[2] + (96,), ring[6] + (96,), 6)
    lamp(s, x, y, 84, 210)


def ornaments(s, b):
    """The Standoff: nineteen gnomes against a flock of flamingos. Nobody has moved in years."""
    x, y, rng = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, s.rng
    s.prism(on_ellipse(x, y, 76, 76, 18), "z", 0, 4, SOIL, True)
    for k in range(18):
        px, py = on_ellipse(x, y, 74, 74, 18)[k]
        s.prop("boulder_rock_0" + str(1 + k % 5), px, py, 3, rng.uniform(0, 360), 1.05, True)
    for k in range(19):
        row, col = divmod(k, 5)
        s.prop("dea_gnome", x - 22 - 13 * row + rng.uniform(-3, 3), y - 44 + 22 * col + 9 * (row % 2) + rng.uniform(-3, 3), 4, rng.uniform(-16, 16), rng.uniform(.9, 1.3), True)
    for k in range(14):
        s.prop("dea_flamingo", x + 20 + 13 * (k % 3) + rng.uniform(-4, 4), y - 50 + 24 * (k // 3) + rng.uniform(-6, 6), 2, 180 + rng.uniform(-24, 24), rng.uniform(.95, 1.2), True)
    s.prop("dea_gnome", x - 14, y, 4, 0, 2.1, True)  # the general
    s.box((x - 1, y - 60, 4, x + 1, y + 60, 5), own("paint_red"))
    for _ in range(16):
        s.prop(rng.choice(FLOWERS), x + rng.uniform(-62, 62), y + rng.uniform(-62, 62), 3, rng.uniform(0, 360), rng.uniform(.35, .55))


def trampoline(s, b):
    """No shoes, no backflips, no more than one Kevin at a time."""
    x, y, rng = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, s.rng
    r = (b.x2 - b.x1) / 2 - 5
    outer, inner = on_ellipse(x, y, r, r, 20), on_ellipse(x, y, r - 9, r - 9, 20)
    for k in range(20):
        q = (k + 1) % 20
        s.prism([outer[k], outer[q], inner[q], inner[k]], "z", 32, 35, own("paint_blue") if k % 5 else own("paint_orange"), True)
        s.pole((*outer[k], 31), (*outer[q], 31), 1.3, STEEL, True)
    s.prism(inner, "z", 31, 32, RUBBER, True)
    for k in range(0, 20, 4):
        a, c = outer[k], outer[(k + 2) % 20]
        s.pole((*a, 31), (*a, 1), 1.3, STEEL, True)
        s.pole((*c, 31), (*c, 1), 1.3, STEEL, True)
        s.pole((*a, 2), (*c, 2), 1.3, STEEL, True)
    s.prop("ball_rubber_gym_01_small_red", x + 16, y - 9, 38, 0, .7)
    s.prop("dea_flamingo", x - 14, y + 12, 27, 40, 1)
    for px, py in ((x - 30, b.y1 + 6), (x - 18, b.y1 + 5)):
        s.prop("hazmat_boot_left", px, py, 0, rng.uniform(-30, 30) + 90, .8)


def pottingbench(s, b):
    """Where the flower bed's flowers come from, slowly."""
    p, rng = Local(s, b), s.rng
    p.box(4, p.long - 4, 14, p.wide - 12, 30, 33, PLANKS)
    p.box(6, p.long - 6, 16, p.wide - 14, 9, 11, OLD_PLANKS)
    for a in (5, p.long - 9):
        for c in (15, p.wide - 17):
            p.box(a, a + 4, c, c + 4, 0, 30, DARK_WOOD)
    back = p.wide - 13
    for a in (5, p.long / 2 - 2, p.long - 9):
        p.box(a, a + 3, back, back + 2, 30, 58, DARK_WOOD)
    p.box(4, p.long - 4, back - 8, back + 2, 48, 50, OLD_PLANKS)
    for k in range(9):
        a = 14 + (p.long - 28) * k / 8
        x, y = p.at(a, 24 + 6 * (k % 2))
        s.tube(x, y, 33, 41, 5.4, own("wall_peach"), 10, True)
        s.prop(rng.choice(FLOWERS), x, y, 39, rng.uniform(0, 360), rng.uniform(.4, .6))
        x, y = p.at(a, back - 3)
        s.tube(x, y, 50, 56, 4, own("wall_peach"), 10, True)
    for kind, a, z in (("farm_tools_wateringcan", 30, 11), ("food_sack_short_burlap", 70, 11), ("bucket_plastic_small_blue_dirty", 110, 11), ("dea_gnome", 136, 33)):
        p.prop(kind, a, 24, z, rng.uniform(0, 360), .8)


# --- By the lake --------------------------------------------------------------------------

def netrack(s, b):
    """Nets hung up to dry on a frame of driftwood."""
    rng = s.rng
    x1, y1, x2, y2 = b.x1 + 10, b.y1 + 10, b.x2 - 10, b.y2 - 10
    for x in (x1, (x1 + x2) / 2, x2):
        for y in (y1, y2):
            s.tube(x, y, 0, 82 + rng.uniform(-3, 4), 2.6, DARK_WOOD, 7, True)
    for y in (y1, y2):
        s.beam("x", (y, 78), x1 - 8, x2 + 8, 2, DARK_WOOD, 7, True)
    for x in (x1, x2):
        s.beam("y", (x, 74), y1 - 8, y2 + 8, 2, DARK_WOOD, 7, True)
    for j, y in enumerate((y1, y2)):
        for face in (1, -1):
            s.sheet(own("netting_brown"), [[(x1 + (x2 - x1) * i / 12, y + 4 * sin(i * 1.1 + k) * k / 4, 78 - 18 * k - 5 * sin(i * .9 + j) * k / 4, 255, 9 * i, 18 * k) for k in range(5)] for i in range(13)][::face], .7)
    for face in (1, -1):  # another slung across the top
        s.sheet(own("netting_brown"), [[(x1 + (x2 - x1) * i / 8, y1 + (y2 - y1) * k / 6, 79 - 20 * sin(pi * k / 6) * (.7 + .3 * sin(i * 1.4)), 255, 13 * i, 16 * k) for k in range(7)] for i in range(9)][::face], .7)
    for k in range(9):
        s.prop(rng.choice(("dea_buoy_orange", "dea_buoy_green")), x1 + 10 + (x2 - x1 - 20) * k / 8, rng.choice((y1 - 5, y2 + 5)), 58 + rng.uniform(-10, 8), (180, rng.uniform(0, 360), 0), .95)
    s.prop("fishing_nets_pile", (x1 + x2) / 2, (y1 + y2) / 2, 0, rng.uniform(0, 360), .52, True)
    for dx, dy in ((-34, -30), (30, 26), (34, -28)):
        s.prop("dea_lobster_trap", (x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, 0, rng.uniform(0, 360), 1, True)


def driftwood(s, b):
    p, rng = Local(s, b), s.rng
    for k, (a, c, z, t) in enumerate(((.5, .3, 4, 3), (.46, .62, 4, -5), (.54, .46, 17, 9), (.5, .8, 3, 12))):
        p.prop("log_wood_01", p.long * a, p.wide * c, z, (rng.uniform(-3, 3), t + 90, rng.uniform(0, 360)), p.long / 212)
    p.prop("foliage_tree_ponderosa_pine_stump_large", p.long * .16, p.wide * .5, -6, 40, .92)
    p.prop("foliage_tree_ponderosa_pine_stump", p.long * .86, p.wide * .4, -2, (64, 20, 0), .9)
    for _ in range(14):
        p.prop(rng.choice(GRASSES[:3]), rng.uniform(8, p.long - 8), rng.choice((6, p.wide - 6)), -1, rng.uniform(0, 360), rng.uniform(.6, 1), False)
    p.prop("dea_buoy_orange", p.long * .3, 8, 4, (80, 30, 0), 1.1, False)
    p.prop("boat_life_preserver_dirty", p.long * .66, p.wide - 9, 15, (0, 90, 12), .9, False)


def boatribs(s, b):
    """A boat somebody started building in 1988."""
    y, rng = (b.y1 + b.y2) / 2, s.rng
    x1, x2 = b.x1 + 8, b.x2 - 6
    for x in range(int(x1) + 10, int(x2) - 8, 34):
        s.box((x, y - 12, 0, x + 9, y + 12, 15), OLD_PLANKS, True)
    s.box((x1, y - 3, 15, x2 - 14, y + 3, 21), DARK_WOOD, True)
    s.pole((x2 - 16, y, 18), (x2, y, 70), 3, DARK_WOOD, True)
    n = 8
    ribs = []
    for k in range(n):
        t = k / (n - 1)
        half = 46 * (1 - .82 * max(0, t - .45) ** 1.6 / .55 ** 1.6)
        x = x1 + 4 + (x2 - x1 - 26) * t
        curve = [(half * sin(pi / 2 * j / 6) ** .8, 19 + (48 + 10 * t) * (1 - cos(pi / 2 * j / 6)) ** .9) for j in range(7)]
        ribs.append((x, curve))
        for side in (-1, 1):
            for (a, za), (c, zc) in zip(curve, curve[1:]):
                s.pole((x, y + side * a, za), (x, y + side * c, zc), 1.7, OLD_PLANKS, True)
    for j in (1, 2, 3, 6):  # he got four planks on, all on the one side
        for (xa, ca), (xb, cb) in zip(ribs, ribs[1:]):
            s.pole((xa, y - ca[j][0] - 1.6, ca[j][1]), (xb, y - cb[j][0] - 1.6, cb[j][1]), 2.7, PLANKS, True)
    for (xa, ca), (xb, cb) in zip(ribs, ribs[1:]):
        s.pole((xa, y + ca[6][0], ca[6][1]), (xb, y + cb[6][0], cb[6][1]), 1.7, PLANKS, True)
    s.prop("workbench_wood_rolling_shell", b.x1 + 26, b.y2 - 20, 0, 90, .8, True)
    toolbox(s, b.x1 + 42, b.y2 - 20, 32.4, 40, "paint_red")
    for kind, dx in (("farm_tools_saw", 0), ("dea_can_red", -12)):
        s.prop(kind, b.x1 + 26 + dx, b.y2 - 20, 32.4, 40, .8)
    for k in range(4):
        s.prop("debris_wood_board_2x8x128", (x1 + x2) / 2 + 10, b.y1 + 9 + 8 * k, 1 + k % 2 * 2, rng.uniform(-4, 4), 1)


def baitstand(s, b):
    """Bait. Also sandwiches. Two coolers, and a lot of trust."""
    x1, y1, x2, y2 = b[1:5]
    rng = s.rng
    for x in (x1 + 3, x2 - 7):
        for y in (y1 + 4, y2 - 8):
            s.box((x, y, 0, x + 4, y + 4, 84), DARK_WOOD, True)
    for y, face in ((y1 + 8, "S"), (y2 - 12, "N")):
        for k in range(6):
            s.box((x1 + 7 + (x2 - x1 - 14) * k / 6, y, 2, x1 + 6 + (x2 - x1 - 14) * (k + 1) / 6, y + 2, 38), own("boards_yellow") if k % 2 else own("boards_teal"), True)
    s.box((x1, y1 + 2, 38, x2, y2 - 2, 40.6), PLANKS, True)
    s.prism([(y1 - 10, 82), (y2 + 10, 82), ((y1 + y2) / 2, 104)], "x", x1 - 8, x2 + 8, CANVAS, True)
    for k in range(13):
        s.prism([(y1 - 11, 81.6), ((y1 + y2) / 2, 105), ((y1 + y2) / 2, 105.6), (y1 - 11.4, 82.4)], "x", x1 - 8 + 11 * k, x1 - 2.6 + 11 * k, own("paint_sea"))
        s.prism([(y2 + 11, 81.6), ((y1 + y2) / 2, 105), ((y1 + y2) / 2, 105.6), (y2 + 11.4, 82.4)], "x", x1 - 8 + 11 * k, x1 - 2.6 + 11 * k, own("paint_sea"))
    for kind, dx, dy, t in (("water_cooler_box", 24, 30, 0), ("water_cooler_box_dirty", 52, 34, 8), ("aml_fish_trout", 80, 22, 20), ("aml_fish_trout", 90, 26, 34), ("bucket_plastic_small_blue_dirty", 104, 42, 0), ("food_bread_pane", 40, 14, 60), ("diner_table_mustard", 60, 14, 0)):
        s.prop(kind, x1 + dx, y1 + dy, 40.6 + (5 if "fish" in kind else 0), t, .9, True)
    s.picture("sign_bait", Wall((x1 + 20, y1 - 12, x2 - 20, y1 - 11), "S"), 0, x2 - x1 - 40, 58, 58 + (x2 - x1 - 40) * s.shape_of("sign_bait") / 100, .4)
    s.picture("sign_bait", Wall((x1 + 20, y2 + 11, x2 - 20, y2 + 12), "N"), 0, x2 - x1 - 40, 58, 58 + (x2 - x1 - 40) * s.shape_of("sign_bait") / 100, .4)


# --- The camp and the power yard ----------------------------------------------------------

def logwall(s, b):
    p, rng = Local(s, b), s.rng
    for row in range(4):
        for k in range(4 - row):
            c = 12 + 13.4 * k + 6.7 * row
            x = b.x1 if p.along else b.y1
            s.beam("x" if p.along else "y", ((b.y1 if p.along else b.x1) + c, 7 + 11.8 * row), x + 5 + rng.uniform(-4, 4), x + p.long - 5 + rng.uniform(-4, 4), 6.8, rng.choice((DARK_WOOD, OLD_PLANKS, DARK_WOOD)), 10, True)
    for a in (22, p.long - 26):
        for c in (2, p.wide - 6):
            p.box(a, a + 5, c, c + 4, 0, 58, DARK_WOOD)
    p.prop("farm_tools_saw", p.long * .4, p.wide * .4, 47, 30, 1, False)


def tree(s, b):
    """A real one, with a trunk you have to go round and roots breaking the ground."""
    x, y, rng = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, s.rng
    n = sum(map(ord, b.name)) % 3
    kind, scale = (("foliage_tree_birch_med_green", .74), ("foliage_tree_spruce_norway_tall", 1.1), ("foliage_tree_ponderosa_pine_tall", .84))[n]
    s.prop(kind, x, y, -46 * scale, rng.uniform(0, 360), scale, True)  # the bottom of the trunk is unpainted, so it goes underground
    for k in range(5):
        t = 2 * pi * k / 5 + rng.uniform(-.3, .3)
        s.pole((x + 5 * cos(t), y + 5 * sin(t), 7), (x + 22 * cos(t), y + 22 * sin(t), -3), 2.4, DARK_WOOD)
        s.prop(rng.choice(GRASSES), x + 18 * cos(t + .6), y + 18 * sin(t + .6), -1, rng.uniform(0, 360), rng.uniform(.5, .8))
    patch(s, DIRT_OVER, x, y, 58, .22)


def copperstill(s, b):
    """Three copper pots, a lot of plumbing and a fire that never goes out."""
    y, rng = (b.y1 + b.y2) / 2, s.rng
    s.box((b.x1 + 6, b.y1 + 14, 0, b.x2 - 6, b.y2 - 22, 16), "t7_brick_worn_dirty_red", True)
    for k, (x, r, tall) in enumerate(((b.x1 + 48, 27, 48), (b.x1 + 116, 23, 40), (b.x1 + 176, 18, 34))):
        s.tube(x, y - 2, 16, 16 + tall, r, COPPER, 20, True)
        for n in range(12):  # a rounded shoulder
            f = cos(pi / 2 * (n + .5) / 13) ** .8
            s.tube(x, y - 2, 16 + tall + 2.1 * n, 18.4 + tall + 2.1 * n, r * f, COPPER, 20, True)
        s.tube(x, y - 2, 40 + tall, 54 + tall, 3.4, COPPER, 10)
        for z in (24, 10 + tall):
            s.tube(x, y - 2, z, z + 2, r + .8, BRASS, 20)
        s.box((x - 9, b.y1 + 12, 3, x + 9, b.y1 + 15, 14), DARK)
        effect(s, "fire/fx_fire_line_xxsm_evb", x, b.y1 + 13, 8)
        effect(s, "steam/fx_steam_sm_leak_spire", x, y - 2, 52 + tall)
    pipes = [((b.x1 + 48, y - 2, 100), (b.x1 + 82, y + 6, 104)), ((b.x1 + 82, y + 6, 104), (b.x1 + 116, y - 2, 92)), ((b.x1 + 116, y - 2, 92), (b.x1 + 150, y + 4, 94)), ((b.x1 + 150, y + 4, 94), (b.x1 + 176, y - 2, 86)), ((b.x1 + 176, y - 2, 86), (b.x2 - 18, y + 14, 70))]
    for p, q in pipes:
        s.pole(p, q, 1.8, COPPER, True)
    for k in range(22):  # the coil, dropping into a barrel
        t0, t1 = 2 * pi * k / 8, 2 * pi * (k + 1) / 8
        s.pole((b.x2 - 20 + 9 * cos(t0), y + 18 + 9 * sin(t0), 70 - 1.7 * k), (b.x2 - 20 + 9 * cos(t1), y + 18 + 9 * sin(t1), 68.3 - 1.7 * k), .9, COPPER)
    s.prop("barrel_vintage_wood_curvy", b.x2 - 20, y + 18, 0, 0, 1, True)
    for k in range(5):
        s.prop(rng.choice(("barrel_vintage_wood_curvy", "barrel_keg_beer_metal_rusty", "barrel_vintage_wood_curvy")), b.x1 + 22 + 32 * k, b.y2 - 12, 0, rng.uniform(0, 360), .74, True)
    for k in range(9):
        s.prop("food_jar_jam_lrg_0" + str(1 + k % 3), b.x1 + 20 + 9 * k, b.y1 + 8, 0, 0, 1)
    lamp(s, (b.x1 + b.x2) / 2, b.y1 + 2, 30, 260, "1 0.5 0.2", 6.6)
    lamp(s, (b.x1 + b.x2) / 2, y, 118, 220)


def pads(s):
    """Where the lander sets down: old conveyor belt pegged to the grass, with a painted ring and lights in jars."""
    rng = s.rng
    for _, x1, y1, x2, y2 in L.PADS:
        x, y = (x1 + x2) / 2, (y1 + y2) / 2
        s.prism(on_ellipse(x, y, 78, 78, 24), "z", 0, 1.1, own("rubber"))
        for r0, r1, paint in ((66, 70, "paint_cream"), (40, 43, "paint_orange")):
            for k in range(24):
                a, b = 2 * pi * k / 24, 2 * pi * (k + .72) / 24
                s.prism([(x + q * cos(t), y + q * sin(t)) for q, t in ((r0, a), (r1, a), (r1, b), (r0, b))], "z", 1.1, 1.4, own(paint))
        s.sheet("t7_decal_grunge_charred_stain_02", [[(x - 46 + 92 * i, y - 46 + 92 * j, 1.6, 255, 64 * i, 64 * (1 - j)) for j in (0, 1)] for i in (0, 1)])
        for k in range(8):
            t = 2 * pi * (k + .5) / 8
            s.prop("food_jar_jam_lrg_01", x + 86 * cos(t), y + 86 * sin(t), 0, 0, 1.1)
            s.prop("light_led_bulb_on", x + 86 * cos(t), y + 86 * sin(t), 11, 0, .8)
        lamp(s, x, y, 40, 230, "1 0.6 0.3", 5.6)
        post_sign(s, "sign_lander", x, y2 + 14, "S", 58, 30)


def traps(s):
    """What a trap looks like when it's off. The electric ones are two posts of old coils wired to a car battery, and the
    others are a grease tray and a dryer vent. The switches are Treyarch's, so players know what they are looking at."""
    rng = s.rng
    for t in L.TRAPS:
        z = L.floor_at((t.x1 + t.x2) / 2, (t.y1 + t.y2) / 2)
        across = t.x2 - t.x1 >= t.y2 - t.y1
        mx, my = (t.x1 + t.x2) / 2, (t.y1 + t.y2) / 2
        for x, y, yaw in t.switches:
            up = L.floor_at(x + 28 * round(cos(yaw * pi / 180)), y + 28 * round(sin(yaw * pi / 180)))
            dx, dy = round(cos(yaw * pi / 180)), round(sin(yaw * pi / 180))
            side = {0: "E", 90: "N", 180: "W", 270: "S"}[yaw]
            w = Wall((x - 14 * abs(dy) - (dx > 0), y - 14 * abs(dx) - (dy > 0), x + 14 * abs(dy) + (dx < 0), y + 14 * abs(dx) + (dy < 0)), side)
            s.box(w.box(2, 26, up + 22, up + 76, 0, 1.6), PLYWOOD)
            s.prop("zm_der_trap_control_box", x - dx, y - dy, up + 48, yaw)
            s.prop("zm_der_trap_control_conduit", x + dx, y + dy, up + 64, yaw)
            name = "sign_zap" if t.kind == "electric" else "sign_grease"
            s.picture(name, w, 2, 26, up + 78, up + 78 + 24 * s.shape_of(name) / 100, 1.8, None)
            s.tube(x + 1.6 * dx, y + 1.6 * dy, up, up + 24, 1, GREY, 6)
            s.prop("light_led_bulb_on", x + 4 * dx, y + 4 * dy, up + 94, 0, 1)
        if t.kind == "electric":
            ends = [(t.x1 + 1, my), (t.x2 - 1, my)] if across else [(mx, t.y1 + 1), (mx, t.y2 - 1)]
            for k, (x, y) in enumerate(ends):
                s.box((x - 3, y - 3, z, x + 3, y + 3, z + 108), DARK_WOOD)
                for h in (22, 50, 78):  # old coils on brackets, pointing across the way through
                    turn = (0, 180)[k] if across else (90, 270)[k]
                    cx, cy = x + (4 if turn == 0 else -4 if turn == 180 else 0), y + (4 if turn == 90 else -4 if turn == 270 else 0)
                    s.prop("zm_der_trap_zapper_coil", cx, cy, z + h + 14, turn, 1)
                    s.box((x - 4, y - 4, z + h - 9, x + 4, y + 4, z + h - 6), STEEL)
                s.tube(x, y, z + 108, z + 112, 3, BRASS, 8)
            for off in (-2, 2):
                wire(s, (*ends[0], z + 109 + off), (*ends[1], z + 109 + off), 7, .6)
            soft(s, "t7_decal_grunge_charred_stain_02", mx, my, 52, z + .8, 200)
        else:
            for x, y in trap_points(t):  # a tray with a grate over it
                s.box((x - 16, y - 16, z, x + 16, y + 16, z + .8), DARK)
                for k in range(5):
                    s.box((x - 15, y - 14 + 6.4 * k, z + .8, x + 15, y - 12.4 + 6.4 * k, z + 1.4), RUSTY)
            soft(s, "t7_decal_grunge_charred_stain_02", mx, my, 62, z + 1.5, 220)


KINDS = {"trampoline": trampoline, "pottingbench": pottingbench, "cot": cot, "beancan": beancan, "hottub": hottub, "frontdesk": frontdesk, "stack": stack, "skip": skip, "roadblock": roadblock, "smoker": smoker, "announcer": announcer, "bleachers": bleachers, "gazebo": gazebo,
         "ornaments": ornaments, "netrack": netrack, "driftwood": driftwood, "boatribs": boatribs, "baitstand": baitstand, "logwall": logwall, "tree": tree, "copperstill": copperstill}


def extras(s):
    resort(s)
    pads(s)
    traps(s)

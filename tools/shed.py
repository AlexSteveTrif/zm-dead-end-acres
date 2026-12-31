"""Bed & Beans, the guest shed at Catnap Acres, for somebody who loves cats and never throws anything away.

Its walls are patched with whatever was left over, tires hold the roof down, and a shelf runs right round the inside, full to
the rafters. The shed has a shuffle of its own, so changing it never moves anything else in the park. tools/places.py calls it.
"""
import random
from math import atan, cos, degrees, pi, sin

import layout as L
from looks import CONCRETE, DARK, DARK_WOOD, OLD_PLANKS, PLYWOOD, RUST, SHINGLES, WHITE, Wall, own
from places import ROPE, lamp, string_lights, wire
from yards import FLOWERS, Unseen

HIGH, RISE, OVER, THICK = 112, 54, 12, 5  # how high the walls go, how much higher the ridge is, how far the roof sticks out, and how thick it is
INN = ("t7_wood_plywood_dirty", 128)
SKINS = (own("shakes"), OLD_PLANKS, own("boards_teal"), own("shakes"), RUST, own("boards_yellow"), PLYWOOD, "t7_wood_paint_peel_blue", OLD_PLANKS, own("boards_white"), own("shakes"), own("boards_pink"))

# What fits on the shelf: how wide it is, how it's turned so that its front faces the room, its size, and how far its handle is
# above its bottom
KEPT = (
    ("books_office_row_01", 12.4, 0, 1, 0), ("clock_metal_wall_01", 17, 0, .5, 8), ("zm_teddybear_sitting", 13, 0, .6, .6), ("nt_2020_books_row02", 10.6, 90, 1, 0), ("light_lamp_vintage_02", 8.6, 0, .78, 0),
    ("photo_frame_metal_8x10_v_02a", 10.4, 180, 1, 0), ("zm_der_radio_receiver", 17, 270, .8, 0), ("food_jar_jam_lrg_02", 8.4, 0, 1, 0), ("gramophone", 11.4, 0, .42, 0), ("photo_frame_metal_5x7_h_01a", 9.4, 180, 1, 0),
    ("mannequin_bust_vintage_01", 10, 0, .62, 0), ("nt_2020_books_row03", 10.6, 90, 1, 0), ("cai_lantern_round_a_gold", 9.4, 0, 1.1, 0), ("zm_zod_phone_vintage", 15.6, 0, .95, .3), ("dea_bean_tin", 4.4, 0, 1, 0),
    ("dea_bean_tin", 4.2, 60, 1, 0), ("cai_clock_deco_01", 14.8, 0, .3, 7.2), ("trophy_taxidermy_birdhead", 9, 270, 1, .2), ("box_cardboard_d_closed", 12, 90, .46, 0), ("cup_coffee_mug_01", 5.8, 30, 1, 0),
    ("books_office_row_01", 12.4, 0, .9, 0), ("basket_wicker_03", 13, 0, .6, -.6), ("photo_frame_metal_5x7_h_01a", 9.4, 180, .9, 0), ("camp_fire_pit_kettle_large", 9, 40, .95, 0), ("food_jar_jam_lrg_03", 8.4, 0, 1, 0),
    ("zm_zod_hidden_songs_radio", 7, 270, 1.2, 0), ("nt_2020_books_row02", 10.6, 270, .9, 0), ("photo_frame_metal_8x10_h_01a", 12.4, 180, 1, 0), ("dea_yarn_blue", 11, 180, .5, .3), ("cleaning_paper_toilet", 5.6, 0, 1, 0),
    ("light_lamp_vintage_02", 8.6, 0, .7, 0), ("clock_metal_wall_01", 13, 0, .38, 6.1), ("p6_wine_bottle", 4.6, 0, .9, 0), ("dea_can_red", 3.6, 0, 1, 0), ("basket_wood_round_tall_01", 11, 0, .55, 0), ("dea_dog_bowl", 11, 0, .8, 0),
    ("farm_tools_wateringcan", 13, 90, .32, 0), ("food_jar_jam_lrg_01", 8.4, 0, 1, 0), ("dea_yarn_pink", 11, 180, .5, .3), ("dea_lobster_trap", 17, 0, .46, 0),
)


def guest_shed(s):
    walls = {b.name.split(", ")[1]: b for b in L.PROPS if b.kind == "boards"}
    f = next(b for b in L.RAISED if b.name == "Guest shed floor")
    x1, y1, x2, y2, z = f.x1 - 8, f.y1 - 8, f.x2 + 8, f.y2 + 8, f.height
    turns = [s.rng.uniform(0, 360) for _ in range(4)]  # the only things here that still use the park's own shuffle
    rng = random.Random("bed and beans")
    q = Unseen(s, rng)
    front, back = Wall((x1, y1, x2, y2), "S"), Wall((x1, y1, x2, y2), "N")
    doors = [(front, walls["front left"].x2 - x1, walls["front right"].x1 - x1), (back, walls["back left"].x2 - x1, walls["back right"].x1 - x1)]
    outside(s, rng, walls, (x1, y1, x2, y2), doors, turns)
    roof(s, rng, x1, y1, x2, y2)
    s.picture("sign_beans", front, front.long / 2 - 40, front.long / 2 + 40, HIGH + 3, HIGH + 36.6, 1, None)
    # Out the front: a lamp over the door, bulbs, a doormat, and tubs of flowers
    ax = (walls["front left"].x2 + walls["front right"].x1) / 2
    s.prop("lamp_old_wall_pan_01_on", ax, y1 - 1, 109, 90, .7)
    lamp(s, ax, y1 - 24, 96, 130)
    string_lights(s, (x1 - 10, y1 - 12, HIGH - 6), (x2 + 10, y1 - 12, HIGH - 6), 8)
    s.box((ax - 20, y1 - 30, 0, ax + 20, y1 - 8, .7), "t7_cloth_carpet_backing")
    for side in (-1, 1):
        s.prop("barrel_vintage_wood_curvy", ax + side * 62, y1 - 14, 0, 30, .62)
        s.prop("foliage_grass_flowers", ax + side * 62, y1 - 14, 18, 60, .55)
    wire(s, (x1 - 2, y2 + 2, 96), (-2434, y2 + 60, 88), 8)  # as far as the fence
    inside(s, q, f, z)


def outside(s, rng, walls, rect, doors, turns):
    """Boards on a frame, then patches of everything that was going spare."""
    for name, b in walls.items():
        face = {"west": (INN, INN, INN, INN, OLD_PLANKS, INN), "east": (INN, INN, OLD_PLANKS, INN, INN, INN), "front": (INN, OLD_PLANKS, INN, INN, INN, INN), "back": (INN, INN, INN, OLD_PLANKS, INN, INN)}[name.split()[0]]
        s.box((*b[1:3], 0, *b[3:5], HIGH), face, True)
    window = 76, 124
    for side in "SENW":
        w = Wall(rect, side)
        holes = [(a0 - 6, a1 + 6) for d, a0, a1 in doors if d.side == side]
        if side == "W":
            holes = [(window[0] - 5, window[1] + 5)]
        at, runs = 4, []
        for a0, a1 in holes:
            runs.append((at, a0, 0, HIGH))
            if side == "W":
                runs += [(a0, a1, 0, 38), (a0, a1, 89, HIGH)]
            at = a1
        for a0, a1, low, high in runs + [(at, w.long - 4, 0, HIGH)]:
            patchwork(s, rng, w, a0, a1, low, high)
        for a in (-1.4, w.long - 4):
            s.box(w.box(a, a + 5.4, 0, HIGH, 0, 2), own("boards_teal"))
    for w, a0, a1 in doors:
        s.box(w.box(a0, a1, 97, HIGH, -8, 0), OLD_PLANKS, True)
        for r in ((a0 - 6, a0, 0, 103), (a1, a1 + 6, 0, 103), (a0 - 6, a1 + 6, 97, 104)):
            s.box(w.box(*r, 0, 2.2), WHITE)
        s.box(w.box(a0, a1, 0, 5, 0, 7), CONCRETE)
    # The window, its flower box and its shutters
    w, (a, b) = Wall(rect, "W"), window
    s.box(w.box(a, b, 52, 84, 0, .9), "dea_glass_dark")
    for r in ((a - 4, a, 48, 88), (b, b + 4, 48, 88), (a, b, 48, 52), (a, b, 84, 88), ((a + b) / 2 - 1, (a + b) / 2 + 1, 52, 84)):
        s.box(w.box(*r, 0, 1.8), WHITE)
    s.box(w.box(a - 5, b + 5, 39, 47, 1, 9), OLD_PLANKS)
    for k in range(4):
        x, y, _ = w.spot(a + 6 + (b - a - 12) * k / 3, 0, 5)
        s.prop("foliage_grass_flowers", x, y, 45, turns[k], .38)
    # Steps for the cats, from the window box up to a door of their own under the roof
    from catnap import cat
    cats = Unseen(s, rng)
    for k, up in enumerate((56, 70, 84)):
        c = b + 17 + 17 * k
        s.box(w.box(c - 7, c + 7, up - 1.6, up, 0, 11), OLD_PLANKS)
        s.box(w.box(c - 1, c + 1, up - 8, up - 1.6, 0, 5), DARK_WOOD)
        if k != 1:
            cat(cats, *w.spot(c, 0, 6)[:2], up, 90, ("loaf", "", "sit")[k], .72)
    s.box(w.box(b + 60, b + 76, 88, 108, 0, 1.8), WHITE)
    s.box(w.box(b + 62, b + 74, 88, 106, 0, 2.2), DARK)
    # On the other walls: garbage can lids, a net with floats, and what else had a hole in it
    south, east, north = Wall(rect, "S"), Wall(rect, "E"), Wall(rect, "N")
    for a, up, size in ((214, 74, .9), (242, 60, .8), (22, 66, .84)):
        x, y, _ = south.spot(a, 0, 1.4)
        s.prop("trashcan_street_metal_lid_01", x, y, up, (0, 0, 90), size)
    for a, kind, up in ((30, "farm_tools_rake_01", 48), (52, "farm_tools_shovel_01", 46), (74, "farm_tools_axe", 60)):
        x, y, _ = north.spot(a, 0, 2)
        s.prop(kind, x, y, up, (0, 0, -90), .86)
        s.box(north.box(a - 1, a + 1, up + 20, up + 21.4, 0, 4), DARK)  # the nail
    for face in (1, -1):
        s.sheet(own("netting_brown"), [[(*east.spot(64 + 78 * i / 8, 0, 3.2 + .8 * sin(i * 1.7 + j))[:2], 92 - 14 * j - 5 * sin(pi * i / 8) * (j + 1) / 3, 255, 9 * i, 14 * j) for j in range(4)] for i in range(9)][::face], .7)
    for k, a in enumerate((70, 96, 118, 138)):
        x, y, _ = east.spot(a, 0, 5)
        s.prop(("dea_buoy_orange", "dea_buoy_green")[k % 2], x, y, 82 - 7 * (k % 2), (180, 50 * k, 0), .9)
        s.pole((*east.spot(a, 0, 1.6)[:2], 95), (x, y, 81 - 7 * (k % 2)), .35, ROPE)
    s.box(east.box(60, 146, 93, 95.4, 0, 2.4), DARK_WOOD)


def patchwork(s, rng, w, a0, a1, low, high):
    """Fill a stretch of wall with odd pieces, each a little further out than the next, and strips over the joins."""
    at = a0
    while a1 - at > 2:
        wide = rng.uniform(24, 44)
        end = a1 if a1 - at - wide < 15 else at + wide
        cuts = [low, high] if high - low < 50 else [low, rng.uniform(low + 30, high - 34), high]
        if high - low > 90 and rng.random() < .35:
            cuts = [low, rng.uniform(26, 40), rng.uniform(62, 80), high]
        for p, q in zip(cuts, cuts[1:]):
            s.box(w.box(at, end, p, q, 0, rng.uniform(.5, 1.3)), rng.choice(SKINS))
        if end < a1:
            s.box(w.box(end - 1.3, end + 1.3, low + rng.uniform(0, 3), high - 1, 0, 1.8), rng.choice((OLD_PLANKS, DARK_WOOD, OLD_PLANKS)))
        at = end


def roof(s, rng, x1, y1, x2, y2):
    """Two slopes, a skylight somebody cut on a sunny day, patches, a tarp and three tires."""
    mid, fall = (x1 + x2) / 2, RISE / ((x2 - x1) / 2) * OVER

    def at(side, t):
        """A spot on the slope on that side: t is 0 at the edge and 1 at the ridge."""
        edge = x1 - OVER if side < 0 else x2 + OVER
        return edge + (mid - edge) * t, HIGH - fall + (RISE + fall) * t

    def slope(side, ya, yb, t0, t1, paint, up=0.0, thick=THICK, solid=False):
        (xa, za), (xb, zb) = at(side, t0), at(side, t1)
        s.prism([(xa, za + up), (xb, zb + up), (xb, zb + up + thick), (xa, za + up + thick)], "y", ya, yb, paint, solid)
    lo, hi = y1 - OVER, y2 + OVER
    slope(1, lo, hi, 0, 1, RUST, solid=True)
    ya, yb, t0, t1 = -766, -712, .44, .8  # the skylight
    for part in ((lo, ya, 0, 1), (yb, hi, 0, 1), (ya, yb, 0, t0), (ya, yb, t1, 1)):
        slope(-1, *part, RUST, solid=True)
    for part in ((ya - 2, ya + 2, t0, t1), (yb - 2, yb + 2, t0, t1), (ya - 2, yb + 2, t0 - .014, t0 + .014), (ya - 2, yb + 2, t1 - .014, t1 + .014), ((ya + yb) / 2 - 1, (ya + yb) / 2 + 1, t0, t1)):
        slope(-1, *part, WHITE, 1, THICK + 1)
    for face in (1, -1):  # it never got its glass
        s.sheet(own("plastic_film"), [[(*(lambda p: (p[0], ya + (yb - ya) * i / 4, p[1] + THICK - 1.6 * sin(pi * i / 4) * sin(pi * j / 4)))(at(-1, t0 + (t1 - t0) * j / 4)), 255, 13 * i, 14 * j) for j in range(5)] for i in range(5)][::face])
    for a, b in ((y1, y1 + 6), (y2 - 6, y2)):
        s.prism([(x1, HIGH), (x2, HIGH), (mid, HIGH + RISE)], "y", a, b, OLD_PLANKS, True)
    for a, b in ((lo - 1.4, lo), (hi, hi + 1.4)):  # boards on the edges
        for side in (-1, 1):
            slope(side, a, b, 0, 1, own("boards_teal"), -2, THICK + 3)
    s.box((mid - 6, lo, HIGH + RISE + 2.4, mid + 6, hi, HIGH + RISE + 6.6), RUST)
    for side, a, b, p, q, paint in ((-1, lo + 6, lo + 62, .05, .6, own("shakes")), (-1, -704, -650, .12, .9, SHINGLES), (-1, -660, hi - 8, .02, .5, own("rust_red")), (1, lo + 3, lo + 44, .3, .95, own("siding_mint")),
                                    (1, lo + 40, lo + 84, .05, .55, own("shakes")), (1, hi - 46, hi - 4, .1, .8, SHINGLES)):
        slope(side, a, b, p, q, paint, THICK, rng.uniform(.7, 1.3))
    slope(1, -756, -664, -.03, .86, own("tarp_blue"), THICK + .4, .5)  # the tarp, and the tires that hold it down
    tip = degrees(atan((RISE + fall) / ((x2 - x1) / 2 + OVER)))
    for t, y in ((.2, -738), (.3, -686), (.66, -716)):
        x, z = at(1, t)
        s.prop("tire_rubber_worn", x + 2.6 * sin(pi * tip / 180), y, z + THICK + 1.2 + 2.9 * cos(pi * tip / 180), (tip - 90, 0, 0), .86)
    # A cat on a pole, which turns when the wind does
    from catnap import cutout
    y = lo + 22
    s.tube(mid, y, HIGH + RISE + 6, HIGH + RISE + 34, .9, DARK, 6)
    s.beam("x", (y, HIGH + RISE + 27), mid - 19, mid + 19, .7, DARK, 6)
    s.prism([(mid + 17, HIGH + RISE + 31), (mid + 17, HIGH + RISE + 23), (mid + 26, HIGH + RISE + 27)], "y", y - .5, y + .5, DARK)
    cutout(s, mid, y, "S", 21, DARK, HIGH + RISE + 28)


def inside(s, q, f, z):
    """One room, one lamp, and nothing thrown away since 1988."""
    from catnap import cat
    rng, mid = q.rng, (f.x1 + f.x2) / 2
    beams = list(range(int(f.y1) + 34, int(f.y2), 48))
    for y in beams:
        s.box((f.x1, y, HIGH - 5, f.x2, y + 4, HIGH), DARK_WOOD)
    door = {b.name.split(", ")[1]: b for b in L.PROPS if b.kind == "boards"}
    rack = next(b for b in L.PROPS if b.name == "Shelves")
    runs = (("W", f.y1, f.y2), ("E", f.y1, f.y2), ("S", f.x1, door["front left"].x2), ("S", door["front right"].x1, f.x2), ("N", f.x1, door["back left"].x2))
    for side, lo, hi in runs:
        w = Wall((f.x1, f.y1, f.x2, f.y2), side)
        start = lo - (f.y1 if side in "WE" else f.x1)
        long = hi - lo
        for k in range(1, int(long // 26) + 1):  # the frame of the shed, between the shelves and the door
            a = start + long * k / (int(long // 26) + 1)
            if not (side == "E" and rack.y1 - 4 < f.y1 + a < rack.y2 + 4):
                s.box(w.box(a - 1, a + 1, z, HIGH, -2.4, 0), OLD_PLANKS)
        trim = 9 if side in "SN" else 0  # so two shelves don't meet inside each other in the corners
        a0, a1 = start + (trim if lo == f.x1 else 0), start + long - (trim if hi == f.x2 else 0)
        s.box(w.box(a0, a1, z + 76, z + 77.4, -9.6, 0), OLD_PLANKS)
        s.box(w.box(a0, a1, z + 77.4, z + 78.6, -9.8, -9), DARK_WOOD)  # a lip, so nothing falls on anybody's head
        for k in range(max(2, round((a1 - a0) / 44))):
            a = a0 + 5 + (a1 - a0 - 10) * k / max(1, round((a1 - a0) / 44) - 1)
            s.box(w.box(a - .8, a + .8, z + 68, z + 76, -1.6, 0), DARK_WOOD)
            s.pole((*w.spot(a, 0, -1.2)[:2], z + 69), (*w.spot(a, 0, -8.6)[:2], z + 76), .7, DARK_WOOD)
        cram(s, rng, w, a0 + 1, a1 - 1, z + 77.4)
    # Up on the beams, at the back: what doesn't fit anywhere else
    loft = f.x1, beams[-2] - 6, mid + 6, f.y2
    for k in range(6):
        yy = loft[1] + (loft[3] - loft[1]) * k / 6
        s.box((loft[0], yy + .5, HIGH, loft[2] - 5 * (k % 2), yy + (loft[3] - loft[1]) / 6 - .5, HIGH + 1.5), OLD_PLANKS)
    for kind, x, y, up, turn, size in (("luggage_hardshell_handle_down_red", 116, 24, 5.6, (90, 0, 0), .8), ("luggage_soft_large_roller_blue", 118, 58, 6.6, (90, 90, 0), .9), ("box_cardboard_d_closed", 88, 60, 0, 12, 1), ("basket_wicker_02", 84, 22, 0, 60, .8),
                                       ("box_cardboard_d_open02", 62, 50, 0, 80, .9), ("rug_cloth_rolled_med_01", 58, 20, 3.4, (90, 90, 0), .7), ("mannequin_bust_vintage_01", 100, 40, 0, 200, 1)):
        s.prop(kind, loft[0] + x, loft[1] + y, HIGH + 1.5 + up, turn, size)
    # Hanging from the beams: the lamp, the planets, and a hammock with somebody in it
    beam = min(beams, key=lambda y: abs(y + 2 - (f.y1 + f.y2) / 2))
    s.prop("sin_hanging_lamp_01", mid - 10, beam + 2 - 29.8 * .8, HIGH - 4.4, 0, .8)  # its hook is nearly 30 inches from its handle
    lamp(s, mid - 10, (f.y1 + f.y2) / 2, HIGH - 26, 220, "1 0.74 0.45")
    s.prop("dea_planets", mid + 62, beams[1] + 2, HIGH - 5, 20, .74)
    hx, ha, hb = f.x1 + 62, beams[1] + 4, beams[2]
    for face in (1, -1):
        s.sheet(own("curtain_green"), [[(hx + v * (2 + 8 * sin(pi * i / 8)), ha + (hb - ha) * i / 8, HIGH - 3 - 15 * sin(pi * i / 8) + 3.4 * v * v * sin(pi * i / 8), 255, 6 * i, 9 * v) for v in (-1, -.5, 0, .5, 1)] for i in range(9)][::face])
    cat(q, hx, (ha + hb) / 2, HIGH - 17.4, 90, "loaf", .74)
    # On the walls and the floor
    s.prop("rug_round_02_persian_dirty", mid + 4, (f.y1 + f.y2) / 2 - 4, z, 25, .84)
    s.prop("bulletin_board_cork", f.x1 + 46, f.y1 + 2.6, z + 50, 180, .8)
    for k, (dx, dz) in enumerate(((-15, 6), (-4, -4), (7, 5), (16, -5), (-14, -7))):
        s.prop("photo_frame_metal_8x10_v_02a" if k % 2 else "photo_frame_metal_5x7_h_01a", f.x1 + 46 + dx, f.y1 + 4.4, z + 50 + dz - 3, (0, 0, 4 * (k % 3 - 1)), .8)
    s.prop("clock_metal_wall_01", f.x2 - 44, f.y1 + 3.4, z + 56, 180, .6)
    s.prop("picture_frame_fancy_01", f.x2 - 4, f.y2 - 74, z + 34, 270, .7)
    for y, name in ((-743, "sign_band"), (-766, "sign_dog")):  # between two studs
        s.picture(name, Wall((f.x1 - .6, y - 9, f.x1 + .4, y + 9), "E"), 0, 18, z + 40, z + 62, .3)
    cat(q, f.x2 - 30, f.y1 + 18, z, 130, "sit", .86)
    cat(q, mid - 34, f.y1 + 62, z + 1.2, 60, "flop", .86)


def cram(s, rng, w, a0, a1, z):
    """Fill a shelf from one end to the other, and never the same thing twice in a row."""
    turn = {"W": 90, "E": 270, "S": 180, "N": 0}[w.side]  # so that the front of it faces the room
    deck, at = [], a0
    while True:
        if len(deck) < 6:
            deck = deck + rng.sample(KEPT, len(KEPT))
        fits = next((k for k in range(6) if at + deck[k][1] <= a1), None)
        if fits is None:
            break
        kind, wide, more, size, up = deck.pop(fits)
        x, y, _ = w.spot(at + wide / 2, 0, -4.9)
        s.prop(kind, x, y, z + up, turn + more + rng.uniform(-9, 9), size)
        at += wide + rng.uniform(.2, 1.4)

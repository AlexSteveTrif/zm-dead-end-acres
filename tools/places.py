"""The places people will remember: the Last Round bar and gym, the Bed & Beans guest shed, the Grease Trap burger RV
and the Mattress Mayhem ring. The names, signs, shapes and colours are all our own.

tools/looks.py hands over each box in the layout that belongs to one of these. As with the rest of the looks,
nothing here changes how the map plays: it sits inside invisible blocks, hangs overhead, or can be walked through.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin

import layout as L
import light
import mapfile as M
from looks import (CONCRETE, DARK, DARK_WOOD, GREY, LAKE, OLD_PLANKS, PLANKS, PLYWOOD, POOL, RUBBER, RUST, RUSTY, SHINGLES, WHITE, Local, Wall, hull, on_ellipse, own)

ROPE, CANVAS = ("cloth_rope_tileable", 16), "t7_cloth_canvas_dirty_01"
STEEL, BRASS = "t7_metal_bare_chrome_brushed", "t7_metal_bare_chrome_brushed_2_yellow"
GLOW = "t7_plastic_base_clean"


# --- Small parts --------------------------------------------------------------------------

def lamp(s, x, y, z, reach=200, colour="1 0.82 0.58", bright=12):
    """A real light, with the same settings as Treyarch's lamps. bright is in stops: one more is twice as bright."""
    s.things.append(M.entity(s.name("light"), {**light.LIGHT, "origin": f"{x:g} {y:g} {z:g}", "radius": reach, "_color": colour, "stops": bright}))


def string_lights(s, p, q, sag=10):
    """Bulbs on a wire from one point to another, in pieces about 10 feet long."""
    n = max(1, round(hypot(q[0] - p[0], q[1] - p[1]) / 124))
    s.tie(p, q)
    at = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t - sag * 4 * t * (1 - t))
    for k in range(n):
        a, b = at(k / n), at((k + 1) / n)
        flat = hypot(b[0] - a[0], b[1] - a[1])
        s.prop("light_string_globe_128_01_on", *a, (-degrees(atan2(b[2] - a[2], flat)), degrees(atan2(b[1] - a[1], b[0] - a[0])), 0), hypot(flat, b[2] - a[2]) / 128)


def wire(s, p, q, sag=4.0, r=.5, paint=None):
    """A rope or cable that hangs a little. Two flat strips crossed, so it shows from every side."""
    s.tie(p, q)
    n = max(2, round(hypot(q[0] - p[0], q[1] - p[1]) / 40))
    dx, dy = q[0] - p[0], q[1] - p[1]
    long = hypot(dx, dy) or 1
    side = (-dy / long * r, dx / long * r)
    line = [tuple(p[i] + (q[i] - p[i]) * k / n - (sag * 4 * (k / n) * (1 - k / n) if i == 2 else 0) for i in range(3)) for k in range(n + 1)]
    name = paint or RUBBER
    for off in ((side[0], side[1], 0), (0, 0, r)):
        strip = [[(x + off[0] * e, y + off[1] * e, z + off[2] * e, 255, e * 2, long * k / n) for e in (-1, 1)] for k, (x, y, z) in enumerate(line)]
        s.sheet(name, strip)
        s.sheet(name, strip[::-1])


def bunting(s, p, q, colours, sag=14, flags=None):
    """A string of little flags, about 17 inches apart unless you say how many."""
    wire(s, p, q, sag, .3, own("paint_cream"))
    long = hypot(q[0] - p[0], q[1] - p[1])
    n = flags or max(3, round(long / 17))
    at = lambda t: [p[i] + (q[i] - p[i]) * t - (sag * 4 * t * (1 - t) if i == 2 else 0) for i in range(3)]
    for k in range(n):
        a, b = at((k + .14) / n), at((k + .86) / n)
        drop, blow = s.rng.uniform(9, 12), s.rng.uniform(-3, 3)
        c = [(a[i] + b[i]) / 2 for i in range(3)]
        tip = (c[0] - (q[1] - p[1]) / long * blow, c[1] + (q[0] - p[0]) / long * blow, c[2] - drop)
        rows = [[(*a, 255, 0, 0), (*b, 255, 12, 0)], [(tip[0] - .1, tip[1] - .1, tip[2], 255, 6, 12), (tip[0] + .1, tip[1] + .1, tip[2], 255, 6.2, 12)]]
        paint = colours[k % len(colours)]
        s.sheet(paint, rows)
        s.sheet(paint, rows[::-1])


def post_sign(s, name, x, y, facing, wide, low=30, posts=True, tilt=0):
    """One of our signs on two sticks in the ground. facing is the way it looks: S, E, N or W."""
    tall = wide * s.shape_of(name) / 100
    across = facing in "SN"
    rect = (x - wide / 2, y - .8, x + wide / 2, y + .8) if across else (x - .8, y - wide / 2, x + .8, y + wide / 2)
    w = Wall(rect, facing)
    s.box((*rect[:2], low, *rect[2:], low + tall), PLYWOOD)
    s.picture(name, w, 0, wide, low, low + tall, .3)
    if posts:
        back = {"S": "N", "N": "S", "E": "W", "W": "E"}[facing]
        for a in (wide * .14, wide * .86 - 3):
            s.box(Wall(rect, back).box(a, a + 3, 0, low + tall - 3, 0, 2.6), DARK_WOOD)


def tire_stack(s, x, y, n, z=0, r=1.0):
    for k in range(n):
        s.prop("tire_rubber_worn", x + s.rng.uniform(-1.2, 1.2), y + s.rng.uniform(-1.2, 1.2), z + 3.6 * r + k * 6.6 * r, (90, s.rng.uniform(0, 360), 0), r, True)


# --- The Last Round, a bar and gym on the front of the start trailer ----------------------

HATCH = next(r for r in L.GLASS if r[0] == -784)  # the bar's serving window


def bar(s, b):
    """Old barrels under a thick plank, stools, a striped awning, and a hatch in the wall to serve and shoot through."""
    z, rng = L.FLOOR, s.rng
    p = Local(s, b, z)
    long = p.long
    for a in (17, 53, 91, 127):
        p.prop("barrel_vintage_wood_curvy", a, 33, 0, rng.uniform(0, 360))
    p.box(4, long - 4, 24, 28, 31.4, 36.5, DARK_WOOD)
    p.box(4, long - 4, 39, 43, 31.4, 36.5, DARK_WOOD)
    for c in (19, 30, 41):
        p.box(-3, long + 3, c, c + 10.4, 36.5, 39.6, PLANKS)
    p.box(-3.4, long + 3.4, 18, 19, 35.6, 40, own("paint_maroon"))
    p.box(0, long, 53, 64, 0, 28, OLD_PLANKS)  # shelves for the barman under the hatch
    for a in (12, 40, 104, 130):
        p.prop("barrel_keg_beer_metal_small_rusty", a, 52, 28 if a in (40, 104) else 28, rng.uniform(0, 360), .55)
    for a in (22, 58, 94, 126):
        p.prop("barstool_modern_02_red", a, 9, 0, 180 + rng.uniform(-35, 35), .92)
    top = 39.8
    for kind, a, c, turn in (("p6_bar_beer_glass", 20, 26, 0), ("p6_bar_beer_glass", 29, 24, 40), ("p6_bar_beer_glass", 88, 27, 0), ("p6_wine_bottle", 98, 33, 0), ("p6_wine_bottle", 12, 40, 0), ("glassware_whiskey_01", 64, 25, 0),
                             ("glassware_whiskey_01", 124, 27, 0), ("playing_cards_dealer_pile_04", 57, 26, 25), ("playing_cards_single_as", 71, 24, 70), ("food_jar_jam_lrg_01", 116, 42, 0), ("food_jar_jam_lrg_02", 106, 44, 0),
                             ("diner_table_napkin", 40, 40, 90), ("bottle_glass_whiskey_broken_02", 132, 30, 0), ("diner_table_paper_napkin", 80, 25, 60)):
        p.prop(kind, a, c, top, turn)
    p.prop("bartop_metal_beertap", 74, 42, top - 29, 0)
    p.prop("bartop_metal_beertap", 82, 42, top - 29, 0)
    p.box(70, 86, 36, 46, top, top + .8, STEEL)
    # The awning: striped cloth on two posts, held up by the wall
    x1, x2, wall = b.x1 - 10, b.x2 + 10, b.y2
    for k in range(17):
        s.prism([(wall, z + 104), (b.y1 - 5, z + 88), (b.y1 - 5, z + 89), (wall, z + 105.5)], "x", x1 + (x2 - x1) * k / 17, x1 + (x2 - x1) * (k + 1) / 17, own("paint_maroon") if k % 2 else own("paint_cream"), True)
    for k in range(17):  # a scalloped edge
        a = x1 + (x2 - x1) * k / 17
        s.box((a, b.y1 - 5.6, z + 81 + (k % 2) * 1.5, a + (x2 - x1) / 17, b.y1 - 4.8, z + 89), own("paint_maroon") if k % 2 else own("paint_cream"))
    for x in (b.x1 + 2, b.x2 - 2):
        s.tube(x, b.y1 + 2, z, z + 89, 1.7, own("paint_cream"), 8)
        s.tube(x, b.y1 + 2, z, z + 3, 4, DARK, 8)
    w = Wall(home(b)[1:5], "S")
    off = b.x1 - home(b).x1
    s.picture("sign_tab", w, off - 43, off - 5, z + 44, z + 82, 1.6, DARK_WOOD)  # low enough to miss the lamp
    for a in (-6, long + 6):
        s.prop("lamp_old_wall_pan_01_on", b.x1 + a, wall, z + 97, 90)
    lamp(s, b.x1 + long / 2, b.y1 + 26, z + 80, 210)
    # The sign stands on the edge of the roof, propped from behind and lit from above
    wide, tall, low = 208, 52, 175
    a0 = off + long / 2 - wide / 2
    s.box(w.box(a0, a0 + wide, low, low + tall, 1, 3.4), OLD_PLANKS, True)
    s.picture("sign_bar", w, a0, a0 + wide, low, low + tall, 3.7, None)
    for a in (a0 + 14, a0 + wide / 2, a0 + wide - 18):
        x = w.rect[0] + a
        s.box((x, wall - 1, 164, x + 4, wall + 3, low + tall + 12), DARK_WOOD)
        s.prism([(wall, low + tall - 10), (wall + 3, low + tall - 10), (wall + 46, 178), (wall + 43, 178)], "x", x, x + 3, DARK_WOOD)
        s.prop("lamp_old_wall_pan_01_on", x + 2, wall - 2, low + tall + 7, 90, .9)


def home(b):
    """The trailer something stands against."""
    return min((t for t in L.TRAILERS if t.kind == "open"), key=lambda t: max(0, t.x1 - b.x1, b.x2 - t.x2) + abs(t.y1 - b.y2))


def gym(s, b):
    """A weight bench, a mat, plates and the house rules."""
    z, x, y = L.FLOOR, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.box((b.x1 - 6, b.y1 - 4, z, b.x2 + 6, b.y2, z + .6), own("rubber"))
    s.prop("gym_equipment_bench_01", x, y, z + .6, 270, .9, True)
    s.prop("gym_equipment_straight_bar_01", x, y + 17, z + 38, 0, .9, True)
    for side in (-1, 1):
        for n, (kind, size) in enumerate((("45", .95), ("45_rubber_red", .95), ("25", 1))):
            s.prop(f"gym_equipment_plate_{kind}", x + side * (29 + 2.4 * n), y + 17, z + 39.4, (90, 0, 0), size, True)
    for k, (kind, a) in enumerate((("45", 0), ("35_rubber_red", 60), ("25", 130), ("45_rubber_red", 200))):
        s.prop(f"gym_equipment_plate_{kind}", b.x1 + 9, b.y1 + 11, z + .6 + 2.1 * k, a, 1, True)
    for a in (0, 26):  # dumbbells: two paint cans and a pipe
        for c in (0, 14):
            s.prop("bucket_plastic_small_white_dirty", b.x2 - 26 + c, b.y1 + 8 + a * .35, z + 5.2, (90, 0, 0), .6)
        s.beam("x", (b.y1 + 8 + a * .35, z + 5.2), b.x2 - 26, b.x2 - 8, .8, RUSTY, 6)
    w = Wall(home(b)[1:5], "S")
    off = b.x1 - w.rect[0]
    s.picture("sign_gym", w, off + 3, off + 45, z + 48, z + 91.7, 1.2, DARK_WOOD)
    for n, kind in enumerate(("boxing_gloves_lt", "boxing_gloves_rt")):  # hung from the corner of the sign
        s.prop(kind, b.x1 + 10 + 8 * n, b.y2 - 5, z + 40, 90 + 14 * n, 1)


def bag(s, b):
    """A heavy bag on a bracket made of old water pipe."""
    z, x, y = L.FLOOR, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    wall = b.y2
    s.beam("y", (x, z + 95), y - 8, wall, 1.9, RUSTY, 8, True)
    s.prism([(wall, z + 66), (wall, z + 70), (y + 6, z + 95), (y + 1, z + 95)], "x", x - 1.4, x + 1.4, RUSTY, True)
    s.box((x - 7, wall - 1.6, z + 60, x + 7, wall, z + 100), DARK_WOOD)
    s.prop("boxing_bag", x, y, z + 93, 20, 1, True)
    for k in range(3):  # where the tape has had to go round it
        s.prism(on_ellipse(x, y, 10.6, 10.4, 12), "z", z + 26 + 11 * k, z + 29 + 11 * k, GREY)
    s.box((b.x1 + 2, b.y1 + 2, z, b.x2 - 2, b.y2 - 2, z + .5), own("rubber"))
    s.prop("bucket_plastic_small_blue_dirty", b.x1 + 9, b.y2 - 10, z, 40, 1, True)


def deck_dressing(s):
    """What makes the deck a night out: lights overhead, posts along the rail and bits people left behind."""
    d = next(b for b in L.RAISED if b.name == "Bar deck")
    z, y = L.FLOOR, d.y1 + 4
    posts = [(-1018, y), (d.x1 + 4, y), (-640, y), (d.x2 - 4, y)]
    for x, yy in posts:
        s.tube(x, yy, z, z + 106, 2.2, DARK_WOOD, 8)
    for (xa, ya), (xb, yb) in zip(posts, posts[1:]):
        string_lights(s, (xa, ya, z + 104), (xb, yb, z + 104), 9)
    for x, yy in posts[1:]:
        string_lights(s, (x, yy, z + 104), (x + 30, d.y2 - 1, z + 112), 6)
    bunting(s, (posts[1][0], y, z + 98), (posts[3][0], y, z + 98), [own(c) for c in ("paint_maroon", "paint_cream", "paint_teal", "paint_orange")], 10)
    lamp(s, -900, 20, z + 84, 190)
    lamp(s, -540, 10, z + 84, 190)
    # Hanging off the rail and tucked under it, out of the way
    s.prop("sin_wool_blanket_folded_01_red", -590, y, z + 33, 0, .6)
    for x in (-812, -700, -610):
        s.prop("p6_wine_bottle", x, y, z + 32, 0, .8)
    for x in (-804, -676):
        s.prop("planters_box_small_ceramic", x, d.y1 - 5, 0, 0, .5)
        s.prop("foliage_grass_flowers", x, d.y1 - 5, 22, s.rng.uniform(0, 360), .5)
    # Lattice round the bottom of the deck, so you can't see through underneath
    for a in range(d.x1, d.x2, 24):
        s.box((a, d.y1 - 1.2, 0, a + 2.6, d.y1, z - 4), OLD_PLANKS)
        s.box((a + 12, d.y1 - .8, 0, a + 14, d.y1, z - 4), DARK_WOOD)
    s.box((d.x1, d.y1 - 1.6, z - 6, d.x2, d.y1, z), DARK_WOOD)
    s.box((d.x1, d.y1 - 1.6, 0, d.x2, d.y1, 5), DARK_WOOD)


# --- Bed & Beans, the guest shed ----------------------------------------------------------

def gable(s, x1, y1, x2, y2, low, rise, along, paint, roof, over=12, thick=5):
    """A pitched roof with its two end walls. along is the way the ridge runs."""
    c0, c1, e0, e1 = (x1, x2, y1, y2) if along == "y" else (y1, y2, x1, x2)
    mid = (c0 + c1) / 2
    fall = rise / (mid - c0) * over
    for side in (c0 - over, c1 + over):
        s.prism([(side, low - fall), (mid, low + rise), (mid, low + rise + thick), (side, low - fall + thick)], along, e0 - over, e1 + over, roof, True)
    for a, b in ((e0, e0 + 6), (e1 - 6, e1)):
        s.prism([(c0, low), (c1, low), (mid, low + rise)], along, a, b, paint, True)
    for a, b in ((e0 - over - 1.2, e0 - over), (e1 + over, e1 + over + 1.2)):  # white boards on the edges
        for side in (c0 - over, c1 + over):
            s.prism([(side, low - fall - 2), (mid, low + rise - 2), (mid, low + rise + thick), (side, low - fall + thick)], along, a, b, WHITE)


def guest_shed(s):
    """A shed with two doorways, so you can run straight through it. There is a bunk, a stove, a lot of beans and one lamp."""
    walls = {b.name.split(", ")[1]: b for b in L.PROPS if b.kind == "boards"}
    f = next(b for b in L.RAISED if b.name == "Guest shed floor")
    x1, y1, x2, y2 = f.x1 - 8, f.y1 - 8, f.x2 + 8, f.y2 + 8
    high, out, inn = 112, "t7_wood_worn_painted_blue", ("t7_wood_plywood_dirty", 128)
    for name, b in walls.items():
        face = {"west": (out, out, inn, out, out, out), "east": (out, out, out, out, inn, out), "front": (out, out, out, inn, out, out), "back": (out, inn, out, out, out, out)}[name.split()[0]]
        s.box((*b[1:3], 0, *b[3:5], high), face, True)
    front, back = Wall((x1, y1, x2, y2), "S"), Wall((x1, y1, x2, y2), "N")
    doors = [(front, walls["front left"].x2 - x1, walls["front right"].x1 - x1), (back, walls["back left"].x2 - x1, walls["back right"].x1 - x1)]
    for w, a0, a1 in doors:
        s.box(w.box(a0, a1, 97, high, -8, 0), out, True)
        for q in ((a0 - 5, a0, 0, 102), (a1, a1 + 5, 0, 102), (a0 - 5, a1 + 5, 97, 103)):
            s.box(w.box(*q, 0, 1.6), WHITE)
        s.box(w.box(a0, a1, 0, 5, 0, 7), CONCRETE)
    for side in "SENW":
        w = Wall((x1, y1, x2, y2), side)
        for a in (-1.2, w.long - 4):
            s.box(w.box(a, a + 5.2, 0, high, 0, 1.4), WHITE)
        for a in range(20, int(w.long) - 12, 22):  # strips over the joins between the boards
            if not any(w.side == d.side and a0 - 8 < a < a1 + 6 for d, a0, a1 in doors):
                s.box(w.box(a, a + 2.4, 2, high - 1, 0, .9), out)
    for w, a, b in ((Wall((x1, y1, x2, y2), "W"), 76, 124),):
        s.box(w.box(a, b, 52, 84, 0, .9), "dea_glass_dark")
        for q in ((a - 4, a, 48, 88), (b, b + 4, 48, 88), (a, b, 48, 52), (a, b, 84, 88), ((a + b) / 2 - 1, (a + b) / 2 + 1, 52, 84)):
            s.box(w.box(*q, 0, 1.8), WHITE)
        s.box(w.box(a - 5, b + 5, 39, 47, 1, 9), OLD_PLANKS)
        for k in range(4):
            x, y, _ = w.spot(a + 6 + (b - a - 12) * k / 3, 0, 5)
            s.prop("foliage_grass_flowers", x, y, 45, s.rng.uniform(0, 360), .38)
    gable(s, x1, y1, x2, y2, high, 54, "y", out, RUST)
    s.picture("sign_beans", front, front.long / 2 - 40, front.long / 2 + 40, high + 3, high + 36.6, 1, None)
    # Inside
    z = f.height
    for y in range(int(f.y1) + 34, int(f.y2), 48):
        s.box((f.x1, y, high - 5, f.x2, y + 4, high), DARK_WOOD)
    s.prop("sin_wool_blanket_flat_01_red", (f.x1 + f.x2) / 2 + 20, (f.y1 + f.y2) / 2, z - 1.4, 12, 1.1)
    beam = min(range(int(f.y1) + 34, int(f.y2), 48), key=lambda y: abs(y + 2 - (f.y1 + f.y2) / 2))
    s.prop("sin_hanging_lamp_01", (f.x1 + f.x2) / 2 - 10, beam + 2 - 29.8 * .8, high - 4.4, 0, .8)  # its hook is nearly 30 inches from its handle
    lamp(s, (f.x1 + f.x2) / 2 - 10, (f.y1 + f.y2) / 2, high - 26, 220, "1 0.74 0.45")
    for k, (x, y, name) in enumerate(((f.x1 + .4, -746, "sign_band"), (f.x1 + .4, -772, "sign_dog"))):
        s.picture(name, Wall((x - 1, y - 9, x, y + 9), "E"), 0, 18, z + 44, z + 66, .3)
    string_lights(s, (x1 - 10, y1 - 12, high - 6), (x2 + 10, y1 - 12, high - 6), 8)
    # Out the front: a doormat, wellies' worth of mud, a tub to wash in and a board on the path
    ax = (walls["front left"].x2 + walls["front right"].x1) / 2
    s.box((ax - 20, y1 - 30, 0, ax + 20, y1 - 8, .7), "t7_cloth_carpet_backing")
    for side in (-1, 1):
        s.prop("barrel_vintage_wood_curvy", ax + side * 62, y1 - 14, 0, 30, .62)
        s.prop("foliage_grass_flowers", ax + side * 62, y1 - 14, 18, 60, .55)
    wire(s, (x1 - 2, y2 + 2, 96), (-2434, y2 + 60, 88), 8)  # as far as the fence


def bunk(s, b):
    """Two narrow beds, one over the other, on our own mattresses."""
    z = 16
    p = Local(s, b, z)
    n, w = p.long, p.wide
    for a in (0, n - 4):
        for c in (0, w - 4):
            p.box(a, a + 4, c, c + 4, 0, 76, own("paint_green"))
    for base, look in ((12, "mattress_stripe"), (50, "mattress_plain")):
        p.box(1, n - 1, 1, w - 1, base, base + 3, OLD_PLANKS)
        p.prop("dea_" + look, n / 2, w / 2, base + 2.6, 0, .92)
        p.prop("bed_pillow_barrack", 12, w / 2, base + 12.5, 90, .8)
        p.prop("sin_wool_blanket_folded_01_blue" if base < 20 else "sin_wool_blanket_folded_01_tan", n - 20, w / 2, base + 9.4, 90, .8)
        for c in (0, w - 1.4):
            p.box(0, n, c, c + 1.4, base + 1, base + 5, own("paint_green"))
    for k in range(5):  # the ladder
        p.box(n - 18, n - 4, -1.4, 0, 8 + 13 * k, 9.6 + 13 * k, own("paint_green"))
    for a in (n - 18, n - 5):
        p.box(a, a + 1.4, -1.4, 0, 0, 76, own("paint_green"))


def shelves(s, b):
    z, x1, y1, x2, y2 = 16, *b[1:5]
    for y in (y1, y2 - 3):
        s.box((x1, y, z, x2, y + 3, z + 74), OLD_PLANKS, True)
    things = (["food_jar_jam_lrg_01", "food_jar_jam_lrg_02", "food_jar_jam_lrg_03", "food_jar_jam_lrg_01", "food_jar_jam_lrg_02", "food_jar_jam_lrg_03", "food_jar_jam_sml_01", "food_jar_jam_lrg_02"],
              ["nt_2020_books_row03", "nt_2020_books_row02", "food_jar_pepper_01_closed", "food_jar_pepper_02_closed", "light_lamp_vintage_02", "nt_2020_books_row03"],
              ["basket_wicker_03", "food_sack_short_burlap", "basket_wood_round_01", "food_jar_jam_lrg_03"], ["box_cardboard_food_01", "farm_tools_wateringcan", "bucket_plastic_small_white_dirty"])
    for k, row in enumerate(things):
        low = z + (52, 34, 14, 1)[k]
        s.box((x1, y1 + 3, low - 2, x2, y2 - 3, low), OLD_PLANKS, True)
        step = (y2 - y1 - 14) / len(row)
        for n, kind in enumerate(row):
            s.prop(kind, (x1 + x2) / 2, y1 + 8 + step * (n + .5), low, 90 if "book" in kind or "box" in kind else s.rng.uniform(0, 360), .95 if "sack" not in kind else .8)


def stove(s, b):
    """An oil drum turned into a stove, with a pot of you know what."""
    z, x, y = 16, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.box((b.x1 + 1, b.y1 + 1, z, b.x2 - 1, b.y2 - 1, z + 1.5), CONCRETE, True)
    s.beam("y", (x, z + 20), b.y1 + 6, b.y2 - 8, 12.5, RUSTY, 14, True)
    for a in (b.y1 + 12, b.y2 - 16):
        s.box((x - 11, a, z + 1, x - 8, a + 3, z + 13), DARK)
        s.box((x + 8, a, z + 1, x + 11, a + 3, z + 13), DARK)
    s.box((x - 11, b.y1 + 8, z + 31, x + 11, b.y2 - 14, z + 33), DARK, True)
    s.beam("y", (x, z + 18), b.y2 - 8.6, b.y2 - 7, 7, DARK, 10)
    s.box((x - 1.5, b.y2 - 7.2, z + 17, x + 1.5, b.y2 - 6, z + 19), own("paint_orange"))
    s.tube(x, b.y1 + 11, z + 30, 190, 3.2, DARK, 8)
    s.tube(x, b.y1 + 11, 190, 193, 5.6, DARK, 8)
    s.prop("camp_fire_pit_hanging_pot", x, y + 2, z + 33, 30, .75)
    s.prop("camp_fire_pit_kettle_large", x + 4, b.y1 + 21, z + 33, 120, .8)


HUTS = {"Shed number two": ("boards_yellow", "2", "S"), "Shed number three": ("boards_red", "3", "E")}


def hut(s, b):
    """A one-bed shed with its curtains drawn."""
    paint, number, side = HUTS[b.name]
    paint, high = own(paint), 74
    x1, y1, x2, y2 = b.x1 + 6, b.y1 + 6, b.x2 - 6, b.y2 - 6
    s.box((x1, y1, 0, x2, y2, high), paint, True)
    gable(s, x1, y1, x2, y2, high, 27, "y" if side in "SN" else "x", paint, SHINGLES, 7, 3.5)
    w = Wall((x1, y1, x2, y2), side)
    mid = w.long / 2
    s.box(w.box(mid - 32, mid - 2, 0, 68, 0, 1.2), OLD_PLANKS)
    for q in ((mid - 35, mid - 32, 0, 71), (mid - 2, mid + 1, 0, 71), (mid - 35, mid + 1, 68, 71)):
        s.box(w.box(*q, 0, 2), WHITE)
    s.box(w.box(mid - 7, mid - 5, 32, 35, 1.2, 3), BRASS)
    s.words(w, number, mid - 17, 46, 14, 1.5)
    s.box(w.box(mid + 9, mid + 33, 38, 60, 0, .8), own("curtain_blue"))
    for q in ((mid + 6, mid + 9, 35, 63), (mid + 33, mid + 36, 35, 63), (mid + 9, mid + 33, 35, 38), (mid + 9, mid + 33, 60, 63), (mid + 20, mid + 22, 38, 60)):
        s.box(w.box(*q, 0, 1.8), WHITE)
    for other in "SENW":
        v = Wall((x1, y1, x2, y2), other)
        for a in (-.8, v.long - 3):
            s.box(v.box(a, a + 3.8, 0, high, 0, 1), WHITE)
    x, y, _ = w.spot(mid + 21, 0, 4)
    s.prop("barrel_vintage_wood_curvy", *w.spot(mid + 24, 0, -1)[:2], 0, 0, .45)
    s.prop("light_led_bulb_on", *w.spot(mid - 17, 0, 4)[:2], 76, 0, 1)


def beans(s, b):
    """Dinner."""
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop("camp_fire_pit_bricks", x, y, 0, 20, .8, True)
    s.prop("camp_fire_pit_burnt_logs", x, y, 2, 0, 1)
    for k in range(3):
        t = 2 * pi * k / 3 + .4
        s.pole((x + 22 * cos(t), y + 22 * sin(t), 0), (x - 2 * cos(t), y - 2 * sin(t), 63), 1.1, DARK_WOOD)  # three poles leaning together
    s.tube(x, y, 26, 58, .3, DARK, 4)
    s.prop("camp_fire_pit_hanging_pot", x, y, 13, 0, .8)


# --- The Grease Trap, a burger RV ---------------------------------------------------------

def burger(s, b):
    """Our own flat-nosed RV with a kitchen behind its hatch. tools/models.py shapes it."""
    x, y = (b.x1 + b.x2) / 2 + 4, b.y2 - 58
    s.prop("dea_rv_burger", x, y, 0, 0, 1, True)
    side = y - 47  # the side facing the customers
    hatch = (x - 72, x + 36)
    # The big sign on the roof
    wide, low = 116, 130  # high enough to see over the open hatch
    w = Wall((x - 78, side + 14, x - 78 + wide, side + 18), "S")
    s.box((*w.rect[:2], low, *w.rect[2:], low + 58), PLYWOOD, True)
    s.picture("sign_burger", w, 0, wide, low, low + 58, .4, None)
    for a in (10, wide - 14):
        s.box((w.rect[0] + a, side + 18, 108, w.rect[0] + a + 4, side + 21, low + 50), DARK_WOOD)
        s.prism([(side + 20, low + 46), (side + 23, low + 46), (side + 52, 110), (side + 49, 110)], "x", w.rect[0] + a, w.rect[0] + a + 3, DARK_WOOD)
    for a in (22, wide / 2, wide - 22):
        s.prop("lamp_old_wall_pan_01_on", w.rect[0] + a, side + 14, low + 64, 90, .8)
        s.box((w.rect[0] + a - 1.5, side + 14.6, low + 40, w.rect[0] + a + 1.5, side + 18.6, low + 69), DARK_WOOD)
    # On the counter and in the kitchen
    top = 53.8
    for kind, a, c in (("diner_table_ketchup", 10, 6), ("diner_table_mustard", 15, 5), ("diner_table_napkin", 24, 6), ("diner_table_ketchup", 78, 5), ("diner_table_mustard", 83, 6), ("p6_bar_beer_glass", 60, 6), ("p6_bar_beer_glass", 92, 5), ("food_bread_pane", 48, 6)):
        s.prop(kind, hatch[0] + a, side - c, top, s.rng.uniform(0, 360))
    for k in range(6):
        s.prop(f"food_jar_jam_lrg_0{k % 3 + 1}", hatch[0] + 57 + 8.4 * k, side + 38, 69.4, 0, .9)
    for k in range(4):
        s.prop(("box_cardboard_food_01", "box_cardboard_food_02", "box_cardboard_food_03", "food_jar_jam_lrg_01")[k], hatch[0] + 58 + 13 * k, side + 38, 80.4, 90, .42)
    s.prop("camp_fire_pit_hanging_pot", hatch[0] + 24, side + 34, 55, 10, .6)
    s.prop("food_sack_potato_01", hatch[0] + 60, side + 26, 40.4, 80, .8)
    lamp(s, (hatch[0] + hatch[1]) / 2, side + 22, 86, 170, "1 0.9 0.72")
    # The menu, stools, and bulbs strung out to two poles
    m = Wall((hatch[1] + 6, b.y1 + 14, hatch[1] + 46, b.y1 + 16), "S")
    s.box((*m.rect[:2], 6, *m.rect[2:], 53), PLYWOOD, True)
    s.picture("sign_menu", m, 0, 40, 7, 52.6, .3)
    for a in (2, 35):
        s.box((m.rect[0] + a, b.y1 + 16, 0, m.rect[0] + a + 3, b.y1 + 18, 52), DARK_WOOD)
    for a in (14, 46, 80):
        s.prop("barstool_modern_02_red", hatch[0] + a, side - 25, 0, 180 + s.rng.uniform(-30, 30), 1, True)
    for px in (b.x1 + 5, b.x2 - 5):
        s.tube(px, b.y1 + 5, 0, 116, 2.4, own("paint_teal"), 8, True)
        string_lights(s, (px, b.y1 + 5, 114), (x + (-150 if px < x else 140), side + 8, 108), 6)
    string_lights(s, (b.x1 + 5, b.y1 + 5, 114), (b.x2 - 5, b.y1 + 5, 114), 12)
    for k in range(3):  # drums of old fat round the back
        s.prop("barrel_metal_55gal_blue", b.x1 + 16 + 23 * k, b.y2 - 12, 0, 40 * k, .8, True)
    for k, kind in enumerate(("trash_bag_large_01_green", "trash_bag_large_03_green", "trash_bag_large_02_green")):
        s.prop(kind, b.x2 - 20 - 20 * k, b.y1 + 34 + 5 * k, 0, 70 * k, .9)


# --- Mattress Mayhem, the ring ------------------------------------------------------------

def ring(s):
    """A wrestling ring made of whatever the park threw out: mattresses on pallets, fence posts and washing line."""
    b, z, rng = next(r for r in L.RAISED if r.kind == "ring"), L.FLOOR, s.rng
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    kinds = ("dea_mattress_stripe", "dea_mattress_plain", "dea_mattress_flower")
    for row, wide in enumerate((39, 54, 39, 54, 39)):  # laid like bricks, with a few on top where the holes are
        v = b.y1 + 14 + (0, 42, 97, 139, 194)[row] + wide / 2
        for col in range(3):
            kind = kinds[2] if wide == 54 else kinds[rng.randrange(2)]
            s.prop(kind, x + (col - 1) * 82 + rng.uniform(-2, 2), v + rng.uniform(-1, 1), z - 4.4 + rng.uniform(0, .7), rng.choice((0, 180)) + rng.uniform(-2.5, 2.5), 1)
    # Bed sheets tacked round the outside, over pallets
    paints = (CANVAS, own("curtain_blue"), own("wall_peach"), own("curtain_green"), CANVAS, own("paint_cream"))
    for side in "SENW":
        w = Wall(b[1:5], side)
        cuts = [0, 58, 82, 172, 200, w.long] if side in "EW" else [0, 47, 118, 163, 214, w.long]
        for k, (a0, a1) in enumerate(zip(cuts, cuts[1:])):
            n = max(3, round((a1 - a0) / 7))
            low, rows = rng.uniform(1, 9), []
            for j in range(n + 1):
                a = a0 + (a1 - a0) * j / n
                a = w.long - a if side in "NW" else a
                fold = 1.6 + 1.3 * sin(j * 1.9 + k)
                rows.append([(*w.spot(a, low + 1.5 * sin(j * 1.1), fold + 1.2), 255, a, z), (*w.spot(a, z - 1, 1.2), 255, a, 0)])
            s.sheet(rng.choice(paints), rows)
        s.box(w.box(0, w.long, z - 3, z, 0, 1.4), DARK_WOOD)
    # Four corners from old fence posts, each with tires for padding, and washing line for ropes
    corners = [(b.x1 + 5, b.y1 + 5), (b.x2 - 5, b.y1 + 5), (b.x2 - 5, b.y2 - 5), (b.x1 + 5, b.y2 - 5)]
    for k, (px, py) in enumerate(corners):
        s.box((px - 3.4, py - 3.4, 0, px + 3.4, py + 3.4, z + 52), own("paint_orange") if k % 2 else own("paint_green"), True)
        for j in range(3):
            s.box((px - 3.8, py - 3.8, z + 6 + 15 * j, px + 3.8, py + 3.8, z + 10 + 15 * j), own("paint_cream"))
        for up in (17, 34):
            s.prop("tire_rubber_worn", px, py, z + up, (90, rng.uniform(0, 360), 0), .62, True)
            s.box((px - 5, py - 5, z + up - 4.4, px + 5, py + 5, z + up - 1.8), ROPE)  # tied on with rope
    for x1, y1, x2, y2 in L.ROPES:
        across = x2 - x1 > y2 - y1
        p, q = ((x1, (y1 + y2) / 2), (x2, (y1 + y2) / 2)) if across else (((x1 + x2) / 2, y1), ((x1 + x2) / 2, y2))
        if not across:  # the post at each side of the steps
            end = q if abs(q[1] - y) < abs(p[1] - y) else p
            s.tube(end[0], end[1], z - 4, z + 42, 2.4, own("paint_cream"), 8, True)
        for up in (14, 26, 38):
            for off in (0, .9):
                s.beam("x" if across else "y", ((y1 + y2) / 2 if across else (x1 + x2) / 2, z + up + off), x1 if across else y1, x2 if across else y2, .8, ROPE, 6)
            for t in (.3, .72):  # rags and gloves hung on the line
                if rng.random() < .45:
                    s.prop(rng.choice(("clothes_hanging_02_clothesline_tank", "clothes_hanging_02_clothesline_tshirt", "clothes_hanging_02_clothesline_sweater")), p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z + up, 0 if across else 90, .55)
    east, south = Wall(b[1:5], "E"), Wall(b[1:5], "S")
    for w, a in ((east, 1), (south, 89)):
        wide = 78
        s.box(w.box(a, a + wide, .6, wide * .58 + 1.4, 3.6, 4.6), PLYWOOD)
        s.picture("sign_ring", w, a + 1, a + wide - 1, 1.2, wide * .58, 4.9, None)
    colours = [own(c) for c in ("paint_orange", "paint_cream", "paint_green")]
    for (xa, ya), (xb, yb) in zip(corners, corners[1:] + corners[:1]):
        bunting(s, (xa, ya, z + 51), (xb, yb, z + 51), colours, 6)
    # A bell made from a gas bottle, and two big speakers
    bx, by = b.x2 + 24, b.y2 - 26
    s.box((bx - 2, by - 2, 0, bx + 2, by + 2, 64), DARK_WOOD, True)
    s.box((bx - 2, by - 16, 60, bx + 2, by + 2, 64), DARK_WOOD, True)
    s.tube(bx, by - 13, 38, 56, 6, own("paint_cream"), 12, True)
    s.tube(bx, by - 13, 56, 60, .4, DARK, 4)


# --- Everywhere else ----------------------------------------------------------------------

def tractor(s, b):
    s.prop("vehicle_tractor_2", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 0, 90, 1, True)


def upturned(s, b):
    """A rowing boat, left upside down on two trestles for a coat of paint it never got."""
    p = Local(s, b)
    for a in (p.long * .24, p.long * .74):
        for c in (12, p.wide - 16):
            p.box(a, a + 4, c, c + 4, 0, 22, DARK_WOOD)
        p.box(a, a + 4, 6, p.wide - 6, 20, 24, DARK_WOOD)
    s.prop("boat_small_01", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 48, (0, 90, 180), 1.05, True)
    for a in (p.long * .4, p.long * .52):
        p.prop("bucket_plastic_small_white_dirty", a, 10, 0, 30, 1, True)


PLACES = {"bar": bar, "gym": gym, "bag": bag, "bunk": bunk, "shelves": shelves, "stove": stove, "hut": hut, "beans": beans, "burger": burger, "tractor": tractor, "upturned": upturned}


def extras(s):
    """The parts of each place that don't belong to one box."""
    deck_dressing(s)
    guest_shed(s)
    ring(s)

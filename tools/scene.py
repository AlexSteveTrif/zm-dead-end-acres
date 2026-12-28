"""What the park looks like in the 3D version.

tools/layout.py runs this. Positions and sizes that matter for playing come from layout.py;
this file adds the looks: trailers, cars, trees, fences, signs and junk.

Shapes are short lists the web page turns into triangles:
  b  box         x1 y1 z1 x2 y2 z2 colour pattern
  c  tube/cone   x y z1 z2 r1 r2 colour pattern sides
  s  ball        x y z rx ry rz colour pattern
  d  wheel       axis x y z radius width colour pattern
  e  slab        axis from to outline colour pattern   (an outline pushed along an axis)
  w  wire/rod    x1 y1 z1 x2 y2 z2 sag thickness colour
  h  hull        outline levels colour pattern   (an outline that narrows from level to level)
"""
import json
import random
import sys
from math import cos, pi, radians, sin

import layout as L

FLAT, SIDING, RIBBED, PLANKS, PLANKS_Y, GROUND, GRAVEL, ROOFING, GLASS, LEAVES, METAL, RUSTY, GLOW, WATER, STONE, PLYWOOD, BURNT, CHECK, BLINK, CLOTH, TWEED = range(21)
WHITE, DARK, CHROME, PLY = "#eceae2", "#1b1c1e", "#c9ced2", "#b8935f"
WOOD, OLDWOOD, PINE = "#8a6642", "#7d7163", "#b08a5a"


class Shapes(list):
    def box(self, x1, y1, z1, x2, y2, z2, colour, pattern=FLAT):
        if x2 > x1 and y2 > y1 and z2 > z1:
            self.append(["b", x1, y1, z1, x2, y2, z2, colour, pattern])
        return self

    def tube(self, x, y, z1, z2, r1, r2, colour, pattern=FLAT, sides=12):
        self.append(["c", x, y, z1, z2, r1, r2, colour, pattern, sides])
        return self

    def ball(self, x, y, z, rx, ry, rz, colour, pattern=FLAT):
        self.append(["s", x, y, z, rx, ry, rz, colour, pattern])
        return self

    def wheel(self, axis, x, y, z, r, w, colour, pattern=FLAT):
        self.append(["d", axis, x, y, z, r, w, colour, pattern])
        return self

    def slab(self, axis, a, b, outline, colour, pattern=FLAT):
        self.append(["e", axis, a, b, [list(p) for p in outline], colour, pattern])
        return self

    def hull(self, outline, levels, colour, pattern=FLAT):
        self.append(["h", [list(p) for p in outline], [list(v) for v in levels], colour, pattern])
        return self

    def rod(self, a, b, thick, colour, sag=0):
        self.append(["w", *a, *b, sag, thick, colour])
        return self

    def tyre(self, x, y, z, r=13, w=10, axis=1):
        self.wheel(axis, x, y, z, r, w, DARK)
        return self.wheel(axis, x, y, z, r * 0.56, w + 1, "#8d9398", METAL)


MODELS, FOOT = {}, {}


def model(name, foot=None):
    """Register a prop. foot is (width, depth, height) if you can bump into it."""
    MODELS[name] = Shapes()
    if foot:
        FOOT[name] = foot
    return MODELS[name]


# --- Junk and garden things ---------------------------------------------------------------

def make_props():
    model("tire").tube(0, 0, 0, 9, 14, 14, DARK, FLAT, 14).tube(0, 0, 8.6, 9.2, 8, 8, "#3a3c3f")
    model("tire_up", (10, 28, 28)).tyre(0, 0, 14, 14, 9, 0)
    for name, c in (("chair", "#f1f3f4"), ("chair_green", "#4f8f5a"), ("chair_blue", "#4d7fb5")):
        m = model(name, (24, 24, 30))
        m.box(-10, -10, 16, 10, 10, 18, c).box(-12, -10, 18, -9, 10, 41, c)
        for y in (-12, 10):
            m.box(-10, y, 26, 9, y + 2, 28, c)
            for x in (-9, 7):
                m.box(x, y, 0, x + 2, y + 2, 26, c)
    m = model("table")
    m.box(-46, -20, 33, 46, 20, 36, PINE, PLANKS)
    for s in (-1, 1):
        m.box(-46, min(s * 28, s * 40), 19, 46, max(s * 28, s * 40), 22, PINE, PLANKS)
        for x in (-32, 32):
            m.rod((x, s * 10, 33), (x, s * 34, 0), 3.4, WOOD)
    for x in (-32, 32):
        m.box(x - 2, -38, 16, x + 2, 38, 19, WOOD)
    m = model("cart", (42, 24, 42))
    bar, low, top = "#aab2b9", 22, 40
    for y in (-1, 1):
        for k in range(8):
            f = k / 7
            m.rod((-15 + 29 * f, y * 8, low), (-19 + 40 * f, y * 11, top), 0.9, bar)
        for z, a, b, w in ((low, -15, 14, 8), (31, -17, 17.5, 9.5), (top, -19, 21, 11)):
            m.rod((a, y * w, z), (b, y * w, z), 1.2, bar)
        m.rod((-19, y * 11, top), (-17, y * 9, 6), 1.8, bar).rod((-17, y * 9, 8), (16, y * 8, 8), 1.8, bar)
        for x in (-16, 15):
            m.wheel(1, x, y * 9, 3.2, 3.2, 2, DARK)
    for k in range(4):
        y = -8 + 16 * k / 3
        m.rod((14, y, low), (21, y * 1.37, top), 0.9, bar).rod((-15, y, low), (-19, y * 1.37, top), 0.9, bar)
        m.rod((-15, y, low), (14, y, low), 0.9, bar)
    m.box(-22, -12, 40, -19.5, 12, 42.5, "#c92a2a")
    m = model("barbecue", (46, 26, 46))
    m.slab(1, -12, 12, [(-17, 34)] + [(17 * cos(a), 34 + 14 * sin(a)) for a in [pi - pi * k / 8 for k in range(9)]], "#25282b", METAL)
    m.box(-17, -12, 27, 17, 12, 34, "#2f3337", METAL).box(17, -10, 31, 32, 10, 33, OLDWOOD, PLANKS)
    for x in (-14, 14):
        for y in (-10, 10):
            m.box(x - 1, y - 1, 0, x + 1, y + 1, 28, "#4a4f54")
    m.tube(0, 0, 4, 20, 7, 7, WHITE).tube(0, 0, 20, 23, 4, 3, "#adb5bd").box(-10, -14, 36, 10, -12.5, 38, CHROME)
    model("propane", (16, 16, 24)).tube(0, 0, 2, 19, 7.5, 7.5, "#e8e6de").tube(0, 0, 0, 2, 6, 6, "#9aa0a3").tube(0, 0, 19, 24, 5, 4.5, "#adb5bd")
    for name, c in (("barrel", "#2f5f8f"), ("barrel_rust", "#7a4a30"), ("barrel_green", "#3f7d3a")):
        m = model(name, (26, 26, 38)).tube(0, 0, 0, 38, 12.5, 12.5, c, RUSTY if "rust" in name else METAL, 14)
        for z in (12, 25, 36.5):
            m.tube(0, 0, z, z + 1.6, 13.2, 13.2, c, METAL, 14)
    model("cooler", (30, 20, 19)).box(-14, -9, 0, 14, 9, 14, "#c0392b").box(-14.6, -9.6, 14, 14.6, 9.6, 18, "#f1f3f4").box(-3, -10, 8, 3, -9, 13, "#f1f3f4")
    for name, c, d in (("bin", "#2f6b3a", "#25542e"), ("bin_grey", "#4a5057", "#363b40")):
        m = model(name, (28, 26, 45))
        m.slab(1, -11, 11, [(-11, 3), (10, 3), (13, 40), (-13, 40)], c).box(-14, -12, 40, 15, 12, 43.5, d).box(-16, -10, 38, -13, 10, 41, d)
        m.tyre(-10, -10, 5, 5, 3).tyre(-10, 10, 5, 5, 3)
    model("bag").ball(0, 0, 8, 13, 11, 10, "#1a1b1d").ball(1, 0, 18, 3, 3, 3, "#1a1b1d")
    model("bag_green").ball(0, 0, 8, 12, 12, 10, "#2e5a36").ball(0, 1, 18, 3, 3, 3, "#2e5a36")
    model("cone").box(-9, -9, 0, 9, 9, 1.6, "#d9480f").tube(0, 0, 1.6, 27, 6.5, 1.4, "#f76707").tube(0, 0, 12, 17, 4.7, 3.7, "#f8f9fa")
    model("fridge", (34, 32, 72)).box(-16, -15, 0, 15, 15, 72, "#e4e2d8", METAL).box(15, -15, 0.5, 17, 15, 47, "#edebe2", METAL).box(
        15, -15, 48, 17, 15, 72, "#edebe2", METAL).box(17, 10, 30, 19, 12, 45, CHROME).box(17, 10, 50, 19, 12, 60, CHROME)
    model("washer", (30, 30, 44)).box(-14, -14, 0, 14, 14, 38, "#e6e8ea", METAL).box(-14, -14, 38, -9, 14, 45, "#d3d7da", METAL).wheel(0, 14, 0, 19, 9, 2, "#8f979e").wheel(0, 14.6, 0, 19, 6.5, 2, GLASS_C)
    for name, c, d in (("couch", "#8a6b3f", "#9c7b4c"), ("couch_green", "#5f7350", "#6f8560")):
        m = model(name, (88, 36, 38))
        m.box(-38, -16, 5, 38, 14, 17, c).box(-42, 10, 5, 42, 19, 38, c).box(-44, -16, 5, -37, 18, 27, c).box(37, -16, 5, 44, 18, 27, c)
        for k in range(3):
            m.box(-36 + 24.3 * k, -16, 17, -12.6 + 24.3 * k, 10, 22, d).box(-36 + 24.3 * k, 7, 21, -12.6 + 24.3 * k, 11, 35, d)
    model("tv", (28, 24, 24)).box(-9, -13, 0, 10, 13, 22, "#3b3128").box(10, -11, 3, 11, 7, 20, GLASS_C, GLASS).box(10, 8, 5, 11.4, 11, 18, "#1b1c1e")
    m = model("dish")
    m.tube(0, 0, 0, 4, 3, 16, "#d9dde0", METAL, 14).rod((0, 0, 1), (0, 0, 16), 0.9, "#8f979e").ball(0, 0, 16, 2, 2, 2, "#495057")
    m = model("clothesline")
    for x in (-120, 120):
        m.tube(x, 0, 0, 78, 2.2, 2.2, "#8f979e", METAL, 8).box(x - 1.5, -26, 74, x + 1.5, 26, 77, "#8f979e", METAL)
    for y in (-22, 22):
        m.rod((-120, y, 76), (120, y, 76), 0.5, "#d0d4d8", 7)
    for k, (w, h, c, pat) in enumerate(((30, 34, "#f1f3f4", TWEED), (24, 30, "#2b2d30", 0), (40, 44, "#e8e2d0", 0), (20, 26, "#b23a3a", 0), (34, 38, "#7aa5c9", 0), (26, 40, "#33363a", 0))):
        x, y = -92 + 36 * k, (-22, 22)[k % 2]
        m.box(x - w / 2, y - 0.6, 71 - h, x + w / 2, y + 0.6, 71, c, pat)
    model("pool").tube(0, 0, 0, 10, 38, 40, "#4dabf7", FLAT, 18).tube(0, 0, 8, 8.4, 36, 36, "#a5d8ff", FLAT, 18).ball(12, 6, 11, 5, 5, 5, "#ff8787").ball(-15, -8, 10, 4, 6, 3, "#ffd43b")
    m = model("bike")
    for x in (-17, 17):
        m.wheel(1, x, 0, 13, 13, 1.6, DARK).wheel(1, x, 0, 13, 11, 1.9, "#a7afb6")
    for a, b in (((-17, 0, 13), (-6, 0, 28)), ((-6, 0, 28), (11, 0, 27)), ((11, 0, 27), (17, 0, 13)), ((-6, 0, 28), (0, 0, 12)), ((0, 0, 12), (11, 0, 27)), ((-17, 0, 13), (0, 0, 12)), ((11, 0, 27), (10, 0, 36))):
        m.rod(a, b, 1.7, "#c2255c")
    m.box(-11, -2.5, 31, -1, 2.5, 33, DARK).rod((10, -9, 36), (10, 9, 36), 1.4, CHROME)
    m = model("mower", (34, 26, 20))
    m.box(-14, -11, 4, 12, 11, 11, "#b02a2a", METAL).tube(-1, 0, 11, 20, 7, 6, "#33373b").tube(-1, 0, 20, 22, 4, 4, CHROME)
    for x in (-11, 10):
        for y in (-12, 12):
            m.tyre(x, y, 5, 5, 2.6)
    for y in (-8, 8):
        m.rod((-13, y, 9), (-36, y, 38), 1.5, "#33373b")
    m.rod((-36, -8, 38), (-36, 8, 38), 1.7, DARK)
    m = model("gokart", (60, 40, 26))
    for y in (-11, 11):
        m.rod((-24, y, 7), (24, y, 7), 2.4, "#d9480f")
    for x in (-24, -6, 12, 24):
        m.rod((x, -13, 7), (x, 13, 7), 2.2, "#d9480f")
    for x, r in ((-22, 8), (21, 7)):
        for y in (-18, 18):
            m.tyre(x, y, r, r, 7)
    m.box(-12, -8, 8, 4, 8, 11, DARK).box(-15, -8, 11, -12, 8, 27, DARK).rod((12, 0, 8), (5, 0, 20), 1.5, CHROME).wheel(0, 5, 0, 20, 5.5, 1.4, DARK).box(-24, -7, 9, -15, 7, 19, "#495057")
    for name, c, d in (("cat_orange", "#d9822b", "#f3e5d3"), ("cat_grey", "#7b838a", "#c9ced2"), ("cat_black", "#26282b", "#eceae2")):
        m = model(name)
        m.ball(0, 0, 7, 7.6, 3.3, 3.7, c).ball(8, 0, 10.5, 3.2, 2.9, 2.8, c).ball(10.6, 0, 9.6, 1.4, 1.6, 1.3, d).ball(5, 0, 6, 2.6, 2.6, 2.8, d)
        for y in (-1.8, 1.8):
            m.tube(7.6, y, 12.4, 15, 1.1, 0.1, c, FLAT, 4).box(3.6, y - 0.8, 0, 5.2, y + 0.8, 5, c).box(-5.6, y - 0.8, 0, -4, y + 0.8, 5, c)
        m.rod((-7, 0, 8), (-12, 1, 17), 1.4, c)
    for name, c in (("bowl_red", "#c92a2a"), ("bowl_blue", "#1c7ed6"), ("bowl_yellow", "#f2b705"), ("bowl_green", "#37b24d")):
        model(name).tube(0, 0, 0, 2.6, 4.4, 3.6, c).tube(0, 0, 2.4, 2.8, 2.9, 2.9, "#5a4030")
    for name, c in (("bottle", "#5a3d1e"), ("bottle_green", "#2f6b3a"), ("bottle_clear", "#cfd8dc")):
        model(name).tube(0, 0, 0, 6, 1.5, 1.5, c, GLASS if "clear" in name else FLAT, 7).tube(0, 0, 6, 9.4, 0.8, 0.6, c, FLAT, 6)
    model("rum").tube(0, 0, 0, 9, 2.4, 2.4, "#8a4b14", METAL, 9).tube(0, 0, 9, 14, 1, 0.9, "#8a4b14", FLAT, 7).tube(0, 0, 2.5, 6.5, 2.55, 2.55, "#f1e7cf", FLAT, 9)
    model("case").box(-9, -6, 0, 9, 6, 9, "#1f5fa8").box(-9.2, -6.2, 3, 9.2, 6.2, 6, "#e9ecef")
    m = model("pallet")
    for y in (-18, 0, 18):
        m.box(-20, y - 1.5, 0, 20, y + 1.5, 4, OLDWOOD, PLANKS)
    for k in range(6):
        m.box(-20 + 7 * k, -20, 4, -15 + 7 * k, 20, 5.2, OLDWOOD, PLANKS)
    model("sheet").box(-0.7, -24, 0, 0.7, 24, 92, PLY, PLYWOOD)
    model("sheet_tin").box(-0.5, -20, 0, 0.5, 20, 84, "#8f979e", RIBBED)
    m = model("ladder")
    m.box(-1.6, -9, 0, 1.6, -7, 130, "#c4c9cd", METAL).box(-1.6, 7, 0, 1.6, 9, 130, "#c4c9cd", METAL)
    for k in range(10):
        m.box(-1, -7, 8 + 12.5 * k, 1, 7, 10 + 12.5 * k, "#c4c9cd", METAL)
    model("tarp").ball(0, 0, 0, 36, 26, 13, "#1c6fc4").ball(16, 8, 0, 20, 18, 10, "#1a66b5")
    m = model("lumber")
    for k in range(5):
        m.box(-88 + k * 3, -26 + 11 * k, 0, 86 - k * 5, -17 + 11 * k, 8, PINE, PLANKS)
    for k in range(4):
        m.box(-80 + k * 6, -21 + 11 * k, 8, 80 - k * 2, -12 + 11 * k, 16, "#a27d4f", PLANKS)
    for k in range(3):
        m.box(-84, -16 + 11 * k, 16, 74 + k * 4, -7 + 11 * k, 24, PINE, PLANKS)
    m.box(-70, -10, 24, 60, 14, 27, PLY, PLYWOOD)
    model("headstone").slab(0, -2.6, 2.6, [(-10, 0), (10, 0), (10, 23), (7, 29), (0, 32), (-7, 29), (-10, 23)], "#9ea3a2", STONE)
    m = model("wheelchair", (36, 28, 38))
    m.box(-9, -9, 18, 9, 9, 20.5, "#26292c").box(-11, -9, 20, -8.5, 9, 39, "#26292c")
    for y in (-11.5, 11.5):
        m.wheel(1, -4, y, 12, 12, 1.4, DARK).wheel(1, -4, y, 12, 10.3, 1.7, "#b9c0c6").wheel(1, 12, y * 0.8, 4, 4, 1.6, DARK).box(-9, y - 1, 28, 7, y + 1, 30, "#3b4045").rod((9, y * 0.8, 18), (17, y * 0.7, 4), 1.4, CHROME).rod(
            (-10, y * 0.8, 38), (-17, y * 0.8, 38), 1.6, DARK)
    m.box(14, -8, 3, 20, 8, 4, "#3b4045")
    m = model("net")
    for y in (-44, 44):
        m.rod((22, y, 0), (22, y, 46), 3, "#c92a2a").rod((22, y, 46), (4, y * 0.9, 44), 2, "#c92a2a").rod((4, y * 0.9, 44), (-22, y * 0.8, 1), 2, "#c92a2a").rod((22, y, 1), (-22, y * 0.8, 1), 2, "#c92a2a")
        for k in range(1, 5):
            m.rod((22 - 9 * k, y * (1 - 0.045 * k), 0), (22 - 5 * k, y * (1 - 0.03 * k), 46 - 5 * k), 0.4, "#eceae2")
    m.rod((22, -44, 46), (22, 44, 46), 3, "#c92a2a").rod((-22, -35, 1), (-22, 35, 1), 2, "#c92a2a")
    for k in range(13):
        y = -39 + 6.5 * k
        m.rod((4, y, 44), (-22, y * 0.9, 1), 0.4, "#eceae2")
    for k in range(6):
        m.rod((4 - 4.4 * k, -38 + k, 44 - 7.2 * k), (4 - 4.4 * k, 38 - k, 44 - 7.2 * k), 0.4, "#eceae2")
    model("stick").rod((0, 0, 1.5), (52, 0, 3), 1.5, "#c9a36a").rod((0, 0, 1.5), (-3, 11, 1.5), 2.2, "#2b2d30")
    model("ball").ball(0, 0, 2, 2, 2, 2, "#f76707")
    m = model("flamingo")
    m.ball(0, 0, 22, 7, 3.6, 5, "#f783ac").rod((6, 0, 24), (8, 0, 36), 1.6, "#f783ac").ball(9, 0, 37, 2.6, 1.8, 2, "#f783ac").rod((11, 0, 36.5), (14, 0, 34), 1.2, DARK)
    m.rod((0, -1, 18), (0, -1, 0), 0.7, DARK).rod((0, 1, 18), (1, 1, 0), 0.7, DARK)
    m = model("gnome")
    m.tube(0, 0, 0, 9, 5, 3.6, "#1c6fc4").ball(0, 0, 11, 3.2, 3, 3, "#f0c9a8").ball(1.6, 0, 8.6, 2.6, 2.6, 3, "#f1f3f4").tube(0, 0, 12.5, 21, 3.3, 0.2, "#c92a2a")
    m = model("engine", (30, 24, 26))
    m.box(-12, -8, 3, 12, 8, 16, "#565d63", RUSTY).box(-11, -10, 14, 11, -3, 21, "#6b4a35", RUSTY).box(-11, 3, 14, 11, 10, 21, "#6b4a35", RUSTY).wheel(0, 13, 0, 9, 7, 2.5, "#3b4045").tube(-3, 0, 16, 23, 5, 5, "#a34a2b")
    model("plant").tube(0, 0, 0, 26, 0.9, 0.5, "#4d7a35", FLAT, 5).ball(0, 0, 14, 9, 9, 6, "#4f9a3c", LEAVES).ball(0, 0, 23, 6.5, 6.5, 6, "#5aa845", LEAVES).ball(0, 0, 31, 3.6, 3.6, 5, "#6bb655", LEAVES)
    model("mailbox_row", None).box(-60, -9, 26, 60, 9, 58, "#6d7f8e", METAL)
    m = model("stoop", (48, 34, 40))
    for k in range(3):
        m.box(-24, -17 + 11 * k, 0, 24, 17, 14 * (k + 1), OLDWOOD, PLANKS)
    m = model("speaker", (26, 24, 52))
    m.box(-11, -12, 0, 10, 12, 50, "#1c1d1f").wheel(0, 10, 0, 15, 9, 2, "#3b4045").wheel(0, 10, 0, 36, 6, 2, "#3b4045")


GLASS_C = "#26333d"


# --- Vehicles (nose points to +x) ---------------------------------------------------------

def sedan(paint, pattern=METAL, length=276, width=94, roof=None, wheels=True, height=60):
    m, a, w = Shapes(), length / 2, width / 2
    m.slab(1, -w, w, [(-a, 15), (-a + 2, 34), (-a + 9, 38), (-0.22 * length, 40), (0.2 * length, 40), (a - 10, 37), (a - 1, 33), (a, 15)], paint, pattern)
    m.slab(1, -w + 7, w - 7, [(-0.29 * length, 39.5), (-0.17 * length, height - 3), (0.05 * length, height - 2.5), (0.18 * length, 39.5)], GLASS_C, GLASS)
    m.slab(1, -w + 6, w - 6, [(-0.185 * length, height - 4), (0.062 * length, height - 3.5), (0.05 * length, height), (-0.17 * length, height)], roof or paint, pattern)
    for y in (-w + 6, w - 8):
        m.box(-0.07 * length, y, 39, -0.05 * length, y + 2, height - 3, paint, pattern)
        m.rod((0.18 * length, y + 1, 39.5), (0.055 * length, y + 1, height - 3), 2.4, paint).rod((-0.29 * length, y + 1, 39.5), (-0.175 * length, y + 1, height - 3), 2.6, paint)
    m.box(a - 2, -w + 1, 14, a + 4, w - 1, 21, CHROME, METAL).box(-a - 4, -w + 1, 14, -a + 2, w - 1, 21, CHROME, METAL)
    m.box(a - 1, -19, 22, a + 1.5, 19, 33, CHROME, METAL).box(a, -17, 23.5, a + 2.2, 17, 31.5, "#26292c")
    for s in (-1, 1):
        for k in (24, 34):
            m.box(a - 1, s * k - 4, 24, a + 1.8, s * k + 4, 31, "#f5f3e6")
        m.box(-a - 1, s * 30 - 13, 24, -a + 1, s * 30 + 13, 31, "#9b1c1c")
        for x in (-0.13, 0.06):
            m.box(x * length, s * w - 0.6, 30, x * length + 7, s * w + 0.8, 32, CHROME)
    if wheels:
        for x in (-0.31 * length, 0.32 * length):
            for y in (-w + 5, w - 5):
                m.wheel(1, x, y, 15, 17, 11, "#111214").tyre(x, y, 13.5, 13.5, 13)
    return m


def rickys_car():
    """1975 New Yorker: patchy green and black, no front passenger door, pale bench seats."""
    m, length, w, paint = Shapes(), 280, 46, "#26352b"
    a = length / 2
    front, back = 44, -64                                   # where the passenger space starts and ends
    m.slab(1, -w, w, [(front, 13), (front, 40), (a - 12, 38), (a - 2, 34), (a, 15)], paint, RUSTY)         # hood
    m.slab(1, -w, w, [(-a, 15), (-a + 2, 35), (-a + 10, 39), (back, 40), (back, 13)], paint, RUSTY)        # trunk
    m.box(back, -w, 11, front, w, 16, "#1f2321").box(back, w - 5, 14, front, w, 40, paint, RUSTY)          # floor, driver's side
    m.box(back, -w, 14, -8, -w + 5, 40, paint, RUSTY)                                                       # rear passenger door only
    for x in (-52, 6):
        m.box(x - 14, -w + 8, 16, x + 14, w - 8, 27, "#cfc5ab").box(x - 20, -w + 8, 24, x - 12, w - 8, 50, "#d6ccb3")
    m.box(-66, -20, 27.5, -40, 26, 31, "#5a6fa8").ball(-58, -22, 31, 6, 11, 4, "#e9e4d4")                  # Ricky's bed
    m.box(34, -w + 6, 28, 46, w - 6, 40, "#1b1c1e").wheel(0, 27, 22, 36, 8, 1.6, DARK).box(33.4, -26, 31, 34, -12, 39, "#f8f4e3")
    top = 61
    m.slab(1, -w + 5, w - 5, [(-52, top - 4), (18, top - 3.5), (16, top), (-50, top)], "#3a4a3e", RUSTY)
    for s in (-1, 1):
        y = s * (w - 6)
        m.rod((46, y, 39), (18, y, top - 3), 2.6, paint).rod((-74, y, 39), (-50, y, top - 3), 3, paint).rod((-14, y, 38), (-14, y, top - 3), 3, paint)
    m.slab(1, -w + 8, w - 8, [(44, 40), (18, top - 4), (20, top - 4), (46.5, 40)], "#6f8088", GLASS)
    m.slab(1, -w + 8, w - 8, [(-73, 40), (-50, top - 4), (-52, top - 4), (-75.5, 40)], "#6f8088", GLASS)
    m.box(a - 3, -w + 1, 13, a + 4, w - 1, 21, CHROME, METAL).box(-a - 4, -w + 1, 13, -a + 2, w - 1, 21, CHROME, METAL)
    m.box(a - 2, -21, 22, a + 1.6, 21, 35, CHROME, METAL)
    for k in range(9):
        m.box(a + 1, -18 + 4 * k, 23, a + 2.4, -16 + 4 * k, 34, "#26292c")
    m.box(a - 1, 24, 23, a + 1.8, 42, 33, "#f5f3e6").box(a - 1, -42, 23, a + 1.2, -24, 33, "#26292c")       # one headlight left
    m.box(-a - 1, -w + 4, 24, -a + 1, w - 4, 31, "#8f1d1d")
    for x in (-86, 90):
        for y in (-w + 5, w - 5):
            m.wheel(1, x, y, 14, 17, 11, "#0f1011").wheel(1, x, y, 13, 13, 13, DARK).wheel(1, x, y, 13, 7, 14, "#3b3f43", RUSTY)
    return m


def van():
    m, a, w = Shapes(), 96, 46
    m.slab(1, -w, w, [(-a, 14), (-a, 78), (-a + 5, 84), (0.24 * a, 84), (0.62 * a, 46), (a - 3, 40), (a, 14)], "#1f2226", METAL)
    m.slab(1, -w + 5, w - 5, [(0.28 * a, 80), (0.6 * a, 48), (0.64 * a, 48), (0.33 * a, 81)], "#7f93a0", GLASS)
    for s in (-1, 1):
        m.box(14, min(s * w, s * (w + 0.8)), 50, 42, max(s * w, s * (w + 0.8)), 74, GLASS_C, GLASS)
        for x in (-58, 60):
            m.tyre(x, s * (w - 6), 14, 14, 13)
    m.box(a - 2, -w + 2, 13, a + 4, w - 2, 21, CHROME, METAL).box(-a - 3, -w + 2, 13, -a + 2, w - 2, 21, CHROME, METAL).box(a - 1, -24, 24, a + 1.5, 24, 34, "#3b4045")
    for s in (-1, 1):
        m.box(a - 1, s * 34 - 6, 24, a + 2, s * 34 + 6, 34, "#f5f3e6")
    return m


def camper(length=212, width=88, height=96, paint="#ddd3bb", stripe="#a4602f"):
    m, a, w = Shapes(), length / 2, width / 2
    m.slab(1, -w, w, [(-a, 24), (-a, height - 18), (-a + 16, height), (a - 26, height), (a - 4, height - 26), (a, 40), (a - 10, 20), (-a + 6, 20)], paint, SIDING)
    for s in (-1, 1):
        y1, y2 = sorted((s * w, s * (w + 0.9)))
        m.box(-a + 3, y1, 48, a - 6, y2, 56, stripe).box(-60, y1, 60, -20, y2, 82, GLASS_C, GLASS).box(44, y1, 60, 72, y2, 80, GLASS_C, GLASS)
        m.wheel(1, 0, s * (w - 4), 14, 16, 10, "#111214").tyre(0, s * (w - 4), 13, 13, 12)
    m.box(2, -w - 1.2, 24, 30, -w, 86, "#c9bfa6").box(6, -w - 1.6, 62, 26, -w - 1, 80, GLASS_C, GLASS).rod((a - 4, 0, 22), (a + 26, 0, 16), 4, "#4a5057")
    m.box(a - 3, -26, 52, a - 1, 26, 76, GLASS_C, GLASS)
    return m


def burger_truck(length, width, height):
    """The Dirty Burger, run out of an old RV. The serving side faces -y."""
    m, a, w = Shapes(), length / 2, width / 2
    m.slab(1, -w, w, [(-a, 22), (-a, height - 14), (-a + 12, height - 4), (a - 40, height - 4), (a - 14, height - 40), (a, 52), (a - 2, 22)], "#e0b558", SIDING)
    m.box(-a + 2, -w - 1, 40, a - 6, -w, 52, "#a83a22").box(-a + 2, w, 40, a - 6, w + 1, 52, "#a83a22")
    m.slab(1, -w + 8, w - 8, [(a - 38, height - 8), (a - 12, height - 40), (a - 9, height - 40), (a - 35, height - 6)], "#7f93a0", GLASS)
    m.box(-110, -w - 1.5, 58, 40, -w, 100, "#2a2521").box(-114, -w - 26, 54, 44, -w, 58, "#cfd4d8", METAL)
    for k in range(10):
        m.slab(0, -118 + 16.6 * k, -118 + 16.6 * (k + 1), [(-w, 112), (-w - 46, 92), (-w - 46, 90), (-w, 109)], ("#c92a2a", "#f1f3f4")[k % 2])
    for x in (-112, 40):
        m.rod((x, -w - 44, 91), (x, -w - 2, 62), 1.6, "#8f979e")
    m.box(78, -w - 1.4, 24, 118, -w, 96, "#cda24a").box(84, -w - 2, 66, 112, -w - 1, 90, GLASS_C, GLASS)
    for x in (-a + 74, a - 74):
        for y in (-w + 7, w - 7):
            m.wheel(1, x, y, 17, 20, 13, "#111214").tyre(x, y, 16, 16, 15)
    m.box(-40, -30, height - 4, 10, 10, height + 10, "#b9c0c6", METAL).tube(-90, 20, height - 4, height + 16, 7, 7, "#8f979e", METAL)
    m.box(-20, w, 60, 40, w + 1.2, 92, GLASS_C, GLASS).box(-150, w, 60, -110, w + 1.2, 92, GLASS_C, GLASS)
    return m


def sleeper_cab(length, width, height):
    """Ray's home: the cab and sleeper of his old truck, set down on blocks."""
    m, a, w, red = Shapes(), length / 2, width / 2, "#a8322a"
    for x in (-a + 20, a - 44):
        for y in (-w + 14, w - 38):
            m.box(x, y, 0, x + 24, y + 24, 14, "#8f959a", STONE)
    m.slab(1, -w + 6, w - 6, [(-a, 14), (-a, height - 12), (-a + 14, height), (18, height), (58, height - 34), (a - 12, height - 58), (a, height - 66), (a, 14)], red, METAL)
    m.slab(1, -w + 14, w - 14, [(20, height - 3), (57, height - 34), (60, height - 34), (24, height - 2)], "#7f93a0", GLASS)
    for s in (-1, 1):
        y1, y2 = sorted((s * (w - 6), s * (w - 4.6)))
        m.box(-a + 2, y1, 44, a - 2, y2, 50, "#e9e4d4").box(-a + 2, y1, 53, a - 2, y2, 55, "#e0a030")
        m.box(-4, y1, 62, 34, y2, 90, GLASS_C, GLASS).box(-90, y1, 70, -58, y2, 92, GLASS_C, GLASS).box(-8, y1, 18, 38, y2, 60, "#98291f")
        m.tube(-24, s * (w - 2), 14, height + 34, 4, 4, CHROME, METAL)
    m.box(a - 2, -40, 18, a + 2, 40, height - 70, CHROME, METAL)
    for s in (-1, 1):
        m.box(a - 1, s * 62 - 9, 26, a + 2, s * 62 + 9, 42, "#f5f3e6")
    m.box(-70, -30, height, -40, 0, height + 8, "#b9c0c6", METAL)
    return m


def boat(length, width, paint="#e9ecef", stripe="#1c5d99", trailer=False, upside=False):
    m, a, w = Shapes(), length / 2, width / 2
    plan = lambda k: [(-a, -w * k), (0.35 * a, -w * k), (0.78 * a, -w * k * 0.62), (a * (0.9 + 0.1 * k), 0), (0.78 * a, w * k * 0.62), (0.35 * a, w * k), (-a, w * k)]
    base = 20 if trailer else 0
    levels = [(0.12, 0), (0.5, 2), (0.76, 7), (0.92, 16), (1, 30)] if not upside else [(1, 0), (0.98, 9), (0.86, 18), (0.62, 24), (0.16, 27)]
    m.hull(plan(1), [(k, base + z) for k, z in levels], paint, METAL)
    if not upside:
        m.slab(2, base + 24, base + 27, plan(1.015), stripe).slab(2, base + 30, base + 30.6, plan(0.86), "#7d6a52", PLANKS)
        m.box(-0.1 * a, -w * 0.7, base + 30, 0.16 * a, w * 0.7, base + 42, paint).slab(1, -w * 0.66, w * 0.66, [(0.14 * a, base + 42), (0.02 * a, base + 56), (0.05 * a, base + 56), (0.18 * a, base + 42)], "#8fa7b5", GLASS)
        m.box(-a - 12, -7, base + 14, -a, 7, base + 44, "#26292c")
    if trailer:
        m.box(-a + 6, -w * 0.5, 12, a * 0.7, -w * 0.5 + 4, 18, "#8f979e", METAL).box(-a + 6, w * 0.5 - 4, 12, a * 0.7, w * 0.5, 18, "#8f979e", METAL).rod((a * 0.7, 0, 15), (a + 24, 0, 12), 4, "#8f979e")
        for s in (-1, 1):
            m.tyre(-0.2 * a, s * (w - 2), 11, 11, 7)
    return m


# --- Trailers -----------------------------------------------------------------------------

ROOF_ARC = [(-6, 148), (-6, 154), (28, 163), (62, 168), (96, 170), (130, 168), (164, 163), (198, 154), (198, 148)]


def closed_trailer(rng, body, stripe, siding=RIBBED, skirt="#b9b5a8", roof="#8d8f90", curtains="#c97b63", visor=None, dish=False, boarded=False):
    """A trailer 768 long (x) and 192 wide (y). The end at x=768 faces the lane."""
    m, n, w = Shapes(), 768, 192
    m.box(2, 2, 0, n - 2, w - 2, 44, skirt, RIBBED)
    for k in range(5):
        at, wide = rng.randrange(20, 640), rng.randrange(48, 110)
        c, pat = rng.choice(((PLY, PLYWOOD), ("#9aa39b", RIBBED), ("#7d7163", PLANKS), ("#cfcabb", SIDING)))
        y = rng.choice((1, w - 2))
        m.box(at, y, 0, at + wide, y + 1.2, 43, c, pat)
    m.box(0, 0, 44, n, w, 150, body, siding)
    for y1, y2 in ((-0.8, 0), (w, w + 0.8)):
        m.box(0, y1, 82, n, y2, 98, stripe, siding).box(0, y1 - 0.2, 43, n, y2 + 0.2, 46, WHITE)
    m.box(n, 0, 82, n + 0.8, w, 98, stripe, siding)
    for x in (-1, n - 3):
        for y in (-1, w - 3):
            m.box(x, y, 44, x + 4, y + 4, 150, WHITE)
    m.slab(0, -6, n + 6, ROOF_ARC, roof, ROOFING).slab(0, -7, n + 7, [(-7, 147), (-7, 151), (199, 151), (199, 147)], WHITE)
    if visor:
        m.slab(0, n - 2, n + 16, [(-7, 146), (-7, 154), (28, 164), (96, 171), (164, 164), (199, 154), (199, 146)], visor, ROOFING)

    def window(x, side, wide=62, high=42, z=92):
        y, out = (0, -1) if side < 0 else (w, 1)
        lo = lambda d1, d2: sorted((y + out * d1, y + out * d2))
        a, b = lo(0, 2)
        m.box(x - 3, a, z - 3, x + wide + 3, b, z + high + 3, WHITE)
        a, b = lo(1.6, 2.6)
        if boarded:
            for k in range(3):
                m.box(x - 5, a, z + 1 + 14 * k, x + wide + 5, b, z + 12 + 14 * k, PLY, PLANKS)
            return
        m.box(x, a, z, x + wide, b, z + high, GLASS_C, GLASS)
        a, b = lo(2.4, 3)
        m.box(x, a, z, x + 12, b, z + high, curtains).box(x + wide - 12, a, z, x + wide, b, z + high, curtains).box(x + wide / 2 - 1, a, z, x + wide / 2 + 1, b, z + high, WHITE)

    def door(x, side):
        y, out = (0, -1) if side < 0 else (w, 1)
        a, b = sorted((y, y + out * 2.4))
        c, d = sorted((y + out * 2.2, y + out * 3.2))
        m.box(x - 3, a, 44, x + 45, b, 134, WHITE).box(x, c, 46, x + 42, d, 131, "#dfe3e6" if not boarded else PLY, FLAT).box(x + 8, c - (out < 0) * 0.5, 90, x + 34, d + (out > 0) * 0.5, 122, GLASS_C, GLASS)
        m.box(x + 36, *sorted((y + out * 3, y + out * 4.4))[:1], 84, x + 39, sorted((y + out * 3, y + out * 4.4))[1], 90, CHROME)

    for x in (70, 390, 610):
        window(x, -1, rng.choice((50, 62, 74)))
    for x in (110, 330, 560):
        window(x, 1, rng.choice((50, 62, 74)))
    door(262, -1)
    door(464, 1)
    m.box(n, 34, 84, n + 2, 158, 142, WHITE).box(n + 1.6, 38, 88, n + 2.8, 154, 138, PLY if boarded else GLASS_C, PLANKS if boarded else GLASS)
    if not boarded:
        m.box(n + 2.6, 38, 88, n + 3.4, 58, 138, curtains).box(n + 2.6, 134, 88, n + 3.4, 154, 138, curtains).box(n + 2.6, 95, 88, n + 3.4, 97, 138, WHITE)
    m.box(rng.randrange(600, 660), w, 94, 690, w + 18, 114, "#c9cdd0", METAL).box(24, -7, 60, 44, 0, 86, "#9aa0a3", METAL)
    m.tube(rng.randrange(120, 300), 96, 166, 190, 5, 5, "#8f979e", METAL, 8).box(430, 70, 165, 470, 110, 178, "#aab0b5", METAL)
    if dish:
        m.tube(700, 30, 160, 184, 1.6, 1.6, "#8f979e", METAL, 6)
    return m


STYLE = {
    "Jacob's": dict(body="#e6e2d2", stripe="#8a5a3c", curtains="#b5803c"),
    "Donny's": dict(body="#7d6f5e", stripe="#5a4a3b", roof="#6f7172", curtains="#3b3833", dish=True),
    "Barb's": dict(body="#f0ede4", stripe="#c98ba0", siding=SIDING, skirt="#e2ded2", curtains="#d6a0b2", visor="#9a6b5a"),
    "Marguerite's": dict(body="#bfd4dc", stripe="#f0ede4", curtains="#f1e3e8"),
    "Cory and Trevor's": dict(body="#5fa79a", stripe="#eceae2", skirt="#8d8a7f", curtains="#5a4a8a", dish=True),
    "Tyrone's": dict(body="#b23a2e", stripe="#3a2c28", siding=SIDING, roof="#4d4f51", curtains="#d8b04a"),
    "Phil Collins'": dict(body="#e8dca8", stripe="#a4602f", curtains="#a4602f", dish=True),
    "Mrs. Peterson's": dict(body="#8fb4d4", stripe="#eceae2", siding=SIDING, curtains="#eceae2", visor="#6f8fa8"),
    "Sam Losco's": dict(body="#6b5442", stripe="#c9b48a", roof="#5b5d5f", curtains="#5f7350"),
    "For rent": dict(body="#d9d5c6", stripe="#7f9c86", boarded=True),
    "For rent too": dict(body="#8f8f86", stripe="#6f3b30", boarded=True, roof="#6f7172"),
}


def burned_trailer(rng):
    """Ray's old trailer, after Ricky left the stove on."""
    m, n, w, black = Shapes(), 768, 192, "#2b2725"
    m.box(2, 2, 0, n - 2, w - 2, 44, "#4a4440", BURNT).box(0, 0, 42, n, w, 48, black, BURNT)
    for y in (0, w - 6):
        x = 0
        while x < n:
            wide = rng.randrange(40, 100)
            high = rng.choice((0, 34, 58, 84, 100))
            if high:
                m.box(x, y, 48, min(n, x + wide), y + 6, 48 + high, "#8f8a80" if rng.random() < 0.3 else black, BURNT)
            x += wide
        for x in range(0, n + 1, 48):
            m.box(min(x, n - 5), y, 48, min(x, n - 5) + 5, y + 5, 48 + rng.choice((60, 90, 104)), "#1d1a18", BURNT)
    for x in (0, n - 6):
        m.box(x, 0, 48, x + 6, w, 48 + rng.choice((60, 96)), black, BURNT)
    for k in range(9):
        x = rng.randrange(30, 700)
        m.rod((x, rng.randrange(0, 60), 48 + rng.randrange(20, 90)), (x + rng.randrange(-60, 90), rng.randrange(120, 190), 50 + rng.randrange(0, 60)), 5, "#1d1a18")
    m.box(500, 60, 48, 536, 92, 86, "#5a5450", BURNT).box(502, 58, 60, 534, 60, 82, "#1b1816")   # the stove
    for k in range(16):
        x, y = rng.randrange(20, 730), rng.randrange(16, 170)
        m.box(x, y, 48, x + rng.randrange(10, 60), y + rng.randrange(8, 30), 50 + rng.randrange(2, 14), "#221e1c", BURNT)
    return m


def open_trailers(world):
    """The trailers you can go into, built wall by wall around the doors and windows in layout.py."""
    floor, top, sill, door_top = L.FLOOR, L.CEILING, L.FLOOR + 32, L.FLOOR + 96
    solids = []

    def wall(x1, y1, x2, y2, holes, outer, siding, inner, outside, stripe=None):
        """Two skins thick. Holes are (from, to, bottom, top) along it. outside is n, s, e, w or - for none."""
        along_x = x2 - x1 > y2 - y1
        pieces, at = [], x1 if along_x else y1
        for a, b, low, high in sorted(holes):
            pieces += [(at, a, floor, top), (a, b, floor, low), (a, b, high, top)]
            at = b
        pieces.append((at, x2 if along_x else y2, floor, top))
        for a, b, low, high in pieces:
            if b <= a or high <= low:
                continue
            solids.append([a, y1, low, b, y2, high] if along_x else [x1, a, low, x2, b, high])
            for k in (0, 1):
                is_out = outside != "-" and (k == 1) == (outside in "ne")
                skin = (outer, siding) if is_out else (inner, PLANKS)
                r = (a, y1 + 4 * k, b, y1 + 4 * k + 4) if along_x else (x1 + 4 * k, a, x1 + 4 * k + 4, b)
                world.box(r[0], r[1], low, r[2], r[3], high, *skin)
                if is_out and stripe and low < 98 and high > 82:
                    push = 0.8 if outside in "ne" else -0.8
                    q = (a, r[1] + push, b, r[3] + push) if along_x else (r[0] + push, a, r[2] + push, b)
                    world.box(q[0], q[1], max(low, 86), q[2], q[3], min(high, 98), stripe, siding)

    def shell(b, skirt, lino, roof, visor=None, flat=False):
        world.box(b.x1 + 2, b.y1 + 2, 0, b.x2 - 2, b.y2 - 2, floor - 5, skirt, RIBBED).box(b.x1, b.y1, floor - 5, b.x2, b.y2, floor, lino, PLANKS)
        solids.append([b.x1, b.y1, 0, b.x2, b.y2, floor])
        world.box(b.x1 + 8, b.y1 + 8, top - 1, b.x2 - 8, b.y2 - 8, top, "#d9d4c4")
        solids.append([b.x1, b.y1, top, b.x2, b.y2, top + 8])
        if flat:
            world.box(b.x1 - 4, b.y1 - 4, top, b.x2 + 4, b.y2 + 4, top + 9, roof, ROOFING).box(b.x1 - 5, b.y1 - 5, top - 2, b.x2 + 5, b.y2 + 5, top + 3, "#7b4b40")
        else:
            arc = [(b.y1 + y, z + 12) for y, z in ROOF_ARC]
            world.slab(0, b.x1 - 6, b.x2 + 6, arc, roof, ROOFING).box(b.x1 - 7, b.y1 - 7, top - 1, b.x2 + 7, b.y2 + 7, top + 3, WHITE)
        if visor:
            world.slab(0, b.x2 - 2, b.x2 + 18, [(b.y1 + y, z + 12) for y, z in ((-7, 146), (-7, 154), (28, 164), (96, 171), (164, 164), (199, 154), (199, 146))], visor, ROOFING)

    holes = {n: (x1, y1, x2, y2) for n, x1, y1, x2, y2 in L.DOORWAYS}
    across = lambda n: (holes[n][0], holes[n][2], floor, door_top)
    updown = lambda n: (holes[n][1], holes[n][3], floor, door_top)
    by_name = {b.name: b for b in L.TRAILERS}
    a1, a2 = L.WINDOWS["A1"], L.WINDOWS["A2"]
    glass = lambda k: (L.GLASS[k][1], L.GLASS[k][3], sill, door_top)

    def ends(b, front, k, outer, siding, inner, stripe, west=()):
        wall(b.x2 - 8, b.y1 + 8, b.x2, b.y2 - 8, [glass(k)], outer, siding, inner, "e", stripe)
        wall(b.x1, b.y1 + 8, b.x1 + 8, b.y2 - 8, list(west), outer, siding, inner, front, stripe)

    # Julian's: white, with the rusty-red front visor from the photo
    b, white, panel = by_name["Julian's"], "#efece3", "#9b7750"
    shell(b, "#dcd9cd", "#86684a", "#8a6a5e", visor="#a5705a")
    wall(b.x1, b.y1, b.x2, b.y1 + 8, [across("Julian's deck door")], white, SIDING, panel, "s")
    wall(b.x1, b.y2 - 8, b.x2, b.y2, [(a1[0], a1[2], sill, door_top)], white, SIDING, panel, "n")
    ends(b, "-", 0, white, SIDING, panel, None, [updown("Julian's to addition")])
    b, grey = by_name["Julian's addition"], "#b8b2a4"
    shell(b, "#8a7f72", "#6f6a62", "#5d5a5c", flat=True)
    wall(b.x1, b.y1, b.x1 + 8, b.y2, [(a2[1], a2[3], sill, door_top)], white, SIDING, grey, "w")
    wall(b.x2 - 8, b.y1, b.x2, b.y2, [updown("Addition door"), updown("Julian's to addition")], white, SIDING, grey, "e")
    wall(b.x1 + 8, b.y1, b.x2 - 8, b.y1 + 8, [], white, SIDING, grey, "s")
    wall(b.x1 + 8, b.y2 - 8, b.x2 - 8, b.y2, [], white, SIDING, grey, "n")
    # J-Roc's: dark brown and gold
    b, brown = by_name["J-Roc's"], "#4a3a31"
    shell(b, "#6b625a", "#5a4a3c", "#5b5d5f")
    wall(b.x1, b.y1, b.x2, b.y1 + 8, [across("J-Roc's back door")], brown, RIBBED, "#6b5a7a", "s", "#c9a24a")
    wall(b.x1, b.y2 - 8, b.x2, b.y2, [across("J-Roc's front door")], brown, RIBBED, "#6b5a7a", "n", "#c9a24a")
    ends(b, "w", 1, brown, RIBBED, "#6b5a7a", "#c9a24a")
    # Lucy and Sarah's: pink stripe, open for haircuts
    b, cream = by_name["Lucy and Sarah's"], "#f3e3e0"
    shell(b, "#d9cdc8", "#c9b8a4", "#8d8f90", visor="#b06a7c")
    wall(b.x1, b.y1, b.x2, b.y1 + 8, [], cream, RIBBED, "#e6c3cc", "s", "#c96a86")
    wall(b.x1, b.y2 - 8, b.x2, b.y2, [across("Salon door, lane end"), across("Salon door, far end")], cream, RIBBED, "#e6c3cc", "n", "#c96a86")
    ends(b, "w", 2, cream, RIBBED, "#e6c3cc", "#c96a86")
    # Lahey and Randy's: the teal one
    b, teal = by_name["Lahey and Randy's"], "#3f9c8c"
    shell(b, "#7f8a84", "#7a6248", "#8d8f90")
    wall(b.x1, b.y1, b.x2, b.y1 + 8, [across("Office front door")], teal, RIBBED, "#a58a5c", "s", "#e9ecef")
    wall(b.x1, b.y2 - 8, b.x2, b.y2, [across("Office back door")], teal, RIBBED, "#a58a5c", "n", "#e9ecef")
    ends(b, "w", 3, teal, RIBBED, "#a58a5c", "#e9ecef")
    for (x1, y1, x2, y2), (_, y3, _, y4) in zip(L.INNER_WALLS[::2], L.INNER_WALLS[1::2]):
        c = panel if y1 > 0 and y1 < 900 else "#6b5a7a" if y1 < 0 else "#e6c3cc" if y1 < 1400 else "#a58a5c"
        for p, q, low in ((y1, y2, floor), (y3, y4, floor), (y2, y3, door_top)):
            world.box(x1, p, low, x2, q, top, c, PLANKS)
            solids.append([x1, p, low, x2, q, top])
    # Glass, frames, trim, and boards on the two windows zombies use
    for x1, y1, x2, y2 in L.GLASS:
        solids.append([x1, y1, sill, x2, y2, door_top])
        for y in (y1, (y1 + y2) / 2 - 1.5, y2 - 3):
            world.box(x2 - 3, y, sill, x2 + 1.4, y + 3, door_top, WHITE)
        for z in (sill, door_top - 3):
            world.box(x2 - 3, y1, z, x2 + 1.4, y2, z + 3, WHITE)
        world.box(x2 - 12, y1 + 2, sill, x2 - 10, y1 + 20, door_top, "#c9a24a").box(x2 - 12, y2 - 20, sill, x2 - 10, y2 - 2, door_top, "#c9a24a")
    solids.append([a1[0], a1[1], sill, a1[2], a1[3], door_top])
    solids.append([a2[0], a2[1], sill, a2[2], a2[3], door_top])
    for k in range(4):
        z = sill + 3 + 16 * k
        world.box(a1[0] - 6, a1[1] + 1, z, a1[2] + 6, a1[1] + 4, z + 10, PLY, PLANKS).box(a2[2] - 4, a2[1] - 6, z, a2[2] - 1, a2[3] + 6, z + 10, PLY, PLANKS)
    for n, (x1, y1, x2, y2) in holes.items():
        if n == "Julian's to addition":
            continue
        if x2 - x1 > y2 - y1:
            out = y1 - 1.5 if y1 in (128, -1152, 1472) else y2
            for p, q in ((x1 - 4, x1), (x2, x2 + 4)):
                world.box(p, out, floor, q, out + 1.5, door_top + 4, WHITE)
            world.box(x1 - 4, out, door_top, x2 + 4, out + 1.5, door_top + 4, WHITE)
        else:
            for p, q in ((y1 - 4, y1), (y2, y2 + 4)):
                world.box(x2, p, floor, x2 + 1.5, q, door_top + 4, WHITE)
            world.box(x2, y1 - 4, door_top, x2 + 1.5, y2 + 4, door_top + 4, WHITE)
    return solids


# --- Putting the park together ------------------------------------------------------------

def scene():
    rng = random.Random(420)
    world, solids, place, boards, labels = Shapes(), [], [], [], []
    make_props()

    def put(name, x, y, z=0, yaw=None, tilt=0, bump=True, size=1):
        """Place a prop. Things with a footprint can be bumped into."""
        yaw = rng.randrange(360) if yaw is None else yaw
        place.append([name, round(x, 1), round(y, 1), round(z, 1), yaw, tilt, size])
        if bump and name in FOOT and tilt == 0:
            w, d, h = FOOT[name]
            c, s = abs(cos(radians(yaw))), abs(sin(radians(yaw)))
            a, b = (w * c + d * s) / 2 * size, (w * s + d * c) / 2 * size
            solids.append([x - a, y - b, z, x + a, y + b, z + h * size])

    def board(art, x, y, z, yaw, wide, high):
        """A painted sign. yaw is the way it faces."""
        boards.append([art, round(x, 1), round(y, 1), round(z, 1), yaw, wide, high])

    def label(words, x, y, z, size=30, colour="#ffffff"):
        labels.append([words, x, y, z, size, colour])

    solids += open_trailers(world)
    trailers = {b.name: b for b in L.TRAILERS}
    for b in L.TRAILERS:
        if b.kind == "open":
            continue
        MODELS[b.name] = burned_trailer(rng) if b.kind == "burned" else closed_trailer(rng, **STYLE[b.name])
        solids.append([b.x1, b.y1, 0, b.x2, b.y2, L.ROOF])
        if b.y2 - b.y1 > b.x2 - b.x1:
            put(b.name, b.x2, b.y1, 0, 90)
        elif b.x1 > 0:
            put(b.name, b.x2, b.y2, 0, 180)
        else:
            put(b.name, b.x1, b.y1, 0, 0)

    # Deck, platform and steps
    deck, platform = L.RAISED
    world.box(deck.x1, deck.y1, 42, deck.x2, deck.y2, 48, WOOD, PLANKS).box(deck.x1 + 3, deck.y1 + 3, 0, deck.x2 - 3, deck.y2 - 3, 42, "#4d3b2b", PLANKS)
    world.box(platform.x1, platform.y1, 11, platform.x2, platform.y2, 16, OLDWOOD, PLANKS_Y).box(platform.x1 + 4, platform.y1 + 4, 0, platform.x2 - 4, platform.y2, 11, "#4a4038")
    solids += [[*b[1:3], 0, *b[3:5], b.height] for b in L.RAISED]
    for x1, y1, x2, y2 in L.RAILS:
        solids.append([x1, y1, 48, x2, y2, 80])
        n = max(1, round(max(x2 - x1, y2 - y1) / 7))
        for k in range(n + 1):
            x, y = x1 + 3 + (x2 - x1 - 6) * k / n * (x2 - x1 > 8), y1 + 3 + (y2 - y1 - 6) * k / n * (y2 - y1 > 8)
            world.box(x - 1.2, y - 1.2, 48, x + 1.2, y + 1.2, 80, WOOD)
        world.box(x1, y1, 79, x2, y2, 82, "#96714a", PLANKS)
    for b in L.STEPS:
        for k in range(6):
            near, far, high = 16 * k, 16 * k + 16, 8 * k + 8
            r = {"w": (b.x2 - far, b.y1, b.x2 - near, b.y2), "n": (b.x1, b.y1 + near, b.x2, b.y1 + far), "s": (b.x1, b.y2 - far, b.x2, b.y2 - near)}[b.kind]
            solids.append([r[0], r[1], 0, r[2], r[3], high])
            world.box(r[0], r[1], high - 3, r[2], r[3], high, "#9b7850", PLANKS_Y if b.kind == "w" else PLANKS).box(r[0] + 1, r[1] + 1, 0, r[2] - 1, r[3] - 1, high - 3, "#59432e")

    # The big things from layout.py
    def solid(b, low=None):
        solids.append([b.x1, b.y1, 0, b.x2, b.y2, low or b.height])

    MODELS["Ricky's car"] = rickys_car()
    MODELS["old sedan"], MODELS["blue sedan"] = sedan("#8f7f5f", RUSTY, 220, 90), sedan("#4d6f94", METAL, 190, 90)
    MODELS["taxi"], MODELS["Lahey's car"] = sedan("#e8b923", METAL, 190, 92), sedan("#ddd6c2", METAL, 276, 100, roof="#6b4a35")
    MODELS["scrap"] = sedan("#7a4a35", RUSTY, 250, 92, wheels=False, height=52)
    MODELS["scrap2"] = sedan("#5f7a86", RUSTY, 250, 92, wheels=False, height=46)
    MODELS["van"], MODELS["camper"] = van(), camper()
    for b in L.PROPS:
        x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
        w, d = b.x2 - b.x1, b.y2 - b.y1
        if b.kind == "ricky":
            put("Ricky's car", x, y, 0, 180)
            solids.extend([[b.x1, b.y1, 0, b.x2, b.y2, 40], [x - 26, b.y1 + 6, 40, x + 74, b.y2 - 6, 61]])
            label("Ricky's car", x, y, 96)
        elif b.kind == "lahey":
            put("Lahey's car", x - 18, y, 0, 187)
            put("rum", x - 6, y + 10, 60, 0)
            solids.append([b.x1, b.y1, 0, b.x2, b.y2, 60])
            for s in (-1, 1):
                world.box(x + 116, y + s * 34 - 6, 25, x + 123, y + s * 34 + 6, 31, "#ffa94d", BLINK)
        elif b.kind in ("car", "taxi"):
            put({"Tyrone's car": "old sedan", "Barb's car": "blue sedan"}.get(b.name, "taxi"), x, y, 0, 90 if d > w else 0, size=1)
            solids.extend([[b.x1, b.y1, 0, b.x2, b.y2, 40], [b.x1 + 8, b.y1 + d * 0.28, 40, b.x2 - 8, b.y2 - d * 0.3, 60]])
            if b.kind == "taxi":
                world.box(x - 11, y - 14, 60, x + 11, y + 2, 69, "#f8f4e3")
                board("taxi", x - 11.3, y - 6, 64.5, 180, 16, 8)
        elif b.kind == "van":
            put("van", x, y, 0, 90)
            solid(b)
            board("roc", x - 47, y - 26, 48, 180, 84, 30)
            board("roc", x + 47, y - 26, 48, 0, 84, 30)
        elif b.kind == "camper":
            put("camper", x, y + 2, 0, 0)
            solid(b)
        elif b.kind == "burger":
            MODELS["burger"] = burger_truck(w, d - 24, b.height)
            put("burger", x, y + 10, 0, 0)
            solid(b)
            board("burger", x - 60, b.y1 + 20, 134, 270, 190, 44)
            board("menu", x + 62, b.y1 + 20, 78, 270, 28, 40)
            world.box(x - 156, b.y1 + 22, 110, x + 36, b.y1 + 26, 158, "#7a2f1d")
        elif b.kind == "cab":
            MODELS["cab"] = sleeper_cab(w, d, b.height)
            put("cab", x, y, 0, 0)
            solid(b)
            label("Ray's place", x, y, 172)
        elif b.kind == "boat":
            along = w > d
            MODELS[b.name] = boat(max(w, d) - 8, min(w, d) - 6, *(("#e9ecef", "#1c5d99", True) if along else ("#d9ccb0", "#a83a22", True)))
            put(b.name, x, y, 0, 0 if along else 90)
            solid(b)
        elif b.kind == "rowboat":
            MODELS["rowboat"] = boat(max(w, d), min(w, d) - 10, "#6f8f5a", upside=True)
            put("rowboat", x, y, 0, 90)
            solid(b)
        elif b.kind == "table":
            put("table", x, y, 0, 0, size=min(1.3, w / 96))
            solid(b, 36)
            for k in range(rng.randrange(3, 6)):
                put(rng.choice(("bottle", "bottle_green", "bottle_clear")), x + rng.randrange(-40, 40), y + rng.randrange(-14, 14), 36 * min(1.3, w / 96), 0)
        elif b.kind == "net":
            put("net", x, y, 0, 0 if x < -800 else 180)
            solids.append([b.x1, b.y1, 0, b.x2, b.y2, 47])
        elif b.kind == "couch":
            put("couch", b.x1 + 58, b.y1 + 30, 0, 180, bump=False)
            put("fridge", b.x2 - 24, b.y1 + 26, 0, 90, bump=False)
            put("tv", b.x1 + 128, b.y1 + 28, 0, 90, bump=False)
            solids.append([b.x1, b.y1, 0, b.x2 - 48, b.y2, 34])
            solids.append([b.x2 - 48, b.y1, 0, b.x2, b.y2, 72])
        elif b.kind == "lumber":
            put("lumber", x, y, 0, 0)
            solid(b, 27)
        elif b.kind == "tires":
            for k in range(11):
                put("tire", b.x1 + 18 + (k * 29) % 34, b.y1 + 16 + (k * 23) % 98, 9 * (k // 4), 0)
            solid(b, 27)
        elif b.kind == "shed":
            solid(b)
            old = "#7b6248"
            world.box(b.x1, b.y1, 0, b.x2, b.y2, 96, old, PLANKS)
            world.slab(0, b.x1 - 10, b.x2 + 10, [(b.y1 - 14, 92), (b.y1 - 14, 97), (b.y2 + 10, 129), (b.y2 + 10, 123)], "#6a6661", ROOFING)
            world.slab(0, b.x1, b.x2, [(b.y1, 96), (b.y2, 124), (b.y2, 96)], old, PLANKS)
            world.box(b.x1 + 30, b.y1 - 2, 16, b.x1 + 88, b.y1, 90, "#5d4a36", PLANKS).box(b.x1 + 80, b.y1 - 4, 48, b.x1 + 84, b.y1 - 2, 54, CHROME)
            world.box(b.x1 + 130, b.y1 - 2, 48, b.x1 + 178, b.y1, 78, WHITE).box(b.x1 + 133, b.y1 - 2.6, 51, b.x1 + 175, b.y1 - 1, 75, GLASS_C, GLASS)
            world.tube(b.x2 - 40, b.y2 - 50, 110, 168, 5, 5, "#4a4f54", METAL).tube(b.x2 - 40, b.y2 - 50, 168, 174, 9, 3, "#4a4f54", METAL)
            board("bubbles", b.x1 + 154, b.y1 - 3, 36, 270, 60, 18)
            board("rocket", b.x1 - 1.2, y, 54, 180, 96, 60)
            label("Bubbles' shed", x, y, 176)
        elif b.kind == "carts":
            for k in range(6):
                put("cart", b.x1 + 26 + (k % 2) * 40, b.y1 + 20 + (k // 2) * 40, 0, 90 + rng.randrange(-14, 14), bump=False)
            solid(b, 42)
        elif b.kind == "drums":
            for k in range(6):
                put(("barrel", "barrel_rust", "barrel_green")[k % 3], b.x1 + 24 + 46 * (k % 2), b.y1 + 24 + 40 * (k // 2), 0, 0, bump=False)
            solid(b)
        elif b.kind == "flowers":
            for r in ((b.x1, b.y1, b.x2, b.y1 + 10), (b.x1, b.y2 - 10, b.x2, b.y2), (b.x1, b.y1, b.x1 + 10, b.y2), (b.x2 - 10, b.y1, b.x2, b.y2)):
                world.box(r[0], r[1], 0, r[2], r[3], 16, "#6b5236", PLANKS)
            world.box(b.x1 + 8, b.y1 + 8, 0, b.x2 - 8, b.y2 - 8, 12, "#4a3626")
            for k in range(230):
                fx, fy = b.x1 + 20 + rng.random() * (w - 40), b.y1 + 20 + rng.random() * (d - 40)
                if abs(fx - x) + abs(fy - y) > 16:
                    h = 20 + rng.random() * 9
                    world.tube(fx, fy, 11, h, 0.5, 0.5, "#4d7a35", FLAT, 4).ball(fx, fy, h, 3.6, 3.6, 2.4, rng.choice(("#e64980", "#f8f0fc", "#ffd43b", "#be4bdb", "#ff6b6b")))
                    world.ball(fx + 3, fy, 14, 4, 4, 3, "#4f8a3c", LEAVES)
            solid(b, 26)
            world.tube(x, y, 0, 270, 3, 2, "#e9ecef", METAL).ball(x, y, 272, 4, 4, 4, "#e0b93c", METAL)
            board("flag", x + 50, y, 236, 270, 96, 56)
            board("flag", x + 50, y + 0.4, 236, 90, 96, 56)
            solids.append([x - 4, y - 4, 0, x + 4, y + 4, 270])
        elif b.kind == "scrap":
            for k, (dx, dy, z, yaw, name) in enumerate(((0, -76, 0, 2, "scrap"), (6, 26, 0, 183, "scrap2"), (-8, -56, 38, 356, "scrap2"), (4, 44, 38, 178, "scrap"), (0, 0, 74, 12, "scrap"))):
                put(name, x + dx, y + dy, z - 12, yaw, bump=False)
            put("engine", b.x2 - 30, b.y2 - 26, 0, 40, bump=False)
            solid(b)
        elif b.kind == "junk":
            solids.extend([[b.x1, b.y1, 0, b.x2, b.y2, 60], [b.x1 + 60, b.y1 + 40, 60, b.x2 - 60, b.y2 - 40, 150]])
            world.ball(x - 90, y, 0, 190, 118, 92, "#94805f", GRAVEL).ball(x + 110, y + 6, 0, 170, 112, 116, "#8a7657", GRAVEL).ball(x, y - 10, 0, 230, 120, 70, "#9c8765", GRAVEL)
            stuff = ("fridge", "washer", "tire", "tire", "tire_up", "tv", "barrel", "barrel_rust", "couch_green", "bag", "bag", "bag_green", "bike", "cart", "pallet", "sheet", "sheet_tin", "chair", "bin_grey", "propane", "engine", "mower", "dish", "case")
            humps = ((-90, 0, 190, 118, 92), (110, 6, 170, 112, 116), (0, -10, 230, 120, 70))
            for k in range(150):
                a, far = rng.random() * 2 * pi, rng.random() ** 0.55
                dx, dy = cos(a) * far * (w / 2 - 20), sin(a) * far * (d / 2 - 14)
                z = max(rz * max(0, 1 - ((dx - hx) / rx) ** 2 - ((dy - hy) / ry) ** 2) ** 0.5 for hx, hy, rx, ry, rz in humps)
                put(rng.choice(stuff), x + dx, y + dy, max(0, z - 7), None, rng.choice((0, 0, 14, -16, 30, 62)), bump=False)
            world.box(x + 92, y - 2, 96, x + 97, y + 2, 176, OLDWOOD)
            board("dump", x + 94, y - 3, 164, 270, 100, 34)
            board("dump", x + 94, y + 3, 164, 90, 100, 34)

    # Lahey's still: a tin-roofed shack
    zone = next(z for z in L.ZONES if z.key == "still_zone").ground[0]
    gate = next(d for d in L.DOORS if d.n == 11)
    x1, y1, x2, y2 = zone
    for r in ((x1 - 8, y1 - 8, x2 + 8, y1), (x1 - 8, y2, x2 + 8, y2 + 8), (x2, y1, x2 + 8, y2), (x1 - 8, y1, x1, gate.y1), (x1 - 8, gate.y2, x1, y2)):
        world.box(r[0], r[1], 0, r[2], r[3], 128, "#6f5c48", PLANKS)
        solids.append([r[0], r[1], 0, r[2], r[3], 400])
    world.box(x1 - 8, gate.y1, 104, x1, gate.y2, 128, "#6f5c48", PLANKS).box(x1, y1, 0, x2, y2, 1.5, "#8f7a5e", PLANKS)
    world.slab(0, x1 - 22, x2 + 22, [(y1 - 24, 122), (y1 - 24, 127), ((y1 + y2) / 2, 184), (y2 + 24, 127), (y2 + 24, 122), ((y1 + y2) / 2, 178)], "#8a6f5c", RIBBED)
    for x in (x1 - 8, x2):
        world.slab(0, x, x + 8, [(y1 - 8, 127), ((y1 + y2) / 2, 178), (y2 + 8, 127)], "#6f5c48", PLANKS)
    cx, cy = x1 + 120, y1 + 90
    world.tube(cx, cy, 14, 66, 34, 34, "#b8733a", METAL, 18).ball(cx, cy, 66, 34, 34, 20, "#c98145", METAL).tube(cx, cy, 82, 104, 7, 5, "#b8733a", METAL)
    world.rod((cx, cy, 102), (cx + 84, cy + 4, 88), 4, "#b8733a").rod((cx + 84, cy + 4, 88), (cx + 88, cy + 4, 46), 4, "#b8733a").tube(cx + 88, cy + 4, 0, 46, 20, 20, OLDWOOD, PLANKS)
    world.box(cx - 40, cy - 40, 0, cx + 40, cy + 40, 14, "#7d7772", STONE)
    solids += [[cx - 40, cy - 40, 0, cx + 40, cy + 40, 90], [cx + 68, cy - 16, 0, cx + 108, cy + 24, 46]]
    for k in range(5):
        put("barrel_rust" if k % 2 else "barrel", x1 + 30 + 32 * k, y2 - 22, 0, 0)
    for k in range(26):
        put(rng.choice(("bottle", "bottle_clear", "rum", "bottle_green")), x2 - 14, y1 + 40 + k * 6.4, 52, 0)
    world.box(x2 - 24, y1 + 30, 48, x2, y1 + 212, 52, OLDWOOD, PLANKS)
    solids.append([x2 - 24, y1 + 30, 0, x2, y1 + 212, 56])

    # What is inside the trailers
    def fixed(x1, y1, z1, x2, y2, z2, colour, pattern=FLAT, stop=True):
        world.box(x1, y1, z1, x2, y2, z2, colour, pattern)
        if stop:
            solids.append([x1, y1, L.FLOOR, x2, y2, z2])

    f = L.FLOOR
    fixed(-440, 284, f, -290, 312, f + 36, "#cfc6b0")                                                    # Julian's kitchen
    world.box(-442, 282, f + 36, -288, 312, f + 38, "#6b4a35").tube(-336, 296, f + 38, f + 45, 2.6, 2.9, "#b4581c", GLOW, 10)
    fixed(-290, 276, f, -266, 312, f + 70, "#e4e2d8", METAL)
    put("couch", -770, 292, f, 0)
    put("tv", -560, 150, f + 20, 90, bump=False)
    fixed(-580, 138, f, -540, 164, f + 20, "#5a4632", PLANKS)
    fixed(-790, 140, f, -700, 158, f + 42, "#6b4a30", PLANKS)                                            # the bar
    for k in range(7):
        put(rng.choice(("rum", "bottle", "bottle_clear")), -782 + 12 * k, 148, f + 42, 0)
    put("chair_blue", -770, 188, f, 90)
    for n, (px, py) in enumerate(((-400, 160), (-470, 230), (-360, 240), (-300, 190), (-450, 180))):      # the mess
        put(("case", "bag", "chair", "bottle", "bottle_green")[n], px, py, f, None, (0, 0, 88, 88, 88)[n], bump=False)
    for px, py, name in ((-1196, -30, "case"), (-1170, -36, "case"), (-1190, 60, "tire"), (-1052, 296, "propane"), (-1052, 120, "ladder")):
        put(name, px, py, f, 0, bump=False)
    # J-Roc's studio: mattresses for soundproofing
    for px, wide in ((-300, 52), (-1010, 46)):
        pass
    for k in range(3):
        fixed(-760 + 78 * k, -1144, f + 2, -688 + 78 * k, -1132, f + 84, ("#c9b8a4", "#a9b7c9", "#c9a4a4")[k])
    fixed(-700, -996, f, -600, -968, f + 30, "#3b3029", PLANKS)
    for k in range(3):
        world.box(-694 + 32 * k, -986, f + 30, -668 + 32 * k, -972, f + 52, "#23262a").box(-692 + 32 * k, -987, f + 33, -670 + 32 * k, -986, f + 50, ("#4dabf7", "#69db7c", "#ffa94d")[k], GLOW)
    put("speaker", -742, -984, f, 270)
    put("speaker", -556, -984, f, 270)
    world.tube(-640, -1100, f, f + 52, 1.2, 1.2, "#8f979e", METAL, 6).ball(-640, -1100, f + 55, 3, 3, 4, "#26292c")
    board("onair", -640, -1131, f + 100, 90, 50, 16)
    world.box(-666, -1131.4, f + 91, -614, -1130.4, f + 109, "#26292c")
    put("couch_green", -330, -1118, f, 180)
    # Salon
    for k in range(3):
        px = -560 + 92 * k
        world.tube(px, 1010, f, f + 16, 3, 3, CHROME, METAL).box(px - 13, 998, f + 16, px + 13, 1024, f + 22, "#c96a86").box(px - 13, 1020, f + 22, px + 13, 1026, f + 46, "#c96a86")
        solids.append([px - 14, 996, f, px + 14, 1027, f + 44])
        world.box(px - 18, 968.6, f + 34, px + 18, 970, f + 80, "#9fc0cf", GLASS).box(px - 20, 968, f + 28, px + 20, 984, f + 31, WHITE)
    for k in range(2):
        px = -800 - 80 * k
        world.box(px - 14, 972, f, px + 14, 998, f + 20, "#b06a7c").tube(px, 984, f + 46, f + 66, 11, 9, "#e9ecef", METAL).box(px - 1.5, 970, f, px + 1.5, 973, f + 60, CHROME)
        solids.append([px - 14, 972, f, px + 14, 998, f + 66])
    # Supervisor's office
    fixed(-500, 1610, f, -400, 1640, f + 30, "#7a5a38", PLANKS)
    put("chair_green", -450, 1590, f, 90)
    for k in range(3):
        fixed(-740 + 26 * k, 1634, f, -716 + 26 * k, 1656, f + 52, "#8a9088", METAL)
    board("pins", -330, 1655, f + 62, 270, 90, 58)
    world.box(-1016, 1546, f + 34, -1010, 1590, f + 82, "#7f8a90", METAL).box(-1010, 1564, f + 48, -1002, 1572, f + 74, "#c92a2a")
    board("power", -1009.4, 1568, f + 94, 0, 44, 14)
    for k in range(9):
        put(rng.choice(("rum", "bottle", "rum")), -494 + 11 * k, 1626, f + 30, 0)
    for art, y in (("salon", 1056), ("office", 1568), ("roc", -1056)):                                    # signs on the roof edge
        world.box(-268, y - 80, 180, -264, y + 80, 214, "#5d4d3d", PLANKS)
        for dy in (-60, 60):
            world.rod((-266, y + dy, 172), (-266, y + dy, 200), 4, "#5d4d3d").rod((-300, y + dy, 176), (-268, y + dy, 202), 3, "#5d4d3d")
        board(art, -263.4, y, 197, 0, 156, 30)
    board("office", -640, 1470.6, 152, 270, 84, 15)

    # Signs outside
    sx, sy = -2406, 1010
    for dy in (-100, 100):
        world.tube(sx, sy + dy, 0, 128, 5, 5, OLDWOOD, PLANKS, 8)
    world.box(sx - 3, sy - 116, 44, sx + 3, sy + 116, 132, "#5f7f94", PLANKS)
    board("sign", sx + 3.6, sy, 88, 0, 232, 88)
    board("sign", sx - 3.6, sy, 88, 180, 232, 88)
    for k in range(15):
        py = sy - 112 + 16 * k
        world.slab(0, sx + 24, sx + 26, [(py - 5, 2), (py + 5, 2), (py + 5, 30), (py, 37), (py - 5, 30)], WHITE)
    for z in (9, 22):
        world.box(sx + 22, sy - 118, z, sx + 24, sy + 118, z + 4, WHITE)
    solids.append([sx - 6, sy - 118, 0, sx + 27, sy + 118, 132])
    label("Way out", -2420, 700, 120)
    board("sam", -1534.6, 60, 122, 0, 130, 26)
    board("farm", -1408, -314, 66, 90, 130, 46)
    board("farm", -1408, -318, 66, 270, 130, 46)
    for dx in (-60, 60):
        world.box(-1410 + dx, -318, 0, -1406 + dx, -314, 90, OLDWOOD)
        solids.append([-1412 + dx, -320, 0, -1404 + dx, -312, 90])
    for b in ("For rent", "For rent too"):
        board("forrent", (trailers[b].x1 + trailers[b].x2) / 2, trailers[b].y2 + 3.4, 66, 90, 70, 26)

    # Perk machines, the box and Pack-a-Punch
    tint = {"Quick Revive": "#1c7ed6", "Double Tap": "#e8a317", "Stamin-Up": "#d9b310", "Mule Kick": "#2f9e44", "Speed Cola": "#37b24d", "Juggernog": "#c92a2a"}
    for i in L.ITEMS:
        c, s = round(cos(radians(i.yaw))), round(sin(radians(i.yaw)))
        half = lambda deep, wide: (deep if c else wide, wide if c else deep)
        base = L.FLOOR if (i.x, i.y) == (-1176, 284) else 0
        if i.kind == "perk":
            a, b = half(17, 21)
            world.box(i.x - a, i.y - b, 0, i.x + a, i.y + b, 86, tint[i.name], METAL).box(i.x - a - 1, i.y - b - 1, 0, i.x + a + 1, i.y + b + 1, 5, DARK)
            board("perk:" + i.name, i.x + c * (a + 0.8), i.y + s * (b + 0.8), 47, i.yaw, 38, 74)
            solids.append([i.x - a, i.y - b, 0, i.x + a, i.y + b, 86])
            label(i.name, i.x, i.y, 108, 24, "#b2f2bb")
        elif i.kind == "box":
            a, b = half(18, 44)
            if base:
                a, b = 26, 18
            world.box(i.x - a, i.y - b, base, i.x + a, i.y + b, base + 32, "#7a5532", PLANKS).box(i.x - a - 1, i.y - b - 1, base + 26, i.x + a + 1, i.y + b + 1, base + 34, "#5d3f24", PLANKS)
            board("box", i.x + c * (a + 1.4) if not base else i.x, i.y + s * (b + 1.4), base + 15, i.yaw, 2 * max(a, b) - 8, 20)
            solids.append([i.x - a, i.y - b, base, i.x + a, i.y + b, base + 34])
            label("Mystery box", i.x, i.y, base + 60, 24, "#ffe066")
        elif i.kind == "pap":
            world.box(i.x - 24, i.y - 46, 0, i.x + 24, i.y + 46, 44, "#4a5560", METAL).box(i.x - 18, i.y - 38, 44, i.x + 18, i.y + 38, 80, "#5f4b8b", METAL).wheel(0, i.x - 22, i.y - 26, 62, 13, 5, "#c9a24a", METAL).wheel(
                0, i.x - 22, i.y + 26, 62, 13, 5, "#c9a24a", METAL)
            board("pap", i.x - 25, i.y, 26, 180, 84, 26)
            solids.append([i.x - 24, i.y - 46, 0, i.x + 24, i.y + 46, 80])
            label("Pack-a-Punch", i.x, i.y, 104, 26, "#d0bfff")
        elif i.kind == "power":
            label("Power switch", i.x + 20, i.y, L.FLOOR + 84, 22, "#ffe066")
    for x, y, yaw in ((-560, 126.6, 270), (256 - 0.6, -864, 180), (-2113, 1144, 180), (-1984, -606.6, 90), (-254.6, 1012, 0), (1025.4, 1500, 180)):
        if (x, y) != (1025.4, 1500):
            board("chalk", x, y, 66, yaw, 74, 26)

    # Edges of the map: a fence, hedge or wall wherever ground meets nothing
    CELL = 64
    ground, taken = {}, set()
    for z in L.ZONES:
        for x1, y1, x2, y2 in z.ground:
            for i in range(x1 // CELL, x2 // CELL):
                for j in range(y1 // CELL, y2 // CELL):
                    ground[(i, j)] = z.key
    for d in L.DOORS:
        for i in range(d.x1 // CELL, d.x2 // CELL):
            for j in range(d.y1 // CELL, d.y2 // CELL):
                ground[(i, j)] = "door"
    for b in L.TRAILERS:
        for i in range(b.x1 // CELL, b.x2 // CELL):
            for j in range(b.y1 // CELL, b.y2 // CELL):
                taken.add((i, j))
    closed = {(i + a, j + b) for (i, j) in ground for a in range(-2, 3) for b in range(-2, 3)} - set(ground) - taken
    left = set(closed)
    while left:
        i, j = min(left, key=lambda c: (c[1], c[0]))
        w = 1
        while (i + w, j) in left:
            w += 1
        h = 1
        while all((i + a, j + h) in left for a in range(w)):
            h += 1
        left -= {(i + a, j + b) for a in range(w) for b in range(h)}
        solids.append([i * CELL, j * CELL, 0, (i + w) * CELL, (j + h) * CELL, 400])

    edges = {}
    for (i, j), key in ground.items():
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) in closed:
                line = (di, dj, i if di else j, "row_zone" if key == "door" else key)
                edges.setdefault(line, []).append(j if di else i)
    runs = []
    for (di, dj, at, key), cells in edges.items():
        cells.sort()
        start = prev = cells[0]
        for c in cells[1:] + [None]:
            if c is None or c != prev + 1:
                fixed_at = (at + (1 if di + dj > 0 else 0)) * CELL
                a, b = start * CELL, (prev + 1) * CELL
                runs.append((key, di, dj, (fixed_at, a, fixed_at, b) if di else (a, fixed_at, b, fixed_at)))
                start = c
            prev = c

    def fence(kind, x1, y1, x2, y2, ox, oy):
        """ox, oy point off the map."""
        length = max(x2 - x1, y2 - y1)
        ux, uy = (1, 0) if x2 > x1 else (0, 1)
        spot = lambda t, out=0.0: (x1 + ux * t + ox * out, y1 + uy * t + oy * out)

        def bar(t1, t2, o1, o2, z1, z2, colour, pattern=FLAT):
            (a, b), (c, d) = spot(t1, o1), spot(t2, o2)
            world.box(min(a, c), min(b, d), z1, max(a, c), max(b, d), z2, colour, pattern)

        if kind == "wood":
            t = 0
            tone = rng.choice(("#8a7a66", "#93826c", "#7f7060", "#9a7b57"))
            while t < length - 1:
                if rng.random() > 0.035:
                    bar(t, min(length, t + 9.4), 2, 4, 1, 82 + rng.random() * 9, rng.choice((tone, tone, "#a08c70", "#857560")), PLANKS)
                t += 10
            for z in (18, 64):
                bar(0, length, 4, 7, z, z + 5, "#6f6152")
            for k in range(int(length // 96) + 1):
                bar(min(length - 5, 96 * k), min(length, 96 * k + 5), 4, 9, 0, 88, "#6f6152")
        elif kind == "chain":
            for k in range(int(length // 128) + 1):
                x, y = spot(min(length - 2, 128 * k), 3)
                world.tube(x, y, 0, 74, 2, 2, "#9aa3aa", METAL, 7)
            a, b = spot(0, 3), spot(length, 3)
            for z in (4, 72):
                world.rod((*a, z), (*b, z), 1.6, "#9aa3aa")
            n = int(length // 13)
            for k in range(-5, n):
                t1, t2 = 13 * k, 13 * k + 68
                p, q = max(0, t1), min(length, t2)
                if q > p:
                    for up in (0, 1):
                        z = lambda t: 4 + (t - t1 if not up else t2 - t)
                        world.rod((*spot(p, 3), z(p)), (*spot(q, 3), z(q)), 0.45, "#aab3ba")
        elif kind == "tin":
            t = 0
            while t < length - 1:
                w = min(length - t, rng.randrange(30, 54))
                bar(t, t + w, 2 + rng.random() * 2, 5, 0, rng.randrange(76, 108), rng.choice(("#8f979e", "#7a5a45", "#9aa3aa", "#6d7a82", "#8a4a30", "#5f7a6a")), rng.choice((RIBBED, RIBBED, RUSTY)))
                t += w
            bar(0, length, 5, 9, 40, 46, "#5b4a3a")
        elif kind == "hedge":
            t = 0
            while t < length:
                x, y = spot(t + rng.random() * 14, 26 + rng.random() * 30)
                r = 30 + rng.random() * 26
                world.ball(x, y, r * 0.62, r, r, r * (0.9 + rng.random() * 0.5), rng.choice(("#4c7f35", "#5a8f3f", "#43712f", "#668f48")), LEAVES)
                t += 34
        elif kind == "rail":
            for k in range(int(length // 88) + 1):
                bar(min(length - 5, 88 * k), min(length, 88 * k + 5), 2, 7, 0, 46, WHITE)
            for z in (14, 32):
                bar(0, length, 3, 6, z, z + 6, WHITE)
        elif kind == "shore":
            t = 0
            while t < length:
                x, y = spot(t, 6 + rng.random() * 26)
                r = 9 + rng.random() * 17
                world.ball(x, y, -3, r * 1.2, r, r * 0.8, rng.choice(("#8d9296", "#7b8084", "#a09a90", "#6f7478")), STONE)
                if rng.random() < 0.3:
                    for q in range(7):
                        a, b = x + rng.randrange(-14, 14), y + rng.randrange(-14, 14)
                        world.rod((a, b, -8), (a + rng.randrange(-6, 6), b + rng.randrange(-6, 6), 26 + rng.randrange(20)), 0.9, "#6f8f45")
                t += 17 + rng.random() * 12
        elif kind == "dock":
            for k in range(int(length // 84) + 1):
                x, y = spot(min(length - 4, 84 * k + 4), 5)
                world.tube(x, y, -40, 30, 5, 5, "#6b5a48", PLANKS, 8)

    for key, di, dj, (x1, y1, x2, y2) in runs:
        lake = di > 0 and x1 >= 1472
        lake = lake or (dj and min(x1, x2) >= 1472)
        if key == "docks_zone" and min(x1, x2) >= 1728 and 1344 <= min(y1, y2) and max(y1, y2) <= 1472:
            kind = "dock"
        elif key == "still_zone":
            continue
        elif lake:
            kind = "shore"
        else:
            kind = {"start_zone": "wood", "row_zone": "wood", "gate_zone": "rail" if di < 0 else "chain", "field_zone": "hedge", "office_zone": "wood" if y1 < 1800 else "hedge",
                    "docks_zone": "wood", "dump_zone": "tin"}[key]
        fence(kind, x1, y1, x2, y2, di, dj)
    # Dock boards
    for k in range(43):
        world.box(1724 + 12 * k, 1342, 0, 1735 + 12 * k, 1474, 5, rng.choice(("#8f7a60", "#9c8769", "#85725a")), PLANKS_Y)
    # The gate Mr. Lahey found with his car
    for y1, y2, lean in ((520, 590, 0), (706, 770, 0)):
        for k in range(8):
            y = y1 + (y2 - y1) * k / 7
            world.rod((-2436 - lean, y, 2), (-2436, y, 62), 2.2, "#c9ced2")
        for z in (6, 34, 62):
            world.rod((-2436, y1, z), (-2436, y2, z), 2.6, "#c9ced2")
    world.rod((-2442, 598, 60), (-2476, 646, 34), 3, "#c9ced2").rod((-2438, 700, 62), (-2470, 660, 24), 3, "#c9ced2")

    # Trees: woods to the west, a few in the back yards, and a line around the horizon
    trees = []
    blocked = [b[1:5] for b in L.TRAILERS] + [r for z in L.ZONES for r in z.ground] + [d[4:8] for d in L.DOORS] + [(-3300, 380, -2400, 900), (-3260, -9000, -2760, 9000)]
    blocked.append((1400, -9000, 9000, 9000))
    clear = lambda x, y, m: all(not (a - m < x < c + m and b - m < y < d + m) for a, b, c, d in blocked)
    tries = 0
    while len(trees) < 150 and tries < 9000:
        tries += 1
        x, y = rng.randrange(-4300, 1440), rng.randrange(-3900, 3500)
        if clear(x, y, 70) and all((x - a) ** 2 + (y - b) ** 2 > 120 ** 2 for a, b, *_ in trees):
            trees.append((x, y, rng.choice(("maple", "maple", "birch", "spruce")), 0.75 + rng.random() * 0.6))
    for k in range(120):
        t = k / 120
        trees.append((5200 + rng.randrange(-300, 500), -5200 + 10400 * t, rng.choice(("far", "spruce")), 1.5 + rng.random()))
    for k in range(70):
        a = pi * 0.5 + pi * k / 70
        trees.append((5600 * cos(a) - 300 + rng.randrange(-200, 200), 5200 * sin(a) + rng.randrange(-200, 200), "far", 1.6 + rng.random()))
    greens = ("#4f8a37", "#5b963f", "#477f33", "#6a9e49", "#3f7430")
    for name, trunk in (("maple", "#5a4635"), ("birch", "#e2ded2")):
        m = model(name)
        m.tube(0, 0, 0, 175, 10 if name == "maple" else 7, 6, trunk, PLANKS if name == "maple" else FLAT, 8)
        m.rod((0, 0, 110), (46, 18, 190), 7, trunk).rod((0, 0, 125), (-42, -20, 195), 6, trunk)
        for k in range(7):
            a = k * 2.4
            far = 0 if k == 0 else 52
            m.ball(far * cos(a), far * sin(a), 215 + (k % 3) * 34, 78 - k * 3, 74, 58, greens[k % 5] if name == "maple" else ("#7fae52", "#8bb95c", "#74a349")[k % 3], LEAVES)
    m = model("far")
    for k in range(3):
        m.ball((k - 1) * 90, (k % 2) * 40, 95 + 22 * (k == 1), 105, 85, 100 + 24 * (k == 1), ("#4a7a3a", "#527f41", "#437036")[k], LEAVES)
    m = model("spruce")
    m.tube(0, 0, 0, 60, 8, 7, "#4d3b2b", PLANKS, 7)
    for k in range(6):
        m.tube(0, 0, 40 + 46 * k, 122 + 46 * k, 82 - 12.5 * k, 8 - k, ("#2f5a34", "#35633a", "#2b5330")[k % 3], LEAVES, 9)
    for x, y, name, size in trees:
        put(name, x, y, -4, None, size=round(size, 2))

    # Power poles and wires
    poles = [(240, y) for y in (1712, 1184, 672, 160, -352, -864, -1376)] + [(240, -1836)]
    m = model("pole")
    m.tube(0, 0, 0, 430, 8, 5.5, "#6b5a48", PLANKS, 9).box(-52, -3.5, 392, 52, 3.5, 400, "#5d4d3d")
    for x in (-46, -16, 16, 46):
        m.tube(x, 0, 400, 409, 2.4, 1.6, "#7f9c86", FLAT, 6)
    model("transformer").tube(0, 0, 0, 38, 11, 11, "#8d969e", METAL).tube(0, 0, 38, 42, 6, 4, "#8d969e", METAL)
    road = [(-300, 862), (-860, 862), (-1304, 800), (-2180, 800)]
    for n, (x, y) in enumerate(poles):
        put("pole", x, y, 0, 0)
        solids.append([x - 8, y - 8, 0, x + 8, y + 8, 400])
        if n % 3 == 1:
            put("transformer", x - 17, y, 318, 0)
    for x, y in road[1:]:
        put("pole", x, y, 0, 90)
        solids.append([x - 8, y - 8, 0, x + 8, y + 8, 400])
    for (x, y), (u, v) in zip(poles, poles[1:]):
        for dx in (-46, -16, 16, 46):
            world.rod((x + dx, y, 409), (u + dx, v, 409), 0.9, "#23262a", 26)
    for (x, y), (u, v) in zip(road[1:], road[2:]):
        for dy in (-46, -16, 16, 46):
            world.rod((x, y + dy, 409), (u, v + dy, 409), 0.9, "#23262a", 34)
    for dy in (-46, 16):
        world.rod((240, 672, 409), (-860, 862 + dy, 409), 0.9, "#23262a", 44)
    for b in L.TRAILERS:
        if b.y2 - b.y1 < b.x2 - b.x1 and b.name != "Julian's addition":
            x, y = min(poles, key=lambda q: abs(q[1] - (b.y1 + b.y2) / 2))
            world.rod((x, y, 372), (b.x1 + 40 if b.x1 > 0 else b.x2 - 40, (b.y1 + b.y2) / 2, 176), 1, "#23262a", 22)

    # Junk, placed by hand against the edges so it never blocks a loop
    for name, x, y, yaw in (
            # Julian's
            ("barbecue", -1000, -40, 0), ("propane", -860, 108, 0), ("chair", -1180, -110, 40), ("chair_green", -1140, -96, 80), ("cooler", -1168, -78, 20),
            ("bin", -284, 100, 180), ("bin_grey", -312, 104, 175), ("tire", -380, -330, 0), ("tire", -392, -352, 0), ("case", -1150, -128, 15), ("bag", -330, 108, 0),
            ("flamingo", -300, -362, 30), ("flamingo", -340, -352, 200), ("gnome", -244, -350, 60), ("mower", -700, -352, 20), ("barrel_rust", -1190, -350, 0),
            ("washer", 288, 548, 180), ("couch_green", 420, 284, 180), ("tv", 344, 284, 90), ("pool", 560, 420, 0), ("bike", 610, 300, 80), ("chair_blue", 500, 330, 120),
            ("stick", -760, 610, 20), ("stick", -640, 700, 200), ("ball", -700, 650, 0), ("cone", -236, 850 - 30, 0), ("cone", 200, 800, 0), ("bin", 232, 470, 180), ("bag_green", 230, 440, 0),
            ("cooler", -1180, 474, 90), ("chair", -1184, 520, 0), ("tire_up", -276, 470, 90),
            # Trailer Row
            ("bin", 232, -1300, 180), ("bag", 236, -1330, 0), ("bag", 228, -1352, 0), ("bin_grey", -236, -520, 0), ("cone", -230, -470, 0), ("barbecue", 690, -478, 0), ("chair", 470, -500, 300), ("chair", 660, -520, 220),
            ("tire", 900, -1000, 0), ("tire", 912, -1024, 0), ("tire", 904, -1010, 9), ("engine", 440, -984, 20), ("barrel", 480, -1254, 0), ("barrel_rust", 510, -1258, 0), ("pallet", 760, -1250, 10),
            ("couch_green", 1440, -330, 90), ("chair_blue", 1430, -430, 200), ("cooler", 1448, -470, 80), ("chair_green", 1430, 40, 190), ("chair", 1436, 90, 170), ("case", 1440, 66, 20),
            ("bike", 1052, -760, 10), ("lumber", 900, -1764, 0), ("washer", 1000, -1500, 90), ("propane", 300, -1500, 0), ("propane", 320, -1504, 0), ("pool", 800, -30, 0), ("chair", 900, 20, 250), ("flamingo", 990, 30, 200),
            ("gnome", 700, 34, 280), ("bin", -1000, -672, 90), ("mower", -560, -668, 170), ("barrel_green", -1240, -700, 0), ("washer", -1050, -1440, 0), ("fridge", -1250, -1200, 0), ("bag", -1240, -1240, 0), ("bag", -1252, -1262, 0),
            ("tire", -360, -1420, 0), ("tire", -340, -1440, 0), ("bike", -300, -1440, 15), ("speaker", -1000, -1176, 270), ("case", -330, -1186, 0), ("case", -350, -1182, 40), ("bin_grey", -236, -1500, 0), ("bag", -232, -1530, 0),
            # Front Gate
            ("bin", -1300, 1260, 180), ("bin_grey", -1300, 1230, 180), ("bag", -1306, 1204, 0), ("cone", -2200, 560, 0), ("cone", -2180, 760, 0), ("cone", -2250, 540, 0), ("chair", -1480, 1420, 100), ("chair_blue", -1560, 1430, 60),
            ("propane", -1690, 1244, 0), ("propane", -1712, 1246, 0), ("case", -1740, 1242, 10), ("cooler", -2060, 1246, 5), ("pallet", -2380, 1090, 90), ("tire", -2400, 1010, 0), ("washer", -2404, 480, 0), ("cart", -1330, 480, 30), ("bike", -2100, 1440, 5),
            # Bubbles' Field
            ("gokart", -2386, -1200, 280), ("tarp", -2392, -700, 80), ("barrel", -2150, -588, 0), ("barrel_rust", -2120, -586, 0), ("cart", -1384, -1530, 60), ("cart", -2396, -560, 100), ("washer", -2084, -588, 90), ("propane", -2050, -592, 0),
            ("tire", -1420, -1160, 0), ("tire", -1400, -1140, 0), ("barrel_green", -1510, -290, 0), ("barrel_green", -1500, -250, 0), ("bag", -1520, 60, 0), ("mower", -2380, -1240, 300), ("chair", -2384, -900, 0), ("chair_green", -2384, -860, 20), ("cooler", -2390, -940, 90),
            ("bike", -1300, 250, 95), ("bin", -1300, 330, 180),
            # Supervisor's Office
            ("chair_green", -760, 1440, 280), ("cooler", -800, 1448, 0), ("flamingo", -300, 1440, 200), ("gnome", -330, 1448, 250), ("bin", -1188, 1190, 0), ("bin_grey", -1188, 1220, 0), ("cone", -230, 1500, 0), ("cone", -230, 1440, 0),
            ("barbecue", -700, 1700, 0), ("bag", -1190, 1690, 0), ("bag_green", -1184, 1716, 0), ("washer", -480, 1690, 270), ("couch", -330, 1690, 0), ("tire", -1180, 2000, 0), ("fridge", -1186, 2100, 0), ("lumber", -900, 2400, 0), ("mower", 700, 1890, 190), ("cart", 640, 2390, 20), ("bike", 210, 1300, 85),
            ("bin", 232, 1230, 180), ("flamingo", 230, 1130, 170), ("flamingo", 232, 1160, 190),
            # The Docks
            ("chair", 1692, 960, 190), ("chair_blue", 1692, 1024, 170), ("cooler", 1700, 992, 90), ("barbecue", 680, 1060, 0), ("tire", 700, 800, 0), ("barrel", 990, 1310, 0), ("propane", 960, 1306, 0), ("pallet", 400, 1310, 0), ("bin", 350, 1570, 0), ("stick", 1980, 1452, 170), ("cooler", 1900, 1450, 0),
            ("case", 1880, 1366, 10), ("tire_up", 1052, 1600, 0), ("rowboat", 1290, 1784, 90),
            # The Dump
            ("fridge", -2020, -2100, 0), ("fridge", -2020, -2140, 0), ("washer", -2016, -2180, 0), ("washer", -2016, -2214, 0), ("couch", -1700, -2850, 180), ("couch_green", -1590, -2850, 180), ("tv", -1510, -2852, 90), ("barrel_rust", -1180, -1884, 0), ("barrel", -1150, -1880, 0), ("barrel_rust", -1120, -1886, 0), ("engine", -1060, -1884, 0),
            ("cart", -900, -1890, 10), ("cart", -850, -1884, 340), ("bin", 480, -1886, 270), ("bin_grey", 510, -1884, 270), ("bag", 540, -1884, 0), ("bag", 560, -1890, 0), ("bag_green", 582, -1882, 0), ("camper", 560, -2830, 0), ("pallet", 300, -2850, 0), ("pallet", 304, -2850, 0), ("tire_up", 990, -2100, 0), ("mower", -760, -2850, 90),
            ("wheelchair", 604, -2330, 20), ("chair", 600, -2424, 330), ("case", 596, -2388, 0), ("barbecue", 604, -2500, 90), ("dish", 300, -2490, 0)):
        if name == "rowboat":
            put(name, x, y, 0, yaw, bump=False)
            solids.append([x - 44, y - 112, 0, x + 44, y + 72, 26])
        elif name == "camper":
            put(name, x, y, 0, yaw)
            solids.append([x - 110, y - 46, 0, x + 110, y + 46, 96])
        elif name == "lumber":
            put(name, x, y, 0, yaw)
            solids.append([x - 88, y - 28, 0, x + 88, y + 28, 27])
        elif name == "dish":
            put(name, x, y, 6, 200, 40)
        else:
            put(name, x, y, yaw=yaw)
    for k in range(9):                                                            # tyre piles at the Dump
        for z in range(4 - k % 3):
            put("tire", -1980 + 34 * (k % 3), -2700 + 36 * (k // 3), 9 * z, 0)
    solids.append([-2000, -2720, 0, -1890, -2610, 27])
    for k in range(40):                                                           # the old headstones
        put("headstone", -300 + 13 * (k % 20), -2862 + 20 * (k // 20), 0, 90 if k % 7 else 78, rng.choice((0, 0, 0, 6, -7)))
    solids.append([-312, -2880, 0, -30, -2828, 32])
    for k in range(6):                                                            # footprints walking away from the wheelchair
        world.ball(640 + 22 * k, -2320 + 10 * k + 5 * (k % 2), 0, 5, 2.4, 0.7, "#6d6152")
    for x, y, yaw in ((-1090, -70, 0), (1290, -1760, 0), (690, 1066, 0), (-520, 1880, 90)):
        pass
    put("clothesline", -1000, -350, 0, 0)
    solids += [[-1124, -354, 0, -1116, -346, 78], [-884, -354, 0, -876, -346, 78]]
    put("clothesline", 1250, 1500, 0, 90)
    solids += [[1246, 1376, 0, 1254, 1384, 78], [1246, 1616, 0, 1254, 1624, 78]]
    put("clothesline", 900, 180 - 260, 0, 90)
    solids += [[896, -204, 0, 904, -196, 78], [896, 36, 0, 904, 44, 78]]
    for x, y, yaw, tilt, name in ((-1010, -650, 90, 12, "sheet"), (-960, -652, 90, 14, "sheet"), (300, -460, 90, 12, "ladder"), (980, -974, 270, 12, "sheet_tin"), (-700, 126 - 600 - 170, 90, 10, "ladder"), (420, 1286, 270, 12, "ladder"), (-1532, -120, 180, 12, "sheet")):
        put(name, x, y, 0, yaw, tilt)
    for b in L.TRAILERS:                                                          # dishes on roofs
        if b.kind == "closed" and STYLE[b.name].get("dish"):
            put("dish", b.x1 + 70 if b.x1 > 0 else b.x2 - 70, (b.y1 + b.y2) / 2 + 60, 182, 215, 48)
    # Stoops for closed trailers that face somewhere you can walk
    for x, y, yaw in ((738, -465, 0), (738, -977, 0), (738, -751, 180), (738, -1263, 180), (-540, -657, 0), (-738, -1455, 180), (738, 1297, 180), (738, 1583, 0), (738, 559, 0), (-1519, 164, 270)):
        put("stoop", x, y, 0, yaw)

    # Bubbles' kitties, their bowls, and Ricky's crop
    for k, name in enumerate(("cat_orange", "cat_grey", "cat_black", "cat_orange", "cat_black", "cat_grey")):
        put(name, -2150 + 40 * k, -834 - 22 * (k % 3), 16, 40 * k + 200)
    for k in range(9):
        put(("bowl_red", "bowl_blue", "bowl_yellow", "bowl_green")[k % 4], -2164 + 13 * k, -808, 16, 0)
    put("cat_grey", -2040, -700, 114, 250)
    put("cat_orange", -480, -144, 61, 120)
    for i in range(9):
        for j in range(4):
            put("plant", -2090 + 48 * i + rng.randrange(-6, 6), -352 - 40 * j + rng.randrange(-5, 5), 0, None, size=round(0.7 + rng.random() * 1.1, 2))
    put("barrel_green", -1700, -336, 0, 0)

    # Small litter everywhere, away from the middle of the paths
    litter = ("bottle", "bottle", "bottle_green", "bottle_clear", "case", "tire", "bottle")
    for z in L.ZONES:
        for x1, y1, x2, y2 in z.ground:
            for k in range(int((x2 - x1 + y2 - y1) // 110)):
                side = rng.randrange(4)
                x = x1 + rng.random() * (x2 - x1) if side < 2 else (x1 + 8 + rng.random() * 34 if side == 2 else x2 - 8 - rng.random() * 34)
                y = y1 + rng.random() * (y2 - y1) if side > 1 else (y1 + 8 + rng.random() * 34 if side == 0 else y2 - 8 - rng.random() * 34)
                if z.key != "still_zone" and x < 1720:
                    name = rng.choice(litter)
                    put(name, x, y, 1.5 if name.startswith("bottle") else 0, None, 88 if name.startswith("bottle") else 0)

    # Doors: junk across the way, with a number
    doors = []
    names = {z.key: z.name for z in L.ZONES}
    for d in L.DOORS:
        m, long_x = Shapes(), d.x2 - d.x1 > d.y2 - d.y1
        n, cx, cy = max(d.x2 - d.x1, d.y2 - d.y1), (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2
        a = n / 2
        parts = []
        if d.n == 11:
            m.box(-a, -4, 0, a, 4, 104, "#5d4a36", PLANKS).box(-a, -6, 46, a, -4, 56, "#8f979e", METAL).box(-a, 4, 46, a, 6, 56, "#8f979e", METAL)
        else:
            t = -a
            while t < a - 8:
                w = min(a - t, rng.randrange(34, 62))
                m.box(t, -3 + rng.randrange(-3, 3), 0, t + w, 3, rng.randrange(52, 86), rng.choice((PLY, "#8a7a66", "#9aa3aa", "#7a5a45", "#5f7a6a")), rng.choice((PLYWOOD, PLANKS, RIBBED)))
                t += w
            m.box(-a, -7, 40, a, -4, 50, "#e8590c", CHECK).box(-a, 4, 40, a, 7, 50, "#e8590c", CHECK)
            for k in range(int(n // 44)):
                parts.append([rng.choice(("couch", "fridge", "washer", "tire_up", "barrel_rust", "bin_grey", "cart", "bag", "tv", "pallet", "tire", "chair")), -a + 26 + 44 * k + rng.randrange(-6, 6), rng.choice((-17, 17)), 0, rng.randrange(360), rng.choice((0, 0, 0, 14)), 1])
        doors.append({"n": d.n, "cost": d.cost, "to": [names[d.a], names[d.b]], "zones": [d.a, d.b], "rect": [d.x1, d.y1, d.x2, d.y2], "at": [cx, cy, 0 if long_x else 90],
                      "shapes": m, "parts": parts, "solid": [d.x1, d.y1, 0, d.x2, d.y2, 400]})

    spawns = []
    for key, spots in L.SPAWNS.items():
        for s in spots:
            spot = {"n": s.name, "x": s.x, "y": s.y, "zone": key}
            if s.how == "window":
                x1, y1, x2, y2 = L.WINDOWS[s.name]
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                out, inn = ((mx, my + 44), (mx, my - 40)) if s.name == "A1" else ((mx - 36, my), (mx + 40, my))
                spot["path"] = [[*out, 0], [mx, my, L.FLOOR + 32], [*inn, L.FLOOR]]
            spawns.append(spot)

    for z in L.ZONES:
        x, y = L.home_of(z.key)
        spot = {"start_zone": (0, 420), "row_zone": (0, -1000), "gate_zone": (-1700, 760), "field_zone": (-1800, -1150), "office_zone": (0, 1650), "docks_zone": (1400, 560), "dump_zone": (-416, -2080), "still_zone": (1280, -2300)}[z.key]
        label(z.name, *spot, 250, 64, "#ffffff")
    for b in L.TRAILERS:
        if b.name in ("Julian's addition", "For rent", "For rent too"):
            continue
        tall = b.y2 - b.y1 > b.x2 - b.x1
        x, y = ((b.x1 + b.x2) / 2, b.y2 - 60) if tall else (b.x1 + 60 if b.x1 > 0 else b.x2 - 60, (b.y1 + b.y2) / 2)
        label({"Julian's": "Julian's trailer", "J-Roc's": "J-Roc's studio", "Lucy and Sarah's": "Lucy and Sarah's salon"}.get(b.name, b.name), x, y, 214, 32, "#ffe8b0" if b.kind == "open" else "#e9ecef")

    areas = [[b.name + (" trailer" if b.name == "Julian's" else ""), *b[1:5]] for b in L.TRAILERS if b.kind == "open"]
    areas += [["Julian's deck", *deck[1:5]], ["Driveway", -736, -192, -192, 128]]
    areas += [[z.name, *r] for z in L.ZONES for r in z.ground]
    plan = [[*r, z.colour] for z in L.ZONES for r in z.ground]
    plan += [[*b[1:5], {"open": "#f0a93c", "closed": "#5c6b7a", "burned": "#2b2725"}[b.kind]] for b in L.TRAILERS]
    plan += [[*b[1:5], "#4a4038"] for b in L.PROPS if b.kind not in ("table", "net")]

    # Where the ground is gravel, where it is worn, and where the formula has been
    gravel = [["line", 300, [[0, 2180], [6, 1500], [-10, 900], [4, 300], [-6, -500], [8, -1200], [0, -1830]]],
              ["line", 250, [[-3300, 640], [-2300, 642], [-1500, 634], [-700, 644], [-60, 640]]],
              ["line", 270, [[-690, -34], [-200, -30]]], ["line", 250, [[-320, 1930], [320, 1930], [345, 2160], [320, 2400], [-320, 2400], [-345, 2160], [-320, 1930]]],
              ["line", 620, [[-1720, -2360], [-900, -2380], [0, -2370], [680, -2370]]], ["line", 330, [[-1728, -1830], [-1728, -2200]]],
              ["line", 300, [[-2220, 1112], [-1500, 1112]]], ["line", 220, [[-1700, 860], [-1700, 700]]], ["line", 170, [[-600, 1300], [-160, 1310]]],
              ["line", 90, [[-1408, 420], [-1400, -200], [-1500, -620], [-1700, -1240], [-1728, -1800]]], ["line", 80, [[1240, -1700], [1250, -700], [1240, 100], [1200, 900], [1280, 1500]]],
              ["line", 90, [[80, -608], [1150, -600]]], ["line", 90, [[80, -1120], [1150, -1150]]], ["line", 90, [[-80, -780], [-1150, -780], [-1160, -1300], [-80, -1310]]], ["line", 90, [[320, 1440], [1100, 1440]]]]
    worn = [[b.x1 + (b.x2 - b.x1) / 2, b.y1 - 40 if b.kind != "s" else b.y2 + 40, 90] for b in L.STEPS] + [[-2048, -970, 170], [-1880, 940, 190], [-780, 640, 260], [448, 460, 120], [384, -300 - 280, 80], [-330, 1312, 120]]
    puddles = [[70, 1180, 60], [-50, 220, 46], [60, -760, 64], [-40, -1500, 70], [-1960, 680, 54], [-880, 600, 40], [-940, -2060, 90], [200, -2700, 80], [760, -2160, 70], [-60, 1980, 50]]
    lush = [[s.x, s.y, 78] for spots in L.SPAWNS.values() for s in spots if s.how == "ground"] + [[-1900, -420, 420], [-1560, -260, 160]]
    out = {"models": MODELS, "world": world, "place": place, "solids": [[round(v, 1) for v in s] for s in solids], "boards": boards, "labels": labels, "doors": doors, "spawns": spawns,
           "start": [L.STARTS[0].x, L.STARTS[0].y], "areas": areas, "plan": plan, "gravel": gravel, "worn": worn, "puddles": puddles, "lush": lush,
           "inside": [b[1:5] for b in L.TRAILERS if b.kind == "open"] + [[1080, -2696, 1480, -2232]],
           "grass": [[*r, z.key] for z in L.ZONES for r in z.ground if z.key != "still_zone"],
           "covered": [b[1:5] for b in L.TRAILERS] + [b[1:5] for b in L.STEPS + L.RAISED] + [b[1:5] for b in L.PROPS],
           "jumps": [[z.name, *L.home_of(z.key)] for z in L.ZONES],
           "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP],
           "routes": [[r.key, r.name, bool(r.closed), r.points] for r in L.ROUTES]}
    check_junk(out["solids"])
    return out


def check_junk(solids):
    """Junk must never pinch a training loop."""
    grid = L.walk_grid([d.n for d in L.DOORS])
    for x1, y1, z1, x2, y2, z2 in solids:
        thin = x2 - x1 < 40 and y2 - y1 < 40                       # power poles count too, however tall
        if z1 < 40 and z2 > 18 and (z2 < 170 or thin):
            for j in range(max(0, int((y1 - L.GY) // L.STEP)), min(L.GH, int((y2 - L.GY) // L.STEP) + 1)):
                for i in range(max(0, int((x1 - L.GX) // L.STEP)), min(L.GW, int((x2 - L.GX) // L.STEP) + 1)):
                    x, y = L.GX + i * L.STEP + 4, L.GY + j * L.STEP + 4
                    indoors = any(b.kind == "open" and b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2 for b in L.TRAILERS)
                    if not indoors and not any(b.x1 <= x <= b.x2 and b.y1 <= y <= b.y2 for b in L.STEPS + L.RAISED):
                        grid[j][i] = 0
    bad = [f"Something is on top of zombie spawn {s.name}" for spots in L.SPAWNS.values() for s in spots if s.how == "ground" and L.clear_width(grid, s.x, s.y) < 48]
    for r in L.ROUTES:
        if r.closed:
            tight = min((L.clear_width(grid, x, y), round(x), round(y)) for x, y in L.walk_along(r))
            if tight[0] < L.PINCH:
                bad.append(f"Loop {r.key} ({r.name}) is only {tight[0]} wide near {tight[1:]}")
    if bad:
        sys.exit("Junk is in the way:\n  " + "\n  ".join(bad))


def tidy(v):
    if isinstance(v, float):
        v = round(v, 1)
        return int(v) if v == int(v) else v
    if isinstance(v, (list, tuple)):
        return [tidy(x) for x in v]
    if isinstance(v, dict):
        return {k: tidy(x) for k, x in v.items()}
    return v


def page(template):
    data = json.dumps(tidy(scene()), separators=(",", ":")).replace("</", "<\\/")
    if template.count("/*LAYOUT*/null") != 1:
        sys.exit("tools/walk.html needs exactly one /*LAYOUT*/null")
    return template.replace("/*LAYOUT*/null", data)

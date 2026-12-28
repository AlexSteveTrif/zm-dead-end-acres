"""Draw and check the map layout.

Run from the project folder:  py tools/layout.py

Every size and position lives in this file. The script checks the layout, then redraws
docs/start-area.svg, docs/start-area-3d.html and the generated parts of docs/LAYOUT.md from it.

Sizes are Radiant units (1 unit = 1 inch). X runs west to east, Y runs south to north,
and (0, 0) is the middle of the front gate.
"""
import json
import re
import sys
from collections import deque, namedtuple
from math import hypot
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "start-area.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"
WALK_FILE = ROOT / "docs" / "start-area-3d.html"
WALK_TEMPLATE = ROOT / "tools" / "walk.html"

Box = namedtuple("Box", "name x1 y1 x2 y2 height kind")
Spot = namedtuple("Spot", "name x y how where")
Route = namedtuple("Route", "key name closed points")

# --- The layout ---------------------------------------------------------------------------

FLOOR = 48  # trailer floors and the deck sit this far above the ground
CEILING, ROOF = 160, 168
WALL = 8

TRAILERS = [
    Box("Lot 1, Julian's trailer", -1024, 576, -256, 768, 168, "julian"),
    Box("Lot 1, side addition", -1216, 384, -1024, 768, 168, "julian"),
    Box("Lot 2, boarded up", 256, 256, 1024, 448, 168, "boarded"),
    Box("Lot 3, closed", -1024, 1024, -256, 1216, 168, "closed"),
    Box("Lot 4, boarded up", 256, 704, 1024, 896, 168, "boarded"),
    Box("Lot 5, Marcel's trailer", -1024, 1472, -256, 1664, 168, "marcel"),
    Box("Lot 6, closed", 256, 1152, 1024, 1344, 168, "closed"),
    Box("Lot 7, closed", -1024, 1920, -256, 2112, 168, "closed"),
    Box("Lot 8, closed", 256, 1600, 1024, 1792, 168, "closed"),
]

RAISED = [
    Box("Julian's deck", -1024, 384, -832, 576, FLOOR, "deck"),
    Box("Main steps (6)", -832, 416, -736, 544, FLOOR, "steps"),
    Box("Side steps (6)", -960, 288, -832, 384, FLOOR, "steps"),
    Box("Marcel's front steps (6)", -448, 1376, -320, 1472, FLOOR, "steps"),
    Box("Marcel's back steps (6)", -960, 1664, -832, 1760, FLOOR, "steps"),
]

PROPS = [
    Box("Ricky's car", -672, 256, -384, 352, 64, "ricky"),
    Box("Priya's truck", 32, 64, 128, 352, 88, "truck"),
    Box("Mailboxes", -256, 96, -224, 224, 60, "junk"),
    Box("Snowed-in car, parking", 544, 64, 640, 256, 60, "car"),
    Box("Snowed-in car, by the door", -256, 768, -160, 960, 60, "car"),
    Box("Snowed-in car, south lane", -768, 1216, -576, 1312, 60, "car"),
    Box("Shed, south lane", -960, 1344, -832, 1472, 96, "junk"),
    Box("Woodpile, north lane", -544, 1664, -352, 1728, 48, "junk"),
    Box("Boat, north lane", -800, 1824, -576, 1920, 72, "junk"),
]

DOOR = Box("Door 1", -128, 960, 128, 1024, 96, "door")
EXITS = [
    Box("Exit 1", 576, 448, 640, 704, 128, "exit"),
    Box("Exit 2", 576, 1792, 640, 2048, 128, "exit"),
]

# Ground players can walk on, one list per zone.
GROUND = {
    "start_zone": [
        (-256, 64, 256, 960),    # road
        (-1216, 64, -256, 576),  # Julian's lot
        (256, 64, 640, 256),     # parking
        (256, 448, 576, 704),    # gap between Lots 2 and 4
    ],
    "row_zone": [
        (-128, 1024, 128, 2112),     # road
        (-1024, 1216, -128, 1472),   # south lane
        (-1216, 1216, -1024, 1920),  # back alley
        (-1024, 1664, -128, 1920),   # north lane
        (128, 1344, 576, 1600),      # gap between Lots 6 and 8
        (-256, 1792, 576, 2048),     # open end of the road
        (-256, 1920, 256, 2112),
    ],
}

ROOMS = [  # inside the trailers you can enter
    (-1016, 584, -264, 760),
    (-1208, 392, -1032, 760),
    (-1016, 1480, -264, 1656),
]
DOORWAYS = [  # 64 wide, 96 high
    ("J1", -928, 576, -864, 584),
    ("J2", -1032, 448, -1024, 512),
    ("J3", -1032, 640, -1016, 704),
    ("M1", -416, 1472, -352, 1480),
    ("M2", -928, 1656, -864, 1664),
]
INNER_WALLS = [
    (-520, 584, -512, 624), (-520, 720, -512, 760),       # Julian: kitchen
    (-520, 1480, -512, 1584), (-520, 1648, -512, 1656),   # Marcel: two staggered walls
    (-776, 1480, -768, 1488), (-776, 1552, -768, 1656),
]
RAILS = [
    (-840, 384, -832, 416), (-840, 544, -832, 576),
    (-1024, 384, -960, 392),
]
FRONT_WINDOW = (-264, 592, -256, 752)  # glass, for looking in

SPAWNS = {
    "start_zone": [
        Spot("F1", -608, 856, "window", "Snowed-in yard behind Julian's, in through the living room window"),
        Spot("F2", -1296, 576, "window", "Cemetery, in through the addition's window"),
        Spot("F3", -1168, 128, "ground", "Gap in the cemetery fence, west end of the lawn"),
        Spot("F4", -96, 128, "ground", "Thawed patch inside the gate"),
        Spot("F5", 400, 144, "ground", "Thawed patch in the parking"),
        Spot("F6", 480, 576, "ground", "Thawed patch between Lots 2 and 4"),
    ],
    "row_zone": [
        Spot("R1", -1120, 1280, "ground", "South end of the back alley"),
        Spot("R2", -1168, 1568, "ground", "Gap in the cemetery fence behind Marcel's"),
        Spot("R3", -1120, 1856, "ground", "North end of the back alley"),
        Spot("R4", 480, 1472, "ground", "Thawed patch between Lots 6 and 8"),
        Spot("R5", 480, 1920, "ground", "Thawed patch by Exit 2"),
        Spot("R6", -96, 2048, "ground", "End of the road, by the lake"),
    ],
}
WINDOWS = {"F1": (-640, 760, -576, 768), "F2": (-1216, 544, -1208, 608)}

STARTS = [Spot(f"P{i + 1}", x, 480, "", "") for i, x in enumerate((-288, -416, -544, -672))]

ROUTES = [
    Route("A", "Around Ricky's car", True,
          [(-708, 212), (-336, 212), (-336, 404), (-708, 404)]),
    Route("B", "Around Julian's lot", True,
          [(-200, 540), (-700, 540), (-780, 500), (-880, 480), (-896, 420), (-896, 140), (-340, 140), (-300, 256), (-200, 290)]),
    Route("C", "Around Marcel's", True,
          [(-60, 1330), (-460, 1330), (-560, 1392), (-780, 1392), (-830, 1290), (-980, 1280), (-1120, 1340),
           (-1120, 1800), (-1000, 1830), (-880, 1830), (-810, 1776), (-430, 1776), (-60, 1800)]),
    Route("D", "Through Marcel's trailer", False,
          [(-384, 1340), (-384, 1530), (-470, 1616), (-560, 1616), (-730, 1520), (-820, 1520), (-896, 1590), (-896, 1800)]),
]

# Black Ops III scale standards, in units.
PLAYER_WIDTH = 32
LANE = 160           # narrowest lane for fighting in
PINCH = 96           # narrower spots are fine down to this...
PINCH_LENGTH = 128   # ...if they are no longer than this

# --- Checks -------------------------------------------------------------------------------

STEP = 8
GX, GY, GW, GH = -1344, 0, (1024 + 1344) // STEP, 2176 // STEP


def walk_grid(door_open, extra_block=None):
    """True where there is room to stand. Trailers, props and closed ground are False."""
    grid = [[False] * GW for _ in range(GH)]

    def paint(rect, value):
        x1, y1, x2, y2 = rect
        if any((v % STEP) for v in rect):
            raise ValueError(f"{rect} is not on the {STEP}-unit grid")
        for j in range((y1 - GY) // STEP, (y2 - GY) // STEP):
            for i in range((x1 - GX) // STEP, (x2 - GX) // STEP):
                grid[j][i] = value

    for rects in GROUND.values():
        for r in rects:
            paint(r, True)
    for b in TRAILERS:
        paint(b[1:5], False)
    for r in ROOMS + [d[1:] for d in DOORWAYS]:
        paint(r, True)
    for r in INNER_WALLS + RAILS + [p[1:5] for p in PROPS]:
        paint(r, False)
    paint(DOOR[1:5], door_open)
    if extra_block:
        paint(extra_block, False)
    return grid


def shrink(grid):
    """Keep only the places where a whole player fits, not just their middle."""
    r = PLAYER_WIDTH // 2 // STEP
    out = [[False] * GW for _ in range(GH)]
    for j in range(r, GH - r):
        for i in range(r, GW - r):
            out[j][i] = all(grid[j + b][i + a] for b in range(-r, r) for a in range(-r, r))
    return out


def cell(x, y):
    return int((x - GX) // STEP), int((y - GY) // STEP)


def flood(fit, x, y):
    i, j = cell(x, y)
    if not fit[j][i]:
        return set()
    seen, todo = {(i, j)}, deque([(i, j)])
    while todo:
        i, j = todo.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < GW and 0 <= b < GH and fit[b][a] and (a, b) not in seen:
                seen.add((a, b))
                todo.append((a, b))
    return seen


def lane_widths(grid, along, start, end, low, high):
    """Clear width at every step along a lane, as (position, width) pairs."""
    out = []
    for p in range(start, end, STEP):
        best = run = 0
        for q in range(low, high, STEP):
            i, j = cell(p, q) if along == "x" else cell(q, p)
            run = run + STEP if grid[j][i] else 0
            best = max(best, run)
        out.append((p, best))
    return out


def route_length(route):
    pts = route.points + ([route.points[0]] if route.closed else [])
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


LANES = [
    ("Driveway, beside Ricky's car", "x", -672, -384, 352, 576),
    ("Lawn", "x", -1216, -256, 64, 256),
    ("Trailer Row road", "y", 1024, 2112, -128, 128),
    ("South lane", "x", -1024, -256, 1216, 1472),
    ("North lane", "x", -1024, -256, 1664, 1920),
    ("Back alley", "y", 1216, 1920, -1216, -1024),
]


def check():
    """Return (problems, facts). Problems must be empty."""
    problems, facts = [], []
    closed_grid, open_grid = walk_grid(False), walk_grid(True)
    closed_fit, open_fit = shrink(closed_grid), shrink(open_grid)
    home = STARTS[0]

    before, after = flood(closed_fit, home.x, home.y), flood(open_fit, home.x, home.y)
    all_open = {(i, j) for j in range(GH) for i in range(GW) if open_fit[j][i]}
    if cell(0, 1100) in before:
        problems.append("Trailer Row can be reached without opening Door 1")
    if all_open - after:
        problems.append(f"{len(all_open - after)} spots are sealed off even with Door 1 open")

    for s in STARTS:
        if cell(s.x, s.y) not in before:
            problems.append(f"{s.name} is not on open ground")
    for zone, spots in SPAWNS.items():
        for s in spots:
            if s.how == "window":
                x1, y1, x2, y2 = WINDOWS[s.name]
                inside = (x1 + 32, y1 - 24) if s.name == "F1" else (x2 + 24, y1 + 32)
                if cell(*inside) not in before:
                    problems.append(f"{s.name}'s window does not open into a room players can reach")
                if cell(s.x, s.y) in after:
                    problems.append(f"{s.name} should be outside the area players can reach")
            elif cell(s.x, s.y) not in (before if zone == "start_zone" else after):
                problems.append(f"{s.name} cannot reach the players")

    for name, along, start, end, low, high in LANES:
        widths = lane_widths(open_grid, along, start, end, low, high)
        tight, i = [], 0
        while i < len(widths):
            j = i
            while j < len(widths) and widths[j][1] < LANE:
                j += 1
            if j > i:
                tight.append((min(w for _, w in widths[i:j]), (j - i) * STEP))
                i = j
            else:
                i += 1
        for width, length in tight:
            if width < PINCH or length > PINCH_LENGTH:
                problems.append(f"{name}: only {width} wide for {length} units")
        note = f", with one {tight[0][0]}-wide pinch point {tight[0][1]} long" if tight else ""
        normal = min(w for _, w in widths if w >= LANE)
        facts.append((name, normal, note))

    for r in ROUTES:
        pts = r.points + ([r.points[0]] if r.closed else [])
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(hypot(b[0] - a[0], b[1] - a[1]) // 4))
            for k in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                if cell(x, y) not in after:
                    problems.append(f"Route {r.key} is blocked near ({x:.0f}, {y:.0f})")
                    break

    # A loop is only a loop if cutting one side still leaves another way round.
    cuts = {
        "A": ((-544, 352, -512, 576), (-336, 404), (-708, 404)),
        "B": ((-792, 64, -760, 256), (-896, 420), (-340, 140)),
        "C": ((-1216, 1560, -1024, 1592), (-1120, 1340), (-1120, 1800)),
    }
    for key, (block, a, b) in cuts.items():
        if cell(*b) not in flood(shrink(walk_grid(True, block)), *a):
            problems.append(f"Route {key} is not a real loop")

    boxes = PROPS + RAISED
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a.x1 < b.x2 and b.x1 < a.x2 and a.y1 < b.y2 and b.y1 < a.y2:
                problems.append(f"{a.name} overlaps {b.name}")
    return problems, facts


# --- Text map and tables ------------------------------------------------------------------

CELL = 64


def text_map():
    cols, rows = (1024 + 1344) // CELL, 2176 // CELL
    grid = [["  "] * cols for _ in range(rows)]

    def share(box, i, j):
        x, y = -1344 + i * CELL, j * CELL
        w = min(box[2], x + CELL) - max(box[0], x)
        h = min(box[3], y + CELL) - max(box[1], y)
        return min(w, h) / CELL

    def fill(rect, code):
        """Fill every square at least half covered in both directions."""
        for j in range(rows):
            for i in range(cols):
                if share(rect, i, j) >= 0.5:
                    grid[j][i] = code

    def mark(x, y, code):
        grid[int(y // CELL)][int((x + 1344) // CELL)] = code

    fill((-1344, 64, -1216, 2112), "++")
    fill((-1344, 2112, 1024, 2176), "~~")
    fill((-1344, 0, 1024, 64), "--")
    fill((-192, 0, 192, 64), "GG")
    for rects in GROUND.values():
        for r in rects:
            fill(r, "..")
    codes = {"julian": "JJ", "marcel": "MM", "closed": "##", "boarded": "##", "deck": "==", "steps": "//",
             "ricky": "CC", "truck": "TT", "car": "cc", "junk": "oo", "door": "D1"}
    for b in TRAILERS + RAISED + PROPS + [DOOR]:
        fill(b[1:5], codes[b.kind])
    for n, b in enumerate(EXITS, 1):
        fill(b[1:5], f"X{n}")
    for spots in SPAWNS.values():
        for s in spots:
            mark(s.x, s.y, s.name)
    for s in STARTS:
        mark(s.x, s.y, s.name)

    lines = []
    for j in reversed(range(rows)):
        lines.append(f"{j * CELL:>5} |" + "".join(grid[j]).rstrip())
    lines.append("    Y +" + "|-------" * (cols // 4) + "|")
    lines.append("    X  " + "".join(f"{-1344 + 4 * CELL * k:<8}" for k in range(cols // 4 + 1)).rstrip())
    return "\n".join(lines)


def tables():
    zone_names = {"start_zone": "Front Gate", "row_zone": "Trailer Row"}
    spawn = ["| Spawn | Area | Type | Where | X, Y |", "|---|---|---|---|---|"]
    for zone, spots in SPAWNS.items():
        for s in spots:
            spawn.append(f"| {s.name} | {zone_names[zone]} | {s.how.capitalize()} | {s.where} | {s.x}, {s.y} |")

    size = ["| What | X from, to | Y from, to | Size | Height |", "|---|---|---|---|---|"]
    for b in TRAILERS + RAISED + PROPS + [DOOR] + EXITS:
        size.append(f"| {b.name} | {b.x1}, {b.x2} | {b.y1}, {b.y2} | {b.x2 - b.x1} x {b.y2 - b.y1} | {b.height} |")

    route = ["| Route | Where | Length |", "|---|---|---|"]
    for r in ROUTES:
        kind = "loop" if r.closed else "shortcut"
        feet = route_length(r) / 12
        route.append(f"| {r.key} | {r.name} ({kind}) | {round(route_length(r), -1):.0f} units, about {round(feet * 0.3048):.0f} m |")

    _, facts = check()
    lane = ["| Lane | Clear width |", "|---|---|"]
    lane += [f"| {name} | {width}{note} |" for name, width, note in facts]
    return {"spawns": "\n".join(spawn), "sizes": "\n".join(size), "routes": "\n".join(route), "lanes": "\n".join(lane)}


# --- Picture ------------------------------------------------------------------------------

VX, VTOP, VW, VH = -1536, 2420, 2624, 3060
INK, FONT = "#1f2933", "Segoe UI, Helvetica, Arial, sans-serif"


class Svg:
    def __init__(self):
        self.out = []

    def add(self, s):
        self.out.append(s)

    def rect(self, x1, y1, x2, y2, fill, stroke="none", sw=0, rx=0, more=""):
        self.add(f'<rect x="{x1 - VX}" y="{VTOP - y2}" width="{x2 - x1}" height="{y2 - y1}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {more}/>')

    def text(self, x, y, s, size=40, fill=INK, anchor="middle", weight=400, turn=0, halo=""):
        px, py = x - VX, VTOP - y
        rot = f' transform="rotate({turn} {px} {py})"' if turn else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        if halo:
            rot += f' stroke="{halo}" stroke-width="18" stroke-linejoin="round" paint-order="stroke"'
        self.add(f'<text x="{px}" y="{py}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
                 f'dominant-baseline="central" font-weight="{weight}"{rot}>{s}</text>')

    def path(self, pts, stroke, sw, closed=False, dash="", more=""):
        d = "M" + " L".join(f"{x - VX} {VTOP - y}" for x, y in pts) + (" Z" if closed else "")
        dash = f'stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" '
                 f'stroke-linecap="round" {dash} {more}/>')

    def dot(self, x, y, r, fill, label, size):
        self.add(f'<circle cx="{x - VX}" cy="{VTOP - y}" r="{r}" fill="{fill}" stroke="#fff" stroke-width="6"/>')
        self.text(x, y, label, size, "#fff", weight=700)


ROUTE_COLOURS = {"A": "#0b7285", "B": "#0b7285", "C": "#0b7285", "D": "#2b8a3e"}
RED, BLUE, ORANGE, PURPLE = "#c92a2a", "#1864ab", "#d9480f", "#6741d9"


def picture():
    s = Svg()
    s.add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" font-family="{FONT}" role="img" '
          'aria-label="Top-down map of Front Gate and Trailer Row">')
    s.add('<defs>'
          '<pattern id="boards" width="48" height="48" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          '<rect width="48" height="48" fill="#8494a3"/><rect width="16" height="48" fill="#74838f"/></pattern>'
          '<pattern id="debris" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          f'<rect width="40" height="40" fill="{ORANGE}"/><rect width="14" height="40" fill="#f08c4a"/></pattern>'
          '<marker id="tip" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto">'
          f'<path d="M0 0 L10 5 L0 10 Z" fill="{RED}"/></marker></defs>')
    s.rect(VX, VTOP - VH, VX + VW, VTOP, "#ffffff")

    # Surroundings
    s.rect(VX, 0, VX + VW, 2176, "#dde5ec")
    s.rect(VX, 0, -1216, 2112, "#cdd8cf")
    for gy in range(150, 2060, 190):
        for gx in (-1480, -1392):
            y = gy + (60 if gx == -1392 else 0)
            if abs(y - 576) > 90 and not 930 < y < 1230:
                s.add(f'<path d="M{gx - VX} {VTOP - y} v-34 a18 18 0 0 1 36 0 v34 Z" fill="#93a398"/>')
    s.text(-1428, 1080, "CEMETERY", 48, "#4c5f52", weight=700, turn=-90)
    s.rect(VX, 2112, VX + VW, 2240, "#b5d3e7")
    s.text(-240, 2178, "FROZEN LAKE", 48, "#2f5d7c", weight=700)
    s.rect(-192, -110, 192, 0, "#cfc8bd")
    s.text(0, -62, "Road out", 38, "#5f574b")

    # Ground: thick outline first, then fill, so only the outer edge shows
    tint = {"start_zone": "#fff4d6", "row_zone": "#e2f3ea"}
    for rects in GROUND.values():
        for r in rects:
            s.rect(*r, "none", "#7b6f60", 20)
    s.rect(*DOOR[1:5], "none", "#7b6f60", 20)
    for zone, rects in GROUND.items():
        for r in rects:
            s.rect(*r, tint[zone], more='shape-rendering="crispEdges"')
    s.rect(-256, 256, -192, 576, "#e6dccb")
    s.rect(-736, 256, -256, 576, "#e6dccb")
    s.rect(-192, 0, 192, 24, "#495057")
    s.text(-206, 12, "Gate, welded shut", 38, INK, "end", 600)

    # Trailers
    look = {"closed": ("#8494a3", "#56646f"), "boarded": ("url(#boards)", "#56646f"),
            "julian": ("#ffd591", "#a65f00"), "marcel": ("#b9e3c6", "#2b7a4b")}
    for b in TRAILERS:
        s.rect(*b[1:5], look[b.kind][0], look[b.kind][1], 12)
    for b in TRAILERS:
        lot, _, what = b.name.partition(", ")
        mx, my = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
        if b.kind in ("closed", "boarded"):
            s.rect(mx - 250, my - 44, mx + 250, my + 44, look["closed"][0], rx=12)
            s.text(mx, my, f"{lot}: {what}", 54, "#fff", weight=600)

    # Deck, steps, doorways, inner walls
    for b in RAISED:
        s.rect(*b[1:5], "#cda67c" if b.kind == "deck" else "#e3c8a8", "#7a5230", 6)
        if b.kind == "steps":
            for k in range(1, 6):
                if "Main" in b.name:
                    s.path([(b.x1 + 16 * k, b.y1), (b.x1 + 16 * k, b.y2)], "#7a5230", 4)
                else:
                    s.path([(b.x1, b.y1 + 16 * k), (b.x2, b.y1 + 16 * k)], "#7a5230", 4)
    for r in RAILS:
        s.rect(*r, "#5c3a1e")
    for name, x1, y1, x2, y2 in DOORWAYS:
        grow = 6
        colour = look["marcel"][0] if name[0] == "M" else look["julian"][0]
        s.rect(x1 - (grow if x2 - x1 < 32 else 0), y1 - (grow if y2 - y1 < 32 else 0),
               x2 + (grow if x2 - x1 < 32 else 0), y2 + (grow if y2 - y1 < 32 else 0), colour)
    for r in INNER_WALLS:
        s.rect(*r, look["julian" if r[1] < 1000 else "marcel"][1])
    s.rect(*FRONT_WINDOW, "#4dabf7", "#1c7ed6", 4)
    s.text(-388, 672, "Kitchen", 38, "#6b3d00")
    s.text(-1122, 690, "Addition", 34, "#6b3d00")
    s.text(-938, 548, "Deck", 32, "#4a2c12")

    # Props
    for b in PROPS:
        fill = {"ricky": "#8c5a2b", "truck": "#4f6272", "car": "#6b7c8c", "junk": "#a08c72"}[b.kind]
        s.rect(*b[1:5], fill, "#2f3b45", 5, rx=0 if b.kind == "junk" else 22)
        mx, my = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
        tall = b.y2 - b.y1 > b.x2 - b.x1
        label = {"ricky": "Ricky's car", "truck": "Priya's truck", "car": "Car"}.get(b.kind, b.name.split(",")[0])
        size = {"ricky": 44, "truck": 38}.get(b.kind, 36)
        if b.name == "Mailboxes":
            s.text(-290, 160, "Mail", 32, INK, turn=-90)
        else:
            s.text(mx, my, label, size, "#fff", weight=600, turn=-90 if tall else 0)

    # Routes
    for r in ROUTES:
        s.path(r.points, ROUTE_COLOURS[r.key], 9, r.closed, "4 24" if r.key == "D" else "30 22", 'opacity="0.75"')
    for key, x, y in (("A", -520, 212), ("B", -560, 128), ("C", -1120, 1420), ("D", -650, 1606)):
        s.rect(x - 24, y - 24, x + 24, y + 24, ROUTE_COLOURS[key], "#fff", 5, rx=8)
        s.text(x, y, key, 36, "#fff", weight=700)

    # Door and later exits
    s.rect(*DOOR[1:5], "url(#debris)", "#7f2d06", 8)
    s.text(290, 1024, "DOOR 1: 750 points", 50, ORANGE, "start", 700)
    s.path([(140, 992), (276, 1018)], ORANGE, 6)
    for b, where in zip(EXITS, ("to the Laundromat", "to Central Green")):
        s.rect(*b[1:5], "#e5dbff", PURPLE, 8, more='stroke-dasharray="22 16"')
        my = (b.y1 + b.y2) / 2
        s.text(664, my + 28, f"{b.name}, later", 44, PURPLE, "start", 700)
        s.text(664, my - 28, where, 40, PURPLE, "start")

    # Zombies and players
    for (x1, y1, x2, y2) in WINDOWS.values():
        s.rect(x1 - 4, y1 - 4, x2 + 4, y2 + 4, RED)
    s.path([(-608, 830), (-608, 786)], RED, 9, more='marker-end="url(#tip)"')
    s.path([(-1270, 576), (-1232, 576)], RED, 9, more='marker-end="url(#tip)"')
    for spots in SPAWNS.values():
        for p in spots:
            s.dot(p.x, p.y, 34, RED, p.name, 34)
    for p in STARTS:
        s.dot(p.x, p.y, 28, BLUE, p.name, 28)

    # Names
    s.text(-700, 640, "Julian's trailer", 54, "#6b3d00", weight=700)
    s.text(-640, 1524, "Marcel's trailer", 50, "#17492c", weight=700, halo=look["marcel"][0])
    s.text(0, 640, "FRONT GATE", 54, "#8a6d1f", weight=700, turn=-90)
    s.text(56, 1560, "TRAILER ROW", 54, "#2b7a4b", weight=700, turn=-90)

    # Title, compass, scale
    s.text(VX + 40, 2352, "Sunnyvale: Front Gate and Trailer Row", 76, INK, "start", 700)
    s.text(VX + 40, 2282, "Seen from above. 1 unit = 1 inch.", 44, "#52606d", "start")
    s.path([(1000, 2272), (1000, 2370)], INK, 10)
    s.add(f'<path d="M{1000 - VX} {VTOP - 2396} l-26 44 h52 Z" fill="{INK}"/>')
    s.text(948, 2330, "N", 56, INK, weight=700)

    # Key
    top = -190
    s.path([(VX + 40, top + 48), (VX + VW - 40, top + 48)], "#cbd2d9", 4)
    items = [
        [("dot", RED, "F1", "Zombie spawn"), ("bar", RED, "", "Window zombies climb through"), ("dot", BLUE, "P1", "Player start, facing the deck")],
        [("fill", "#fff4d6", "", "Front Gate ground"), ("fill", "#e2f3ea", "", "Trailer Row ground"), ("fill", "#dde5ec", "", "Deep snow, can't walk")],
        [("fill", "#ffd591", "", "Trailer you can enter"), ("fill", "#8494a3", "", "Closed trailer"), ("fill", "#e6dccb", "", "Gravel driveway")],
        [("dash", "#0b7285", "", "Loop to run zombies around"), ("dots", "#2b8a3e", "", "Shortcut"), ("bar", "#1c7ed6", "", "Glass, look in only")],
    ]
    for c, column in enumerate(items):
        x = VX + 70 + (0, 740, 1300, 1850)[c]
        for k, (kind, colour, label, words) in enumerate(column):
            y = top - 30 - k * 84
            if kind == "dot":
                s.dot(x + 30, y, 30, colour, label, 30)
            elif kind == "fill":
                s.rect(x, y - 24, x + 60, y + 24, colour, "#7b8794", 4)
            elif kind == "bar":
                s.rect(x, y - 8, x + 60, y + 8, colour)
            else:
                s.path([(x, y), (x + 62, y)], colour, 10, dash="4 22" if kind == "dots" else "24 18")
            s.text(x + 84, y, words, 40, INK, "start")
    x, y = VX + 70, top - 330
    s.path([(x, y + 18), (x, y), (x + 768, y), (x + 768, y + 18)], INK, 7)
    s.text(x + 800, y + 6, "768 units, the length of one trailer (64 ft, or about 20 m)", 40, INK, "start")
    s.add("</svg>")
    return "\n".join(s.out) + "\n"


# --- 3D walk-through ----------------------------------------------------------------------

FLAT, SIDING, SNOW, PLANKS, STRIPES, GLOW = range(6)
SIDINGS = {"Lot 2": "#a9b8a4", "Lot 3": "#c4b494", "Lot 4": "#9fb0bf", "Lot 6": "#d5d6d2", "Lot 7": "#a4776a", "Lot 8": "#cfc58f"}
PANEL, SKIRT, SHINGLE, GLASS, PLY, WHITE = "#9a7650", "#8b9299", "#5d5a5c", "#1d2733", "#b58a55", "#e3eaf1"


def scene():
    """The layout as boxes for the 3D version: x1 y1 z1 x2 y2 z2 colour pattern solid.

    solid is 0 for looks only, 1 for solid, and 2 for solid all the way up (deep snow).
    """
    boxes, clips, labels = [], [], []

    def box(x1, y1, z1, x2, y2, z2, colour, pattern=FLAT, solid=1):
        if x2 > x1 and y2 > y1 and z2 > z1:
            boxes.append([x1, y1, z1, x2, y2, z2, colour, pattern, solid])

    def label(words, x, y, z, size=26, colour="#ffffff"):
        labels.append([words, x, y, z, size, colour])

    # Ground
    box(-2300, -900, -9, 1900, 3100, -4, "#b9c6d4", SNOW, 0)
    for zone, rects in GROUND.items():
        for x1, y1, x2, y2 in rects:
            box(x1, y1, -4, x2, y2, 0, "#d3dbe4" if zone == "start_zone" else "#c8d5dc", SNOW, 0)
    box(-160, -900, -4, 160, 2048, 0.3, "#a3a7aa", SNOW, 0)
    box(-736, 256, -4, -160, 576, 0.5, "#96938e", SNOW, 0)
    box(-2300, 2112, -8, 1900, 3100, -1, "#9dbccf", FLAT, 0)

    # Deep snow: every 64-unit square that is not ground, a trailer, a door or an exit
    taken = set()
    for x1, y1, x2, y2 in [r for rs in GROUND.values() for r in rs] + [b[1:5] for b in TRAILERS + EXITS + [DOOR]]:
        taken |= {(i, j) for i in range(x1 // CELL, x2 // CELL) for j in range(y1 // CELL, y2 // CELL)}
    for j in range(1, 33):
        for i in range(-19, 18):
            if (i, j) in taken:
                continue
            w = 1
            while i + w < 18 and (i + w, j) not in taken:
                w += 1
            h = 1
            while j + h < 33 and all((i + a, j + h) not in taken for a in range(w)):
                h += 1
            taken |= {(i + a, j + b) for a in range(w) for b in range(h)}
            box(i * CELL, j * CELL, 0, (i + w) * CELL, (j + h) * CELL, 50 + (i * 7 + j * 3) % 9, WHITE, SNOW, 2)
    clips += [[-1700, -300, 0, -1216, 2500, 400], [-1700, -300, 0, 1400, 64, 400],
              [-1700, 2112, 0, 1400, 2500, 400], [1152, -300, 0, 1400, 2500, 400]]

    # Trailers
    def wall(x1, y1, x2, y2, holes, outer, inner, faces):
        """A wall with an outside and an inside skin. Holes are (from, to, bottom, top) along it."""
        along_x = x2 - x1 > y2 - y1
        pieces, at = [], x1 if along_x else y1
        for a, b, low, high in sorted(holes):
            pieces += [(at, a, FLOOR, CEILING), (a, b, FLOOR, low), (a, b, high, CEILING)]
            at = b
        pieces.append((at, x2 if along_x else y2, FLOOR, CEILING))
        for a, b, low, high in pieces:
            for k in (0, 1):
                outside = (k == 1) == (faces in "ne")
                skin = (outer, SIDING) if outside else (inner, PLANKS)
                if along_x:
                    box(a, y1 + 4 * k, low, b, y1 + 4 * k + 4, high, *skin)
                else:
                    box(x1 + 4 * k, a, low, x1 + 4 * k + 4, b, high, *skin)

    def shell(b, floor):
        box(b.x1, b.y1, 0, b.x2, b.y2, FLOOR - 4, SKIRT, SIDING)
        box(b.x1, b.y1, FLOOR - 4, b.x2, b.y2, FLOOR, floor, PLANKS)
        box(b.x1 + 8, b.y1 + 8, CEILING - 1, b.x2 - 8, b.y2 - 8, CEILING, "#cfc9ba", FLAT, 0)

    def roof(b, colour, over=6):
        box(b.x1 - over, b.y1 - over, CEILING, b.x2 + over, b.y2 + over, ROOF, colour)
        box(b.x1 - over + 3, b.y1 - over + 3, ROOF, b.x2 + over - 3, b.y2 + over - 3, ROOF + 5, WHITE, SNOW)

    door_top, sill = FLOOR + 96, FLOOR + 32
    holes = {n: (x1, y1, x2, y2) for n, x1, y1, x2, y2 in DOORWAYS}
    across = lambda n: (holes[n][0], holes[n][2], FLOOR, door_top)
    updown = lambda n: (holes[n][1], holes[n][3], FLOOR, door_top)
    f1, f2 = WINDOWS["F1"], WINDOWS["F2"]
    julian, addition, marcel = TRAILERS[0], TRAILERS[1], TRAILERS[5]
    siding, teal = "#e4e6e2", "#93bcc2"

    shell(julian, "#7a5a3c")
    wall(-1024, 576, -256, 584, [across("J1")], siding, PANEL, "s")
    wall(-1024, 760, -256, 768, [(f1[0], f1[2], sill, door_top)], siding, PANEL, "n")
    wall(-264, 584, -256, 760, [(FRONT_WINDOW[1], FRONT_WINDOW[3], sill, door_top)], siding, PANEL, "e")
    wall(-1024, 584, -1016, 760, [updown("J3")], PANEL, PANEL, "w")
    roof(julian, "#a97862")
    shell(addition, "#6f6a62")
    wall(-1216, 384, -1208, 768, [(f2[1], f2[3], sill, door_top)], siding, "#a9a196", "w")
    wall(-1032, 384, -1024, 768, [updown("J2"), updown("J3")], siding, "#a9a196", "e")
    wall(-1208, 384, -1032, 392, [], siding, "#a9a196", "s")
    wall(-1208, 760, -1032, 768, [], siding, "#a9a196", "n")
    roof(addition, "#7b4b40", 2)
    shell(marcel, "#8a6b48")
    wall(-1024, 1472, -256, 1480, [across("M1")], teal, "#a58a5c", "s")
    wall(-1024, 1656, -256, 1664, [across("M2")], teal, "#a58a5c", "n")
    wall(-264, 1480, -256, 1656, [(1488, 1648, sill, door_top)], teal, "#a58a5c", "e")
    wall(-1024, 1480, -1016, 1656, [], teal, "#a58a5c", "w")
    roof(marcel, SHINGLE)
    for (x1, y1, x2, y2), (_, y3, _, y4) in zip(INNER_WALLS[::2], INNER_WALLS[1::2]):
        colour = PANEL if y1 < 1000 else "#a58a5c"
        box(x1, y1, FLOOR, x2, y2, CEILING, colour, PLANKS)
        box(x1, y3, FLOOR, x2, y4, CEILING, colour, PLANKS)
        box(x1, y2, door_top, x2, y3, CEILING, colour, PLANKS)

    # Glass you can see through, and boards on the windows zombies use
    for y1, y2 in ((FRONT_WINDOW[1], FRONT_WINDOW[3]), (1488, 1648)):
        clips.append([-264, y1, sill, -256, y2, door_top])
        for k in range(1, 3):
            y = y1 + (y2 - y1) * k / 3
            box(-262, y - 2, sill, -258, y + 2, door_top, "#dfe3e6", FLAT, 0)
    clips += [[f1[0], f1[1], sill, f1[2], f1[3], door_top], [f2[0], f2[1], sill, f2[2], f2[3], door_top]]
    for k in range(4):
        z = sill + 3 + k * 16
        box(f1[0] - 6, 761, z, f1[2] + 6, 764, z + 10, "#8a5f34", PLANKS, 0)
        box(-1212, f2[1] - 6, z, -1209, f2[3] + 6, z + 10, "#8a5f34", PLANKS, 0)

    for b in TRAILERS:
        if b.kind not in ("closed", "boarded"):
            continue
        lot, shut = b.name.split(",")[0], b.kind == "boarded"
        box(b.x1, b.y1, 0, b.x2, b.y2, FLOOR, SKIRT, SIDING)
        box(b.x1, b.y1, FLOOR, b.x2, b.y2, CEILING, SIDINGS[lot], SIDING)
        roof(b, SHINGLE)
        pane = (PLY, PLANKS, 0) if shut else (GLASS, FLAT, 0)
        for at in (90, 330, 610):
            for y1, y2 in ((b.y1 - 2, b.y1), (b.y2, b.y2 + 2)):
                box(b.x1 + at, y1, 88, b.x1 + at + 60, y2, 136, *pane)
        for y1, y2 in ((b.y1 - 2, b.y1), (b.y2, b.y2 + 2)):
            box(b.x1 + 220, y1, FLOOR, b.x1 + 264, y2, 136, "#efefef" if not shut else PLY, FLAT, 0)
        x1, x2 = (b.x2, b.x2 + 2) if b.x2 < 0 else (b.x1 - 2, b.x1)
        box(x1, b.y1 + 28, 84, x2, b.y2 - 28, 142, *pane)
        label(lot + (", boarded up" if shut else ", closed"), x1, (b.y1 + b.y2) / 2, 196, 24, "#d5dde5")

    # Deck, rails and steps
    deck, main, side, front, back = RAISED
    box(deck.x1, deck.y1, 0, deck.x2, deck.y2, FLOOR, "#8a6642", PLANKS)
    for r in RAILS:
        box(r[0], r[1], FLOOR, r[2], r[3], FLOOR + 32, "#6b4a2d", PLANKS)
    for k in range(6):
        near, far, high = 16 * k, 16 * k + 16, 8 * k + 8
        box(main.x2 - far, main.y1, 0, main.x2 - near, main.y2, high, "#9b7850", PLANKS)
        box(side.x1, side.y1 + near, 0, side.x2, side.y1 + far, high, "#9b7850", PLANKS)
        box(front.x1, front.y1 + near, 0, front.x2, front.y1 + far, high, "#9b7850", PLANKS)
        box(back.x1, back.y2 - far, 0, back.x2, back.y2 - near, high, "#9b7850", PLANKS)

    # Vehicles: body, cabin and wheels, along whichever way the box is longer
    def vehicle(b, paint, cabin, snowy=False):
        along_x = b.x2 - b.x1 > b.y2 - b.y1
        start, end = (b.x1, b.x2) if along_x else (b.y1, b.y2)
        low, high = (b.y1, b.y2) if along_x else (b.x1, b.x2)

        def part(a1, a2, c1, c2, z1, z2, colour, solid=1):
            if along_x:
                box(a1, c1, z1, a2, c2, z2, colour, FLAT, solid)
            else:
                box(c1, a1, z1, c2, a2, z2, colour, FLAT, solid)

        length, hood = end - start, 36
        c1, c2 = start + length * cabin[0], start + length * cabin[1]
        part(start, end, low, high, 9, hood, paint)
        part(c1, c2, low + 8, high - 8, hood, b.height - 4, GLASS)
        part(c1 + 4, c2 - 4, low + 10, high - 10, b.height - 4, b.height, WHITE if snowy else paint)
        if snowy:
            part(start + 3, end - 3, low + 3, high - 3, hood, hood + 5, WHITE, 0)
        for a in (start + length * 0.14, end - length * 0.14 - 28):
            for c in (low - 1, high - 9):
                part(a, a + 28, c, c + 10, 0, 26, "#15181c", 0)

    for b in PROPS:
        if b.kind == "ricky":
            vehicle(b, "#7f7a45", (0.3, 0.74))
            box(b.x1 - 6, b.y1 - 4, 3, b.x1, b.y2 + 4, 44, "#c9a36a", PLANKS, 0)
            label("Ricky's car", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 94)
        elif b.kind == "truck":
            vehicle(b, "#3e5f7a", (0.24, 0.52))
            box(b.x1 + 4, b.y1 + 156, 36, b.x2 - 4, b.y2 - 4, 82, "#d9dde0")
            label("Priya's truck", (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, 116)
        elif b.kind == "car":
            vehicle(b, "#5b6975", (0.28, 0.72), True)
        elif b.name == "Mailboxes":
            box(b.x1, b.y1, 14, b.x2, b.y2, b.height, "#6d7a86")
            box(b.x1 + 10, b.y1 + 8, 0, b.x1 + 20, b.y2 - 8, 14, "#3f4850")
            for k in range(3):
                box(b.x2, b.y1 + 8 + 40 * k, 24, b.x2 + 1, b.y1 + 40 + 40 * k, 54, "#8896a3", FLAT, 0)
        elif b.name.startswith("Shed"):
            box(b.x1, b.y1, 0, b.x2, b.y2, b.height - 12, "#7d5f41", PLANKS)
            box(b.x1 - 4, b.y1 - 4, b.height - 12, b.x2 + 4, b.y2, b.height, WHITE, SNOW)
        elif b.name.startswith("Woodpile"):
            box(b.x1, b.y1, 0, b.x2, b.y2, b.height - 5, "#84603c", PLANKS)
            box(b.x1, b.y1, b.height - 5, b.x2, b.y2, b.height, WHITE, SNOW)
        else:
            box(b.x1, b.y1 + 6, 10, b.x2, b.y2 - 6, 52, "#3f6b8a")
            box(b.x1 + 20, b.y1 + 16, 52, b.x2 - 20, b.y2 - 16, b.height, WHITE, SNOW)
            box(b.x1 + 40, b.y1 + 20, 0, b.x2 - 40, b.y2 - 20, 10, "#3b3f44")

    # Small things that mark a spot from the lore
    box(-440, 732, FLOOR, -300, 760, FLOOR + 36, "#c8c1b0")
    box(-371, 743, FLOOR + 36, -366, 748, FLOOR + 43, "#c9762b", GLOW, 0)
    box(-1204, 712, FLOOR, -1148, 756, FLOOR + 34, "#7b5a36", PLANKS)
    box(-760, 1624, FLOOR, -734, 1650, FLOOR + 30, "#6b2f35")
    box(-756, 1628, FLOOR + 30, -738, 1646, FLOOR + 38, "#8f979e", FLAT, 0)
    box(-750, 1634, FLOOR + 38, -744, 1642, FLOOR + 42, "#c92a2a", FLAT, 0)

    # Exits, fences, gate
    for b, where in zip(EXITS, ("Laundromat", "Central Green")):
        box(b.x1, b.y1, 0, b.x1 + 8, b.y2, b.height, PLY, PLANKS, 2)
        label(f"Later: {where}", b.x1, (b.y1 + b.y2) / 2, 150, 26, "#c9b8ff")

    def fence(x1, y1, x2, y2, gap=None):
        n = max(1, round(max(x2 - x1, y2 - y1) / 80))
        for k in range(n + 1):
            x, y = x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n
            box(x - 2, y - 2, 0, x + 2, y + 2, 62, "#6e5a44", FLAT, 0)
        for z in (22, 50):
            if x1 == x2:
                for a, b in ([(y1, gap[0]), (gap[1], y2)] if gap else [(y1, y2)]):
                    box(x1 - 1, a, z, x1 + 1, b, z + 5, "#8a7257", FLAT, 0)
            else:
                box(x1, y1 - 1, z, x2, y1 + 1, z + 5, "#8a7257", FLAT, 0)

    fence(-1220, 64, -1220, 380, (92, 164))
    fence(-1220, 1216, -1220, 1920, (1532, 1604))
    fence(-1220, 60, -196, 60)
    fence(196, 60, 640, 60)
    fence(-256, 2116, 256, 2116)
    for x in range(-192, 193, 16):
        box(x - 1.5, 56, 4, x + 1.5, 59, 92, "#39424c", FLAT, 0)
    for z in (8, 48, 88):
        box(-192, 55.5, z, 192, 59.5, z + 4, "#39424c", FLAT, 0)
    box(-4, 59, 30, 4, 62, 72, "#f4c26b", GLOW, 0)
    label("Front gate, welded shut", 0, 58, 116)

    # Door 1
    door = [[-128, 962, 0, 128, 1022, 44, WHITE, SNOW, 0], [-112, 968, 44, 8, 1012, 68, "#7c4a3a", FLAT, 0],
            [-112, 1002, 68, 8, 1012, 92, "#7c4a3a", FLAT, 0], [22, 970, 44, 64, 1014, 82, "#98a2ab", STRIPES, 0],
            [72, 972, 44, 114, 1012, 94, "#98a2ab", STRIPES, 0], [-128, 957, 50, 128, 961, 64, "#e8590c", STRIPES, 0]]
    label("Door 1", 0, 990, 128, 32, "#ffb27a")

    # Outside the park
    for k in range(26):
        x, y = -1290 - (k * 137) % 520, 110 + (k * 211) % 1960
        box(x, y, 0, x + 8, y + 26, 30 + (k * 5) % 16, "#87929a", FLAT, 0)
    for k, (x, y) in enumerate([(-1900, 300), (-1840, 900), (-1950, 1500), (-1700, 2050), (1250, 330), (1330, 900), (1220, 1420),
                                (1360, 1980), (-900, -330), (-420, -420), (420, -380), (980, -300), (1300, -120), (-1500, -300)]):
        tall = 260 + (k * 67) % 130
        box(x - 8, y - 8, 0, x + 8, y + 8, 60, "#3a2c20", FLAT, 0)
        for n, wide in enumerate((78, 58, 36)):
            z = 40 + n * tall * 0.27
            box(x - wide, y - wide, z, x + wide, y + wide, z + tall * 0.27, "#26382f", FLAT, 0)
    label("Cemetery", -1330, 230, 96, 30, "#b9c9bd")
    label("Frozen lake", 0, 2260, 80, 34, "#bfe0f5")
    label("Julian's trailer", -600, 570, 198, 32, "#ffd591")
    label("Marcel's trailer", -384, 1466, 198, 32, "#b9e3c6")

    spawns = []
    for zone, spots in SPAWNS.items():
        for s in spots:
            spot = {"n": s.name, "x": s.x, "y": s.y, "zone": zone}
            if s.how == "window":
                x1, y1, x2, y2 = WINDOWS[s.name]
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                out, inn = ((mx, my + 44), (mx, my - 40)) if s.name == "F1" else ((mx - 44, my), (mx + 40, my))
                spot["path"] = [[*out, 0], [mx, my, sill], [*inn, FLOOR]]
                label(s.name, *inn, FLOOR + 84, 16, "#ff8787")
            else:
                boxes.append([s.x - 42, s.y - 42, -4, s.x + 42, s.y + 42, 0.8, "#43352c", FLAT, 0])
                label(s.name, s.x, s.y, 26, 16, "#ff8787")
            spawns.append(spot)

    areas = [["Julian's trailer", *julian[1:5]], ["Julian's addition", *addition[1:5]], ["Julian's deck", *deck[1:5]],
             ["Marcel's trailer", *marcel[1:5]], ["Driveway", -736, 256, -192, 576], ["South lane", -1024, 1216, -256, 1472],
             ["North lane", -1024, 1664, -256, 1920], ["Back alley", -1216, 1216, -1024, 1920],
             ["Trailer Row", -1216, 992, 640, 2176], ["Front Gate", -1216, 0, 640, 992]]
    plan = [[*r, "#4c5a68"] for rs in GROUND.values() for r in rs]
    plan += [[*b[1:5], {"julian": "#ffd591", "marcel": "#b9e3c6"}.get(b.kind, "#8494a3")] for b in TRAILERS]
    plan += [[*b[1:5], "#cda67c"] for b in RAISED] + [[*b[1:5], "#2b3640"] for b in PROPS]
    return {"boxes": boxes, "clips": clips, "door": door, "doorClip": [*DOOR[1:3], 0, *DOOR[3:5], 400], "labels": labels,
            "spawns": spawns, "start": [STARTS[0].x, STARTS[0].y], "areas": areas, "plan": plan,
            "roofs": [b[1:5] for b in TRAILERS]}


def walkthrough():
    data = json.dumps(scene(), separators=(",", ":")).replace("</", "<\\/")
    page = WALK_TEMPLATE.read_text(encoding="utf-8")
    if page.count("/*LAYOUT*/null") != 1:
        sys.exit("tools/walk.html needs exactly one /*LAYOUT*/null")
    return page.replace("/*LAYOUT*/null", data)


# --- Run ----------------------------------------------------------------------------------

def main():
    problems, facts = check()
    for name, width, note in facts:
        print(f"  {name}: {width}{note}")
    for r in ROUTES:
        print(f"  Route {r.key}: {route_length(r):.0f} units")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All checks passed.")

    SVG_FILE.write_text(picture(), encoding="utf-8", newline="\n")
    print("Wrote", SVG_FILE.relative_to(ROOT))
    WALK_FILE.write_text(walkthrough(), encoding="utf-8", newline="\n")
    print("Wrote", WALK_FILE.relative_to(ROOT))
    if DOC_FILE.exists():
        doc = DOC_FILE.read_text(encoding="utf-8")
        for key, body in {"map": "```text\n" + text_map() + "\n```", **tables()}.items():
            pattern = rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)"
            doc, n = re.subn(pattern, lambda m: m[1] + body + "\n" + m[2], doc, flags=re.S)
            if n != 1:
                sys.exit(f"docs/LAYOUT.md needs exactly one '{key}' block, found {n}")
        DOC_FILE.write_text(doc, encoding="utf-8", newline="\n")
        print("Updated", DOC_FILE.relative_to(ROOT))
    else:
        print(text_map())


if __name__ == "__main__":
    main()

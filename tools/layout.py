"""Draw and check the map layout.

Run from the project folder:  py tools/layout.py

Every size and position lives in this file. The script checks the layout, then redraws
docs/start-area.svg and the generated parts of docs/LAYOUT.md from it.

Sizes are Radiant units (1 unit = 1 inch). X runs west to east, Y runs south to north,
and (0, 0) is the middle of the front gate.
"""
import re
import sys
from collections import deque, namedtuple
from math import hypot
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "start-area.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"

Box = namedtuple("Box", "name x1 y1 x2 y2 height kind")
Spot = namedtuple("Spot", "name x y how where")
Route = namedtuple("Route", "key name closed points")

# --- The layout ---------------------------------------------------------------------------

FLOOR = 48  # trailer floors and the deck sit this far above the ground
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
    s.text(VX + 40, 2352, "Dead End Acres: Front Gate and Trailer Row", 76, INK, "start", 700)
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

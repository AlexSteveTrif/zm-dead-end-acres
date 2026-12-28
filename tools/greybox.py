"""Turn the layout into plain blocks for Radiant, the level editor.

  py tools/greybox.py         writes map/prefabs/blocks.map from the sizes in tools/layout.py
  py tools/greybox.py setup   once, after the import: clears the template's test room out of the
                              main map, makes its sky big enough, and puts the blocks in

Mappers call this a greybox: the real sizes, doors and spawns, with none of the looks yet.
Both commands check their own work and write nothing if something is wrong.
"""
import sys
from math import atan2, cos, degrees, radians, sin

import layout as L
import mapfile as M

BUILT = ["start_zone", "row_zone"]  # the areas that exist so far. Add more as we get to them
NAME = "zm_dead_end_acres"
BLOCKS = L.ROOT / "map" / "prefabs" / "blocks.map"
MAIN = L.ROOT / "map" / f"{NAME}.map"

# The template's own test textures. "caulk" is for sides nobody sees, and "clip" is an invisible wall
WALL, GROUND, HIDDEN, CLIP = "script_wall", "script_floor_ceiling", "caulk", "clip"
SOLID, FLOORED, DOOR = (WALL, WALL, HIDDEN), (GROUND, WALL, HIDDEN), (GROUND, GROUND, HIDDEN)
EDGE, EDGE_TOP, CLIP_TOP = 16, 96, 320  # the wall around the map, and how high its invisible part goes
DOOR_TOP, SILL = L.FLOOR + 96, L.FLOOR + 32

WINDOW_PIECE = "_prefabs/zm/zm_core/barricade_reciever_wood.map"
GUN_PIECE = "_prefabs/zm/zm_core/spawnable_weapon_{}.map"  # it faces along its own Y, and hangs 1.5 in front of the wall
WINDOW_LOW, WINDOW_HIGH = L.FLOOR + 35, L.FLOOR + 106  # the hole the stock window piece is made for
# Behind each window is a platform level with the trailer floor, where zombies climb out of the ground.
# It has to be about 112 deep. The one by A2 is where the path to the field will go, so move one of
# them before adding field_zone to BUILT
PENS = {"A1": (-712, 320, -504, 432), "A2": (-1344, 16, -1216, 240)}  # north of its window, and west of it

STEP_UP, JUMP, TALL = 18, 39 + 18, 72  # what a player can step up, jump onto, and fit under


# --- Shapes on the 8-unit grid ------------------------------------------------------------

def cells(rect):
    x1, y1, x2, y2 = rect[:4]
    return {(i, j) for i in range((x1 - L.GX) // 8, (x2 - L.GX) // 8) for j in range((y1 - L.GY) // 8, (y2 - L.GY) // 8)}


def grow(area, by):
    n = by // 8
    rim = [(i, j) for i, j in area if not {(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)} <= area]
    return area | {(i + a, j + b) for i, j in rim for a in range(-n, n + 1) for b in range(-n, n + 1)}


def rects(area):
    """Cover an area with a few big rectangles that don't overlap."""
    left, out = set(area), []
    while left:
        i, j = min(left, key=lambda c: (c[1], c[0]))
        best = None
        for wide_first in (True, False):
            w = h = 1
            for wide in (wide_first, not wide_first):
                while wide and all((i + w, j + b) in left for b in range(h)):
                    w += 1
                while not wide and all((i + a, j + h) in left for a in range(w)):
                    h += 1
            if best is None or w * h > best[0] * best[1]:
                best = w, h
        w, h = best
        left -= {(i + a, j + b) for a in range(w) for b in range(h)}
        out.append((L.GX + 8 * i, L.GY + 8 * j, L.GX + 8 * (i + w), L.GY + 8 * (j + h)))
    return out


# --- The blocks ---------------------------------------------------------------------------

def facing(x, y, to):
    return round(degrees(atan2(to[1] - y, to[0] - x))) % 360


def build():
    """The text of blocks.map."""
    world, things = [], []

    def add(name, rect, low, high, paint=SOLID):
        world.append(M.block(f"{name} {rect} {low}", (*rect[:2], low, *rect[2:4], high), paint))

    def thing(kind, name, blocks=(), **keys):
        things.append(M.entity(f"{kind} {name}", {"classname": kind, **keys}, blocks))

    zones = [z for z in L.ZONES if z.key in BUILT]
    doors = [d for d in L.DOORS if d.a in BUILT and d.b in BUILT]
    ground = {z.key: set().union(*map(cells, z.ground)) for z in zones}
    open_ground = set().union(*ground.values(), *(cells(d[4:8]) for d in doors))
    near = grow(open_ground, EDGE)
    here = lambda rect: bool(cells(rect) & open_ground)
    trailers = [b for b in L.TRAILERS if cells(b[1:5]) & near]
    homes = [b for b in trailers if b.kind == "open"]
    inside = set().union(*(cells(b[1:5]) for b in homes))
    bodies = set().union(*(cells(b[1:5]) for b in trailers))
    windows = {k: r for k, r in L.WINDOWS.items() if cells(r) & inside}
    pens = {k: PENS[k] for k in windows}
    for k, r in pens.items():
        if cells(r) & (open_ground | bodies):
            sys.exit(f"The platform behind window {k} is in the way of something. Move it, or the ground beside it.")

    # The ground, and a wall around everything. Doors have the floor texture, even those that lead nowhere yet
    edge = near - open_ground - bodies - set().union(*map(cells, pens.values()))
    later = edge & set().union(*(cells(d[4:8]) for d in L.DOORS))
    spread = [(L.GX + 8 * i, L.GY + 8 * j) for i, j in near | bodies]
    low, high = (tuple(f(p[k] for p in spread) for k in (0, 1)) for f in (min, max))
    floor = (*(v - 128 for v in low), *(v + 136 for v in high))
    add("ground", floor, -16, 0, (GROUND, HIDDEN, HIDDEN))
    for r in rects(edge - later):
        add("edge", r, 0, EDGE_TOP)
    for r in rects(later):
        add("door for later", r, 0, EDGE_TOP, DOOR)
    for r in rects(edge):
        add("edge clip", r, EDGE_TOP, CLIP_TOP, CLIP)

    # Trailers. The ones you can enter have a raised floor, walls with holes, and a roof
    for b in trailers:
        if b.kind != "open":
            add("closed trailer", b[1:5], 0, L.ROOF)
            continue
        add("trailer floor", b[1:5], 0, L.FLOOR, FLOORED)
        add("trailer roof", b[1:5], L.CEILING, L.ROOF, WALL)
    holes = [(r[1:5], L.FLOOR, DOOR_TOP) for r in L.DOORWAYS] + [(r, SILL, DOOR_TOP) for r in L.GLASS]
    holes = [h for h in holes if cells(h[0]) & inside] + [(r, WINDOW_LOW, WINDOW_HIGH) for r in windows.values()]
    walls = inside - set().union(*(cells(r) for r in L.ROOMS), *(cells(h[0]) for h in holes))
    for r in rects(walls):
        add("trailer wall", r, L.FLOOR, L.CEILING, WALL)
    inner = [(a, b) for a, b in zip(L.INNER_WALLS[::2], L.INNER_WALLS[1::2]) if cells(a) & inside]
    for a, b in inner:
        add("inner wall", a, L.FLOOR, L.CEILING, WALL)
        add("inner wall", b, L.FLOOR, L.CEILING, WALL)
        holes.append(((a[0], a[3], a[2], b[1]), L.FLOOR, DOOR_TOP))
    for r, bottom, top in holes:
        if bottom > L.FLOOR:
            add("under a window", r, L.FLOOR, bottom, WALL)
        add("over a hole", r, top, L.CEILING, WALL)
        if bottom == SILL:
            add("glass", r, bottom, top, CLIP)

    # Decks, steps and rails
    for b in L.RAISED:
        if here(b[1:5]):
            add("deck", b[1:5], 0, b.height, FLOORED)
    for b in L.STEPS:
        if here(b[1:5]):
            for k in range(6):
                near_side, far_side = 16 * k, 16 * k + 16
                r = {"w": (b.x2 - far_side, b.y1, b.x2 - near_side, b.y2), "n": (b.x1, b.y1 + near_side, b.x2, b.y1 + far_side),
                     "s": (b.x1, b.y2 - far_side, b.x2, b.y2 - near_side)}[b.kind]
                add("step", r, 0, 8 * k + 8, FLOORED)
    for r in L.RAILS:
        if here(r):
            add("rail", r, L.FLOOR, L.FLOOR + 32, WALL)

    # Cars, boats, tables and the rest, with an invisible block on top so nobody can stand on them
    for b in L.PROPS:
        if here(b[1:5]):
            add("prop", b[1:5], 0, b.height)
            add("prop clip", b[1:5], b.height, CLIP_TOP, CLIP)

    # A door is a pile of junk: a block to see, a clip that stops everyone, and places to press the button
    for d in doors:
        name, r = f"door_{d.n}", d[4:8]
        solid = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1}
        thing("script_brushmodel", f"{name} pile", [M.block(f"{name} pile", (*r[:2], 0, *r[2:], EDGE_TOP), DOOR)], **solid)
        thing("script_brushmodel", f"{name} clip", [M.block(f"{name} clip", (*r[:2], 0, *r[2:], CLIP_TOP), CLIP)], script_noteworthy="clip", **solid)
        across = d.x2 - d.x1 > d.y2 - d.y1
        start, end = (d.x1, d.x2) if across else (d.y1, d.y2)
        parts = max(1, round((end - start) / 160))
        cuts = [start + round((end - start) * k / parts / 8) * 8 for k in range(parts + 1)]
        for side, (a, b) in enumerate(((d.y1 - 64, d.y1), (d.y2, d.y2 + 64)) if across else ((d.x1 - 64, d.x1), (d.x2, d.x2 + 64))):
            for k, (p, q) in enumerate(zip(cuts, cuts[1:])):
                box = (p, a, 0, q, b, EDGE_TOP) if across else (a, p, 0, b, q, EDGE_TOP)
                thing("trigger_use", f"{name} {side} {k}", [M.block(f"{name} trigger {side} {k}", box, "trigger")], script_flag=f"{name}_open",
                      target=name, targetname="zombie_debris", zombie_cost=d.cost, cursorhint="HINT_ACTIVATE")

    # Zones tell the game where players may be. Anyone outside them dies after a few seconds
    red = {"_color": "1 0 0"}
    for z in zones:
        close = grow(ground[z.key], EDGE)
        for r in [*z.ground, *(b[1:5] for b in homes if cells(b[1:5]) & close), *(d[4:8] for d in doors if d.a == z.key)]:
            thing("info_volume", f"{z.key} {r}", [M.block(f"{z.key} {r}", (*r[:2], 0, *r[2:4], CLIP_TOP), "volume")],
                  script_noteworthy="player_volume", target=f"{z.key}_spawners", targetname=z.key)
        home = L.home_of(z.key)
        for s in L.SPAWNS[z.key]:
            spot = {"script_noteworthy": "riser_location", "targetname": f"{z.key}_spawners", **red}
            if s.how == "ground":
                thing("script_struct", s.name, angles=f"0 {facing(s.x, s.y, home)} 0", origin=f"{s.x} {s.y} 0", script_string="find_flesh", **spot)
                continue
            # The stock window piece goes 12 behind the outside of the wall, and faces out along its own Y
            hole, pen, entry = windows[s.name], pens[s.name], f"entry_{s.name.lower()}"
            mx, my = (hole[0] + hole[2]) // 2, (hole[1] + hole[3]) // 2
            if pen[1] >= hole[3]:
                out, turn, fx, fy = (0, 1), 0, mx, hole[3]
            else:
                out, turn, fx, fy = (-1, 0), 90, hole[0], my
            at = lambda n: (fx + (n - 12) * out[0], fy + (n - 12) * out[1])
            thing("misc_prefab", s.name, angles=f"0 {turn} 0", model=WINDOW_PIECE, origin="{} {} {}".format(*at(0), L.FLOOR), script_string=entry)
            thing("script_struct", s.name, angles=f"0 {(turn + 270) % 360} 0", origin="{} {} {}".format(*at(84), L.FLOOR), script_string=entry, **spot)
            # Zombies can only plan a path where the compiler finds something standing, so give the platform a marker
            beside = at(84)[0] + 48 * abs(out[1]), at(84)[1] + 48 * abs(out[0])
            thing("node_pathnode", s.name, origin="{} {} {}".format(*beside, L.FLOOR + 4), _color="1 0 1")
            x1, y1, x2, y2 = pen
            add("platform", pen, 0, L.FLOOR, FLOORED)
            middle = (x1 + 8, y1, x2 - 8, y2 - 8) if turn == 0 else (x1 + 8, y1 + 8, x2, y2 - 8)
            for r in rects(cells(pen) - cells(middle)):
                add("platform wall", r, L.FLOOR, DOOR_TOP, WALL)
        # Where someone who died comes back in co-op. The name has to match the zone
        thing("script_struct", f"{z.key} respawn", angles="0 90 0", origin=f"{home[0]} {home[1]} 28", radius=2000, script_int=2000,
              script_noteworthy=z.key, target=f"{z.key}_respawn", targetname="player_respawn_point", **red)
        for k, (a, b) in enumerate(((-48, -48), (48, -48), (-48, 48), (48, 48))):
            thing("script_struct", f"{z.key} respawn {k}", angles="0 90 0", origin=f"{home[0] + a} {home[1] + b} 28", radius=32,
                  targetname=f"{z.key}_respawn", **red)

    for g in L.GUNS:
        if g.zone in BUILT:
            x, y = g.x + 1.5 * round(cos(radians(g.yaw))), g.y + 1.5 * round(sin(radians(g.yaw)))
            thing("misc_prefab", g.name, angles=f"0 {(g.yaw + 270) % 360} 0", model=GUN_PIECE.format(g.piece), origin=f"{x:g} {y:g} 0")

    first = M.entity("world", {"classname": "worldspawn", "fsi": "default", "gravity": 800, "lutmaterial": "luts_t7_default"}, world)
    return M.document([first, *things])


# --- Checks: read the file back and walk around in it -------------------------------------

def solids_of(entities, doors_open):
    """Everything that stops a player, as boxes."""
    out = []
    for e in entities:
        keys = M.keys_of(e)
        kind = keys["classname"]
        if kind == "worldspawn" or (kind == "script_brushmodel" and not doors_open):
            out += [M.bounds(corners) for corners, textures in M.blocks_of(e) if "sky" not in textures]
    return out + [(*r[:2], L.FLOOR, *r[2:], L.CEILING) for r in L.WINDOWS.values()]  # boarded up


class Walker:
    def __init__(self, solids):
        self.columns, slab = {}, max(solids, key=lambda s: (s[3] - s[0]) * (s[4] - s[1]))
        self.slab = slab
        for x1, y1, z1, x2, y2, z2 in solids:
            if (x1, y1, z1, x2, y2, z2) != slab:
                for c in cells((int(x1), int(y1), int(x2), int(y2))):
                    self.columns.setdefault(c, []).append((z1, z2))

    def stands(self, i, j, z, climb):
        """Heights a player's feet could be at here, coming from height z."""
        x, y = L.GX + 8 * i, L.GY + 8 * j
        flat = self.slab[0] <= x - 16 and x + 16 <= self.slab[3] and self.slab[1] <= y - 16 and y + 16 <= self.slab[4]
        spans = {s for a in range(i - 2, i + 2) for b in range(j - 2, j + 2) for s in self.columns.get((a, b), ())}
        tops = {t for _, t in spans if t <= z + climb} | ({0} if flat else set())
        return [t for t in tops if not any(a < t + TALL and b > t for a, b in spans)] if flat else [None]

    def explore(self, x, y, climb):
        """Every place that can be reached from here, as {(i, j): heights}."""
        i, j = L.cell(x, y)
        todo, seen = [(i, j, 0)], {(i, j): {0}}
        while todo:
            i, j, z = todo.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                for t in self.stands(a, b, z, climb):
                    if t is None:
                        return None  # walked off the edge of the world
                    if t not in seen.setdefault((a, b), set()):
                        seen[a, b].add(t)
                        todo.append((a, b, t))
        return {c: heights for c, heights in seen.items() if heights}


def check(text):
    """Problems with the finished file. Must be empty."""
    problems = []
    _, entities = M.split(text)
    keys = [M.keys_of(e) for e in entities]
    solid, seen = [], 0
    for e, k in zip(entities, keys):
        for corners, textures in M.blocks_of(e):
            seen += 1
            box = M.bounds(corners) if corners else (0,) * 6
            if len(corners) != 8 or len(textures) != 6 or min(box[n + 3] - box[n] for n in range(3)) < 1:
                problems.append(f"A block in {k['classname']} is not a closed box: {box}")
            if k["classname"] == "worldspawn" and CLIP not in textures:
                solid.append(box)
    if problems:
        return problems, seen, {}  # no point walking around in a broken file
    for n, a in enumerate(solid):
        for b in solid[n + 1:]:
            if all(a[k] < b[k + 3] and b[k] < a[k + 3] for k in range(3)):
                problems.append(f"Two blocks overlap: {a} and {b}")

    areas = [(k["targetname"], M.bounds(M.blocks_of(e)[0][0])) for e, k in zip(entities, keys) if k["classname"] == "info_volume"]
    doors = [d.n for d in L.DOORS if d.a in BUILT and d.b in BUILT]
    start = L.home_of(BUILT[0])
    reach = {}
    for opened in (False, True):
        state = "open" if opened else "shut"
        walker = Walker(solids_of(entities, opened))
        got = walker.explore(*start, STEP_UP)
        if got is None:
            problems.append(f"With the doors {state}, a player can walk off the edge")
            continue
        want = L.flood(L.shrink(L.walk_grid(doors if opened else [])), *start)
        want = {(i, j) for j, row in enumerate(want) for i, v in enumerate(row) if v}
        reach[opened] = got
        for spots, what in ((want - set(got), "should be reachable but isn't"), (set(got) - want, "can be reached but shouldn't be")):
            if spots:
                i, j = min(spots)
                problems.append(f"With the doors {state}, ({L.GX + 8 * i}, {L.GY + 8 * j}) {what}, and {len(spots) - 1} more")
        jumps = walker.explore(*start, JUMP)
        if jumps is None:
            problems.append(f"With the doors {state}, a player can jump out of the map")
            continue
        lost = [(i, j) for i, j in jumps if not any(a[0] <= L.GX + 8 * i <= a[3] and a[1] <= L.GY + 8 * j <= a[4] for _, a in areas)]
        if lost:
            problems.append(f"With the doors {state}, a player can get outside every zone at {len(lost)} spots, such as "
                            f"({L.GX + 8 * lost[0][0]}, {L.GY + 8 * lost[0][1]})")
    for k in keys:
        if "/spawnable_weapon_" not in k.get("model", "") or not reach.get(True):
            continue
        x, y, _ = map(float, k["origin"].split())
        turn = radians(int(k["angles"].split()[1]) + 90)
        dx, dy = round(cos(turn)), round(sin(turn))
        for side in (-24, 0, 24):
            px, py = x - side * dy, y + side * dx
            behind = [b for b in solid if b[0] <= px - 2 * dx <= b[3] and b[1] <= py - 2 * dy <= b[4]]
            hung = all(any(b[2] <= height <= b[5] for b in behind) for height in range(40, 67))
            buried = any(b[0] < px < b[3] and b[1] < py < b[4] and b[2] < 66 and b[5] > 40 for b in solid)
            if not hung or buried or 0 not in reach[True].get(L.cell(px + 24 * dx, py + 24 * dy), set()):
                problems.append(f"The gun at {k['origin']} is not on a wall you can walk up to")
                break
    for k in keys:
        if k["classname"] != "script_struct" or not reach.get(True):
            continue
        x, y, z = map(float, k["origin"].split())
        where = reach[True].get(L.cell(x, y), set())
        if k.get("script_noteworthy") == "riser_location" and (z in where) != (k["script_string"] == "find_flesh"):
            problems.append(f"The zombie spawn at {k['origin']} is in the wrong place")
        if "respawn" in k["targetname"] and 0 not in where:
            problems.append(f"The respawn point at {k['origin']} is blocked")
    return problems, seen, reach


# --- Setup: fit the template's own map around the blocks -----------------------------------

FACING = 180  # the way players look when the game starts
# Stock machines in the template, by file name: which item in layout.py they are, how far to turn them
# so they face the right way, how high they sit above the floor, and how far east to nudge them.
# The box is about 100 wide, so at the spot in layout.py it would stick into the wall
MACHINES = {
    "vending_revive_struct": ("Quick Revive", 90, 0, 0), "vending_juggernaut_struct": ("Juggernog", 90, 0, 0),
    "vending_sleight_struct": ("Speed Cola", 90, 0, 0), "vending_doubletap_struct": ("Double Tap", 90, 0, 0),
    "vending_weapon_upgrade_spawnable": ("Pack-a-Punch", 180, 0, 0), "power_switch": ("Power switch", 90, 1, 0),
    "buyable_magic_box_start": ("Mystery box, first spot", 270, -0.5, 28),
}


def setup(text):
    """Turn the untouched template into our map. Returns the new text and a list of what changed."""
    header, entities = M.split(text)
    known = {WALL, GROUND, "sky"}
    if any(set(textures) - known for _, textures in M.blocks_of(entities[0])) or f"{NAME}/blocks.map" in text:
        sys.exit("This map has already been changed from the template, so setup would undo work. Nothing was written.")

    # Room for the whole park, so this never has to be done again
    pad, low, high = 512, -64, 1024
    x1, y1, x2, y2 = L.GX - pad, L.GY - pad, L.GX + 8 * L.GW + pad, L.GY + 8 * L.GH + pad
    sky = [(x1 - 32, y1 - 32, low - 32, x2 + 32, y2 + 32, low), (x1 - 32, y1 - 32, high, x2 + 32, y2 + 32, high + 32),
           (x1 - 32, y1 - 32, low, x1, y2 + 32, high), (x2, y1 - 32, low, x2 + 32, y2 + 32, high),
           (x1, y1 - 32, low, x2, y1, high), (x1, y2, low, x2, y2 + 32, high)]
    volumes = {"volume_sun": ("sun_volume", 128, 896), "umbra_volume": ("umbra_volume", 256, 832), "volume_fpstool": ("volume_fpstool", 384, 768)}
    middle = sum(s.x for s in L.STARTS) // len(L.STARTS)
    rows = {"-256": 0, "-320": -64}
    columns = {}
    out, notes = [], []
    for e in entities:
        k = M.keys_of(e)
        kind, model = k["classname"], k.get("model", "").split("/")[-1].removesuffix(".map")
        move = None
        if kind == "worldspawn":
            e = M.with_blocks(e, [M.block(f"sky {n}", box, "sky") for n, box in enumerate(sky)])
            notes.append("took out the template's test room and built a bigger sky")
        elif kind in volumes:
            paint, inset, top = volumes[kind]
            e = M.with_blocks(e, [M.block(kind, (x1 + inset, y1 + inset, low, x2 - inset, y2 - inset, top), paint)])
        elif kind == "info_volume" or k.get("script_noteworthy") == "riser_location" or model in ("barricade_reciever_wood", "spawnable_weapon_shotgun_pump"):
            continue  # blocks.map has its own zones, spawns, windows and guns
        elif kind == "info_player_start":
            move = middle, L.STARTS[0].y, 40, FACING
        elif k.get("targetname") == "player_respawn_point":
            move = middle, L.STARTS[0].y - 32, 28, FACING
        elif k.get("targetname") == "initial_spawn_points":
            x, y, _ = k["origin"].split()
            n = columns.setdefault(x, len(columns))
            move = L.STARTS[n].x, L.STARTS[n].y + rows[y], 28, FACING
        elif k.get("targetname") == "intermission":
            move = 200, -340, 220, 150  # the slow camera move after a game ends
        elif k.get("targetname") == "intermission_b":
            move = 200, 380, 220, 200
        elif model in MACHINES:
            name, turn, up, east = MACHINES[model]
            item = next(i for i in L.ITEMS if i.name == name)
            indoors = any(b.x1 <= item.x <= b.x2 and b.y1 <= item.y <= b.y2 for b in L.TRAILERS)
            move = item.x + east, item.y, up + (L.FLOOR if indoors else 0), (item.yaw + turn) % 360
        if move:
            e = M.with_keys(e, {"origin": "{:g} {:g} {:g}".format(*move[:3]), "angles": f"0 {move[3]} 0"})
            notes.append(f"moved {model or k.get('targetname') or kind} to {move[0]:g}, {move[1]:g}")
        out.append(e)
    out.append(M.entity("our blocks", {"classname": "misc_prefab", "angles": "0 0 0", "model": f"_prefabs/zm/{NAME}/blocks.map", "origin": "0 0 0"}))
    notes.append("placed blocks.map")
    return M.document(out, header), notes


def check_setup(text, reach):
    problems = []
    for k in map(M.keys_of, M.split(text)[1]):
        x, y, _ = map(float, k.get("origin", "0 0 0").split())
        if k.get("targetname") == "initial_spawn_points" or k["classname"] == "info_player_start":
            if 0 not in reach[False].get(L.cell(x, y), set()):
                problems.append(f"The player start at {k['origin']} is blocked")
    return problems


def main():
    text = build()
    problems, blocks, reach = check(text)
    if not problems and "setup" in sys.argv:
        if not MAIN.exists():
            sys.exit(f"{MAIN.relative_to(L.ROOT)} is not here yet. Create the map in the launcher, then run sync.ps1 import.")
        new, notes = setup(MAIN.read_text(encoding="utf-8"))
        problems = check_setup(new, reach)
    if problems:
        sys.exit("PROBLEMS, so nothing was written:\n  " + "\n  ".join(problems))
    BLOCKS.parent.mkdir(parents=True, exist_ok=True)
    BLOCKS.write_text(text, encoding="utf-8", newline="\r\n")
    print(f"Wrote {BLOCKS.relative_to(L.ROOT)}: {blocks} blocks. Every check passed.")
    if "setup" in sys.argv:
        MAIN.write_text(new, encoding="utf-8", newline="\r\n")
        print(f"Changed {MAIN.relative_to(L.ROOT)}:\n  " + "\n  ".join(notes))
    print("The map script needs one line for each door:")
    for d in L.DOORS:
        if d.a in BUILT and d.b in BUILT:
            print(f'  zm_zonemgr::add_adjacent_zone( "{d.a}", "{d.b}", "door_{d.n}_open" );')


if __name__ == "__main__":
    main()

"""Build the map for Radiant, the level editor, from the sizes in tools/layout.py.

  py tools/greybox.py         writes map/prefabs/blocks.map (everything you can bump into, buy or be
                              chased by) and map/prefabs/looks.map (what it all looks like)
  py tools/greybox.py setup   for a fresh import: clears the template's test room out of the main map,
                              makes its sky big enough, and puts blocks.map in

Mappers call the first part a greybox: the real sizes, doors and spawns. The looks are in tools/looks.py.
Both commands check their own work and write nothing if something is wrong.
"""
import sys
from math import atan2, cos, degrees, hypot, radians, sin

import layout as L
import library
import light
import looks as K
import mapfile as M

NAME = "zm_dead_end_acres"
BLOCKS, LOOKS = (L.ROOT / "map" / "prefabs" / f"{n}.map" for n in ("blocks", "looks"))
MAIN = L.ROOT / "map" / f"{NAME}.map"
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / f"{NAME}.gsc"

HIDDEN, CLIP = "caulk", "clip"  # "caulk" is for sides nobody sees, and "clip" is an invisible wall
EDGE, EDGE_TOP, CLIP_TOP = 16, 96, 320  # the fence around the map, and how high its invisible part goes
DOOR_TOP, SILL = L.FLOOR + 96, L.FLOOR + 32
BUTTONS, HANGS = ("burger_reach_", "burger_door", "novel_reach", "snack_machine", "ring_center", "lander_pad"), 40  # the same height as in dea_button.gsc
REACH = 40  # how far the button of a gate comes out on both sides

CORE = "_prefabs/zm/zm_core/{}.map"  # Treyarch's own pieces
HOLE = 35, 106  # how high the gap for their boarded-up window starts and ends
PEN_WIDE, PEN_DEEP, PEN_TOP = 144, 112, 128  # the room behind each window, where zombies climb up
# Their machines: file, how far to turn it so it faces the right way, and how high it sits above the floor
MACHINES = {
    "Quick Revive": ("vending_revive_struct", 90, 0), "Juggernog": ("vending_juggernaut_struct", 90, 0),
    "Speed Cola": ("vending_sleight_struct", 90, 0), "Double Tap": ("vending_doubletap_struct", 90, 0),
    "Stamin-Up": ("vending_marathon_struct", 90, 0), "Mule Kick": ("vending_additionalprimaryweapon_struct", 90, 0),
    "Deadshot": ("vending_deadshot_struct", 90, 0),
    "Pack-a-Punch": ("vending_weapon_upgrade_spawnable", 180, 0), "Second Pack-a-Punch": ("vending_weapon_upgrade_spawnable", 180, 0),
    "Third Pack-a-Punch": ("vending_weapon_upgrade_spawnable", 180, 0),
}
UNDRAWN = {"ar_cqb": "wpn_t7_ar_talon_world"}  # wall guns whose chalk outline is missing from the Mod Tools
STAND = 14  # the mystery box sits on a stand this high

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


def faces_out(rect, area):
    """For the south, east, north and west side of a rectangle: does it look out of this area?"""
    x1, y1, x2, y2 = rect
    strips = (x1, y1 - 8, x2, y1), (x2, y1, x2 + 8, y2), (x1, y2, x2, y2 + 8), (x1 - 8, y1, x1, y2)
    return [not cells(s) & area for s in strips]


def facing(x, y, to):
    return round(degrees(atan2(to[1] - y, to[0] - x))) % 360


def step(yaw):
    return round(cos(radians(yaw))), round(sin(radians(yaw)))


class Pen:
    """A boarded-up window in a closed trailer, and the little room behind it."""
    def __init__(self, name):
        self.name, self.hole = name, L.WINDOWS[name]
        x1, y1, x2, y2 = self.hole
        self.trailer = b = next(b for b in L.TRAILERS if b.x1 <= x1 and x2 <= b.x2 and b.y1 <= y1 and y2 <= b.y2)
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        self.into = (0, 1) if y1 == b.y1 else (0, -1) if y2 == b.y2 else (1, 0) if x1 == b.x1 else (-1, 0)
        dx, dy = self.into
        self.fx, self.fy = (mx, y2 if dy > 0 else y1) if dy else (x2 if dx > 0 else x1, my)  # inner side of the wall
        half = PEN_WIDE // 2
        far = self.at(PEN_DEEP)
        self.room = (mx - half, min(self.fy, far[1]), mx + half, max(self.fy, far[1])) if dy else (min(self.fx, far[0]), my - half, max(self.fx, far[0]), my + half)
        self.turn = (degrees(atan2(dy, dx)) - 90) % 360

    def at(self, n):
        """A spot this far behind the wall."""
        return self.fx + n * self.into[0], self.fy + n * self.into[1]


# --- The blocks ---------------------------------------------------------------------------

def build():
    """The text of blocks.map, and what tools/looks.py needs to know to dress it."""
    world, things = [], []

    def add(name, rect, low, high, paint):
        world.append(M.block(f"{name} {rect} {low}", (*rect[:2], low, *rect[2:4], high), paint))

    def thing(kind, name, blocks=(), **keys):
        things.append(M.entity(f"{kind} {name}", {"classname": kind, **keys}, blocks))

    def piece(name, file, x, y, z, turn, **keys):
        thing("misc_prefab", name, angles=f"0 {turn % 360:g} 0", model=CORE.format(file), origin=f"{x:g} {y:g} {z:g}", **keys)

    ground = {z.key: set().union(*map(cells, z.ground)) for z in L.ZONES}
    open_ground = set().union(*ground.values(), *(cells(d[4:8]) for d in L.DOORS))
    homes = [b for b in L.TRAILERS if b.kind == "open"]
    inside = set().union(*(cells(b[1:5]) for b in homes))
    bodies = set().union(*(cells(b[1:5]) for b in L.TRAILERS))
    pens = [Pen(name) for name in L.WINDOWS]

    for n, r in enumerate(K.LAND):
        add(f"ground {n}", r, -16, 0, (K.GRASS, *(K.SOIL,) * 4, HIDDEN))
    add("pier", K.PIER, -8, 0, K.DECK)

    # A fence around everything, or an invisible wall where you can look out over the lake
    left, fences = grow(open_ground, EDGE) - open_ground - bodies, []
    lake = {(i, j) for i, j in left if K.on_the_lake(L.GX + 8 * i + 4, L.GY + 8 * j + 4)}
    for r in rects(lake):
        add("lake edge", r, 0, CLIP_TOP, CLIP)
    left -= lake
    for z in L.ZONES:
        mine = left & grow(ground[z.key] | set().union(*(cells(d[4:8]) for d in L.DOORS if d.a == z.key), set()), EDGE)
        left -= mine
        clear = {c for r in K.SEE_THROUGH for c in cells(r)}  # where a window looks out over it
        for r in rects(mine - clear) + rects(mine & clear):
            kind = "chain" if cells(r) <= clear else K.FENCES[z.key]
            fences.append((kind, r))
            paint = K.FENCE_PAINT.get(kind)
            if paint:
                add("fence", r, 0, EDGE_TOP, paint)
            add("fence clip", r, EDGE_TOP if paint else 0, CLIP_TOP, CLIP)

    # Trailers you can't enter. Some have a boarded-up window with a little room behind it
    for b in (b for b in L.TRAILERS if b.kind != "open"):
        whole, out = cells(b[1:5]), K.siding(b.name)
        mine = [p for p in pens if p.trailer is b]
        rooms, gaps = (set().union(set(), *(cells(getattr(p, k)) for p in mine)) for k in ("room", "hole"))
        for low, high, gone in ((0, HOLE[0], rooms), (HOLE[0], HOLE[1], rooms | gaps), (HOLE[1], PEN_TOP, rooms), (PEN_TOP, L.ROOF, set())) if mine else ((0, L.ROOF, set()),):
            for r in rects(whole - gone):
                add(f"closed trailer {b.name}", r, low, high, (K.ROOFING, *(out if o else K.GLOOM for o in faces_out(r, whole)), K.GLOOM))

    # Trailers you can enter have a raised floor, walls with holes, and a roof
    for b in homes:
        out, look, up = K.siding(b.name), K.INSIDE[b.name], L.LIFT.get(b.name, 0)
        sides = [out if o else HIDDEN for o in faces_out(b[1:5], inside)]
        if up:  # what holds it up is drawn by the looks, inside this invisible block
            add("under a raised trailer", b[1:5], 0, up, CLIP)
        add("trailer floor", b[1:5], up, up + L.FLOOR, (look.floor, *sides, HIDDEN))
        add("trailer roof", b[1:5], up + L.CEILING, up + L.ROOF, (K.ROOFING, *sides, look.ceiling))

    def home(r):
        return next(b for b in homes if cells(r) & cells(b[1:5]))

    def wall(name, r, low, high):
        b = home(r)
        out, look, up = K.siding(b.name), K.INSIDE[b.name], L.LIFT.get(b.name, 0)
        sides = [out if o else look.wall for o in faces_out(r, inside)]
        add(name, r, up + low, up + high, (look.wall, *sides, look.wall))

    holes = [(r[1:5], L.FLOOR, DOOR_TOP) for r in L.DOORWAYS] + [(r, SILL, DOOR_TOP) for r in L.GLASS]
    walls = inside - set().union(*(cells(r) for r in L.ROOMS), *(cells(h[0]) for h in holes))
    for r in rects(walls):
        wall("trailer wall", r, L.FLOOR, L.CEILING)
    for a, b in zip(L.INNER_WALLS[::2], L.INNER_WALLS[1::2]):
        wall("inner wall", a, L.FLOOR, L.CEILING)
        wall("inner wall", b, L.FLOOR, L.CEILING)
        holes.append(((a[0], a[3], a[2], b[1]), L.FLOOR, DOOR_TOP))
    for r, bottom, top in holes:
        if bottom > L.FLOOR:
            wall("under a window", r, L.FLOOR, bottom)
        wall("over a hole", r, top, L.CEILING)
        if bottom == SILL:
            up = L.LIFT.get(home(r).name, 0)
            add("glass", r, up + bottom, up + top, CLIP)

    # The rink: Treyarch's slippery clip, one unit thick, on top of the floor, and something solid behind the round corners
    behind = set().union(*map(cells, L.BEHIND_BOARDS))
    for r in L.BEHIND_BOARDS:
        add("behind the boards", r, L.FLOOR, L.CEILING, CLIP)
    for r in rects(cells(L.RINK) - behind - set().union(*map(cells, L.MATS))):
        add("slippery ice", r, L.FLOOR, L.FLOOR + 1, "clip_slick")
    for n, (x, y) in enumerate((L.RINK[:2], L.RINK[2:])):
        thing("script_struct", f"rink corner {n}", targetname="rink_corner", origin=f"{x} {y} {L.FLOOR}", angles="0 0 0")
    for n, (x1, y1, x2, y2) in enumerate(L.MATS):
        thing("script_struct", f"rink mat {n}", targetname="rink_mat", origin=f"{(x1 + x2) // 2} {(y1 + y2) // 2} {L.FLOOR}", angles="0 0 0")

    # Decks, steps and rails
    for b in L.RAISED:
        add("deck", b[1:5], 0, b.height, K.SOFT if b.kind == "ring" else K.DECK)
    for b in L.STEPS:
        rises, long = b.height // 8, b.x2 - b.x1 if b.kind in "ew" else b.y2 - b.y1
        for k in range(rises):
            near, far = 16 * k, 16 * k + 16 if k < rises - 1 else long
            r = {"w": (b.x2 - far, b.y1, b.x2 - near, b.y2), "n": (b.x1, b.y1 + near, b.x2, b.y1 + far),
                 "s": (b.x1, b.y2 - far, b.x2, b.y2 - near), "e": (b.x1 + near, b.y1, b.x1 + far, b.y2)}[b.kind]
            add("step", r, 0, 8 * k + 8, K.DECK)
    for r in L.RAILS:
        low = r[4] if len(r) > 4 else L.FLOOR
        add("rail", r[:4], 0 if low > TALL else low, low + 32, CLIP)  # nobody should fit underneath a high one
    for r in L.ROPES:  # the looks draw the railings and the ropes
        add("rope", r, L.FLOOR, L.FLOOR + 32, CLIP)

    # Cars, boats, tables and the rest. The blocks are invisible, and the looks go inside them
    for b in L.PROPS:
        room = L.floor_at(b.x1 + 4, b.y1 + 4) if any(t.kind == "open" and t.x1 <= b.x1 < t.x2 and t.y1 <= b.y1 < t.y2 for t in L.TRAILERS) else 0
        if b.turn and b.kind != "net":
            world.append(M.prism(f"prop {b.name}", L.outline(b), "z", 0, CLIP_TOP, CLIP, ghost=False))
        else:
            add("prop", b[1:5], room, room + L.CEILING - L.FLOOR if room else CLIP_TOP, CLIP)
    for y in L.YARDS:
        add("yard", y[:4], 0, CLIP_TOP, CLIP)

    # A door is a gate you can't miss: something to see, a clip that stops everyone, and places to press the button
    for d in L.DOORS:
        name, r = f"door_{d.n}", d[4:8]
        solid = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1}
        thing("script_brushmodel", f"{name} pile", K.gate(d), **solid)
        thing("script_brushmodel", f"{name} clip", [M.block(f"{name} clip", (*r[:2], 0, *r[2:], CLIP_TOP), CLIP)], script_noteworthy="clip", **solid)
        across = d.x2 - d.x1 > d.y2 - d.y1
        start, end = (d.x1, d.x2) if across else (d.y1, d.y2)
        # One button for both sides, the way Treyarch does it. Its middle hangs in the gap under the gate's top rail, because the
        # game only sells you something if you can see the middle of its button. check() makes sure of that
        a, b = (d.y1 - REACH, d.y2 + REACH) if across else (d.x1 - REACH, d.x2 + REACH)
        box = (start, a, 0, end, b, sum(K.SLOT)) if across else (a, start, 0, b, end, sum(K.SLOT))
        thing("trigger_use", name, [M.block(f"{name} trigger", box, "trigger")], script_flag=f"{name}_open",
              target=name, targetname="zombie_debris", zombie_cost=d.cost, cursorhint="HINT_ACTIVATE")

    # Zones tell the game where players may be. Anyone outside them dies after a few seconds
    red = {"_color": "1 0 0"}
    for z in L.ZONES:
        close = grow(ground[z.key], EDGE)
        for r in [*z.ground, *(b[1:5] for b in homes if cells(b[1:5]) & close), *(d[4:8] for d in L.DOORS if d.a == z.key)]:
            thing("info_volume", f"{z.key} {r}", [M.block(f"{z.key} {r}", (*r[:2], 0, *r[2:4], CLIP_TOP), "volume")],
                  script_noteworthy="player_volume", target=f"{z.key}_spawners", targetname=z.key)
        home = L.home_of(z.key)
        for s in L.SPAWNS[z.key]:
            spot = {"script_noteworthy": "riser_location", "targetname": f"{z.key}_spawners", **red}
            if s.how != "window":  # out of the ground, or up through a trailer's floor
                thing("script_struct", s.name, angles=f"0 {facing(s.x, s.y, home)} 0", origin=f"{s.x} {s.y} {L.floor_at(s.x, s.y)}", script_string="find_flesh", **spot)
                continue
            pen, entry = next(p for p in pens if p.name == s.name), f"entry_{s.name.lower()}"
            piece(f"window {s.name}", "barricade_reciever_wood", *pen.at(-12), 0, pen.turn, script_string=entry)
            thing("script_struct", s.name, angles=f"0 {(pen.turn + 270) % 360:g} 0", origin="{} {} 0".format(*pen.at(72)), script_string=entry, **spot)
            # Zombies can only plan a path where the compiler finds something standing, so give the room a marker
            x, y = pen.at(72)
            thing("node_pathnode", s.name, origin=f"{x + 48 * abs(pen.into[1])} {y + 48 * abs(pen.into[0])} 4", _color="1 0 1")
        for h in (h for h in L.GATE_SPAWNS if h.zone == z.key):  # the second word is the gate that closes it. dea_campers.gsc reads that
            thing("script_struct", h.name, angles=f"0 {h.yaw} 0", origin=f"{h.x} {h.y} 0", script_string="find_flesh",
                  script_noteworthy=f"riser_location door_{h.door}_open", targetname=f"{z.key}_spawners", **red)
        # Where someone who died comes back in co-op. The name has to match the zone
        thing("script_struct", f"{z.key} respawn", angles="0 90 0", origin=f"{home[0]} {home[1]} 28", radius=2000, script_int=2000,
              script_noteworthy=z.key, target=f"{z.key}_respawn", targetname="player_respawn_point", **red)
        for k, (a, b) in enumerate(((-48, -48), (48, -48), (-48, 48), (48, 48))):
            thing("script_struct", f"{z.key} respawn {k}", angles="0 90 0", origin=f"{home[0] + a} {home[1] + b} 28", radius=32,
                  targetname=f"{z.key}_respawn", **red)

    # Perks, Pack-a-Punch, the mystery box and the guns. There is no power switch: Randy turns the power on
    for i in L.ITEMS:
        z = L.floor_at(i.x, i.y)
        if i.kind != "box":
            file, turn, up = MACHINES[i.name]
            piece(i.name, file, i.x, i.y, z + up, i.yaw + turn, script_string="zclassic_perks_start_room")
            if i.name == "Pack-a-Punch":  # only one of the three is ever there, and this is where it starts. dea_pack.gsc moves it
                thing("script_struct", "pack start", targetname="pack_start", origin=f"{i.x} {i.y} {z}", angles="0 0 0")
            continue
        # The game shuffles these when it starts, then puts the box at the first one with "start_chest" in its name
        chest = f"start_chest_{i.zone}" if i in L.box_starts() else f"{i.zone}_chest"
        place = {"angles": f"0 {(i.yaw + 270) % 360} 0", "origin": f"{i.x} {i.y} {z + STAND}"}
        add(f"{chest} stand clip", L.footprint(i), z, z + 144, CLIP)
        thing("script_struct", chest, script_noteworthy=chest, targetname="treasure_chest_use", zombie_cost=950, **place)
        thing("zbarrier_zmcore_MagicBox", chest, script_noteworthy=f"{chest}_zbarrier", **place, **K.MAGIC_BOX)
    for g in L.GUNS:  # each hangs 1.5 in front of the wall
        dx, dy = step(g.yaw)
        x, y, turn = g.x + 1.5 * dx, g.y + 1.5 * dy, {"angles": f"0 {(g.yaw + 270) % 360} 0"}
        if g.piece not in UNDRAWN:
            piece(g.name, f"spawnable_weapon_{g.piece}", x, y, 0, g.yaw + 270)
            continue
        # The same two markers as Treyarch's piece. The name goes on the wall instead of an outline
        thing("script_struct", f"{g.name} gun", model=UNDRAWN[g.piece], targetname=f"gun_{g.piece}", origin=f"{x + 3 * dy:g} {y - 3 * dx:g} 53", **turn)
        thing("script_struct", g.name, target=f"gun_{g.piece}", targetname="weapon_upgrade", zombie_weapon_upgrade=g.piece, origin=f"{x:g} {y:g} 56", **turn)
        world.extend(K.name_on_wall(g))

    # Traps, set up the way The Giant's are: a trigger where zombies walk, a switch at each end, and points for the effects
    for t in L.TRAPS:
        z = L.floor_at((t.x1 + t.x2) / 2, (t.y1 + t.y2) / 2)
        thing("trigger_multiple", t.key, [M.block(f"{t.key} zone", (t.x1, t.y1, z, t.x2, t.y2, z + EDGE_TOP), "trigger")], AI_AXIS=1, spawnflags=1, script_noteworthy=t.kind, script_flag_wait=t.flag, target=t.key, targetname="zombie_trap")
        middle = {"origin": f"{(t.x1 + t.x2) // 2} {(t.y1 + t.y2) // 2} {z + 32}"}
        thing("script_struct", f"{t.key} name", script_noteworthy=t.key, targetname=f"trap_{t.kind}", **middle)
        for n, (x, y, yaw) in enumerate(t.switches):
            dx, dy = step(yaw)
            up = L.floor_at(x + 28 * dx, y + 28 * dy)
            box = (*sorted((x - 24 * abs(dy), x + 24 * abs(dy) + 40 * dx)), *sorted((y - 24 * abs(dx), y + 24 * abs(dx) + 40 * dy)))
            thing("trigger_use", f"{t.key} switch {n}", [M.block(f"{t.key} switch {n}", (box[0], box[2], up, box[1], box[3], up + 80), "trigger")], targetname=t.key, cursorhint="HINT_ACTIVATE")
            thing("script_model", f"{t.key} handle {n}", angles=f"0 {yaw} 180", model="p7_zm_der_trap_control_handle", origin=f"{x + 8 * dx:g} {y + 8 * dy:g} {up + 46}", script_noteworthy="switch", targetname=t.key, modelscale=1)
        for n, (x, y) in enumerate(K.trap_points(t)):
            thing("script_struct", f"{t.key} effect {n}", angles="-90 0 0", origin=f"{x:g} {y:g} {z + 1}", script_sound="fire_med", targetname=t.key)

    # The burger quest, the ring, the lander and the snack machines. Their scripts find these by name
    walked = L.flood(L.shrink(L.walk_grid([d.n for d in L.DOORS])), *L.home_of("start_zone"))
    for n, b in enumerate(L.BURGERS):  # each points at the spot where you stand to take it, which is where its button hangs
        x, y = L.beside(b.x, b.y, walked)
        thing("script_struct", f"burger {n}", targetname="burger_spot", target=f"burger_reach_{n}", script_noteworthy=b.zone, script_string=L.AREAS[b.zone], origin=f"{b.x} {b.y} {b.z}", angles=f"0 {n * 37 % 360} 0")
        thing("script_struct", f"burger reach {n}", targetname=f"burger_reach_{n}", origin=f"{x} {y} {L.level_at(x, y)}", angles="0 0 0")
    for n, plan in enumerate(L.PLANS):  # four areas you can clear without buying more than five doors
        thing("script_struct", f"burger plan {n}", targetname="burger_plan", script_noteworthy=" ".join(plan), origin="{} {} 0".format(*L.RANDY), angles="0 0 0")
    thing("script_struct", "burger door", targetname="burger_door", origin="{} {} 0".format(*L.RANDY), angles="0 270 0")
    # The hidden quest: where the novels can be, and the bookcase that moves aside for the Ray Gun
    for n, h in enumerate(library.hiding()):
        thing("script_struct", f"novel {n}", targetname="novel_spot", script_noteworthy=h.area, origin=f"{h.x:g} {h.y:g} {h.z:g}", angles=f"0 {h.turn:g} 0")
    x, y, z, turn = library.BOOKCASE
    dx, dy, _ = K.turned(turn, (*K.MIDDLE["bookcase_wood_3_shelves"], 0))
    for n, (model, *at, yaw) in enumerate((("p7_bookcase_wood_3_shelves", x - dx, y - dy, z, turn), library.PILE)):
        thing("script_model", f"novel bookcase {n}", targetname="novel_bookcase", model=model, origin="{:g} {:g} {:g}".format(*at), angles=f"0 {yaw} 0")
    thing("script_struct", "novel prize", targetname="novel_prize", origin="{} {} {}".format(*library.PRIZE[:3]), angles=f"0 {library.PRIZE[3]} 0")
    thing("script_struct", "novel reach", targetname="novel_reach", origin="{} {} {}".format(*library.REACH), angles="0 0 0")
    for n, (x, y) in enumerate(L.SNACKS):
        thing("script_struct", f"snack machine {n}", targetname="snack_machine", origin=f"{x} {y} {L.floor_at(x, y)}", angles="0 0 0")
    for n, (zone, x1, y1, x2, y2) in enumerate(L.PADS):
        thing("script_struct", f"lander pad {n}", targetname="lander_pad", script_noteworthy=zone, origin=f"{(x1 + x2) // 2} {(y1 + y2) // 2} 1", angles=f"0 {(0, 45)[n]} 0")
    ring = next(b for b in L.RAISED if b.kind == "ring")
    thing("script_struct", "ring center", targetname="ring_center", origin=f"{(ring.x1 + ring.x2) // 2} {(ring.y1 + ring.y2) // 2} {ring.height}", angles="0 0 0")
    for n, b in enumerate(b for b in L.STEPS if b.name.startswith("Ring")):  # a rope across the top of each set of steps, only there during a time-out
        x1, x2 = (ring.x2 - 8, ring.x2) if b.x1 >= ring.x2 else (ring.x1, ring.x1 + 8)
        thing("script_brushmodel", f"ring rope {n}", [M.block(f"ring rope {n}", (x1, b.y1, ring.height, x2, b.y2, CLIP_TOP), CLIP)], DYNAMICPATH=1, spawnflags=1, targetname="ring_rope")
        away = 80 if b.x1 >= ring.x2 else -80
        thing("script_struct", f"ring crowd {n}", targetname="ring_crowd", origin=f"{(b.x2 if away > 0 else b.x1) + away // 2} {(b.y1 + b.y2) // 2} 0", angles="0 0 0")

    things.append(M.entity("looks", {"classname": "misc_prefab", "angles": "0 0 0", "model": f"_prefabs/zm/{NAME}/looks.map", "origin": "0 0 0"}))
    first = M.entity("world", {"classname": "worldspawn", "fsi": "default", "gravity": 800, "lutmaterial": "luts_t7_default"}, world)
    return M.document([first, *things]), dict(fences=fences, pens=pens, ground=ground, open_ground=open_ground)


# --- Checks: read the file back and walk around in it -------------------------------------

def solids_of(entities, doors_open):
    """Everything that stops a player, as boxes. A block that is turned also gets its shape seen from above."""
    out = []
    for e in entities:
        kind = M.keys_of(e)["classname"]
        if kind == "worldspawn" or (kind == "script_brushmodel" and not doors_open and M.keys_of(e)["targetname"] != "ring_rope"):
            for corners, _ in M.blocks_of(e):
                flat, box = {c[:2] for c in corners}, M.bounds(corners)
                square = flat == {(x, y) for x in (box[0], box[3]) for y in (box[1], box[4])}
                out.append(box if square else (*box, K.hull(list(flat))))
    out += [(*r[:2], 0, *r[2:], L.ROOF) for r in L.WINDOWS.values()]  # boarded up
    for i in L.ITEMS:  # Treyarch's machines bring their own invisible blocks
        r, z = L.footprint(i), L.floor_at(i.x, i.y)
        if r and i.kind != "box":
            out.append((*r[:2], z, *r[2:], z + 96))
    return out


class Walker:
    def __init__(self, solids):
        self.columns, self.ground, self.known = {}, set(), {}
        for x1, y1, z1, x2, y2, z2, *shape in solids:
            here = L.cells_in(shape[0]) if shape else {(i, j) for i in range(int(x1 - L.GX) // 8, -int(L.GX - x2) // 8) for j in range(int(y1 - L.GY) // 8, -int(L.GY - y2) // 8)
                                                       if 0 <= i < L.GW and 0 <= j < L.GH}
            if z2 == 0:
                self.ground |= here
            else:
                for c in here:
                    self.columns.setdefault(c, []).append((z1, z2))

    def stands(self, i, j, z, climb):
        """Heights a player's feet could be at here, coming from height z."""
        if (i, j, z, climb) not in self.known:
            self.known[i, j, z, climb] = self.fits(i, j, z, climb)
        return self.known[i, j, z, climb]

    def fits(self, i, j, z, climb):
        under = [(a, b) for a in range(i - 2, i + 2) for b in range(j - 2, j + 2)]
        spans = {s for c in under for s in self.columns.get(c, ())}
        tops = {t for _, t in spans if t <= z + climb} | {0}
        fits = [t for t in tops if not any(a < t + TALL and b > t for a, b in spans)]
        return [None] if fits and not all(c in self.ground for c in under) else fits

    def explore(self, x, y, climb):
        """Every place that can be reached from here, as {(i, j): heights}."""
        i, j = L.cell(x, y)
        todo, seen = [(i, j, 0)], {(i, j): {0}}
        while todo:
            i, j, z = todo.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                for t in self.stands(a, b, z, climb):
                    if t is None:
                        return a, b  # walked off the edge of the world
                    if t not in seen.setdefault((a, b), set()):
                        seen[a, b].add(t)
                        todo.append((a, b, t))
        return {c: heights for c, heights in seen.items() if heights}


UNSEEN = {CLIP, HIDDEN, "clip_slick", "trigger", "volume"}  # what you see straight through


def sees(eye, spot, boxes):
    """Whether nothing solid is between the two."""
    for b in boxes:
        near, far = 0.0, 1.0
        for k in range(3):
            way = spot[k] - eye[k]
            if abs(way) < 1e-9:
                if not b[k] < eye[k] < b[k + 3]:
                    break
                continue
            a, c = sorted(((b[k] - eye[k]) / way, (b[k + 3] - eye[k]) / way))
            near, far = max(near, a), min(far, c)
            if near >= far:
                break
        else:
            return False
    return True


def check_buttons(entities, keys):
    """The game only lets you use something if you can see the middle of its button, from no more than 128 away. So look at every
    gate from both sides, and at every trap switch, standing and crouching. Our gates once had theirs inside the metal, and
    nobody could leave the first area."""
    solid, middles, problems = [], {}, []
    for e, k in zip(entities, keys):
        if k["classname"] in ("worldspawn", "script_brushmodel"):
            solid += [M.bounds(c) for c, textures in M.blocks_of(e) if set(textures) - UNSEEN]
        elif k["classname"] == "trigger_use":
            b = M.bounds(M.blocks_of(e)[0][0])
            middles.setdefault(k.get("target") or k["targetname"], []).append(tuple((b[n] + b[n + 3]) / 2 for n in range(3)))

    def clear(x, y, middle):
        floor = L.level_at(x, y)
        return all(hypot(x - middle[0], y - middle[1], floor + up - middle[2]) < 120 and sees((x, y, floor + up), middle, solid) for up in (40, 60))
    for d in L.DOORS:
        across = d.x2 - d.x1 > d.y2 - d.y1
        for side, name in ((-1, "south" if across else "west"), (1, "north" if across else "east")):
            edge, along = ((d.y1, d.y2) if across else (d.x1, d.x2))[side > 0], ((d.x1 + d.x2) if across else (d.y1 + d.y2)) / 2
            spots = [(along + off, edge + side * back) for off in (-48, -24, 0, 24, 48) for back in (17, 30, 44)]
            if not any(all(clear(*(s if across else s[::-1]), middle) for s in spots) for middle in middles.get(f"door_{d.n}", [])):
                problems.append(f"Door {d.n} can't be bought from its {name} side, because you can't see the middle of its button")
    for t in L.TRAPS:
        for x, y, yaw in t.switches:
            dx, dy = step(yaw)
            if not any(clear(x + n * dx, y + n * dy, m) for m in middles.get(t.key, []) for n in (30, 44) if hypot(m[0] - x, m[1] - y) < 40):
                problems.append(f"The switch for {t.key} at ({x}, {y}) can't be used, because you can't see the middle of its button")
    return problems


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
    problems += check_buttons(entities, keys)
    if problems:
        return problems, seen, {}  # no point walking around in a broken file
    for n, a in enumerate(solid):
        for b in solid[n + 1:]:
            if all(a[k] < b[k + 3] and b[k] < a[k + 3] for k in range(3)):
                problems.append(f"Two blocks overlap: {a} and {b}")

    zones = [(k["targetname"], M.bounds(M.blocks_of(e)[0][0])) for e, k in zip(entities, keys) if k["classname"] == "info_volume"]
    covered = {(i, j) for _, a in zones for i in range(int(a[0] - L.GX) // 8, int(a[3] - L.GX) // 8 + 1) for j in range(int(a[1] - L.GY) // 8, int(a[4] - L.GY) // 8 + 1)}
    start, reach = L.home_of("start_zone"), {}
    spot = lambda c: f"({L.GX + 8 * c[0]}, {L.GY + 8 * c[1]})"
    for opened in (False, True):
        state = "open" if opened else "shut"
        walker = Walker(solids_of(entities, opened))
        got = walker.explore(*start, STEP_UP)
        if isinstance(got, tuple):
            problems.append(f"With the doors {state}, a player can walk off the edge at {spot(got)}")
            continue
        want = L.flood(L.shrink(L.walk_grid([d.n for d in L.DOORS] if opened else [])), *start)
        want = {(i, j) for j, row in enumerate(want) for i, v in enumerate(row) if v}
        reach[opened] = got
        for spots, what in ((want - set(got), "should be reachable but isn't"), (set(got) - want, "can be reached but shouldn't be")):
            if spots:
                problems.append(f"With the doors {state}, {spot(min(spots))} {what}, and {len(spots) - 1} more")
        jumps = walker.explore(*start, JUMP)
        if isinstance(jumps, tuple):
            problems.append(f"With the doors {state}, a player can jump out of the map at {spot(jumps)}")
            continue
        lost = [c for c in jumps if c not in covered]
        if lost:
            problems.append(f"With the doors {state}, a player can get outside every zone at {len(lost)} spots, such as {spot(lost[0])}")
        if not opened:  # and from every other area, shut doors keep you in
            shut = L.shrink(L.walk_grid())
            for z in L.ZONES[1:]:
                got = walker.explore(*L.home_of(z.key), STEP_UP)
                want = L.flood(shut, *L.home_of(z.key))
                if isinstance(got, tuple) or len(got) != sum(map(sum, want)):
                    problems.append(f"With the doors shut, you can get out of {z.key}, or part of it is blocked")
    walked = reach.get(True)
    if not walked:
        return problems, seen, reach
    for b in L.RAISED:  # decks are as high as the layout says
        middle = L.cell((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2)
        if walked.get(middle) != {b.height}:
            problems.append(f"{b.name} should be {b.height} high in the middle, not {sorted(walked.get(middle, []))}")
    for k in keys:
        name = k.get("model", "").split("/")[-1].removesuffix(".map")
        if name.startswith("spawnable_weapon_"):
            x, y, _ = map(float, k["origin"].split())
            dx, dy = step(int(k["angles"].split()[1]) + 90)
            for side in (-24, 0, 24):
                px, py = x - side * dy, y + side * dx
                behind = [b for b in solid if b[0] <= px - 2 * dx <= b[3] and b[1] <= py - 2 * dy <= b[4]]
                hung = all(any(b[2] <= height <= b[5] for b in behind) for height in range(40, 67))
                buried = any(b[0] < px < b[3] and b[1] < py < b[4] and b[2] < 66 and b[5] > 40 for b in solid)
                if not hung or buried or 0 not in walked.get(L.cell(px + 24 * dx, py + 24 * dy), set()):
                    problems.append(f"The gun at {k['origin']} is not on a wall you can walk up to")
                    break
        if k["classname"] != "script_struct":
            continue
        x, y, z = map(float, k["origin"].split())
        where = walked.get(L.cell(x, y), set())
        if k["targetname"].startswith(BUTTONS):  # the game only lets you use what you can see the middle of
            within = [b for b in solid if b[0] - 4 < x < b[3] + 4 and b[1] - 4 < y < b[4] + 4 and b[2] < z + HANGS < b[5] and (len(b) < 7 or L.cell(x, y) in L.cells_in(b[6]))]
            if within or not any(abs(h - z) < 3 for h in where):
                problems.append(f"The button for {k['targetname']} at {k['origin']} is inside something, so nobody could use it")
        if k.get("script_noteworthy", "").startswith("riser_location") and (z in where) != (k["script_string"] == "find_flesh"):
            problems.append(f"The zombie spawn at {k['origin']} is in the wrong place")
        if "respawn" in k["targetname"] and 0 not in where:
            problems.append(f"The respawn point at {k['origin']} is blocked")
    open_floor = L.walk_grid([d.n for d in L.DOORS], machines=False)
    for i in L.ITEMS:  # every machine is on open floor, and you can stand in front of it
        if not L.at(open_floor, i.x, i.y):
            problems.append(f"{i.name} in {i.zone} is inside a wall or off the map")
        dx, dy = step(i.yaw)
        if not any(abs(h - L.floor_at(i.x, i.y)) < 3 for n in (40, 48, 56) for h in walked.get(L.cell(i.x + n * dx, i.y + n * dy), ())):  # ice is a little higher than its floor
            problems.append(f"There is no room to stand in front of {i.name} in {i.zone}")
    # Every window belongs to a spawn, and the other way round
    entries = [sorted(k["script_string"] for k in keys if k.get("script_string", "").startswith("entry_") and k["classname"] == c) for c in ("misc_prefab", "script_struct")]
    if entries[0] != entries[1] or len(entries[0]) != len(L.WINDOWS):
        problems.append("The windows and the spawns behind them don't match")
    # Every gate has a hole on both sides, for as long as it's shut
    dug = sorted(k["script_noteworthy"].split()[1] for k in keys if k.get("script_noteworthy", "").startswith("riser_location "))
    if dug != sorted(2 * [f"door_{d.n}_open" for d in L.DOORS]):
        problems.append("Some gate doesn't have a hole for zombies on both sides")
    script = SCRIPT.read_text(encoding="utf-8") if SCRIPT.exists() else ""
    for line in door_lines():
        if script and line not in script:
            problems.append(f"The map script is missing this line:  {line}")
    return problems, seen, reach


def door_lines():
    return [f'zm_zonemgr::add_adjacent_zone( "{d.a}", "{d.b}", "door_{d.n}_open" );' for d in L.DOORS]


# --- Setup: fit the template's own map around the blocks -----------------------------------

FACING = 150  # the way players look when the game starts: at the bar


def setup(text):
    """Turn the untouched template into our map. Returns the new text and a list of what changed."""
    header, entities = M.split(text)
    known = {"script_wall", "script_floor_ceiling", "sky"}
    if any(set(textures) - known for _, textures in M.blocks_of(entities[0])) or f"{NAME}/blocks.map" in text:
        sys.exit("This map has already been changed from the template, so setup would undo work. Nothing was written.")
    x1, y1, x2, y2 = K.WORLD
    low, high = -128, 1536
    sky = [(x1 - 32, y1 - 32, low - 32, x2 + 32, y2 + 32, low), (x1 - 32, y1 - 32, high, x2 + 32, y2 + 32, high + 32),
           (x1 - 32, y1 - 32, low, x1, y2 + 32, high), (x2, y1 - 32, low, x2 + 32, y2 + 32, high),
           (x1, y1 - 32, low, x2, y1, high), (x1, y2, low, x2, y2 + 32, high)]
    volumes = {"volume_sun": ("sun_volume", 64, 1472), "umbra_volume": ("umbra_volume", 128, 1408), "volume_fpstool": ("volume_fpstool", 192, 1344)}
    middle = sum(s.x for s in L.STARTS) // len(L.STARTS)
    rows, columns = {"-256": 0, "-320": -64}, {}
    out, notes = [], []
    for e in entities:
        k = M.keys_of(e)
        kind, move = k["classname"], None
        if kind == "worldspawn":
            e = M.with_blocks(e, [M.block(f"sky {n}", box, "sky") for n, box in enumerate(sky)])
            notes.append("took out the template's test room and built a bigger sky")
        elif kind in volumes:
            paint, inset, top = volumes[kind]
            e = M.with_blocks(e, [M.block(kind, (x1 + inset, y1 + inset, low, x2 - inset, y2 - inset, top), paint)])
        elif kind in ("info_volume", "misc_prefab") or k.get("script_noteworthy", "").startswith("riser_location"):
            continue  # blocks.map has its own zones, spawns, windows, guns and machines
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
        if move:
            e = M.with_keys(e, {"origin": "{:g} {:g} {:g}".format(*move[:3]), "angles": f"0 {move[3]} 0"})
            notes.append(f"moved {k.get('targetname') or kind} to {move[0]:g}, {move[1]:g}")
        out.append(e)
    out.append(M.entity("our blocks", {"classname": "misc_prefab", "angles": "0 0 0", "model": f"_prefabs/zm/{NAME}/blocks.map", "origin": "0 0 0"}))
    notes.append("placed blocks.map")
    return M.document(out, header), notes


def check_setup(text, reach):
    problems = []
    for k in map(M.keys_of, M.split(text)[1]):
        if k.get("targetname") == "initial_spawn_points" or k["classname"] == "info_player_start":
            x, y, _ = map(float, k["origin"].split())
            if 0 not in reach[False].get(L.cell(x, y), set()):
                problems.append(f"The player start at {k['origin']} is blocked")
    return problems


def main():
    text, scene = build()
    problems, blocks, reach = check(text)
    problems += L.check()[0]
    problems += library.check(L.flood(L.shrink(L.walk_grid([d.n for d in L.DOORS])), *L.home_of("start_zone")))
    if not problems and "setup" in sys.argv:
        if not MAIN.exists():
            sys.exit(f"{MAIN.relative_to(L.ROOT)} is not here yet. Create the map in the launcher, then run sync.ps1 import.")
        new, notes = setup(MAIN.read_text(encoding="utf-8"))
        problems = check_setup(new, reach)
    if problems:
        sys.exit("PROBLEMS, so nothing was written:\n  " + "\n  ".join(problems))
    looks, count = K.build(scene)
    hidden = K.covered(looks, text)
    if hidden:
        sys.exit("PROBLEMS, so nothing was written:\n  " + "\n  ".join(hidden))
    BLOCKS.parent.mkdir(parents=True, exist_ok=True)
    BLOCKS.write_text(text, encoding="utf-8", newline="\r\n")
    LOOKS.write_text(looks, encoding="utf-8", newline="\r\n")
    print(f"Wrote {BLOCKS.relative_to(L.ROOT)}: {blocks} blocks. Every check passed.")
    print(f"Wrote {LOOKS.relative_to(L.ROOT)}: {count}.")
    for late in light.main_problems(MAIN.read_text(encoding="utf-8")) if MAIN.exists() else ():
        print("NOTE:", late)
    if "setup" in sys.argv:
        MAIN.write_text(new, encoding="utf-8", newline="\r\n")
        print(f"Changed {MAIN.relative_to(L.ROOT)}:\n  " + "\n  ".join(notes))


if __name__ == "__main__":
    main()

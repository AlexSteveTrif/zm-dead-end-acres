"""What the walking tests need to know about the map, read from the finished map/prefabs/blocks.map.

run.ps1 runs this for you. It prints one line of JSON: every solid block, door, zombie spawn and loop, a spot inside
every trailer you can enter, one on each side of every doorway, and one at each end
of every room. Blocks that stand at an angle are covered with small square ones.
"""
import json
import sys
from math import hypot
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import greybox as G  # noqa: E402
import layout as L  # noqa: E402
import mapfile as M  # noqa: E402


def gaps():
    """Every doorway, as a spot on each side of it: trailer doors, gaps in inner walls, sheds, hoops and the tunnel."""
    walls = [(f"the gap in the inner wall at {a[0]}, {a[3]}", a[0], a[3], a[2], b[1]) for a, b in zip(L.INNER_WALLS[::2], L.INNER_WALLS[1::2])]
    sheds = [(f"the door of {h.name}", *{"S": (h.at, h.y1, h.at + 96, h.y1 + 8), "N": (h.at, h.y2 - 8, h.at + 96, h.y2), "W": (h.x1, h.at, h.x1 + 8, h.at + 96), "E": (h.x2 - 8, h.at, h.x2, h.at + 96)}[h.door]) for h in L.SHEDS]
    course = [(f"hoop {n + 1}", h.x - L.CLEAR // 2, h.y - 8, h.x + L.CLEAR // 2, h.y + 8) for n, h in enumerate(L.HOOPS)] + [("the play tunnel", L.TUNNEL[0] + 16, L.TUNNEL[1], L.TUNNEL[2] - 16, L.TUNNEL[3])]
    for name, x1, y1, x2, y2 in [*L.DOORWAYS, *walls, *sheds, *course]:
        x, y, away = (x1 + x2) / 2, (y1 + y2) / 2, 40
        ends = [(x, y1 - away), (x, y2 + away)] if x2 - x1 > y2 - y1 or name == "the play tunnel" else [(x1 - away, y), (x2 + away, y)]
        yield [name, *([*c, L.level_at(*c)] for c in ends)]


def lengths(grid):
    """The two ends of every room, each as the clear spot nearest to it. Between them there should be nothing in the way."""
    clear = lambda x, y: all(L.at(grid, x + a, y + c) for a in range(-24, 25, 8) for c in range(-24, 25, 8))
    for x1, y1, x2, y2 in L.ROOMS:
        name = next(b.name for b in L.TRAILERS if b.kind == "open" and b.x1 <= x1 and x2 <= b.x2 and b.y1 <= y1 and y2 <= b.y2)
        spots = {(x, y) for x in range(x1, x2, 8) for y in range(y1, y2, 8) if clear(x, y)}
        middle = min(spots, key=lambda c: hypot(c[0] - (x1 + x2) / 2, c[1] - (y1 + y2) / 2))
        joined, todo = {middle}, [middle]
        while todo:  # only the part with a wide way through, not the odd pocket behind a bed
            x, y = todo.pop()
            for c in ((x + 8, y), (x - 8, y), (x, y + 8), (x, y - 8)):
                if c in spots and c not in joined:
                    joined.add(c)
                    todo.append(c)
        ends = ((x1, (y1 + y2) / 2), (x2, (y1 + y2) / 2)) if x2 - x1 > y2 - y1 else (((x1 + x2) / 2, y1), ((x1 + x2) / 2, y2))
        yield [name, *([*min(joined, key=lambda c: hypot(c[0] - a, c[1] - b)), L.floor_at(*middle)] for a, b in ends)]


def park():
    solids = []
    for x1, y1, z1, x2, y2, z2, *shape in G.solids_of(M.split(G.BLOCKS.read_text(encoding="utf-8"))[1], doors_open=True):
        if z2 > 0:
            solids += [[a, b, z1, c, d, z2] for a, b, c, d in (G.rects(set(L.cells_in(shape[0]))) if shape else [(x1, y1, x2, y2)])]
    pens, spawns = {name: G.Pen(name) for name in L.WINDOWS}, []
    for key, spots in L.SPAWNS.items():
        for s in spots:
            spot = {"n": s.name, "x": s.x, "y": s.y, "z": L.floor_at(s.x, s.y) if s.how == "floor" else 0, "zone": key}
            if s.how == "window":  # from the room behind it, over the sill, and down to the ground outside
                pen = pens[s.name]
                spot["path"] = [[*pen.at(40), 0], [*pen.at(-8), 35], [*pen.at(-56), 0]]
            spawns.append(spot)
        spawns += [{"n": h.name, "x": h.x, "y": h.y, "zone": key} for h in L.GATE_SPAWNS if h.zone == key]
    grid, indoors = L.walk_grid([d.n for d in L.DOORS]), []
    for b in L.TRAILERS:
        if b.kind == "open":  # the clear spot nearest its middle
            floor = L.FLOOR + L.LIFT.get(b.name, 0)
            clear = lambda x, y: all(L.at(grid, x + a, y + c) for a in range(-24, 25, 8) for c in range(-24, 25, 8))
            x, y = min(((x, y) for x in range(b.x1 + 40, b.x2 - 32, 8) for y in range(b.y1 + 40, b.y2 - 32, 8) if clear(x, y)), key=lambda c: hypot(c[0] - (b.x1 + b.x2) / 2, c[1] - (b.y1 + b.y2) / 2))
            indoors.append([b.name, x, y, floor])
    return {"solids": solids, "spawns": spawns, "indoors": indoors,
            "doors": [{"n": d.n, "rect": list(d[4:8]), "solid": [d.x1, d.y1, 0, d.x2, d.y2, G.CLIP_TOP], "zones": [d.a, d.b]} for d in L.DOORS],
            "gaps": list(gaps()), "lengths": list(lengths(grid)),
            "start": [L.STARTS[0].x, L.STARTS[0].y], "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP], "grass": [[*r, z.key] for z in L.ZONES for r in z.ground],
            "jumps": [[z.name, *L.home_of(z.key), 0] for z in L.ZONES], "routes": [[r.key, r.name, bool(r.closed), r.points, L.level_at(*r.points[0])] for r in L.ROUTES]}


if __name__ == "__main__":
    print(json.dumps(park()))

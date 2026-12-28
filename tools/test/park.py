"""What the walking tests need to know about the map, read from the finished map/prefabs/blocks.map.

run.ps1 runs this for you. It prints one line of JSON: every solid block, door, zombie spawn and loop, and a spot inside
every trailer you can enter. Blocks that stand at an angle are covered with small square ones.
"""
import json
import sys
from math import hypot
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import greybox as G  # noqa: E402
import layout as L  # noqa: E402
import mapfile as M  # noqa: E402


def park():
    solids = []
    for x1, y1, z1, x2, y2, z2, *shape in G.solids_of(M.split(G.BLOCKS.read_text(encoding="utf-8"))[1], doors_open=True):
        if z2 > 0:
            solids += [[a, b, z1, c, d, z2] for a, b, c, d in (G.rects(set(L.cells_in(shape[0]))) if shape else [(x1, y1, x2, y2)])]
    pens, spawns = {name: G.Pen(name) for name in L.WINDOWS}, []
    for key, spots in L.SPAWNS.items():
        for s in spots:
            spot = {"n": s.name, "x": s.x, "y": s.y, "zone": key}
            if s.how == "window":  # from the room behind it, over the sill, and down to the ground outside
                pen = pens[s.name]
                spot["path"] = [[*pen.at(40), 0], [*pen.at(-8), 35], [*pen.at(-56), 0]]
            spawns.append(spot)
    grid, indoors = L.walk_grid([d.n for d in L.DOORS]), []
    for b in L.TRAILERS:
        if b.kind == "open":  # the clear spot nearest its middle
            floor = L.FLOOR + L.LIFT.get(b.name, 0)
            clear = lambda x, y: all(L.at(grid, x + a, y + c) for a in range(-24, 25, 8) for c in range(-24, 25, 8))
            x, y = min(((x, y) for x in range(b.x1 + 40, b.x2 - 32, 8) for y in range(b.y1 + 40, b.y2 - 32, 8) if clear(x, y)), key=lambda c: hypot(c[0] - (b.x1 + b.x2) / 2, c[1] - (b.y1 + b.y2) / 2))
            indoors.append([b.name, x, y, floor])
    return {"solids": solids, "spawns": spawns, "indoors": indoors,
            "doors": [{"n": d.n, "rect": list(d[4:8]), "solid": [d.x1, d.y1, 0, d.x2, d.y2, G.CLIP_TOP], "zones": [d.a, d.b], "only": d.only} for d in L.DOORS],
            "start": [L.STARTS[0].x, L.STARTS[0].y], "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP], "grass": [[*r, z.key] for z in L.ZONES for r in z.ground],
            "jumps": [[z.name, *L.home_of(z.key), 0] for z in L.ZONES], "routes": [[r.key, r.name, bool(r.closed), r.points, L.level_at(*r.points[0])] for r in L.ROUTES]}


if __name__ == "__main__":
    print(json.dumps(park()))

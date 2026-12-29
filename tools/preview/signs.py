"""Pictures of the signs in the park, each from where a player would stand to read it. Run py tools/greybox.py first.

    py tools/preview/signs.py                 all of them, 15 to a picture
    py tools/preview/signs.py sign_bar art    only the ones with one of these in their name

It prints which sign is which, from left to right and top to bottom. Look for anything that hides part of a sign.
tools/greybox.py stops when a block does that, such as a fence post, but it doesn't know props, such as trees and barrels."""
import sys
from concurrent.futures import ThreadPoolExecutor
from math import atan2, cos, degrees, dist, radians, sin
import shots
import stock as S
import layout as L, looks as K, mapfile as M

FLAT = {"paw_stone": (40, 50), "pool_floor": (70, 62), "ice_rink": (330, 60)}  # these lie on the ground: how far away to stand, and how high

def view(name, rows):
    """Where to stand, which way to look, and how wide"""
    points = [p[:3] for row in rows for p in row]; x, y, z = (sum(p[k] for p in points) / len(points) for k in range(3))
    if name in FLAT: far, up = FLAT[name]; return x, y - far, z + up, 90, -degrees(atan2(up, far)), 60
    p, q, r = rows[len(rows) // 2 - 1][0], rows[len(rows) // 2][0], rows[len(rows) // 2 - 1][-1]; out = M.cross(M.minus(q[:3], p[:3]), M.minus(r[:3], p[:3])); yaw = atan2(out[1], out[0])
    far = max(64, 1.35 * max(dist(rows[0][0][:3], rows[-1][0][:3]), 1.7 * dist(p[:3], r[:3]))); ex, ey = x + far * cos(yaw), y + far * sin(yaw); ez = L.floor_at(ex, ey) + 60
    return ex, ey, ez, (degrees(yaw) + 180) % 360, degrees(atan2(z - ez, far)), 46

if __name__ == "__main__":
    asked, once = sys.argv[1:], set(); signs = []
    for texture, rows in M.sheets_of((S.REPO / "map/prefabs/looks.map").read_text(encoding="utf-8")):
        name = texture[4:]
        if name not in K.PAINTED or name == "paw_stone" and name in once or asked and not any(a in name for a in asked): continue
        once.add(name); signs.append((name, view(name, rows)))
    if not signs: sys.exit(__doc__)
    shots.scene(); parts = [signs[k:k + 15] for k in range(0, len(signs), 15)]
    with ThreadPoolExecutor(2) as pool: list(pool.map(lambda n: shots.picture(f"signs{n + 1}", [v for _, v in parts[n]], 3), range(len(parts))))
    for n, part in enumerate(parts): print(f"signs{n + 1}: " + ", ".join(name for name, _ in part))

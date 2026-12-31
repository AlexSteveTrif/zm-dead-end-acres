"""Finds places where a player could sit still and hold every zombie in one view, with nothing coming up behind them.

    py tools/test/camping.py                  the whole park
    py tools/test/camping.py field_zone       one area, or several
    py tools/test/camping.py before           without the holes under the gates and the script that sends zombies round
    py tools/test/camping.py -v               also lists single spots

Zombies come from the area you're in and from the ones next to it whose gate is open. The fewest open gates is the worst
case, so each area is tried once for every gate you could have come in by, with all its other gates shut. For every spot
a player can reach, it follows the way each zombie would take, and notes the side it comes in from at the end. Then it
counts how many of them fit in one view. If that's nearly all of them, the spot is good for camping, and that's a problem.

The odds are the ones in usermap/scripts/zm/dea_campers.gsc, and it stops if those two don't match. It also checks that
running a loop never counts as camping. It needs nothing else but tools/layout.py, and takes a few seconds.
"""
import os
import re
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from math import atan2, cos, degrees, hypot, radians
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import layout as L  # noqa: E402

SPACING = 64    # how far apart the spots are that get tried
NEAR = 224      # how far away a zombie is when its side counts
VIEW = 90       # how many degrees you can watch without turning round
IN_YOUR_FACE = 96  # one that comes out this close is no use to a camper, whatever side it's on
MOST = .8       # with more of them than this in one view, it's a place to camp
ENOUGH = .15    # and no more of an area than this may be one. It was 22 to 73% before the holes under the gates
STEP = 2        # squares of the layout's grid per step, so 16 units

# The same numbers as in dea_campers.gsc
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / "dea_campers.gsc"
CAMP_RANGE, CAMP_SECONDS, BACKUP_RANGE, BACKUP_ODDS, BACKUP_VIEW, SAME_FLOOR = 256, 12, 800, 60, 60, 24


def ways_in(zone):
    """Where zombies come out in an area: a name, the open spot where each starts walking, and where the game thinks it is."""
    out = []
    for s in L.SPAWNS[zone]:
        x, y = s.x, s.y
        if s.how == "window":
            spots = L.landing(s.name)
            x, y = (sum(p[k] for p in spots) / len(spots) for k in (0, 1))
        out.append((s.name, x, y, s.x, s.y))
    return out


def holes(zone, opened):
    """The holes under a gate are only there while that gate is shut."""
    return [(s.name, s.x, s.y, s.x, s.y) for s in L.GATE_SPAWNS if s.zone == zone and s.door not in opened]


def cases(only, before):
    """Every area, once for each gate you could have come in by."""
    for z in L.ZONES:
        if only and z.key not in only:
            continue
        doors = [d for d in L.DOORS if z.key in (d.a, d.b)]
        for d in ([None] if z.key == "start_zone" else doors):
            yield z.key, [d.n] if d else [], [z.key] + ([d.b if d.a == z.key else d.a] if d else []), before


def best_view(sides, odds):
    """The most zombies you can have in one view, as a share of all of them, and the way you'd look. A side is a direction in degrees, or None if it's no use to look for it."""
    best = 0, 0
    for a in {round(s, 1) for s in sides if s is not None} or {0}:
        got = sum(o for s, o in zip(sides, odds) if s is not None and (s - a + .05) % 360 <= VIEW + .1)
        best = max(best, (got, (a + VIEW / 2) % 360))
    return best


assert best_view([90, 90, 90], [1, 1, 1])[0] == 3 and best_view([350, 10, 180], [1, 1, 1])[0] == 2 and best_view([0, 120, 240], [1, 1, 1])[0] == 1 and best_view([None, 45], [1, 1])[0] == 1


def rises(x, y):
    """How high up a zombie comes out here. Behind a window it starts on the ground, whatever that trailer's floor is."""
    return L.level_at(x, y) if L.indoors(x, y) else 0


def odds_for(x, y, look, spots):
    """What dea_campers.gsc does for somebody who sits here and looks that way: how likely each spot is."""
    share = [(100 - BACKUP_ODDS) / 100 / len(spots)] * len(spots)
    near = [k for k, (_, _, sx, sy) in enumerate(spots) if hypot(sx - x, sy - y) <= BACKUP_RANGE]
    near = [k for k in near if abs(rises(*spots[k][2:]) - L.level_at(x, y)) <= SAME_FLOOR] or near
    behind = [k for k in near if cos(radians(degrees(atan2(spots[k][3] - y, spots[k][2] - x)) - look)) < cos(radians(BACKUP_VIEW))]
    chosen = behind or near or range(len(spots))
    for k in chosen:
        share[k] += BACKUP_ODDS / 100 / len(chosen)
    return share


def look(case):
    zone, opened, zones, before = case
    fit = L.shrink(L.walk_grid(opened))
    w, h = L.GW // STEP, L.GH // STEP
    free = bytearray(w * h)
    for j in range(h):
        row = fit[j * STEP]
        for i in range(w):
            free[j * w + i] = row[i * STEP]
    seen = L.flood(fit, *L.home_of(zone))
    index = lambda x, y: int((y - L.GY) // (L.STEP * STEP)) * w + int((x - L.GX) // (L.STEP * STEP))
    place = lambda a: (L.GX + (a % w + .5) * L.STEP * STEP, L.GY + (a // w + .5) * L.STEP * STEP)

    def nearest(x, y):
        a = index(x, y)
        near = [a + di + dj * w for di in range(-4, 5) for dj in range(-4, 5) if free[a + di + dj * w]]
        return min(near, key=lambda b: hypot(place(b)[0] - x, place(b)[1] - y)) if near else None

    spawns = [(n, nearest(x, y), sx, sy) for z in zones for n, x, y, sx, sy in ways_in(z) + ([] if before else holes(z, opened))]
    spawns = [s for s in spawns if s[1] is not None]
    around = [(m, 2, m, m) for m in (1, -1, w, -w)] + [(a + b, 3, a, b) for a in (1, -1) for b in (w, -w)]  # no cutting corners
    unit = L.STEP * STEP / 2
    # How far every square is from each way in. A step sideways counts 2 and a slanted one 3
    fields = []
    for n, start, sx, sy in spawns:
        dist, ring, d, idle = [1 << 30] * (w * h), [deque() for _ in range(4)], 0, 0
        dist[start] = 0
        ring[0].append(start)
        while idle < 4:
            now = ring[d % 4]
            idle = 0 if now else idle + 1
            while now:
                a = now.popleft()
                if dist[a] == d:
                    for m, c, one, two in around:
                        b = a + m
                        if free[b] and free[a + one] and free[a + two] and dist[b] > d + c:
                            dist[b] = d + c
                            ring[(d + c) % 4].append(b)
            d += 1
        fields.append((n, dist, sx, sy))

    out = []
    rects = next(z.ground for z in L.ZONES if z.key == zone)
    homes = [r for r in L.ROOMS if any(L.zone_at(x, y) == zone for x, y in ((r[0] - 40, r[1] - 40), (r[2] + 40, r[3] + 40), (r[0] - 40, r[3] + 40), (r[2] + 40, r[1] - 40)))]
    for x, y in sorted({(x, y) for r in [*rects, *homes] for x in range(r[0] + 24, r[2], SPACING) for y in range(r[1] + 24, r[3], SPACING) if L.at(seen, x, y)}):
        here = nearest(x, y)
        if here is None:
            continue
        sides, spots = [], []
        for n, dist, sx, sy in fields:
            if dist[here] == 1 << 30:
                continue
            a, far = here, dist[here] * unit
            while dist[a] and (dist[here] - dist[a]) * unit < NEAR:  # back along the way it came, as far as you'd see it coming
                a = min((a + m for m, c, one, two in around if free[a + m] and free[a + one] and free[a + two] and dist[a + m] == dist[a] - c), key=lambda b: 0, default=None)
                if a is None:
                    raise ValueError(f"no way back from {x}, {y} to {n}")
            px, py = place(a)
            sides.append(degrees(atan2(py - y, px - x)) % 360 if far > IN_YOUR_FACE else None)
            spots.append((n, far, sx, sy))
        if not sides:
            continue
        even = [1 / len(sides)] * len(sides)
        share, view = best_view(sides, even)
        if not before:  # you'd turn the way most of them come from, and the script sends some to where you aren't looking
            share, view = best_view(sides, odds_for(x, y, view, spots))
        out.append((x, y, share, round(view), len(spots), [s[0] for s in spots if s[1] <= 320]))
    return case, out


def pockets(spots):
    """Bad spots that touch each other are one place."""
    left, out = {(s[0], s[1]): s for s in spots}, []
    while left:
        todo, group = [left.pop(next(iter(left)))], []
        while todo:
            s = todo.pop()
            group.append(s)
            for a in (-SPACING, 0, SPACING):
                for b in (-SPACING, 0, SPACING):
                    if (s[0] + a, s[1] + b) in left:
                        todo.append(left.pop((s[0] + a, s[1] + b)))
        out.append(group)
    return sorted(out, key=len, reverse=True)


def name_of(x, y, opened):
    """The shut gate this is next to, if there is one."""
    far, n = min((hypot(max(d.x1 - x, 0, x - d.x2), max(d.y1 - y, 0, y - d.y2)), d.n) for d in L.DOORS if d.n not in opened)
    return L.indoors(x, y) or (f"{far:.0f} from gate {n}" if far < 400 else "no gate near")


def quietly():
    """The game may be running, so these stay out of its way."""
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def same_as_script():
    """The numbers above have to be the ones the game uses."""
    said = {k: float(v) for k, v in re.findall(r"#define (\w+)\s+([\d.]+)", SCRIPT.read_text(encoding="utf-8"))}
    want = {k: globals()[k] for k in ("CAMP_RANGE", "CAMP_SECONDS", "BACKUP_RANGE", "BACKUP_ODDS", "BACKUP_VIEW", "SAME_FLOOR")}
    return [f"{k} is {said.get(k)} in dea_campers.gsc and {v} here" for k, v in want.items() if said.get(k) != v]


def loops():
    """Loops you could run without ever getting far enough from one spot, so the game would think you're camping."""
    out = []
    for r in L.ROUTES:
        if r.closed:
            line = list(L.walk_along(r, 32))
            reach = min(max(hypot(a - x, b - y) for a, b in line) for x, y in line)
            if reach <= CAMP_RANGE:
                out.append(f"Loop {r.key} ({r.name}) counts as camping: it stays within {reach:.0f} of one spot")
    return out


if __name__ == "__main__":
    words = sys.argv[1:]
    before, only = "before" in words, [a for a in words if a in {z.key for z in L.ZONES}]
    problems, bad, total = [] if before else same_as_script() + loops(), 0, 0
    rooms, home, worst = 0, [], {}
    with ProcessPoolExecutor(max(2, (os.cpu_count() or 4) // 2), initializer=quietly) as pool:
        for (zone, opened, *_), spots in pool.map(look, cases(only, before)):
            indoors = [s for s in spots if L.indoors(s[0], s[1])]  # zombies never come through the windows of a trailer you can enter, so only Julian's, where they come up through the floor, has to be good
            spots = [s for s in spots if s not in indoors]
            rooms += sum(s[2] > MOST for s in indoors)
            home += [s[2] > MOST for s in indoors if L.indoors(s[0], s[1]).startswith("Julian's")]
            total += len(spots)
            found = pockets([s for s in spots if s[2] > MOST])
            bad += sum(map(len, found))
            worst[zone] = max(worst.get(zone, 0), sum(map(len, found)) / len(spots))
            print(f"{zone}, in by gate {opened[0]}" if opened else f"{zone}, every gate shut", f"- {sum(map(len, found))} of {len(spots)} spots")
            for group in found:
                if len(group) < 2 and "-v" not in words:
                    continue
                x, y, share, view, n, names = max(group, key=lambda s: s[2])
                print(f"    {len(group):3} round {x}, {y} ({name_of(x, y, opened)}): {share:.0%} of the zombies in one view. Close by: {', '.join(names) or 'nothing'}")
    print(f"\n{bad} of {total} spots outside are good for camping, and {rooms} inside the trailers.")
    print("The worst case in each area: " + ", ".join(f"{k} {v:.0%}" for k, v in worst.items()))
    if home:
        print(f"Inside Julian's: {sum(home)} of {len(home)} spots.")
        worst["Julian's trailer"] = sum(home) / len(home)
    if not before:
        problems += [f"{v:.0%} of {k} is good for camping, and it should be at most {ENOUGH:.0%}. Put a way in for zombies there" for k, v in worst.items() if v > ENOUGH]
    if problems:
        sys.exit("PROBLEMS:\n  " + "\n  ".join(problems))

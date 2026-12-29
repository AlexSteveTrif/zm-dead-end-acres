"""Finds the training loops, laps and shortcuts again after something in the layout has moved.

    py tools/routes.py            looks for all of them, and says which ones no longer fit
    py tools/routes.py write      puts what it found in ROUTES in tools/layout.py. Nothing is written if one is missing

Every route keeps to ground that is at least 96 wide. The three tables say what each one goes round or through."""
import heapq, sys
from concurrent.futures import ProcessPoolExecutor
from math import hypot
from pathlib import Path
import layout as L

E, W, N, S = (1, 0), (-1, 0), (0, 1), (0, -1)
LOOPS = {  # name, area, something it goes round, and a side it has to pass on
 "1": ("Around the parked cars", "start_zone", (-624, -256), W), "19": ("Around the pile-up", "start_zone", (-10, 560), W),
 "2": ("Over the bar deck and round the lot", "start_zone", (-640, -72), S), "3": ("Around Phil's, and through it", "row_zone", (640, -956), S),
 "20": ("Around Tyrone's, and through it", "row_zone", (900, -444), S), "4": ("Around Mrs. Peterson's", "row_zone", (640, -1376), W),
 "5": ("Around J-Roc's, and through it", "row_zone", (-960, -1000), W), "6": ("Around the giant can", "field_zone", (-1920, -1208), E),
 "21": ("Around Zoomies, and through the ring of fire", "field_zone", (-1768, -1600), S), "7": ("Around the guest shed", "field_zone", (-2048, -612), N),
 "8": ("Around the burger RV", "gate_zone", (-1888, 1144), W), "9": ("Around Barb's flower bed", "office_zone", (0, 2160), W),
 "16": ("Around the mattress ring", "office_zone", (-768, 2068), S), "10": ("Around the boats", "docks_zone", (1384, 1024), W),
 "11": ("Around the garbage mountain", "dump_zone", (16, -2304), W), "12": ("Around the sleeper", "dump_zone", (700, -2300), W),
 "22": ("Up through High Rent", "dump_zone", (32, -2676), N), "23": ("Around the Ice Box, and through it", "lane_zone", (-1240, -2084), N),
 "24": ("Around Suds and Snacks, and through it", "lane_zone", (-1200, -2500), N), "14": ("Around the pump house", "still_zone", (1600, -2464), W),
 "15": ("Around the motorhome", "camp_zone", (-1850, 2048), W)}
LAPS = {
 "N": ("North lap", "Julian's, Front Gate, Supervisor's Office", [(-200, 690), (0, 772), (128, 860), (0, 1280), (-1000, 1312), (-1250, 1312), (-1420, 1250), (-1440, 760), (-1250, 640), (-700, 668)]),
 "W": ("West lap", "Julian's, Trailer Row, Catnap Acres, Front Gate", [(-200, 600), (20, 290), (-128, -416), (-150, -790), (-1000, -780), (-1310, -800), (-1410, -400), (-1408, 420), (-1400, 640), (-1250, 640), (-700, 668)]),
 "E": ("Lake lap", "Julian's, Supervisor's Office, The Docks, Trailer Row", [(-200, 690), (0, 772), (128, 860), (0, 1280), (290, 1424), (600, 1350), (1070, 1260), (1200, 290), (1080, 100), (1080, -700), (300, -640), (-128, -416), (20, 290)]),
 "S": ("South lap", "Trailer Row, The Dump, Low Rent Lane, Catnap Acres", [(128, -1824), (0, -1990), (-440, -2300), (-672, -2384), (-1090, -2330), (-1088, -2016), (-1744, -1824), (-1744, -1700), (-1410, -1060), (-1312, -800), (-1120, -900), (-1120, -1330), (-190, -1330)]),
 "C": ("Campground lap", "Julian's, Supervisor's Office, The Campground, Front Gate", [(-200, 690), (0, 772), (128, 860), (0, 1280), (-640, 1310), (-640, 1540), (-896, 1610), (-896, 1830), (-1248, 2224), (-1650, 2160), (-1920, 1504), (-1440, 1200), (-1420, 700), (-1250, 640), (-700, 668)]),
 "28": ("Round the obstacle course", "field_zone", [(-1950, -548), (-1816, -580), (-1816, -700), (-1836, -900), (-1720, -1070), (-1720, -1240), (-1720, -1370), (-1900, -1396), (-2100, -1396), (-2128, -1260), (-2140, -1070), (-2248, -960), (-2256, -700), (-2230, -556)]),
 "29": ("Round the campground", "camp_zone", [(-1386, 2210), (-1386, 1837), (-1503, 1660), (-1668, 1641), (-1902, 1638), (-2045, 1707), (-2045, 1863), (-2104, 1993), (-2104, 2184), (-1980, 2340), (-1737, 2340), (-1564, 2262)]),
 "30": ("Round the still", "still_zone", [(1380, -2464), (1400, -2280), (1700, -2200), (1980, -2350), (1980, -2650), (1860, -2760), (1560, -2730), (1400, -2690)]),
 "P": ("Power lap", "Trailer Row, The Dump, Lahey's Still", [(128, -1824), (440, -2080), (900, -2464), (1056, -2464), (1180, -2464), (1312, -2100), (1312, -1824), (1080, -1540), (130, -1560)])}
CUTS = {
 "13": ("Through J-Roc's studio", "row_zone", [(-384, -790), (-384, -1060), (-896, -1090), (-896, -1330)]), "17": ("Through the guest shed", "field_zone", [(-2048, -880), (-1976, -540)]),
 "18": ("Over the mattress ring", "office_zone", [(-480, 2192), (-1060, 2192)]), "25": ("Through the office", "office_zone", [(-640, 1310), (-640, 1540), (-896, 1610), (-896, 1830)]),
 "26": ("Through Marguerite's", "docks_zone", [(464, 1440), (464, 1200), (800, 1170), (800, 920)]), "27": ("Through the Back Forty", "dump_zone", [(832, -2480), (832, -2640), (600, -2768)])}


class Finder:
    def __init__(self, room=6, block=()):
        g = L.walk_grid([d.n for d in L.DOORS]); self.g = g; W, H = L.GW, L.GH
        for x1, y1, x2, y2 in block:
            for i in range(*(L.cell(v, 0)[0] for v in (x1, x2))):
                for j in range(*(L.cell(0, v)[1] for v in (y1, y2))): g[j][i] = 0
        d = [[0] * W for _ in range(H)]  # how many squares to the nearest blocked one, any direction
        for j in range(H):
            for i in range(W):
                if g[j][i] and 0 < i < W - 1 and 0 < j < H - 1: d[j][i] = 1 + min(d[j - 1][i - 1], d[j - 1][i], d[j - 1][i + 1], d[j][i - 1])
        for j in range(H - 2, 0, -1):
            for i in range(W - 2, 0, -1):
                if g[j][i]: d[j][i] = min(d[j][i], 1 + min(d[j + 1][i + 1], d[j + 1][i], d[j + 1][i - 1], d[j][i + 1]))
        self.d, self.room, self.h = d, room, {}

    def level(self, i, j):
        if (i, j) not in self.h: self.h[i, j] = L.level_at(L.GX + 8 * i + 4, L.GY + 8 * j + 4)
        return self.h[i, j]

    def leg(self, a, b, room):
        s, e = L.cell(*a), L.cell(*b); best, came, q = {s: 0}, {}, [(0, s)]
        while q:
            _, c = heapq.heappop(q)
            if c == e: break
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    n = (c[0] + di, c[1] + dj)
                    if n == c or not (0 <= n[0] < L.GW and 0 <= n[1] < L.GH) or self.d[n[1]][n[0]] < room or abs(self.level(*n) - self.level(*c)) > 9: continue
                    cost = best[c] + hypot(di, dj) * (1 + 6 / self.d[n[1]][n[0]])
                    if cost < best.get(n, 1e9): best[n] = cost; came[n] = c; heapq.heappush(q, (cost + hypot(n[0] - e[0], n[1] - e[1]), n))
        if e not in came and e != s: return None
        out = [e]
        while out[-1] != s: out.append(came[out[-1]])
        return out[::-1]

    def clear(self, a, b, room):
        n = max(1, int(hypot(b[0] - a[0], b[1] - a[1]) * 2)); was = None
        for k in range(n + 1):
            i, j = round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n)
            if self.d[j][i] < room - 1: return False
            h = self.level(i, j)
            if was is not None and abs(h - was) > 9: return False
            was = h
        return True

    def near(self, p, room):
        """The closest spot to this one that is roomy enough."""
        i, j = L.cell(*p)
        for r in range(0, 16):
            ring = [(i + a, j + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if max(abs(a), abs(b)) == r]
            good = [c for c in ring if 0 <= c[0] < L.GW and 0 <= c[1] < L.GH and self.d[c[1]][c[0]] >= room and abs(self.level(*c) - self.level(i, j)) < 9]
            if good:
                c = min(good, key=lambda c: hypot(c[0] - i, c[1] - j)); return L.GX + 8 * c[0], L.GY + 8 * c[1]
        return p

    def find(self, pts, closed=True, room=None):
        room = room or self.room; pts = [self.near(tuple(p), room) for p in pts]; path = []
        for a, b in zip(pts, pts[1:] + pts[:1] if closed else pts[1:]):
            leg = self.leg(a, b, room)
            if leg is None: return f"no way from {a} to {b} (room there {self.d[L.cell(*a)[1]][L.cell(*a)[0]]}, {self.d[L.cell(*b)[1]][L.cell(*b)[0]]})"
            path += leg[:-1]
        path.append(leg[-1]); keep, at = [path[0]], 0
        while at < len(path) - 1:
            far = min(len(path) - 1, at + (len(path) // 4 if closed else len(path)))
            while far > at + 1 and not self.clear(path[at], path[far], room): far -= max(1, (far - at) // 12)
            keep.append(path[far]); at = far
        if closed: keep = keep[:-1]
        return [(L.GX + 8 * i, L.GY + 8 * j) for i, j in keep]

    def loop(self, x, y, ray=(1, 0), room=None):
        """The shortest closed loop round this point that keeps to roomy ground. ray points to a side the loop has to cross."""
        room = room or self.room; ci, cj = L.cell(x, y); i, j = ci, cj
        while 0 <= i < L.GW and 0 <= j < L.GH and self.d[j][i] < room: i += ray[0]; j += ray[1]
        if not (0 <= i < L.GW and 0 <= j < L.GH): return "nothing open that way"
        start, goal = (i, j, 0), None; best, came, q = {start: 0}, {}, [(0, start)]
        while q:
            cost, c = heapq.heappop(q)
            if cost > best[c]: continue
            if c[:2] == start[:2] and c[2]: goal = c; break
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    a, b = c[0] + di, c[1] + dj
                    if (not di and not dj) or not (0 <= a < L.GW and 0 <= b < L.GH) or self.d[b][a] < room or abs(self.level(a, b) - self.level(c[0], c[1])) > 9: continue
                    turn = c[2]
                    if ray[0]: turn += ((b > cj) - (c[1] > cj)) * ray[0] if (min(a, c[0]) - ci) * ray[0] > 0 else 0
                    else: turn -= ((a > ci) - (c[0] > ci)) * ray[1] if (min(b, c[1]) - cj) * ray[1] > 0 else 0
                    if abs(turn) > 1: continue
                    n, k = (a, b, turn), cost + hypot(di, dj) * (1 + 3 / self.d[b][a])
                    if k < best.get(n, 1e9): best[n] = k; came[n] = c; heapq.heappush(q, (k, n))
        if not goal: return "no way round it"
        path = [goal]
        while path[-1] != start: path.append(came[path[-1]])
        path = [c[:2] for c in path[::-1]]; keep, at = [path[0]], 0
        while at < len(path) - 1:
            far = min(len(path) - 1, at + len(path) // 5)
            while far > at + 1 and not self.clear(path[at], path[far], room): far -= 1
            keep.append(path[far]); at = far
        return [(L.GX + 8 * a, L.GY + 8 * b) for a, b in keep[:-1]]


F = None
def work(k):
    global F
    if F is None:
        F = Finder()
    if k == "16":  # round the ring, not over it
        n, z, c, ray = LOOPS[k]; return k, n, z, True, Finder(block=[(-992, 2064, -544, 2320)]).loop(*c, ray)
    if k in LOOPS: n, z, c, ray = LOOPS[k]; return k, n, z, True, F.loop(*c, ray)
    n, z, pts = (LAPS.get(k) or CUTS[k]); return k, n, z, k in LAPS, F.find(pts, k in LAPS)


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool: got = list(pool.map(work, [*LOOPS, *LAPS, *CUTS]))
    bad = [g for g in got if isinstance(g[4], str)]
    for k, n, _, _, why in bad: print(f"{k}  {n}: {why}")
    print(f"{len(got) - len(bad)} of {len(got)} routes found")
    if bad: sys.exit(1)
    if "write" in sys.argv:
        p = Path(L.__file__); t = p.read_text(encoding="utf-8"); i = t.index("ROUTES = ["); j = t.index("ITEMS = [", i)
        lines = [f'    Route("{k}", "{n}", "{z}", {c}, {pts}),' for k, n, z, c, pts in got]
        p.write_text(t[:i] + "ROUTES = [  # found by tools/routes.py: every one is at least 96 wide\n" + "\n".join(lines) + "\n]\n\n" + t[j:], encoding="utf-8", newline="\n"); print("Written to tools/layout.py")

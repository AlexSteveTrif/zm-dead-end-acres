"""Finds everything on the map that isn't resting on something, before it's built. Run py tools/greybox.py first.

    py tools/preview/floating.py            what hangs in the air, how high above whatever is under it, and where
    py tools/preview/floating.py all        also what only touches something with its side, and what sticks out over an edge

It starts at the ground and works its way up. A block is held when it touches the ground or another block that is held. A prop is
held when it stands on one of those, touches it, or touches another prop that is held. Grass and paper hold nothing, and neither
do much smaller things. What's left hangs in the air. Everything is measured as it really is, turned and sized, and blocks nobody
can see hold nothing. Strings and wires need something to be tied to at both ends. Each one comes with the line of code that made it, and "drop" is how far it has to go down until it rests on
something. Blender does the sums, in about half a minute."""
import json, re, subprocess, sys
from itertools import combinations
from pathlib import Path

if "bpy" not in sys.modules:
    import shots, stock as S

NEAR = 1.3  # how close counts as touching, in inches
SKIP = ("info_volume", "trigger_use", "umbra_volume", "volume_sun", "volume_fpstool")
# What's allowed to touch only with its side, because it hangs on a wall, a wire or a branch
HANGS = ("light_string", "lamp", "light_led", "light_fixture", "blinds", "clothes_hanging", "sign", "poster", "curtain", "antenna", "zapper", "conduit", "trap_control", "mirror", "clock", "picture", "ac_unit_wall",
         "sat_dish", "hanging", "life_preserver", "lantern", "yarn", "mouse_pink", "buoy")
FLIMSY = ("foliage", "grass", "3arc_park", "debris_trash", "leaves", "netting", "wrapper", "playing_cards", "napkin")  # these hold nothing but each other

def read_blocks(repo, kinds):
    """Every block and sheet you can see: how its sides face, its corners, its triangles and what it wears"""
    import numpy as np, mapfile as M
    out = []
    for name in ("blocks", "looks"):
        for ent in M.split((repo / "map/prefabs" / f"{name}.map").read_text(encoding="utf-8"))[1]:
            if M.keys_of(ent).get("classname") in SKIP: continue
            for part in re.split(r"(?m)^(?=// brush \d+ *$)", ent)[1:]:
                who = re.search(r'guid "([^"]+)"', part)[1]
                for planes, wears in M.sides_of(part):
                    if any(t.lower() in kinds for t in wears): out.append(dict(who=who, planes=planes, wears=next(t.lower() for t in wears if t.lower() in kinds)))
                for wears, rows in M.sheets_of(part):
                    if wears.lower() not in kinds: continue
                    g = np.array([[p[:3] for p in r] for r in rows]); cells = [(i, j) for i in range(len(g) - 1) for j in range(len(g[0]) - 1)]
                    out.append(dict(who=who, planes=None, wears=wears.lower(), corners=g.reshape(-1, 3), tris=[t for i, j in cells for t in ((g[i, j], g[i + 1, j], g[i + 1, j + 1]), (g[i, j], g[i + 1, j + 1], g[i, j + 1]))]))
    many = {}
    for b in out:
        if b["planes"] is not None: many.setdefault(len(b["planes"]), []).append(b)
    for n, some in many.items():
        three = np.array(list(combinations(range(n), 3)))
        for at in range(0, len(some), 200):  # its corners are where three sides meet, inside all the others
            P = np.array([[(*way, far) for way, far in b["planes"]] for b in some[at:at + 200]], float); P /= np.linalg.norm(P[..., :3], axis=2, keepdims=True)
            a, b, c = (P[:, three[:, k]] for k in range(3)); u, v, w = np.cross(b[..., :3], c[..., :3]), np.cross(c[..., :3], a[..., :3]), np.cross(a[..., :3], b[..., :3]); size = (a[..., :3] * u).sum(-1); ok = abs(size) > 1e-6
            p = (a[..., 3:] * u + b[..., 3:] * v + c[..., 3:] * w) / np.where(ok, size, 1)[..., None]; ok &= (np.einsum("bkj,bcj->bck", P[..., :3], p) <= P[:, None, :, 3] + .01).all(-1)
            for k in range(len(P)): some[at + k].update(planes=P[k], corners=np.unique(p[k][ok[k]].round(2), axis=0))
    out = [b for b in out if len(b["corners"]) > 2]
    for b in out:
        if b["planes"] is None: continue
        b["tris"] = []
        for side in b["planes"]:
            way, far = side[:3], side[3]; f = b["corners"][abs(b["corners"] @ way - far) < .03]
            if len(f) > 2: u = np.cross(way, (1, 0, 0) if abs(way[2]) > .9 else (0, 0, 1)); d = f - f.mean(0); f = f[np.argsort(np.arctan2(d @ np.cross(way, u), d @ u))]; b["tris"] += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
    return [b for b in out if b["tris"]]

def work(folder, repo):
    """Runs inside Blender"""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    folder, repo = Path(folder), Path(repo); sys.path.insert(0, str(repo / "tools")); rng = np.random.default_rng(1); down = Vector((0, 0, -1))
    scene = json.loads((folder / "scene.json").read_text())["scene"]; kinds = {w["mat"]: w["kind"] for w in scene["world"]}
    def tree(tris): return BVHTree.FromPolygons(tris.reshape(-1, 3).tolist(), [(k, k + 1, k + 2) for k in range(0, len(tris) * 3, 3)])
    def dots(tris, n):
        """n spots spread evenly over a surface"""
        size = np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1) + 1e-9; t = tris[rng.choice(len(tris), n, p=size / size.sum())]; a, b = rng.random((2, n, 1)); a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
        return t[:, 0] + a * (t[:, 1] - t[:, 0]) + b * (t[:, 2] - t[:, 0])
    def overlapping(lo, hi, lo2, hi2):
        """For each of the first boxes, which of the second come near it"""
        order = np.argsort(lo2[:, 0]); left = lo2[order, 0]; wide = (hi2[:, 0] - lo2[:, 0]).max()
        for a in range(len(lo)):
            some = order[np.searchsorted(left, lo[a][0] - wide - NEAR):np.searchsorted(left, hi[a][0] + NEAR, "right")]; yield a, some[((lo2[some] <= hi[a] + NEAR) & (hi2[some] >= lo[a] - NEAR)).all(1)]
    def spread(line, safe, near):
        """Everything these hold up, and what that holds up in turn"""
        line = [k for k in dict.fromkeys(line) if not safe[k]]; safe[line] = True; new = list(line)
        while line:
            for k in near[line.pop()]:
                if not safe[k]: safe[k] = True; line.append(k); new.append(k)
        return new

    # The blocks: which of them touch each other, starting from the ground
    B = read_blocks(repo, kinds); n = len(B); lo, hi = np.array([b["corners"].min(0) for b in B]), np.array([b["corners"].max(0) for b in B]); size = hi - lo; flat = np.array([b["planes"] is None for b in B]); stain = np.array([b["planes"] is None and kinds[b["wears"]] == 2 and "water" not in b["wears"] for b in B]); lo[flat] -= .8; hi[flat] += .8
    planes, corners = np.zeros((n, max(len(b["planes"]) for b in B if b["planes"] is not None), 4)), np.zeros((n, max(len(b["corners"]) for b in B if b["planes"] is not None), 3))
    for k, b in enumerate(B):
        if not flat[k]: planes[k, :len(b["planes"])] = b["planes"]; corners[k] = b["corners"][np.arange(corners.shape[1]) % len(b["corners"])]
    in_block = lambda p, k, near=NEAR: bool(not flat[k] and len(p) and ((p @ planes[k, :, :3].T - planes[k, :, 3]).max(1) < near).any())
    pairs = np.concatenate([np.stack((np.full(len(o), a), o), 1) for a, o in overlapping(lo, hi, lo, hi)]); pairs = pairs[pairs[:, 0] < pairs[:, 1]]; beside = [[] for _ in B]; solid = pairs[~flat[pairs].any(1)]
    for at in range(0, len(solid), 4000):
        a, b = solid[at:at + 4000].T; apart = np.maximum((np.einsum("mpj,mcj->mpc", planes[a, :, :3], corners[b]) - planes[a, :, None, 3]).min(2).max(1), (np.einsum("mpj,mcj->mpc", planes[b, :, :3], corners[a]) - planes[b, :, None, 3]).min(2).max(1))
        for i, j in solid[at:at + 4000][apart <= NEAR].tolist(): beside[i].append(j); beside[j].append(i)
    for i, j in pairs[flat[pairs].sum(1) == 1].tolist():
        s, o = (i, j) if flat[i] else (j, i)
        if not stain[s] and in_block(np.concatenate([B[s]["corners"], np.array(B[s]["tris"]).mean(1)]), o, 2): beside[i].append(j); beside[j].append(i)
    own_tree = {}
    for i, j in pairs[flat[pairs].all(1) & ~stain[pairs].any(1)].tolist():  # flags on a string
        if len(B[i]["corners"]) * len(B[j]["corners"]) > 9000: continue
        for k in (i, j): own_tree.setdefault(k, tree(np.array(B[k]["tris"])))
        if any(own_tree[b].find_nearest(Vector(v), NEAR)[0] is not None for a, b in ((i, j), (j, i)) for v in B[a]["corners"]): beside[i].append(j); beside[j].append(i)
    fine = np.zeros(n, bool); spread([k for k in range(n) if lo[k][2] <= (1 if flat[k] else -4) and min(size[k][:2]) > 100], fine, beside)
    while True:  # posts that go down through a sheet, such as the bottom of the lake
        world = tree(np.concatenate([np.array(B[k]["tris"]) for k in range(n) if fine[k] and not stain[k]]))
        if not spread([k for k in np.nonzero(~fine & ~stain)[0] if any(world.find_nearest(Vector(v), NEAR)[0] is not None or world.ray_cast(Vector((v[0], v[1], hi[k][2])), down, hi[k][2] - lo[k][2] + .01)[0] is not None for v in B[k]["corners"])], fine, beside): break

    # The props: what stands on those blocks, and what stands on that
    shapes, props = [], []
    for m in scene["models"]:
        data = np.fromfile(folder / m["bin"], np.float32).reshape(-1, 8)[:, :3]; hard = [p for p in m["parts"] if p["kind"] < 2] or m["parts"]; data = np.concatenate([data[p["at"]:p["at"] + p["n"]] for p in hard])  # a bottle is see-through all over
        more = 8 if "light_string" in m["bin"] else 1; tris, spots = data.reshape(-1, 3, 3).astype(float), np.unique(data.round(1), axis=0); shapes.append(dict(name=Path(m["bin"]).stem, tree=tree(tris), spots=spots, some=np.concatenate([spots[rng.choice(len(spots), min(len(spots), 120 * more), replace=False)], dots(tris, 220 * more)])))
        for i in m["inst"]: props.append((len(shapes) - 1, np.array(i[:9]).reshape(3, 3).T, np.array(i[9:])))
    N = len(props); low, high, held, gap, over, feet = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N, bool), np.full(N, 999.0), np.zeros(N), [None] * N
    for a, (k, R, at) in enumerate(props):
        p = shapes[k]["spots"] @ R.T + at; low[a], high[a] = p.min(0), p.max(0); f = p[p[:, 2] < low[a][2] + max(1.0, .04 * (high[a][2] - low[a][2]))]; f = feet[a] = f[rng.choice(len(f), min(len(f), 32), replace=False)]; gaps = []
        for x, y, z in f:  # from its top down: a floor inside it or just under it holds it
            hit = world.ray_cast(Vector((x, y, high[a][2] + .5)), down, high[a][2] - z + 600)[0]; gaps.append(max(0, z - hit.z) if hit is not None else 999)
        gap[a], over[a] = min(gaps), np.mean(np.array(gaps) > 5); held[a] = gap[a] <= NEAR
    points = lambda a: np.concatenate([shapes[props[a][0]]["some"] @ props[a][1].T + props[a][2], feet[a]])
    def by(p, b):
        """Whether any of these spots is right at the surface of prop b, or just inside it"""
        q, Q, there = props[b]; grown = np.linalg.norm(Q[:, 0]); p = p[((p > low[b] - NEAR) & (p < high[b] + NEAR)).all(1)]
        for v in (p - there) @ np.linalg.inv(Q).T:
            spot, way, _, far = shapes[q]["tree"].find_nearest(Vector(v))
            if spot is not None and (far * grown < NEAR or (far * grown < 4 and (Vector(v) - spot).dot(way) < 0)): return True
        return False
    big, weak = (high - low).max(1), np.array([any(w in shapes[k]["name"] for w in FLIMSY) for k, *_ in props])
    can = lambda a, b: big[a] > .3 * big[b] and (weak[b] or not weak[a])  # whether a can hold b
    loose, next_to, done = np.nonzero(~held)[0], [[] for _ in props], set()
    for i, near in overlapping(low[loose], high[loose], low, high):
        a = loose[i]; mine = points(a)
        for b in near:
            if b != a and (min(a, b), max(a, b)) not in done:
                done.add((min(a, b), max(a, b)))
                if (can(a, b) or can(b, a)) and (by(mine, b) or by(points(b), a)):
                    if can(a, b): next_to[a].append(b)
                    if can(b, a): next_to[b].append(a)
    safe = np.zeros(N, bool); spread(np.nonzero(held)[0], safe, next_to); leaning = set(a for a in loose if not safe[a] and any(world.find_nearest(Vector(v), NEAR)[0] is not None for v in points(a))); spread(leaning, safe, next_to)
    while True:  # blocks that rest on props, and props that rest on those
        rest = np.nonzero(~fine & ~stain)[0]; new = []
        for i, near in overlapping(lo[rest], hi[rest], low, high):
            k = rest[i]; mine = np.concatenate([B[k]["corners"], dots(np.array(B[k]["tris"]), 80)])
            if any(safe[b] and (in_block(points(b), k) or by(mine, b)) for b in near): new.append(k)
        new = spread(new, fine, beside)
        if not new: break
        still = np.nonzero(~safe)[0]; spread([still[i] for i, near in overlapping(low[still], high[still], lo[new], hi[new]) if any(in_block(points(still[i]), new[k]) for k in near)], safe, next_to)

    def drop(a):
        """How far this can fall before it lands on something"""
        p = points(a); under = [b for b in np.nonzero(((low[:, :2] < high[a][:2]) & (high[:, :2] > low[a][:2])).all(1) & (low[:, 2] < high[a][2]))[0] if b != a and safe[b] and not weak[b]]; far = 999.0
        for v in p:
            hit = world.ray_cast(Vector(v), down, 900)[0]; far = min(far, v[2] - hit.z if hit is not None else 999)
        for b in under:
            q, Q, there = props[b]; back = np.linalg.inv(Q); way = Vector(back @ (0, 0, -1)); way.normalize(); grown = np.linalg.norm(Q[:, 0])
            for v in p[((p[:, :2] > low[b][:2]) & (p[:, :2] < high[b][:2])).all(1)]:
                hit = shapes[q]["tree"].ray_cast(Vector(back @ (v - there)), way, 900)[3]; far = min(far, hit * grown if hit is not None else 999)
        return round(far, 1)
    hard = tree(np.concatenate([np.array(B[k]["tris"]) for k in range(n) if fine[k] and not flat[k]])); ties = []
    tied = json.loads((folder / "ties.json").read_text())
    for who, *at in tied:
        if sum(max(abs(a - b) for a, b in zip(at, other)) < 1 for _, *other in tied) > 1: continue  # one string goes on where another stops
        p = Vector(at); near = np.nonzero(safe & ((low < np.array(at) + 5) & (high > np.array(at) - 5)).all(1) & ~weak)[0]
        if hard.find_nearest(p, 6.5)[0] is None and not any("light_string" not in shapes[props[b][0]]["name"] and (d := shapes[props[b][0]]["tree"].find_nearest(Vector(np.linalg.inv(props[b][1]) @ (np.array(at) - props[b][2])))[3]) is not None and d * np.linalg.norm(props[b][1][:, 0]) < 5 for b in near): ties.append(dict(what="string or wire", at=at, gap=0, how="loose", by=who))
    out = ties + [dict(what=shapes[props[a][0]]["name"], at=props[a][2].round(1).tolist(), gap=round(min(gap[a], 999), 1), drop=drop(a), how="side" if safe[a] else "air") for a in range(N) if not safe[a] or a in leaning]
    out += [dict(what=shapes[props[a][0]]["name"], at=props[a][2].round().tolist(), gap=round(over[a], 2), how="edge") for a in np.nonzero(held & (over > .6))[0] if not next_to[a]]
    seen = fine | stain
    for k in range(n):  # blocks that touch each other are one thing
        if seen[k]: continue
        one = spread([k], seen, beside); a, b = lo[one].min(0), hi[one].max(0); foot = [c for j in one for c in B[j]["corners"] if c[2] < a[2] + 1][:40]; hits = [(c, world.ray_cast(Vector(c), down, 900)[0]) for c in foot]
        out.append(dict(what="block: " + B[k]["wears"], at=((a + b) / 2).round().tolist(), gap=round(float(min((c[2] - h.z for c, h in hits if h is not None), default=999)), 1), how="air", who=B[k]["who"], many=len(one), size=(b - a).round(1).tolist()))
    (folder / "floating.json").write_text(json.dumps(dict(props=N, blocks=n, found=out)))

def makers():
    """The line of code behind everything in looks.map, by its id. It lays the whole park out once more and takes notes"""
    import greybox, looks, mapfile as M
    found, plain, mine = {}, looks.Scene.name, {v.__name__ for v in vars(looks.Scene).values() if callable(v)}
    def name(self, what):
        n, f, path = plain(self, what), sys._getframe(1), []
        while f:
            if Path(f.f_code.co_filename).parent == S.REPO / "tools" and not (f.f_code.co_name in mine and f.f_code.co_filename.endswith("looks.py")): path.append(f"{Path(f.f_code.co_filename).name}:{f.f_lineno} {f.f_code.co_name}")
            f = f.f_back
        for each in (n, f"model {n}", *(f"{n} {k}" for k in range(40 if what == "words" else 0))): found[M.new_id(each)] = " < ".join(path[:2])
        now[0] = path; return n
    now, ties, plain_tie = [[]], [], looks.Scene.tie
    def tie(self, *ends):
        name(self, "tie"); plain_tie(self, *ends); ties.extend((" < ".join(now[0][:2]), *end) for end in self.ties[-len(ends):])
    looks.Scene.name, looks.Scene.tie = name, tie
    try: looks.build(greybox.build()[1])
    finally: looks.Scene.name, looks.Scene.tie = plain, plain_tie
    (S.CACHE / "view" / "ties.json").write_text(json.dumps(ties))
    where = {}
    for ent in M.split((S.REPO / "map/prefabs/looks.map").read_text(encoding="utf-8"))[1]:
        k = M.keys_of(ent)
        if "model" in k: where.setdefault(k["model"].lower(), []).append(([float(v) for v in k["origin"].split()], found.get(re.search(r'guid "([^"]+)"', ent)[1], "tools/greybox.py")))
    return lambda f: f["by"] if "by" in f else found.get(f.get("who"), "tools/greybox.py") if "who" in f else min(where.get(f["what"], [((0, 0, 0), "a prefab of Treyarch's")]), key=lambda w: sum((a - b) ** 2 for a, b in zip(w[0], f["at"])))[1]

def main():
    import free_models
    shots.scene(); folder, maker = S.CACHE / "view", makers()
    job = subprocess.run([str(free_models.blender()), "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", str(folder), str(S.REPO)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if job.returncode: sys.exit("Blender could not do it:\n" + job.stdout[-3000:])
    got = json.loads((folder / "floating.json").read_text()); found = {k: [f for f in got["found"] if f["how"] == k] for k in ("air", "loose", "side", "edge")}; odd = [f for f in found["side"] if not any(h in f["what"] for h in HANGS)]
    print(f"Looked at {got['props']} props and {got['blocks']} blocks. {len(found['air']) or 'None'} of them hang in the air, and {len(found['loose']) or 'no'} strings have a loose end.")
    for title, some in (("IN THE AIR", found["air"]), ("TIED TO NOTHING", found["loose"]), *((("ONLY TOUCHING WITH A SIDE", odd), ("STICKING OUT OVER AN EDGE", found["edge"])) if sys.argv[1:] == ["all"] else ())):
        many = {}
        for f in some: many.setdefault((maker(f), f["what"]), []).append(f)
        if many: print(f"\n{title}:")
        for (who, what), all_ in sorted(many.items()):
            print(f"  {who:52} {len(all_):3} x {what:42} " + "  ".join(",".join(f"{v:g}" for v in f["at"]) + (f" (drop {f['drop']:g})" if "drop" in f else f" ({f['gap']:g} up, {' x '.join(f'{v:g}' for v in f['size'])})" if "size" in f else "") for f in sorted(all_, key=lambda f: -f.get("drop", f["gap"]))[:6]))
    sys.exit(1 if found["air"] or found["loose"] else 0)

if __name__ == "__main__":
    if "bpy" in sys.modules: work(*sys.argv[-2:])
    elif sys.argv[1:] not in ([], ["all"]): sys.exit(__doc__)
    else: sys.path.insert(0, str(S.REPO / "tools")); main()

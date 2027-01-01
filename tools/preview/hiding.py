"""The hiding places of the novels in the secret quest. Run py tools/greybox.py first.

    py tools/preview/hiding.py              whether every novel can be reached, looked at and taken, by the same rules as dea_novels.gsc
    py tools/preview/hiding.py find         new places to choose from, on furniture, crates and yards in every area

Use the first one after anything near a hiding place has moved. They're listed in HIDING in tools/library.py. "seen" is how much of the
area round it has a clear view of the book, so a low number is a good hiding place. Blender does the sums, in about a minute."""
import json, subprocess, sys
from pathlib import Path

if "bpy" not in sys.modules:
    import shots, stock as S

SOFT = ("foliage", "grass", "3arc_park", "leaves", "netting", "debris_trash", "flower")  # you can see past these
REACH, EYES = 64, 60  # how far away you can be, as in dea_novels.gsc, and how high a player's eyes are

def work(view, repo, mode):
    """Runs inside Blender"""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    view, repo = Path(view), Path(repo); sys.path.insert(0, str(repo / "tools")); import layout as L, library
    rng = np.random.default_rng(20); scene = json.loads((view / "scene.json").read_text())["scene"]
    tree = lambda p: BVHTree.FromPolygons(p.tolist(), [(k, k + 1, k + 2) for k in range(0, len(p), 3)])
    W = np.fromfile(view / "world.bin", np.float32); W = W.reshape(-1, W.size // sum(w["n"] for w in scene["world"])); corners, wears = [], []
    for w in scene["world"]:
        if w["kind"] == 2 and "water" not in w["mat"]: continue  # stains
        corners.append(W[w["at"]:w["at"] + w["n"], :3]); wears += [w["mat"]] * (w["n"] // 3)
    world, shapes, props = tree(np.concatenate(corners).astype(float)), [], []
    for m in scene["models"]:
        name = Path(m["bin"]).stem
        if any(s in name for s in SOFT): continue
        d = np.fromfile(view / m["bin"], np.float32).reshape(-1, 8)[:, :3]; parts = [p for p in m["parts"] if p["kind"] < 2] or m["parts"]; d = np.concatenate([d[p["at"]:p["at"] + p["n"]] for p in parts]); ends = d.min(0), d.max(0)
        box = np.array([[ends[a][0], ends[b][1], ends[c][2]] for a in (0, 1) for b in (0, 1) for c in (0, 1)])
        for i in m["inst"]: R, at = np.array(i[:9]).reshape(3, 3).T, np.array(i[9:12]); q = box @ R.T + at; props.append((len(shapes), np.linalg.inv(R), at, q.min(0), q.max(0)))
        shapes.append([name, d, None])
    lo, hi = np.array([p[3] for p in props]), np.array([p[4] for p in props])
    def ray(a, b):
        """The first thing between two spots, as where it is and what. Nothing if the way is clear"""
        a, b = np.asarray(a, float), np.asarray(b, float); way = b - a; far = np.linalg.norm(way); best, what = far, None; hit = world.ray_cast(Vector(a), Vector(way / far), far)
        if hit[0] is not None: best, what = hit[3], wears[hit[2]]
        with np.errstate(divide="ignore", invalid="ignore"): s, e = (lo - a) / way, (hi - a) / way; near, off = np.nanmax(np.minimum(s, e), 1), np.nanmin(np.maximum(s, e), 1)
        for k in np.nonzero((near <= off) & (off >= 0) & (near <= 1))[0]:
            n, back, at = props[k][:3]; shape = shapes[n]; shape[2] = shape[2] or tree(shape[1]); p = back @ (a - at); d = Vector(back @ (b - at) - p); hit = shape[2].ray_cast(Vector(p), d.normalized(), d.length)
            if hit[0] is not None and hit[3] / d.length * far < best: best, what = hit[3] / d.length * far, shape[0]
        return (a + way / far * best, what) if what else None
    seen = L.flood(L.shrink(L.walk_grid([d.n for d in L.DOORS])), *L.home_of("start_zone")); spots = [(L.GX + L.STEP * i, L.GY + L.STEP * j) for j in range(L.GH) for i in range(L.GW) if seen[j][i]]; A = np.array(spots, float)
    eye = lambda c: (*c, L.level_at(*c) + EYES); far_from = lambda x, y: np.linalg.norm(A - (x, y), axis=1)
    def in_view(x, y, z):
        d = far_from(x, y); some = A[(d > 120) & (d < 750)]; some = some[rng.permutation(len(some))[:36]]; return round(float(np.mean([ray(eye(q), (x, y, z)) is None for q in some])), 2) if len(some) else 1
    out = []
    if mode == "check":
        for h in library.hiding():
            near = [tuple(c) for c in A[far_from(h.x, h.y) < REACH] if -24 <= h.z - L.level_at(*c) <= 72]; near = [near[k] for k in rng.permutation(len(near))[:40]]; book = h.x, h.y, h.z + 3.7
            out.append(dict(area=h.area, where=h.where, at=[h.x, h.y, h.z], can=sum(ray(eye(c), book) is None for c in near), of=len(near), seen=in_view(*book), blocked=(ray(eye(near[0]), book) or ("", ""))[1] if near else "nowhere to stand"))
    else:
        things = [(b.name, b[1:5]) for b in L.PROPS if not L.indoors((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2)] + [(f"yard with {y.theme}", y[:4]) for y in L.YARDS]
        for name, (x1, y1, x2, y2) in things[int(mode[-1])::3]:
            for tries in range(46 if (x2 - x1) * (y2 - y1) > 300 else 0):
                x, y = (rng.uniform(a + 5, b - 5) if b - a > 12 else (a + b) / 2 for a, b in ((x1, x2), (y1, y2))); d = far_from(x, y); near = A[d < 52]
                if len(near) < 4: continue
                home = spots[int(np.argmin(d))]; feet, turn = L.level_at(*home), rng.uniform(0, 360); c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); top = feet + (64, 44)[tries % 2]
                hits = [ray((x + a * c - b * s, y + a * s + b * c, top), (x + a * c - b * s, y + a * s + b * c, feet + 9)) for a, b in ((0, 0), (4.5, 3), (4.5, -3), (-4.5, 3), (-4.5, -3))]
                if None in hits: continue
                z = [h[0][2] for h in hits]; book = x, y, max(z) + 3.7
                if max(z) - min(z) > .8 or max(z) > feet + 52 or ray((x, y, max(z) + .8), (x, y, max(z) + 9)) or sum(ray(eye(q), book) is None for q in near[rng.permutation(len(near))[:16]]) < 3: continue
                out.append(dict(area=L.zone_at(*home), where=name, at=[round(x), round(y), round(float(max(z)), 1)], turn=round(turn), on=hits[0][1], seen=in_view(*book))); break
    (view / f"hiding_{mode}.json").write_text(json.dumps(out))

def main(mode):
    sys.path.insert(0, str(S.REPO / "tools")); import free_models
    shots.scene(); view = S.CACHE / "view"
    parts = ["check"] if mode == "check" else ["find0", "find1", "find2"]  # the search is split in three, which all run at the same time
    jobs = [subprocess.Popen([str(free_models.blender()), "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", str(view), str(S.REPO), part], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) for part in parts]
    for job in jobs:
        said = job.communicate()[0]
        if job.returncode: sys.exit("Blender could not do it:\n" + said[-3000:])
    got = [g for part in parts for g in json.loads((view / f"hiding_{part}.json").read_text())]
    if mode == "find":
        for g in sorted(got, key=lambda g: (g["area"], g["seen"])): print(f"{g['area']:12} {g['at'][0]:6},{g['at'][1]:6},{g['at'][2]:6} turned {g['turn']:3}  seen {g['seen']:4.0%}  on {g['on'][:36]:36} {g['where']}")
        sys.exit(0)
    bad = [g for g in got if g["can"] < 3]
    print(f"{len(got)} hiding places. {len(got) - len(bad)} of them can be reached, looked at and taken.")
    for g in bad: print(f"  {g['area']}: {g['where']}, at {g['at']}: from {g['can']} of {g['of']} spots. In the way: {g['blocked'] or 'nothing, but there is little room'}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    if "bpy" in sys.modules: work(*sys.argv[-3:])
    elif sys.argv[1:] not in ([], ["find"]): sys.exit(__doc__)
    else: main("find" if sys.argv[1:] else "check")

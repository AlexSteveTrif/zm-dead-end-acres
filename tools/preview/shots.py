"""Pictures of the park as it stands in map/prefabs, before it's built. Run py tools/greybox.py first.

    py tools/preview/shots.py gate "-1000,640,60,180,-2,75" "-1410,640,60,0,-2"

makes one picture called gate with a view for each of those, two across, and prints where it is. A view is
x,y,z,yaw,pitch and, if you like, how wide it looks (50 if you don't say):
    x,y     where you stand, in the same numbers as tools/layout.py
    z       how high your eyes are: 60 above the floor when you stand. The trailers' floors are at 48
    yaw     0 looks east, 90 north, 180 west, 270 south
    pitch   -10 looks down a little, 10 up a little
Put -3 before the views for three across. It's a stand-in for the game: the shapes, textures and places are right, and
the light, water, effects and fog are not. It reads the map again whenever that has changed, which takes most of a minute."""
import json, os, re, sys, time
from array import array
from math import cos, radians, sin
import stock as S

MINE = {}  # our own models and signs: the picture each one wears
COPY = 1024  # one whole copy of a picture on a sheet, such as a sign, both ways. The game counts it like this for every picture, whatever its size in dots
HIDE = re.compile(r"^(clip.*|traverse|sky|volume|trigger|sun_volume|umbra_volume|volume_fpstool|fog|litfog_volume|lut_volume|t7_decal_grunge_water_puddle_blend|caulk|shadowcaster|lightmap_gray|.*portal.*|mtl_radiant.*)$")
FACE = re.compile(r"^\s*\(\s*(\S+) (\S+) (\S+)\s*\) \(\s*(\S+) (\S+) (\S+)\s*\) \(\s*(\S+) (\S+) (\S+)\s*\) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)")
V = re.compile(r"^\s*v (\S+) (\S+) (\S+)(?: c \d+ \d+ \d+ (\d+))? t (\S+) (\S+)")
sub = lambda a, b: (a[0]-b[0], a[1]-b[1], a[2]-b[2]); dot = lambda a, b: a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def rot(angles):
    p, y, r = (radians(float(v)) for v in angles); cp, sp, cy, sy, cr, sr = cos(p), sin(p), cos(y), sin(y), cos(r), sin(r)
    return ((cp*cy, sr*sp*cy-cr*sy, cr*sp*cy+sr*sy), (cp*sy, sr*sp*sy+cr*cy, cr*sp*sy-sr*cy), (-sp, sr*cp, cr*cp))
mul = lambda A, B: tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3)); app = lambda A, v: tuple(A[i][0]*v[0]+A[i][1]*v[1]+A[i][2]*v[2] for i in range(3))
ONE = ((1,0,0),(0,1,0),(0,0,1)); world, models, skipped, lamps = {}, {}, set(), []

def polys(part):
    f = []
    for line in part.splitlines():
        m = FACE.match(line)
        if m:
            n = [float(m[k]) for k in range(1, 10)]; a, b, c = n[:3], n[3:6], n[6:]; k = cross(sub(a, b), sub(c, b)); l = dot(k, k) ** .5
            if l: k = (k[0]/l, k[1]/l, k[2]/l); f.append((k, dot(k, a), m[10], float(m[11]), float(m[12]), float(m[13]), float(m[14]), float(m[15])))
    for s in f:
        if HIDE.match(s[2]): continue
        n = s[0]; u = cross(n, (1,0,0) if abs(n[2]) > .9 else (0,0,1)); l = dot(u, u) ** .5; u = (u[0]/l, u[1]/l, u[2]/l); v = cross(n, u); o = tuple(x*s[1] for x in n)
        poly = [tuple(o[k]+u[k]*p*2e4+v[k]*q*2e4 for k in range(3)) for p, q in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for g in f:
            if g is s: continue
            nx = []
            for i, p in enumerate(poly):
                q = poly[(i+1) % len(poly)]; dp, dq = dot(g[0], p)-g[1], dot(g[0], q)-g[1]
                if dp <= 1e-3: nx.append(p)
                if (dp < -1e-3 and dq > 1e-3) or (dp > 1e-3 and dq < -1e-3): t = dp/(dp-dq); nx.append(tuple(p[k]+(q[k]-p[k])*t for k in range(3)))
            poly = nx
            if not poly: break
        if len(poly) > 2: yield s, poly

def load(text, R, T, depth, top):
    for ent in re.split(r"(?m)^// entity \d+ *\n", text)[1:]:
        head, *parts = re.split(r"(?m)^\s*// brush \d+ *\n", ent); k = dict(re.findall(r'(?m)^"([^"]+)"\s+"([^"]*)"', head)); c = k.get("classname")
        if c in ("info_volume", "trigger_use", "umbra_volume", "volume_sun", "volume_fpstool"): continue
        at = tuple(float(v) for v in k.get("origin", "0 0 0").split()); P = tuple(a+b for a, b in zip(app(R, at), T))
        if c in ("misc_model", "script_model") or (c == "script_struct" and k.get("targetname") == "zm_perk_machine") or c.startswith("zbarrier"):
            name = {"zbarrier_zmcore_MagicBox": "p6_anim_zm_magic_box", "zbarrier_zmcore_packapunch": "p7_zm_vending_packapunch"}.get(c, k.get("model", "")).lower()
            if name in S.stock()["models"]: models.setdefault(name, []).append((mul(R, rot(k.get("angles", "0 0 0").split())), P, float(k.get("modelscale", 1) or 1)))
            elif name and name != "tag_origin": skipped.add(name)
        elif c == "light": lamps.append(dict(at=P, colour=[float(v) for v in k.get("_color", "1 1 1").split()], stops=float(k.get("stops", 11)), start=float(k.get("falloffdistance", 12)), reach=float(k.get("radius", 100))))
        elif c == "misc_prefab" and depth < 6:
            m = k["model"]; own = m.startswith("_prefabs/zm/zm_dead_end_acres/"); p = os.path.join(S.REPO, "map", "prefabs", m.split("/")[-1]) if own else os.path.join(S.stock()["root"], "map_source", m)
            if os.path.exists(p): load(open(p, encoding="utf-8", errors="replace").read(), mul(R, rot(k.get("angles", "0 0 0").split())), P, depth+1, top and own)
        move = c not in ("worldspawn",)
        for part in parts:
            if re.search(r"(?m)^\s*(mesh|curve)\s*$", part):
                m = re.search(r"toolFlags;\s*(?:\S+;\s*)*\s*(\S+)\s+\S+\s+\d+ \d+ ", part); rows = [[V.match(l) for l in g.splitlines() if V.match(l)] for g in re.split(r"(?m)^\s*\(\s*$", part)[1:]]
                if not m or HIDE.match(m[1]): continue
                mat = m[1].lower(); out = world.setdefault(mat, array("f"))
                g = [[(tuple(a+b for a, b in zip(app(R, tuple(float(x[k]) for k in (1,2,3))), T)), float(x[5])/COPY, float(x[6])/COPY, float(x[4] or 255)/255) for x in r] for r in rows]
                for i in range(len(g)-1):
                    for j in range(len(g[i])-1):
                        a, b, c2, d = g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]; n = cross(sub(b[0], a[0]), sub(d[0], a[0])); l = dot(n, n) ** .5 or 1
                        for q in (a, b, c2, a, c2, d): out.extend((*q[0], q[1], q[2], n[0]/l, n[1]/l, n[2]/l, q[3]))
                continue
            for (n, _, mat, w, h, ox, oy, turn), poly in polys(part):
                mat = mat.lower(); ax = max(range(3), key=lambda q: abs(n[q])); out = world.setdefault(mat, array("f")); N = app(R, n); ct, st = cos(radians(turn)), sin(radians(turn)); vs = []
                for p in poly:
                    a, b = ((p[0], -p[1]) if ax == 2 else (p[1], -p[2]) if ax == 0 else (p[0], -p[2])); a, b = a*ct-b*st, a*st+b*ct; vs.append((*(x+y for x, y in zip(app(R, p), T)), a/w, b/h, *N, 1))
                for i in range(1, len(vs)-1): out.extend(vs[0]); out.extend(vs[i]); out.extend(vs[i+1])

def made_from():
    """What the last picture was made from, to tell when the map has changed"""
    return [round(p.stat().st_mtime) for p in (S.REPO / "map/prefabs/blocks.map", S.REPO / "map/prefabs/looks.map", S.REPO / "tools/looks.py", S.REPO / "tools/light.py", S.REPO / "tools/models.py", *sorted((S.REPO / "free-models/ready").glob("*.json")), S.REPO / "tools/paint.html", S.REPO / "tools/preview/shots.py", S.REPO / "tools/preview/stock.py")]

def export():
    """Turns the map into something a web page can draw"""
    t = time.time(); I = S.stock(); S.our_art(); import looks, video
    ours = S.our_names()
    for n in ours:
        I["models"][n] = {}
        if S.our_picture(n[4:]): MINE[n] = S.our_picture(n[4:]); I["mats"][n] = {"materialType": "lit"}  # the others only wear plain colours
    for n in looks.PAINTED: MINE["dea_" + n] = S.our_picture(n); I["mats"]["dea_" + n] = {"materialType": "lit"}
    if video.STILL.exists(): MINE["dea_tv_screen"] = video.STILL.as_uri(); I["mats"]["dea_tv_screen"] = {"materialType": "lit"}  # a picture from what's on TV
    load((S.REPO / "map/prefabs/blocks.map").read_text(encoding="utf-8"), ONE, (0, 0, 0), 0, True)
    infos = S.models(sorted(n for n in models if n not in ours)) | {n: S.our_model(n[4:]) for n in models if n in ours}
    S.textures(({*world} | {p[0] for i in infos.values() for p in i.get("parts", [])}) - {*MINE})
    look = lambda m: dict(mat=m, tex=MINE.get(m) or ("" if "chrome" in m else S.picture_url(m)), tint=S.tint(m), kind=S.kind(m))
    blob, W, M, at = array("f"), [], [], 0
    for m, a in sorted(world.items(), key=lambda x: S.kind(x[0])): W.append(dict(at=at, n=len(a)//9, **look(m))); blob.extend(a); at += len(a)//9
    for n, inst in models.items():
        if "error" in infos[n]: skipped.add(n); continue
        M.append(dict(bin=f"../mdl/{S.safe(n)}.bin", parts=[dict(at=p[1], n=p[2], **look(p[0])) for p in infos[n]["parts"]], inst=[[round(v, 4) for v in (R[0][0]*s, R[1][0]*s, R[2][0]*s, R[0][1]*s, R[1][1]*s, R[2][1]*s, R[0][2]*s, R[1][2]*s, R[2][2]*s, *P)] for R, P, s in inst]))
    (S.CACHE / "view" / "world.bin").write_bytes(blob.tobytes()); missing = sorted(m for m in world if m not in I["mats"])
    print(f"Read the map: {at//3} triangles of blocks and {sum(map(len, models.values()))} props of {len(M)} kinds, {time.time()-t:.0f} s")
    if missing: print("Materials the Mod Tools don't have:", missing)
    if skipped: print("Props it can't draw:", sorted(skipped)[:12])
    got = dict(world=W, models=M, lamps=lamps); part = S.CACHE / "view" / "scene.part"; part.write_text(json.dumps(dict(made=made_from(), scene=got))); os.replace(part, S.CACHE / "view" / "scene.json"); return got

def scene():
    f = S.CACHE / "view" / "scene.json"
    with S.alone("map"): return was["scene"] if f.exists() and (was := json.loads(f.read_text()))["made"] == made_from() else export()

def picture(name, views, cols=2):
    """One picture with all of these views, each a list of numbers"""
    w, h = (960, 540) if cols < 3 else (720, 405)
    page = (S.REPO / "tools/preview/park.html").read_text(encoding="utf-8").replace("/*SCENE*/null", json.dumps(scene())).replace("/*VIEWS*/[]", json.dumps(views)).replace("/*C*/2", str(cols)).replace("/*W*/960", str(w)).replace("/*H*/540", str(h))
    S.take(name, page, cols * w, -(-len(views) // cols) * h)

if __name__ == "__main__":
    name, *views = sys.argv[1:] or [""]; cols = 2
    if views and re.fullmatch(r"-\d", views[0]): cols = int(views.pop(0)[1:])
    if not views: sys.exit(__doc__)
    picture(name, [[float(x) for x in v.split(",")] for v in views], cols)

"""What the Mod Tools have: every material, picture and 3D model, read straight from their folder.

    py tools/preview/stock.py find oil drum       models with both words in their name, and their size
    py tools/preview/stock.py materials brick     the same for materials
    py tools/preview/stock.py index               read the lists again, after installing more of the Mod Tools

The other preview tools use this one. Everything they make goes in a folder called sunnyvale-preview in the temporary
folder, and never in the project, because some of it is Treyarch's. It's safe to delete: they make it again."""
import json, os, pickle, re, struct, subprocess, sys, tempfile, time
from array import array
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = Path(tempfile.gettempdir()) / "sunnyvale-preview"
OWN = CACHE / "own"  # our own models and signs, converted the way to-game converts them
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
sys.path.insert(0, str(REPO / "tools"))
for f in ("tex", "mdl", "view", "own"): (CACHE / f).mkdir(parents=True, exist_ok=True)

@contextmanager
def alone(job):
    """So two previews started together don't both do the same job. The second one waits, then finds it done"""
    lock = CACHE / f"{job}.busy"
    while True:
        try: lock.mkdir(); break
        except OSError:
            try: old = time.time() - lock.stat().st_mtime > 300
            except OSError: continue
            if old: lock.rmdir()  # left behind by one that was stopped halfway
            else: time.sleep(.5)
    try: yield
    finally: lock.rmdir()

# ---- the lists

HEAD = re.compile(r'^\s*"([^"]+)"\s*([\(\[])\s*"([^"]+)"\s*[\)\]]')
KV = re.compile(r'^\s*"([^"]+)"\s+"([^"]*)"')
KEEP = {"material.gdf": re.compile(r"color|^(materialType|tilingWidth|tilingHeight|alphaTexture|revealMap|normalMap|cosinePowerMap|glossRangeMin|glossRangeMax)$", re.I), "image.gdf": re.compile(r"^baseImage$"),
        "xmodel.gdf": re.compile(r"^(filename|scale|skinOverride)$")}

def tools_folder():
    said = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(REPO / "sync.ps1"), "where"], capture_output=True, text=True).stdout
    at = dict(re.findall(r"(?m)^(Game|Mod Tools):\s+(.+?)\s*$", said)); return at["Game"] if at["Mod Tools"].startswith("inside") else at["Mod Tools"]

def parse(path):
    out, cur = [], None
    with open(path, encoding="latin-1") as f:
        for line in f:
            m = HEAD.match(line)
            if m: cur = (m[1].lower(), m[3] if m[2] == "(" else None, m[3].lower() if m[2] == "[" else None, {}); out.append(cur); continue
            m = cur and KV.match(line)
            if m and m[2] and any(k.search(m[1]) for k in KEEP.values()): cur[3][m[1]] = m[2]
    return out

def index():
    """Reads the Mod Tools' lists, which takes a minute or two, and keeps the parts the previews need"""
    t = time.time(); root = tools_folder(); raw = {}
    files = [os.path.join(d, n) for top in ("texture_assets", "model_export", "art_assets", "source_data") for d, _, names in os.walk(os.path.join(root, top)) for n in names if n.lower().endswith(".gdt")]
    with ProcessPoolExecutor(8) as pool:
        for items in pool.map(parse, files, chunksize=4):
            for name, kind, parent, kv in items: raw[name] = (kind, parent, kv)
    def full(n, depth=0):  # an asset can be based on another one, and only lists what's different
        kind, parent, kv = raw[n]
        if parent in raw and depth < 8: k2, kv2 = full(parent, depth + 1); return k2, {**kv2, **kv}
        return kind, kv
    got = {k: {} for k in KEEP}
    for n in raw:
        kind, kv = full(n)
        if kind in got: got[kind][n] = {k: v for k, v in kv.items() if KEEP[kind].search(k)}
    I = dict(kept=str(KEEP), root=root, mats=got["material.gdf"], imgs=got["image.gdf"], models=got["xmodel.gdf"])
    part = CACHE / f"index.{os.getpid()}"; part.write_bytes(pickle.dumps(I, 5)); os.replace(part, CACHE / "index.pkl")
    print(f"Read {len(files)} lists: {len(I['mats'])} materials, {len(I['imgs'])} pictures and {len(I['models'])} models, {time.time() - t:.0f} s"); return I

def ours_from_theirs():
    """Treyarch's own models in our colours, from tools/models.py"""
    import models as made; return made.REPAINTED

def our_names():
    """The names of our own models. The ones we only gave a colour are read like Treyarch's"""
    import models as made; return {"dea_" + n for n in made.LOOKS}

_index = None
def stock():
    global _index
    if _index is None:
        with alone("index"):
            _index = pickle.loads((CACHE / "index.pkl").read_bytes()) if (CACHE / "index.pkl").exists() else {}
            if _index.get("kept") != str(KEEP): _index = index()
        import looks
        for a, (b, *rgb) in looks.TINTS.items(): _index["mats"][looks.own(a)] = {**_index["mats"].get(b, {}), "colorTint": " ".join(map(str, looks.shown(a))) + " 1"}
        for a, (b, paint, ours) in ours_from_theirs().items(): _index["models"]["dea_" + a] = {**_index["models"][b], "skinOverride": f"{paint} {ours}"}
    return _index

# ---- pictures

def safe(n): return re.sub(r"[^\w.-]", "_", n)

def picture_of(mat):
    """The name of the picture a material wears, if it has one"""
    I = stock(); kv = I["mats"].get(mat.lower(), {})
    for k in ("colorMap", "colorMap00", "colorMap01", "revealMap"):
        if kv.get(k) and not kv[k].startswith("$") and not kv[k].lower().endswith("_n"): return kv[k]  # their bumps are sometimes under a colour's name
    return next((v for k, v in kv.items() if "color" in k.lower() and v.lower() in I["imgs"] and not v.lower().endswith("_n")), None)  # some of them have bumps under a name with colour in it

def picture_file(name):
    I = stock(); f = I["imgs"].get(name.lower(), {}).get("baseImage", "").replace("\\\\", "\\").replace("/", "\\")
    return os.path.join(I["root"], f) if f and os.path.exists(os.path.join(I["root"], f)) else None

def textures(mats, size=512):
    """Makes small PNG copies of the pictures these materials wear"""
    rows = set()
    for m in mats:
        c = picture_of(m); f = c and picture_file(c)
        if f and not (CACHE / "tex" / (safe(c) + ".png")).exists(): rows.add(f"{safe(c)}|{f}|{size}")
    small(rows)

def small(rows):
    """Does the copying. Each row is the copy's name, the picture and how wide the copy may be"""
    if rows:
        lst = CACHE / f"tex.{os.getpid()}.lst"; lst.write_text("\n".join(sorted(rows)))
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(Path(__file__).with_name("textures.ps1")), "-List", str(lst), "-Out", str(CACHE / "tex")], capture_output=True); lst.unlink()

def picture_url(mat):
    c = picture_of(mat); return f"../tex/{safe(c)}.png" if c and picture_file(c) else ""

def tint(mat):
    """A material's colour. The game reads these numbers the way a paint program does, so 0.5 is halfway between black and white"""
    return [round(min(1, max(0, float(x))), 3) for x in stock()["mats"].get(mat.lower(), {}).get("colorTint", "1 1 1").split()[:3]]

def kind(mat):
    """0 solid, 1 with holes cut out of it, 2 see-through"""
    k = stock()["mats"].get(mat, {}); t = k.get("materialType", "")
    return 2 if re.search("decal|reveal|transparent|glass|(?<!micro_tile_)blend", t) else 1 if re.search("alphatest|foliage|vegetation|backlit|canopy|tree", t) or k.get("alphaTexture") == "1" else 0

# ---- models

def lz4(src, size):
    out = bytearray(); i = 0; n = len(src)
    while i < n:
        t = src[i]; i += 1; lit = t >> 4
        if lit == 15:
            while True:
                c = src[i]; i += 1; lit += c
                if c != 255: break
        if lit: out += src[i:i + lit]; i += lit
        if i >= n: break
        off = src[i] | src[i + 1] << 8; i += 2; m = t & 15
        if m == 15:
            while True:
                c = src[i]; i += 1; m += c
                if c != 255: break
        m += 4; s = len(out) - off
        if off >= m: out += out[s:s + m]
        else: out += (bytes(out[s:]) * (m // off + 1))[:m]
    if len(out) != size: raise ValueError("bad size")
    return bytes(out)
def text(d, i):
    e = d.index(0, i); return d[i:e].decode("latin-1"), i + (e - i + 4) // 4 * 4
def read(path):
    b = open(path, "rb").read(); d = lz4(b[9:], struct.unpack_from("<I", b, 5)[0]) if b[:5] == b"*LZ4*" else b
    i, n, pos, mats, tris, seen = 0, len(d), [], {}, None, False
    u16, vec = struct.Struct("<H").unpack_from, struct.Struct("<3f").unpack_from
    while i < n:
        t = u16(d, i)[0]
        if t == 0xC355: _, i = text(d, i + 4)
        elif t in (0x46C8,): i += 4
        elif t in (0x24D1, 0x76BA, 0xDD9A, 0x950D, 0x62AF, 0xA1B2, 0xEA46, 0x8F03): i += 4
        elif t == 0xF099: _, i = text(d, i + 12)
        elif t in (0x9383, 0x1C56):
            if pos is not None and tris is None and seen: pos.append(vec(d, i + 4))
            i += 16
        elif t in (0xDCFD, 0xCCDC, 0xFCBF, 0x89EC, 0x6DD8, 0xF1AB, 0x2AEC): i += 8
        elif t == 0xB097: i += 8
        elif t == 0xBE92:
            count = struct.unpack_from("<I", d, i + 4)[0]; i += 8; tris = {}
            wide = u16(d, i)[0] == 0x6711; head = 8 if wide else 4; j = i + head; vs = 8 if u16(d, j)[0] == 0xB097 else 4
            each = vs + 8 + 8 + 12
            if u16(d, j + vs)[0] != 0x89EC or u16(d, j + vs + 8)[0] != 0x6DD8 or u16(d, j + vs + 16)[0] != 0x1AD4 or u16(d, j + vs + 18)[0] != 1: raise ValueError("odd corner layout")
            corner = ("xxxxI" if vs == 8 else "xxH") + "xx3h" + "8x" + "4x2f"
            f = struct.Struct("<" + ("4xHH" if wide else "xxBB") + corner * 3); end = i + count * f.size
            for r in f.iter_unpack(d[i:end]): tris.setdefault(r[1], []).append(r[2:])
            i = end
        elif t == 0x87D4: _, i = text(d, i + 4)
        elif t == 0xA700:
            k = u16(d, i + 2)[0]; name, i = text(d, i + 4); _, i = text(d, i); _, i = text(d, i); mats[k] = name
        else: i += 4
        if t in (0x950D, 0x2AEC): seen = True
        elif t == 0xF099: seen = False
    return pos, mats, tris or {}

def convert(job):
    """One stock model: its size and materials, with its shape saved in mdl/"""
    name, path, scale, swap = job; out = CACHE / "mdl" / safe(name)
    if out.with_name(out.name + ".json").exists() and not name.startswith("dea_"): return json.loads(out.with_name(out.name + ".json").read_text())
    try: info = shape(name, *read(path), out, float(scale or 1) or 1, dict(p for p in (l.lower().split() for l in re.split(r"\\r\\n|\\n|\n", swap)) if len(p) == 2))
    except Exception as e: return dict(name=name, error=f"{type(e).__name__}: {e}")
    out.with_name(out.name + ".json").write_text(json.dumps(info)); return info

def shape(name, pos, mats, tris, out, k=1, swap={}):
    data, parts, lo, hi = array("f"), [], [1e9] * 3, [-1e9] * 3
    for m in sorted(tris):
        start = len(data) // 8
        for r in tris[m]:
            for c in (0, 2, 1):
                v, nx, ny, nz, u, w = r[c * 6:c * 6 + 6]; p = [q * k for q in pos[v]]; data.extend((*p, u, w, nx / 32767, ny / 32767, nz / 32767))
                for a in range(3): lo[a] = min(lo[a], p[a]); hi[a] = max(hi[a], p[a])
        mat = mats.get(m, "?").lower(); parts.append([swap.get(mat, mat), start, len(data) // 8 - start])
    with open(out.with_name(out.name + ".bin"), "wb") as f: data.tofile(f)
    return dict(name=name, lo=[round(v, 1) for v in lo], hi=[round(v, 1) for v in hi], tris=len(data) // 24, parts=parts)

def models(names):
    """Size, shape and materials of these stock models, by name"""
    I = stock(); jobs = []
    for n in names: kv = I["models"].get(n, {}); jobs.append((n, os.path.join(I["root"], "model_export", kv.get("filename", "").replace("/", "\\")), kv.get("scale"), kv.get("skinOverride", "")))
    if len(jobs) < 12: return {i["name"]: i for i in map(convert, jobs)}
    with ProcessPoolExecutor(8) as pool: return {i["name"]: i for i in pool.map(convert, jobs, chunksize=4)}

def our_art():
    """Our own models and signs as they are now, so they can be looked at before they go to the Mod Tools"""
    root = stock()["root"]
    with alone("art"): r = subprocess.run([sys.executable, str(REPO / "tools" / "art.py"), root, str(OWN)], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)

def our_model(name):
    p, m, t = read(OWN / "model_export" / "zm_dead_end_acres" / f"dea_{name}.xmodel_bin"); return shape("dea_" + name, p, m, t, CACHE / "mdl" / f"dea_{name}")

def our_picture(name):
    """The picture we painted under this name, or nothing. Most of our colours are a tint on one of the Mod Tools' own materials"""
    f = OWN / "texture_assets" / "zm_dead_end_acres" / f"{name}_c.png"; return f.as_uri() if f.exists() else None

# ---- the browser takes the picture

def take(name, page, w, h):
    """Opens this page in a hidden browser and keeps what it shows. Prints where the picture is"""
    here = CACHE / "view" / f"{name}.html"; here.write_text(page, encoding="utf-8"); png = here.with_suffix(".png"); png.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:  # one each, so several can run at once
        subprocess.run([EDGE, "--headless=new", "--use-angle=d3d11", "--ignore-gpu-blocklist", "--hide-scrollbars", "--no-first-run", "--allow-file-access-from-files", f"--user-data-dir={profile}",
                        f"--window-size={w},{h}", "--virtual-time-budget=30000", f"--screenshot={png}", here.as_uri()], capture_output=True, timeout=110)
    if not png.exists(): sys.exit(f"No picture came out of {here}")
    print(png)

if __name__ == "__main__":
    what, words = (sys.argv[1:2] or [""])[0], [w.lower() for w in sys.argv[2:]]
    if what == "index": index()
    elif what in ("find", "materials") and words:
        hits = sorted(n for n in stock()["models" if what == "find" else "mats"] if all(w in n for w in words)); print(len(hits), "found")
        if what == "find":
            for n, i in models(hits[:80]).items(): print(f"  {n:60} {'can not be read' if 'error' in i else ' x '.join(str(round(b - a)) for a, b in zip(i['lo'], i['hi']))}")
        else:
            for n in hits[:80]: print(f"  {n:60} {picture_of(n) or 'no picture'}")
    else: print(__doc__)

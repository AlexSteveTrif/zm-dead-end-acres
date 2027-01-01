"""Make our own art: paint the pictures, shape the 3D models, and describe both to the Mod Tools.

  py tools/art.py <Mod Tools folder>            puts everything in the Mod Tools. sync.ps1 to-game runs this
  py tools/art.py <Mod Tools folder> <folder>   puts it in another folder, to look at first

The pictures come from tools/paint.html, the shapes from tools/models.py, the colours from tools/looks.py and the lander's
flames from tools/effects.py. A few models are free ones from the internet, which tools/free_models.py gets ready first.
Only what changed since last time is made again. None of the results are stored in the project, because every
entry also needs a stock entry's settings, and those are read from the Mod Tools on this PC.
"""
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.parse
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import effects
import light
import looks
import models
import sound
import video

NAME, HERE = "zm_dead_end_acres", Path(__file__).resolve().parent
PAGE, SIZE = HERE / "paint.html", 2048
EDGES = [Path(p, "Microsoft/Edge/Application/msedge.exe") for p in (r"C:\Program Files (x86)", r"C:\Program Files")]
# Stock entries that ours copy their settings from, and the file each one is in
LIKE = {
    "material": ("texture_assets/t7_metal.gdt", "t7_metal_corrugated_01"), "c": ("texture_assets/t7_metal.gdt", "i_t7_metal_corrugated_01_c"),
    "n": ("texture_assets/t7_metal.gdt", "i_t7_metal_corrugated_01_n"), "g": ("texture_assets/t7_metal.gdt", "i_t7_metal_aged_ceiling_01_g"),
    "o": ("texture_assets/t7_metal.gdt", "i_mtl_p7_metal_twisted_01_o"), "s": ("texture_assets/t7_metal.gdt", "i_t7_metal_bronze_ceiling_tile_01_s"),
    "bare": ("model_export/t7_props_adia.gdt", "mtl_p7_barrel_keg_beer_metal_rusty"),  # bare metal in places, with a mask that says where
    "model": ("model_export/t6_mp_nuketown_2020_props.gdt", "nt_2020_cardboardbox"),
}
THEIRS = "model_export/t7_props_amc.gdt"  # the garbage bags in models.REPAINTED, and what they wear
SKIES = "model_export/t7_techart_props.gdt"  # Treyarch's default sky
# Lighter copies for further away. The Mod Tools make them, and pick the distances, the way they do for most of Treyarch's own props
FAR = dict(highLodDist=0, **{f"autogen{k}": 1 for k in ("MediumLod", "LowLod", "LowestLod", "Lod4", "Lod5", "Lod6", "Lod7")},
           **{f"autogen{k}Percent": v for k, v in (("MediumLod", 50), ("LowLod", 30), ("LowestLod", 15), ("Lod4", 8), ("Lod5", 4), ("Lod6", 2), ("Lod7", 1))})
SOFT = {"mattress"}  # painted things that aren't metal


# --- Pictures -----------------------------------------------------------------------------

def pictures():
    """Every picture to paint, as {file name: settings for tools/paint.html}."""
    out = {}
    for name, look in models.LOOKS.items():
        for mode, end in enumerate("cng" if look.paint else ""):
            out[f"{name}_{end}"] = paint_job(name, look, mode)
    for name, (wide, tall, shape) in looks.PAINTED.items():
        out[f"{name}_c"] = dict(w=wide, h=tall, what="sign", set=dict(name=name, tall=shape, **({"covers": covers(name)} if name in models.COVERS else {})))
    return out


def covers(sheet):
    """The finished covers on a sheet, in order, each with a mark that changes when the picture does."""
    return [f"{p.as_uri()}?{hashlib.sha1(p.read_bytes()).hexdigest()[:8]}" for p in sorted(models.COVERS[sheet].glob("*.png"))]


def free_pictures():
    """The pictures that come with the free models, as {file name: where it is now}. One in a second colour shares all but the first."""
    out = {}
    for name, look in models.LOOKS.items():
        if look.source:
            out[f"{name}_c"] = models.READY / f"{name}_c.png"
            out.update({p.stem: p for end in "ngos" if (p := models.READY / f"{look.source}_{end}.png").exists()})
    return out


def paint_job(name, look, mode):
    if look.shape is models.mattress:
        return dict(w=SIZE // 2, h=SIZE // 2, what="mattress", set=dict(look.paint, mode=mode))
    m = look.shape(look)
    p, k = m.picture, m.marks
    lines = [*k["side"], *[(0, 0, 0, 0)] * 16][:16] + [*k["top"], *[(0, 0, 0, 0)] * 8][:8]
    dents = [(p.half * .5, k["belt"] * .62, 9, 1), (-p.half * .8, k["belt"] * .7, 11, 1), (p.half * .7, 9, 14, 2), (-p.half * .1, -12, 10, 2), (0, 0, 1, 0), (0, 0, 1, 0)]
    usual = dict(second="#000000", third="#000000", odd="#000000", line=0, age=1, wood=0, fade=.5, seed=1, ribs=0, band=(0, 0, 0, 0), oddbox=(0, 0, 0, 0), clean=0)
    small = 2 if mode == 2 else 1  # shine needs less detail
    return dict(w=SIZE // small, h=SIZE // small, what="car", set={**usual, **look.paint, "size": p.size, "across": p.half, "tall": p.tall, "wide": p.wide,
                                                                 "sill": k["sill"], "belt": k["belt"], "arches": k["arches"], "seams": lines, "dents": dents, "mode": mode})


def paint(job, out):
    """Have Edge draw one picture, out of sight, and save it."""
    edge = next((e for e in EDGES if e.exists()), None)
    if not edge:
        sys.exit("Microsoft Edge was not found. It draws the pictures for our models.")
    url = PAGE.as_uri() + "#" + urllib.parse.quote(json.dumps(job))
    for _ in range(2):  # Edge now and then starts badly, so a failed picture gets one more go
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
            out.unlink(missing_ok=True)
            subprocess.run([str(edge), "--headless=new", "--use-angle=d3d11", "--ignore-gpu-blocklist", "--hide-scrollbars", "--no-first-run", "--force-device-scale-factor=1",
                            f"--user-data-dir={home}", f"--window-size={job['w']},{job['h']}", "--virtual-time-budget=9000", f"--screenshot={out}", url], capture_output=True, timeout=90)
        if out.exists() and corner(out) == (job["w"], job["h"], True):
            return
    sys.exit(f"{out.name} could not be painted")


def recipe(job):
    """The part of tools/paint.html that draws this picture, so a new sign doesn't mean painting everything again."""
    cars, signs = PAGE.read_text(encoding="utf-8").split("// --- Signs", 1)
    if job["what"] != "sign":
        return cars
    own_line = re.compile(r"    (\w+)\(\) \{")  # each sign is drawn by one line
    return "\n".join(line for line in signs.splitlines() if not (m := own_line.match(line)) or m[1] == job["set"]["name"])


def corner(path):
    """A picture's size, and whether its first dot is anything but the magenta that means it failed."""
    data = path.read_bytes()
    wide, tall, bits, kind = struct.unpack(">IIBB", data[16:26])
    at, body = 8, b""
    while at < len(data):
        size, what = struct.unpack(">I4s", data[at:at + 8])
        body += data[at + 8:at + 8 + size] if what == b"IDAT" else b""
        at += size + 12
    return wide, tall, zlib.decompressobj().decompress(body, 8)[1:4] != b"\xff\x00\xff"


# --- Models -------------------------------------------------------------------------------

def export(name, hit=False):
    """A model as the text file the converter reads. hit gives the rough copy that bullets hit, if it has one."""
    m = models.build_hit(name) if hit else models.build(name)[0]
    if not m:
        return None
    points, paints, faces = {}, {}, []
    for paint_, tri in m.finish(1 if hit else 44):
        p = paints.setdefault(own(name) if paint_ == models.BODY else paint_, len(paints))
        corners = [(points.setdefault(tuple(round(v, 3) for v in at), len(points)), n, uv) for at, n, uv in tri]
        a, b, c = ([round(v, 3) for v in at] for at, *_ in tri)
        across = models.cross(models.add(b, a, -1), models.add(c, a, -1))
        if len({c[0] for c in corners}) == 3 and models.dot(across, across) > 1e-6:  # slivers only upset the converter
            faces.append((p, corners[0], corners[2], corners[1]))  # the game wants its corners clockwise
    out = ["MODEL", "VERSION 7", "", "NUMBONES 1", 'BONE 0 -1 "tag_origin"', "", "BONE 0", "OFFSET 0.000000 0.000000 0.000000",
           "X 1.000000 0.000000 0.000000", "Y 0.000000 1.000000 0.000000", "Z 0.000000 0.000000 1.000000", "", f"NUMVERTS {len(points)}"]
    for (x, y, z), n in points.items():
        out += [f"VERT {n}", f"OFFSET {x:.6f} {y:.6f} {z:.6f}", "BONES 1", "BONE 0 1.000000", ""]
    out.append(f"NUMFACES {len(faces)}")
    for p, *corners in faces:
        out.append(f"TRI 0 {p} 0 0")
        for v, n, uv in corners:
            out += [f"VERT {v}", "NORMAL {:.6f} {:.6f} {:.6f}".format(*n), "COLOR 1.000000 1.000000 1.000000 1.000000", "UV 1 {:.6f} {:.6f}".format(*uv)]
        out.append("")
    out += ["NUMOBJECTS 1", f'OBJECT 0 "{name}"', "", f"NUMMATERIALS {len(paints)}"]
    for paint_, n in paints.items():
        out += [f'MATERIAL {n} "{paint_}" "Phong" ""', "COLOR 0.000000 0.000000 0.000000 1.000000", "TRANSPARENCY 0.000000 0.000000 0.000000 1.000000", "AMBIENTCOLOR 0.000000 0.000000 0.000000 1.000000",
                "INCANDESCENCE 0.000000 0.000000 0.000000 1.000000", "COEFFS 0.800000 0.000000", "GLOW 0.000000 0", "REFRACTIVE 6 1.000000", "SPECULARCOLOR -1.000000 -1.000000 -1.000000 1.000000",
                "REFLECTIVECOLOR -1.000000 -1.000000 -1.000000 1.000000", "REFLECTIVE -1 -1.000000", "BLINN -1.000000 -1.000000", "PHONG -1.000000"]
    return "\n".join(out) + "\n"


def convert(tools, texts, out):
    """Turn those text files into the game's own kind, with the Mod Tools' converter."""
    with tempfile.TemporaryDirectory() as home:
        for name, text in texts.items():
            Path(home, f"{name}.xmodel_export").write_text(text, newline="\n")
        subprocess.run([str(Path(tools, "bin/export2bin.exe")), "*"], cwd=home, capture_output=True, timeout=120)
        for name in texts:
            made = Path(home, f"{name}.xmodel_bin")
            if not made.exists() or made.stat().st_size < 400:
                sys.exit(f"The Mod Tools could not convert the model {name}")
            shutil.copyfile(made, out / made.name)


# --- The list the Mod Tools read ----------------------------------------------------------

HEAD, SETTING = re.compile(r'\s*"([^"]+)"\s*([(\[])\s*"([^"]+)"'), re.compile(r'\s*"([^"]+)"\s+"([^"]*)"')


def stock(tools, files):
    """Read some of the Mod Tools' own lists. Returns a function that gives an entry with all its settings filled in."""
    found = {}
    for path in files:
        here = None
        for line in Path(tools, path).read_text(encoding="latin-1").splitlines():
            m = HEAD.match(line)
            if m:
                here = found.setdefault(m[1], (m[2] == "[" and m[3], {}))[1]
            elif here is not None and (m := SETTING.match(line)):
                here[m[1]] = m[2]

    def every(name):
        parent, settings = found[name]
        return {**every(parent), **settings} if parent else settings
    return every


def own(name):
    return "dea_" + name


def listing(tools, wears):
    """The text of our .gdt file: our colours, sun, pictures, painted materials and models. wears says which materials each model uses."""
    entry = stock(tools, sorted({*(p.relative_to(tools).as_posix() for p in Path(tools, "texture_assets").glob("*.gdt")), LIKE["model"][0], LIKE["bare"][0], THEIRS, SKIES, "source_data/ssi.gdt"}))
    like = {k: entry(name) for k, (_, name) in LIKE.items()}
    out = []

    def add(name, kind, base, **changes):
        rows = {**base, **changes}
        out.append(f'\t"{name}" ( "{kind}.gdf" )\n\t{{\n' + "".join(f'\t\t"{k}" "{v}"\n' for k, v in rows.items()) + "\t}\n")
    for name, (base, *_) in looks.TINTS.items():
        add(own(name), "material", entry(base), colorTint=" ".join(f"{v:.4g}" for v in looks.shown(name)) + " 1", **looks.CHANGES.get(name, {}))
    for kind, group in (("ssi", light.SUN), ("material", light.SKY), ("xmodel", light.SKYBOX)):
        for name, (base, changes) in group.items():
            add(own(name), kind, entry(base), **changes)
    free = free_pictures()
    for name in [*pictures(), *free]:
        add("i_" + own(name), "image", like[name[-1]], baseImage=rf"texture_assets\\{NAME}\\{name}.png")
    plain = dict(colorTint="1 1 1 1", occMap="$white_ao", specColorMap="$spec_simple", tilingWidth=1024, tilingHeight=1024)
    for name, look in models.LOOKS.items():
        soft = look.shape.__name__ in SOFT
        hit = dict(BulletCollisionLOD="Custom", BulletCollisionFile=rf"{NAME}\\{own(name)}_hit.xmodel_bin") if look.shape in models.HITS else {}
        add(own(name), "xmodel", like["model"], filename=rf"{NAME}\\{own(name)}.xmodel_bin", materials="".join(rf"{m}\r\n" for m in wears[name]), physicsPreset="", **hit, **(FAR if look.source else {}))  # the stock entry points at a physics setting that doesn't exist
        if look.source:
            made, own_or = models.Ready(look.source), lambda end, other: f"i_{own(look.source)}_{end}" if f"{look.source}_{end}" in free else other
            bare = dict(specColorMap=own_or("s", "$spec_simple"), specColorTint=" ".join(f"{v:g}" for v in made.metal) + " 1") if made.metal else {}
            add(own(name), "material", like["bare" if made.metal else "material"], **{**plain, "occMap": own_or("o", "$white_ao"), **bare}, colorMap=f"i_{own(name)}_c", normalMap=own_or("n", "$normal"),
                cosinePowerMap=own_or("g", "$gloss"), glossSurfaceType="<custom>", glossRangeMin=made.shine[0], glossRangeMax=made.shine[1], surfaceType=look.feel, usage="<not in editor>")
        if not look.paint:
            continue
        add(own(name), "material", like["material"], **plain, colorMap=f"i_{own(name)}_c", normalMap=f"i_{own(name)}_n", cosinePowerMap=f"i_{own(name)}_g",
            glossRangeMin=0, glossRangeMax=6 if soft else 12, surfaceType="cloth" if soft else "metal", usage="<not in editor>")
    for name, (theirs, paint_, instead) in models.REPAINTED.items():
        add(own(name), "xmodel", entry(theirs), skinOverride=rf"{paint_} {instead}\r\n")
    for name in looks.PAINTED:
        add(own(name), "material", like["material"], **plain, colorMap=f"i_{own(name)}_c", normalMap="$normal", cosinePowerMap="$gloss", glossRangeMin=0, glossRangeMax=5, surfaceType="plastic" if name.startswith("pool") else "wood")
    return "{\n" + "".join(out) + "}\n"


# --- Run ----------------------------------------------------------------------------------

def main():
    tools = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else tools
    paints, shapes, lists, flames = out / "texture_assets" / NAME, out / "model_export" / NAME, out / "source_data", out / "share" / "raw" / "fx" / NAME
    for folder in (paints, shapes, lists, flames):
        folder.mkdir(parents=True, exist_ok=True)
    notes = paints / "made.json"  # what each file was made from, to tell what has changed
    made = json.loads(notes.read_text()) if notes.exists() else {}
    mark = lambda *parts: hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()
    jobs = {n: (j, mark(recipe(j), json.dumps(j))) for n, j in pictures().items()}
    todo = {n: j for n, (j, m) in jobs.items() if made.get(n) != m or not (paints / f"{n}.png").exists()}
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda n: paint(todo[n], paints / f"{n}.png"), todo))
    code = (HERE / "models.py").read_text(encoding="utf-8")
    marks = {n: mark(code, n, (models.READY / f"{look.source}.json").read_text() if look.source else "") for n, look in models.LOOKS.items()}
    for name, at in free_pictures().items():
        if not (paints / f"{name}.png").exists() or (paints / f"{name}.png").read_bytes() != at.read_bytes():
            shutil.copyfile(at, paints / f"{name}.png")
    wears = {n: v for n, v in made.get("wears", {}).items() if n in marks}
    late = [n for n in marks if made.get("model " + n) != marks[n] or n not in wears or not (shapes / f"{own(n)}.xmodel_bin").exists()]
    if late:
        with ProcessPoolExecutor(6) as pool:
            texts = dict(zip(map(own, late), pool.map(export, late)))
            texts.update((own(n) + "_hit", t) for n, t in zip(late, pool.map(export, late, [True] * len(late))) if t)
        convert(tools, texts, shapes)
        wears.update({n: re.findall(r'(?m)^MATERIAL \d+ "([^"]+)"', texts[own(n)]) for n in late})
    notes.write_text(json.dumps({**{n: m for n, (_, m) in jobs.items()}, **{"model " + n: m for n, m in marks.items()}, "wears": wears}))
    (lists / f"{NAME}.gdt").write_text(listing(tools, wears), encoding="latin-1", newline="\r\n")
    for name in effects.EFFECTS:
        (flames / f"{name}.efx").write_text(effects.written(name), encoding="latin-1", newline="\r\n")
    video.put(tools)
    sound.put(tools)
    print(f"Our own art: {len(looks.TINTS)} colours, {len(jobs)} pictures ({len(todo)} new), {len(marks)} models ({len(late)} new) and {len(effects.EFFECTS)} effects")


if __name__ == "__main__":
    main()

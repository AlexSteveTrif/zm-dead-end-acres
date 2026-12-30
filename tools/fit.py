"""Check that nothing solid-looking stands where zombies and players can walk, and that everything the map uses exists.

  py tools/fit.py <Mod Tools folder>

Run it after tools/greybox.py. sync.ps1 to-game does that for you. The layout only knows the invisible block round a
prop. This reads the real shape of every model in map/prefabs/looks.map and lists the ones that reach too far past their
block, because zombies would walk straight through that part. Only what is between knee and head height counts.
It looks at our own models from every side too, for walls you could see through, because the game only draws the front of
each face. It also looks up every model and texture by name, because the build puts an error marker where one is missing, and the
physics setting and the pictures each prop points at, because some of Treyarch's own props point at one that was never shipped.
"""
import hashlib
import json
import re
import struct
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from math import cos, hypot, pi, sin
from pathlib import Path

import layout as L
import looks as K
import mapfile as M
import models

BLOCKS, LOOKS = (L.ROOT / "map" / "prefabs" / f"{n}.map" for n in ("blocks", "looks"))
KNEE, HEAD, SLACK = 20, 72, 12  # how far past its block something may reach. A zombie's middle never gets closer than 15
# Leaves and cloth are fine to brush against, and these hang on walls or overhead
SOFT = ("foliage", "grass", "leaves", "light_string", "clothes_hanging", "lamp_old", "blinds", "sat_dish", "antenna", "hanging_lamp")
HEAD_LINE = re.compile(r'^\s*"([^"]+)"\s*([(\[])\s*"([^"]+)"')
KEEP = re.compile(r'\s*"(filename|scale|physicsPreset)"\s+"([^"]*)"')
CORNER = re.compile(rb"(?s)(?:\x03\x8f..|\x97\xb0\x00\x00....)\x83\x93\x00\x00(.{12})")  # a numbered corner, then where it is


def unpack(src):
    """Undo LZ4, the way these files are packed."""
    out, i, n = bytearray(), 0, len(src)
    while i < n:
        token = src[i]
        i += 1
        plain = token >> 4
        if plain == 15:
            while True:
                b = src[i]
                i, plain = i + 1, plain + b
                if b != 255:
                    break
        out += src[i:i + plain]
        i += plain
        if i >= n:
            break
        back, long = src[i] | src[i + 1] << 8, (token & 15) + 4
        i += 2
        if token & 15 == 15:
            while True:
                b = src[i]
                i, long = i + 1, long + b
                if b != 255:
                    break
        piece = bytes(out[len(out) - back:][:long])
        out += (piece * (long // len(piece) + 1))[:long]
    return bytes(out)


def corners(job):
    name, path, size = job
    data = Path(path).read_bytes()
    raw = unpack(data[9:]) if data[:5] == b"*LZ4*" else data
    return name, sorted({tuple(round(v * size) for v in struct.unpack("<3f", m[1])) for m in CORNER.finditer(raw)})


def files(tools):
    """Where every model's file is, from the Mod Tools' own lists, and the names of all their physics settings."""
    found, physics = {}, set()
    for path in [*(tools / "model_export").rglob("*.gdt"), *(tools / "source_data").glob("*.gdt")]:
        here = None
        for line in path.read_text(encoding="latin-1").splitlines():
            m = HEAD_LINE.match(line)
            if m:
                here = found.setdefault(m[1], {"like": m[3] if m[2] == "[" else None})
                if m[3] == "physpreset.gdf":
                    physics.add(m[1])
            elif here is not None and (m := KEEP.match(line)):
                here[m[1]] = m[2]
    return found, physics


def measure(tools, names):
    """The corners of each model. Stock ones are remembered between runs, because they never change."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_shapes.json"
    known = {n: v for n, v in (json.loads(keep.read_text()) if keep.exists() else {}).items() if not n.startswith("dea_")}
    theirs = {"dea_" + n: stock for n, (stock, *_) in models.REPAINTED.items()}
    todo = [n for n in {theirs.get(n, n) for n in names} if n not in known and not n.startswith("dea_")]
    if todo:
        (listed, _), jobs = files(tools), []
        for name in todo:
            entry = listed.get(name)
            while entry and not entry.get("filename") and entry.get("like"):
                entry = listed.get(entry["like"])
            path = entry and entry.get("filename") and tools / "model_export" / re.sub(r"\\+", "/", entry["filename"])
            if path and path.exists():
                jobs.append((name, str(path), float(entry.get("scale") or 1) or 1))
        with ProcessPoolExecutor(8) as pool:
            known.update(pool.map(corners, jobs, chunksize=2))
        keep.write_text(json.dumps(known))
    for name in names:
        if name in theirs:
            known[name] = known[theirs[name]]
        elif name.startswith("dea_"):  # our own come straight from where they are designed
            known[name] = sorted({tuple(map(round, at)) for _, _, corners, _, _ in models.build(name[4:])[0].tris for at in corners})
    return known


HOLLOW, ACROSS = .12, 90  # how much of a model may be the backs of faces, and how many dots across it is measured in
AROUND = [(k * pi / 4 + .13, e) for e in (.05, .5, .95) for k in range(8)] + [(.2, 1.45)]  # which way round, and how high up


def hollow(name):
    """The most of this model that is a hole where a wall should be, from any side, and where that hole is."""
    tris = [c for _, _, c, _, _ in models.build(name)[0].tris]
    size = max(max(p[k] for c in tris for p in c) - min(p[k] for c in tris for p in c) for k in range(3)) / ACROSS
    worst = 0, None
    for yaw, up in AROUND:
        axes = (-sin(yaw), cos(yaw), 0), (-cos(yaw) * sin(up), -sin(yaw) * sin(up), cos(up)), (cos(yaw) * cos(up), sin(yaw) * cos(up), sin(up))
        backs, fronts = {}, {}
        for c in tris:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = ([sum(a * b for a, b in zip(p, axis)) / size for axis in axes] for p in c)
            area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(area) < 1e-6:
                continue
            layer = fronts if area > 0 else backs
            for x in range(int(min(ax, bx, cx)) - 1, int(max(ax, bx, cx)) + 2):
                for y in range(int(min(ay, by, cy)) - 1, int(max(ay, by, cy)) + 2):
                    p, q = ((bx - x) * (cy - y) - (by - y) * (cx - x)) / area, ((cx - x) * (ay - y) - (cy - y) * (ax - x)) / area
                    if p >= 0 and q >= 0 and p + q <= 1:
                        layer[x, y] = max(layer.get((x, y), -1e9), p * az + q * bz + (1 - p - q) * cz)
        holes = [(k, z) for k, z in backs.items() if z > fronts.get(k, -1e9) + min(2.5 / size, ACROSS / 24)]  # with nothing right behind it
        share = len(holes) / max(1, len(backs.keys() | fronts.keys()))
        if share > worst[0]:
            worst = share, [round(sum((k[0] * axes[0][i] + k[1] * axes[1][i] + z * axes[2][i]) * size for k, z in holes) / len(holes)) for i in range(3)]
    return name, *worst


def see_through():
    """Our own models that have a wall you can see through. Only looks again after tools/models.py has changed."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_solid.txt"
    now = hashlib.sha1(b"".join(p.read_bytes() for p in (Path(models.__file__), *sorted(models.READY.glob("*.json")))) + str(HOLLOW).encode()).hexdigest()
    if keep.exists() and keep.read_text() == now:
        return []
    with ProcessPoolExecutor(8) as pool:
        bad = [f"{n}: {share:.0%} of it, around {spot}" for n, share, spot in pool.map(hollow, models.LOOKS) if share > HOLLOW]
    if not bad:
        keep.write_text(now)
    return bad


NAMED = re.compile(r'(?m)^\s*"([^"]+)"\s*[(\[]\s*"')
PAINTS = re.compile(r"(?m)^\s*\([^)]*\) \([^)]*\) \([^)]*\) (\S+) |toolFlags;\n\s+(\S+)\n")


def loose(tools, names):
    """Which props point at a physics setting that doesn't exist. The good ones are remembered."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_physics.json"
    good = set(json.loads(keep.read_text())) if keep.exists() else set()
    todo = {n for n in names if n not in good and not n.startswith("dea_")}
    bad = set()
    if todo:
        listed, physics = files(tools)
        for name in todo:
            entry = listed.get(name)
            while entry and "physicsPreset" not in entry and entry.get("like"):
                entry = listed.get(entry["like"])
            if entry and entry.get("physicsPreset") and entry["physicsPreset"] not in physics:
                bad.add(name)
        keep.write_text(json.dumps(sorted(good | todo - bad)))
    return sorted(bad)


def unpainted(names):
    """Which of Treyarch's props wear a picture that was never shipped, so the game can't draw them properly. The good ones are remembered."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_pictures.json"
    good = set(json.loads(keep.read_text())) if keep.exists() else set()
    todo = sorted(n for n in names if n not in good and not n.startswith("dea_"))
    if not todo:
        return []
    sys.path.append(str(Path(__file__).resolve().parent / "preview"))
    import stock
    lists, bad = stock.stock(), set()
    for name, made in stock.models(todo).items():
        worn = {lists["mats"].get(paint, {}).get(k, "").lower() for paint, *_ in made.get("parts", ()) for k in ("colorMap", "normalMap", "cosinePowerMap")}
        # Only the ones that are in Treyarch's lists without their file. Plenty of shine isn't listed at all, and the game doesn't mind
        if any(lists["imgs"].get(p, {}).get("baseImage") and not stock.picture_file(p) for p in worn):
            bad.add(name)
    keep.write_text(json.dumps(sorted(good | set(todo) - bad)))
    return sorted(bad)


def absent(tools, names):
    """Which of these the Mod Tools don't have. What has been found once is remembered."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_names.json"
    there = set(json.loads(keep.read_text())) if keep.exists() else set()
    ours = {"dea_" + n for group in (K.TINTS, K.PAINTED, models.LOOKS, models.REPAINTED) for n in group}
    if todo := names - there - ours:
        for path in [*(tools / "texture_assets").glob("*.gdt"), *(tools / "source_data").glob("*.gdt"), *(tools / "model_export").rglob("*.gdt"), *(tools / "art_assets").rglob("*.gdt")]:
            if not todo:
                break
            found = todo & set(NAMED.findall(path.read_text(encoding="latin-1")))
            there |= found
            todo -= found
        keep.write_text(json.dumps(sorted(n for n in there if not n.startswith("dea_"))))
    return sorted(names - there - ours)


def past(grid, x, y, most=40):
    """How far a spot is from the nearest square that nobody can walk on."""
    i, j = L.cell(x, y)
    best = most
    for r in range(most // 8 + 1):
        for a in range(i - r, i + r + 1):
            for b in range(j - r, j + r + 1):
                if max(abs(a - i), abs(b - j)) == r and not (0 <= a < L.GW and 0 <= b < L.GH and grid[b][a]):
                    left, low = L.GX + 8 * a, L.GY + 8 * b
                    best = min(best, hypot(max(left - x, x - left - 8, 0), max(low - y, y - low - 8, 0)))
        if best <= 8 * r:
            break
    return best


def main():
    tools = Path(sys.argv[1])
    props = [k for k in map(M.keys_of, M.split(LOOKS.read_text(encoding="utf-8"))[1]) if k.get("classname") == "misc_model" and not any(w in k["model"] for w in SOFT)]
    shapes = measure(tools, sorted({k["model"] for k in props}))
    grid, bad = L.walk_grid([d.n for d in L.DOORS]), []
    for k in props:
        at, turn, size = [float(v) for v in k["origin"].split()], tuple(float(v) for v in k["angles"].split()), float(k["modelscale"])
        out = 0
        for p in shapes.get(k["model"], ()):
            x, y, z = (a + b for a, b in zip(at, K.turned(turn, [v * size for v in p])))
            i, j = L.cell(x, y)
            if 0 <= i < L.GW and 0 <= j < L.GH and grid[j][i] and L.floor_at(x, y) + KNEE < z < L.floor_at(x, y) + HEAD:
                out = max(out, past(grid, x, y))
        if out > SLACK:
            bad.append((round(out), k["model"], round(at[0]), round(at[1])))
    texts = [path.read_text(encoding="utf-8") for path in (BLOCKS, LOOKS)]
    names = {a or b for text in texts for a, b in PAINTS.findall(text)} | {m for text in texts for m in re.findall(r'"model" "((?!_prefabs)[^"]+)"', text)}
    gone = absent(tools, names)
    if gone:
        print("  The Mod Tools don't have:", ", ".join(gone))
    unknown = sorted({k["model"] for k in props} - set(shapes) - set(gone))
    if unknown:
        print("  No shape found for:", ", ".join(unknown))
    used = {m for text in texts for m in re.findall(r'"model" "((?!_prefabs)[^"]+)"', text)} - set(gone)
    wrong, blank = loose(tools, used), unpainted(used)
    if wrong:
        print("  These props point at a physics setting that doesn't exist. Use something else, and add them to BROKEN in looks.py:", ", ".join(wrong))
    if blank:
        print("  These props wear a picture that was never shipped. Use something else, and add them to BROKEN in looks.py:", ", ".join(blank))
    holes = see_through()
    if holes:
        sys.exit("  You could see through these models, because part of them faces the wrong way:\n    " + "\n    ".join(holes))
    if (gone or wrong or blank) and not bad:
        sys.exit("The build would complain about the ones listed above.")
    if bad:
        print("\n".join(f"  {name} at ({x}, {y}) reaches {out} units onto open ground" for out, name, x, y in sorted(bad, reverse=True)[:40]))
        sys.exit(f"{len(bad)} props stand where zombies can walk.")
    print(f"Checked {len(props)} props and {len(names)} names. Nothing is missing, and nothing stands where zombies can walk.")


if __name__ == "__main__":
    main()

"""Check that nothing solid-looking stands where zombies and players can walk, and that everything the map uses exists.

  py tools/fit.py <Mod Tools folder>

Run it after tools/greybox.py. sync.ps1 to-game does that for you. The layout only knows the invisible block round a
prop. This reads the real shape of every model in map/prefabs/looks.map and lists the ones that reach too far past their
block, because zombies would walk straight through that part. Only what is between knee and head height counts.
It also looks up every model and texture by name, because the build puts an error marker where one is missing, and the
physics setting each prop points at, because some of Treyarch's own props point at one that was never shipped.
"""
import json
import re
import struct
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from math import hypot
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
    todo = [n for n in names if n not in known and not n.startswith("dea_")]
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
        if name.startswith("dea_"):  # our own come straight from where they are designed
            known[name] = sorted({tuple(map(round, at)) for _, _, corners, _, _ in models.build(name[4:])[0].tris for at in corners})
    return known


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


def absent(tools, names):
    """Which of these the Mod Tools don't have. What has been found once is remembered."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_names.json"
    there = set(json.loads(keep.read_text())) if keep.exists() else set()
    ours = {"dea_" + n for group in (K.TINTS, K.PAINTED, K.SUN, models.LOOKS) for n in group}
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
    wrong = loose(tools, {m for text in texts for m in re.findall(r'"model" "((?!_prefabs)[^"]+)"', text)} - set(gone))
    if wrong:
        print("  These props point at a physics setting that doesn't exist. Use something else, and add them to BROKEN in looks.py:", ", ".join(wrong))
    if (gone or wrong) and not bad:
        sys.exit("The build would complain about the ones listed above.")
    if bad:
        print("\n".join(f"  {name} at ({x}, {y}) reaches {out} units onto open ground" for out, name, x, y in sorted(bad, reverse=True)[:40]))
        sys.exit(f"{len(bad)} props stand where zombies can walk.")
    print(f"Checked {len(props)} props and {len(names)} names. Nothing is missing, and nothing stands where zombies can walk.")


if __name__ == "__main__":
    main()

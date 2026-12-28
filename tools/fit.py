"""Check that nothing solid-looking stands where zombies and players can walk.

  py tools/fit.py <Mod Tools folder>

Run it after tools/greybox.py. sync.ps1 to-game does that for you. The layout only knows the invisible block round a
prop. This reads the real shape of every model in map/prefabs/looks.map and lists the ones that reach past their block,
because zombies would walk straight through that part. Only what is between knee and head height counts.
"""
import json
import re
import struct
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import layout as L
import looks as K
import mapfile as M

LOOKS = L.ROOT / "map" / "prefabs" / "looks.map"
KNEE, HEAD, SLACK = 20, 72, 12  # how far past its block something may reach before it counts
# Leaves and cloth are fine to brush against, and these hang on walls or overhead
SOFT = ("foliage", "grass", "leaves", "light_string", "clothes_hanging", "lamp_old", "blinds", "sat_dish", "antenna", "hanging_lamp")
HEAD_LINE = re.compile(r'^\s*"([^"]+)"\s*([(\[])\s*"([^"]+)"')
KEEP = re.compile(r'\s*"(filename|scale)"\s+"([^"]*)"')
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
    """Where every model's file is, from the Mod Tools' own lists."""
    found = {}
    for path in [*(tools / "model_export").rglob("*.gdt"), *(tools / "source_data").glob("*.gdt")]:
        here = None
        for line in path.read_text(encoding="latin-1").splitlines():
            m = HEAD_LINE.match(line)
            if m:
                here = found.setdefault(m[1], {"like": m[3] if m[2] == "[" else None})
            elif here is not None and (m := KEEP.match(line)):
                here[m[1]] = m[2]
    return found


def measure(tools, names):
    """The corners of each model. They are remembered between runs, because stock models never change."""
    keep = Path(tempfile.gettempdir()) / "zm_dead_end_acres_shapes.json"
    known = json.loads(keep.read_text()) if keep.exists() else {}
    todo = [n for n in names if n not in known or n.startswith("dea_")]
    if todo:
        listed, jobs = files(tools), []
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
    return known


def main():
    tools = Path(sys.argv[1])
    props = [k for k in map(M.keys_of, M.split(LOOKS.read_text(encoding="utf-8"))[1]) if k.get("classname") == "misc_model" and not any(w in k["model"] for w in SOFT)]
    shapes = measure(tools, sorted({k["model"] for k in props}))
    grid, bad = L.walk_grid([d.n for d in L.DOORS]), []
    deep = lambda i, j, n: all(0 <= i + a < L.GW and 0 <= j + b < L.GH and grid[j + b][i + a] for a in range(-n, n + 1) for b in range(-n, n + 1))
    for k in props:
        at, turn, size = [float(v) for v in k["origin"].split()], tuple(float(v) for v in k["angles"].split()), float(k["modelscale"])
        out = set()
        for p in shapes.get(k["model"], ()):
            x, y, z = (a + b for a, b in zip(at, K.turned(turn, [v * size for v in p])))
            if L.floor_at(x, y) + KNEE < z < L.floor_at(x, y) + HEAD:
                i, j = L.cell(x, y)
                if 0 <= i < L.GW and 0 <= j < L.GH and deep(i, j, SLACK // 8):
                    out.add((i, j))
        if len(out) > 1:
            bad.append((len(out), k["model"], round(at[0]), round(at[1])))
    missing = sorted({k["model"] for k in props} - set(shapes))
    if missing:
        print("  No shape found for:", ", ".join(missing))
    if bad:
        print("\n".join(f"  {name} at ({x}, {y}) reaches onto open ground" for _, name, x, y in sorted(bad, reverse=True)[:40]))
        sys.exit(f"{len(bad)} props stand where zombies can walk.")
    print(f"Checked {len(props)} props. None of them stand where zombies can walk.")


if __name__ == "__main__":
    main()

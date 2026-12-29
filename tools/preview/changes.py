"""What is different in the map since the last commit: every prop, block and sheet that is gone or new. Run py tools/greybox.py first.

    py tools/preview/changes.py             since the last commit
    py tools/preview/changes.py c391d84     since that one

Use it after moving something, to see that nothing else moved. Something that moved is in both lists, at its old place and its new one."""
import re, subprocess, sys
from collections import Counter
import stock as S  # so the tools can be found
import mapfile as M

def pieces(text):
    """Every piece of the map without its id, which changes along with its number"""
    out = Counter()
    for entity in M.split(text)[1]:
        head, *blocks = re.split(r"(?m)^// brush \d+ *\n", entity); keys = M.keys_of(entity)
        if keys.get("classname") != "worldspawn": out["thing", tuple(sorted((k, v) for k, v in keys.items() if k != "guid"))] += 1
        for b in blocks: out["block", re.sub(r'(?m)^\s*guid[^\n]*\n', "", b).rstrip("}\n ")] += 1
    return out

def told(piece):
    kind, what = piece
    if kind == "thing": k = dict(what); return f"{k.get('model') or k.get('classname', '?')} at {k.get('origin', '?')}, turned {k.get('angles', '0')}"
    sheet = M.sheets_of("// brush 0\n" + what + "\n}\n")
    if sheet: p = [q for row in sheet[0][1] for q in row]; return f"{sheet[0][0]} at " + " ".join(f"{sum(q[k] for q in p) / len(p):.0f}" for k in range(3))
    found = M.blocks_of("// brush 0\n" + what + "\n}\n")
    return f"{found[0][1][-1]} from " + " to ".join(" ".join(f"{v:g}" for v in b) for b in [M.bounds(found[0][0])] for b in (b[:3], b[3:])) if found else "a block that can't be read"

if __name__ == "__main__":
    if sys.argv[1:2] in (["-h"], ["--help"]): sys.exit(__doc__)
    since, total = (sys.argv[1:] or ["HEAD"])[0], 0
    for name in ("blocks", "looks"):
        path = f"map/prefabs/{name}.map"; was = subprocess.run(["git", "-C", str(S.REPO), "show", f"{since}:{path}"], capture_output=True)
        if was.returncode: sys.exit(was.stderr.decode())
        old, new = pieces(was.stdout.decode("utf-8").replace("\r\n", "\n")), pieces((S.REPO / path).read_text(encoding="utf-8")); gone, came = old - new, new - old; total += len(gone) + len(came)
        print(f"{path}: {sum((old & new).values())} the same, {sum(gone.values())} gone, {sum(came.values())} new")
        for title, some in (("gone", gone), ("new", came)):
            for line, n in Counter(map(told, some.elements())).most_common(60): print(f"  {title:5}{n:4} x {line}")
    if not total: print("Nothing changed.")

"""Check our scripts against Treyarch's own, because a bad call only shows up when the map is linked or played.

  py tools/check_scripts.py <Mod Tools folder>

For every call it looks up the function in the stock scripts: that it exists, that its file is included with #using, and that
it isn't given more settings than it takes. Functions that are part of the game itself have to be used somewhere in the stock
scripts. It also checks that every script and model we use is in the zone file, and that brackets match.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OURS = ROOT / "usermap" / "scripts" / "zm"
ZONE = ROOT / "usermap" / "zone_source" / "zm_dead_end_acres.zone"
WORDS = {"if", "while", "for", "foreach", "switch", "return", "function", "wait", "waittill", "waittillmatch", "endon", "notify", "isdefined", "else", "case", "in", "thread", "vectorscale", "array", "struct"}


PIECE = re.compile(r'"(?:\\.|[^"\\\n])*"|//[^\n]*|/\*.*?\*/|/@.*?@/|/#|#/', re.S)


def clean(text):
    """The script with comments and the insides of strings taken out, so only code is left. Line numbers stay the same."""
    return PIECE.sub(lambda m: '""' if m[0][0] == '"' else "\n" * m[0].count("\n") or " ", text)


def split_args(text, at):
    """How many settings a call has. at is just after its opening bracket."""
    depth, count, seen = 1, 0, False
    while depth and at < len(text):
        c = text[at]
        depth += (c in "([{") - (c in ")]}")
        count += c == "," and depth == 1
        seen |= depth >= 1 and not c.isspace() and c != ")"
        at += 1
    return count + 1 if seen else 0


def read(paths):
    """{namespace: {function: (fewest, most)}} and which file each namespace is in, by kind of script."""
    functions, files = defaultdict(dict), defaultdict(set)
    for path in paths:
        text = clean(path.read_text(encoding="latin-1"))
        space = re.search(r"#namespace\s+(\w+)", text)
        space = space[1].lower() if space else path.stem.lower()
        files[space].add(path.stem.lower())
        for m in re.finditer(r"\bfunction\s+(?:autoexec\s+|private\s+)*(\w+)\s*\(([^)]*)\)", text):
            takes = [a for a in m[2].split(",") if a.strip()]
            functions[space][m[1].lower()] = sum("=" not in a for a in takes), len(takes)
    return functions, files


def main():
    stock = Path(sys.argv[1]) / "share" / "raw" / "scripts"
    problems, zone = [], ZONE.read_text(encoding="utf-8")
    for kind in ("gsc", "csc"):
        ours, theirs = sorted(OURS.glob(f"*.{kind}")), sorted(stock.rglob(f"*.{kind}"))
        functions, files = read([*theirs, *ours])
        usual = "\n".join(clean(p.read_text(encoding="latin-1")).lower() for p in theirs)
        known = set(re.findall(r"\b(\w+)\s*\(", usual))
        for path in ours:
            raw = path.read_text(encoding="utf-8")
            text, name = clean(raw), path.name
            for a, b in ("()", "[]", "{}"):
                if text.count(a) != text.count(b):
                    problems.append(f"{name}: {text.count(a)} of {a} but {text.count(b)} of {b}")
            using = {u.replace("\\", "/").split("/")[-1].lower() for u in re.findall(r"#using\s+([\w\\/]+)", text)}
            space = re.search(r"#namespace\s+(\w+)", text)
            here = functions[space[1].lower() if space else path.stem.lower()]
            line_of = lambda at: text.count("\n", 0, at) + 1
            for m in re.finditer(r"(?:(\w+)::)?\b(\w+)\s*\(", text):
                there, call = (m[1] or "").lower(), m[2].lower()
                if call in WORDS or text[:m.start()].rstrip().endswith("function") or re.search(r"#\w+\s*$", text[:m.start()].split("\n")[-1]) or re.match(r"[A-Z_0-9]+$", m[2]):
                    continue
                where, n = f"{name} line {line_of(m.start())}: {m[0].rstrip('( ')}()", split_args(text, m.end())
                if there:
                    if call not in functions.get(there, {}):
                        problems.append(f"{where} isn't in the stock scripts")
                        continue
                    if not files[there] & using and path.stem.lower() not in files[there]:
                        problems.append(f"{where} needs a #using for {'/'.join(sorted(files[there]))}")
                    if n > functions[there][call][1]:
                        problems.append(f"{where} is given {n} settings but takes {functions[there][call][1]}")
                elif call in here:
                    if n > here[call][1]:
                        problems.append(f"{where} is given {n} settings but takes {here[call][1]}")
                elif call not in known:
                    problems.append(f"{where} is never used in the stock scripts")
            if f"scriptparsetree,scripts/zm/{name}" not in zone:
                problems.append(f"{name} is not in the zone file")
            for model in re.findall(r'#precache\(\s*"model",\s*"([^"]+)"', raw):
                if f"xmodel,{model}" not in zone:
                    problems.append(f"{name} uses the model {model}, which is not in the zone file")
            for effect in re.findall(r'#precache\(\s*"(?:client_)?fx",\s*"([^"]+)"', raw):
                if not (stock.parent / "fx" / f"{effect}.efx").exists():
                    problems.append(f"{name} uses the effect {effect}, which the Mod Tools don't have")
            for insert in re.findall(r"#insert\s+([\w\\/.]+);", text):
                if not (stock.parent / insert.replace("\\", "/")).exists():
                    problems.append(f"{name} inserts {insert}, which doesn't exist")
            print(f"  {name}: {len(re.findall(chr(10), raw))} lines")
    if problems:
        sys.exit("PROBLEMS:\n  " + "\n  ".join(problems))
    print("Every call in our scripts matches the stock ones.")


if __name__ == "__main__":
    main()

"""Close-up pictures of 3D models, with their names and sizes.

    py tools/preview/closeup.py cars dea_coupe dea_kart:-140:25 p7_oil_drum

makes one picture called cars with all three. Names that start with dea_ are our own from tools/models.py, as they are now,
and the rest are the Mod Tools'. After a name you can say where to look from: :turn, or :turn:height, or :turn:height:zoom"""
import json, sys
import stock as S

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    name, *items = sys.argv[1:]; asked = [i.split(":") for i in items]; cols = min(len(asked), 3 if len(asked) < 10 else 5); w, h = (640, 420) if cols < 4 else (384, 260)
    if any(n.startswith("dea_") for n, *_ in asked): S.our_art()
    ours = {f.stem for f in (S.OWN / "model_export" / "zm_dead_end_acres").glob("dea_*.xmodel_bin")}
    for n, *_ in asked:
        if n.startswith("dea_") and n not in ours: sys.exit(f"We have no model called {n}. These are ours: {', '.join(sorted(ours))}")
        if not n.startswith("dea_") and n not in S.stock()["models"]: sys.exit(f"The Mod Tools have no model called {n}. Look for one with: py tools/preview/stock.py find {n.replace('_', ' ')}")
    info = S.models(sorted({n for n, *_ in asked if not n.startswith("dea_")})) | {n: S.our_model(n[4:]) for n in {n for n, *_ in asked if n.startswith("dea_")}}
    painted = lambda m: m.startswith("dea_") and S.our_picture(m[4:]); S.textures({p[0] for i in info.values() for p in i.get("parts", []) if not painted(p[0])}); shown = []
    for n, *o in asked:
        i = info[n]; yaw, pitch, zoom = [float(x) for x in o] + [-52, 16, 1.25][len(o):]; good = "error" not in i
        parts = [dict(tex=painted(p[0]) or S.picture_url(p[0]) or "none.png", tint=[1, 1, 1] if painted(p[0]) else S.tint(p[0]), cut=int(S.kind(p[0]) == 1), at=p[1], n=p[2]) for p in i.get("parts", []) if S.kind(p[0]) < 2]
        shown.append(dict(bin=f"../mdl/{S.safe(n)}.bin" if good else None, lo=i.get("lo"), hi=i.get("hi"), parts=parts, yaw=yaw, pitch=pitch, zoom=zoom, label=f"{n} | " + (" x ".join(str(round(b - a)) for a, b in zip(i["lo"], i["hi"])) if good else i["error"])))
    page = (S.REPO / "tools/preview/closeup.html").read_text(encoding="utf-8").replace("/*LIST*/", json.dumps(shown)).replace("C0", str(cols)).replace("W0", str(w)).replace("H0", str(h))
    S.take(name, page, cols * w, -(-len(shown) // cols) * h)

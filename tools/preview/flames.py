"""py tools/preview/flames.py name   roughly how our own effects in tools/effects.py will look: the lander's flames, splatter and fumes"""
import json, sys
import stock as S
import effects as E

GRID = {E.SMOKE: (8, 8), E.LICKS[0]: (8, 4), E.LICKS[1]: (8, 4), E.DROP: (2, 2)}  # how many drawings each of the stock pictures holds, across and down
VIEWS = [("brown_flame", 900, 0), ("brown_flame", 1700, 90), ("brown_splat", 700, 0), ("brown_fumes", 2600, 0)]  # which effect, how far in (thousandths of a second), and how high the lander is
if __name__ == "__main__":
    S.textures(GRID, 1024); page = (S.REPO / "tools/preview/flames.html").read_text(encoding="utf-8")
    for k, v in (("FX", {k: v[0] for k, v in E.EFFECTS.items()}), ("TEX", {n: S.picture_url(n) for n in GRID}), ("GRID", GRID), ("VIEWS", VIEWS)): page = page.replace(f"/*{k}*/", json.dumps(v))
    S.take((sys.argv[1:] or ["flames"])[0], page, 1600, 640)

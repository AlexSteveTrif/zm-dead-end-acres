"""The layout from above, even while it still has problems to fix.

    py tools/preview/plan.py plan                              the whole park
    py tools/preview/plan.py field -2560 -1700 -1200 -100      part of it: the south-west corner, then the north-east one"""
import sys
import stock as S
import layout as L

name = (sys.argv[1:] or ["plan"])[0]; x1, y1, x2, y2 = map(int, sys.argv[2:6]) if len(sys.argv) > 5 else (-2560, -2944, 2304, 2624)
g = L.walk_grid([d.n for d in L.DOORS]); s = []
w, h = x2 - x1, y2 - y1; X = lambda x: x - x1; Y = lambda y: y2 - y
rect = lambda r, f, o="none", k=0, a=1: s.append(f'<rect x="{X(r[0])}" y="{Y(r[3])}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" fill="{f}" stroke="{o}" stroke-width="{k}" opacity="{a}"/>')
text = lambda x, y, t, z=34, f="#111": s.append(f'<text x="{X(x)}" y="{Y(y)}" font-size="{z}" text-anchor="middle" dominant-baseline="central" fill="{f}" font-family="Segoe UI">{t}</text>')
rect((x1, y1, x2, y2), "#7fa765")
for z in L.ZONES:
    for r in z.ground: rect(r, z.colour)
for d in L.DOORS: rect(d[4:8], "#e8590c")
for y in L.YARDS: rect(y[:4], "#4f7f3b", "#2f4f22", 2)
for b in L.TRAILERS: rect(b[1:5], "#ffd591" if b.kind == "open" else "#7f8f9e", "#333", 6)
for r in L.ROOMS + [d[1:] for d in L.DOORWAYS]: rect(r, "#fff4df")
for b in L.RAISED + L.STEPS: rect(b[1:5], "#cda67c", "#7a5230", 3)
for r in L.INNER_WALLS + L.RAILS + L.ROPES: rect(r, "#333")
for b in L.PROPS:
    s.append('<path d="M' + " L".join(f"{X(a)} {Y(c)}" for a, c in L.outline(b)) + ' Z" fill="#6b7785" stroke="#222" stroke-width="3"/>')
    if b.x2 - b.x1 > 60: text((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.name.split(",")[0][:16], 20, "#fff")
for r in L.WINDOWS.values(): rect(r, "#c92a2a", "#c92a2a", 10)
for r in L.ROUTES: s.append('<path d="M' + " L".join(f"{X(a)} {Y(c)}" for a, c in r.points + (r.points[:1] if r.closed else [])) + f'" fill="none" stroke="#0b7285" stroke-width="6" stroke-dasharray="26 18"/>')
for spots in L.SPAWNS.values():
    for p in spots: s.append(f'<circle cx="{X(p.x)}" cy="{Y(p.y)}" r="14" fill="#c92a2a"/>')
for i in L.ITEMS: s.append(f'<circle cx="{X(i.x)}" cy="{Y(i.y)}" r="24" fill="#2b8a3e"/>'); text(i.x, i.y, {"perk": "P", "box": "?", "pap": "PP", "power": "!"}[i.kind], 30, "#fff")
for q in L.GUNS: s.append(f'<circle cx="{X(q.x)}" cy="{Y(q.y)}" r="18" fill="#222"/>')
for b in L.TRAILERS: text((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.name, 40, "#7a1f1f")
k = 1500 / max(w, h)
S.take(name, f'<!doctype html><meta charset=utf-8><style>body{{margin:0}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{round(w*k)}" height="{round(h*k)}">' + "".join(s) + "</svg>", round(w * k), round(h * k))

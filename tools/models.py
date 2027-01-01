"""Our own 3D models: tired old cars, a van, a pickup, a camper, an RV, boats and mattresses.

They are shaped by hand from curves, and none of them is any real make or anybody else's model. LOOKS also lists a few free
models that anybody may use, which tools/free_models.py gets ready, and REPAINTED some of Treyarch's in our own colours.
tools/art.py turns these into files the Mod Tools can read, with paint from tools/paint.html.

Sizes are inches. x runs forward, y to the left and z up, and (0, 0, 0) is on the ground in the middle.
"""
import json
import random
from collections import namedtuple
from math import asin, atan2, ceil, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path

GLASS, RUBBER, DARK = "dea_glass_dark", "dea_rubber", "t7_metal_bare_iron_matte"
CHROME, STEEL, RUSTY = "t7_metal_bare_chrome_matte", "t7_metal_paint_worn_grey_dk", "t7_metal_paint_rust_brown"
LENS, RED, AMBER = "t7_plastic_base_clean", "dea_paint_red", "dea_paint_orange"
WHITE, WOOD, VINYL = "t7_metal_paint_worn_white", "t7_wood_planks_rustic", "dea_vinyl"
OLD_WOOD = "t7_wood_planks_worn"
BODY = "body"  # stands for the model's own painted picture
READY = Path(__file__).resolve().parents[1] / "free-models" / "ready"  # what tools/free_models.py makes
COVERS = {"shelf_movies": READY.parent / "higgsfield" / "covers", "book_covers": READY.parent / "higgsfield" / "novels"}  # 18 movies and 20 novels, numbered


# --- Shapes -------------------------------------------------------------------------------

def mix(a, b, t):
    return a + (b - a) * t


def add(a, b, k=1.0):
    return tuple(p + q * k for p, q in zip(a, b))


def between(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def unit(a):
    n = sqrt(dot(a, a))
    return tuple(p / n for p in a) if n > 1e-9 else (0.0, 0.0, 1.0)


def along(points, x):
    """The height of a line drawn through some (x, height) points, eased at each point so it has no corners."""
    points = sorted(points)
    if x <= points[0][0]:
        return points[0][1]
    for (a, p), (b, q) in zip(points, points[1:]):
        if x <= b:
            return mix(p, q, (x - a) / (b - a))
    return points[-1][1]


class Mesh:
    """Triangles, each with a paint. Corners that meet at a shallow angle are shaded as one smooth surface."""
    def __init__(self, picture=None):
        self.tris, self.picture, self.group = [], picture, 0
        self.marks = {}  # where the doors, arches and gaps are, for tools/paint.html
        self.car = self.bed = None  # what the hit shapes need to know
        self.panes, self.blocks = [], []

    def tri(self, paint, a, b, c, view=None, uv=None):
        n = cross(add(b, a, -1), add(c, a, -1))
        if dot(n, n) > 1e-8:
            self.tris.append((paint, self.group, (a, b, c), view, uv))

    def quad(self, paint, a, b, c, d, view=None, uv=None):
        """Corners go anticlockwise, seen from outside."""
        self.tri(paint, a, b, c, view, uv and (uv[0], uv[1], uv[2]))
        self.tri(paint, a, c, d, view, uv and (uv[0], uv[2], uv[3]))

    def grid(self, paint, rows, core=None, view=None, inward=False):
        """A sheet through rows of points. It faces away from core, a point or a function that gives one."""
        for a, b in zip(rows, rows[1:]):
            for k in range(len(a) - 1):
                p, q, r, s = a[k], a[k + 1], b[k + 1], b[k]
                paint_ = paint(k) if callable(paint) else paint
                if paint_ is None:
                    continue
                n = add(cross(add(q, p, -1), add(r, p, -1)), cross(add(r, p, -1), add(s, p, -1)))
                middle = tuple((p[i] + q[i] + r[i] + s[i]) / 4 for i in range(3))
                here = core(middle) if callable(core) else core
                turned = here is not None and (dot(n, add(middle, here, -1)) < 0) != inward
                self.quad(paint_, *((s, r, q, p) if turned else (p, q, r, s)), view(k) if callable(view) else view)
        self.group += 1

    def box(self, paint, x0, y0, z0, x1, y1, z1, r=.6, view=None):
        """A box with its edges taken off."""
        lo, hi = (min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1))
        r = min(r, *((hi[k] - lo[k]) * .45 for k in range(3)))
        middle = tuple((lo[k] + hi[k]) / 2 for k in range(3))
        corner = lambda s, axis: tuple((hi[k] if s[k] > 0 else lo[k]) - (0 if k == axis else s[k] * r) for k in range(3))

        def face(points):
            n = cross(add(points[1], points[0], -1), add(points[2], points[0], -1))
            points = points if dot(n, add(points[0], middle, -1)) > 0 else points[::-1]
            self.quad(paint, *points, view) if len(points) == 4 else self.tri(paint, *points, view)
        for axis in range(3):
            u, v = (k for k in range(3) if k != axis)
            for side in (-1, 1):
                ring = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    s = [0, 0, 0]
                    s[axis], s[u], s[v] = side, a, b
                    ring.append(corner(s, axis))
                face(ring)
            for a in (-1, 1):  # the four edges that run along this axis
                for b in (-1, 1):
                    ends = []
                    for e in (-1, 1):
                        s = [0, 0, 0]
                        s[axis], s[u], s[v] = e, a, b
                        ends.append((corner(s, u), corner(s, v)))
                    face([ends[0][0], ends[1][0], ends[1][1], ends[0][1]])
        for s in ((a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)):
            face([corner(s, 0), corner(s, 1), corner(s, 2)])
        self.group += 1

    def plank(self, paint, x0, y0, z0, x1, y1, z1):
        """A plain box, for small parts nobody looks at closely."""
        a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
        for p, q in ((a, b), (b, c), (c, d), (d, a)):
            self.quad(paint, (*p, z0), (*q, z0), (*q, z1), (*p, z1))
            self.group += 1
        self.quad(paint, (*a, z1), (*b, z1), (*c, z1), (*d, z1))
        self.quad(paint, (*d, z0), (*c, z0), (*b, z0), (*a, z0))
        self.group += 1

    def lathe(self, paint, at, profile, sides=20, axis="y", out=1, back=False):
        """Spin a line of (how far along the axis, how far from it) points. The line starts at the outside edge and ends
        in the middle of the side you see. A closed ring runs the same way round. back is for the side facing the other way."""
        rows = []
        for k in range(sides + 1):
            t = 2 * pi * k / sides
            rows.append([self._spun(at, axis, d * out, r, t) for d, r in profile])
        turned = (out > 0) != back
        turned = turned if axis != "y" else not turned
        self.grid(paint, rows[::-1] if turned else rows)

    @staticmethod
    def _spun(at, axis, d, r, t):
        a, b = r * cos(t), r * sin(t)
        return {"x": (at[0] + d, at[1] + a, at[2] + b), "y": (at[0] + a, at[1] + d, at[2] + b), "z": (at[0] + a, at[1] + b, at[2] + d)}[axis]

    def tube(self, paint, points, r, sides=8, cap=True):
        """A pipe through some points. r is one thickness, or one for each point."""
        rows, up = [], (0.0, 0.0, 1.0)
        for k, p in enumerate(points):
            way = unit(add(points[min(k + 1, len(points) - 1)], points[max(k - 1, 0)], -1))
            u = unit(cross(way, up if abs(way[2]) < .9 else (1.0, 0.0, 0.0)))
            v = cross(way, u)
            thick = r[k] if isinstance(r, (list, tuple)) else r
            rows.append([add(add(p, u, thick * cos(2 * pi * n / sides)), v, thick * sin(2 * pi * n / sides)) for n in range(sides + 1)])
        middle = lambda q: min((between(a, b, max(0, min(1, dot(add(q, a, -1), add(b, a, -1)) / max(dot(add(b, a, -1), add(b, a, -1)), 1e-9)))) for a, b in zip(points, points[1:])),
                               key=lambda c: dot(add(q, c, -1), add(q, c, -1)))
        self.grid(paint, rows, middle)
        if cap:
            for ring, p, q in ((rows[0], points[0], points[1]), (rows[-1], points[-1], points[-2])):
                self.grid(paint, [ring, [p] * len(ring)], q)

    def moved(self, change, start=0):
        """Run every corner from the start-th triangle on through change(point)."""
        self.tris[start:] = [(p, g, tuple(change(c) for c in corners), v, uv) for p, g, corners, v, uv in self.tris[start:]]

    def finish(self, crease=44):
        """Triangles ready to save: (paint, ((point, normal, uv), ...))."""
        faces, meet, edge = [], {}, cos(radians(crease))
        key = lambda g, c: (g, round(c[0], 2), round(c[1], 2), round(c[2], 2))
        for paint, g, corners, view, uv in self.tris:
            n = cross(add(corners[1], corners[0], -1), add(corners[2], corners[0], -1))
            faces.append((paint, g, corners, view, uv, n, unit(n)))
            for c in corners:
                meet.setdefault(key(g, c), []).append((n, unit(n)))
        out = []
        for paint, g, corners, view, uv, n, u in faces:
            normals = []
            for c in corners:
                near = [m for m, w in meet[key(g, c)] if dot(w, u) > edge]
                normals.append(unit(tuple(sum(m[k] for m in near) for k in range(3))))
            if uv is None:
                uv = self.picture.place(corners, u, view) if paint == BODY else tiled(corners, u)
            out.append((paint, tuple(zip(corners, normals, uv))))
        return out


class Ready(Mesh):
    """A free model, just as tools/free_models.py left it. It already has its own shading and its own picture."""
    def __init__(self, name):
        super().__init__()
        path = READY / f"{name}.json"
        if not path.exists():
            raise SystemExit(f"The free model {name} isn't here yet. Get it with:  py tools/free_models.py")
        made = json.loads(path.read_text())
        self.rough, self.shine, self.metal = made["hit"], made["shine"], made.get("metal")
        corners = [(tuple(c[:3]), tuple(c[3:6]), tuple(c[6:])) for c in made["corners"]]
        self.faces = [(BODY, corners[k:k + 3]) for k in range(0, len(corners), 3)]
        for paint, face in self.faces:
            self.tri(paint, *(at for at, _, _ in face), uv=[uv for _, _, uv in face])

    def finish(self, crease=44):
        return self.faces


def tiled(corners, n, size=64.0):
    """Lay a repeating texture on from whichever side the face looks towards."""
    k = max(range(3), key=lambda i: abs(n[i]))
    return [((c[1] if k == 0 else c[0]) / size, (c[1] if k == 2 else -c[2]) / size) for c in corners]


class Picture:
    """Where each part of a painted model is in its picture, in inches: its side on top, then from above, then its two ends."""
    def __init__(self, long, tall=58.0, wide=80.0):
        self.half, self.tall, self.wide = long / 2, tall, wide
        self.size = max(long + 8, 2 * tall + wide)

    def place(self, corners, n, view=None):
        if view is None:  # whichever side it faces most
            k = max(range(3), key=lambda i: abs(n[i]))
            view = "top" if k == 2 else "side" if k == 1 else "front" if n[0] > 0 else "back"
        if view == "side":
            spots = [(c[0] + 4 + self.half, self.tall - c[2]) for c in corners]
        elif view == "top":
            spots = [(c[0] + 4 + self.half, self.tall + self.wide / 2 + c[1]) for c in corners]
        else:
            spots = [(self.wide * (.5 if view == "front" else 1.5) + c[1] * (1 if view == "front" else -1), 2 * self.tall + self.wide - c[2]) for c in corners]
        return [(u / self.size, v / self.size) for u, v in spots]


# --- Parts every vehicle shares -----------------------------------------------------------

def wheel(m, x, y, z, r=13.0, wide=7.4, cap=True, flat=False, tire=True):
    """A wheel on the left when y is above 0, and on the right when it is below."""
    out, first = 1 if y > 0 else -1, len(m.tris)
    w, rim = wide / 2, r * .62
    if tire:
        m.lathe(RUBBER, (x, y, z), [(-w * .9, rim), (-w * 1.05, r * .80), (-w * .97, r * .93), (-w * .72, r), (w * .72, r), (w * .97, r * .93), (w * 1.05, r * .80), (w * .9, rim)], 24, "y", out)
    m.lathe(STEEL if not cap else CHROME, (x, y, z), [(w * .92, rim), (w * .72, rim * .96), (w * .50, rim * .90), (w * .42, rim * .72), (w * .60, rim * .52), (w * .66, rim * .30), (w * .66, 0)], 24, "y", out)
    if cap:
        m.lathe(CHROME, (x, y, z), [(w * .66, rim * .50), (w * .86, rim * .40), (w * .98, rim * .16), (w * .98, 0)], 16, "y", out)
    else:
        for k in range(5):
            t = 2 * pi * k / 5
            m.lathe(RUSTY, (x + rim * .40 * cos(t), y, z + rim * .40 * sin(t)), [(w * .55, .55), (w * .82, .55), (w * .82, 0)], 6, "y", out)
    m.lathe(DARK, (x, y, z), [(-w * .8, rim), (-w * .3, rim * .9), (-w * .3, 0)], 16, "y", out, True)
    if flat:
        drop = r * .16

        def squash(p):
            low = p[2] - drop
            if low < .3:
                return p[0] * 1.0 + (p[0] - x) * .10, p[1] + (p[1] - y) * .28, .1
            return p[0], p[1] + (p[1] - y) * .22 * max(0, 1 - low / 5), low
        m.moved(squash, first)


def pane(m, bottom, top, core, frame=RUBBER, glass=GLASS, edge=.9, out=.3, deep=.55):
    """A window between two lines of points, with a frame round it. It faces away from core."""
    n = len(bottom)
    rise = [unit(add(top[k], bottom[k], -1)) for k in range(n)]
    side = [unit(add(bottom[min(k + 1, n - 1)], bottom[max(k - 1, 0)], -1)) for k in range(n)]
    face = []
    for k in range(n):
        f = unit(cross(side[k], rise[k]))
        face.append(f if dot(f, add(bottom[k], core(bottom[k]) if callable(core) else core, -1)) > 0 else tuple(-v for v in f))
    shift = lambda k: 1 if k == 0 else -1 if k == n - 1 else 0
    low = [add(add(bottom[k], rise[k], edge), side[k], edge * shift(k)) for k in range(n)]
    high = [add(add(top[k], rise[k], -edge), side[k], edge * shift(k)) for k in range(n)]
    push = lambda row, by: [add(row[k], face[k], by) for k in range(n)]
    for a, b in ((bottom, low), (high, top)):
        m.grid(frame, [push(a, out), push(b, out)], core)
    for k in (0, n - 1):
        m.grid(frame, [[add(bottom[k], face[k], out), add(top[k], face[k], out)], [add(low[k], face[k], out), add(high[k], face[k], out)]], core)
    loop = lambda a, b: [*a, *b[::-1], a[0]]
    middle = tuple(sum(p[i] for p in bottom + top) / (2 * n) for i in range(3))
    faces, inner = [face[k] for k in (*range(n), *range(n - 1, -1, -1), 0)], loop(low, high)
    m.grid(frame, [[add(p, f, out) for p, f in zip(inner, faces)], [add(p, f, -deep) for p, f in zip(inner, faces)]], middle, inward=True)
    m.grid(frame, [[add(p, f, out) for p, f in zip(loop(bottom, top), faces)], list(loop(bottom, top))], middle)
    if glass:
        m.grid(glass, [push(low, -deep), push(high, -deep)], core)


Car = namedtuple("Car", "long wide sill line top arch wheels tire house roof stops", defaults=(None,))
# top: (x, height) along the edge where the body side meets the bonnet, windows and boot
# house: the glasshouse: x of the front and back at the bottom, then at the top, then half its width at the bottom and top
# stops: the side windows, as (x of the front edge at the bottom, at the top, then the back edge at the bottom, at the top)


def shell(m, c, bed=None, crown=1.3, end=4.0):
    """The lower body of a car: one smooth skin with round wheel arches cut out of it."""
    half, w = c.long / 2, c.wide / 2
    belt = max(z for _, z in c.top)
    r, m.bed = c.arch, bed

    def side_y(z, x):
        t = (z - c.line) / ((c.line - c.sill) if z < c.line else (belt - c.line + 1e-6))
        y = w - (2.7 if z < c.line else 1.2) * t * t - .16 * exp(-((z - c.line) / 1.1) ** 2)
        far = max(0.0, (abs(x) - half * .58) / (half * .42))
        return y * (1 - .055 * far * far)

    def rounded(x):
        d = half - abs(x)
        return end - sqrt(max(0.0, end * end - (end - d) ** 2)) if d < end else 0.0

    def bottom(x):
        for wx in c.wheels:
            if abs(x - wx) < r:
                return max(c.sill, c.tire + sqrt(max(0.0, r * r - (x - wx) ** 2)))
        return c.sill + max(0.0, abs(x) - half * .8) * .10
    stations = {-half, half}
    for d in (.35, .9, 1.8, 3.0, end):
        stations |= {half - d, d - half}
    n = ceil(c.long / 11)
    stations |= {-half + c.long * k / n for k in range(1, n)}
    low = asin(max(-1.0, (c.sill - c.tire) / r))
    for wx in c.wheels:
        stations = {x for x in stations if abs(x - wx) > r + 1.2}
        stations |= {wx + r * cos(low + (pi - 2 * low) * k / 14) for k in range(15)}
        stations |= {wx + (r + 1.2) * s for s in (-1, 1)}
    if bed:
        stations = {x for x in stations if min(abs(x - bed[0]), abs(x - bed[1])) > .5} | {bed[0] - .02, bed[0] + .02, bed[1] - .02, bed[1] + .02}
    stations |= {x for x, _ in c.top if abs(x) < half}
    levels, turn = (0, .05, .16, .34, .52, .70, .86, 1), (30, 60, 90)

    def section(x):
        e, top = rounded(x), along(c.top, x)
        top -= e * .55
        low_z, bend = bottom(x), 2.4
        out = []
        for f in levels:
            z = mix(low_z, top - bend, f)
            y = side_y(z, x) - e
            near = min((hypot(x - wx, z - c.tire) - r for wx in c.wheels), default=99)
            y += .55 * exp(-(near / 1.6) ** 2) if near > -.5 else 0
            out.append((x, y, z))
        base = side_y(top - bend, x) - e
        for a in turn:
            out.append((x, base - bend * (1 - cos(radians(a))), top - bend + bend * sin(radians(a))))
        inner = base - bend
        if bed and bed[0] < x < bed[1]:
            out += [(x, inner - 1.2, top), (x, inner - 1.2, bed[2]), (x, inner * .4, bed[2]), (x, 0, bed[2])]
        else:
            out += [(x, inner * t, top + crown * (1 - t * t)) for t in (.72, .45, .2, 0)]
        return out
    rows = [section(x) for x in sorted(stations)]
    sides = len(levels) + 1
    whole = [row + [(p[0], -p[1], p[2]) for p in row[-2::-1]] for row in rows]
    n = len(whole[0]) - 1
    view = lambda k: "side" if k < sides or k >= n - sides else "top"
    if bed:
        inside, out = [], []
        for row in whole:
            (inside if bed[0] < row[0][0] < bed[1] else out).append(row)
        lead = [r for r in whole if r[0][0] < bed[0] + .1], [r for r in whole if r[0][0] > bed[1] - .1]
        a = len(levels) + len(turn)
        for part in lead:
            m.grid(BODY, part, lambda q: (q[0], 0, (c.sill + belt) / 2 - 4), view)
        skin = inside
        m.grid(BODY, [r[:a + 1] for r in skin], lambda q: (q[0], 0, 20), lambda k: "side" if k < sides else "top")
        m.grid(BODY, [r[-a - 1:] for r in skin], lambda q: (q[0], 0, 20), lambda k: "side" if k >= a - sides else "top")
        for r_ in (slice(a, a + 2), slice(-a - 2, -a)):
            m.grid(RUSTY, [r[r_] for r in skin], lambda q: (q[0], q[1] * 2, q[2]))
        m.grid(RUSTY, [r[a + 1:-a - 1] for r in skin], lambda q: (q[0], q[1], -50))
        for x, core in ((bed[0], -999), (bed[1], 999)):
            top = along(c.top, x)
            y = side_y(top - 2.4, x) - 3.6
            m.grid(RUSTY, [[(x, -y, bed[2]), (x, y, bed[2])], [(x, -y, top), (x, y, top)]], (core, 0, 30))
    else:
        m.grid(BODY, whole, lambda q: (q[0], 0, (c.sill + belt) / 2 - 4), view)
    # Close off the two ends
    for row, view_ in ((whole[-1], "front"), (whole[0], "back")):
        h = len(row) // 2
        m.grid(BODY, [[between(row[k], row[-1 - k], t / 6) for t in range(7)] for k in range(h + 1)], (0, 0, 24), view_)
    # The dark inside of the arches, and a floor so you can't see through underneath
    for wx in c.wheels:
        for s in (-1, 1):
            arc = [(wx + r * cos(low + (pi - 2 * low) * k / 14), c.tire + r * sin(low + (pi - 2 * low) * k / 14)) for k in range(15)]
            outer = [(x, s * (side_y(z, x) + .5), z) for x, z in arc]
            deep = [(x, s * (w - 13), z) for x, z in arc]
            m.grid(DARK, [outer, deep], (wx, s * (w - 6), c.tire), inward=True)
            m.grid(DARK, [deep, [(wx, s * (w - 13), c.tire)] * 15], (wx, s * 90, c.tire), inward=True)
    floor = c.sill + 1.5
    spans = sorted(c.wheels)
    marks = [-half + 3, *(v for wx in spans for v in (wx - r, wx + r)), half - 3]
    for k, (a, b) in enumerate(zip(marks, marks[1:])):
        y = w - 13 if k % 2 else w - 3
        m.grid(DARK, [[(a, -y, floor), (a, y, floor)], [(b, -y, floor), (b, y, floor)]], (0, 0, 90))
    return side_y, rounded


def exp(v):
    return 2.718281828459045 ** v


def marks(m, c, side, top=()):
    """Note where the painter should put gaps between panels: lines on the side, then lines seen from above."""
    m.car = c
    m.marks = dict(sill=c.sill, belt=max(z for _, z in c.top), arches=[*c.wheels, c.tire, c.arch], side=side, top=list(top))


def lid(x0, x1, y):
    """A bonnet or boot lid, seen from above."""
    return [(x0, -y, x1, -y), (x0, y, x1, y), (x0, -y, x0, y), (x1, -y, x1, y)]


def glasshouse(m, c, frame=RUBBER, roof_paint=BODY, glass=lambda name: GLASS, r=4.5, bow=2.4, low=.07, high=.90, back=True, vent=0):
    """The windows and roof of a car. Returns a function that gives a point on its side."""
    x0, x3, x1, x2, w0, w1 = c.house
    base = lambda x: along(c.top, x) - .8
    z1 = c.roof - 2.0
    height = lambda x, h: mix(base(x), z1, h)

    def edge(h, grow=0.0):
        """Half the outline at height h, from the middle of the windscreen round to the middle of the back window."""
        f, b, w = mix(x0, x1, h) + grow, mix(x3, x2, h) - grow, mix(w0, w1, h) + grow
        pts, names = [], []

        def put(x, y, name):
            pts.append((x, y))
            names.append(name)
        nose = lambda y: f - bow * (y / w) ** 2
        for t in (0, .25, .5, .75, 1):
            put(nose(t * (w - r)), t * (w - r), "front")
        for a in (30, 60, 90):
            put(nose(w - r) - r * (1 - cos(radians(a))) * .9, w - r + r * sin(radians(a)), "post")
        for n, (a0, a1, b0, b1) in enumerate(c.stops):
            put(mix(a0, a1, h), w, "post")
            put(mix(b0, b1, h), w, f"side{n}")
        tail = lambda y: b + bow * .7 * (y / w) ** 2
        for a in (90, 60, 30, 0):
            put(tail(w - r) + r * (1 - cos(radians(a))) * .9, w - r + r * sin(radians(a)), "post")
        for t in (.75, .5, .25, 0):
            put(tail(t * (w - r)), t * (w - r), "back")
        return pts, names
    names = edge(0)[1]
    core = lambda q: (max(min(q[0], x1 - 8), x2 + 8), 0, q[2] - 6)
    hs = (0, low, high, 1)
    for s in (-1, 1):
        lines = [[(x, s * y, height(x, h)) for x, y in edge(h)[0]] for h in hs]
        for k in range(1, len(names)):
            name = names[k]
            paint = roof_paint if name != "front" and lines[0][k][0] < c.stops[-1][2] + 1 else BODY
            view = "front" if name == "front" else "back" if name == "back" else "side"
            if name == "post" or (name == "back" and not back):
                m.grid(paint, [[line[k - 1], line[k]] for line in lines], core, view)
                m.group -= 1
                continue
            for a, b in ((0, 1), (2, 3)):
                m.grid(paint, [[lines[a][k - 1], lines[a][k]], [lines[b][k - 1], lines[b][k]]], core, view)
                m.group -= 1
        m.group += 1
        for name in dict.fromkeys(n for n in names if n.startswith("side")):
            k = names.index(name)
            kind = glass(name)
            if kind == "open":
                pane(m, lines[1][k - 1:k + 1], lines[2][k - 1:k + 1], core, frame, None)
            elif kind:
                pane(m, lines[1][k - 1:k + 1], lines[2][k - 1:k + 1], core, frame, kind)
            else:
                m.grid(BODY, [lines[1][k - 1:k + 1], lines[2][k - 1:k + 1]], core, "side")
    for name in ("front", "back") if back else ("front",):
        picks = [k for k in range(len(names)) if names[k] == name]
        picks = picks if name == "front" else [picks[0] - 1, *picks]
        ends = []
        for h in (low, high):
            half = [(x, y, height(x, h)) for x, y in (edge(h)[0][k] for k in picks)]
            half = half if name == "front" else half[::-1]
            ends.append([(x, -y, z) for x, y, z in half[:0:-1]] + half)
        if glass(name):
            pane(m, *ends, core, frame, glass(name))
        else:
            m.grid(BODY, ends, core, name)
    # The roof: round its edge, then a gentle hump
    rings = [(0, z1), (-.5, c.roof - .95), (-1.6, c.roof - .3), (-3.6, c.roof)]
    for s in (-1, 1):
        m.grid(roof_paint, [[(x, s * y, z) for x, y in edge(1, g)[0]] for g, z in rings], (mix(x1, x2, .5), 0, c.roof - 20), "top")
        m.group -= 1
    m.grid(roof_paint, [[(x, y * t, c.roof + 1.1 * (1 - t * t) * max(0.0, min(1.0, (x1 - 3.6 - x) / 15, (x - x2 - 3.6) / 15))) for t in (-1, -.6, -.2, .2, .6, 1)] for x, y in edge(1, -3.6)[0]], (0, 0, 0), "top")
    return lambda x, h, s=1: (x, s * (mix(w0, w1, h)), height(x, h))


def bumper(m, x, w, z, tall=5.0, deep=3.6, paint=CHROME, tilt=0.0, wrap=13.0, guards=True):
    """A bumper that wraps round the corners. x is above 0 at the front. tilt drops its left end."""
    way, first = (1 if x > 0 else -1), len(m.tris)
    path = [(x - way * wrap, w + .8), (x - way * 4.5, w + .9), (x - way * 1.2, w - .8), (x + way * .8, w - 4.5), (x + way * 1.6, w * .5), (x + way * 1.9, 0)]
    path += [(px, -py) for px, py in path[-2::-1]]
    shape = [(0, -tall / 2), (deep * .7, -tall / 2), (deep, -tall * .30), (deep * .86, -tall * .06), (deep, tall * .16), (deep * .8, tall / 2), (0, tall / 2)]
    rows = []
    for k, (px, py) in enumerate(path):
        a, b = path[max(0, k - 1)], path[min(len(path) - 1, k + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = hypot(tx, ty)
        nx, ny = (ty / n, -tx / n)
        if nx * way < -1e-6 or (abs(nx) < 1e-6 and ny * py < 0):
            nx, ny = -nx, -ny
        if k in (0, len(path) - 1):
            nx, ny = 0, (1 if py > 0 else -1)
        rows.append([(px + nx * (d - deep * .6), py + ny * (d - deep * .6), z + u) for d, u in shape])
    m.grid(paint, rows, lambda q: (max(min(q[0], abs(x) - 5), 5 - abs(x)), max(-w + 6, min(w - 6, q[1])), z))
    for row in (rows[0], rows[-1]):
        m.grid(paint, [row, [row[0]] * len(row)], (0, row[0][1], z))
    if guards:
        for y in (-w * .42, w * .42):
            m.box(RUBBER, x + way * .6, y - 1.5, z - tall * .75, x + way * 4.2, y + 1.5, z + tall * .72, .8)
    if tilt:
        m.moved(lambda p: (p[0], p[1], p[2] - tilt * (p[1] + w) / (2 * w)), first)


def lamp(m, x, y, z, wide, tall, paint, ring=CHROME, deep=1.6):
    """A square lamp on the front (x above 0) or back."""
    way = 1 if x > 0 else -1
    m.box(ring, x - way * 2, y - wide / 2 - .7, z - tall / 2 - .7, x + way * deep * .7, y + wide / 2 + .7, z + tall / 2 + .7, .5)
    m.box(paint, x - way * 1, y - wide / 2, z - tall / 2, x + way * deep, y + wide / 2, z + tall / 2, .7)


def round_lamp(m, x, y, z, r, paint=LENS, ring=CHROME):
    m.lathe(ring, (x, y, z), [(-2, r + 1), (.7, r + 1), (1.1, r + .5), (1.0, r), (.2, r - .1)], 18, "x", 1)
    m.lathe(paint, (x, y, z), [(.2, r), (.7, r * .72), (1.0, r * .35), (1.1, 0)], 18, "x", 1)


def grille(m, x, w, z0, z1, bars=5, upright=False, paint=CHROME):
    m.box(DARK, x - 3, -w, z0, x + .4, w, z1, .3)
    for a, b in ((z0 - .9, z0 + .3), (z1 - .3, z1 + .9)):
        m.box(paint, x - 2, -w - .9, a, x + 1.3, w + .9, b, .4)
    for s in (-1, 1):
        m.box(paint, x - 2, s * w - .6, z0, x + 1.3, s * w + .6, z1, .4)
    for k in range(1, bars):
        if upright:
            y = -w + 2 * w * k / bars
            m.box(paint, x, y - .22, z0, x + .9, y + .22, z1, .15)
        else:
            z = z0 + (z1 - z0) * k / bars
            m.box(paint, x, -w, z - .25, x + .9, w, z + .25, .15)


def mirror(m, at, s, paint=CHROME, big=False):
    x, y, z = at
    a, b, c = (4.0, 6.4, 1.6) if not big else (6.4, 9.5, 1.8)
    m.tube(paint, [(x, y, z), (x + .6, y + s * 2.4, z + 1.6), (x + .4, y + s * 3.6, z + 2.6)], .45, 6)
    m.box(paint, x - .9, y + s * 2.6, z + 1.6, x + c, y + s * (2.6 + b if not big else 9.4), z + 1.6 + a, .7)
    m.box(GLASS, x - 1.05, y + s * 3.1, z + 2.1, x - .7, y + s * (2.1 + b if not big else 8.9), z + 1.1 + a, .1)


def handle(m, skin, x, z, s, h=None):
    y = s * (skin(z, x) + .1)
    m.box(CHROME, x - 2.9, y - .2 * s, z - .55, x + 2.9, y + .95 * s, z + .55, .35)


def trim(m, skin, spans, z, tall=1.1, paint=CHROME):
    """Strips along the body sides. Old cars have usually lost a few of them."""
    for s in (-1, 1):
        for n, (a, b) in enumerate(spans):
            if (n + s) % 5 == 4:
                continue
            steps = max(1, round((b - a) / 12))
            row = [a + (b - a) * k / steps for k in range(steps + 1)]
            line = lambda dz, out: [(x, s * (skin(z, x) + out), z + dz) for x in row]
            m.grid(paint, [line(-tall / 2, .0), line(-tall * .4, .45), line(tall * .4, .45), line(tall / 2, .0)], lambda q: (q[0], 0, z))


def wipers(m, c, base):
    x0, _, x1, _, w0, w1 = c.house
    for y in (-w0 * .45, w0 * .2):
        a, b = (x0 - .2, y, base(x0) + .6), (mix(x0, x1, .34) + .6, y + 13, mix(base(x0), c.roof - 2, .34) + .6)
        m.tube(DARK, [a, b], .28, 5)


def plate(m, x, z, y=0.0):
    way = 1 if x > 0 else -1
    m.box(WHITE, x - way * .3, y - 6, z - 3, x + way * .35, y + 6, z + 3, .12)
    m.box("dea_paint_blue", x, y - 4.4, z - 1.3, x + way * .45, y + 4.4, z + 1.1, .08)


def pipe(m, x, y):
    m.tube(RUSTY, [(x + 40, y, 8.0), (x + 12, y, 7.0), (x - 1.5, y + .6, 6.4)], 1.15, 8, False)
    m.tube(RUSTY, [(x + 46, y, 8.4), (x + 28, y, 8.4)], 3.4, 10)


# --- The cars -----------------------------------------------------------------------------

def sedan(look):
    """A long four-door from the days of cheap petrol."""
    c = Car(206, 76, 9.0, 24.0, [(103, 32.5), (84, 34.6), (36, 37.2), (31, 38), (-58, 38.4), (-64, 37.6), (-103, 35.6)], 16.4, (64, -54), 13.0,
            (33, -66, 9, -44, 34.6, 28.0), 54.5, [(24, 5, -10.4, -10.4), (-12.6, -12.6, -47, -36)])
    m = Mesh(Picture(c.long))
    skin, _ = shell(m, c)
    marks(m, c, [(28, 11, 28, 37), (-11.5, 11, -11.5, 53), (28, 11, -36, 11), (-48, 37, -44, 28), (-44, 28, -36, 20), (-73, 27, -73, 32), (-73, 32, -67, 32), (-67, 32, -67, 27), (-67, 27, -73, 27)],
          [*lid(37, 100, 31), *lid(-100, -66, 30)])
    glasshouse(m, c, CHROME, VINYL if look.vinyl else BODY, look.glass)
    half = c.long / 2
    grille(m, half + .1, 17, 20.5, 30.5, 9, True)
    for s in (-1, 1):
        for n, y in enumerate((21.6, 29.4)):
            lamp(m, half - .4 - n * .8, s * y, 26.6, 6.6, 4.6, LENS if (s, n) != look.blind else DARK)
        lamp(m, half - .9, s * 27.5, 21.2, 12, 2.0, AMBER)
        lamp(m, -half + .2, s * 26, 28, 13, 5.2, RED)
        lamp(m, -half + .2, s * 16, 28, 4.6, 5.2, LENS)
        mirror(m, (22, s * 34.6, 38.6), s)
        for x in (-5.5, -40):
            handle(m, skin, x, 31, s)
    bumper(m, half + .6, 36.2, 16.4, tilt=look.droop)
    bumper(m, -half - .6, 36.2, 17.0)
    trim(m, skin, [(half - 14, half - 22), (46, 30), (28, -10), (-13, -36), (-72, -half + 6)] if False else [(82, 97), (28, 45), (-10, 26), (-35, -13), (-96, -73)], 24.2)
    trim(m, skin, [(-36, 46)], 10.4, 1.8, STEEL)
    wipers(m, c, lambda x: along(c.top, x))
    plate(m, -half - .4, 22.4)
    m.tube(CHROME, [(70, -33, 36), (69, -33.4, 52), (66, -33.8, 66)], .16, 5)
    pipe(m, -half + 2, -22)
    for wx in c.wheels:
        for s in (-1, 1):
            wheel(m, wx, s * 32.6, 13, cap=look.caps, flat=(wx > 0, s) in look.flats)
    if look.sign:
        m.box(WHITE, -8, -11, 55.6, -3, 11, 63, .8)
        m.box("dea_paint_maroon", -8.3, -9.4, 57.4, -2.7, 9.4, 61.4, .2)
    if look.beacon:
        m.lathe(AMBER, (-14, 0, 55.4), [(0, 4), (3.4, 3.7), (5, 2.4), (5.6, 0)], 14, "z")
    return m


def wagon(look):
    """The family car, with most of a sofa's worth of room in the back and plastic wood down the sides."""
    c = Car(208, 77, 9.0, 24.5, [(104, 32), (86, 34.4), (38, 37.4), (33, 38), (-98, 38.4), (-104, 37)], 16.4, (65, -54), 13.0,
            (35, -101, 11, -90, 34.8, 29.4), 56.5, [(26, 7, -8.4, -8.4), (-10.6, -10.6, -43, -43), (-45.6, -45.6, -92, -86)])
    m = Mesh(Picture(c.long))
    skin, _ = shell(m, c)
    marks(m, c, [(30, 11, 30, 37), (-9.5, 11, -9.5, 54), (30, 11, -36, 11), (-46, 37, -43, 28), (-43, 28, -36, 20)], lid(40, 101, 31))
    glasshouse(m, c, CHROME, BODY, look.glass)
    half = c.long / 2
    grille(m, half + .1, 24, 21, 30, 6)
    for s in (-1, 1):
        round_lamp(m, half - .2, s * 30.4, 26, 3.6, LENS if s != look.blind[0] else DARK)
        lamp(m, half - .6, s * 30.4, 19.6, 7, 1.7, AMBER)
        lamp(m, -half + .1, s * 33, 29, 4.4, 10, RED)
        mirror(m, (24, s * 34.8, 38.6), s)
        for x in (-3.5, -36):
            handle(m, skin, x, 33.5, s)
        m.tube(CHROME, [(-4, s * 25.5, 57), (-6, s * 25.5, 59.4), (-80, s * 25.5, 59.4), (-82, s * 25.5, 57)], .6, 6)
    for x in (-22, -48, -74):
        m.tube(CHROME, [(x, -25.5, 59.4), (x, 25.5, 59.4)], .5, 6)
    if look.load:  # things tied to the roof: planks and a rolled-up rug
        for k in range(4):
            m.box(WOOD, -92 + 4 * k, -18 + 7.4 * k, 60 + (k % 2) * .4, 20 + 5 * k, -11.6 + 7.4 * k, 61.7 + (k % 2) * .4, .2)
        m.tube("t7_cloth_carpet_backing", [(-78, 16, 63.6), (-6, 14, 63.6)], 4.4, 12)
    bumper(m, half + .6, 36.6, 16.4, tilt=look.droop)
    bumper(m, -half - .6, 36.6, 17.0)
    for z in (15.6, 35.4):
        trim(m, skin, [(-34, 44), (-97, -74), (84, 98)] if z < 20 else [(-97, 98)], z, .9)
    wipers(m, c, lambda x: along(c.top, x))
    plate(m, -half - .4, 23)
    pipe(m, -half + 2, 24)
    for wx in c.wheels:
        for s in (-1, 1):
            wheel(m, wx, s * 33, 13, cap=look.caps, flat=(wx > 0, s) in look.flats)
    return m


def hatch(look):
    """A little two-door that was cheap when it was new."""
    c = Car(164, 66, 8.0, 22.0, [(82, 29.5), (68, 31.5), (32, 35.6), (27, 36.4), (-66, 37.4), (-82, 36)], 14.2, (52, -46), 11.4,
            (29, -78, 8, -56, 30.4, 24.6), 52, [(21, 5, -18.4, -18.4), (-20.6, -20.6, -57, -47)])
    m = Mesh(Picture(c.long + 24))
    m.picture.half = c.long / 2
    skin, _ = shell(m, c, end=3.4)
    marks(m, c, [(25, 10, 25, 36), (-19.5, 10, -19.5, 50), (25, 10, -19.5, 10), (-66, 28, -61, 28), (-61, 28, -61, 33), (-61, 33, -66, 33), (-66, 33, -66, 28)], lid(34, 79, 26))
    glasshouse(m, c, RUBBER, BODY, look.glass, r=3.8)
    half = c.long / 2
    grille(m, half + .1, 15, 21, 27.4, 6, paint=DARK)
    for s in (-1, 1):
        lamp(m, half - .3, s * 21.6, 24.2, 9.4, 5.6, LENS if s != look.blind[0] else DARK, DARK)
        lamp(m, half - .9, s * 28.4, 24.2, 2.6, 5.6, AMBER, DARK)
        lamp(m, -half + .1, s * 24.6, 28, 9, 6.4, RED, DARK)
        mirror(m, (19, s * 30.4, 37), s, DARK)
        handle(m, skin, -13, 29.6, s)
    bumper(m, half + .5, 31.4, 15.4, 5.4, 3.2, RUBBER, look.droop, guards=False)
    bumper(m, -half - .5, 31.4, 16, 5.4, 3.2, RUBBER, guards=False)
    trim(m, skin, [(-30, 36), (-74, -62), (67, 76)], 22, 1.8, RUBBER)
    wipers(m, c, lambda x: along(c.top, x))
    plate(m, -half - .4, 22)
    pipe(m, -half + 1, -18)
    for wx in c.wheels:
        for s in (-1, 1):
            wheel(m, wx, s * 28.4, 11.4, 11.4, 6.2, cap=look.caps, flat=(wx > 0, s) in look.flats)
    return m


def coupe(look):
    """A low, wide two-door with a long nose, shutters over the back window and lights that hide behind the grille."""
    c = Car(210, 78, 8.6, 23.0, [(105, 30.5), (88, 33.0), (30, 36.4), (24, 37.2), (-64, 37.8), (-72, 37.0), (-105, 34.0)], 16.6, (66, -56), 13.2,
            (24, -84, -3, -46, 34.6, 26.4), 51.5, [(15, -7, -31.4, -31.4), (-34, -34, -66, -45)])
    m = Mesh(Picture(c.long))
    skin, _ = shell(m, c)
    marks(m, c, [(21, 11, 21, 36), (-32.5, 11, -32.5, 50), (21, 11, -32.5, 11), (-78, 26, -78, 32), (-78, 32, -72, 32), (-72, 32, -72, 26), (-72, 26, -78, 26)], [*lid(32, 102, 30), *lid(-103, -86, 30)])
    glasshouse(m, c, DARK, BODY, look.glass, r=4.0, bow=2.0)
    half = c.long / 2
    grille(m, half + .1, 33, 20.6, 28.6, 6, paint=DARK)
    m.box("dea_paint_teal", 34, -9, 36.2, 76, 9, 39.4, 1.6)  # a scoop off something else
    m.box(DARK, 75.6, -7.4, 36.6, 76.4, 7.4, 38.8, .2)
    for s in (-1, 1):
        for y in (19, 28):
            lamp(m, half - .2, s * y, 24.4, 7.6, 5.0, DARK if (s, y) != (1, 28) else LENS, DARK)
        lamp(m, half - .8, s * 31, 17.8, 8, 1.8, AMBER, DARK)
        for n in range(3):  # three upright tail lights a side
            lamp(m, -half + .2, s * (14 + 7.6 * n), 27.4, 5.2, 7, RED, DARK)
        mirror(m, (12, s * 34.2, 38.2), s, DARK)
        handle(m, skin, -25, 31.4, s)
        m.tube(CHROME, [(-half + 9, s * 21, 8.4), (-half - 1.6, s * 21.4, 7.4)], 1.5, 8, False)
    for k in range(6):  # shutters on the back window
        t = (k + .5) / 6
        x, z, y = mix(-47, -82, t), mix(51.2, 38.6, t), mix(24, 30, t)
        m.box(DARK, x - 3.6, -y, z + .6, x + 2.4, y, z + 1.7, .2)
    bumper(m, half + .5, 36.6, 15.4, 4.6, 3.2, DARK, look.droop, guards=False)
    bumper(m, -half - .5, 36.6, 16.2, 4.6, 3.2, DARK, guards=False)
    trim(m, skin, [(-98, 97)], 29.8, .55, "dea_paint_teal")
    wipers(m, c, lambda x: along(c.top, x))
    plate(m, -half - .4, 20.4)
    for wx in c.wheels:
        for s in (-1, 1):
            wheel(m, wx, s * 33.4, 13.2, 13.2, 8.6, cap=look.caps, flat=(wx > 0, s) in look.flats)
    return m


def kart(look):
    """A bathtub with a mower engine. It has never been in a race it could stop in."""
    m, tub, white = Mesh(), "dea_paint_teal", "dea_plastic_white"
    ring = lambda a, b, z, lift=0.0: [(a * cos(2 * pi * k / 24) * (1 + .06 * cos(2 * pi * k / 24)), b * sin(2 * pi * k / 24), z + lift * max(0, -cos(2 * pi * k / 24)) ** 2) for k in range(25)]
    m.grid(tub, [ring(*r) for r in ((17, 8, 10), (24, 12, 12), (28.5, 14.6, 18), (30.4, 15.8, 26, 3), (31.4, 16.4, 30, 5))], (0, 0, 22))
    m.grid(white, [ring(*r) for r in ((31.4, 16.4, 30, 5), (33.2, 17.8, 30.6, 5), (33.2, 17.8, 31.8, 5), (30.6, 15.8, 32, 5))], lambda q: (q[0] * .95, q[1] * .9, 30.6))
    m.grid(white, [ring(*r) for r in ((30.6, 15.8, 32, 5), (28.4, 14, 29, 5), (27, 13, 22, 2), (22, 10, 14), (0.01, 0.01, 13))], (0, 0, 60), inward=True)  # the inside
    for s in (-1, 1):
        m.tube(STEEL, [(44, s * 9, 8.5), (-54, s * 11, 8.5)], 1.6, 8)
        for x, r in ((35, 7.6), (-33, 9.2)):
            wheel(m, x, s * 24, r, r, 5.6, cap=False, flat=False)
        m.tube(CHROME, [(-24, s * 15, 30), (-27, s * 15, 47), (-28, s * 9, 53), (-28, 0, 54)], 1.1, 8, False)
        m.tube(RUSTY, [(-46, s * 5, 26), (-54, s * 7, 27), (-61, s * 7.4, 33)], 1.7, 8)
        m.box("dea_vinyl", 43, s * 4 - 3, 6.6, 49, s * 4 + 3, 12.6, 1.2)  # bumpers cut from an old seat
    m.tube(STEEL, [(35, -21, 7.6), (35, 21, 7.6)], 1.2, 6)
    m.tube(STEEL, [(-33, -21, 9.2), (-33, 21, 9.2)], 1.4, 6)
    m.box("dea_vinyl", -20, -8.6, 13.6, -7, 8.6, 18.6, 1.6)
    m.box("dea_vinyl", -23.4, -8.6, 18, -19.4, 8.6, 36, 1.6)
    m.tube(STEEL, [(20, 0, 15), (7, 0, 33)], .9, 6)
    wheel_at = [(7 + 5.6 * sin(2 * pi * k / 14) * .55, 6.6 * cos(2 * pi * k / 14), 33.4 + 5.6 * sin(2 * pi * k / 14) * .84) for k in range(15)]
    m.tube(RUBBER, wheel_at, .8, 6, False)
    m.tube(CHROME, [wheel_at[0], (7, 0, 33.4), wheel_at[7]], .5, 5)
    m.box(DARK, -52, -8, 12, -38, 8, 22, .8)  # the engine
    m.lathe("dea_paint_orange", (-45, 0, 22), [(0, 8.4), (5, 8.2), (7.4, 6.4), (8, 0)], 18, "z")
    m.lathe(DARK, (-45, 0, 30), [(0, 4.6), (1.4, 4.4), (1.5, 0)], 14, "z")
    m.box(RUBBER, -46, -2.4, 31, -44, 2.4, 32.4, .4)
    m.box("dea_plastic_green", -40, 9, 14, -31, 15, 23, 1.2)  # a jug for a fuel tank
    m.lathe(LENS, (31, 0, 37), [(0, 0), (.4, 3.2)][::-1], 14, "x")
    m.lathe(CHROME, (24, 0, 37), [(7.2, 3.6), (4, 3.5), (0, 1.6), (-2, 1.4), (-2, 0)][::1], 14, "x", back=False)
    m.tube(STEEL, [(27, 0, 31), (27, 0, 35)], .8, 6)
    m.tube("dea_paint_red", [(-28, 12, 50), (-31, 15, 84)], .35, 5)  # a flag, so the cars can see you
    for off in (0, .15):
        m.grid("dea_paint_orange", [[(-30.6 - 4.6 * k, 14.6 + off + .9 * sin(k * 1.4), 83 - k * 1.4), (-30.2 - 4.6 * k, 14.6 + off + .9 * sin(k * 1.4), 75 + k * 1.4)] for k in range(4)], (-36, 0 if not off else 40, 79))
    return m


def pickup(look):
    """A farm truck. The bed is open, so there is room for rubbish in it."""
    c = Car(206, 78, 13.0, 32.0, [(103, 40), (88, 42), (46, 44.6), (41, 45), (-20, 45.4), (-22, 44), (-103, 44)], 17.6, (68, -56), 14.6,
            (42, -18, 24, -14, 34.6, 30.4), 72, [(35, 20, -11.5, -9.5)])
    m = Mesh(Picture(c.long, 74, 82))
    skin, _ = shell(m, c, (-100.5, -23, 24))
    marks(m, c, [(38, 15, 38, 44), (-11, 15, -11, 68), (38, 15, -11, 15), (-21, 14, -21, 44)], lid(48, 100, 32))
    glasshouse(m, c, RUBBER, BODY, look.glass, r=4, bow=1.6)
    half = c.long / 2
    grille(m, half + .1, 24.5, 26, 37, 5)
    for s in (-1, 1):
        round_lamp(m, half - .2, s * 31, 33.4, 3.7, LENS if s != look.blind[0] else DARK)
        lamp(m, half - .5, s * 31, 27.6, 6.4, 1.8, AMBER)
        lamp(m, -half + .1, s * 34.6, 33, 4, 9, RED)
        mirror(m, (31, s * 35, 47), s, big=True)
        handle(m, skin, -7, 39, s)
        m.box(DARK, 34, s * 33, 11, -14, s * 38.4, 13, .5)  # a step under the door
    bumper(m, half + .6, 37.6, 20.6, 6.4, 3.8, tilt=look.droop)
    bumper(m, -half - .6, 36, 19, 6, 5, STEEL, wrap=2.5, guards=False)
    trim(m, skin, [(-40, 48), (-98, -76), (88, 98)], 32, 1.2)
    wipers(m, c, lambda x: along(c.top, x))
    plate(m, -half - 1.6, 19, 14)
    pipe(m, -half + 4, -24)
    rng = random.Random(4)
    if look.load:
        for x, y in ((-84, 18), (-84, -14), (-60, 20)):  # old tires, a spare wheel and scrap wood
            m.lathe(RUBBER, (x, y, 28), [(-3.6, 8.4), (-3.9, 11), (-2.6, 13), (2.6, 13), (3.9, 11), (3.6, 8.4), (-3.6, 8.4)], 18, "z")
        for k in range(6):
            y = -22 + 6.2 * k
            m.box(WOOD, -97 + rng.uniform(0, 8), y, 26 + k % 3 * 3 + 8, -28 + rng.uniform(-9, 0), y + 5.4, 27.6 + k % 3 * 3 + 8, .2)
    for wx in c.wheels:
        for s in (-1, 1):
            wheel(m, wx, s * 33.4, 14.6, 14.6, 8.4, cap=look.caps, flat=(wx > 0, s) in look.flats)
    return m


def van(look):
    """A panel van, the sort bands and plumbers live in."""
    c = Car(190, 78, 12.0, 34.0, [(95, 41), (88, 43.4), (70, 47.6), (66, 48), (-92, 48.4), (-95, 47.6)], 16.4, (60, -54), 13.4,
            (69, -93.5, 47, -89, 36.2, 32.4), 81, [(61, 44, 25, 25), (22, 22, -30, -30), (-33, -33, -86, -84)])
    m = Mesh(Picture(c.long, 84, 82))
    skin, _ = shell(m, c)
    marks(m, c, [(43, 14, 43, 47), (23.6, 14, 23.6, 74), (43, 14, 23.6, 14), (22, 16, -31.5, 16), (-31.5, 16, -31.5, 76), (22, 76, -31.5, 76)], lid(72, 92, 30))
    glasshouse(m, c, RUBBER, BODY, look.glass, r=5, bow=3)
    half = c.long / 2
    grille(m, half + .1, 22, 28, 37.6, 6)
    for s in (-1, 1):
        round_lamp(m, half - .2, s * 29.6, 33, 3.6, LENS if s != look.blind[0] else DARK)
        lamp(m, half - .5, s * 29.6, 26.4, 6.4, 1.8, AMBER)
        lamp(m, -half + .1, s * 34, 37, 3.8, 11, RED)
        mirror(m, (52, s * 36.6, 50), s, big=True)
        handle(m, skin, 30, 41, s)
    m.box(CHROME, -half - .8, -1, 38, -half, 1, 46, .3)
    bumper(m, half + .6, 37.6, 19, 6, 3.6, tilt=look.droop)
    bumper(m, -half - .6, 37.6, 19, 6, 3.6)
    for x in (-70, -20):  # a ladder on the roof rack
        m.tube(STEEL, [(x, -30, 81), (x, -30, 86), (x, 30, 86), (x, 30, 81)], .7, 6)
    if look.load:
        for y in (-10, 4):
            m.box("t7_metal_bare_iron_matte", -92, y, 86.6, 34, y + 1.4, 89.6, .3)
        for k in range(11):
            m.tube("t7_metal_bare_iron_matte", [(-87 + 11.6 * k, -9, 88), (-87 + 11.6 * k, 4.6, 88)], .55, 6)
    wipers(m, c, lambda x: along(c.top, x))
    plate(m, -half - .4, 27, -18)
    pipe(m, -half + 2, -22)
    for wx in c.wheels:
        for s in (-1, 1):
            wheel(m, wx, s * 33.4, 13.4, 13.4, 8, cap=look.caps, flat=(wx > 0, s) in look.flats)
    return m


def crushed(m, seed, low=.50, wheels=False):
    """Flatten a car the way a scrapyard does."""
    rng = random.Random(seed)
    waves = [(rng.uniform(.03, .11), rng.uniform(-.08, .08), rng.uniform(0, 6), rng.uniform(.8, 2.2)) for _ in range(5)]

    def press(p):
        x, y, z = p
        lump = sum(k * sin(a * x + b * y + t) for a, b, t, k in waves)
        z = z * low if z < 26 else 26 * low + (z - 26) * (low * .42) + lump * min(1, (z - 26) / 14)
        return x + lump * .5, y * (1 + .035 * sin(x * .06 + seed)) + lump * .4, max(0.0, z)
    if not wheels:
        m.tris = [t for t in m.tris if t[0] not in (RUBBER, CHROME, LENS, STEEL)]
    m.moved(press)
    return m


# --- Things to live in and float in -------------------------------------------------------

def slab_body(m, outline, w, r=5.0, view_paint=BODY, skip=None, steps=4):
    """A side outline of (x, z) points pulled across to both sides, with the edges rounded off."""
    n = len(outline)
    middle = tuple(sum(p[k] for p in outline) / n for k in (0, 1))

    def inset(by):
        """The outline moved in by some inches."""
        out = []
        for k in range(n):
            a, b, c = outline[k - 1], outline[k], outline[(k + 1) % n]
            normals = []
            for p, q in ((a, b), (b, c)):
                dx, dz = q[0] - p[0], q[1] - p[1]
                size = hypot(dx, dz)
                nx, nz = dz / size, -dx / size
                if nx * (p[0] - middle[0]) + nz * (p[1] - middle[1]) < 0:
                    nx, nz = -nx, -nz
                normals.append((nx, nz))
            nx, nz = normals[0][0] + normals[1][0], normals[0][1] + normals[1][1]
            k2 = 2 / max(nx * nx + nz * nz, .5)
            out.append((b[0] - nx * by * k2 / 2 * 1.0, b[1] - nz * by * k2 / 2 * 1.0))
        return out
    rows = []
    for k in range(steps + 1):
        t = pi / 2 * k / steps
        ring = inset(r * (1 - sin(t)))
        rows.append(([*ring, ring[0]], w - r + r * cos(t)))
    core = (middle[0], 0, middle[1])
    full = [[(x, y, z) for x, z in ring] for ring, y in rows] + [[(x, -y, z) for x, z in ring] for ring, y in rows[::-1]]
    m.grid(view_paint, full, core)
    return [(x, z) for x, z in inset(r)], w


def flat_side(m, ring, w, holes=(), paint=BODY):
    """Fill the two flat sides of a slab_body. holes are (side, x0, z0, x1, z1) left open."""
    xs, zs = [p[0] for p in ring], [p[1] for p in ring]
    n = len(ring)

    def edge(x, up):
        hits = []
        for k in range(n):
            (ax, az), (bx, bz) = ring[k], ring[(k + 1) % n]
            if min(ax, bx) - 1e-6 <= x <= max(ax, bx) + 1e-6:
                hits += [az, bz] if abs(bx - ax) < 1e-6 else [az + (bz - az) * (x - ax) / (bx - ax)]
        return max(hits) if up else min(hits)
    for s in (-1, 1):
        mine = [h[1:] for h in holes if h[0] == s]
        cuts = sorted({round(x, 4) for x in xs} | {v for h in mine for v in (h[0], h[2])} | {min(xs) + (max(xs) - min(xs)) * k / 14 for k in range(15)})
        for a, b in zip(cuts, cuts[1:]):
            if b - a < .01:
                continue
            here = sorted((h[1], h[3]) for h in mine if h[0] <= (a + b) / 2 <= h[2])
            lo = [(a, edge(a + 1e-4, False)), (b, edge(b - 1e-4, False))]
            for z0, z1 in here:
                m.grid(paint, [[(a, s * w, lo[0][1]), (b, s * w, lo[1][1])], [(a, s * w, z0), (b, s * w, z0)]], (0, 0, 50), "side")
                m.group -= 1
                lo = [(a, z1), (b, z1)]
            m.grid(paint, [[(a, s * w, lo[0][1]), (b, s * w, lo[1][1])], [(a, s * w, edge(a + 1e-4, True)), (b, s * w, edge(b - 1e-4, True))]], (0, 0, 50), "side")
            m.group -= 1
    m.group += 1


def flat_pane(m, s, w, x0, z0, x1, z1, frame=CHROME, glass=GLASS, edge=1.4):
    """A square window on the side of a van or trailer."""
    if glass == GLASS:
        m.panes.append((s, w, x0, z0, x1, z1))
    pane(m, [(x0, s * w, z0), (x1, s * w, z0)], [(x0, s * w, z1), (x1, s * w, z1)], (0, 0, (z0 + z1) / 2), frame, glass, edge, .7, -.25)


def camper(look):
    """A small round-ended travel trailer, up on blocks and going nowhere. The hitch is at the front."""
    half, w = 84, 42
    line = [(-half, 24), (-half, 62), (-half + 6, 80), (-half + 22, 92), (-half + 48, 96), (half - 46, 96), (half - 20, 91), (half - 4, 76), (half, 58), (half, 30), (half - 8, 22), (-half + 8, 22)]
    m = Mesh(Picture(2 * half + 46, 100, 90))
    m.picture.half = half
    m.marks = dict(sill=20, belt=96, arches=[0, 0, -99, 1], side=[(-15, 24, -15, 87), (15, 24, 15, 87)], top=[(x, -40, x, 40) for x in (-40, 0, 40)])
    ring, y = slab_body(m, line, w, 6)
    flat_side(m, ring, w)
    for s in (-1, 1):
        if s > 0:
            m.box(BODY, -14, w - .4, 24, 14, w + 1.0, 86, .5)
            flat_pane(m, s, w + 1.0, -8, 62, 8, 78)
            m.box(CHROME, 9.5, w + 1, 52, 12, w + 2.4, 57, .4)
        for x0, x1 in ((-70, -34), (26, 62)) if s > 0 else ((-68, -34), (-14, 22), (36, 64)):
            flat_pane(m, s, w, x0, 58, x1, 78, glass=look.glass(f"side{x0}"))
        m.box(STEEL, -20, s * (w - 9), 19, 20, s * (w + .8), 31, 2)
        for x in (-9.5, 9.5):
            wheel(m, x + (2 if x > 0 else -2), s * (w - 5), 12, 12, 6.4, cap=False, flat=x < 0)
    pane(m, [(half - .1, y_, 59) for y_ in (-26, 0, 26)], [(half - 3.7, y_, 75) for y_ in (-26, 0, 26)], (0, 0, 60), CHROME, look.glass("front"), 1.4, .9, -.3)
    m.box(WHITE, -20, -12, 95, 6, 12, 103, 2)
    m.tube(STEEL, [(half - 12, -26, 19), (half + 34, -2, 17)], 2, 6)
    m.tube(STEEL, [(half - 12, 26, 19), (half + 34, 2, 17)], 2, 6)
    m.box(DARK, half + 30, -3, 15, half + 42, 3, 20, 1)
    for y_ in (-7.4, 7.4):
        m.lathe(WHITE, (half + 12, y_, 20), [(0, 5), (2, 6.6), (18, 6.6), (22, 4.4), (24, 2), (24, 0)], 14, "z")
    m.wide, m.line, m.axles, m.tread = w, line, (-11.5, 11.5), 12
    m.blocks = [(half - 14, 30), (half - 14, -30), (-half + 14, 30), (-half + 14, -30)]
    for x, y_ in m.blocks:  # standing on blocks
        for k in range(2):
            m.box("t7_concrete_bare_weathered_01", x - 8, y_ - 4, k * 8, x + 8, y_ + 4, k * 8 + 7.7, .4)
        m.box(WOOD, x - 9, y_ - 5, 16, x + 9, y_ + 5, 22, .3)
    m.box(STEEL, -12, w + 1, 0, 12, w + 15, 9, 1)
    return m


def rv(look):
    """A long flat-nosed motorhome. With look.hatch it has a serving window on its right and a kitchen behind it."""
    half, w = 162, 47
    line = [(-half, 22), (-half, 96), (-half + 3, 106), (-half + 12, 111), (half - 40, 111), (half - 22, 107), (half - 9, 92), (half - 2, 62), (half, 50), (half, 24), (half - 5, 18), (-half + 5, 18)]
    m = Mesh(Picture(2 * half, 116, 100))
    m.marks = dict(sill=18, belt=111, arches=[104, -78, 14, 20], side=[(-108, 24, -108, 46), (-108, 46, -92, 46), (-92, 24, -92, 46), (20, 24, 20, 44), (48, 24, 48, 44), (20, 44, 48, 44)], top=[(x, -46, x, 46) for x in (-120, -60, 0, 60)])
    ring, _ = slab_body(m, line, w, 7)
    hole = m.hole = (-1, -72, 54, 36, 94)
    m.wide, m.line, m.axles, m.tread = w, line, (104, -78), 15.5
    flat_side(m, ring, w, [hole] if look.hatch else [])
    core = lambda q: (max(min(q[0], half - 40), 40 - half), 0, 60)
    # Two big panes of windscreen, wrapping back a little
    slope = lambda z: half - 2 - (z - 62) * 7 / 30 + .5
    for a, b in ((-38, -2), (2, 38)):
        pane(m, [(slope(62), y, 62) for y in (a, (a + b) / 2, b)], [(slope(90), y, 90) for y in (a, (a + b) / 2, b)], (0, 0, 70), RUBBER, look.glass("front"), 1.3, .8, -.2)
    for s in (-1, 1):
        flat_pane(m, s, w, 112, 60, 142, 88, RUBBER)
        rows = ((-146, -112), (-98, -84), (52, 92)) if look.hatch and s < 0 else ((-146, -112), (-92, -40), (-22, 14), (60, 96))
        for x0, x1 in rows:
            flat_pane(m, s, w, x0, 62, x1, 88, glass=look.glass(f"{s}{x0}"))
        round_lamp(m, half + .2, s * 31, 34, 4.2, LENS if s != look.blind[0] else DARK)
        lamp(m, half + .3, s * 31, 26.6, 7, 2, AMBER)
        lamp(m, -half - .1, s * 37, 40, 4.4, 14, RED)
        m.tube(STEEL, [(134, s * w, 62), (142, s * (w + 9), 64), (142, s * (w + 9), 80), (134, s * w, 82)], .8, 6)
        m.box(DARK, 139, s * (w + 5.5), 64, 141.6, s * (w + 12.5), 80, .8)
        for wx in (104, -78):
            arc = [(wx + 19 * cos(pi * k / 12), 14 + 19 * sin(pi * k / 12)) for k in range(13)]
            m.grid(DARK, [[(x, s * (w + .15), z) for x, z in arc], [(wx, s * (w + .15), 14)] * 13], (0, 0, 14))
            m.grid(CHROME, [[(wx + r * cos(pi * k / 12), s * (w + d), 14 + r * sin(pi * k / 12)) for k in range(13)] for r, d in ((19, .1), (19.4, 1.1), (21, 1.1), (21.4, .1))], (0, 0, 14))
            wheel(m, wx, s * (w - 3.4), 15.5, 15.5, 8.6, cap=look.caps, flat=(wx > 0, s) in look.flats)
    if look.hatch:
        _, x0, z0, x1, z1 = hole
        back, y = -w + 44, -w
        steel, tile = "t7_metal_bare_chrome_brushed", "dea_paint_cream"
        m.grid(tile, [[(x0, back, z0 - 14), (x1, back, z0 - 14)], [(x0, back, z1), (x1, back, z1)]], (0, 99, 70))
        for x, c in ((x0, x0 - 50), (x1, x1 + 50)):
            m.grid(tile, [[(x, y, z0 - 14), (x, back, z0 - 14)], [(x, y, z1), (x, back, z1)]], (c, -20, 70))
        m.grid(LENS, [[(x0, y, z1), (x0, back, z1)], [(x1, y, z1), (x1, back, z1)]], (0, -20, 200))
        m.grid(steel, [[(x0, y, z0 - 14), (x0, back, z0 - 14)], [(x1, y, z0 - 14), (x1, back, z0 - 14)]], (0, -20, -50))
        m.box(steel, x0 + 1, back - 20, z0 - 14, x1 - 1, back - 1, z0 - 2, 1)       # the worktop along the back
        m.box(DARK, x0 + 8, back - 18, z0 - 2, x0 + 40, back - 3, z0 + 1, .5)       # a flat grill
        m.box(steel, x0 + 5, back - 21, z1 - 12, x0 + 44, back - 1, z1 - 1, 2)      # and its hood
        m.box(STEEL, x1 - 34, back - 17, z0 - 2, x1 - 16, back - 3, z0 + 8, 1)      # a deep fryer
        for z in (z0 + 14, z0 + 25):
            m.box(WOOD, x0 + 50, back - 9, z, x1 - 4, back, z + 1.2, .2)
        m.box(steel, x0 - 4, y - 13, z0 - 2.4, x1 + 4, y + 6, z0 - .4, .5)          # the counter you lean on
        for x in (x0 + 6, x1 - 6):
            m.tube(STEEL, [(x, y - 11, z0 - 2.4), (x, y - .2, z0 - 15)], .7, 6)
        for a, b in (((x0 - 2, z0 - .4), (x0, z1 + 2)), ((x1, z0 - .4), (x1 + 2, z1 + 2)), ((x0 - 2, z1), (x1 + 2, z1 + 2))):
            m.box(CHROME, a[0], y - .9, a[1], b[0], y + .4, b[1], .3)
        lean = radians(20)  # the flap that covers it at night, swung up out of the way
        long = z1 - z0
        up = [(y - .6, z1 + 2), (y - .6 - long * cos(lean), z1 + 2 + long * sin(lean))]
        m.grid(WHITE, [[(x, *up[0]) for x in (x0, x1)], [(x, *up[1]) for x in (x0, x1)]], (0, -60, 200))
        shut = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]  # its paint matches the wall it was cut from
        m.quad(BODY, (x0, up[1][0], up[1][1] + 1.4), (x1, up[1][0], up[1][1] + 1.4), (x1, up[0][0], up[0][1] + 1.4), (x0, up[0][0], up[0][1] + 1.4), uv=m.picture.place(shut, None, "side"))
        m.tube(STEEL, [(x0, up[1][0], up[1][1] + .7), (x1, up[1][0], up[1][1] + .7)], 1, 6)
        for x in (x0 + 3, x1 - 3):
            m.tube(STEEL, [(x, y - .6, z0 + 22), (x, up[1][0] + 4, up[1][1] - 1)], .6, 6)
    door = 28 if not look.hatch else -128  # a door on the other side, with a step
    s = 1
    m.box(BODY, door, w - .4, 22, door + 27, w + 1.1, 96, .6)
    flat_pane(m, s, w + 1.1, door + 5, 66, door + 22, 84, RUBBER)
    m.box(CHROME, door + 22, w + 1, 54, door + 25, w + 2.6, 60, .4)
    m.box(STEEL, door + 2, w - 2, 9, door + 25, w + 11, 12, .5)
    # On the roof: two cooling units, a vent and a rack, and a ladder up the back
    for x, long in ((58, 34), (-46, 30)):
        m.box(WHITE, x, -14, 110.4, x + long, 14, 121, 3)
        m.box(DARK, x + long - 1, -10, 113, x + long + .4, 10, 118.6, .3)
    m.box(WHITE, -100, 8, 110.4, -84, 24, 114.5, 1.5)
    for y in (-34, 34):
        m.tube(CHROME, [(-150, y, 110), (-150, y, 116), (-104, y, 116), (-104, y, 110)], .7, 6)
    for y in (-28, -14):
        m.tube(CHROME, [(-half - .5, y, 26), (-half - 4, y, 28), (-half - 4, y, 110), (-half + 4, y, 117), (-half + 14, y, 112)], .7, 6)
    for k in range(7):
        m.tube(CHROME, [(-half - 4, -28, 34 + 11 * k), (-half - 4, -14, 34 + 11 * k)], .6, 6)
    m.lathe(RUBBER, (-half - 4, 16, 52), [(-4, 8), (-4.4, 11), (-3, 14.5), (3, 14.5), (4.4, 11), (4, 8)], 20, "x")
    m.lathe(STEEL, (-half - 4, 16, 52), [(-3, 9), (-3.4, 5), (-3.4, 0)], 14, "x", back=True)
    grille(m, half + .3, 22, 27, 41, 7)
    bumper(m, half + 1.6, w - .6, 17, 8, 4.2, tilt=look.droop, wrap=16)
    bumper(m, -half - 1.6, w - .6, 19, 7, 4, wrap=8, guards=False)
    plate(m, -half - .5, 30, 26)
    pipe(m, -half + 4, -26)
    m.grid(DARK, [[(-half + 8, -w + 6, 17.6), (-half + 8, w - 6, 17.6)], [(half - 8, -w + 6, 17.6), (half - 8, w - 6, 17.6)]], (0, 0, 90))
    return m


def boat(look):
    """A small runabout with the motor tipped up. look.trailer puts it on wheels."""
    m = Mesh(Picture(188, 60, 84))
    m.marks = dict(sill=0, belt=60, arches=[0, 0, -99, 1], side=[], top=[])
    up = 20 if look.trailer else 3
    half, w = 92, 37
    n = 18
    keel = lambda t: up + 1 + (26 * ((t - .62) / .38) ** 2.2 if t > .62 else 0)
    beam = lambda t: w * (.90 + .10 * min(1, t * 3)) * (1 - max(0, (t - .42) / .58) ** 2.3) + .4
    gun = lambda t: up + 29 + 7 * max(0, t - .3) ** 1.4
    rows = []
    for k in range(n + 1):
        t = k / n
        x, b, z0, z1 = -half + 2 * half * t, beam(t), keel(t), gun(t)
        chine = min(z1 - 4, z0 + 7 + 9 * max(0, t - .5))
        half_row = [(x, 0, z0), (x, b * .45, mix(z0, chine, .55)), (x, b * .80, chine), (x, b * .93, mix(chine, z1, .45)), (x, b, z1 - 1.5), (x, b + .6, z1), (x, b - 1.8, z1 + .8)]
        rows.append([(p[0], -p[1], p[2]) for p in half_row[:0:-1]] + half_row)
    m.grid(BODY, rows, lambda q: (q[0], 0, up + 24), "side")
    row = rows[0]
    m.grid(BODY, [[between(row[k], row[-1 - k], t / 6) for t in range(7)] for k in range(len(row) // 2 + 1)], (0, 0, up + 14), "back")
    top = lambda t, y: gun(t) + .8 + 2.2 * max(0, 1 - (y / max(beam(t), 1)) ** 2)
    deck = [[(-half + 2 * half * t, (beam(t) - 1.8) * s, top(t, (beam(t) - 1.8) * s)) for s in (-1, -.6, -.2, .2, .6, 1)] for t in (.60, .68, .76, .84, .92, .97, 1)]
    m.grid(BODY, deck, (0, 0, 0), "top")
    well = up + 11  # the open part you sit in
    cock = [(-half + 2 * half * t, beam(t) - 2.4, gun(t) + .8) for t in (0, .1, .2, .3, .4, .5, .6)]
    for s in (-1, 1):
        m.grid(WHITE, [[(x, s * y, z) for x, y, z in cock], [(x, s * (y - 3), well) for x, y, _ in cock]], lambda q: (q[0], q[1] * 3, q[2]))
    m.grid(WOOD, [[(x, -y + 3, well) for x, y, _ in cock], [(x, y - 3, well) for x, y, _ in cock]], (0, 0, -90))
    x = cock[-1][0]
    m.grid(WHITE, [[(x, -cock[-1][1] + 3, well), (x, cock[-1][1] - 3, well)], [(x, -cock[-1][1], cock[-1][2] + 1), (x, cock[-1][1], cock[-1][2] + 1)]], (200, 0, 40))
    m.grid(WHITE, [[(-half + .5, -w * .8, well), (-half + .5, w * .8, well)], [(-half + .5, -w * .86, gun(0)), (-half + .5, w * .86, gun(0))]], (-300, 0, 40))
    for a in (-62, -22):  # bench seats
        m.box("dea_paint_red", a, -30, well + 6, a + 17, 30, well + 10.5, 1.6)
        m.box("dea_paint_red", a - 3, -30, well + 9, a + 2, 30, well + 24, 1.6)
        m.box(WHITE, a + 1, -28, well, a + 15, 28, well + 6, .4)
    z = gun(.62) + 2
    for core in (-60, 90):  # the windscreen, from outside and from the driver's seat
        pane(m, [(14, y, z + .8 * (1 - abs(y) / 30)) for y in (-29, -12, 0, 12, 29)], [(7, y * .92, z + 13) for y in (-29, -12, 0, 12, 29)], (core, 0, z), CHROME, "t7_glass_dirty_streaks_02", .8, .2, .1)
    m.lathe(DARK, (3, 14, z + 1), [(-.5, 6.6), (.5, 6.6), (.5, 5.8), (-.5, 5.8), (-.5, 6.6)], 16, "x")
    # The outboard motor, tipped up out of the water
    first = len(m.tris)
    m.box(WHITE, -half - 15, -6.5, up + 30, -half - 1, 6.5, up + 47, 3)
    m.box("dea_paint_blue", -half - 15.3, -6.7, up + 34, -half - .7, 6.7, up + 37, .8)
    m.box(STEEL, -half - 11, -3, up + 4, -half - 5, 3, up + 31, 1)
    m.box(STEEL, -half - 17, -1, up + 1, -half - 3, 1, up + 6, .5)
    m.tube(STEEL, [(-half - 17, 0, up + 1), (-half - 2, 0, up + 1)], 2.4, 8)
    for k in range(3):
        t = 2 * pi * k / 3
        m.box(STEEL, -half - 19, 5 * cos(t) - 2, up + 1 + 5 * sin(t) - 2, -half - 18, 5 * cos(t) + 2, up + 1 + 5 * sin(t) + 2, .4)
    lean = radians(38)
    px, pz = -half - 1, up + 30
    m.moved(lambda p: (px + (p[0] - px) * cos(lean) + (p[2] - pz) * sin(lean), p[1], pz - (p[0] - px) * sin(lean) + (p[2] - pz) * cos(lean)), first)
    if look.trailer:
        for s in (-1, 1):
            m.tube(RUSTY, [(-half + 14, s * 20, 15), (30, s * 20, 15), (half + 6, s * 1.5, 14)], 1.8, 6)
            wheel(m, -22, s * 35, 11, 11, 6, cap=False, flat=(True, s) in look.flats)
            m.grid(STEEL, [[(-22 + r * cos(pi * k / 10), s * y, 11 + r * sin(pi * k / 10)) for k in range(11)] for r, y in ((13.5, 31), (13.5, 39.5), (12.6, 39.7))], (-22, s * 35, 0))
            for x in (-60, 10):
                m.box(WOOD, x - 14, s * 17, 17, x + 14, s * 21, up + 6, .4)
        for x in (-half + 16, -22, 26):
            m.tube(RUSTY, [(x, -33 if x == -22 else -20, 14), (x, 33 if x == -22 else 20, 14)], 1.6, 6)
        m.tube(RUSTY, [(half + 6, 0, 14), (half + 30, 0, 14)], 2, 6)
        m.tube(RUSTY, [(half + 22, 4, 0), (half + 22, 4, 26)], 1.2, 6)
    else:
        for x in (-50, 20):  # sitting on two logs
            m.tube("t7_wood_worn_darker_brown", [(x, -34, 3.4), (x, 34, 3.4)], 3.4, 9)
    return m


def mattress(look):
    """An old mattress that has given up in the middle."""
    long, wide, thick, nx, ny = 75, look.wide, 8.0, 16, 10
    m = Mesh()
    rng = random.Random(look.seed)
    a, b = rng.uniform(.8, 1.4), rng.uniform(0, 6)

    def skin(u, v, top):
        x, y = (u - .5) * long, (v - .5) * wide
        edge = min(1, min(u, 1 - u) * long / 4) * min(1, min(v, 1 - v) * wide / 4)
        sag = look.sag * sin(pi * u) * sin(pi * v) + .5 * sin(u * 9 * a + b) * edge
        return (x, y, (thick - 2.2 * (1 - edge) ** 2 - sag) if top else 1.6 * (1 - edge) ** 2)
    uv = lambda p: (p[0] / 96 + .5, p[1] / 96 + .5)
    for top in (True, False):
        for i in range(nx):
            for j in range(ny):
                q = [skin((i + p) / nx, (j + r) / ny, top) for p, r in ((0, 0), (1, 0), (1, 1), (0, 1))]
                q = q if top else q[::-1]
                m.quad(BODY, *q, uv=[uv(p) for p in q])
    rim = [(i / nx, 0) for i in range(nx)] + [(1, j / ny) for j in range(ny)] + [(1 - i / nx, 1) for i in range(nx)] + [(0, 1 - j / ny) for j in range(ny)]
    rim.append(rim[0])
    far = 0
    for (u0, v0), (u1, v1) in zip(rim, rim[1:]):
        lo0, hi0, lo1, hi1 = skin(u0, v0, False), skin(u0, v0, True), skin(u1, v1, False), skin(u1, v1, True)
        step = hypot(lo1[0] - lo0[0], lo1[1] - lo0[1])
        bulge = lambda p: (p[0] * (1 + .8 / long * 2), p[1] * (1 + .8 / wide * 2), (thick) / 2)
        m0, m1 = bulge(lo0), bulge(lo1)
        for p, q, r, s, t0, t1 in ((lo0, lo1, m1, m0, 8, 4), (m0, m1, hi1, hi0, 4, 0)):
            m.quad(BODY, p, q, r, s, uv=[(far / 96, t0 / 96), ((far + step) / 96, t0 / 96), ((far + step) / 96, t1 / 96), (far / 96, t1 / 96)])
        far += step
    return m


# --- Small things for the yards -----------------------------------------------------------

def flamingo(look):
    m, p = Mesh(), "dea_plastic_pink"
    m.tube(p, [(-8, 0, 20), (-6, 0, 20.6), (-2, 0, 21), (2, 0, 20.8), (5, 0, 20.6), (7, 0, 21.2)], [.3, 1.7, 3.5, 3.7, 2.8, 1.2], 10)
    m.tube(p, [(-14, 0, 22.4), (-8, 0, 21.4)], [.4, 1.6], 8)
    neck = [(5, 0, 21), (8.6, 0, 22.4), (10.2, 0, 25.4), (8.6, 0, 28.6), (6.8, 0, 31.2), (7.4, 0, 34), (9.6, 0, 35), (11.4, 0, 34.2)]
    m.tube(p, neck, [1.7, 1.3, 1.0, .9, .9, 1.2, 1.3, .8], 8)
    m.tube(RUBBER, [(11.2, 0, 34.3), (13, 0, 33.4), (13.8, 0, 31.8)], [.8, .55, .15], 6)
    for s in (-1, 1):
        m.tube(STEEL, [(1 + s, s * .9, 0), (.4 + s * .4, s * .9, 18)], .22, 5)
        m.box(RUBBER, 9.7, s * 1.0 - .2, 34.9, 10.3, s * 1.0 + .2, 35.5, .1)
        for off, core in ((.15, 0), (0, 90)):
            m.grid(p, [[(-10, s * (1.4 + off), 21), (-9, s * (1.8 + off), 22.6)], [(-3, s * (3.6 + off), 19.6), (-2, s * (3.5 + off), 23.2)], [(3, s * (3.6 + off), 20), (3.4, s * (3.2 + off), 22.6)]], (0, s * core, 21))
    return m


def cheeseburger(look):
    """Four of these are hidden round the park. Somebody is very hungry."""
    m = Mesh()
    m.lathe("dea_bun", (0, 0, 0), [(0, 4.6), (.5, 5.2), (1.5, 5.3), (1.8, 4.9)], 22, "z")
    m.lathe("dea_patty", (0, 0, 0), [(1.7, 5.0), (2.0, 5.5), (2.8, 5.6), (3.2, 5.1)], 22, "z")
    for a, b in ((3.2, 0), (3.5, 40)):  # cheese, with its corners hanging over the edge
        c, s = cos(radians(b)), sin(radians(b))
        n = 6
        at = lambda u, v: (u * c - v * s, u * s + v * c, a + .18 - .055 * max(0, hypot(u, v) - 5.2) ** 1.7)
        rows = [[at(-5 + 10 * i / n, -5 + 10 * j / n) for j in range(n + 1)] for i in range(n + 1)]
        m.grid("dea_cheese", rows, (0, 0, -50))
        m.grid("dea_cheese", [[(x, y, z - .28) for x, y, z in row] for row in rows], (0, 0, 60))
    edge = [(6.0 + .5 * sin(k * 2.1), 3.9 + .42 * sin(k * 1.7)) for k in range(33)]
    leaf = [[(r * f * cos(2 * pi * (k % 32) / 32), r * f * sin(2 * pi * (k % 32) / 32), z + .5 * (1 - f)) for k, (r, z) in ((k, edge[k % 32]) for k in range(33))] for f in (.5, .82, 1)]
    m.grid("dea_lettuce", leaf, (0, 0, -50))
    m.grid("dea_lettuce", [[(x, y, z - .12) for x, y, z in row] for row in leaf], (0, 0, 60))
    m.lathe("dea_paint_red", (0, 0, 0), [(4.0, 4.9), (4.7, 4.9)], 18, "z")
    m.lathe("dea_bun", (0, 0, 0), [(4.7, 5.0), (5.1, 5.5), (6.4, 5.3), (7.7, 4.2), (8.5, 2.6), (8.8, 0)], 22, "z")
    rng = random.Random(5)
    for _ in range(26):
        t, r = rng.uniform(0, 2 * pi), 4.4 * sqrt(rng.random())
        z = 8.8 - .098 * r * r - .02 * r
        m.box("dea_paint_cream", r * cos(t) - .3, r * sin(t) - .17, z - .1, r * cos(t) + .3, r * sin(t) + .17, z + .2, .08)
    return m


def blob(m, paint, at, r, sides=12):
    """An egg shape: where its middle is, and how far it reaches along x, y and z."""
    n = max(6, sides // 2 + 1)
    rows = [[(at[0] + r[0] * sin(pi * i / n) * cos(2 * pi * k / sides), at[1] + r[1] * sin(pi * i / n) * sin(2 * pi * k / sides), at[2] - r[2] * cos(pi * i / n)) for k in range(sides + 1)] for i in range(n + 1)]
    m.grid(paint, rows, at)


def skin(m, paint, spots, sides=14):
    """Something soft stretched over hoops. Each hoop is (along x, up, tilt in degrees, half as wide, half as tall)."""
    rows = []
    for x, z, tilt, wide, tall in spots:
        t = radians(tilt)
        rows.append([(x - sin(t) * tall * sin(2 * pi * k / sides), wide * cos(2 * pi * k / sides), z + cos(t) * tall * sin(2 * pi * k / sides)) for k in range(sides + 1)])
    line = [(x, 0, z) for x, z, *_ in spots]
    near = lambda q: min(line, key=lambda c: (q[0] - c[0]) ** 2 + (q[2] - c[2]) ** 2)
    m.grid(paint, rows, near)
    for ring, c, inside in ((rows[0], line[0], line[1]), (rows[-1], line[-1], line[-2])):
        m.grid(paint, [ring, [c] * len(ring)], inside)


def cat(look):
    """A cat. look.pose says what it is doing: sit, loaf, stand or flop. It isn't going to do anything else."""
    m, fur, tip = Mesh(), look.colour, look.other
    pose = look.pose

    def head(x, z, asleep=False):
        blob(m, fur, (x, 0, z), (4.0, 4.4, 3.7), 16)
        blob(m, tip, (x + 3.0, 0, z - 1.1), (1.8, 2.1, 1.35), 12)
        blob(m, "dea_plastic_pink", (x + 4.6, 0, z - .55), (.45, .6, .4), 8)
        for s in (-1, 1):
            if asleep:
                m.tube(DARK, [(x + 3.35, s * 1.0, z + .7), (x + 3.3, s * 1.8, z + .45), (x + 2.7, s * 2.6, z + .7)], .16, 5)
            else:
                blob(m, "dea_cat_eye", (x + 2.95, s * 1.75, z + .75), (.75, .8, .85), 10)
                m.box(DARK, x + 3.5, s * 1.8 - .16, z + .15, x + 3.82, s * 1.8 + .16, z + 1.35, .08)
            a, b, c, tip_ = (x + .9, s * 1.2, z + 3.1), (x - 1.5, s * 1.5, z + 3.0), (x - .4, s * 3.9, z + 1.7), (x - .5, s * 3.3, z + 6.6)
            for p, q in ((a, b), (b, c), (c, a)):  # an ear, and the pink inside it
                m.grid(fur, [[p, q], [tip_, tip_]], (x - .4, s * 2.2, z + 2.6))
            m.grid("dea_plastic_pink", [[(x + .85, s * 1.75, z + 3.2), (x + .1, s * 3.3, z + 2.4)], [(x - .1, s * 3.1, z + 5.4)] * 2], (x - 3, s * 2, z + 2))
            for k in (-1, 0, 1):
                m.tube("dea_plastic_white", [(x + 3.9, s * 1.2, z - 1.0 + .3 * k), (x + 4.3, s * 5.0, z - .9 + .9 * k)], .045, 3, False)

    if pose == "sit":
        skin(m, fur, [(-3.2, .3, 90, 5.0, 5.4), (-3.0, 2.2, 90, 6.0, 7.0), (-2.0, 5.2, 84, 5.8, 6.6), (-.4, 8.6, 76, 4.8, 5.2), (1.4, 11.8, 72, 3.9, 4.1), (2.7, 14.4, 68, 3.3, 3.4), (3.6, 16.2, 62, 2.6, 2.8)])
        blob(m, tip, (3.5, 0, 10.2), (2.3, 2.7, 4.2))
        head(4.8, 18.2)
        for s in (-1, 1):
            m.tube(fur, [(3.4, s * 1.9, 9), (5.0, s * 2.0, 4.6), (5.5, s * 2.0, 1.0)], [1.8, 1.4, 1.35], 9)
            blob(m, tip, (6.3, s * 2.0, .95), (1.9, 1.4, .95), 10)
            blob(m, fur, (-1.6, s * 4.1, 3.7), (4.6, 2.7, 3.9), 12)
            blob(m, tip, (3.0, s * 4.6, .9), (2.4, 1.3, .9), 10)
        m.tube(fur, [(-7.6, 0, 1.4), (-9.6, 3.6, 1.3), (-7.4, 7.6, 1.3), (-2.4, 8.8, 1.2)], [1.4, 1.3, 1.25, 1.15], 9)
        m.tube(tip, [(-2.4, 8.8, 1.2), (.4, 8.4, 1.15), (2.4, 7.4, 1.1)], [1.17, 1.0, .5], 9)
    elif pose == "loaf":
        skin(m, fur, [(-9.6, 4.2, 0, 1.4, 1.6), (-8.6, 4.5, 0, 4.2, 4.0), (-5.0, 5.2, 0, 5.7, 5.0), (0, 5.4, 0, 5.8, 5.2), (4.4, 5.3, 0, 5.1, 5.0), (7.4, 5.2, 0, 3.6, 3.9), (8.8, 5.2, 0, 1.3, 1.7)])
        blob(m, tip, (7.2, 0, 4.6), (2.2, 3.2, 3.2))
        m.tube(fur, [(5.4, 0, 7), (8.2, 0, 10.4)], [3.6, 2.9], 12)
        head(8.8, 12.0)
        for s in (-1, 1):  # just the ends of its paws
            blob(m, tip, (6.6, s * 2.1, 1.2), (2.5, 1.6, 1.2), 10)
        m.tube(fur, [(-9.2, 1, 1.6), (-8.0, 5.4, 1.4), (-2.8, 7.2, 1.35), (2.0, 6.8, 1.2)], [1.3, 1.3, 1.2, 1.1], 9)
        m.tube(tip, [(2.0, 6.8, 1.2), (4.6, 6.0, 1.1)], [1.12, .5], 9)
    else:
        skin(m, fur, [(-8.8, 10.4, 0, 1.4, 1.6), (-7.9, 10.4, 0, 3.6, 3.7), (-4.0, 10.8, 0, 4.0, 4.0), (1.0, 10.6, 0, 3.9, 3.9), (5.0, 11.0, 8, 3.7, 3.9), (8.0, 12.2, 24, 2.8, 3.1), (9.4, 13.2, 34, 1.6, 2.0)])
        m.tube(fur, [(6.4, 0, 12), (10.2, 0, 15.6)], [3.1, 2.6], 12)
        blob(m, tip, (7.6, 0, 10.4), (2.2, 2.5, 2.8))
        head(11.6, 17.2, pose == "flop")
        for s in (-1, 1):
            step_ = 1.6 * s if pose == "stand" else 0
            m.tube(fur, [(6.0, s * 2.2, 9.4), (6.4 + step_ * .5, s * 2.2, 5), (6.2 + step_, s * 2.2, 1.0)], [1.9, 1.4, 1.25], 9)
            blob(m, tip, (7.0 + step_, s * 2.2, .9), (1.8, 1.3, .9), 10)
            m.tube(fur, [(-5.2, s * 2.3, 9.4), (-7.6 - step_ * .4, s * 2.4, 5.2), (-6.4 - step_, s * 2.4, 1.0)], [2.6, 1.5, 1.2], 9)
            blob(m, tip, (-5.6 - step_, s * 2.4, .9), (1.8, 1.3, .9), 10)
        tail = [(-8.6, 0, 11.2), (-12, 0, 13), (-13.8, 0, 17.6), (-13.0, 0, 22.4), (-10.8, 0, 25.2)] if pose == "stand" else [(-8.6, 0, 10.6), (-12.4, 0, 9), (-15, .3, 5.6), (-15.6, .4, 1.6), (-14, .4, -1.6)]
        m.tube(fur, tail[:4], [1.4, 1.25, 1.15, 1.05], 9)
        m.tube(tip, tail[3:], [1.07, .5], 9)
        if pose == "flop":  # flat out on its side
            m.moved(lambda p: (p[0], p[2] - 10.6, max(0.05, 4.1 - p[1])) if p[2] < 14.5 or p[0] < 6 else (p[0], p[2] - 10.6, max(0.05, 4.4 - p[1])))
    return m


def yarn(look):
    """A ball of yarn with its end hanging loose."""
    m, rng, r = Mesh(), random.Random(look.seed), 10.0
    blob(m, look.colour, (0, 0, r), (r - .3, r - .3, r - .3), 18)
    for k in range(14):  # strands, wound round every which way
        a, b, off = rng.uniform(0, pi), rng.uniform(0, 2 * pi), rng.uniform(-.55, .55) * r
        n = (sin(a) * cos(b), sin(a) * sin(b), cos(a))
        u = unit(cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)))
        v, q = cross(n, u), sqrt(r * r - off * off)
        m.tube(look.other if k % 3 == 0 else look.colour, [add(add(add((0, 0, r), n, off), u, q * cos(2 * pi * j / 15)), v, q * sin(2 * pi * j / 15)) for j in range(16)], .7, 4, False)
    m.tube(look.colour, [(r * .86, 2, r * .55), (r * 1.1, 3, 1.2), (r * 1.5, 1, .55), (r * 1.9, -3, .5), (r * 2.4, -1.5, .5), (r * 2.7, 2.4, .5)], .55, 5)
    return m


def mouse(look):
    """A wind-up mouse with a felt back and a key. The key still turns."""
    m = Mesh()
    skin(m, look.colour, [(-7.4, 2.6, 0, .8, .8), (-6.6, 3.0, 0, 3.0, 2.6), (-3, 3.8, 0, 4.0, 3.7), (1.4, 3.6, 0, 3.5, 3.4), (5.0, 3.0, 0, 2.3, 2.5), (7.4, 2.6, 0, 1.0, 1.2)], 14)
    blob(m, "dea_plastic_pink", (7.9, 0, 2.7), (.7, .7, .7), 10)
    for s in (-1, 1):
        m.lathe(look.colour, (3.0, s * 2.7, 6.6), [(-.35, 0), (-.35, 2.2), (.35, 2.2)], 14, "x")
        m.lathe("dea_plastic_pink", (3.0, s * 2.7, 6.6), [(.35, 2.2), (.5, 1.7), (.5, 0)], 14, "x")
        blob(m, DARK, (6.2, s * 1.3, 3.9), (.45, .45, .5), 8)
        for x in (-4, 3.4):
            m.lathe("dea_paint_red", (x, s * 3.4, 1.3), [(-.5, 1.3), (.5, 1.3), (.5, 0)], 12, "y", s)
    m.tube("dea_plastic_pink", [(-7.2, 0, 2.6), (-10, 1.6, 1.2), (-13, -.6, .7), (-16, 1.4, .6), (-18.4, .2, .6)], [.5, .42, .36, .3, .2], 6)
    m.tube(STEEL, [(-1.6, 0, 7), (-1.6, 0, 9.4)], .45, 6)
    for s in (-1, 1):
        m.lathe(STEEL, (-1.6, s * 1.5, 10.6), [(-.3, .9), (-.3, 1.8), (.3, 1.8), (.3, .9), (-.3, .9)], 12, "x")
    return m


def lander(look):
    """An outhouse on rockets. The door blew off on its first trip, so you can see where you're going. It opens toward x."""
    m, wood, dark = Mesh(), OLD_WOOD, "t7_wood_worn_darker_brown"
    for x0, x1 in ((-34, -20), (-19, -5), (-4, 10), (11, 25), (26, 34)):
        m.box(wood, x0, -33, 15, x1, 33, 17.4, .3)
    for k in range(5):  # walls of upright boards, with a gap here and there
        y = -32 + 13 * k
        m.box(wood, -34, y, 17.4, -31.6, y + 12.4, 100, .3)
        for s in (-1, 1):
            if (s, k) != (1, 2):
                m.box(wood, -33.6 + 13 * k, s * 30.8, 17.4, -21.4 + 13 * k, s * 33.2, 100, .3)
            else:  # a window with a bit of old windscreen in it
                m.box(wood, -7.6, 30.8, 17.4, 4.6, 33.2, 52, .3)
                m.box(wood, -7.6, 30.8, 74, 4.6, 33.2, 100, .3)
                m.box(GLASS, -7.6, 31.6, 52, 4.6, 32.2, 74, .1)
    for s in (-1, 1):
        for x in (-33, 31):
            m.box("dea_paint_orange", x - 2, s * 33 - 2, 14, x + 3, s * 33 + 2, 103, .5)
        m.box(dark, -34, s * 34.4 - 1, 34, 33, s * 34.4 + 1, 38, .3)
        m.box(dark, -34, s * 34.4 - 1, 82, 33, s * 34.4 + 1, 86, .3)
    m.box("dea_paint_orange", 30, -33, 98, 34.6, 33, 104, .5)
    m.box("dea_paint_cream", -31, -29, 17.4, -14, 29, 35, .8)  # the seat, with its lid down
    m.lathe("dea_plastic_white", (-22, 0, 35), [(0, 8.4), (1.6, 8.2), (2.0, 0)], 18, "z")
    m.tube(VINYL, [(-31, -10, 46), (-20, -6, 38), (-12, -11, 36)], .9, 5)
    m.box(STEEL, 8, 24, 50, 25, 30.6, 66, .6)  # the controls: a toaster, a dial and two levers
    for k in range(3):
        m.lathe(("dea_paint_red", "dea_paint_cream", "dea_paint_teal")[k], (11.6 + 5 * k, 24, 61), [(1.6, 0), (1.3, 1.3), (0, 1.5)][::-1], 10, "y", -1)
        m.tube(CHROME, [(11.6 + 5 * k, 24, 54), (11.6 + 5 * k, 20.4, 57 + k)], .45, 6)
    # A pointed roof out of flashing, with an antenna and a wind sock
    ring = lambda r, z: [(r * cos(2 * pi * (k + .5) / 8), r * sin(2 * pi * (k + .5) / 8), z) for k in range(9)]
    m.grid("t7_metal_corrugated_rust", [ring(50, 100), ring(34, 118), ring(17, 140), ring(3, 158)], (0, 0, 110))
    m.grid("dea_paint_orange", [ring(51, 98.4), ring(51, 101)], (0, 0, 100))
    m.tube(STEEL, [(0, 0, 156), (0, 0, 186)], .7, 6)
    for z in (166, 174, 181):
        m.tube(STEEL, [(0, -9 + (z - 166) * .4, z), (0, 9 - (z - 166) * .4, z)], .35, 5)
    # Two water heaters and four gas bottles do the lifting
    for s in (-1, 1):
        m.lathe("dea_paint_cream", (-4, s * 46, 0), [(20, 10.6), (22, 11.2), (76, 11.2), (80, 10)], 18, "z")
        m.lathe("dea_paint_red", (-4, s * 46, 0), [(80, 10), (90, 6.4), (97, 1.6), (99, 0)], 18, "z")
        m.lathe(RUSTY, (-4, s * 46, 0), [(4, 10.4), (12, 6.4), (20, 6.0)], 18, "z")
        m.lathe(DARK, (-4, s * 46, 0), [(4, 10.0), (12, 6.0), (18, 0)], 18, "z", 1, True)
        for z in (34, 66):
            m.lathe(STEEL, (-4, s * 46, 0), [(z, 11.6), (z + 2.6, 11.6)], 18, "z")
            m.box(STEEL, -8, s * 40 - 6, z, 0, s * 40 + 6, z + 2.6, .4)
        for x in (-22, 14):
            m.lathe("dea_paint_teal", (x, s * 41, 0), [(18, 5.2), (20, 6.4), (38, 6.4), (42, 4.4), (45, 2), (45, 0)], 14, "z")
        m.tube(RUBBER, [(-22, s * 41, 45), (-14, s * 45, 51), (-6, s * 46, 50)], .7, 6)
        # Legs made from bed frames, with hub caps for feet
        for x in (-30, 30):
            foot = (x * 1.75, s * 60, 2)
            m.tube(STEEL, [(x, s * 33, 40), foot], 1.6, 8)
            m.tube(STEEL, [(x, s * 30, 15), add(foot, (0, 0, 7))], 1.1, 6)
            m.lathe(CHROME, (foot[0], foot[1], 0), [(0, 9), (1.4, 8.4), (2.6, 4), (3, 0)], 16, "z")
        for off in (0, .8):  # road signs for fins
            m.grid("dea_paint_orange", [[(-34, s * (31 + off), 30), (-34, s * (31 + off), 62)], [(-60, s * (38 + off), 16), (-54, s * (38 + off), 40)]], (-46, s * (0 if off else 90), 38))
    m.lathe(RUSTY, (4, 0, 0), [(3, 13), (10, 8), (15, 7)], 20, "z")
    m.lathe(DARK, (4, 0, 0), [(3, 12.5), (10, 7.5), (14, 0)], 20, "z", 1, True)
    return m


def lobster_trap(look):
    """Slats over bent boughs, netting at the ends and a brick to sink it."""
    m, slat, long, wide = Mesh(), OLD_WOOD, 36, 20
    arch = [(wide / 2 * cos(pi * k / 8), 3 + 11 * sin(pi * k / 8)) for k in range(9)]
    for x in (-long / 2 + 1, 0, long / 2 - 1):
        m.tube(slat, [(x, y, z) for y, z in arch], .6, 5)
        m.plank(slat, x - .8, -wide / 2, .8, x + .8, wide / 2, 2.4)
    for k in range(9):
        y, z = arch[k]
        n = (cos(pi * k / 8), sin(pi * k / 8))
        up, side = (.3, .9) if abs(n[0]) < .7 else (.9, .3)
        m.plank(slat, -long / 2, y + n[0] * .6 - side, z + n[1] * .6 - up, long / 2, y + n[0] * .6 + side, z + n[1] * .6 + up)
    for y in (-8, -4, 0, 4, 8):
        m.plank(slat, -long / 2, y - 1.1, 0, long / 2, y + 1.1, .8)
    for x in (-long / 2 + .5, long / 2 - .5):  # string netting
        for k in range(-4, 5):
            y = k * 2.2
            top = 3 + 11 * sqrt(max(0, 1 - (y / (wide / 2)) ** 2))
            m.tube("cloth_rope_tileable", [(x, y, 1), (x, y, top)], .16, 4, False)
        for z in (4, 7, 10):
            y = wide / 2 * sqrt(max(0, 1 - ((z - 3) / 11) ** 2))
            m.tube("cloth_rope_tileable", [(x, -y, z), (x, y, z)], .16, 4, False)
    m.box("t7_brick_worn_dirty_red", -5, -2, 1.4, 4, 2, 4, .3)
    return m


def buoy(look):
    a, b = look.colour, look.other
    m = Mesh()
    m.lathe(OLD_WOOD, (0, 0, 0), [(0, .8), (5, .8)], 8, "z")
    m.lathe(a, (0, 0, 0), [(4.6, 0), (4.8, 1.4), (7, 3.2), (10, 3.4)][1:], 14, "z")
    m.lathe(b, (0, 0, 0), [(10, 3.45), (14, 3.45)], 14, "z")
    m.lathe(a, (0, 0, 0), [(14, 3.4), (17, 3.1), (19, 1.4), (19.2, .8)], 14, "z")
    m.lathe(OLD_WOOD, (0, 0, 0), [(19, .8), (27, .8), (27.4, 0)], 8, "z")
    return m


def cutout(m, paint, outline, y0, y1):
    """A flat shape, seen from the front as (across, up), as thick as y0 to y1. It can't have a dent in it."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    ring = outline if area > 0 else outline[::-1]
    for k in range(1, len(ring) - 1):
        a, b, c = ring[0], ring[k], ring[k + 1]
        m.tri(paint, (a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y0, c[1]))
        m.tri(paint, (a[0], y1, a[1]), (c[0], y1, c[1]), (b[0], y1, b[1]))
    m.group += 1
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.quad(paint, (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]))
        m.group += 1


def picket(look):
    """Four feet of white picket fence, 36 high. look.crush takes a board out and snaps another."""
    m, white = Mesh(), look.colour
    for z in (8, 25):
        m.plank(white, -24, .1, z, 24, 1.3, z + 3)
    for k, (tall, lean) in enumerate(((36, 0), (35.3, .3), (36.5, -.2), (35.8, .5), (36.7, -.4), (35.6, .1), (36.2, -.6), (35.1, .2))):
        x = -21 + 6 * k
        if look.crush and k == 5:
            continue
        if look.crush and k == 2:  # snapped off just over the top rail
            shape = [(x - 1.9, .6), (x + 1.9, .6), (x + 1.9, 27), (x + .4, 30.5), (x - 1.9, 28.4)]
        else:
            shape = [(x - 1.9, .6), (x + 1.9, .6), (x + 1.9 + lean, tall - 4), (x + lean, tall), (x - 1.9 + lean, tall - 4)]
        cutout(m, white, shape, -.8, .1)
        for z in (9.5, 26.5):  # nails
            if z < tall - 6:
                m.plank(RUSTY, x - .25, -.95, z - .25, x + .25, -.8, z + .25)
    return m


def lattice(look):
    """A wooden lattice in a frame, 48 wide and 40 high, for under a porch."""
    m, wood, wide, tall, r = Mesh(), look.colour, 24, 40, .75
    for x0, x1, z0, z1 in ((-wide, wide, 0, 2.6), (-wide, wide, tall - 2.6, tall), (-wide, -wide + 2.6, 2.6, tall - 2.6), (wide - 2.6, wide, 2.6, tall - 2.6)):
        m.plank(wood, x0, -.9, z0, x1, .9, z1)
    left, right, low, high = -wide + 2, wide - 2, 2, tall - 2
    for way, y in ((1, -.45), (-1, .05)):  # one layer leans right and the one behind it leans left
        for k in range(-12, 13):
            at = 7 * k + (3.5 if way < 0 else 0)  # where it would cross the middle of the bottom
            ends = sorted((x, (x - at) * way + low) for x in (left, right, at, at + way * (high - low)) if left <= x <= right and low - 1e-6 <= (x - at) * way + low <= high + 1e-6)
            if len(ends) > 1 and ends[-1][0] - ends[0][0] > 1.5:
                (xa, za), (xb, zb) = ends[0], ends[-1]
                d = r * .7071
                cutout(m, wood, [(xa - d, za + d * way), (xa + d, za - d * way), (xb + d, zb - d * way), (xb - d, zb + d * way)], y, y + .4)
    return m


def quilt(look):
    """Somebody's grandmother's best work: squares in five colours, 40 x 66, hanging over the sides of a bed that is 30 wide."""
    m, rng = Mesh(), random.Random(look.seed)
    wools = ["dea_wool_yellow", "dea_plush_coral", "dea_plush_teal", "dea_wool_blue", "dea_wool_pink"]
    across, down, size = 8, 13, 5.1

    def at(u, v):  # where a spot on the cloth ends up: flat on top, then over the edge
        x, y = (v - down / 2) * size, (u - across / 2) * size
        out = max(0, abs(y) - 15)
        side = 1 if y > 0 else -1
        return x, side * (min(abs(y), 15) + min(out, 1.2) * .8), .9 - max(0, out - .5) + .35 * sin(v * 1.7 + u) * (out < 1) + (.5 * sin(v * 1.3) * side if out > 2 else 0)
    last = [None] * across
    for v in range(down):
        for u in range(across):
            pick = rng.choice([w for w in wools if w not in (last[u], last[u - 1] if u else None)])
            last[u] = pick
            ring = [at(u, v), at(u, v + 1), at(u + 1, v + 1), at(u + 1, v)]
            middle = at(u + .5, v + .5)
            inner = [between(p, middle, .42) for p in ring]
            for k in range(4):  # a cream border round every square
                q = (k + 1) % 4
                for turn in (1, -1):
                    m.quad("dea_plush_cream", *(ring[k], ring[q], inner[q], inner[k])[::turn])
            for turn in (1, -1):
                m.quad(pick, *inner[::turn])
    return m


def lid_of(m, paint, x0, x1, at, turn=0.0):
    """The hood of a grill: half a barrel with a flat front, from x0 to x1. at is its hinge, as (y, z), and turn is how far it's open."""
    c, d = cos(radians(turn)), sin(radians(turn))
    shape = [(0, 0), (0, 5), (-2.4, 10), (-8, 13), (-14, 12.6), (-19.4, 8.5), (-21.6, 2.6), (-21.6, 0)]  # seen from its end, back to front
    place = lambda y, z: (at[0] + y * c + z * d, at[1] - y * d + z * c)
    outer, inner = [place(*p) for p in shape], [place(y * .95 - .5, z * .94) for y, z in shape]
    core = place(-10.8, 4)
    m.grid(paint, [[(x, y, z) for y, z in outer] for x in (x0, x1)], lambda p: (p[0], *core))
    m.grid(DARK, [[(x, y, z) for y, z in inner] for x in (x0 + .5, x1 - .5)], lambda p: (p[0], *core), inward=True)
    for x, out in ((x0, -1), (x1, 1)):
        for k in range(1, len(outer) - 1):
            a, b, e = ((x, *outer[j]) for j in (0, k, k + 1))
            m.tri(paint, *((a, b, e) if out * cross(add(b, a, -1), add(e, a, -1))[0] > 0 else (a, e, b)))
            a, b, e = ((x - out * .5, *inner[j]) for j in (0, k, k + 1))
            m.tri(DARK, *((a, b, e) if -out * cross(add(b, a, -1), add(e, a, -1))[0] > 0 else (a, e, b)))
        m.group += 1
    y, z = place(-22.8, 4.4)  # its handle, and a round thermometer
    m.tube(CHROME, [(x0 + 4, y, z), (x1 - 4, y, z)], .7, 8)
    for x in (x0 + 5, x1 - 5):
        m.tube(DARK, [(x, *place(-20.6, 4.4)), (x, y, z)], .5, 5)
    return place


def grill(look):
    """A gas grill, in one of its many stages of being repaired. look.pose says which: shut, open, bare (no lid), or dead (no legs)."""
    m, paint, dead = Mesh(), look.colour, look.pose == "dead"
    up = 0 if dead else 27
    x0, x1 = -16, 16
    for a, b, y0, y1 in ((x0, x1, -12, -11), (x0, x1, 10, 11), (x0, x0 + 1, -11, 10), (x1 - 1, x1, -11, 10)):  # the box, open at the top
        m.plank(paint, a, y0, up, b, y1, up + 10)
    m.plank(DARK, x0 + 1, -11, up, x1 - 1, 10, up + 1)
    if look.pose != "dead" or look.crush:
        for k in range(15):  # the grate
            m.plank(RUSTY, x0 + 1.6 + 2.05 * k, -11, up + 8.6, x0 + 2.1 + 2.05 * k, 10, up + 9.2)
        for y in (-6, 4):
            m.plank(RUSTY, x0 + 1, y, up + 8.1, x1 - 1, y + .8, up + 8.6)
    m.box(STEEL, x0, -14.4, up + 2, x1, -12, up + 9, .5)  # the panel with the knobs. One is always gone
    for k, x in enumerate((-9, 0, 9)):
        if k != look.seed % 3:
            m.lathe(DARK, (x, -14.4, up + 5.4), [(-1.6, 0), (-1.6, 1.5), (0, 1.9)], 12, "y", 1, True)
    if look.pose in ("shut", "open"):
        lid_of(m, paint, x0, x1, (11, up + 10.2), 0 if look.pose == "shut" else 78)
    if not dead:
        for x in (x0 + 1, x1 - 2.6):
            for y in (-11.4, 9):
                m.plank(DARK, x, y, 2.6 if x > 0 else 0, x + 1.6, y + 1.6, up)
        m.plank(OLD_WOOD, x0 + .6, -11.6, 6, x1 - .6, 10.8, 7.2)
        for y in (-13.4, 11.4):  # wheels on one side only
            m.lathe(RUBBER, (x1 - 1.8, y, 3.4), [(0, 0), (0, 3.4), (2, 3.4), (2, 0)], 14, "y", 1)
            m.lathe(RUBBER, (x1 - 1.8, y, 3.4), [(0, 0), (0, 3.4), (2, 3.4), (2, 0)], 14, "y", 1, True)
        for x, way in ((x0, -1), (x1, 1)):  # wooden shelves. The other side's has usually been used as firewood
            if way < 0 or look.seed % 2:
                for k in range(4):
                    m.plank(OLD_WOOD, min(x, x + way * 14), -10 + 5 * k, up + 7.6, max(x, x + way * 14), -5.6 + 5 * k, up + 8.6)
                m.tube(DARK, [(x, -4, up), (x + way * 11, -4, up + 7.4)], .5, 5)
    return m


def grill_lid(look):
    """A lid that came off, lying on the ground like a turtle."""
    m = Mesh()
    lid_of(m, look.colour, -16, 16, (10.8, 0))
    return m


def kettle(look):
    """A round charcoal grill on three legs. look.pose is shut or open, with the lid hung on its side."""
    m, paint = Mesh(), look.colour
    bowl = [(0, 0), (.4, 5), (2, 9), (5, 11.6), (8.4, 12.4)]
    m.lathe(paint, (0, 0, 20), [(z, r) for z, r in bowl[::-1]], 22, "z", 1, True)
    m.lathe(DARK, (0, 0, 20.3), [(z, max(0, r - .5)) for z, r in bowl[::-1]], 22, "z", 1)
    for k in range(3):
        t = 2 * pi * k / 3 + .5
        m.tube(STEEL, [(8 * cos(t), 8 * sin(t), 23), (13 * cos(t), 13 * sin(t), 0)], .6, 6)
    for k in range(9):
        y = -10 + 2.5 * k
        half = sqrt(max(0, 11.6 ** 2 - y * y))
        m.plank(RUSTY, -half, y - .2, 27.4, half, y + .2, 27.9)
    dome = [(0, 12.6), (3.4, 11.8), (6.6, 9), (8.6, 5), (9.2, 0)]
    start = len(m.tris)
    m.lathe(paint, (0, 0, 0), dome, 22, "z", 1)
    m.lathe(DARK, (0, 0, -.3), [(z, max(0, r - .5)) for z, r in dome], 22, "z", 1, True)
    m.box(OLD_WOOD, -3, -.8, 10.4, 3, .8, 11.8, .3)
    for x in (-2, 2):
        m.plank(DARK, x - .3, -.3, 8.6, x + .3, .3, 10.4)
    if look.pose == "shut":
        m.moved(lambda p: (p[0], p[1], p[2] + 28.6), start)
    else:
        m.moved(lambda p: (15.4 + p[2], p[1], 24 - p[0]), start)
    return m


def picnic(look):
    """A picnic table, 120 x 60, with gaps between its boards and names nobody admits to carved in it."""
    m, rng = Mesh(), random.Random(7)
    wood = OLD_WOOD
    for k, y in enumerate((-13.2, -6.6, 0, 6.6, 13.2)):
        dx = rng.uniform(-1.2, 1.2)
        m.box(wood, -58 + dx, y - 3, 29, 58 + dx, y + 3, 30.8, .35)
    for y in (-26.4, -20.4, 20.4, 26.4):
        m.box(wood, -57 + rng.uniform(-1, 1), y - 2.8, 16.4, 57 + rng.uniform(-1, 1), y + 2.8, 18.2, .35)
    for x in (-40, 40):
        m.box(wood, x - 1.6, -29, 13.2, x + 1.6, 29, 16.4, .3)  # what the benches sit on
        m.box(wood, x - 1.6, -15.6, 26, x + 1.6, 15.6, 29, .3)
        for side in (-1, 1):  # legs that lean
            start = len(m.tris)
            m.box(wood, x + 1.6, -1.8, 0, x + 3.4, 1.8, 30, .3)
            m.moved(lambda p, side=side: (p[0], p[1] + side * (19.5 - p[2] * .36), p[2]), start)
        way = 1 if x < 0 else -1
        m.tube(wood, [(x + way * 2, 0, 14.6), (x + way * 18, 0, 28.6)], 1.3, 6)
    return m


def tool_mailbox(look):
    """Somebody's old toolbox on a post. It says it's for mail, but it's mostly bills."""
    m = Mesh()
    m.box(OLD_WOOD, -1.8, -1.8, 0, 1.8, 1.8, 40, .3)
    m.box(OLD_WOOD, -9, -3.4, 39, 9, 3.4, 40.4, .3)
    start = len(m.tris)
    m.box(look.colour, -10, -4.6, 40.4, 10, 4.6, 48, .5)
    m.box(look.colour, -10.3, -4.9, 48, 10.3, 4.9, 52, 1.2)
    for x in (-6, 6):  # latches
        m.plank(CHROME, x - .9, -5.4, 45.6, x + .9, -4.6, 49.6)
    m.tube(DARK, [(-4.4, 0, 51.8), (-3.6, 0, 54), (3.6, 0, 54), (4.4, 0, 51.8)], .5, 6)
    m.plank(RED, 10, -1, 46, 10.6, 1, 47)  # a flag, up
    m.plank(RED, 10, -1, 47, 10.6, 3.4, 51)
    m.moved(lambda p: (p[0] * cos(.09) - (p[2] - 40.4) * sin(.09) * .3, p[1], p[2] + p[0] * .05), start)
    return m


def basket(look):
    """A hanging basket on three chains. Its hook is at the top, at 0."""
    m = Mesh()
    bowl = [(-27, 0), (-26.4, 4.6), (-23.4, 7.4), (-19.6, 8.4)]
    m.lathe(OLD_WOOD, (0, 0, 0), bowl[::-1], 14, "z", 1, True)
    m.lathe("dea_cardboard", (0, 0, .4), [(z, max(0, r - .5)) for z, r in bowl[::-1]], 14, "z", 1)
    m.lathe("t7_dirt_rocky_02", (0, 0, 0), [(-21, 7.7), (-20.6, 0)], 14, "z", 1)
    for k in range(3):
        t = 2 * pi * k / 3
        m.tube(DARK, [(8 * cos(t), 8 * sin(t), -19.8), (.4 * cos(t), .4 * sin(t), -2)], .22, 4)
    m.tube(DARK, [(0, 0, -2.4), (0, 0, -.6), (.9, 0, 0), (1.5, 0, -.8)], .28, 5)
    return m


def stick(look):
    """A spoiler, if you ask who drives it: a hockey stick on two piles of pucks, held down with tape. It lies across the car."""
    m = Mesh()
    for x in (-19, 19):
        for k in range(4):
            m.tube(RUBBER, [(x, 0, 1.3 * k + .04), (x, 0, 1.3 * k + 1.26)], 1.9, 14)
        m.box(STEEL, x - 2.2, -1.1, 4.9, x + 2.2, 1.1, 6.6, .15)
    m.box(WOOD, -33, -.75, 5.2, 29.4, .75, 6.3, .2)
    m.box(LENS, -33.6, -.95, 5, -26.5, .95, 6.5, .3)  # white tape on the end you hold
    for x0, x1 in ((-9, -3), (-1.6, 0)):
        m.box(RED, x0, -.8, 5.14, x1, .8, 6.36, .2)
    extrude(m, RUBBER, [(28.2, 5.1), (30.8, 5.2), (39.6, 15.6), (39.4, 17.3), (37.4, 18.2), (35.8, 17.6), (28.4, 8.6)], -.3, .3)
    m.moved(lambda p: (-p[1], p[0], p[2]))
    return m


def fishing_rod(look):
    """A fishing rod, 84 long, standing on its handle."""
    m = Mesh()
    m.tube("dea_cardboard", [(0, 0, 0), (0, 0, 13)], .75, 8)
    m.tube(look.colour, [(0, 0, 13), (0, 0, 50), (.6, 0, 70), (1.8, 0, 84)], [.42, .3, .2, .1], 6)
    m.lathe(DARK, (0, -2.2, 10), [(-1.4, 0), (-1.4, 1.7), (1.4, 1.7), (1.4, 0)], 12, "y", 1)
    m.lathe(DARK, (0, -2.2, 10), [(-1.4, 0), (-1.4, 1.7), (1.4, 1.7), (1.4, 0)], 12, "y", 1, True)
    m.tube(CHROME, [(1.4, -3.6, 10), (3.4, -4.4, 10), (3.4, -4.4, 11.6)], .3, 5)
    for z in (24, 36, 48, 60):
        m.lathe(CHROME, (0, -.9, z), [(-.12, .7), (.12, .7), (.12, .45), (-.12, .45), (-.12, .7)], 8, "z")
    return m


GOODS = "dea_shelf_goods", 6, 1  # one picture with 6 kinds of cigarettes, side by side
MOVIES = "dea_shelf_movies", 5, 4  # one picture, 5 across and 4 down: 18 covers, the back they share, and all of their spines


def cell(sheet, k, edge=(.02, .012)):
    """Where one picture is on such a sheet: its left, right, top and bottom."""
    _, across, down = sheet
    return [(k % across + e) / across for e in (edge[0], 1 - edge[0])] + [(k // across + e) / down for e in (edge[1], 1 - edge[1])]


def for_sale(m, sheet, k, x, y, z, wide, tall, deep, lean, paint):
    """A movie or a pack of cigarettes, standing up and facing +x. (x, y, z) is the middle of its bottom edge, and k is which picture it has."""
    *u, v0, v1 = cell(sheet, k)
    back, up = tall * sin(lean), tall * cos(lean)
    low, high = [[(a - d, b, c) for d in (0, deep) for b in (y - wide / 2, y + wide / 2)] for a, c in ((x, z), (x - back, z + up))]
    m.quad(sheet[0], low[0], low[1], high[1], high[0], uv=((u[0], v1), (u[1], v1), (u[1], v0), (u[0], v0)))
    m.group += 1
    for a, b, c, d in ((low[1], low[3], high[3], high[1]), (low[2], low[0], high[0], high[2]), (high[2], high[0], high[1], high[3])):
        m.quad(paint, a, b, c, d)
        m.group += 1


def goods(look):
    """What they sell in the Inconvenience Store. Every movie and every brand is made up."""
    m, rng = Mesh(), random.Random(look.seed)
    if look.pose == "movies":
        for k in range(18):
            row, col = divmod(k, 6)
            for_sale(m, MOVIES, (k * 7 + 3) % 18, .2 + rng.uniform(-.3, .3), -17.9 + 7.16 * col + rng.uniform(-.3, .3), 12.4 * row, 6.3, 8.9, .9, .10 + rng.uniform(0, .07), RUBBER)
        m.plank(OLD_WOOD, -6.2, -22, -1.1, -5.6, 22, 35)
        for row in range(3):
            m.plank(OLD_WOOD, -5.6, -22, 12.4 * row - 1.1, 1.2, 22, 12.4 * row)
            m.plank(OLD_WOOD, .7, -22, 12.4 * row, 1.2, 22, 12.4 * row + 1.1)
        return m
    m.plank(WHITE, -3.6, -7, -.6, -3, 7, 24)
    for row in range(5):
        m.plank(WHITE, -3, -7, 4.8 * row - .6, .4, 7, 4.8 * row)
        for col in range(5):
            for deep in range(1 if rng.random() < .3 else 2):  # some have gone already
                if deep or rng.random() < .85:
                    for_sale(m, GOODS, (row + (col > 2)) % 6, -.1 - 1.3 * deep, -5.3 + 2.65 * col, 4.8 * row, 2.4, 3.5, .95, .04, LENS)
    return m


CASE = 8.3, 5.9, .64  # a movie case: how long, wide and thick. A bit bigger than real, so you can read it


def dvd_case(m, k, back=False, spine=True):
    """One movie in its black plastic case, flat on its back with its cover up. The title is at -x and the spine at -y."""
    (long, wide, thick), e = CASE, .13
    a, b = long / 2, wide / 2
    m.box(RUBBER, -a, -b, 0, a, b, thick, .1)
    u0, u1, v0, v1 = cell(MOVIES, 18 if back else k)
    top = thick + .03  # the paper, just outside the plastic
    m.quad(MOVIES[0], (a - e, -b + e, top), (a - e, b - e, top), (-a + e, b - e, top), (-a + e, -b + e, top), uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    m.group += 1
    if spine:
        u0, u1, v0, v1 = cell(MOVIES, 19, (.01, 0))
        v0, v1 = [v0 + (v1 - v0) * (k + q) / 18 for q in (.06, .94)]
        y = -b - .03
        m.quad(MOVIES[0], (-a + e, y, .1), (a - e, y, .1), (a - e, y, thick - .1), (-a + e, y, thick - .1), uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
        m.group += 1


def dvd(look):
    """Bootleg movies to leave lying around. look.seed is which movie, or which pile."""
    m, rng = Mesh(), random.Random(look.seed * 31 + len(look.pose))
    long, wide, thick = CASE
    if look.pose == "pile":  # a few on top of each other. Nobody ever puts them back straight
        for n, k in enumerate(rng.sample(range(18), 4 + look.seed % 3)):
            start, t, dx, dy = len(m.tris), radians(rng.uniform(-13, 13) + (180 if rng.random() < .25 else 0)), rng.uniform(-.5, .5), rng.uniform(-.4, .4)
            dvd_case(m, k)
            m.moved(lambda p, up=n * (thick + .04): (p[0] * cos(t) - p[1] * sin(t) + dx, p[0] * sin(t) + p[1] * cos(t) + dy, p[2] + up), start)
    elif look.pose == "open":  # somebody is watching this one. The disc is still in it
        y = wide / 2 + .25
        m.box(RUBBER, -long / 2, -y - wide / 2, 0, long / 2, y + wide / 2, .22, .08)
        for side in (-1, 1):  # the raised edge round both halves
            for x0, x1, y0, y1 in ((-long / 2, long / 2, -wide / 2, -wide / 2 + .22), (-long / 2, long / 2, wide / 2 - .22, wide / 2), (-long / 2, -long / 2 + .22, -wide / 2 + .22, wide / 2 - .22), (long / 2 - .22, long / 2, -wide / 2 + .22, wide / 2 - .22)):
                m.plank(RUBBER, x0, side * y + y0, .2, x1, side * y + y1, .44)
        m.lathe(LENS, (0, y, .3), [(0, 2.45), (.06, 2.45), (.06, .9), (0, .9), (0, 2.45)], 28, "z")
        m.lathe(CHROME, (0, y, .3), [(0, .9), (.05, .9), (.05, .34), (0, .34), (0, .9)], 16, "z")
        m.lathe(DARK, (0, y, .2), [(0, .34), (.24, .3), (.24, 0)], 10, "z")
    else:
        dvd_case(m, look.seed, look.pose == "back")
    return m


BOOKS = "dea_book_covers", 6, 4  # one picture, 6 across and 4 down: 20 covers, a back, the edge of the pages, and the spines, 10 to a pile
HARD = {10: 2.3, 11: 2.4, 13: 2.5, 14: 3.1, 18: 3.5}  # the hardcovers, and how thick they are. War and Peas is the thickest


def novel(m, k, curl=True):
    """One thick novel, flat on its back with its cover up. The title is at -x and the spine at -y. Returns how thick it is."""
    long, wide, hard = 7.8, 5.2, k in HARD
    thick, board, over = HARD.get(k, 1.5 + .13 * (k * 7 % 5)), .13 if hard else .04, .16 if hard else .02
    a, b, edge = long / 2, wide / 2, RUBBER if hard else LENS
    quad = lambda paint, *p, uv=None: (m.quad(paint, *p, uv=uv), setattr(m, "group", m.group + 1))
    # The pages, on the three sides where you see them
    u0, u1, v0, v1 = cell(BOOKS, 21)
    x, y, z0, z1 = a - over, b - over, board, thick - board
    for p, q in (((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))):
        quad(BOOKS[0], (*p, z0), (*q, z0), (*q, z1), (*p, z1), uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    # The back, and the front with its picture. A paperback that has been read curls up at one corner
    m.plank(edge, -a, -b, 0, a, b, board)
    if not hard:
        u0, u1, v0, v1 = cell(BOOKS, 20)
        quad(BOOKS[0], (a, b, -.01), (a, -b, -.01), (-a, -b, -.01), (-a, b, -.01), uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    curl = curl and not hard
    n = 5 if curl else 1
    lift = lambda s, t: 0 if not curl else .5 * max(0, s + t - 1.15) ** 2 * (1 + k % 3)
    at = lambda s, t, up: (-a + long * s, -b + wide * t, thick + lift(s, t) + up)
    u0, u1, v0, v1 = cell(BOOKS, k)
    if hard:
        m.plank(edge, -a, -b, thick - board, a, b, thick)
    for i in range(n):
        for j in range(n):
            s, t, s2, t2 = i / n, j / n, (i + 1) / n, (j + 1) / n
            uv = lambda s, t: (u0 + (u1 - u0) * t, v0 + (v1 - v0) * s)
            m.quad(BOOKS[0], at(s2, t, .03), at(s2, t2, .03), at(s, t2, .03), at(s, t, .03), uv=(uv(s2, t), uv(s2, t2), uv(s, t2), uv(s, t)))
    m.group += 1
    if not hard:
        for i in range(n):
            for j in range(n):
                s, t, s2, t2 = i / n, j / n, (i + 1) / n, (j + 1) / n
                m.quad(edge, at(s, t, -board), at(s, t2, -board), at(s2, t2, -board), at(s2, t, -board))
        m.group += 1
        quad(BOOKS[0], (-x, -y, z1), (x, -y, z1), (x, y, z1), (-x, y, z1), uv=((u0, v1),) * 4)  # the first page, under the curl
    # The spine. On a hardcover it's round
    u0, u1, v0, v1 = cell(BOOKS, 22 + k // 10, (.01, 0))
    v0, v1 = [v0 + (v1 - v0) * (k % 10 + q) / 10 for q in (.03, .97)]
    turns = 6 if hard else 1
    row = [(-b - .02 - (.34 * sin(pi * q / turns) if hard else 0), thick * q / turns, v1 + (v0 - v1) * q / turns) for q in range(turns + 1)]
    for (y0, low, va), (y1, high, vb) in zip(row, row[1:]):
        m.quad(BOOKS[0], (-a, y0, low), (a, y0, low), (a, y1, high), (-a, y1, high), uv=((u0, va), (u1, va), (u1, vb), (u0, vb)))
    m.group += 1
    if hard:  # the two ends of the round part
        for e in (-1, 1):
            for (y0, low, _), (y1, high, _) in zip(row, row[1:]):
                tri = (e * a, -b, thick / 2), (e * a, y0, low), (e * a, y1, high)
                m.tri(edge, *(tri if e < 0 else tri[::-1]))
            m.group += 1
    return thick


def novels(look):
    """Novels to leave lying around. look.seed is which one, or which pile or row."""
    m, rng = Mesh(), random.Random(look.seed * 17 + len(look.pose))
    if look.pose == "pile":
        up, picks = 0, sorted(rng.sample(range(20), 3 + look.seed % 3), key=lambda k: -HARD.get(k, 0))  # the thick ones are at the bottom
        for k in picks:
            start, t, dx, dy, z = len(m.tris), radians(rng.uniform(-16, 16)), rng.uniform(-.5, .5), rng.uniform(-.4, .4), up
            up += novel(m, k, k == picks[-1]) + .05
            m.moved(lambda p: (p[0] * cos(t) - p[1] * sin(t) + dx, p[0] * sin(t) + p[1] * cos(t) + dy, p[2] + z), start)
    elif look.pose == "row":  # standing up, with their spines to -y. The last one leans on the rest
        picks, x = rng.sample(range(20), 7), 0
        for n, k in enumerate(picks):
            start, lean, here = len(m.tris), radians(-13 if n == len(picks) - 1 else 0), x
            thick = novel(m, k, False)
            x += thick + .1
            slip = 7.8 * sin(-lean)
            m.moved(lambda p: (here + slip + p[2] * cos(lean) + (3.9 - p[0]) * sin(lean), p[1], (3.9 - p[0]) * cos(lean) + p[2] * -sin(lean)), start)
        m.moved(lambda p: (p[0] - x / 2, p[1], p[2]))
        low = min(c[2] for t in m.tris for c in t[2])
        m.moved(lambda p: (p[0], p[1], p[2] - low))
    else:
        novel(m, look.seed)
    return m


def hubcap(look):
    """A hub cap, 14 across, flat against whatever it's nailed to. It faces -y. look.crush picks one of three designs."""
    m, tin = Mesh(), look.colour
    n, design = 28, look.crush
    m.lathe(tin, (0, 0, 0), [(0, 7), (-.9, 6.9), (-1.2, 6.3), (-.6, 5.7), (-.7 if design != 1 else -.4, 5.2), (-1.5 if design != 1 else -1.0, 2.6), (-2.1, 2.2), (-2.5, 1.4), (-2.6, 0)], n, "y", 1, True)
    m.lathe(DARK, (0, 0, 0), [(0, 7), (0, 0)], n, "y")  # its back, so you never look through it
    ribs, long, wide = ((10, 2.7, .34), (16, 2.5, .2), (5, 2.9, .75))[design]
    for k in range(ribs):  # spokes, fins, or five fat arms
        t = 2 * pi * k / ribs
        c, d = cos(t), sin(t)
        spot = lambda r, off, y: (r * c - off * d, y, r * d + off * c)
        a, b, e, f = spot(2.4, -wide, -1.6), spot(2.4 + long, -wide * 1.4, -.8), spot(2.4 + long, wide * 1.4, -.8), spot(2.4, wide, -1.6)
        top = [(p[0], p[1] - .55, p[2]) for p in (a, b, e, f)]
        m.quad(tin, *top)
        for p, q, r, s in ((a, b, top[1], top[0]), (b, e, top[2], top[1]), (e, f, top[3], top[2])):
            m.quad(tin, p, q, r, s)
        m.group += 1
    for k in range(5):  # nuts round the middle
        t = 2 * pi * k / 5 + .3
        x, z = 1.75 * cos(t), 1.75 * sin(t)
        m.plank(DARK, x - .22, -2.7, z - .22, x + .22, -2.2, z + .22)
    return m


def tireswing(look):
    """An old tire on a rope, 96 from the ground to the branch."""
    m = Mesh()
    y, z, r = 0, 27, 12.4
    m.lathe(RUBBER, (0, -3.6, z), [(0, 7.6), (0, 10.8), (.9, 12), (3.6, r), (6.3, 12), (7.2, 10.8), (7.2, 7.6), (3.6, 7.0), (0, 7.6)], 22, "y")
    for turn in (-.35, .35):  # two turns of rope round the top
        m.tube("cloth_rope_tileable", [(turn, -4.4, z + 9.6), (turn, -3.9, z + r + .5), (turn, 3.9, z + r + .5), (turn, 4.4, z + 9.6)], .6, 6)
    m.tube("cloth_rope_tileable", [(0, 0, z + r + .2), (.4, 0, z + 34), (0, 0, 96)], .6, 6)
    return m


def planets(look):
    """The solar system, out of painted balls and a coat hanger. It isn't to scale, and one of them is a doorknob."""
    m = Mesh()
    ball = lambda paint, x, y, z, r: m.lathe(paint, (x, y, z), [(-r * cos(pi * k / 8), r * sin(pi * k / 8)) for k in range(9)], 12, "z")
    ball("dea_paint_sun", 0, 0, -16, 4.6)
    m.tube(DARK, [(0, 0, 0), (0, 0, -11.6)], .12, 4)
    for k, (paint, r, far, drop) in enumerate((("dea_paint_brown", 1.1, 8, 14), ("dea_paint_cream", 1.7, 11, 19), ("dea_paint_sea", 1.8, 14, 15), ("dea_paint_red", 1.4, 16, 20), ("dea_paint_orange", 3.4, 19, 17), (CHROME, 2.0, 22, 13))):
        t = 2.4 * k + .5
        x, y = far * cos(t), far * sin(t)
        m.tube(DARK, [(0, 0, -2), (x * .5, y * .5, -.8), (x, y, -2.4)], .14, 4)
        m.tube(DARK, [(x, y, -2.4), (x, y, -drop + r)], .07, 3)
        ball(paint, x, y, -drop, r)
        if k == 4:  # a ring, cut from a tin lid
            rows = [[(x + q * cos(2 * pi * n / 16), y + q * sin(2 * pi * n / 16), -drop + .5 * cos(2 * pi * n / 16)) for q in (4.4, 6.4)] for n in range(17)]
            m.grid("dea_paint_cream", rows)
            m.grid("dea_paint_cream", [row[::-1] for row in rows])
    return m


def can(look):
    """A beer can. look.crush stamps on it."""
    m = Mesh()
    m.lathe(CHROME, (0, 0, 0), [(0, 1.0), (.4, 1.3)], 10, "z")
    m.lathe(look.colour, (0, 0, 0), [(.4, 1.3), (4.3, 1.3)], 10, "z")
    m.lathe(CHROME, (0, 0, 0), [(4.3, 1.3), (4.8, 1.05), (4.6, .9), (4.6, 0)], 10, "z")
    if look.crush:
        m.moved(lambda p: (p[0] * (1 + .5 * sin(p[2] * 1.3)) + .5 * sin(p[2] * 2), p[1] * 1.15, p[2] * .42 + .2 * sin(p[0] * 3) * min(1, p[2])))
    return m


def tin(look):
    """A tin of beans, eaten, with its lid still hanging on."""
    m = Mesh()
    m.lathe(CHROME, (0, 0, 0), [(0, 1.5), (0, 1.7), (.5, 1.7)], 12, "z")
    m.lathe(look.colour, (0, 0, 0), [(.5, 1.66), (3.9, 1.66)], 12, "z")
    m.lathe(CHROME, (0, 0, 0), [(3.9, 1.7), (4.4, 1.7), (4.4, 1.55), (1.2, 1.5), (1.2, 0)], 12, "z")
    for out, core in ((.12, -9), (0, 9)):
        m.grid(CHROME, [[(1.6 + out + .5 * k / 3, 1.5 * e * (1 - .25 * abs(k - 1.5)), 4.4 + 2.8 * k / 3) for e in (-1, 1)] for k in range(4)], (core, 0, 5))
    return m


def bowl(look):
    m = Mesh()
    m.lathe(look.colour, (0, 0, 0), [(0, 4.6), (2.6, 3.9), (2.8, 3.6), (1.2, 3.0), (.8, 0)], 16, "z")
    return m


def free(look):
    """One of the free models. look.source is which, for one that comes in two colours."""
    return Ready(look.source)


# --- Simple shapes for bullets to hit -----------------------------------------------------
# The game tests a shot against every triangle, so the big models get a rough copy of themselves that is never drawn.
# Its paints are Treyarch's, and say what each part is made of

METAL, PANES, TIRES, SOFT, BLOCKS = (f"bullet_collision_{n}" for n in ("metalcar", "glasscar", "rubber", "cushion", "concrete"))


def extrude(m, paint, outline, y0, y1):
    """A side outline of (x, z) points without dents, as thick as y0 to y1."""
    mid = (sum(p[0] for p in outline) / len(outline), (y0 + y1) / 2, sum(p[1] for p in outline) / len(outline))
    m.grid(paint, [[(x, y, z) for x, z in [*outline, outline[0]]] for y in (y0, y1)], mid)
    for y in (y0, y1):
        m.grid(paint, [[(x, y, z) for x, z in [*outline, outline[0]]], [(mid[0], y, mid[2])] * (len(outline) + 1)], mid)


def tires(m, spots, r, y0, y1):
    for x in spots:
        for s in (-1, 1):
            m.plank(TIRES, x - r * .9, min(s * y0, s * y1), 0, x + r * .9, max(s * y0, s * y1), r * 1.95)


def car_hit(model, look):
    m, c, bed = Mesh(), model.car, model.bed
    half, w, front = c.long / 2, c.wide / 2, c.house[0]
    glass = lambda name: look.glass(name) == GLASS

    def body(x0, x1):
        rows = []
        for x in sorted({x0, x1, *(x for x, _ in c.top if x0 < x < x1)}):
            top, near = along(c.top, x), .93 if abs(x) > half - 1 else 1
            half_ring = [(w * .96 * near, c.sill), (w * near, c.line), (w * .97 * near, top)]
            rows.append([(x, y, z) for y, z in [*half_ring, *((-y, z) for y, z in half_ring[::-1]), half_ring[0]]])
        core = ((x0 + x1) / 2, 0, (c.sill + c.line) / 2)
        m.grid(METAL, rows, lambda q: (q[0], 0, core[2]))
        for row in (rows[0], rows[-1]):
            m.grid(METAL, [row, [(row[0][0], 0, core[2])] * len(row)], core)
    if bed:
        body(bed[1], half)
        top = along(c.top, bed[0])
        m.plank(METAL, bed[0], -w, c.sill, bed[1], w, bed[2])
        m.plank(METAL, -half, -w * .96, c.sill, bed[0], w * .96, top)
        for s in (-1, 1):
            m.plank(METAL, bed[0], min(s * w, s * (w - 4)), bed[2], bed[1], max(s * w, s * (w - 4)), top)
    else:
        body(-half, half)
    x0, x3, x1, x2, w0, w1 = c.house
    z0, z3 = along(c.top, x0) - .8, along(c.top, x3) - .8
    at = lambda x_low, x_high, y, t, z_low: (mix(x_low, x_high, t), mix(y * w0, y * w1, t), mix(z_low, c.roof, t))
    core = ((x1 + x2) / 2, 0, (z0 + c.roof) / 2 - 4)
    ring = lambda t: [at(x0, x1, -1, t, z0), at(x0, x1, 1, t, z0), at(x3, x2, 1, t, z3), at(x3, x2, -1, t, z3), at(x0, x1, -1, t, z0)]
    m.grid(METAL, [ring(0), ring(1)], core)
    m.grid(METAL, [ring(1), [(core[0], 0, c.roof + 1)] * 5], core)

    def window(name, corners):
        if glass(name):
            n = unit(cross(add(corners[1], corners[0], -1), add(corners[3], corners[0], -1)))
            n = n if dot(n, add(corners[0], core, -1)) > 0 else tuple(-v for v in n)
            a, b, c_, d = (add(p, n, .5) for p in corners)
            m.grid(PANES, [[a, b], [d, c_]], core)
    for name, x_low, x_high, z_low in (("front", x0, x1, z0), ("back", x3, x2, z3)):
        window(name, [at(x_low, x_high, y * .88, t, z_low) for y, t in ((-1, .08), (1, .08), (1, .9), (-1, .9))])
    for n, (a0, a1, b0, b1) in enumerate(c.stops):
        for s in (-1, 1):
            window(f"side{n}", [(mix(p, q, t), s * mix(w0, w1, t), mix(z0, c.roof - 2, t)) for p, q, t in ((a0, a1, .07), (b0, b1, .07), (b0, b1, .9), (a0, a1, .9))])
    tires(m, c.wheels, c.tire, w - 9, w - 1)
    return m


def home_hit(model, look):
    """The camper and the RVs: their outline, with a real hole where the hatch is."""
    m, w, line = Mesh(), model.wide, model.line
    if look.hatch:
        _, x0, z0, x1, z1 = model.hole
        low, high = min(z for _, z in line), max(z for _, z in line)
        extrude(m, METAL, hull_of([p for p in line if p[0] < x0] + [(x0, low), (x0, high)]), -w, w)
        extrude(m, METAL, hull_of([p for p in line if p[0] > x1] + [(x1, low), (x1, high)]), -w, w)
        m.plank(METAL, x0, -w, low, x1, w, z0)
        m.plank(METAL, x0, -w, z1, x1, w, high)
        m.plank(METAL, x0, -w + 44, z0, x1, w, z1)
        m.plank(METAL, x0 - 4, -w - 13, z0 - 2.4, x1 + 4, -w, z0)
    else:
        extrude(m, METAL, line, -w, w)
    for s, y, x0, z0, x1, z1 in model.panes:
        m.grid(PANES, [[(x0, s * (y + 1), z0), (x1, s * (y + 1), z0)], [(x0, s * (y + 1), z1), (x1, s * (y + 1), z1)]], (0, 0, 50))
    tires(m, model.axles, model.tread, w - 12, w - 1)
    for x, y in model.blocks:
        m.plank(BLOCKS, x - 8, y - 4, 0, x + 8, y + 4, 22)
    return m


def hull_of(points):
    """The outline round some (x, z) points, in order."""
    mid = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
    return sorted(points, key=lambda p: atan2(p[1] - mid[1], p[0] - mid[0]))


def boat_hit(model, look):
    m, up = Mesh(), 20 if look.trailer else 3
    rows = []
    for t, y, low, high in ((0, 33, 1, 14), (.42, 37, 1, 14), (.58, 34, 1, 14), (.6, 33.5, 1, 31), (.8, 22, 8, 33), (1, 1, 27, 35)):
        ring = [(y, up + high), (y * .82, up + low + 7), (0, up + low), (-y * .82, up + low + 7), (-y, up + high), (y, up + high)]
        rows.append([(-92 + 184 * t, a, b) for a, b in ring])
    m.grid(METAL, rows, lambda q: (q[0], 0, up + 12 + max(0, q[0]) * .15))
    m.grid(METAL, [rows[0], [(-92, 0, up + 8)] * 6], (0, 0, up + 8))
    for s in (-1, 1):
        m.plank(METAL, -92, min(s * 33, s * 36.5), up + 14, 15, max(s * 33, s * 36.5), up + 29)
    for x in (-62, -22):
        m.plank(SOFT, x - 3, -30, up + 14, x + 16, 30, up + 24)
    m.plank(METAL, -110, -6, up + 26, -92, 6, up + 48)
    if look.trailer:
        tires(m, (-22,), 11, 32, 38)
        m.plank(METAL, -78, -21, 13, 120, 21, 17)
    return m


def mattress_hit(model, look):
    m = Mesh()
    m.plank(SOFT, -37.5, -look.wide / 2, 0, 37.5, look.wide / 2, 7)
    return m


def cat_hit(model, look):
    m = Mesh()
    for box in {"sit": ((-8, -6, 0, 6, 6, 14), (.8, -4.4, 14, 9, 4.4, 22)), "loaf": ((-9.4, -5.8, 0, 8.6, 5.8, 10.4), (5, -4.4, 8, 13, 4.4, 16)),
                "stand": ((-9, -4, 0, 9, 4, 15), (7.6, -4.4, 13.5, 15.6, 4.4, 21)), "flop": ((-10, -4.4, 0, 9, 4.4, 8), (7.6, 2.5, 0, 15.6, 10.5, 8.8))}[look.pose]:
        m.plank(SOFT, *box)
    return m


def picnic_hit(model, look):
    m = Mesh()
    wood = "bullet_collision_wood"
    for box in ((-58, -16.4, 28, 58, 16.4, 31), (-57, -29, 13, 57, -17.6, 18.4), (-57, 17.6, 13, 57, 29, 18.4), (-42, -16, 0, -36, 16, 28), (36, -16, 0, 42, 16, 28)):
        m.plank(wood, *box)
    return m


def yarn_hit(model, look):
    m = Mesh()
    m.plank(SOFT, -8.2, -8.2, 1, 8.2, 8.2, 19)
    return m


def free_hit(model, look):
    m = Mesh()
    for k in range(0, len(model.rough), 3):
        m.tri(f"bullet_collision_{look.feel}", *map(tuple, model.rough[k:k + 3]))
    return m


def mouse_hit(model, look):
    m = Mesh()
    m.plank(SOFT, -7.4, -3.6, 0, 7.6, 3.6, 7.2)
    return m


HITS = {cat: cat_hit, yarn: yarn_hit, mouse: mouse_hit, free: free_hit, sedan: car_hit, coupe: car_hit, wagon: car_hit, hatch: car_hit, pickup: car_hit, van: car_hit, camper: home_hit, rv: home_hit, boat: boat_hit, mattress: mattress_hit, picnic: picnic_hit}


# --- What each one looks like -------------------------------------------------------------

class Look:
    """The choices for one model. Anything not given is the ordinary version."""
    def __init__(self, shape, paint=None, bad=(), **more):
        self.shape, self.paint = shape, paint or {}
        self.vinyl = self.caps = self.sign = self.beacon = self.load = self.hatch = self.trailer = False
        self.blind, self.droop, self.flats, self.wide, self.sag, self.seed, self.crush = (0, 0), 0.0, (), 39, 1.6, 1, 0
        self.colour, self.other = "", ""  # for small things that only use ordinary paints, and have no picture of their own
        self.pose = ""  # what a cat is doing
        self.source, self.feel = "", "plastic"  # for free models: which one it is, and what a bullet makes of it
        self.bad = dict(bad)  # windows that aren't glass any more
        for k, v in more.items():
            assert hasattr(self, k), k
            setattr(self, k, v)

    def glass(self, name):
        return self.bad.get(name, GLASS)


TAPED, GONE = "dea_plastic_sheet", DARK
LOOKS = {
    # Lived with
    "sedan_sage": Look(sedan, dict(paint="#8a9a78", odd="#7b4a37", oddbox=(-11.5, 9, 28, 39), age=.95, fade=.66, seed=3), {"side1": TAPED}, droop=3.4, blind=(1, 1), flats=((False, -1),)),
    "sedan_gold": Look(sedan, dict(paint="#a98d4f", age=.72, fade=.5, seed=8), vinyl=True, caps=True),
    "sedan_cab": Look(sedan, dict(paint="#d08a1e", second="#e4dcc4", line=22, age=.80, fade=.55, seed=12), sign=True),
    "wagon_tan": Look(wagon, dict(paint="#b7a684", wood=1, age=.82, fade=.58, seed=21), load=True, blind=(1, 0)),
    "hatch_red": Look(hatch, dict(paint="#8f2f26", odd="#c9c6bb", oddbox=(-19, 8, 22, 37), age=.92, fade=.72, seed=31), flats=((True, 1),), droop=2.2),
    "hatch_blue": Look(hatch, dict(paint="#5b7f97", age=.84, fade=.6, seed=36), {"side1": TAPED}, caps=True),
    "pickup_two": Look(pickup, dict(paint="#4f7f8c", second="#d9d2bd", line=30, age=.90, fade=.6, seed=41), load=True, caps=True),
    "van_brown": Look(van, dict(paint="#6b4a33", second="#c98a3a", line=30, age=.84, fade=.55, seed=51), {"side1": None, "side2": None}, load=True),
    "coupe_black": Look(coupe, dict(paint="#0c0d10", odd="#3a3e44", oddbox=(26, 9, 62, 30), age=.40, fade=.30, clean=.72, seed=14), droop=1.2),
    "sedan_blue": Look(sedan, dict(paint="#4b6a86", second="#c8c6b8", line=24, age=.86, fade=.62, seed=17), caps=True, blind=(-1, 0)),
    "sedan_rust": Look(sedan, dict(paint="#8d5a3b", odd="#c4beb0", oddbox=(-48, 9, -13, 39), age=1.05, fade=.7, seed=19), {"back": TAPED}, flats=((True, -1),), droop=2),
    "wagon_green": Look(wagon, dict(paint="#54694f", second="#c9c2a6", line=30, age=.88, fade=.62, seed=24), caps=True),
    "hatch_yellow": Look(hatch, dict(paint="#c9a23c", odd="#6c7f8a", oddbox=(25, 8, 62, 35), age=.86, fade=.62, seed=33), caps=True),
    "pickup_rust": Look(pickup, dict(paint="#7d3b2c", second="#b9ab8c", line=31, age=1.02, fade=.68, seed=44), blind=(1, 0), droop=1.6),
    "van_white": Look(van, dict(paint="#cfcabb", second="#7c93a0", line=27, age=.90, fade=.5, seed=54), {"side1": None, "side2": None}, blind=(-1, 0)),
    "kart_tub": Look(kart),
    # Dead
    "sedan_wreck": Look(sedan, dict(paint="#7d8c94", age=1.25, fade=.8, seed=61), {"front": GONE, "side0": "open", "side1": GONE}, flats=((True, 1), (True, -1), (False, 1), (False, -1)), droop=6, blind=(-1, 0)),
    "sedan_flat": Look(sedan, dict(paint="#5c2f2a", age=1.2, fade=.7, seed=66), {k: GONE for k in ("front", "side0", "side1", "back")}, crush=5),
    "wagon_flat": Look(wagon, dict(paint="#47604a", age=1.2, fade=.75, seed=71), {k: GONE for k in ("front", "side0", "side1", "side2", "back")}, crush=9),
    "hatch_flat": Look(hatch, dict(paint="#8a6f3a", age=1.3, fade=.8, seed=76), {k: GONE for k in ("front", "side0", "side1", "back")}, crush=14),
    # Homes, a kitchen and boats
    "camper_mint": Look(camper, dict(paint="#d9d3bf", second="#5f9c92", third="#3c4a4c", band=(22, 46, 49, 51.5), ribs=4.5, age=.62, fade=.5, seed=81), {"side36": TAPED}),
    "rv_stripe": Look(rv, dict(paint="#d8cfb6", second="#9a5a2c", third="#c98a3a", band=(42, 50, 52, 55), ribs=6, age=.60, fade=.5, seed=91), {"-1-92": TAPED}, caps=True),
    "rv_burger": Look(rv, dict(paint="#2f6f73", second="#d9772b", third="#e6dcc0", band=(34, 43, 45, 48), ribs=6, age=.62, fade=.5, seed=96), hatch=True, droop=3),
    "boat_red": Look(boat, dict(paint="#ddd8ca", second="#8d2c25", line=41, age=.45, fade=.5, seed=101), trailer=True, flats=((True, 1),)),
    "boat_green": Look(boat, dict(paint="#d5d0be", second="#2f5f4c", line=24, age=.50, fade=.6, seed=106)),
    "mattress_stripe": Look(mattress, dict(paint="#d8cdb8", second="#6f8aa3", pattern=0, seed=2)),
    "mattress_flower": Look(mattress, dict(paint="#d9c9b4", second="#b9707a", pattern=1, seed=5), wide=54, sag=2.2, seed=3),
    "can_red": Look(can, colour="dea_paint_red"), "can_green": Look(can, colour="dea_paint_green"), "can_flat": Look(can, colour="dea_paint_blue", crush=1),
    "bean_tin": Look(tin, colour="dea_paint_orange"), "dog_bowl": Look(bowl, colour="dea_paint_blue"),
    "flamingo": Look(flamingo), "lobster_trap": Look(lobster_trap), "cheeseburger": Look(cheeseburger), "lander": Look(lander),
    **{f"cat_{n}": Look(cat, colour=f"dea_fur_{a}", other=f"dea_fur_{b}", pose=pose) for n, a, b, pose in (
        ("orange", "orange", "cream", "sit"), ("tux", "black", "white", "sit"), ("grey", "grey", "white", "sit"), ("night", "black", "black", "loaf"), ("toast", "brown", "cream", "loaf"),
        ("ginger", "orange", "white", "loaf"), ("smoke", "grey", "grey", "stand"), ("milk", "white", "orange", "stand"), ("custard", "cream", "white", "flop"), ("marmalade", "orange", "cream", "flop"))},
    **{f"yarn_{n}": Look(yarn, colour=f"dea_wool_{n}", other=f"dea_wool_{n}_2", seed=k + 3) for k, n in enumerate(("pink", "blue", "yellow", "green"))},
    "mouse_grey": Look(mouse, colour="dea_fur_grey"), "mouse_pink": Look(mouse, colour="dea_wool_pink"),
    "buoy_orange": Look(buoy, colour="dea_paint_orange", other="dea_plastic_white"), "buoy_green": Look(buoy, colour="dea_plastic_white", other="dea_paint_green"),
    "picket": Look(picket, colour="dea_boards_white"), "picket_broken": Look(picket, colour="dea_boards_white", crush=1), "lattice": Look(lattice, colour="dea_boards_white"),
    "hubcap_spokes": Look(hubcap, colour=CHROME), "hubcap_fins": Look(hubcap, colour="t7_metal_bare_chrome_brushed", crush=1), "hubcap_arms": Look(hubcap, colour="t7_metal_paint_worn_grey", crush=2),
    "grill_red": Look(grill, colour="dea_paint_maroon", pose="open", seed=1), "grill_green": Look(grill, colour="dea_paint_green", pose="shut", seed=2), "grill_black": Look(grill, colour=DARK, pose="shut", seed=3),
    "grill_bare": Look(grill, colour="dea_paint_teal", pose="bare", seed=4), "grill_dead": Look(grill, colour=RUSTY, pose="dead", seed=5), "grill_gutted": Look(grill, colour="dea_paint_orange", pose="dead", seed=1, crush=1),
    "lid_red": Look(grill_lid, colour="dea_paint_maroon"), "lid_rust": Look(grill_lid, colour=RUSTY), "lid_blue": Look(grill_lid, colour="dea_paint_blue"),
    "kettle_black": Look(kettle, colour="t7_metal_paint_worn_grey_dk", pose="shut"), "kettle_orange": Look(kettle, colour="dea_paint_orange", pose="open"),
    "movies": Look(goods, pose="movies", seed=5), "smokes": Look(goods, pose="smokes", seed=8),
    **{f"dvd_{k + 1:02}": Look(dvd, pose="flat", seed=k) for k in range(18)}, "dvd_back": Look(dvd, pose="back", seed=6), "dvd_open": Look(dvd, pose="open"), **{f"dvd_pile_{k}": Look(dvd, pose="pile", seed=k) for k in (1, 2, 3)},
    **{f"novel_{k + 1:02}": Look(novels, pose="flat", seed=k) for k in range(20)}, **{f"novel_pile_{k}": Look(novels, pose="pile", seed=k) for k in (1, 2, 3)}, **{f"novel_row_{k}": Look(novels, pose="row", seed=k) for k in (1, 2)},
    "picnic": Look(picnic), "tool_mailbox": Look(tool_mailbox, colour="dea_paint_blue"), "basket": Look(basket), "rod_red": Look(fishing_rod, colour="dea_paint_red"), "rod_sea": Look(fishing_rod, colour="dea_paint_sea"),
    "lawnmower": Look(free, source="lawnmower", feel="metal"),
    "coupe_mean": Look(free, source="coupe_mean", feel="metalcar"), "stick": Look(stick),
    "roadster_red": Look(free, source="roadster_red", feel="metalcar"), "steel_pickup": Look(free, source="steel_pickup", feel="metalcar"), "camper_van": Look(free, source="camper_van", feel="metalcar"),
    **{n: Look(free, source=n, feel="metal") for n in ("grill_gas", "grill_kettle", "grill_barrel", "turntables", "microphone", "lawn_chair")}, **{n: Look(free, source=n) for n in ("welding_mask", "boombox", "cooler", "pet_carrier", "party_speaker")},
    "duchess": Look(free, source="duchess", feel="metalcar"),  # the car somebody lives in, outside Julian's
    "quilt": Look(quilt, seed=4), "tire_swing": Look(tireswing), "planets": Look(planets),
    "mattress_plain": Look(mattress, dict(paint="#cbb994", second="#cbb994", pattern=2, seed=9), sag=2.6, seed=6),
    # Free ones, from Poly Haven
    "gnome": Look(free, source="gnome", feel="ceramic"), "old_tv": Look(free, source="old_tv"), "sofa_brown": Look(free, source="sofa_brown", feel="cushion"),
    "chair_white": Look(free, source="chair_white"), "chair_green": Look(free, source="chair_white"), "covered_car": Look(free, source="covered_car", feel="cloth"),
}
# Treyarch's own garbage bags, in colours they don't come in: {our name: (their model, the paint it wears, ours instead)}
BAG = "mtl_p7_trash_bag_white"
REPAINTED = {"bag_black": ("p7_trash_bag_large_01_green", BAG, "dea_bag_black"), "bag_lean": ("p7_trash_bag_large_02_green", BAG, "dea_bag_black"), "bag_wide": ("p7_trash_bag_large_03_green", BAG, "dea_bag_black"),
             "bag_slump": ("p7_trash_bag_large_04_green", BAG, "dea_bag_black")}


def build(name):
    """A finished model, and what tools/paint.html needs to know to paint it."""
    look = LOOKS[name]
    m = look.shape(look)
    if look.crush and m.car:
        crushed(m, look.crush)
    return m, look


def build_hit(name):
    """The rough copy that bullets hit, or None if the model is simple enough without one."""
    look = LOOKS[name]
    if look.shape not in HITS:
        return None
    m = HITS[look.shape](look.shape(look), look)
    if look.crush:
        crushed(m, look.crush, wheels=True)
        m.tris = [t for t in m.tris if t[0] != TIRES]
    return m

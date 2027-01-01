"""Gives our cats real fur. Higgsfield gets a cat's shape and its pattern right, but paints no hairs, so it looks like china.

   py tools/fur.py              every cat in the list below that hasn't got its fur yet
   py tools/fur.py again        all of them, after a change to this page
   py tools/fur.py tux calico   only these

It reads free-models/higgsfield/cats/<name>.glb and writes <name>_fur.glb next to it, which tools/free_models.py uses. The
first kind can't be downloaded again, so it's never changed. Blender does the work, out of sight, three cats at a time.

Hair on a cat grows away from its nose: back over its head, along its body to the tail, and down its legs. So this measures how
far every spot is from the nose, walking over the skin, and draws fine strands in the direction that number grows. They go in
the colour, in the bumps and in the shine, on top of the pattern the cat already has. The strands are worked out from where a
spot is on the cat and not from where it is in the picture, so they run on over the seams.
"""
import heapq
import subprocess
import sys
from pathlib import Path

CATS = Path(__file__).resolve().parents[1] / "free-models" / "higgsfield" / "cats"
LONG = 22.0  # how long a cat is here, in inches, so that hairs have the right size whatever the size in the file

# flat: it lies down, and came out tilted. nose: where its nose is, as shares of its width, length and height, for one where it
# isn't simply the part furthest forward. hair: how long its hairs are. dark and rich: what to multiply its colours with, and how
# strong to make them, because the sun washes them out. smooth: how often to smooth its body. tris: how many triangles to keep.
# bumpy: how deep the gaps between its hairs are. streaks: how much lighter and darker single hairs are
USUAL = dict(flat=False, nose=None, hair=1.0, dark=.86, rich=1.12, smooth=0, tris=5000, size=2048, bumpy=.08, streaks=1.0)
LITTER = {
    "orange": {}, "tux": dict(dark=1), "grey": dict(hair=.8, rich=1), "calico": dict(bumpy=.06, streaks=.7),
    "night": dict(dark=1), "toast": dict(dark=1), "point": {},
    "smoke": dict(rich=1), "milk": dict(dark=.84, hair=.75, bumpy=.045, streaks=.45), "tortie": dict(dark=1),
    "custard": dict(flat=True, nose=(.13, .02, .2)), "curl": dict(rich=1, nose=(.33, 0, .2)),
}


# --- In Blender ---------------------------------------------------------------------------

def unit(v):
    import numpy as np
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def noise(p, seed):
    """Smooth random numbers from -1 to 1 for points in space."""
    import numpy as np
    table = np.random.default_rng(seed).uniform(-1, 1, (64, 64, 64)).astype(np.float32)
    low = np.floor(p)
    t = (p - low).astype(np.float32)
    t = t * t * (3 - 2 * t)
    i = low.astype(np.int32) & 63
    j = (i + 1) & 63
    out = np.zeros(len(p), np.float32)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
                out += w * table[(j if a else i)[:, 0], (j if b else i)[:, 1], (j if c else i)[:, 2]]
    return out


def load(image):
    import numpy as np
    w, h = image.size
    a = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3]  # rows run from the bottom, like v


def sample(picture, uv):
    """The picture's colour at each spot, blended between its dots."""
    import numpy as np
    h, w = picture.shape[:2]
    x, y = uv[:, 0] % 1 * w - .5, uv[:, 1] % 1 * h - .5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - i)[:, None].astype(np.float32), (y - j)[:, None].astype(np.float32)
    at = lambda a, b: picture[np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)]
    return (at(i, j) * (1 - fx) + at(i + 1, j) * fx) * (1 - fy) + (at(i, j + 1) * (1 - fx) + at(i + 1, j + 1) * fx) * fy


def behind(skin, name):
    links = list(skin.inputs[name].links)
    while links:
        node = links.pop(0).from_node
        if node.type == "TEX_IMAGE":
            return node.image
        links += [link for socket in node.inputs for link in socket.links]


def drawn(flat, size):
    """Which triangle each dot of the picture is in, and where in it."""
    import numpy as np
    face, where = np.full((size, size), -1, np.int32), np.zeros((size, size, 3), np.float32)
    for k, t in enumerate(flat * size - .5):
        low, high = np.maximum(np.floor(t.min(0) - 1).astype(int), 0), np.minimum(np.ceil(t.max(0) + 1).astype(int), size - 1)
        x, y = np.meshgrid(np.arange(low[0], high[0] + 1), np.arange(low[1], high[1] + 1))
        (ax, ay), (bx, by), (cx, cy) = t
        whole = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(whole) < 1e-9:
            continue
        b, c = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / whole, ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / whole
        a = 1 - b - c
        inside = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4)
        face[y[inside], x[inside]] = k
        where[y[inside], x[inside]] = np.stack([a, b, c], -1)[inside]
    return face, where


def spread(pictures, filled, far):
    """Carry the colours at the edge of every piece on past it, so nothing shines through at the seams from far away."""
    import numpy as np
    filled = filled.copy()
    for _ in range(far):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            near = np.roll(filled, (dy, dx), (0, 1))
            new = near & ~filled
            for p in pictures:
                p[new] = np.roll(p, (dy, dx), (0, 1))[new]
            filled |= new
    for p in pictures:
        p[~filled] = p[filled].mean(0)


def across(flat, corner):
    """For every triangle, which way right and up in its picture are on the model."""
    import numpy as np
    e1, e2 = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]
    u1, u2 = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]
    d = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]
    d = np.where(np.abs(d) < 1e-12, 1e-12, d)[:, None]
    return (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / d, (e2 * u1[:, :1] - e1 * u2[:, :1]) / d


def bad_patches(was, tri, corner, far, picture, limit=.10):
    """Small pieces of the old picture in a colour that doesn't belong there. The engine leaves a few where it couldn't see.
    Gives those triangles, and the colour each corner gets from the good ones around it, with how much they count."""
    import numpy as np
    count = len(tri)
    top = np.arange(count)

    def root(k):
        while top[k] != k:
            top[k] = top[top[k]]
            k = top[k]
        return k
    edges, beside = {}, [[] for _ in range(count)]
    for k in range(count):
        for a in range(3):
            b = (a + 1) % 3
            p, q = tri[k, a], tri[k, b]
            here = (tuple(np.round(was[k, a], 5)), tuple(np.round(was[k, b], 5)))
            key, here = ((p, q), here) if p < q else ((q, p), here[::-1])
            for other, there in edges.setdefault(key, []):
                if here == there:
                    top[root(k)] = root(other)
                beside[k].append(other)
                beside[other].append(k)
            edges[key].append((k, here))
    piece = np.array([root(k) for k in range(count)])
    area = np.linalg.norm(np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]), axis=1) / 2
    colour = np.mean([sample(picture, (was * np.array(w)[None, :, None]).sum(1)) for w in ((.34, .33, .33), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6))], 0)
    size = np.bincount(piece, area, count)
    bad = np.zeros(count, bool)
    for p in np.unique(piece[(size[piece] < 2.2) & (far[tri].min(1) > 4.5)]):
        mine = np.flatnonzero(piece == p)
        near = [k for m in mine for k in beside[m] if piece[k] != p and size[piece[k]] > size[p]]
        if near and np.abs(np.average(colour[mine], 0, area[mine]) - np.median(colour[near], 0)).max() > limit:
            bad[mine] = True
    total, weight = np.zeros((len(far), 3)), np.zeros(len(far))
    for k in range(3):
        np.add.at(total, tri[~bad, k], colour[~bad] * area[~bad, None])
        np.add.at(weight, tri[~bad, k], area[~bad])
    return bad, total, weight


def groom(name, cat):
    """One cat, from start to finish."""
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    size = cat["size"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(CATS / f"{name}.glb"))
    parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = o = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = o.data

    # One skin without seams, so the hair can be followed all the way round
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(o.dimensions) * 1e-5)
    for _ in range(cat["smooth"]):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if cat["flat"]:  # lay it down the way it's lowest
        at = np.array([v.co for v in bm.verts])
        best = (9e9, (0.0, 0.0))
        for step, reach in ((6, 54), (1, 5)):
            a0, b0 = best[1]
            for a in np.arange(a0 - reach, a0 + reach + 1, step):
                for b in np.arange(b0 - reach, b0 + reach + 1, step):
                    turn = np.array(Matrix.Rotation(np.radians(a), 3, "X") @ Matrix.Rotation(np.radians(b), 3, "Y"))
                    best = min(best, (float(np.ptp(at @ turn[2])), (float(a), float(b))))
        bmesh.ops.transform(bm, verts=bm.verts, matrix=(Matrix.Rotation(np.radians(best[1][0]), 3, "X") @ Matrix.Rotation(np.radians(best[1][1]), 3, "Y")).to_4x4())
        print(f"FUR {name}: laid flat, {best[1][0]:.0f} and {best[1][1]:.0f} degrees")
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.shade_smooth()
    old_skin = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pictures = {k: load(behind(old_skin, k)) for k in ("Base Color", "Normal")}

    def read(mesh):
        """Its triangles, its corners in inches, and where each is in its picture."""
        count = len(mesh.polygons)
        tri, spots, uv = np.empty(count * 3, np.int32), np.empty(len(mesh.vertices) * 3, np.float32), np.empty(count * 6, np.float32)
        mesh.loops.foreach_get("vertex_index", tri)
        mesh.vertices.foreach_get("co", spots)
        mesh.uv_layers.active.uv.foreach_get("vector", uv)
        return tri.reshape(-1, 3), (spots.reshape(-1, 3) - low) * grow, uv.reshape(-1, 3, 2)

    def outward(tri, spots):
        corner = spots[tri]
        normal = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
        out = np.zeros_like(spots)
        for k in range(3):
            np.add.at(out, tri[:, k], normal)
        return corner, normal, unit(out)
    box = np.array([v.co for v in me.vertices])
    low, grow = box.min(0), LONG / float(np.ptp(box, 0)[:2].max())
    tri, spots, was = read(me)
    corner, normal, out = outward(tri, spots)
    wide = spots.max(0)

    # A lighter copy for the game, with a picture of its own
    light = o.copy()
    light.data = me.copy()
    bpy.context.collection.objects.link(light)
    bpy.ops.object.select_all(action="DESELECT")
    light.select_set(True)
    bpy.context.view_layer.objects.active = light
    if len(tri) > cat["tris"]:
        light.modifiers.new("less", "DECIMATE").ratio = cat["tris"] / len(tri)
        bpy.ops.object.modifier_apply(modifier="less")
    lm = light.data
    while lm.uv_layers:
        lm.uv_layers.remove(lm.uv_layers[0])
    lm.uv_layers.new(name="fur")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.uv.smart_project(angle_limit=np.radians(70), island_margin=.003, area_weight=0, correct_aspect=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    lm = light.data
    lm.shade_smooth()
    tri2, spots2, now = read(lm)
    corner2, _, out2 = outward(tri2, spots2)

    # How far every spot is from the nose, over the skin
    if cat["nose"]:
        nose = int(np.linalg.norm(spots - np.array(cat["nose"]) * wide, axis=1).argmin())
    else:  # the front is -y
        nose = int(np.where(spots[:, 2] > wide[2] * .55, spots[:, 1], 1e9).argmin())
    beside = [dict() for _ in spots]
    for a, b in np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]):
        beside[a][b] = beside[b][a] = float(np.linalg.norm(spots[a] - spots[b]))
    far, todo = np.full(len(spots), 1e9), [(0.0, nose)]
    far[nose] = 0
    while todo:
        d, a = heapq.heappop(todo)
        if d <= far[a]:
            for b, step in beside[a].items():
                if d + step < far[b]:
                    far[b] = d + step
                    heapq.heappush(todo, (d + step, b))
    far = np.where(far > 1e8, np.median(far), far)
    one, two = (np.array(v) for v in zip(*((a, b) for a, near in enumerate(beside) for b in near)))
    many = np.bincount(one, minlength=len(spots)).clip(1)

    def eased(values, times):
        for _ in range(times):
            total = np.zeros_like(values)
            np.add.at(total, one, values[two])
            values = .5 * values + .5 * (total.T / many).T
        return values
    far = eased(far, 6)
    e1, e2, n = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0], unit(normal)
    d1, d2 = far[tri[:, 1]] - far[tri[:, 0]], far[tri[:, 2]] - far[tri[:, 0]]
    double = np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    steep = (np.cross(e2, n) * d1[:, None] + np.cross(n, e1) * d2[:, None]) / double
    flow = np.zeros_like(spots)
    for k in range(3):
        np.add.at(flow, tri[:, k], steep * double)
    for _ in range(4):
        flow = eased(unit(flow), 4)
        flow -= out * (flow * out).sum(1, keepdims=True)
    flow = unit(flow)

    # Every dot of the new picture: where it is on the light cat, and the same spot on the full one
    face, where = drawn(now, size)
    filled = face >= 0
    f2, w2 = face[filled], where[filled][..., None]
    at, up2 = (spots2[tri2[f2]] * w2).sum(1), unit((out2[tri2[f2]] * w2).sum(1))
    find = BVHTree.FromPolygons([Vector(v) for v in spots.tolist()], tri.tolist(), all_triangles=True).find_nearest
    hits = [find(p) for p in at.tolist()]
    f = np.fromiter((h[2] for h in hits), np.int32, len(hits))
    spot = np.array([h[0][:] for h in hits], np.float32)
    a, b, c = corner[f, 0], corner[f, 1], corner[f, 2]
    nn = (normal[f] ** 2).sum(1).clip(1e-12)
    wb, wc = (np.cross(spot - a, c - a) * normal[f]).sum(1) / nn, (np.cross(b - a, spot - a) * normal[f]).sum(1) / nn
    w = np.clip(np.stack([1 - wb - wc, wb, wc], 1), 0, 1)[..., None].astype(np.float32)
    w /= w.sum(1, keepdims=True)
    blend = lambda values: (values[tri[f]] * w).sum(1)
    up, grows, away = unit(blend(out)), blend(flow), blend(far[:, None])[:, 0]
    paper = (was[f] * w).sum(1)

    lean = (noise(at * .55, 1) * .30 + noise(at * 1.7, 2) * .20)[:, None]  # no two tufts lie quite the same way
    grows = unit(grows + np.cross(up, grows) * lean)
    short = np.clip((away - .4) / 7, .14, 1) * cat["hair"]  # hardly any on its face, longer on its body

    def strands(thick, long, seed, steps):
        """Noise, smeared out along the hair."""
        total = np.zeros(len(at), np.float32)
        for t in np.linspace(-.5, .5, steps):
            total += noise((at + grows * (t * long * short)[:, None]) / thick, seed) * (1 - abs(t))
        return total / total.std()
    fine, tuft = strands(.062, .8, 3, 13), strands(.2, 1.5, 5, 9)
    furry = np.clip((away - .5) / 3.2, 0, 1) * .75 + .25  # its eyes and nose stay clean

    colour = sample(pictures["Base Color"], paper)
    bad, total, weight = bad_patches(was, tri, corner, far, pictures["Base Color"])
    for _ in range(12):  # spots in the middle of a bad patch take their colour from the edge of it
        empty = weight == 0
        more, much = np.zeros_like(total), np.zeros_like(weight)
        np.add.at(more, one, total[two])
        np.add.at(much, one, weight[two])
        total[empty], weight[empty] = more[empty], much[empty]
    wrong = bad[f]
    colour[wrong] = blend(total / np.maximum(weight, 1e-9)[:, None])[wrong]
    grey = colour.mean(1, keepdims=True)
    colour = np.clip(grey + (colour - grey) * cat["rich"], 0, 1) * cat["dark"]
    colour = np.clip(colour * (1 + furry * cat["streaks"] * (.095 * fine + .04 * tuft))[:, None] ** np.array([.92, 1.0, 1.10]), 0, 1)  # the dips between hairs are a little warmer

    # Its own bumps, turned to fit the new picture, and the hairs on top
    bumps = sample(pictures["Normal"], paper) * 2 - 1
    right, over = (v[f] for v in across(was, corner))
    world = unit(unit(right) * bumps[:, :1] + unit(over) * bumps[:, 1:2] + up * bumps[:, 2:] * 1.6)
    right, over = (v[f2] for v in across(now, corner2))
    right = unit(right - up2 * (right * up2).sum(1, keepdims=True))
    over = unit(over - up2 * (over * up2).sum(1, keepdims=True))
    bumps = np.stack([(world * right).sum(1), (world * over).sum(1), np.maximum((world * up2).sum(1), .3)], 1)
    high = np.zeros((size, size), np.float32)
    high[filled] = (.62 * fine + .30 * tuft) * furry
    spread([high], filled, 3)
    slope = np.stack([np.roll(high, 1, 1) - np.roll(high, -1, 1), np.roll(high, 1, 0) - np.roll(high, -1, 0)], -1)[filled]
    slope *= cat["bumpy"] / max(.05, float(np.abs(slope).mean()))
    bumps = unit(np.concatenate([bumps[:, :2] / bumps[:, 2:] + slope, np.ones((len(bumps), 1), np.float32)], 1))
    rough = np.clip(.68 + .05 * (1 - furry) - .05 * fine * furry + .03 * tuft, .35, .9)

    sheets = {}
    for end, values in (("colour", colour), ("bumps", bumps * .5 + .5), ("surface", np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], 1))):
        sheets[end] = np.zeros((size, size, 3), np.float32)
        sheets[end][filled] = values
    spread(list(sheets.values()), filled, max(4, size // 128))
    paint = bpy.data.materials.new("fur")
    paint.use_nodes = True
    nodes, wires = paint.node_tree.nodes, paint.node_tree.links
    skin, tex = nodes["Principled BSDF"], {}
    for end, a in sheets.items():
        im = bpy.data.images.new(end, size, size, alpha=False)
        im.colorspace_settings.name = "sRGB" if end == "colour" else "Non-Color"
        im.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((size, size, 1), np.float32)], -1).astype(np.float32).ravel())
        im.pack()
        tex[end] = nodes.new("ShaderNodeTexImage")
        tex[end].image = im
    split, bump = nodes.new("ShaderNodeSeparateColor"), nodes.new("ShaderNodeNormalMap")
    wires.new(tex["colour"].outputs[0], skin.inputs["Base Color"])
    wires.new(tex["bumps"].outputs[0], bump.inputs["Color"])
    wires.new(bump.outputs[0], skin.inputs["Normal"])
    wires.new(tex["surface"].outputs[0], split.inputs[0])
    wires.new(split.outputs[1], skin.inputs["Roughness"])
    wires.new(split.outputs[2], skin.inputs["Metallic"])
    lm.materials.clear()
    lm.materials.append(paint)
    bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=str(CATS / f"{name}_fur.glb"), export_format="GLB", export_yup=True)
    skin_area = np.linalg.norm(np.cross(corner2[:, 1] - corner2[:, 0], corner2[:, 2] - corner2[:, 0]), axis=1).sum() / 2
    print(f"FUR {name}: {len(tri2)} triangles, from {len(tri)}. Nose at {', '.join(f'{v:.2f}' for v in spots[nose] / wide)}. {filled.mean():.0%} of the picture used, "
          f"{np.sqrt(filled.sum() / skin_area):.0f} dots to an inch. {bad.sum()} triangles had a wrong colour")


# --- Outside it ---------------------------------------------------------------------------

def main():
    import free_models
    names = [n for n in sys.argv[1:] if n != "again"]
    if unknown := [n for n in names if n not in LITTER]:
        sys.exit(f"There's no cat called {unknown[0]}. There are {', '.join(LITTER)}")
    if missing := [n for n in names or LITTER if not (CATS / f"{n}.glb").exists()]:
        sys.exit(f"This cat's file isn't here: {CATS / (missing[0] + '.glb')}")
    todo = names or [n for n in LITTER if "again" in sys.argv or not (CATS / f"{n}_fur.glb").exists()]
    groups = [todo[k::3] for k in range(3) if todo[k::3]]
    runs = [subprocess.Popen([str(free_models.blender()), "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", *group],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) for group in groups]
    failed = False
    for run in runs:
        said = run.communicate()[0]
        print("\n".join(line[4:] for line in said.splitlines() if line.startswith("FUR ")))
        if run.returncode:
            failed = True
            print("Blender could not do it:\n" + said[-2000:])
    if failed:
        sys.exit(1)
    print(f"{len(todo)} cats got their fur.")


if __name__ == "__main__":
    if "bpy" in sys.modules:  # Blender is running this
        for each in sys.argv[sys.argv.index("--") + 1:]:
            groom(each, {**USUAL, **LITTER[each]})
    else:
        main()

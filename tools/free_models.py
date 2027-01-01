"""Free 3D models by other people, made ready for the game with Blender.

  py tools/free_models.py          download what's missing, and have Blender get it ready
  py tools/free_models.py again    have Blender do all of them again, after a change to the list below
  py tools/free_models.py look     make a picture of each one, with the original above it

They come from Poly Haven (https://polyhaven.com), which gives everything away for any use at all (CC0).
Blender works without opening a window. It makes each model light enough for the game and gives it the right size, and it
turns the pictures into the kinds Black Ops 3 wants. Downloads and results stay in free-models/, which isn't on GitHub,
because this makes it again. tools/models.py lists the results with our own models, under their names on the map.

The ones with a file= are our own designs, made with Higgsfield. They can't be downloaded again, so keep free-models/higgsfield/.
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from collections import namedtuple
from math import log2
from pathlib import Path

HOME = Path(__file__).resolve().parents[1] / "free-models"
READY = HOME / "ready"

# source: its name at Poly Haven. size: how much bigger than in real life. tris: the most triangles it may have.
# dots: how wide its pictures are. thin: parts nobody looks at closely, and the share of their triangles to keep.
# without: paints to leave out. hide: names of real companies, painted over (left, top, right, bottom in a 2048 picture)
# file: where it is, for one that isn't from Poly Haven. long: how long it is in the game, in inches, because its own size means
# nothing. turn: how far to turn it so its front points to x. wheel: for a car, the one wheel to use in all four places: 1 for the
# front or -1 for the back, and then 1 for the left or -1 for the right. body: put it down by the middle of its body, so a long tail
# sticks out behind it
Free = namedtuple("Free", "source size tris dots thin without hide file long turn wheel body", defaults=("", 1.0, 99999, 1024, {}, (), (), "", 0, 90, (), False))
MODELS = {
    "gnome": Free("garden_gnome", tris=5000),
    "chair_white": Free("plastic_monobloc_chair_01"),
    "old_tv": Free("Television_01", hide=((763, 1423, 949, 1459), (1030, 1518, 1066, 1694), (1698, 94, 1768, 242))),
    "sofa_brown": Free("sofa_03", dots=2048, without=("sofa_03_fringe",)),  # the fringe on its cushions needs a see-through picture
    "covered_car": Free("covered_car", size=1.2, dots=2048, thin={"wheel": .25}),  # our cars are 1.2 times life size too
    "lawnmower": Free(file="higgsfield/lawnmower_mended.glb", long=80, turn=180, dots=2048),
    "steel_pickup": Free(file="higgsfield/steel_pickup.glb", long=200, turn=180, dots=2048),
    "camper_van": Free(file="higgsfield/camper.glb", long=190, turn=180, dots=2048),
    # Small things from Higgsfield. The _mended ones have the surfaces that came inside out turned round again
    "grill_gas": Free(file="higgsfield/grill_gas_mended.glb", long=56, dots=2048), "grill_kettle": Free(file="higgsfield/grill_kettle_mended.glb", long=29), "grill_barrel": Free(file="higgsfield/grill_barrel_mended.glb", long=50),
    "welding_mask": Free(file="higgsfield/welding_mask_mended.glb", long=13.5), "boombox": Free(file="higgsfield/boombox_mended.glb", long=24), "cooler": Free(file="higgsfield/cooler_mended.glb", long=26),
    "pet_carrier": Free(file="higgsfield/pet_carrier_mended.glb", long=24), "lawn_chair": Free(file="higgsfield/lawn_chair_mended.glb", long=28),
    "turntables": Free(file="higgsfield/turntables_mended.glb", long=62, turn=270, dots=2048), "microphone": Free(file="higgsfield/microphone_mended.glb", long=9), "party_speaker": Free(file="higgsfield/party_speaker_mended.glb", long=23, dots=2048),
    "coupe_mean": Free(file="higgsfield/coupe.glb", long=200, turn=180, dots=2048, wheel=(1, -1)),
    "roadster_red": Free(file="higgsfield/roadster.glb", long=196, turn=180, dots=2048),
    "duchess": Free(file="higgsfield/duchess.glb", long=214, turn=180, dots=2048, wheel=(1, -1)),
    # Our cats. tools/fur.py gives them their fur first
    **{f"cat_{n}": Free(file=f"higgsfield/cats/{n}_fur.glb", long=long, turn=turn, body=True) for n, long, turn in (
        ("orange", 20, 90), ("tux", 18, 90), ("grey", 25.5, 90), ("calico", 23, 140), ("night", 24, 90), ("toast", 23, 90), ("point", 29, 90),
        ("smoke", 27, 90), ("milk", 27, 90), ("tortie", 31, 90), ("custard", 29, 125), ("curl", 20, 90))},
}
AGAIN = {"chair_green": ("chair_white", (.14, .37, .23))}  # the same model in another colour


# --- Downloading --------------------------------------------------------------------------

def ask(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "free-models-tool/1.0"}), timeout=120) as page:
        return page.read()


def gltf(source):
    return HOME / source / f"{source}_2k.gltf"


def path_of(free):
    return HOME / free.file if free.file else gltf(free.source)


def growth(free, parts):
    """Runs inside Blender. How to turn and size a model so it's in inches, with its front to x."""
    import numpy as np
    from mathutils import Matrix
    size = 39.3701 * free.size  # from metres
    if free.long:
        spots = np.array([o.matrix_world @ v.co for o in parts for v in o.data.vertices])
        size = free.long / float((spots.max(0) - spots.min(0))[:2].max())
    return Matrix.Rotation(np.radians(free.turn), 4, "Z") @ Matrix.Scale(size, 4)


def inside(o):
    """Runs inside Blender. The pictures packed into a model's own file: its colour, its bumps, and how rough and metal it is."""
    skin = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")

    def behind(name):
        links = list(skin.inputs[name].links)
        while links:
            node = links.pop(0).from_node
            if node.type == "TEX_IMAGE":
                return node.image
            links += [link for socket in node.inputs for link in socket.links]
    return {k: im for k, im in (("diff", behind("Base Color")), ("normal", behind("Normal")), ("arm", behind("Roughness"))) if im}


def patches(o, grow):
    """Runs inside Blender. Triangles that close the small tears in a model, in the colours of what's next to them."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    flat, old = bm.loops.layers.uv.active, set(bm.faces)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    new = [f for f in bm.faces if f not in old]
    at, out = grow @ o.matrix_world, []
    for f in new:
        beside = next(((mine, theirs) for mine in f.loops for theirs in mine.edge.link_loops if theirs.face in old), None)
        turned = beside is not None and beside[0].vert == beside[1].vert  # neighbours go round an edge in opposite ways
        corners = []
        for loop in f.loops:
            near = next((q for q in loop.vert.link_loops if q.face in old), None)
            corners.append((at @ loop.vert.co, near[flat].uv.copy() if near else None))
        colour = next(uv for _, uv in corners if uv is not None)
        corners = corners[::-1] if turned else corners
        for k in range(1, len(corners) - 1):
            a, b, c = corners[0], corners[k], corners[k + 1]
            n = (b[0] - a[0]).cross(c[0] - a[0])
            if n.length > 1e-6:
                n.normalize()
                out += [(*p, *n, colour[0], 1 - colour[1]) for p, _ in (a, b, c)]  # one colour, because the picture jumps about here
    bm.free()
    return out, len(new)


def matched(got, good):
    """Runs inside Blender. Takes one wheel of a car and puts a copy of it in the other three places, so that all four are the same."""
    import numpy as np
    tri = got.reshape(-1, 3, 8)

    def hub(front, side):
        """A wheel's middle, its size and how far in and out it reaches. How wide a tire is at a few heights near the ground gives away the whole circle."""
        here = tri[(tri[:, :, 0].mean(1) * front > 0) & (tri[:, :, 1].mean(1) * side > 0)][:, :, :3]
        foot = here[here[:, :, 2] < 1.2]
        middle, near, far = (foot[:, 0].min() + foot[:, 0].max()) / 2, np.abs(foot[:, 1]).min(), np.abs(foot[:, 1]).max()
        a, b = here.reshape(-1, 3), np.roll(here, -1, 1).reshape(-1, 3)  # both ends of every edge
        close = (np.abs(a[:, 0] - middle) < 17) & (np.abs(b[:, 0] - middle) < 17) & (np.abs(a[:, 1]) > near - 2) & (np.abs(b[:, 1]) > near - 2)
        a, b, rows = a[close], b[close], []
        for h in np.arange(1.5, 4.8, .3):
            cut = (a[:, 2] - h) * (b[:, 2] - h) < 0
            x = a[cut, 0] + (b[cut, 0] - a[cut, 0]) * (h - a[cut, 2]) / (b[cut, 2] - a[cut, 2])
            rows.append((h, x.min(), x.max()))
        h, x0, x1 = np.array(rows).T
        slope, rest = np.polyfit(h, ((x1 - x0) / 2) ** 2 + h ** 2, 1)
        return float(np.median((x0 + x1) / 2)), float(slope / 2), float((rest + slope ** 2 / 4) ** .5), near - 2, far + 2

    spots = {(f, s): hub(f, s) for f in (1, -1) for s in (1, -1)}
    part = {}
    for (f, s), (x, z, r, near, far) in spots.items():
        out = tri[:, :, 1] * s
        round_ = ((tri[:, :, 0] - x) ** 2 + (tri[:, :, 2] - z) ** 2 < (r + .5) ** 2) & (out > near) & (out < far)
        fender = (tri[:, :, 2].mean(1) > z + r * .4) & (out.max(1) > far - 1.9)  # it hangs over the top of the tire, and stays
        part[f, s] = round_.all(1) & ~fender
    out = [tri[~np.any([v for k, v in part.items() if k != good], 0)]]
    for (f, s), (x, _, _, _, far) in spots.items():
        if (f, s) != good:
            new = tri[part[good]].copy()
            new[:, :, 0] += x - spots[good][0]
            if s != good[1]:  # the other side is its mirror image
                new[:, :, (1, 4)] *= -1
                new = new[:, ::-1]
            new[:, :, 1] += s * (far - spots[good][4])
            out.append(new)
    print("READY wheels: " + ", ".join(f"{'front' if f > 0 else 'back'} {'left' if s > 0 else 'right'} {spots[f, s][2]:.1f} big, {part[f, s].sum()} triangles" for f, s in spots))
    return np.concatenate(out).reshape(-1, 8)


def download(source):
    """Every file of one model, checked against the checksum Poly Haven gives for it. The main file comes last, so it's only there when the rest is."""
    main = json.loads(ask(f"https://api.polyhaven.com/files/{source}"))["gltf"]["2k"]["gltf"]
    folder = HOME / source
    for name, file in {**main["include"], gltf(source).name: main}.items():
        to = (folder / name).resolve()
        if folder.resolve() not in to.parents:
            sys.exit(f"{source} wants to put a file outside its own folder: {name}")
        data = ask(file["url"])
        if hashlib.md5(data).hexdigest() != file["md5"]:
            sys.exit(f"{name} did not download properly. Run this again.")
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(data)
    print(f"Downloaded {source}")


# --- In Blender ---------------------------------------------------------------------------

def shine(rough):
    """How rough a surface is, as the number the Mod Tools want: the sharpness of its highlights, in powers of two."""
    return max(0.0, min(17.0, log2(max(1.0, 2 / max(rough, .01) ** 4 - 2))))


def prepare(name, free):
    """Runs inside Blender. Writes the shape as <name>.json and the pictures as <name>_c, _n, _g, _o and _s.png."""
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path_of(free)))
    parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    grow = growth(free, parts)
    count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    share = {o: next((v for k, v in free.thin.items() if k in o.name), None) for o in parts}
    rest = sum(count(o) for o in parts if share[o] is None)
    room = free.tris - sum(count(o) * share[o] for o in parts if share[o])
    share = {o: min(1.0, room / rest) if v is None else v for o, v in share.items()}
    kept = lambda mesh, tri: not mesh.materials or mesh.materials[tri.material_index].name.split(".")[0] not in free.without

    def weld(o):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(o.data)
        bm.free()

    def evaluated(o):
        bpy.context.view_layer.update()
        mesh = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        mesh.calc_loop_triangles()
        return mesh

    corners = []  # three for each triangle: where, which way it faces, and where it is in the picture
    for o in parts:
        if share[o] < 1:
            full = o.copy()  # the light one is shaded like the full one, so what's gone hardly shows
            full.data = o.data.copy()
            bpy.context.collection.objects.link(full)
            weld(o)
            less = o.modifiers.new("less", "DECIMATE")
            less.ratio = share[o]
            same = o.modifiers.new("same", "DATA_TRANSFER")
            same.object, same.use_loop_data, same.data_types_loops, same.loop_mapping = full, True, {"CUSTOM_NORMAL"}, "NEAREST_POLYNOR"
        mesh, at = evaluated(o), grow @ o.matrix_world
        turn, flat = at.to_3x3().inverted().transposed(), mesh.uv_layers.active.uv
        for tri in mesh.loop_triangles:
            if kept(mesh, tri):
                face = (turn @ tri.normal).normalized()
                for loop, v in zip(tri.loops, tri.vertices):
                    n = (turn @ mesh.corner_normals[loop].vector).normalized()
                    corners.append((*(at @ mesh.vertices[v].co), *(n if n.dot(face) > 0 else face), flat[loop].vector[0], 1 - flat[loop].vector[1]))
        o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
        if free.file:
            more, holes = patches(o, grow)
            corners += more
            print(f"READY {name}: closed {holes} tears")
    got = np.array(corners)
    low, high = got[:, :3].min(0), got[:, :3].max(0)
    move = np.array([-(low[0] + high[0]) / 2, -(low[1] + high[1]) / 2, -low[2]])
    if free.body:
        tri = got.reshape(-1, 3, 8)[:, :, :3]
        area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
        move[:2] = -np.average(tri.mean(1), 0, area)[:2]
    got[:, :3] += move
    if free.wheel:
        got = matched(got, free.wheel)

    # A rough copy, for bullets to hit
    bm = bmesh.new()
    for o in parts:
        o.modifiers.clear()
        o.data.calc_loop_triangles()
        spots = {}
        for tri in o.data.loop_triangles:
            if kept(o.data, tri):
                for v in tri.vertices:
                    spots.setdefault(v, None)
        for v in spots:
            spots[v] = bm.verts.new((grow @ o.matrix_world) @ o.data.vertices[v].co)
        for tri in o.data.loop_triangles:
            if kept(o.data, tri):
                bm.faces.new([spots[v] for v in tri.vertices])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01)
    rough = bpy.data.objects.new("rough", bpy.data.meshes.new("rough"))
    bm.to_mesh(rough.data)
    bm.free()
    bpy.context.collection.objects.link(rough)
    rough.modifiers.new("less", "DECIMATE").ratio = min(1.0, 220 / max(1, len(rough.data.polygons)))
    mesh = evaluated(rough)
    hit = [[round(float(v), 2) for v in np.array(mesh.vertices[v].co) + move] for tri in mesh.loop_triangles for v in tri.vertices]

    # The pictures. Rows run from the top
    def load(path, plain=True):
        im = path if isinstance(path, bpy.types.Image) else bpy.data.images.load(str(path))
        im.colorspace_settings.name = "Non-Color"  # as they are in the file
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(h, w, 4)[::-1, :, :3].copy()
        for x0, y0, x1, y1 in free.hide:
            x0, y0, x1, y1 = (round(v * w / 2048) for v in (x0, y0, x1, y1))
            if x1 - x0 < y1 - y0:
                t = np.linspace(0, 1, x1 - x0)[None, :, None]
                a[y0:y1, x0:x1] = a[y0:y1, x0 - 2:x0 - 1] * (1 - t) + a[y0:y1, x1 + 1:x1 + 2] * t
            else:
                t = np.linspace(0, 1, y1 - y0)[:, None, None]
                a[y0:y1, x0:x1] = a[y0 - 2:y0 - 1, x0:x1] * (1 - t) + a[y1 + 1:y1 + 2, x0:x1] * t
        k = w // free.dots
        return a.reshape(h // k, k, w // k, k, 3).mean((1, 3)) if k > 1 else a

    def save(a, end, name=name):
        h, w = a.shape[:2]
        dots = np.ones((h, w, 4), np.float32)
        dots[..., :3] = a if a.ndim == 3 else a[..., None]
        im = bpy.data.images.new(f"{name}_{end}", w, h, alpha=False)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(np.clip(dots, 0, 1)[::-1].ravel())
        im.filepath_raw, im.file_format = str(READY / f"{name}_{end}.png"), "PNG"
        im.save()

    pictures = inside(parts[0]) if free.file else {p.stem.rsplit("_", 2)[1] if "nor_gl" not in p.stem else "normal": p for p in (HOME / free.source / "textures").glob("*.jpg")}
    colour, bumps, surface = load(pictures["diff"]), load(pictures["normal"]), load(pictures.get("arm") or pictures["rough"])
    # A spread of spots all over the model, by how big each triangle is, to see what its surface is really like
    tri, rng = got.reshape(-1, 3, 8), np.random.default_rng(1)
    big = np.linalg.norm(np.cross(tri[:, 1, :3] - tri[:, 0, :3], tri[:, 2, :3] - tri[:, 0, :3]), axis=1)
    pick, a, b = rng.choice(len(tri), 30000, p=big / big.sum()), rng.random(30000), rng.random(30000)
    a, b = np.where(a + b > 1, 1 - a, a)[:, None], np.where(a + b > 1, 1 - b, b)[:, None]
    uv = (tri[pick, 0] * (1 - a - b) + tri[pick, 1] * a + tri[pick, 2] * b)[:, 6:] % 1
    seen = lambda picture: picture[(uv[:, 1] * picture.shape[0]).astype(int), (uv[:, 0] * picture.shape[1]).astype(int)]
    metal = surface[..., 2] if "arm" in pictures else np.zeros(surface.shape[:2], np.float32)
    if free.file:  # Higgsfield calls dark paint and rust metal too. Only what's light and grey is
        light = colour.max(2)
        metal = metal * np.clip((light - .30) / .15, 0, 1) * np.clip((.35 - (light - colour.min(2)) / np.maximum(light, .01)) / .15, 0, 1)
    bare = float((seen(metal) > .5).mean())
    enough = .015 if free.file else .08
    info = {}
    if bare > enough:  # bare metal has no colour of its own. A mask says where it is, and one colour what it reflects
        info["metal"] = [round(float(v), 4) for v in np.median(seen(colour)[seen(metal) > .5], 0)]
        save(metal, "s")
    colour = np.clip(colour, 40 / 255, 238 / 255) * (1 - metal[..., None] if bare > enough else 1)  # Treyarch's limits for colours
    save(colour, "c")
    for other, (same, tint) in AGAIN.items():
        if same == name:
            plain = np.where(colour <= .04045, colour / 12.92, ((colour + .055) / 1.055) ** 2.4) * np.array(tint)
            save(np.maximum(np.where(plain <= .0031308, plain * 12.92, 1.055 * plain ** (1 / 2.4) - .055), 40 / 255), "c", other)
    n = bumps * 2 - 1
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
    n[..., 1] *= -1  # the game counts bumps from the top of the picture down
    save(n * .5 + .5, "n")
    gloss = np.vectorize(shine, otypes=[np.float32])(np.linspace(0, 1, 256))[np.clip(surface[..., 1] * 255, 0, 255).astype(int)]
    least, most = (float(v) for v in np.percentile(seen(gloss), (1, 99)))
    most = max(most, least + .5)
    save((gloss - least) / (most - least), "g")
    if "arm" in pictures and not free.file and np.percentile(seen(surface[..., 0]), 5) < .97:
        save(surface[..., 0], "o")
    wide = got[:, :3].max(0) - got[:, :3].min(0)
    info.update(shine=[round(least, 1), round(most, 1)], corners=[[round(float(v), 4 if k > 2 else 3) for k, v in enumerate(c)] for c in got], hit=hit)
    (READY / f"{name}.json").write_text(json.dumps(info, separators=(",", ":")))
    before = sum(count(o) for o in parts)
    print(f"READY {name}: {len(got) // 3} triangles, from {before}. {' x '.join(str(round(v)) for v in wide)} inches. Shine {least:.1f} to {most:.1f}, {bare:.0%} bare metal, {len(hit) // 3} triangles for bullets")


def look(name, free):
    """Runs inside Blender. One picture of what the game will get, with the original above it."""
    import bpy
    import numpy as np
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path_of(free)))
    grown = growth(free, [o for o in bpy.context.scene.objects if o.type == "MESH"])
    data = json.loads((READY / f"{name}.json").read_text())
    c = np.array(data["corners"])
    wide = float((c[:, :3].max(0) - c[:, :3].min(0)).max())
    root = bpy.data.objects.new("original", None)
    bpy.context.collection.objects.link(root)
    for o in [o for o in bpy.context.scene.objects if o.parent is None and o is not root]:
        o.parent = root
    root.scale = grown.to_scale()
    root.rotation_euler = (0, 0, np.radians(free.turn))
    root.location = (0, 0, wide * 1.12)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(p) for p in c[:, :3]], [], [(k, k + 1, k + 2) for k in range(0, len(c), 3)])
    mesh.uv_layers.new().uv.foreach_set("vector", np.stack([c[:, 6], 1 - c[:, 7]], 1).ravel())
    mesh.normals_split_custom_set([tuple(n) for n in c[:, 3:6]])
    paint = bpy.data.materials.new(name)
    paint.use_nodes = True
    nodes, wires = paint.node_tree.nodes, paint.node_tree.links
    skin = nodes["Principled BSDF"]

    def picture(end, plain=True):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(READY / f"{name}_{end}.png"))
        if plain:
            node.image.colorspace_settings.name = "Non-Color"
        return node.outputs["Color"]
    split, join, bump = nodes.new("ShaderNodeSeparateColor"), nodes.new("ShaderNodeCombineColor"), nodes.new("ShaderNodeNormalMap")
    turned = nodes.new("ShaderNodeMath")
    turned.operation, turned.inputs[0].default_value = "SUBTRACT", 1
    wires.new(picture("n"), split.inputs[0])
    wires.new(split.outputs[1], turned.inputs[1])  # back to the way Blender counts
    for k, socket in enumerate((split.outputs[0], turned.outputs[0], split.outputs[2])):
        wires.new(socket, join.inputs[k])
    wires.new(join.outputs[0], bump.inputs["Color"])
    wires.new(bump.outputs[0], skin.inputs["Normal"])
    wires.new(picture("c", False), skin.inputs["Base Color"])
    least, most = data["shine"]
    ramp = nodes.new("ShaderNodeFloatCurve")  # from the game's shine back to how rough it is
    curve = ramp.mapping.curves[0]
    for k in range(9):
        spot = (k / 8, min(1, (2 / (2 ** (least + (most - least) * k / 8) + 2)) ** .25))
        curve.points[0 if k == 0 else 1].location = spot if k in (0, 8) else curve.points[0 if k == 0 else 1].location
        if 0 < k < 8:
            curve.points.new(*spot)
    ramp.mapping.update()
    wires.new(picture("g"), ramp.inputs["Value"])
    wires.new(ramp.outputs[0], skin.inputs["Roughness"])
    mesh.materials.append(paint)
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    scene = bpy.context.scene
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 3.2, .02, (.75, .25, 1.0)
    sky = bpy.data.worlds.new("sky")
    sky.use_nodes = True
    sky.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .85, 1)
    scene.world = sky
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    tall = float(c[:, 2].max())
    eye.data.type, eye.data.ortho_scale, eye.data.clip_end = "ORTHO", wide * 2.4, wide * 20
    way = np.array([.80, .48, .36]) / np.linalg.norm([.80, .48, .36])
    eye.location = tuple(way * wide * 6 + np.array([0, 0, (tall + wide * 1.12) / 2]))
    from mathutils import Vector
    eye.rotation_euler = Vector(-way).to_track_quat("-Z", "Y").to_euler()
    for o in (sun, eye):
        bpy.context.collection.objects.link(o)
    scene.camera = eye
    scene.render.engine, scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.device = "CYCLES", 48, True, "CPU"
    scene.render.resolution_x, scene.render.resolution_y = 620, 900
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = str(READY / f"{name}_look.png")
    bpy.ops.render.render(write_still=True)


# --- Outside it ---------------------------------------------------------------------------

def blender():
    found = sorted(Path(r"C:\Program Files\Blender Foundation").glob("Blender */blender.exe"), key=lambda p: [int(n) for n in p.parent.name.split()[1].split(".")])
    if not found:
        sys.exit("Blender was not found. It's free, from https://www.blender.org/download/")
    return found[-1]


def in_blender(job, names):
    """Have Blender do this, out of sight. It ignores the user's own settings, and never runs anything hidden in a model."""
    done = subprocess.run([str(blender()), "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", job, *names],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=Path(__file__).resolve().parent)
    for line in done.stdout.splitlines():
        if line.startswith("READY "):
            print(line[6:])
    if done.returncode:
        sys.exit("Blender could not do it:\n" + (done.stdout + done.stderr)[-2500:])


def main():
    what = (sys.argv[1:2] or [""])[0]
    if what not in ("", "again", "look"):
        sys.exit(__doc__)
    READY.mkdir(parents=True, exist_ok=True)
    for name, free in MODELS.items():
        if not path_of(free).exists():
            if free.file:
                sys.exit(f"The {name} is one of our own Higgsfield models, and its file isn't here: {path_of(free)}")
            download(free.source)
    late = [n for n in MODELS if what == "again" or not (READY / f"{n}.json").exists()]
    if late:
        in_blender("prepare", late)
    if what == "look":
        in_blender("look", list(MODELS))
        print(f"The pictures are in {READY}, and their names end in _look.png")
    print(f"{len(MODELS)} free models are ready.")


if __name__ == "__main__":
    if "bpy" in sys.modules:  # Blender is running this
        job, *names = sys.argv[sys.argv.index("--") + 1:]
        for each in names:
            {"prepare": prepare, "look": look}[job](each, MODELS[each])
    else:
        main()

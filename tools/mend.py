"""Turns the inside-out surfaces of a downloaded model the right way round, and gives thin sheets a second side. The game only draws the front of a surface.
   blender --background --factory-startup --python-exit-code 1 --python tools/mend.py -- in.glb out.glb [plates=x,-x] [front]
   blender.exe is in C:/Program Files/Blender Foundation. Write to a new file, never over the original: a Higgsfield model can't be downloaded again.
   Which side is the front: the one from which you can see out.
   plates: flat sides with slits in them get a plate just behind, in their own colour. front: openings in the front (-y) that have to stay open,
   like the cones of a speaker, get their lid far behind. Everything else that's torn is closed, in the colour of what's next to it."""
import sys, bmesh, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, out, *more = sys.argv[sys.argv.index("--") + 1:]
from mathutils.geometry import convex_hull_2d
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = o = parts[0]
if len(parts) > 1: bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = o.data; big = max(o.dimensions); say = lambda *a: print("MEND", *a)
bm = bmesh.new(); bm.from_mesh(me); keep = bm.loops.layers.float_vector.new("keep"); bm.faces.ensure_lookup_table(); normals = [n.vector.copy() for n in me.corner_normals]
for f in bm.faces:
    for l, i in zip(f.loops, me.polygons[f.index].loop_indices): l[keep] = normals[i]
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=big * 1e-5); bmesh.ops.dissolve_degenerate(bm, dist=big * 1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.normal_update()
uv = bm.loops.layers.uv.active
def colours():
    im = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links)); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]
    return lambda spots: a[(np.asarray(spots)[:, 1] % 1 * (h - 1)).astype(int), (np.asarray(spots)[:, 0] % 1 * (w - 1)).astype(int)]
def paint(f, spot):
    for l in f.loops: l[uv].uv, l[keep] = spot, f.normal
def ring(start, ok):
    out_, todo = [start], [start]; seen_ = {start}
    while todo:
        for v in todo.pop().verts:
            for e in v.link_edges:
                if e not in seen_ and ok(e): seen_.add(e); out_.append(e); todo.append(e)
    return out_
def openings():
    left = {e for e in bm.edges if e.is_boundary}
    while left:
        r = ring(next(iter(left)), lambda e: e.is_boundary); left -= set(r); yield r
if "front" in more:
    lowest = min(v.co.y for v in bm.verts); high_ = max(v.co.z for v in bm.verts) - min(v.co.z for v in bm.verts)
    for r in list(openings()):
        p = np.array([v.co[:] for e in r for v in e.verts]); s = p.max(0) - p.min(0)
        if not (p[:, 1].mean() < lowest * .5 and len(r) > 11 and max(s[0], s[2]) / high_ > .25): continue
        spot = r[0].link_loops[0][uv].uv.copy(); grown = bmesh.ops.extrude_edge_only(bm, edges=r)["geom"]
        for v in grown:
            if isinstance(v, bmesh.types.BMVert): v.co.y += .1 * high_
        lid = bmesh.ops.holes_fill(bm, edges=[g for g in grown if isinstance(g, bmesh.types.BMEdge) and g.is_boundary], sides=0)["faces"]; bm.normal_update(); [paint(f, spot) for f in [g for g in grown if isinstance(g, bmesh.types.BMFace)] + lid]; say("kept open", len(r), "edges")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
for sides in [m[7:] for m in more if m.startswith("plates=")]:
    look, tree, plates = colours(), BVHTree.FromBMesh(bm), []
    for s in sides.split(","):
        ax, way = "xyz".index(s[-1]), -1 if s[0] == "-" else 1; n = Vector([way if k_ == ax else 0 for k_ in range(3)]); flat = [k_ for k_ in range(3) if k_ != ax]; outer = max(v.co.dot(n) for v in bm.verts)
        todo = {f for f in bm.faces if abs(f.normal.dot(n)) > .93 and outer - f.calc_center_median().dot(n) < .09 * big and f.calc_area() > (big * .004) ** 2 and sum(tree.ray_cast(f.calc_center_median() + n * big * 3e-4, (n + Vector(d) * .55).normalized(), big * 4)[0] is None for d in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) >= 4}
        while todo:
            g, stack = [], [todo.pop()]
            while stack:
                f = stack.pop(); g.append(f)
                for v in f.verts:
                    for b in v.link_faces:
                        if b in todo: todo.remove(b); stack.append(b)
            size = np.array([f.calc_area() for f in g])
            if size.sum() < (big * .12) ** 2: continue
            deep = [outer - v.co.dot(n) for f in g for v in f.verts]; p = [Vector((v.co[flat[0]], v.co[flat[1]])) for f in g for v in f.verts]; spots = [np.mean([l[uv].uv[:] for l in f.loops], 0) for f in g]; col = look(spots); mid = np.median(col[size > np.median(size) * .5], 0)
            plates.append((ax, way, flat, [p[k_] for k_ in convex_hull_2d(p)], outer - float(np.percentile(deep, 80)) - big * .0011, spots[int(np.argmin(np.abs(col - mid).sum(1)))], n))
    for ax, way, flat, hull, at, spot, n in plates:
        vs = []
        for x, y in hull: c = [0, 0, 0]; c[flat[0]], c[flat[1]], c[ax] = x, y, at * way; vs.append(bm.verts.new(c))
        f = bm.faces.new(vs); f.normal_update(); f.normal.dot(n) < 0 and f.normal_flip(); paint(f, spot)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); say(len(plates), "plates")
k = np.arange(72) + .5; tall = 1 - 2 * k / 72; turn = np.pi * (1 + 5 ** .5) * k; ways = [Vector((float(np.sqrt(1 - z * z) * np.cos(t)), float(np.sqrt(1 - z * z) * np.sin(t)), float(z))) for z, t in zip(tall, turn)]
tree, step, far = BVHTree.FromBMesh(bm), big * 2e-4, big * 4; flip, both, hidden = [], [], 0
for f in bm.faces:
    a, b, c = (v.co for v in f.verts); n = f.normal; seen = [0, 0]; tried = [0, 0]
    for spot in ((a + b + c) / 3, a * .7 + b * .15 + c * .15, b * .7 + a * .15 + c * .15, c * .7 + a * .15 + b * .15):
        for w in ways[::2] if spot is not None else ways:
            s = n.dot(w)
            if abs(s) < .17: continue
            side = 0 if s > 0 else 1; tried[side] += 1; seen[side] += tree.ray_cast(spot + n * (step if s > 0 else -step), w, far)[0] is None
    front, back = seen[0] / max(1, tried[0]), seen[1] / max(1, tried[1]); hidden += front == back == 0
    if back > .03 and front < back * .25: flip.append(f)
    elif back > .05 and front > .03: both.append(f)
area = lambda fs: sum(f.calc_area() for f in fs) / max(1e-12, sum(f.calc_area() for f in bm.faces)); say(f"{len(bm.faces)} triangles. Inside out: {len(flip)} ({area(flip):.1%} of the surface). Seen from both sides: {len(both)} ({area(both):.1%}). Never seen: {hidden}")
bmesh.ops.reverse_faces(bm, faces=flip); bm.normal_update()
for f in bm.faces:
    for l in f.loops:
        if l[keep].dot(f.normal) < 0: l[keep] = -l[keep]
if both:
    lean = {}  # how to push each corner in, so the second side sits just behind the first
    for f in both:
        for v in f.verts: lean[v] = lean.get(v, Vector()) + f.normal * f.calc_area()
    rim = [e for e in {e for f in both for e in f.edges} if sum(g in set_both for g in e.link_faces) == 1] if (set_both := set(both)) else []
    made = bmesh.ops.duplicate(bm, geom=list({v for f in both for v in f.verts}) + list({e for f in both for e in f.edges}) + both); twin = made["vert_map"]; new = [g for g in made["geom"] if isinstance(g, bmesh.types.BMFace)]
    for v, n in lean.items(): twin[v].co = v.co - (n.normalized() if n.length > 0 else Vector()) * big * 6e-4
    bmesh.ops.reverse_faces(bm, faces=new); bm.normal_update()
    for f in new:
        for l in f.loops:
            if l[keep].dot(f.normal) < 0: l[keep] = -l[keep]
    for e in rim:  # and stitch the two together, so no tool sees an edge it wants to close
        f = next((g for g in e.link_faces if g in set_both), None)
        if not f: continue
        l = next(l for l in f.loops if l.edge == e); p, q = l.vert, l.link_loop_next.vert
        try: s = bm.faces.new((q, p, twin[p], twin[q]))
        except ValueError: continue
        s.normal_update(); at = {p: l[uv].uv.copy(), q: l.link_loop_next[uv].uv.copy()}
        for m, v in zip(s.loops, (q, p, p, q)): m[uv].uv = at[v]; m[keep] = s.normal
closed = 0
for r in list(openings()):  # what's still torn
    try: lid = bmesh.ops.holes_fill(bm, edges=[e for e in r if e.is_valid and e.is_boundary], sides=0)["faces"]
    except Exception: continue
    for f in lid:
        beside = [(e, g) for e in f.edges for g in e.link_faces if g is not f and g not in lid]
        if not beside: continue
        e, g = max(beside, key=lambda b: b[1].calc_area()); mine, its = next(l for l in f.loops if l.edge == e), next(l for l in g.loops if l.edge == e)
        if mine.vert == its.vert: f.normal_flip()
        f.normal_update(); paint(f, np.mean([l[uv].uv[:] for l in g.loops], 0)); closed += 1
say("closed", closed, "tears"); left = sum(e.is_boundary for e in bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
me.normals_split_custom_set([d.vector[:] for d in me.attributes["keep"].data]); me.attributes.remove(me.attributes["keep"]); me.calc_loop_triangles(); say(f"now {len(me.loop_triangles)} triangles, {left} open edges left"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True)

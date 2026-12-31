"""Pictures of the park in real light: sun, shadows, sky, bumps and shine. Blender makes them, so it needs to be installed.

    py tools/preview/render.py dump "-430,-2568,60,27,2,70" "470,-2580,60,150,2,70"

makes one picture called dump with a view for each of those, two across. A view is x,y,z,yaw,pitch and how wide it looks,
the same as for shots.py. Run py tools/greybox.py first. This one shows props up close, in the same light:

    py tools/preview/render.py props bags dea_bag_black p7_trash_bag_small_01_white

The sun, the sky, the lamps and the contrast are the ones the map has, from tools/light.py. Try another one, without changing the map, with
sun=yaw,height,strength or sky=name before the views, and see the skies there are with sky=list. It's much closer to the
game than shots.py, but still not the game: Treyarch's fog and effects aren't in it. The brightness was set to match a
screenshot from the game, and it gets brighter by itself in dark rooms, the way your eyes do. A picture takes about half a minute for each view, and the first one after a change to the map a minute or two more."""
import json, os, re, subprocess, sys
from pathlib import Path

if "bpy" not in sys.modules:
    import shots, stock as S

DAY = r"model_export\t7_skybox\skybox_default\skybox_default_day_ll.exr"
SUNS = {"skybox_default_day_ll": .495}  # how far across the picture the sun is, where the brightest cloud is somewhere else

# ---- in Blender

def build(got, world, folder, noon):
    """Turns what shots.py read from the map into a Blender scene"""
    import bpy, numpy as np
    linear = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    pictures = {}
    def picture(path, plain):
        key = path, plain
        if key not in pictures:
            pictures[key] = im = bpy.data.images.load(path)
            if plain: im.colorspace_settings.name = "Non-Color"
        return pictures[key]
    paints = {}
    def paint(p, flat):
        key = json.dumps([p.get(k) for k in ("tex", "bump", "shine", "mask", "gloss", "metal", "tint", "kind")]) + str(flat)
        if key in paints: return paints[key]
        m = paints[key] = bpy.data.materials.new(p.get("mat", "paint")[:50]); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; skin = N["Principled BSDF"]
        def tex(path, plain):
            n = N.new("ShaderNodeTexImage"); n.image = picture(path, plain); return n
        def math(kind, a, b):
            n = N.new("ShaderNodeMath"); n.operation = kind
            for k, v in enumerate((a, b)):
                if isinstance(v, (int, float)): n.inputs[k].default_value = v
                else: L.new(v, n.inputs[k])
            return n.outputs[0]
        tint = [linear(v) for v in p["tint"]]; c = None
        if p["tex"]:
            c = tex(p["tex"], False); mix = N.new("ShaderNodeMix"); mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"; mix.inputs[0].default_value = 1
            L.new(c.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); L.new(mix.outputs[2], skin.inputs["Base Color"])
        else: skin.inputs["Base Color"].default_value = (*[.52 * v for v in tint], 1)
        low, high = p.get("gloss") or (2, 6); rough = lambda g: min(1, (2 / (2 ** g + 2)) ** .25)
        if p.get("shine"):
            r = N.new("ShaderNodeMapRange"); L.new(tex(p["shine"], True).outputs[0], r.inputs[0]); r.inputs[3].default_value, r.inputs[4].default_value = rough(low), rough(high); L.new(r.outputs[0], skin.inputs["Roughness"])
        else: skin.inputs["Roughness"].default_value = rough((low + high) / 2)
        if p.get("bump"):
            s, j, b = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeCombineColor"), N.new("ShaderNodeNormalMap"); L.new(tex(p["bump"], True).outputs[0], s.inputs[0])
            L.new(s.outputs[0], j.inputs[0]); L.new(math("SUBTRACT", 1.0, s.outputs[1]), j.inputs[1]); L.new(s.outputs[2], j.inputs[2]); L.new(j.outputs[0], b.inputs["Color"]); L.new(b.outputs[0], skin.inputs["Normal"])
        if p.get("metal"):
            if p.get("mask"):  # where it is bare metal, it has the colour of the metal
                bare, over = tex(p["mask"], True), N.new("ShaderNodeMix"); over.data_type = "RGBA"; L.new(bare.outputs[0], skin.inputs["Metallic"]); L.new(bare.outputs[0], over.inputs[0]); over.inputs[7].default_value = (*[linear(v) for v in p["metal"]], 1)
                if c: L.new(mix.outputs[2], over.inputs[6]); L.new(over.outputs[2], skin.inputs["Base Color"])
            else: skin.inputs["Metallic"].default_value = 1; skin.inputs["Base Color"].default_value = (*[linear(v) for v in p["metal"]], 1); [L.remove(l) for l in list(skin.inputs["Base Color"].links)]
        if p["kind"]:
            see = None
            if c: see = math("GREATER_THAN", c.outputs[1], .35) if p["kind"] == 1 else c.outputs[1]
            if p["kind"] == 2 and flat:
                a = N.new("ShaderNodeAttribute"); a.attribute_name = "fade"; see = math("MULTIPLY", see, a.outputs[2]) if see else a.outputs[2]
            if see: L.new(see, skin.inputs["Alpha"])
        return m
    def shape(name, data, parts, flat=False):
        """One mesh. data has a row for each corner: where, where in the picture, which way it faces, and for flat things how solid it is"""
        n = len(data) // 3 * 3; data = data[:n]; me = bpy.data.meshes.new(name[:60]); at = data[:, :3].copy()
        kind = np.zeros(n // 3, np.int32)
        for k, p in enumerate(parts):
            me.materials.append(paint(p, flat)); kind[p["at"] // 3:(p["at"] + p["n"]) // 3] = k
            if p["kind"] == 2: at[p["at"]:p["at"] + p["n"]] += data[p["at"]:p["at"] + p["n"], 5:8] * .12  # stains lie just above what they're on
        me.vertices.add(n); me.vertices.foreach_set("co", at.ravel()); me.loops.add(n); me.loops.foreach_set("vertex_index", np.arange(n, dtype=np.int32)); me.polygons.add(n // 3)
        me.polygons.foreach_set("loop_start", np.arange(0, n, 3, dtype=np.int32)); me.polygons.foreach_set("material_index", kind)
        uv = me.uv_layers.new(name="uv"); uv.data.foreach_set("uv", np.stack([data[:, 3], 1 - data[:, 4]], 1).ravel())
        if flat: me.attributes.new("fade", "FLOAT", "CORNER").data.foreach_set("value", data[:, 8].copy())
        me.update(); me.validate(clean_customdata=False); way = me.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER"); way.data.foreach_set("vector", data[:, 5:8].ravel()) if len(way.data) == n else None
        return me
    from mathutils import Matrix
    home = bpy.context.scene.collection
    if world:
        flat = np.fromfile(folder / "world.bin", np.float32).reshape(-1, 9); home.objects.link(bpy.data.objects.new("world", shape("world", flat, got["world"], True)))
    for m in got["models"]:
        me = shape(Path(m["bin"]).stem, np.fromfile(folder / m["bin"], np.float32).reshape(-1, 8), m["parts"])
        for k, i in enumerate(m["inst"]):
            o = bpy.data.objects.new(f"{me.name[:50]} {k}", me); o.matrix_world = Matrix(((i[0], i[3], i[6], i[9]), (i[1], i[4], i[7], i[10]), (i[2], i[5], i[8], i[11]), (0, 0, 0, 1))); home.objects.link(o)

    for k, l in enumerate(got.get("lamps", ())):  # both the sun and the lamps count in stops: one more is twice as bright
        lamp = bpy.data.lights.new(f"lamp {k}", "POINT"); lamp.energy = 4 * np.pi * l["start"] ** 2 * 5 * 2 ** (l["stops"] - noon); lamp.color = [linear(v) for v in l["colour"]]; lamp.shadow_soft_size = 3
        o = bpy.data.objects.new(f"lamp {k}", lamp); o.location = l["at"]; home.objects.link(o)

def light(job):
    """The sun and the sky"""
    import bpy, numpy as np
    from mathutils import Vector
    yaw, high, power = np.radians(job["yaw"]), np.radians(job["high"]), job["power"]
    to_sun = Vector((np.cos(yaw) * np.cos(high), np.sin(yaw) * np.cos(high), np.sin(high)))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy, sun.data.angle, sun.data.color = power, np.radians(.6), job["colour"]
    sun.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(sun)
    im = bpy.data.images.load(job["sky"]); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); k = max(1, w // 2048)
    a = a[:h // k * k, :w // k * k, :3].reshape(h // k, k, w // k, k, 3).mean((1, 3)); glow = a.mean(2); high = glow[len(glow) // 2:]; middle = float(np.median(high))
    across = np.convolve(np.tile(high[len(high) // 5:len(high) * 3 // 5].mean(0), 3), np.ones(a.shape[1] // 12), "same")[a.shape[1]:2 * a.shape[1]]  # the brightest side of the sky is where its sun is
    spot = SUNS.get(Path(job["sky"]).stem, float(np.argmax(across)) / a.shape[1]); print(f"SKY {w}x{h}. The brightest side is {np.argmax(across) / a.shape[1]:.2f} across, and {spot:.2f} is used")
    a = np.minimum(a, middle * 9); full = np.ones((*a.shape[:2], 4), np.float32); full[..., :3] = a / middle * .42  # without its own sun, which is a lamp here
    sky = bpy.data.images.new("sky", a.shape[1], a.shape[0], float_buffer=True); sky.colorspace_settings.name = "Linear Rec.709"; sky.pixels.foreach_set(full.ravel()); sky.pack()
    W = bpy.data.worlds.new("sky"); W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; e, m, c = N.new("ShaderNodeTexEnvironment"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexCoord"); e.image = sky
    L.new(c.outputs["Generated"], m.inputs[0]); L.new(m.outputs[0], e.inputs[0]); L.new(e.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = job.get("fill", 1.15)
    there = (spot - .5) * -2 * np.pi  # where Blender would put the sun of this sky
    m.inputs["Rotation"].default_value = (0, 0, there - yaw); bpy.context.scene.world = W

def take(job):
    """Runs inside Blender: loads or builds the park, and takes the pictures"""
    import bpy, numpy as np
    from mathutils import Euler
    folder = Path(job["folder"]); kept = folder / "park.blend"
    if job["fresh"]:
        bpy.ops.wm.read_factory_settings(use_empty=True); got = json.loads(Path(job["scene"]).read_text()); build(got, job["world"], folder, job["noon"])
        if job["world"]: bpy.ops.wm.save_as_mainfile(filepath=str(kept), compress=False)
    else: bpy.ops.wm.open_mainfile(filepath=str(kept), load_ui=False)
    light(job); s = bpy.context.scene; w, h = job["size"]; curve = None
    if job["step"]:  # the game's own contrast, one of the 32 rows in this picture
        im = bpy.data.images.load(job["steps"]); im.colorspace_settings.name = "Non-Color"; n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1]
        curve = [float(a[job["step"] * 32 + k, k * 32 + k, :3].mean()) for k in range(32)]
    s.render.engine = "CYCLES"; s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces, s.cycles.transparent_max_bounces = "CPU", job["samples"], True, 5, 14
    s.cycles.sample_clamp_indirect = 3; s.render.threads_mode, s.render.threads = "FIXED", job["threads"]; s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_persistent_data = True
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "AgX", job.get("look", "None"), job.get("exposure", .4)
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye")); eye.data.clip_start, eye.data.clip_end, eye.data.sensor_fit = 2, 40000, "VERTICAL"; s.collection.objects.link(eye); s.camera = eye; shots = []
    for k, (x, y, z, yaw, pitch, wide) in enumerate(job["views"]):
        eye.location = (x, y, z); eye.rotation_euler = Euler((np.radians(90 + pitch), 0, np.radians(yaw - 90))); eye.data.angle_y = np.radians(wide)
        bpy.ops.render.render(); done, raw, shown = bpy.data.images["Render Result"], str(folder / "raw.exr"), str(folder / f"part{k}.png"); s.render.image_settings.file_format = "OPEN_EXR"; done.save_render(raw, scene=s)
        seen = bpy.data.images.load(raw); a = np.empty(w * h * 4, np.float32); seen.pixels.foreach_get(a); grey = a.reshape(-1, 4)[:, :3] @ np.array([.2, .7, .1], np.float32); bpy.data.images.remove(seen)
        dark = max(0, min(job["eyes"] / .8, np.log2(.085 / max(1e-5, float(np.exp(np.mean(np.log(np.maximum(grey, 1e-5)))))))))  # how much darker than outdoors, in stops
        usual = s.view_settings.exposure; s.view_settings.exposure = usual + dark * .8; s.render.image_settings.file_format = "PNG"; done.save_render(shown, scene=s); s.view_settings.exposure = usual; print(f"EYES {k + 1}: {dark * .8:.1f} stops brighter")
        im = bpy.data.images.load(shown); im.colorspace_settings.name = "Non-Color"
        a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
        if curve: a[..., :3] = np.interp(a[..., :3], np.linspace(0, 1, 32), curve)
        shots.append(a); print("TOOK", k + 1, "of", len(job["views"]))
    across = min(job["cols"], len(shots)); rows = -(-len(shots) // across); sheet = np.ones((rows * h, across * w, 4), np.float32)
    for k, a in enumerate(shots): r, c = rows - 1 - k // across, k % across; sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = a
    out = bpy.data.images.new("sheet", across * w, rows * h); out.colorspace_settings.name = "Non-Color"; out.pixels.foreach_set(sheet.ravel()); out.filepath_raw, out.file_format = job["out"], "PNG"; out.save()

# ---- outside it

def dress(scene):
    """Adds what each paint needs in real light: its bumps, its shine and where it is bare metal"""
    I = S.stock(); rows, own = set(), S.OWN / "texture_assets" / "zm_dead_end_acres"
    parts = [*scene["world"], *(p for m in scene["models"] for p in m["parts"])]
    def small(image):
        """A small copy of one of Treyarch's pictures, or our own"""
        if not image or image.startswith("$"): return None
        if image.startswith("i_dea_"): return str(own / f"{image[6:]}.png") if (own / f"{image[6:]}.png").exists() else None
        f = S.picture_file(image)
        if not f: return None
        to = S.CACHE / "tex" / (S.safe(image) + ".png")
        if not to.exists(): rows.add(f"{S.safe(image)}|{f}|512")
        return str(to)
    ours = own_paints()
    for p in parts:
        kv = ours.get(p["mat"]) or I["mats"].get(p["mat"], {}); number = lambda k, v: float(kv.get(k) or v)
        p["bump"], p["shine"] = small(kv.get("normalMap")), small(kv.get("cosinePowerMap")); p["gloss"] = [number("glossRangeMin", 0), number("glossRangeMax", 8)]
        mask, tint = kv.get("specColorMap", ""), [float(v) for v in kv.get("specColorTint", "0.76 0.76 0.76").split()[:3]]
        if mask in ("$white_specular", "$white") : p["metal"] = tint
        elif "advanced" in kv.get("materialType", "") and small(mask): p["metal"], p["mask"] = tint, small(mask)
        if p["tex"].startswith("file:"): p["tex"] = str(Path(re.sub("^file:/+", "", p["tex"]).replace("%20", " ")))
        elif p["tex"].startswith("../"): p["tex"] = str((S.CACHE / "view" / p["tex"]).resolve())
        if p["tex"] and not Path(p["tex"]).exists(): p["tex"] = ""
    S.small(rows)
    for p in parts:
        for k in ("bump", "shine", "mask"):
            if p.get(k) and not Path(p[k]).exists(): p[k] = None
    return scene

def own_paints():
    """The settings of our own paints, from the list tools/art.py last wrote for the previews"""
    out, here = {}, None
    f = S.OWN / "source_data" / "zm_dead_end_acres.gdt"
    for line in f.read_text(encoding="latin-1").splitlines() if f.exists() else ():
        m = S.HEAD.match(line)
        if m: here = out.setdefault(m[1].lower(), {}); continue
        m = S.KV.match(line)
        if m and here is not None: here[m[1]] = m[2]
    return out

def props(names):
    """A scene with only these models, side by side on the ground, and the view that shows them all"""
    ours = S.our_names(); S.our_art() if ours & set(names) else None
    info = S.models(sorted({n for n in names if n not in ours})) | {n: S.our_model(n[4:]) for n in {*names} & ours}
    bad = [n for n in names if "error" in info.get(n, {"error": 1})]
    if bad: sys.exit(f"Can't show: {', '.join(bad)}")
    painted = lambda m: m.startswith("dea_") and S.our_picture(m[4:]); S.textures({p[0] for i in info.values() for p in i["parts"] if not painted(p[0])})
    look = lambda m: dict(mat=m, tex=painted(m) or S.picture_url(m), tint=[1, 1, 1] if painted(m) else S.tint(m), kind=S.kind(m)); made, x, tall = {}, 0, 0
    for n in names:
        i = info[n]; wide, deep = i["hi"][0] - i["lo"][0], i["hi"][1] - i["lo"][1]; x += wide / 2; m = made.setdefault(n, dict(bin=f"../mdl/{S.safe(n)}.bin", parts=[dict(at=p[1], n=p[2], **look(p[0])) for p in i["parts"]], inst=[]))
        m["inst"].append([1, 0, 0, 0, 1, 0, 0, 0, 1, x - (i["hi"][0] + i["lo"][0]) / 2, -(i["hi"][1] + i["lo"][1]) / 2, -i["lo"][2]]); x += wide / 2 + max(6, wide * .25); tall = max(tall, i["hi"][2] - i["lo"][2], deep * .8)
    far = max(x * .86, tall * 2.5); ground = [[-4000, -4000], [4000, -4000], [4000, 4000], [-4000, -4000], [4000, 4000], [-4000, 4000]]
    from array import array
    (S.CACHE / "mdl" / "ground.bin").write_bytes(array("f", [v for a, b in ground for v in (a, b, 0, a / 128, b / 128, 0, 0, 1)]).tobytes()); S.textures({"t7_dirt_rocky_02"})
    made["ground"] = dict(bin="../mdl/ground.bin", parts=[dict(at=0, n=6, **look("t7_dirt_rocky_02"))], inst=[[1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]])
    return dict(world=[], models=[*made.values()]), [[x / 2 - far * .25, -far * .93, tall * .42 + far * .26, 75, -15, 30]]

def main():
    name, *rest = sys.argv[1:] or [""]; I = S.stock(); sys.path.insert(0, str(S.REPO / "tools")); import free_models, light
    day, sky = light.SUN["afternoon_now"][1], light.SKY["sky"][1]; high = 180 - day["pitch"] if day["pitch"] > 90 else day["pitch"]
    job = dict(yaw=day["yaw"], high=high, power=5.0, colour=[(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in map(float, day["colorSRGB"].split()[:3])], sky=os.path.join(I["root"], DAY),
               noon=day["stops"], fill=1.15 * 2 ** (sky["skyStops"] - day["stops"] + .5), eyes=day["evmax"] - day["evmin"], step=light.STEP, steps=os.path.join(I["root"], r"texture_assets\t7_luts\lut_curve.tif"),
               cols=2, size=[960, 540], samples=40, threads=max(2, (os.cpu_count() or 8) - 4), folder=str(S.CACHE / "view"), out=str(S.CACHE / "view" / f"{name}.png"))
    while rest and "=" in rest[0]:
        k, v = rest.pop(0).split("=", 1)
        if k == "sun": job["yaw"], job["high"], job["power"] = (float(x) for x in v.split(","))
        elif k == "sky":
            skies = {p.stem: p for p in Path(I["root"], "model_export/t7_skybox").rglob("*_ll.exr")}
            if v not in skies: sys.exit("The skies there are: " + ", ".join(sorted(skies)))
            job["sky"] = str(skies[v])
        elif k in ("samples", "cols", "step"): job[k] = int(v)
        elif k in ("exposure", "fill", "eyes"): job[k] = float(v)
        elif k == "look": job[k] = v
        else: sys.exit(__doc__)
    if name == "props": name, *rest = rest; job["out"] = str(S.CACHE / "view" / f"{name}.png"); scene, job["views"] = props(rest); job.update(world=False, fresh=True, size=[1500, 620], samples=96)
    elif rest:
        job["views"] = [([float(x) for x in v.split(",")] + [50])[:6] for v in rest]; scene, job["world"] = shots.scene(), True; stamp = json.dumps(shots.made_from()) + str(Path(__file__).stat().st_mtime)
        mark = S.CACHE / "view" / "park.txt"; job["fresh"] = not (mark.exists() and mark.read_text() == stamp and (S.CACHE / "view" / "park.blend").exists())
    else: sys.exit(__doc__)
    if job["fresh"]: job["scene"] = str(S.CACHE / "view" / "dressed.json"); Path(job["scene"]).write_text(json.dumps(dress(scene)))
    order = S.CACHE / "view" / "job.json"; order.write_text(json.dumps(job))
    done = subprocess.run([str(free_models.blender()), "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", str(order)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in done.stdout.splitlines():
        if line.startswith(("SKY ", "EYES ")): print(line.split(" ", 1)[1])
    if done.returncode: sys.exit("Blender could not do it:\n" + (done.stdout + done.stderr)[-3000:])
    if job["world"]: mark.write_text(stamp)
    print(job["out"])

if __name__ == "__main__":
    if "bpy" in sys.modules: take(json.loads(Path(sys.argv[-1]).read_text()))
    else: main()

"""Our own effects, for the Loo-nar Lander: brown flames, the splatter when it leaves and lands, and the fumes while it fills up.

tools/art.py writes them out for the Mod Tools, in share/raw/fx/zm_dead_end_acres. An effect is a handful of parts, and each part
throws out small flat pictures. The pictures are Treyarch's smoke, flames and droplets. How they move and what colour they are
is ours. The ordinary fire effects glow, and nothing that glows can look brown, so these use the pictures that don't.

Times are in thousandths of a second, sizes and speeds in inches, and Z is up. A pair of numbers is the lowest and the highest.
"""
SMOKE, DROP = "gfx_smk_billow_thick_anim_lit", "gfx_water_droplet_lit"
LICKS = "gfx_fire_flame_base_1_anim_lit_high_dark_desat", "gfx_fire_flame_base_2_anim_lit_high_dark_desat"

CREAM, TAN, BROWN, DARK, MUD = (1, .80, .48), (.86, .54, .24), (.50, .29, .12), (.27, .16, .075), (.34, .19, .08)

# picture, every: how often one comes out. times: how many come out, or 0 for no end. life: how long each one lasts
# x, y, z: its speed, from when it appears to when it goes. size: its half width, first and last. tall: the same for its height
# colour, alpha: from when it appears to when it goes. stays: left behind in the air, instead of moving with whatever it is on
FLAME = {
    "plume": dict(picture=SMOKE, every=26, life=(300, 460), z=((-205, -150), (-245, -175)), x=(-16, 16), y=(-16, 16), size=((7, 15), (9, 19)), colour=(TAN, BROWN, DARK), alpha=(0, .95, .85, 0), wide=4),
    "licks": dict(picture=LICKS[0], every=38, life=(260, 420), z=((-95, -70), (-130, -90)), x=(-9, 9), y=(-9, 9), size=((9, 13), (12, 18)), tall=((20, 28), (26, 40)), turn=(168, 192), colour=((1, .66, .32), (.74, .40, .16)), alpha=(0, 1, 1, 0), wide=3),
    "more licks": dict(picture=LICKS[1], every=50, life=(240, 380), z=((-85, -60), (-120, -80)), x=(-12, 12), y=(-12, 12), size=((8, 12), (11, 16)), tall=((18, 26), (24, 36)), turn=(162, 198), colour=((.95, .56, .24), (.60, .32, .12)), alpha=(0, 1, 1, 0), wide=4),
    "core": dict(picture=SMOKE, every=34, life=(150, 230), z=((-190, -150), (-225, -170)), x=(-5, 5), y=(-5, 5), size=((4, 6), (6, 9)), colour=(CREAM, TAN), alpha=(0, .9, .8, 0), wide=2),
    "trail": dict(picture=SMOKE, every=95, life=(1500, 2300), z=((-70, -4), (-95, -8)), x=(-10, 10), y=(-10, 10), size=((11, 36), (15, 48)), colour=(BROWN, MUD), alpha=(0, .5, .26, 0), wide=6, stays=True),
    "drips": dict(picture=DROP, every=120, life=(900, 1300), z=((-70, -70), (-130, -130)), x=(-46, 46), y=(-46, 46), size=((1, 1), (1.9, 1.9)), tall=((1.8, 1.8), (3.6, 3.6)), colour=(MUD, DARK), alpha=(1, 1, 1, 0), wide=8, falls=(34, 48), one=True, stays=True),
}
SPLAT = {
    "cloud": dict(picture=SMOKE, every=30, times=46, life=(1100, 2000), z=((8, 4), (46, 12)), x=(-185, 185), y=(-185, 185), size=((14, 40), (22, 58)), colour=(TAN, BROWN, MUD), alpha=(0, .85, .5, 0), wide=30, slows=True, stays=True),
    "lumps": dict(picture=DROP, every=26, times=44, life=(900, 1500), z=((110, 110), (270, 270)), x=(-150, 150), y=(-150, 150), size=((1.4, 1.4), (3.2, 3.2)), tall=((1.8, 1.8), (4.4, 4.4)), colour=(MUD, DARK), alpha=(1, 1, 1, 0), wide=26, falls=(46, 58), one=True, stays=True),
}
FUMES = {
    "whiffs": dict(picture=SMOKE, every=240, life=(1500, 2400), z=((16, 24), (24, 34)), x=(-8, 8), y=(-8, 8), size=((3, 13), (5, 19)), colour=((.52, .44, .16), (.40, .33, .13)), alpha=(0, .5, .3, 0), wide=5, stays=True),
}
EFFECTS = {"brown_flame": (FLAME, 220), "brown_splat": (SPLAT, 420), "brown_fumes": (FUMES, 160)}  # and how far each one reaches


# --- The file format ----------------------------------------------------------------------

def graph(name, scale, low, high):
    """Two lines from the start of a life to its end. Every picture lands somewhere between them."""
    def line(points):
        points = points if isinstance(points, (list, tuple)) else (points, points)
        rows = [f"\t\t\t{k / (len(points) - 1):g} " + " ".join(f"{v:g}" for v in (p if isinstance(p, tuple) else (p,))) for k, p in enumerate(points)]
        return "\t\t{\n" + "\n".join(rows) + "\n\t\t}\n"
    return f"\t{name} {scale:g}\n\t{{\n{line(low)}{line(high)}\t}};\n"


def part(name, picture, every, life, z, x, y, size, colour, alpha, wide, times=0, tall=None, turn=None, falls=(0, 0), stays=False, slows=False, one=False):
    span = lambda low, high: f"{low:g} {high - low:g}"
    side = lambda v: ((v, v * .25, 0) if slows else (v, v))  # a cloud along the ground runs out of push
    turn = turn or (0, 360)
    flags = ["spawnRelative", "spawnOffsetCylinder", "runRelToSpawn" if stays else "runRelToEffect", *(["nonUniformScale"] if tall else [])]
    tall = tall or size
    lines = [
        f'name "{name}"', "editorFlags looping useRandSize0 useRandSize1 useRandRotDelta useRandVel0 useBackCompatVel absVel1", "flags " + " ".join(flags), "extraFlags",
        "spawnRange 0 9000", "fadeInRange 0 0", "fadeOutRange 0 0", "spawnFrustumCullRadius 0", f"spawnLooping {every} {times}", "spawnLoopingSpawnCount 1 0", "spawnOneShot 1 0", "spawnDelayMsec 0 0",
        f"lifeSpanMsec {span(*life)}", "spawnOrgX 0 0", "spawnOrgY 0 0", "spawnOrgZ 0 0", f"spawnOffsetRadius {span(0, wide)}", "spawnOffsetHeight 0 0",
        "spawnAnglePitch 0 0", "spawnAngleYaw 0 0", "spawnAngleRoll 0 0", "angleVelPitch 0 0", "angleVelYaw 0 0", "angleVelRoll 0 0", f"initialRot {span(*turn)}", "rotationAxis 0 0 0 1",
        f"gravity {span(*falls)}", "elasticity 1 0", "windinfluence 0", "atlasBehavior " + ("startRandom" if one else "startFixed playOverLife loopOnlyNTimes lerpFrames"), "atlasIndex 0", "atlasFps 0", "atlasLoopCount 0",
        "atlasColIndexBits 0", "atlasRowIndexBits 0", "atlasEntryCount 0", "atlasIndexRange 0",
    ]
    text = "{\n" + "".join(f"\t{line};\n" for line in lines)
    for axis, low, high in (("X", side(x[0]), side(x[1])), ("Y", side(y[0]), side(y[1])), ("Z", z[0], z[1])):
        text += graph(f"velGraph0{axis}", 1, low, high)
    for axis in "XYZ":
        text += graph(f"velGraph1{axis}", 0, 0, 0)
    spin = 0 if turn != (0, 360) else 24
    text += graph("rotGraph", 1, -spin, spin) + graph("sizeGraph0", 1, *size) + graph("sizeGraph1", 1, *tall) + graph("scaleGraph", 1, 1, 1) + graph("childSizeScaleGraph", 1, 1, 1)
    text += graph("colorGraph", 1, colour, colour) + graph("alphaGraph", 1, alpha, alpha) + graph("lightIntensityGraph", 0, 0, 0) + graph("lightRadiusGraph", 1, 1, 1) + graph("lightFovGraph", 90, 1, 1)
    text += graph("inheritParentMovementGraph", 1, 1, 1) + graph("attractorGraph", 1, 1, 1)
    rest = [
        "attractorLocalPosition 0 0 0", "lightingFrac 0", "collOffset 0 0 0", "collRadius 0", 'fxOnImpact ""', 'fxOnDeath ""', "displacement 0", 'emission ""', "emitDist 1 0", "emitDistVariance 0 0", "emitDensity 1 0",
        "emitSizeForDensity 1", 'attachment ""', "attachmentDensity 1 0", "attachmentSizeForDensity 1", "trailSplitDist 0", "trailScrollTime 0", "trailRepeatDist 0", "trailFadeInDist 0", "trailFadeOutDist 0",
        "alphafadetimemsec 0", "maxwind_mag 0", "maxwind_life 0", "maxwind_interval 1", "elemSpawnSound\n\t{\n\t}", "elemFollowSound\n\t{\n\t}", "cloudDensity 1024 0", "spotLightFovInnerFraction 0.5",
        "spotLightStartRadius 36", "spotLightEndRadius 196", "alphaDissolve 1", "zFeather 12", "falloffBeginAngle 65", "falloffEndAngle 85", "billboardPivot 0 0", "levelOfDetail 0",
    ]
    return text + "".join(f"\t{line};\n" for line in rest) + f'\tbillboardSprite\n\t{{\n\t\t"{picture}"\n\t}};\n}}\n'


def written(name):
    """The whole file for one effect."""
    parts, far = EFFECTS[name]
    top = [
        "editorFlags", "efFlags efUseBoundingBox efLocalBoundingBox", "efPriority 50", f"efBoundingBoxMin {-far} {-far} {-far}", f"efBoundingBoxMax {far} {far} {far}", "occlusionQueryDepthBias 0", "occlusionQueryFadeIn 0",
        "occlusionQueryFadeOut 0", "occlusionQueryScaleRange 1 0", "normalsShape 0", "normalsShapeOffset 0 0 0", "normalsShapeRadius 0", "normalsShapeLength 0", "normalsShapeAngles 0 0 0", "normalsShapeVisualizationColor 0 0 0 0",
        "efCompletion 0", "lodDefault0 0 0", "lodDefault1 0 0", "lodDefault2 0 0", "lodDefault3 0 0",
    ]
    return "iwfx 3\n\n" + "".join(f"\t{line};\n" for line in top) + "".join(part(n, **p) for n, p in parts.items())
